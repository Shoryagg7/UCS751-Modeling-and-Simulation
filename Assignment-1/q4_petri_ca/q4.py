"""Q4: mutual-exclusion Petri net (invariants, reachability) and Rule 90 cellular automaton."""
import itertools, os
from collections import deque
import numpy as np
from scipy.linalg import null_space
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)


def mutex_net(n, mutex=True):
    """n processes, each idle <-> cs; optional shared mutex place."""
    P = [f"{p}_{s}" for p in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:n] for s in ("idle", "cs")] + (["mutex"] if mutex else [])
    T = [f"{p}_{s}" for p in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:n] for s in ("enter", "exit")]
    pre, post = np.zeros((len(P), len(T)), int), np.zeros((len(P), len(T)), int)
    for k in range(n):
        i, c, e, x = 2 * k, 2 * k + 1, 2 * k, 2 * k + 1
        pre[i, e] = post[c, e] = 1            # idle -> enter -> cs
        pre[c, x] = post[i, x] = 1            # cs -> exit -> idle
        if mutex:
            pre[-1, e] = post[-1, x] = 1      # enter takes the mutex, exit returns it
    M0 = np.array([1, 0] * n + ([1] if mutex else []))
    return P, T, pre, post, M0


def enabled(M, pre):
    return [t for t in range(pre.shape[1]) if np.all(M >= pre[:, t])]


def reachability(M0, pre, A):
    key = lambda M: tuple(M.tolist())
    seen, edges, dq = {key(M0): 0}, [], deque([M0])
    while dq:
        M = dq.popleft()
        for t in enabled(M, pre):
            M2 = M + A[:, t]
            if key(M2) not in seen:
                seen[key(M2)] = len(seen)
                dq.append(M2)
            edges.append((key(M), t, key(M2)))
    return list(seen), edges


P, T, pre, post, M0 = mutex_net(2)
A = post - pre
print("Q4  (a) Petri net for mutual exclusion of processes A and B\n")
print("P  =", P)
print("T  =", T)
F = [a for t in range(len(T)) for a in [(P[p], T[t]) for p in np.flatnonzero(pre[:, t])]
     + [(T[t], P[p]) for p in np.flatnonzero(post[:, t])]]
print("F  =", F)
print("W  = 1 for every arc in F")
print("M0 =", dict(zip(P, M0.tolist())))
print("\nIncidence matrix A = Post - Pre (rows = places, cols = transitions):")
print(f"{'':8s}" + "".join(f"{t:>9s}" for t in T))
for p, row in zip(P, A):
    print(f"{p:8s}" + "".join(f"{v:9d}" for v in row))
print(f"rank(A) = {np.linalg.matrix_rank(A)}  ->  dim of left null space = {len(P) - np.linalg.matrix_rank(A)}")
ns = null_space(A.T)
print("Orthonormal basis of {y : y^T A = 0} (scipy.linalg.null_space):")
print(np.round(ns.T, 4))
inv = [y for y in itertools.product([0, 1], repeat=len(P)) if any(y) and not np.any(np.array(y) @ A)]
minimal = [y for y in inv if not any(z != y and all(a <= b for a, b in zip(z, y)) for z in inv)]
print("Minimal semi-positive P-invariants (0/1 search, y^T A = 0):")
for y in minimal:
    y = np.array(y)
    res = np.linalg.norm(ns @ (ns.T @ y) - y)
    print(f"  y = {y}  ->  {' + '.join(np.array(P)[y == 1])} = y^T M0 = {y @ M0}   (in null space: residual {res:.1e})")

R, E = reachability(M0, pre, A)
print(f"\nReachability graph: {len(R)} markings, {len(E)} arcs")
print("  marking order:", P)
for M in R:
    print(f"  M{R.index(M)} = {M}")
for M, t, M2 in E:
    print(f"  M{R.index(M)} --{T[t]}--> M{R.index(M2)}")
ia, ib, im = P.index("A_cs"), P.index("B_cs"), P.index("mutex")
assert all(not (M[ia] == 1 and M[ib] == 1) for M in R)
assert all(M[ia] + M[ib] + M[im] == 1 for M in R)
print("ASSERT passed: no reachable marking has A_cs = B_cs = 1;  A_cs + B_cs + mutex = 1 everywhere")

rng = np.random.default_rng(4)
M, steps, occ, fired, viol = M0.copy(), 20_000, np.zeros(3), np.zeros(len(T), int), 0
for _ in range(steps):
    t = rng.choice(enabled(M, pre))
    M = M + A[:, t]
    fired[t] += 1
    viol += M[ia] * M[ib]
    occ += [M[ia], M[ib], M[im]]
