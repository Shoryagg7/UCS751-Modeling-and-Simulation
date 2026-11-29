"""Q2: mixed LCG, Hull-Dobell check, KS test, and the RANDU lattice failure."""
import os
from math import gcd
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)


class LCG:
    def __init__(self, a, c, m, seed):
        self.a, self.c, self.m, self.x = a, c, m, seed

    def next(self):
        self.x = (self.a * self.x + self.c) % self.m
        return self.x

    def take(self, n):
        return np.array([self.next() for _ in range(n)], dtype=np.int64)


def primes(n):
    p, f = 2, set()
    while p * p <= n:
        while n % p == 0:
            f.add(p); n //= p
        p += 1
    return f | ({n} if n > 1 else set())


def hull_dobell(a, c, m):
    c1 = gcd(c, m) == 1
    c2 = all((a - 1) % p == 0 for p in primes(m))
    c3 = (m % 4 != 0) or ((a - 1) % 4 == 0)
    return c1, c2, c3


a, c, m, x0 = 9, 5, 16, 3
print("Q2  LCG X(n+1) = (9 X(n) + 5) mod 16, X(0) = 3\n")
h = hull_dobell(a, c, m)
print("(a) Hull-Dobell conditions:")
print(f"  1. gcd(c, m) = gcd({c}, {m}) = {gcd(c, m)}  -> {h[0]}")
print(f"  2. prime factors of m = {sorted(primes(m))}; a-1 = {a-1} divisible by each -> {h[1]}")
print(f"  3. 4 | m ({m} % 4 = {m % 4}) so need 4 | (a-1): {a-1} % 4 = {(a-1) % 4} -> {h[2]}")
seq = LCG(a, c, m, x0).take(40)
period = 1 + np.argmax(seq[1:] == seq[0])
print(f"  Empirical period (first return of X(1)) = {period}; distinct values in 16 steps = {len(set(seq[:16]))}")
print(f"  Full cycle: {' '.join(map(str, seq[:16]))}")

X = seq[:8]
R = np.round(X / m, 4)
print("\n(b) First eight numbers:")
print(f"{'n':>3} {'X(n-1)':>7} {'9X+5':>6} {'X(n)':>5} {'R(n)':>7}")
prev = np.concatenate([[x0], X[:-1]])
for i in range(8):
    print(f"{i+1:3d} {prev[i]:7d} {9*prev[i]+5:6d} {X[i]:5d} {R[i]:7.4f}")

N, Dcrit = 5, 0.565
r = np.sort(R[:N])
i = np.arange(1, N + 1)
dp, dm = i / N - r, r - (i - 1) / N
Dp, Dm = dp.max(), max(dm.max(), 0)
D = max(Dp, Dm)
print("\n(c) KS test on R(1)..R(5): H0: R ~ U(0,1)  vs  H1: R not U(0,1), alpha = 0.05")
print(f"{'i':>2} {'R(i)':>7} {'i/N':>5} {'i/N-R(i)':>9} {'R(i)-(i-1)/N':>13}")
for k in range(N):
    print(f"{i[k]:2d} {r[k]:7.4f} {i[k]/N:5.1f} {dp[k]:9.4f} {dm[k]:13.4f}")
print(f"  D+ = {Dp:.4f}, D- = {Dm:.4f}, D = {D:.4f}, D_crit = {Dcrit}")
print(f"  D {'<' if D < Dcrit else '>='} D_crit -> {'fail to reject H0' if D < Dcrit else 'reject H0'} (margin {Dcrit - D:.4f})")
ks = stats.kstest(R[:N], "uniform")
print(f"  scipy.stats.kstest: D = {ks.statistic:.4f}, p-value = {ks.pvalue:.4f}")
print(f"  exact critical value from scipy: D(0.05, 5) = {stats.kstwo.ppf(0.95, N):.4f}")

# RANDU
def randu(n, seed):
    x = np.empty(n, dtype=np.int64); x[0] = seed
    for k in range(1, n):
        x[k] = (65539 * x[k - 1]) % 2**31
    return x


def verdict(p):
    return "passes" if p >= 0.05 else "FAILS"


