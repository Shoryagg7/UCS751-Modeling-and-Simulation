"""Q5: run-length planning, warm-up / steady-state estimation, PERT merge bias, CRN."""
import os
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(751)

# ---------------------------------------------------------------- (a) run length
n0, xbar, s, E, z = 40, 3450, 620, 80, 1.96
n_req = (z * s / E) ** 2
n = int(np.ceil(n_req))
print("Q5  (a) Run length for +/-80 at 95%")
print(f"  n = (z s / E)^2 = (1.96 x 620 / 80)^2 = ({z*s/E:.4f})^2 = {n_req:.4f} -> {n} total runs, {n - n0} more beyond the pilot")
print(f"  check: half-width at n={n}: 1.96 x 620 / sqrt({n}) = {z*s/np.sqrt(n):.3f}")
nt = n0
for _ in range(20):
    nt = int(np.ceil((stats.t.ppf(0.975, nt - 1) * s / E) ** 2))
print(f"  (t-based iteration n = (t_(n-1) s/E)^2 converges to {nt})")
print(f"  square-root law: halving E to 40 needs (1.96x620/40)^2 = {(z*s/40)**2:.1f} runs (4x)")

reps = 20_000
for m in (n0, n):
    xb = rng.normal(xbar, s, size=(reps, m)).mean(1)
    print(f"  {reps:,} repetitions with n = {m:3d}: P(|xbar - mu| <= 80) = {np.mean(np.abs(xb - xbar) <= E):.4f}"
          f"  (theory {2*stats.norm.cdf(E*np.sqrt(m)/s)-1:.4f})")
X = rng.normal(xbar, s, size=(reps, n))
xb, sd = X.mean(1), X.std(1, ddof=1)
cov = np.mean(np.abs(xb - xbar) <= z * sd / np.sqrt(n))
print(f"  CI xbar +/- 1.96 s/sqrt(n) at n = {n}: coverage of true mean = {cov:.4f}, mean half-width = {np.mean(z*sd/np.sqrt(n)):.2f}")

x = rng.normal(xbar, s, 5000)
ns = np.unique(np.logspace(1, np.log10(5000), 60).astype(int))
hw = np.array([z * x[:k].std(ddof=1) / np.sqrt(k) for k in ns])
slope = np.polyfit(np.log(ns), np.log(hw), 1)[0]
print(f"  log-log slope of half-width vs n = {slope:.3f} (theory -0.5)")
fig, ax = plt.subplots(figsize=(6.5, 4.2))
ax.loglog(ns, hw, "o", ms=3, label="simulated 1.96 s_n / sqrt(n)")
ax.loglog(ns, z * s / np.sqrt(ns), "k-", label="1.96 x 620 / sqrt(n)")
ax.axhline(E, color="C3", ls="--", label="target +/-80")
ax.axvline(n, color="C2", ls=":", label=f"n = {n}")
ax.axvline(n0, color="0.5", ls=":", label=f"pilot n = {n0}")
ax.set_xlabel("number of runs n"); ax.set_ylabel("95% CI half-width (Rs)")
ax.set_title(f"Square-root law: slope = {slope:.2f}")
ax.legend(); ax.grid(alpha=0.3, which="both")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "q5a_halfwidth.png"), dpi=120)

# ---------------------------------------------------------------- (b) M/M/1 warm-up
lam, mu = 0.9, 1.0
Wq = lam / (mu * (mu - lam))


def lindley(m, r, g):
    """Queue waits W_1..W_m of r replications started empty: W_j = max(0, W_j-1 + S_j-1 - A_j)."""
    A, S = g.exponential(1 / lam, (r, m)), g.exponential(1 / mu, (r, m))
    W = np.zeros((r, m))
    for j in range(1, m):
        W[:, j] = np.maximum(0, W[:, j - 1] + S[:, j - 1] - A[:, j])
    return W


