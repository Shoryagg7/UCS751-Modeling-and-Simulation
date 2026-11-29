import os
from collections import deque
from itertools import combinations
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)

Q = ["q0", "q5", "q10", "q15", "q20", "q25"]
OUTPUT = {"q0": ("no pass", 0), "q5": ("no pass", 0), "q10": ("no pass", 0), "q15": ("no pass", 0),
          "q20": ("PASS", 0), "q25": ("PASS", 5)}


def delta(q, c):
    amt = 0 if q in ("q20", "q25") else int(q[1:])
    return f"q{amt + c}"


print("Q4  (a) Moore machine for the Rs 20 parking-pass machine\n")
print(f"{'state':>6} {'credit':>7} {'on Rs5':>7} {'on Rs10':>8} {'output':>8} {'change':>7}")
for q in Q:
    cr = 0 if q in ("q20", "q25") else int(q[1:])
    print(f"{q:>6} {cr:7d} {delta(q, 5):>7} {delta(q, 10):>8} {OUTPUT[q][0]:>8} {OUTPUT[q][1]:7d}")


def runs(prefix=(), total=0):
    if total >= 20:
        yield prefix
        return
    for c in (5, 10):
        yield from runs(prefix + (c,), total + c)


seqs = list(runs())
print(f"\nAll coin sequences that end in a pass: {len(seqs)}")
for sq in seqs:
    q = "q0"
    for c in sq:
        q = delta(q, c)
    assert OUTPUT[q] == ("PASS", sum(sq) - 20)
    print(f"  {'+'.join(map(str, sq)):>12} = {sum(sq):2d} -> {q}, pass, change {OUTPUT[q][1]}")
print("Every sequence ends in q20 or q25 with change = total - 20 (asserted)")


def net(places, trans, m0):
    P = {p: i for i, p in enumerate(places)}
    pre, post = np.zeros((len(P), len(trans)), int), np.zeros((len(P), len(trans)), int)
    for j, (ins, outs) in enumerate(trans.values()):
        for p in ins: pre[P[p], j] += 1
        for p in outs: post[P[p], j] += 1
    return list(trans), pre, post, np.array(m0)


def enabled(M, pre):
    return [t for t in range(pre.shape[1]) if np.all(M >= pre[:, t])]


def analyse(T, pre, post, m0, cap=2000):
    key = lambda M: tuple(M.tolist())
    seen, par, dq, succ = {key(m0): None}, {}, deque([m0]), {}
    while dq and len(seen) < cap:
        M = dq.popleft()
        succ[key(M)] = []
        for t in enabled(M, pre):
            M2 = M - pre[:, t] + post[:, t]
            a = key(M)
            while a is not None:
                if all(x <= y for x, y in zip(a, M2)) and a != key(M2):
                    return {"bounded": False, "witness": (a, key(M2))}
                a = seen[a]
            succ[key(M)].append((t, key(M2)))
            if key(M2) not in seen:
                seen[key(M2)] = key(M); dq.append(M2)
    R = list(succ)
    reach = {}
    for m in R:
        st, vis = [m], {m}
        while st:
            for _, n in succ[st.pop()]:
                if n not in vis:
                    vis.add(n); st.append(n)
        reach[m] = vis
    fires = {m: {t for t, _ in succ[m]} for m in R}
    live = [all(any(t in fires[n] for n in reach[m]) for m in R) for t in range(len(T))]
    return {"bounded": True, "k": int(np.max(R)), "n": len(R), "live": live,
            "dead": [m for m in R if not succ[m]]}


nets = {
    "Mutex (A1)": net(["A_idle", "A_cs", "B_idle", "B_cs", "mutex"],
                      {"A_enter": (["A_idle", "mutex"], ["A_cs"]), "A_exit": (["A_cs"], ["A_idle", "mutex"]),
                       "B_enter": (["B_idle", "mutex"], ["B_cs"]), "B_exit": (["B_cs"], ["B_idle", "mutex"])},
                      [1, 0, 1, 0, 1]),
    "Two locks, opposite order": net(["A0", "A1", "Acs", "B0", "B1", "Bcs", "R1", "R2"],
                      {"A_get1": (["A0", "R1"], ["A1"]), "A_get2": (["A1", "R2"], ["Acs"]),
                       "A_rel": (["Acs"], ["A0", "R1", "R2"]), "B_get2": (["B0", "R2"], ["B1"]),
                       "B_get1": (["B1", "R1"], ["Bcs"]), "B_rel": (["Bcs"], ["B0", "R1", "R2"])},
                      [1, 0, 0, 1, 0, 0, 1, 1]),
    "Producer-consumer": net(["prod", "buf", "cons"],
                      {"produce": (["prod"], ["prod", "buf"]), "consume": (["buf", "cons"], ["cons"])},
                      [1, 0, 1]),
    "Shared buffer (k = 3)": net(["empty", "full"],
                      {"put": (["empty"], ["full"]), "get": (["full"], ["empty"])},
                      [3, 0]),
}
print("\n(b) Behavioural properties checked by reachability / coverability analysis")
for name, (T, pre, post, m0) in nets.items():
    r = analyse(T, pre, post, m0)
    if not r["bounded"]:
        print(f"  {name:26s}: UNBOUNDED (marking {r['witness'][1]} strictly covers ancestor {r['witness'][0]})")
        continue
    lv = "live" if all(r["live"]) else "NOT live (non-live: " + ", ".join(t for t, l in zip(T, r["live"]) if not l) + ")"
    print(f"  {name:26s}: {r['n']} markings, {r['k']}-bounded{' (safe)' if r['k'] == 1 else ''}, {lv}, "
          f"{'deadlock at ' + str(r['dead']) if r['dead'] else 'deadlock-free'}")

