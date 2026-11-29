import heapq, os
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)

Y = np.array([3.1, 2.7, 3.4, 2.9, 3.6, 2.8, 3.2, 3.1])
k = len(Y)
yb, s = Y.mean(), Y.std(ddof=1)
t = 2.365
h = t * s / np.sqrt(k)
print("Q5  (a) Batch-means CI, k = 8")
print(f"{'j':>2} {'Y_j':>5} {'Y_j - Ybar':>11} {'squared':>8}")
for j, y in enumerate(Y, 1):
    print(f"{j:2d} {y:5.1f} {round(y - yb, 1) + 0.0:11.1f} {(y - yb)**2:8.2f}")
print(f"  Ybar = {Y.sum():.1f}/8 = {yb:.4f}")
print(f"  S^2 = {((Y - yb)**2).sum():.2f}/7 = {s**2:.6f},  S = {s:.6f}")
print(f"  SE = S/sqrt(8) = {s/np.sqrt(k):.6f};  half-width = 2.365 x SE = {h:.4f}")
print(f"  95% CI = [{yb - h:.4f}, {yb + h:.4f}] minutes")
print(f"  scipy t(7, 0.975) = {stats.t.ppf(0.975, 7):.4f};  scipy CI = {np.round(stats.t.interval(0.95, 7, yb, s/np.sqrt(k)), 4)}")

rng = np.random.default_rng(11)


def mm1_wait(ua, us, lam=0.9, mu=1.0):
    A, S = -np.log(1 - ua) / lam, -np.log(1 - us) / mu
    W = np.zeros(ua.shape)
    for j in range(1, ua.shape[-1]):
        W[..., j] = np.maximum(0, W[..., j - 1] + S[..., j - 1] - A[..., j])
    return W.mean(-1)


n = 20_000
cases = {
    "f(U) = exp(U)  (monotone)": lambda u: np.exp(u[:, 0]),
    "M/M/1 mean wait, 50 customers (monotone)": lambda u: mm1_wait(u[:, :50], u[:, 50:]),
    "f(U) = (U - 0.5)^2  (not monotone)": lambda u: (u[:, 0] - 0.5) ** 2,
}
dims = {0: 1, 1: 100, 2: 1}
print(f"\n(b) Antithetic variates, {n:,} pairs per case: Var(pair average) = (sigma^2/2)(1 + rho)")
print(f"{'response':42s} {'rho':>7} {'Var indep':>11} {'Var AV':>11} {'(s2/2)(1+rho)':>14} {'ratio':>6}")
av_res = []
for i, (name, f) in enumerate(cases.items()):
    u = rng.random((n, dims[i]))
    x1, x2 = f(u), f(1 - u)
    x3 = f(rng.random((n, dims[i])))
    rho = np.corrcoef(x1, x2)[0, 1]
    v_av = ((x1 + x2) / 2).var(ddof=1)
    v_ind = ((x1 + x3) / 2).var(ddof=1)
    pred = x1.var(ddof=1) / 2 * (1 + rho)
    av_res.append((name, x1, x2, rho, v_ind, v_av))
    print(f"{name:42s} {rho:+7.4f} {v_ind:11.4e} {v_av:11.4e} {pred:14.4e} {v_av / v_ind:6.3f}")


def des(iat, svc):
    fel, q, busy, last, area, done = [(iat[0], 1, 0)], [], False, 0.0, 0.0, []
    while fel:
        tm, kind, c = heapq.heappop(fel)
        area += len(q) * (tm - last); last = tm
        if kind == 1:
            if c + 1 < len(iat):
                heapq.heappush(fel, (tm + iat[c + 1], 1, c + 1))
            if busy:
                q.append((c, tm))
            else:
                busy = True; done.append((c, tm, 0.0)); heapq.heappush(fel, (tm + svc[c], 0, c))
        else:
            busy = False
            if q:
                c2, ta = q.pop(0); busy = True
                done.append((c2, tm, tm - ta)); heapq.heappush(fel, (tm + svc[c2], 0, c2))
    w = np.array([d[2] for d in sorted(done)])
    return w, area / last, last


