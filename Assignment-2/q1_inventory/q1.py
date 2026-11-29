import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)

DEM = [4, 2, 3, 2, 3, 4, 1, 2, 5, 3, 2, 1]
LT = {4: 1, 8: 2, 12: 0}
M, N, I0 = 12, 4, 12
K, H, P = 120, 3, 25


def simulate(dem, lt, M=M, N=N, I0=I0):
    inv, due, rows = I0, {}, []
    for d, x in enumerate(dem, 1):
        rec = due.pop(d, 0)
        beg = inv + rec
        end, short = max(beg - x, 0), max(x - beg, 0)
        q = L = 0
        if d % N == 0:
            q, L = M - end - sum(due.values()), lt[d]
            if q > 0:
                due[d + L + 1] = due.get(d + L + 1, 0) + q
        rows.append((d, rec, beg, x, end, short, q, L if q > 0 else None))
        inv = end
    return rows


def cost(rows):
    n = sum(r[6] > 0 for r in rows)
    hold = H * sum(r[4] for r in rows)
    lost = P * sum(r[5] for r in rows)
    return n, n * K, hold, lost, n * K + hold + lost


rows = simulate(DEM, LT)
print("Q1  (M, N) periodic review, M = 12, N = 4, lost sales\n")
print(f"{'Day':>3} {'Recv':>5} {'BegInv':>7} {'Dem':>4} {'EndInv':>7} {'Short':>6} {'OrderQ':>7} {'L':>3} {'Arrives':>8}")
for d, rec, beg, x, end, sh, q, L in rows:
    arr = f"day {d+L+1}" if q else "-"
    print(f"{d:3d} {rec:5d} {beg:7d} {x:4d} {end:7d} {sh:6d} {q if q else '-':>7} {L if q else '-':>3} {arr:>8}")
E = np.array([r[4] for r in rows])
tot, lost = sum(DEM), sum(r[5] for r in rows)
n, oc, hc, sc, tc = cost(rows)
print(f"\nSum of ending inventory = {E.sum()}, average = {E.sum()}/12 = {E.mean():.4f} units/day")
print(f"Total demand = {tot}, lost = {lost}, satisfied = {tot - lost}")
print(f"Service level = {tot - lost}/{tot} = {(tot - lost) / tot:.4f}")
print(f"Ordering cost = {n} x 120 = {oc}")
print(f"Holding cost  = 3 x {E.sum()} = {hc}")
print(f"Shortage cost = 25 x {lost} = {sc}")
print(f"Total cost    = {tc}")
print(f"(If the day-12 order, which arrives after the horizon, is not charged: {tc - K})")

rng = np.random.default_rng(2)
RUNS, days = 500, 360
def mc(Mv, Nv):
    c, s = [], []
    for _ in range(RUNS):
        d = rng.choice(DEM, days)
        lt = {k: int(rng.integers(0, 3)) for k in range(Nv, days + 1, Nv)}
        r = simulate(d, lt, Mv, Nv, Mv)
        c.append(cost(r)[4] / days)
        s.append(1 - sum(x[5] for x in r) / d.sum())
    return np.mean(c), np.mean(s)

print(f"\nMonte Carlo: demand resampled from the 12 observed values, L ~ U{{0,1,2}}, {days} days, {RUNS} runs per policy")
Ms = range(8, 25)
res = {Nv: [mc(m, Nv) for m in Ms] for Nv in (2, 4)}
print(f"{'M':>3} " + "".join(f"{'N='+str(Nv)+' cost/day':>16}{'service':>9}" for Nv in res))
for i, m in enumerate(Ms):
    print(f"{m:3d} " + "".join(f"{res[Nv][i][0]:16.2f}{res[Nv][i][1]:9.3f}" for Nv in res))
for Nv in res:
    i = int(np.argmin([c for c, _ in res[Nv]]))
    print(f"Best M for N = {Nv}: M = {list(Ms)[i]}, cost {res[Nv][i][0]:.2f}/day, service {res[Nv][i][1]:.3f}")
b = [c for c, _ in res[4]][list(Ms).index(12)]
print(f"Current policy (12, 4): {b:.2f}/day in the long run vs {tc/12:.2f}/day in the 12-day table")

fig, ax = plt.subplots(1, 2, figsize=(13, 4.2))
d = np.arange(1, 13)
ax[0].bar(d - 0.2, [r[2] for r in rows], 0.4, label="beginning inventory", color="C0")
ax[0].bar(d + 0.2, E, 0.4, label="ending inventory", color="C2")
ax[0].bar(d + 0.2, [-r[5] for r in rows], 0.4, label="lost sales", color="C3")
for r in rows:
    if r[6]:
        ax[0].annotate(f"order {r[6]}\nL={r[7]}", (r[0], r[2] + 0.3), ha="center", fontsize=8)
ax[0].axhline(0, color="k", lw=0.8)
ax[0].set_xticks(d); ax[0].set_xlabel("day"); ax[0].set_ylabel("units")
ax[0].set_title("12-day simulation, (M, N) = (12, 4)"); ax[0].legend(fontsize=8, loc="upper right")
for Nv, c in zip(res, ("C0", "C1")):
    ax[1].plot(list(Ms), [x for x, _ in res[Nv]], "o-", color=c, label=f"N = {Nv}")
ax[1].axvline(12, color="0.5", ls=":")
ax[1].set_xlabel("order-up-to level M"); ax[1].set_ylabel("average cost per day (Rs)")
ax[1].set_title("Monte Carlo: long-run cost vs M"); ax[1].legend()
fig.tight_layout(); fig.savefig(os.path.join(OUT, "q1_inventory.png"), dpi=120)
print("\nSaved outputs/q1_inventory.png")