T, pre, post, _ = net(["p1", "p2", "p3"], {"t1": (["p1"], ["p2"]), "t2": (["p2"], ["p1"]),
                                           "t3": (["p3"], ["p1"]), "t4": (["p3"], ["p2"])}, [0, 0, 0])
M = np.array([1, 1, 1])
print(f"\n  Concurrency vs conflict at M = {M.tolist()} (t1: p1->p2, t2: p2->p1, t3: p3->p1, t4: p3->p2)")
for a, b in combinations(enabled(M, pre), 2):
    kind = "concurrent" if np.all(M >= pre[:, a] + pre[:, b]) else "CONFLICT"
    print(f"    {T[a]}, {T[b]}: {kind}")


def nasch(x, v, L, vmax, p, rng=None, dawdle=None):
    o = np.argsort(x); x, v = x[o], v[o]
    gap = (np.roll(x, -1) - x - 1) % L
    if len(x) == 1:
        gap[:] = L - 1
    v1 = np.minimum(v + 1, vmax)
    v2 = np.minimum(v1, gap)
    d = dawdle[o] if dawdle is not None else rng.random(len(x)) < p
    v3 = np.where(d, np.maximum(v2 - 1, 0), v2)
    return (x + v3) % L, v3, (x, v1, v2, v3)


L, vmax = 12, 4
x0, v0 = np.array([1, 5, 9]), np.array([3, 2, 4])
x1, v1_, (xs, a1, a2, a3) = nasch(x0, v0, L, vmax, 0.25, dawdle=np.array([False, True, False]))
print("\n(c) Nagel-Schreckenberg, L = 12, vmax = 4, p = 0.25 (only car 2 dawdles)")
print(f"{'car':>4} {'x':>3} {'v':>3} {'1 accel':>8} {'gap':>4} {'2 brake':>8} {'3 random':>9} {'4 move':>14}")
gap = (np.roll(xs, -1) - xs - 1) % L
for i in range(3):
    print(f"{i+1:4d} {xs[i]:3d} {v0[i]:3d} {a1[i]:8d} {gap[i]:4d} {a2[i]:8d} {a3[i]:9d} "
          f"{f'({xs[i]}+{a3[i]}) mod 12 = {(xs[i]+a3[i]) % L}':>14}")
road = np.full(L, "."); road[x0] = [str(v) for v in v0]
road1 = np.full(L, "."); road1[(xs + a3) % L] = [str(v) for v in a3]
print(f"  t   : {' '.join(road)}   (cells 0..11, digit = speed)")
print(f"  t+1 : {' '.join(road1)}")

rng = np.random.default_rng(3)
Lr, steps, dens = 200, 300, 0.16
n = int(Lr * dens)
diag = {}
for p in (0.0, 0.25):
    x = np.sort(rng.choice(Lr, n, replace=False)); v = np.zeros(n, int)
    grid = np.full((steps, Lr), -1)
    for t in range(steps):
        grid[t, x] = v
        x, v, _ = nasch(x, v, Lr, 5, p, rng)
    diag[p] = grid
    stopped = (grid[100:] == 0).sum() / (steps - 100)
    print(f"  ring L = {Lr}, density {dens}, vmax = 5, p = {p}: mean speed (t >= 100) = "
          f"{grid[100:][grid[100:] >= 0].mean():.3f}, stopped cars per step = {stopped:.2f}")
rhos = np.linspace(0.02, 0.9, 30)
flow = {}
for p in (0.0, 0.25):
    f = []
    for rho in rhos:
        m = max(1, int(Lr * rho))
        x = np.sort(rng.choice(Lr, m, replace=False)); v = np.zeros(m, int); s = 0
        for t in range(600):
            x, v, _ = nasch(x, v, Lr, 5, p, rng)
            if t >= 300: s += v.sum()
        f.append(s / 300 / Lr)
    flow[p] = np.array(f)
    print(f"  fundamental diagram p = {p}: max flow {flow[p].max():.3f} at density {rhos[np.argmax(flow[p])]:.2f}")

fig, ax = plt.subplots(1, 3, figsize=(17, 5))
for a, p in zip(ax[:2], (0.0, 0.25)):
    a.imshow(diag[p] >= 0, cmap="Greys", aspect="auto", interpolation="nearest")
    a.set_title(f"space-time, density {dens}, p = {p}" + (" (free flow)" if p == 0 else " (phantom jams)"))
    a.set_xlabel("cell"); a.set_ylabel("time step")
for p, c in zip(flow, ("C0", "C3")):
    ax[2].plot(rhos, flow[p], "o-", color=c, ms=3, label=f"p = {p}")
ax[2].set_xlabel("density (cars/cell)"); ax[2].set_ylabel("flow (cars/cell/step)")
ax[2].set_title("Fundamental diagram, vmax = 5"); ax[2].legend()
fig.tight_layout(); fig.savefig(os.path.join(OUT, "q4_nasch.png"), dpi=120)
print("\nSaved outputs/q4_nasch.png")
