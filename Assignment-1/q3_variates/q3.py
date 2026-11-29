"""Q3: inverse transform, composition and acceptance-rejection variate generators."""
import os
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)
U = [0.20, 0.75, 0.40, 0.85, 0.15]
N, SEED = 100_000, 751


def expo(u, mean):                       # inverse transform: F^-1(u) = -mean*ln(1-u)
    return -mean * np.log(1 - u)


def composition(u1, u2):                 # u1 picks the component, u2 generates from it
    return np.where(u1 <= 0.65, 2 + 4 * u2, expo(u2, 10))


def accept_reject(n, rng, c=3.0):
    out, trials = np.empty(n), 0
    for i in range(n):
        while True:
            trials += 1
            y, v = rng.random(2)             # 2 uniforms per trial
            if v <= 3 * y**2 / c:            # accept if U2 <= f(U1)/(c g(U1)) = U1^2
                out[i] = y
                break
    return out, trials


print("Q3  Non-uniform random variate generation, U =", U, "\n")
print("(a) Exponential(mean 5) by inverse transform, X = -5 ln(1-U)   [alt: X = -5 ln U]")
for i in range(3):
    print(f"  U{i+1} = {U[i]:.2f}:  X = -5 ln({1-U[i]:.2f}) = -5({np.log(1-U[i]):.5f}) = {expo(U[i], 5):.4f}"
          f"   [alt -5 ln({U[i]:.2f}) = {-5*np.log(U[i]):.4f}]")
print("  arrival clock times:", np.round(np.cumsum(expo(np.array(U[:3]), 5)), 4))

print("\n(b) Composition: P(standard)=0.65 -> U[2,6];  P(complex)=0.35 -> Exp(mean 10)")
u4, u5 = U[3], U[4]
kind = "standard" if u4 <= 0.65 else "complex"
print(f"  U4 = {u4} {'<=' if u4 <= 0.65 else '>'} 0.65 -> {kind} ticket")
print(f"  service time = -10 ln(1-U5) = -10 ln({1-u5:.2f}) = -10({np.log(1-u5):.6f}) = {float(composition(u4, u5)):.4f} min"
      f"   [alt -10 ln({u5}) = {-10*np.log(u5):.4f}]")

print("\n(c) Acceptance-rejection for f(x) = 3x^2 on [0,1], g(x) = 1")
xs = np.linspace(0, 1, 100001)
c = (3 * xs**2).max()
print(f"  c = max f(x)/g(x) = f(1) = {c:.0f};  accept Y=U1 if U2 <= f(U1)/(c g(U1)) = U1^2")
print(f"  P(accept) = 1/c = {1/c:.4f};  E[trials] = c = {c:.0f};  E[uniforms] = 2c = {2*c:.0f}")
print("  Trace with the given stream (pairs (U1,U2),(U3,U4)):")
for (i, j) in [(0, 1), (2, 3)]:
    y, v = U[i], U[j]
    print(f"    (U{i+1}, U{j+1}) = ({y:.2f}, {v:.2f}): U{j+1} <= U{i+1}^2 = {y*y:.4f}? -> {'accept' if v <= y*y else 'reject'}")

rng = np.random.default_rng(SEED)
ex = expo(rng.random(N), 5)
co = composition(rng.random(N), rng.random(N))
ar, trials = accept_reject(N, rng)
co_cdf = lambda x: 0.65 * np.clip((x - 2) / 4, 0, 1) + 0.35 * (1 - np.exp(-np.maximum(x, 0) / 10))
tests = [("Exponential(mean 5)", ex, stats.expon(scale=5).cdf, 5.0),
         ("Composition", co, co_cdf, 0.65 * 4 + 0.35 * 10),
         ("A-R  f(x)=3x^2", ar, lambda x: np.clip(x, 0, 1)**3, 0.75)]
print(f"\nSimulation: {N:,} samples per generator (seed {SEED})")
print(f"{'generator':22s} {'sample mean':>11s} {'true mean':>10s} {'KS D':>8s} {'p-value':>8s}")
for name, x, F, mu in tests:
    k = stats.kstest(x, F)
    print(f"{name:22s} {x.mean():11.4f} {mu:10.4f} {k.statistic:8.5f} {k.pvalue:8.3f}"
          f"  {'consistent' if k.pvalue > 0.05 else 'REJECTED'}")
print(f"\nA-R efficiency: {trials:,} trials for {N:,} acceptances")
print(f"  acceptance rate          = {N/trials:.4f}  (theory 1/c = {1/c:.4f})")
print(f"  trials per acceptance    = {trials/N:.4f}  (theory c = {c:.0f})")
print(f"  uniforms per acceptance  = {2*trials/N:.4f}  (theory 2c = {2*c:.0f})")

fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
x = np.linspace(0, 40, 500)
ax[0].hist(ex, bins=120, range=(0, 40), density=True, alpha=0.6, label="samples")
ax[0].plot(x, stats.expon(scale=5).pdf(x), "k", label="0.2 exp(-0.2x)")
ax[0].set_title("(a) Inverse transform: Exponential(mean 5)")
ax[1].hist(co, bins=160, range=(0, 40), density=True, alpha=0.6, color="C1", label="samples")
pdf = 0.65 * ((x >= 2) & (x <= 6)) / 4 + 0.35 * stats.expon(scale=10).pdf(x)
ax[1].plot(x, pdf, "k", label="0.65 U[2,6] + 0.35 Exp(10)")
ax[1].set_title("(b) Composition: support-ticket time")
z = np.linspace(0, 1, 200)
ax[2].hist(ar, bins=50, range=(0, 1), density=True, alpha=0.6, color="C2", label="accepted samples")
ax[2].plot(z, 3 * z**2, "k", label="f(x) = 3x^2")
ax[2].plot(z, np.full_like(z, 3), "r--", label="c g(x) = 3")
ax[2].set_title(f"(c) Acceptance-rejection: {trials/N:.3f} trials/accept")
for a in ax:
    a.legend(); a.set_xlabel("x"); a.set_ylabel("density")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "q3_histograms.png"), dpi=120)

r2 = np.random.default_rng(1)
y, v = r2.random(1500), 3 * r2.random(1500)
fig, a = plt.subplots(figsize=(5.5, 4.5))
acc = v <= 3 * y**2
a.scatter(y[acc], v[acc], s=4, c="C2", label=f"accepted ({acc.mean():.1%})")
a.scatter(y[~acc], v[~acc], s=4, c="C3", alpha=0.5, label="rejected")
a.plot(z, 3 * z**2, "k", lw=2)
a.set_xlabel("Y = U1"); a.set_ylabel("c U2 = 3 U2")
a.set_title("A-R: accept points under f(x) = 3x^2 (area 1 of 3)")
a.legend(loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "q3_accept_reject.png"), dpi=120)
print("\nSaved outputs/q3_histograms.png, outputs/q3_accept_reject.png")
