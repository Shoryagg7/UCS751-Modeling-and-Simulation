import os
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)
U = [0.25, 0.60, 0.45, 0.72, 0.90, 0.55]


def box_muller(u1, u2):
    r = np.sqrt(-2 * np.log(u1))
    return r * np.cos(2 * np.pi * u2), r * np.sin(2 * np.pi * u2)


def poisson(us, a):
    t, p, n = np.exp(-a), 1.0, 0
    steps = []
    for u in us:
        p *= u
        steps.append((n, u, p, p >= t))
        if p < t:
            return n, steps
        n += 1
    return None, steps


def weibull(u, a, b):
    return a * (-np.log(1 - u)) ** (1 / b)


def erlang(u, k, lam):
    return -np.log(np.prod(u, axis=-1)) / lam


print("Q3  U =", U, "\n")
z1, z2 = box_muller(U[0], U[1])
r = np.sqrt(-2 * np.log(U[0]))
print("(a) Box-Muller with U1 = 0.25, U2 = 0.60")
print(f"  R = sqrt(-2 ln 0.25) = sqrt({-2*np.log(0.25):.6f}) = {r:.6f}")
print(f"  theta = 2 pi (0.60) = {2*np.pi*0.6:.6f} rad = 216 deg; cos = {np.cos(2*np.pi*0.6):.6f}, sin = {np.sin(2*np.pi*0.6):.6f}")
print(f"  Z1 = {z1:.4f},  Z2 = {z2:.4f}")
print(f"  X = 50 + 8Z:  X1 = {50 + 8*z1:.4f},  X2 = {50 + 8*z2:.4f}")

n, steps = poisson(U[2:], 1.5)
print(f"\n(b) Poisson(1.5) by multiplying uniforms from U3; stop when product < e^-1.5 = {np.exp(-1.5):.4f}")
for k, u, p, go in steps:
    print(f"  n = {k}: U = {u:.2f}, product = {p:.5f} {'>=' if go else '<'} 0.2231 -> {'n = n + 1' if go else f'accept N = {k}'}")
print(f"  N = {n}  ({n + 1} uniforms used)")

print("\n(c) Weibull X = alpha (-ln(1-U))^(1/beta);  Erlang-k X = -(1/lambda) ln(U1 U2 ... Uk)")
print(f"  example alpha = 2, beta = 1.5 with U1 = 0.25: X = 2 (-ln 0.75)^(2/3) = {weibull(0.25, 2, 1.5):.4f}")
print(f"  example Erlang-3, lambda = 2 with U3..U5: X = -(1/2) ln(0.45 x 0.72 x 0.90) = {erlang(np.array(U[2:5]), 3, 2):.4f}")

rng = np.random.default_rng(42)
S = 200_000
u1, u2 = rng.random(S), rng.random(S)
Z1, Z2 = box_muller(u1, u2)
X = 50 + 8 * np.concatenate([Z1, Z2])
P = np.array([poisson(rng.random(30), 1.5)[0] for _ in range(S // 2)])
W = weibull(rng.random(S), 2, 1.5)
k, lam = 3, 2.0
UE = rng.random((S, k))
E1 = erlang(UE, k, lam)
E2 = (-np.log(UE) / lam).sum(1)
print(f"\nSimulation (seed 42)")
for name, x, dist in [("Box-Muller N(50, 64)", X, stats.norm(50, 8)),
                      ("Weibull(2, 1.5)", W, stats.weibull_min(1.5, scale=2)),
                      ("Erlang-3, lambda = 2", E1, stats.gamma(k, scale=1 / lam))]:
    ks = stats.kstest(x, dist.cdf)
    print(f"  {name:22s} mean {x.mean():8.4f} (true {dist.mean():.4f})  sd {x.std():.4f} (true {dist.std():.4f})  KS p = {ks.pvalue:.3f}")
print(f"  Box-Muller corr(Z1, Z2) = {np.corrcoef(Z1, Z2)[0, 1]:+.4f}")
v, c = np.unique(P, return_counts=True)
pm = stats.poisson(1.5).pmf(v)
mask = v <= 5
obs = np.append(c[mask], c[~mask].sum())
exp_ = np.append(pm[mask], 1 - pm[mask].sum()) * len(P)
chi = stats.chisquare(obs, exp_)
print(f"  Poisson(1.5): mean {P.mean():.4f}, var {P.var():.4f} (both 1.5); chi-square p = {chi.pvalue:.3f}")
print(f"  average uniforms per Poisson variate = {P.mean() + 1:.4f} (theory alpha + 1 = 2.5)")
print(f"  Erlang: one log per variate vs {k} logs (sum of exponentials): max difference {np.abs(E1 - E2).max():.1e}")

fig, ax = plt.subplots(1, 4, figsize=(18, 4))
xx = np.linspace(20, 80, 300)
ax[0].hist(X, 100, density=True, alpha=0.6); ax[0].plot(xx, stats.norm(50, 8).pdf(xx), "k")
ax[0].set_title("Box-Muller: N(50, 64)")
ax[1].bar(v - 0.2, c / len(P), 0.4, label="simulated"); ax[1].bar(v + 0.2, pm, 0.4, label="Poisson(1.5) pmf")
ax[1].set_title("Poisson by product of uniforms"); ax[1].legend(); ax[1].set_xticks(v)
xw = np.linspace(0, 7, 300)
ax[2].hist(W, 100, density=True, alpha=0.6, range=(0, 7)); ax[2].plot(xw, stats.weibull_min(1.5, scale=2).pdf(xw), "k")
ax[2].set_title("Weibull(alpha=2, beta=1.5), inverse transform")
xe = np.linspace(0, 6, 300)
ax[3].hist(E1, 100, density=True, alpha=0.6, range=(0, 6)); ax[3].plot(xe, stats.gamma(k, scale=1/lam).pdf(xe), "k")
ax[3].set_title("Erlang-3 (lambda=2), one logarithm")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "q3_variates.png"), dpi=120)
print("\nSaved outputs/q3_variates.png")