print("\n(c) Verification and validation of a heapq event-driven M/M/1 simulator")
w, lq, T = des([0, 3, 2, 5, 1, 4, 6, 2], [4, 5, 3, 2, 6, 3, 4, 3])
print(f"  V1 trace test vs Assignment 1 hand table: waits {w.astype(int).tolist()} "
      f"{'== [0,1,4,2,3,5,2,4] PASS' if w.astype(int).tolist() == [0,1,4,2,3,5,2,4] else 'FAIL'}")
lam, mu, R, m = 0.8, 1.0, 20, 20_000
ws, lqs, lams = [], [], []
for r in range(R):
    g = np.random.default_rng([5, r])
    iat, svc = g.exponential(1 / lam, m), g.exponential(1 / mu, m)
    w, lq, T = des(iat, svc)
    ws.append(w[2000:].mean()); lqs.append(lq); lams.append(m / T)
ws, lqs = np.array(ws), np.array(lqs)
hw = stats.t.ppf(0.975, R - 1) * ws.std(ddof=1) / np.sqrt(R)
print(f"  V2 analytic test: M/M/1 rho = 0.8, Wq = {lam/(mu*(mu-lam)):.2f}; simulated {ws.mean():.3f} +/- {hw:.3f} "
      f"({'PASS' if abs(ws.mean() - 4) <= hw else 'FAIL'})")
print(f"  V3 Little's law: Lq = {lqs.mean():.3f} vs lambda*Wq = {np.mean(lams)*ws.mean():.3f}")
obs = np.random.default_rng(99).lognormal(np.log(1.0) - 0.5 * 0.6**2, 0.6, 500)
ks = stats.kstest(obs, stats.expon(scale=obs.mean()).cdf)
print(f"  Val1 input validation: synthetic 'observed' service times (n = 500) vs fitted exponential: "
      f"KS p = {ks.pvalue:.2e} -> {'exponential rejected' if ks.pvalue < 0.05 else 'accepted'}")
g = np.random.default_rng(100)
real = np.array([des(g.exponential(1 / lam, 5000), g.lognormal(-0.18, 0.6, 5000))[0][500:].mean() for _ in range(10)])
model = ws[:10]
tt = stats.ttest_ind(model, real, equal_var=False)
print(f"  Val2 output validation: model Wq {model.mean():.3f} vs 'system' Wq {real.mean():.3f}; Welch t-test p = {tt.pvalue:.2e}"
      f" -> {'model NOT valid for this system' if tt.pvalue < 0.05 else 'no significant difference'}")

fig, ax = plt.subplots(1, 3, figsize=(16, 4.2))
ax[0].plot(range(1, 9), Y, "o-", label="batch means")
ax[0].axhline(yb, color="k", ls="--", label=f"mean {yb:.2f}")
ax[0].axhspan(yb - h, yb + h, color="C2", alpha=0.2, label=f"95% CI [{yb-h:.3f}, {yb+h:.3f}]")
ax[0].set_xlabel("batch j"); ax[0].set_ylabel("mean wait (min)"); ax[0].set_title("(a) batch means CI"); ax[0].legend(fontsize=8)
name, x1, x2, rho, *_ = av_res[0]
ax[1].scatter(x1[:2000], x2[:2000], s=3)
ax[1].set_title(f"(b) antithetic pairs for exp(U): rho = {rho:.3f}"); ax[1].set_xlabel("f(U)"); ax[1].set_ylabel("f(1-U)")
lab = ["exp(U)", "M/M/1 wait", "(U-0.5)^2"]
ax[2].bar(np.arange(3) - 0.2, [r[4] / r[4] for r in av_res], 0.4, label="independent pairs", color="0.6")
ax[2].bar(np.arange(3) + 0.2, [r[5] / r[4] for r in av_res], 0.4, label="antithetic pairs", color=["C2", "C2", "C3"])
ax[2].set_xticks(range(3), lab); ax[2].set_ylabel("variance relative to independent")
ax[2].set_title("(b) AV helps only for monotone responses"); ax[2].legend()
fig.tight_layout(); fig.savefig(os.path.join(OUT, "q5_batch_av.png"), dpi=120)
print("\nSaved outputs/q5_batch_av.png")