def batches(m, r, k, d, g, C=1000):
    """Same recursion streamed in chunks; returns (r, k) batch means of W after deleting d."""
    B = (m - d) // k
    sums, W, sp = np.zeros((r, k)), np.zeros(r), np.zeros(r)
    for c0 in range(0, m, C):
        n = min(C, m - c0)
        A, S = g.exponential(1 / lam, (r, n)), g.exponential(1 / mu, (r, n))
        Wc = np.empty((r, n))
        for j in range(n):
            if c0 + j:
                W = np.maximum(0, W + sp - A[:, j])
            Wc[:, j], sp = W, S[:, j]
        b = (np.arange(c0, c0 + n) - d) // B
        for q in np.unique(b[(b >= 0) & (b < k)]):
            sums[:, q] += Wc[:, b == q].sum(1)
    return sums / B


def ci(x):
    return x.mean(), stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))


print(f"\n(b) M/M/1, lambda = {lam}, mu = {mu}, rho = {lam/mu}, theoretical Wq = rho/(mu - lambda) = {Wq:.3f}")
Wel = lindley(4000, 1000, np.random.default_rng(90))
avg = Wel.mean(0)
w, d = 50, 2000
ma = np.convolve(avg, np.ones(2 * w + 1) / (2 * w + 1), mode="valid")
print(f"  Welch: 1000 replications x 4000 customers, moving-average window 2w+1 = {2*w+1}")
for lo, hi in [(1, 100), (101, 500), (501, 1000), (1001, 2000), (2001, 4000)]:
    print(f"    ensemble mean of W_j, j = {lo:4d}-{hi:4d}: {avg[lo-1:hi].mean():.3f}")
print(f"  warm-up deletion chosen from the plot: d = {d} customers")
for m in (200, 1000):
    e = Wel[:, :m].mean(1).mean()
    print(f"  no deletion, runs of {m:4d} customers: mean estimate {e:.3f} (bias {e - Wq:+.3f}, {100*(e/Wq-1):+.1f}%)")

M, R, L = 100, 10, 402_000                  # equal budget: 10 x 40,200 vs 1 x 402,000 customers
rd = batches(L // R, M * R, 1, d, np.random.default_rng(91))[:, 0].reshape(M, R)
bm = batches(L, M, 200, d, np.random.default_rng(92))
print(f"  Equal budget per estimate = {L:,} customers; whole procedure repeated {M} times for coverage")
print(f"  Replication-deletion: R = {R} runs x {L//R:,}, delete {d} from EACH run ({R*d:,} discarded)")
print(f"  Batch means: 1 run x {L:,}, delete {d} ONCE ({d:,} discarded), {L-d:,} kept")
rows = [("Replication-deletion R=10", rd)] + [(f"Batch means k={k}", bm.reshape(M, k, -1).mean(2)) for k in (10, 40, 200)]
print(f"  {'method':26s} {'1st estimate +/- half-width':>28s} {'mean of 100':>11s} {'avg half':>9s} {'coverage':>9s} {'lag-1 corr':>10s}")
res_b = {}
for name, X in rows:
    e = np.array([ci(x) for x in X])
    cov = np.mean(np.abs(e[:, 0] - Wq) <= e[:, 1])
    r1 = np.mean([np.corrcoef(x[:-1], x[1:])[0, 1] for x in X]) if "Batch" in name else np.nan
    res_b[name] = (e, cov)
    print(f"  {name:26s} {e[0,0]:16.3f} +/- {e[0,1]:.3f}    {e[:,0].mean():11.3f} {e[:,1].mean():9.3f} {cov:9.0%} {r1:10.3f}")

fig, ax = plt.subplots(1, 2, figsize=(14, 4.4))
ax[0].plot(np.arange(1, 4001), avg, color="0.75", lw=0.6, label="ensemble mean over 1000 reps")
ax[0].plot(np.arange(w + 1, 4001 - w), ma, "C0", lw=2, label=f"Welch moving average (w = {w})")
ax[0].axhline(Wq, color="k", ls="--", label=f"steady-state Wq = {Wq:.0f}")
ax[0].axvline(d, color="C3", ls=":", label=f"warm-up cut d = {d}")
ax[0].set_xlabel("customer index j"); ax[0].set_ylabel("wait in queue W_j")
ax[0].set_title("Welch plot: M/M/1 (rho = 0.9) started empty"); ax[0].legend(loc="lower right")
for i, (name, (e, cov)) in enumerate(res_b.items()):
    x = i + np.linspace(-0.35, 0.35, M)
    miss = np.abs(e[:, 0] - Wq) > e[:, 1]
    ax[1].vlines(x, e[:, 0] - e[:, 1], e[:, 0] + e[:, 1], colors=np.where(miss, "C3", "C0"), lw=1)
    ax[1].text(i, Wq + 2.1, f"{cov:.0%}", ha="center")
ax[1].axhline(Wq, color="k", ls="--")
ax[1].set_xticks(range(len(res_b)), [n.replace(" R=", "\nR=").replace(" k=", "\nk=") for n in res_b])
ax[1].set_ylabel("95% CI for Wq"); ax[1].set_ylim(Wq - 2.5, Wq + 2.5)
ax[1].set_title("100 repeated CIs per method (red = misses 9), coverage on top")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "q5b_warmup.png"), dpi=120)