print(f"\nRandom token game: {steps:,} firings (uniform choice among enabled transitions)")
print("  firings:", dict(zip(T, fired.tolist())))
print(f"  fraction of steps with A in CS = {occ[0]/steps:.3f}, B in CS = {occ[1]/steps:.3f}, mutex free = {occ[2]/steps:.3f}")
print(f"  steps with both in CS = {viol}")

print("\n(b) State-space growth for n concurrent 2-state processes")
print(f"{'n':>3} {'DFA states 2^n':>15} {'BFS reachable (no mutex)':>25} {'PN places 2n+1':>15} {'PN transitions 2n':>18} {'reachable w/ mutex':>19}")
ns_, dfa, pnp = [], [], []
for n in range(1, 13):
    _, _, pr, po, m0 = mutex_net(n, mutex=False)
    r_free = len(reachability(m0, pr, po - pr)[0])
    _, _, pr2, po2, m02 = mutex_net(n)
    r_mut = len(reachability(m02, pr2, po2 - pr2)[0])
    assert r_free == 2**n
    print(f"{n:3d} {2**n:15d} {r_free:25d} {2*n+1:15d} {2*n:18d} {r_mut:19d}")
    ns_.append(n); dfa.append(2**n); pnp.append(2 * n + 1)
for n in (20, 50):
    print(f"{n:3d} {2**n:15.3e} {'':>25} {2*n+1:15d} {2*n:18d}")

fig, ax = plt.subplots(figsize=(6.5, 4.2))
nn = np.arange(1, 31)
ax.semilogy(nn, 2.0**nn, "C3-", label="DFA global states $2^n$")
ax.semilogy(ns_, dfa, "C3o", ms=4, label="BFS-counted markings (n <= 12)")
ax.semilogy(nn, 2 * nn + 1, "C0-", label="Petri net places $2n+1$")
ax.set_xlabel("number of concurrent processes n"); ax.set_ylabel("model size (log scale)")
ax.set_title("State-space explosion: DFA vs Petri net description")
ax.legend(); ax.grid(alpha=0.3, which="both")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "q4_state_space.png"), dpi=120)


def rule90(s):                          # double-buffered: read old array, write a new one
    return np.roll(s, 1) ^ np.roll(s, -1)


def rule90_inplace(s):                  # WRONG: overwrites cells that neighbours still need
    s, n = s.copy(), len(s)
    for i in range(n):
        s[i] = s[(i - 1) % n] ^ s[(i + 1) % n]
    return s


s0 = np.array([0, 0, 0, 0, 1, 0, 0, 0, 0])
print("\n(c) Rule 90, 9 cells, periodic boundaries")
print(f"{'t':>3} {'double-buffered (correct)':>28}   {'in-place left-to-right (wrong)':>32}")
a, b = s0.copy(), s0.copy()
for t in range(4):
    print(f"{t:3d}   {str(a.tolist()):>28}   {str(b.tolist()):>32}")
    a, b = rule90(a), rule90_inplace(b)
print("Hand-check t=1, cell 3: s(2,0) XOR s(4,0) = 0 XOR 1 = 1")
x = s0.copy(); x[3] = x[2] ^ x[4]
print(f"In-place: after writing cell 3 := 1, cell 4 reads the NEW s(3) = {x[3]}: 1 XOR s(5)=0 -> {x[3] ^ x[5]} (should be 0 XOR 0 = 0)")

def run(s, steps, f):
    g = [s]
    for _ in range(steps):
        g.append(f(g[-1]))
    return np.array(g)

W = 129
s = np.zeros(W, int); s[W // 2] = 1
fig, ax = plt.subplots(1, 3, figsize=(15, 5), gridspec_kw={"width_ratios": [1, 2.4, 2.4]})
ax[0].imshow(run(s0, 12, rule90), cmap="Greys", aspect="auto")
ax[0].set_title("9 cells, t = 0..12"); ax[0].set_xlabel("cell i"); ax[0].set_ylabel("time t")
ax[0].set_xticks(range(9)); ax[0].set_yticks(range(13))
ax[1].imshow(run(s, 64, rule90), cmap="Greys", interpolation="nearest", aspect="auto")
ax[1].set_title(f"Rule 90, double buffer ({W} cells, 64 steps): Sierpinski triangle")
ax[2].imshow(run(s, 64, rule90_inplace), cmap="Greys", interpolation="nearest", aspect="auto")
ax[2].set_title("Same rule, in-place update: wrong pattern")
for a_ in ax[1:]:
    a_.set_xlabel("cell i"); a_.set_ylabel("time t")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "q4_rule90.png"), dpi=120)
print("\nSaved outputs/q4_state_space.png, outputs/q4_rule90.png")