SEED, N3 = 12345, 300_003
Z = randu(N3, SEED)
assert np.all((Z[2:] - 6 * Z[1:-1] + 9 * Z[:-2]) % 2**31 == 0)
U = Z / 2**31
print(f"\n(d) RANDU X(k+1) = 65539 X(k) mod 2^31, seed {SEED}, {N3:,} numbers")
print("  Identity X(k+2) = 6X(k+1) - 9X(k) mod 2^31 verified for every k (65539^2 = 6*65539 - 9 mod 2^31)")
ks_r = stats.kstest(U, "uniform")
obs, _ = np.histogram(U, bins=20, range=(0, 1))
chi = stats.chisquare(obs)
print(f"  1-D KS:               D = {ks_r.statistic:.5f}, p = {ks_r.pvalue:.3f} -> {verdict(ks_r.pvalue)}")
print(f"  1-D chi-sq (20 bins): X2 = {chi.statistic:.2f}, p = {chi.pvalue:.3f} -> {verdict(chi.pvalue)}")
T = np.column_stack([U[:-2], U[1:-1], U[2:]])[::3]          # non-overlapping triples
k = 9 * T[:, 0] - 6 * T[:, 1] + T[:, 2]
planes = np.unique(np.round(k).astype(int))
assert np.allclose(k, np.round(k))
print(f"  9u(k) - 6u(k+1) + u(k+2) takes only the integer values {planes.tolist()}")
print(f"  -> all {len(T):,} triples lie on {len(planes)} parallel planes, spacing 1/sqrt(118) = {1/np.sqrt(118):.4f}")
Tc = np.random.default_rng(SEED).random((len(T), 3))         # control: PCG64
for name, P in [("RANDU", T), ("PCG64", Tc)]:
    cnt, _ = np.histogramdd(P, bins=(20, 20, 20))
    c3 = stats.chisquare(cnt.ravel())
    print(f"  3-D chi-sq {name:5s} (20^3 cells): X2 = {c3.statistic:9.1f}, p = {c3.pvalue:.3g}, "
          f"empty cells = {int((cnt == 0).sum())}/8000 -> {verdict(c3.pvalue)}")

nrm = np.array([9, -6, 1.0])
el = 20
az = np.degrees(np.arctan2(-6, 9)) + np.degrees(np.arccos(-np.tan(np.radians(el)) / np.hypot(9, 6)))
sub = T[:20000]
fig = plt.figure(figsize=(12, 9))
for j, (e, a, ttl) in enumerate([(25, -60, "generic view: looks random"),
                                 (el, az, "viewed edge-on: 15 planes")]):
    ax = fig.add_subplot(2, 2, j + 1, projection="3d")
    ax.set_proj_type("ortho"); ax.set_box_aspect((1, 1, 1))
    ax.scatter(*sub.T, s=0.3, c=np.round(9 * sub[:, 0] - 6 * sub[:, 1] + sub[:, 2]), cmap="tab20")
    ax.view_init(elev=e, azim=a)
    ax.set_title(f"RANDU triples, {ttl}")
    ax.set_xlabel("u_k"); ax.set_ylabel("u_k+1"); ax.set_zlabel("u_k+2")
ax2 = fig.add_subplot(223)
ax2.hist(k, bins=600, color="C3")
ax2.set_title(f"9u_k - 6u_k+1 + u_k+2 takes only {len(planes)} values (one spike per plane)")
ax2.set_xlabel("projection onto plane normal (9, -6, 1)")
ax3 = fig.add_subplot(224)
ax3.hist(U, bins=20, range=(0, 1), color="C0", edgecolor="w")
ax3.axhline(len(U) / 20, color="k", ls="--")
ax3.set_title(f"1-D histogram looks uniform: KS p = {ks_r.pvalue:.2f}, chi-sq p = {chi.pvalue:.2f}")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "q2_randu.png"), dpi=110)

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(range(1, 17), seq[:16], "o-")
ax[0].set_title("LCG (9, 5, 16): one full period visits all 16 states")
ax[0].set_xlabel("n"); ax[0].set_ylabel("X(n)"); ax[0].set_yticks(range(16))
xs = np.concatenate([[0], np.repeat(r, 2), [1]])
ys = np.concatenate([[0, 0], np.repeat(i / N, 2)])
ax[1].plot(xs, ys, label="empirical CDF of R(1..5)")
ax[1].plot([0, 1], [0, 1], "k--", label="U(0,1) CDF")
j = np.argmax(dp)
ax[1].annotate("", xy=(r[j], r[j]), xytext=(r[j], i[j] / N), arrowprops=dict(arrowstyle="<->", color="C3"))
ax[1].text(r[j] + 0.02, 0.7, f"D+ = {Dp:.4f}", color="C3")
ax[1].set_title(f"KS test: D = {D:.4f} < 0.565 (fail to reject)")
ax[1].legend(loc="lower right")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "q2_lcg_ks.png"), dpi=120)
print("\nSaved outputs/q2_randu.png, outputs/q2_lcg_ks.png")