# ---------------------------------------------------------------- (c1) PERT merge bias
acts = {"A": (2, 5, 9), "B": (3, 6, 12), "C": (3, 6, 10), "D": (2, 6, 10)}
paths = {"A-B": "AB", "C-D": "CD"}
print("\n(c) PERT network: Start -> A -> B -> End and Start -> C -> D -> End (merge at End)")
print(f"{'act':>4} {'(a, m, b)':>12} {'PERT mean':>10} {'PERT var':>9} {'tri mean':>9}")
for k_, (a, mo, b_) in acts.items():
    print(f"{k_:>4} {str((a, mo, b_)):>12} {(a+4*mo+b_)/6:10.3f} {((b_-a)/6)**2:9.3f} {(a+mo+b_)/3:9.3f}")
pm = {p: sum((acts[c][0] + 4 * acts[c][1] + acts[c][2]) / 6 for c in v) for p, v in paths.items()}
pv = {p: sum(((acts[c][2] - acts[c][0]) / 6) ** 2 for c in v) for p, v in paths.items()}
tm = {p: sum(sum(acts[c]) / 3 for c in v) for p, v in paths.items()}
for p in paths:
    print(f"  path {p}: PERT mean {pm[p]:.3f}, var {pv[p]:.3f};  exact triangular mean {tm[p]:.3f}")
crit = max(pm, key=pm.get)
Tp = pm[crit]
Nmc = 200_000
dur = {k_: rng.triangular(a, mo, b_, Nmc) for k_, (a, mo, b_) in acts.items()}
P1, P2 = dur["A"] + dur["B"], dur["C"] + dur["D"]
Tmc = np.maximum(P1, P2)
se = Tmc.std(ddof=1) / np.sqrt(Nmc)
print(f"  PERT: critical path {crit}, E[T] = {Tp:.3f}, P(T <= {Tp:.3f}) = 0.5 (normal approx)")
print(f"  Exact max of path means (triangular) = {max(tm.values()):.3f}")
print(f"  Monte Carlo ({Nmc:,} runs): E[max(P1, P2)] = {Tmc.mean():.3f} +/- {1.96*se:.3f}")
print(f"  merge-event bias = {Tmc.mean() - max(tm.values()):.3f} vs exact path means, {Tmc.mean() - Tp:.3f} vs PERT")
print(f"  MC P(T <= {Tp:.3f}) = {np.mean(Tmc <= Tp):.3f};  path C-D is longest in {np.mean(P2 > P1):.1%} of runs")
q = Tp + 1.645 * np.sqrt(pv[crit])
print(f"  PERT 95th percentile {q:.2f};  MC P(T <= {q:.2f}) = {np.mean(Tmc <= q):.3f}")

fig, ax = plt.subplots(figsize=(7, 4.2))
ax.hist(Tmc, bins=120, density=True, alpha=0.6, label="Monte Carlo max(P1, P2)")
xx = np.linspace(Tmc.min(), Tmc.max(), 300)
ax.plot(xx, stats.norm(Tp, np.sqrt(pv[crit])).pdf(xx), "k", label=f"PERT N({Tp:.2f}, {pv[crit]:.2f})")
ax.axvline(Tp, color="k", ls="--"); ax.axvline(Tmc.mean(), color="C3", ls="--", label=f"MC mean {Tmc.mean():.2f}")
ax.set_xlabel("project duration"); ax.set_title("Merge-event bias: PERT underestimates E[T]"); ax.legend()
fig.tight_layout(); fig.savefig(os.path.join(OUT, "q5c_pert.png"), dpi=120)

# ---------------------------------------------------------------- (c2) CRN for (s, S) policies
K, cu, h, pb, Dm, days = 32.0, 3.0, 1.0, 5.0, 10, 120


def inventory(sp, Sp, rd, rl):
    """Periodic review (s, S), backlogging; rd draws demand, rl draws lead times."""
    I, pipe, cost = Sp, [], 0.0
    for t in range(days):
        I += sum(qq for a, qq in pipe if a == t)
        pipe = [(a, qq) for a, qq in pipe if a > t]
        I -= rd.poisson(Dm)
        ip = I + sum(qq for _, qq in pipe)
        if ip < sp:
            qq = Sp - ip
            pipe.append((t + rl.integers(1, 5), qq))
            cost += K + cu * qq
        cost += h * max(I, 0) + pb * max(-I, 0)
    return cost / days


pol = [(20, 40), (20, 60)]
R2 = 400
res = {}
for name in ("independent", "CRN synchronised", "CRN single stream"):
    c = np.zeros((R2, 2))
    for r in range(R2):
        for j, (sp, Sp) in enumerate(pol):
            if name == "independent":
                g1 = np.random.default_rng([r, j, 7]); g2 = g1
            elif name == "CRN synchronised":
                g1, g2 = np.random.default_rng([r, 0]), np.random.default_rng([r, 1])
            else:
                g1 = np.random.default_rng([r, 0]); g2 = g1
            c[r, j] = inventory(sp, Sp, g1, g2)
    res[name] = c
print(f"\n(c) CRN: (s,S) = {pol[0]} vs {pol[1]}, {days} days, Poisson({Dm}) demand, lead time U{{1..4}}, {R2} replications")
print(f"{'scheme':20s} {'E[C1]':>8} {'E[C2]':>8} {'E[C1-C2]':>9} {'Var(C1-C2)':>11} {'corr':>6} {'95% CI half':>12} {'var red.':>9}")
v0 = res["independent"].dot([1, -1]).var(ddof=1)
for name, c in res.items():
    dd = c[:, 0] - c[:, 1]
    v = dd.var(ddof=1)
    print(f"{name:20s} {c[:,0].mean():8.2f} {c[:,1].mean():8.2f} {dd.mean():9.3f} {v:11.3f} "
          f"{np.corrcoef(c.T)[0,1]:6.3f} {1.96*np.sqrt(v/R2):12.3f} {1 - v/v0:9.1%}")

fig, ax = plt.subplots(1, 4, figsize=(16, 3.8))
for a_, (name, c) in zip(ax, res.items()):
    a_.scatter(c[:, 0], c[:, 1], s=5)
    a_.set_title(f"{name}\ncorr = {np.corrcoef(c.T)[0,1]:.3f}")
    a_.set_xlabel(f"daily cost, (s,S) = {pol[0]}"); a_.set_ylabel(f"daily cost, (s,S) = {pol[1]}")
vs = [(c[:, 0] - c[:, 1]).var(ddof=1) for c in res.values()]
ax[3].bar(["indep.", "CRN\nsync", "CRN\n1 stream"], vs, color=["C3", "C2", "C1"])
ax[3].set_title("Var(C1 - C2) across replications"); ax[3].set_ylabel("variance")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "q5c_crn.png"), dpi=120)
print("\nSaved outputs/q5a_halfwidth.png, q5b_warmup.png, q5c_pert.png, q5c_crn.png")
