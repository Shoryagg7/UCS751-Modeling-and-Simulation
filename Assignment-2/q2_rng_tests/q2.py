import os
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)

R = np.array([0.32, 0.58, 0.74, 0.89, 0.45, 0.61, 0.23, 0.14, 0.67, 0.82,
              0.91, 0.50, 0.38, 0.71, 0.85, 0.42, 0.19, 0.63, 0.77, 0.28])
N, k = len(R), 4


def chi_square(r, k=4):
    O = np.bincount(np.minimum((r * k).astype(int), k - 1), minlength=k)
    E = len(r) / k
    return O, E, np.sum((O - E) ** 2 / E)


def runs_up_down(r):
    s = np.sign(np.diff(r))
    a = 1 + np.count_nonzero(s[1:] != s[:-1])
    n = len(r)
    mu, var = (2 * n - 1) / 3, (16 * n - 29) / 90
    return s, a, mu, var, (a - mu) / np.sqrt(var)


print("Q2  Testing N = 20 numbers\n")
O, E, chi = chi_square(R)
print("(a) Chi-square, H0: R ~ U(0,1)")
print(f"{'interval':>14} {'O':>3} {'E':>4} {'(O-E)^2/E':>10}")
for i in range(k):
    print(f"[{i/4:.2f}, {(i+1)/4:.2f}{']' if i == 3 else ')'}  {O[i]:3d} {E:4.0f} {(O[i]-E)**2/E:10.2f}")
print(f"  chi0^2 = {chi:.2f}, critical chi^2(0.05, 3) = {stats.chi2.ppf(0.95, 3):.3f}")
print(f"  {chi:.2f} < 7.815 -> fail to reject H0;  scipy chisquare p = {stats.chisquare(O).pvalue:.4f}")

s, a, mu, var, Z = runs_up_down(R)
sg = "".join("+" if x > 0 else "-" for x in s)
print("\n(b) Runs up and down, H0: numbers are independent")
print(f"  signs: {' '.join(sg)}")
groups, cur = [], sg[0]
for c in sg[1:]:
    if c == cur[-1]:
        cur += c
    else:
        groups.append(cur); cur = c
groups.append(cur)
print(f"  runs : {' | '.join(groups)}")
print(f"  a = {a},  mu_a = (2N-1)/3 = {mu:.4f},  var_a = (16N-29)/90 = {var:.4f},  sigma_a = {np.sqrt(var):.4f}")
print(f"  Z0 = ({a} - {mu:.0f}) / {np.sqrt(var):.4f} = {Z:.4f}")
print(f"  |Z0| = {abs(Z):.4f} < 1.96 -> fail to reject H0;  two-sided p = {2*stats.norm.sf(abs(Z)):.4f}")

rng = np.random.Generator(np.random.MT19937(7))
T = 100_000
U = rng.random((T, N))
A = np.array([runs_up_down(u)[1] for u in U])
C = np.array([chi_square(u)[2] for u in U])
Zs = (A - mu) / np.sqrt(var)
print(f"\nNull check with {T:,} MT19937 sequences of length 20:")
print(f"  runs a: simulated mean {A.mean():.4f} (formula {mu:.4f}), variance {A.var():.4f} (formula {var:.4f})")
print(f"  P(a <= {a}) = {np.mean(A <= a):.4f};  rejection rate of runs test = {np.mean(np.abs(Zs) > 1.96):.4f}")
print(f"  P(chi^2 >= {chi:.2f}) = {np.mean(C >= chi):.4f};  rejection rate of chi-square test = {np.mean(C > 7.815):.4f}")

x, bad = 1, []
for _ in range(32):
    x = (9 * x + 1) % 32
    bad.append(x / 32)
bad = np.array(bad)
_, _, cb = chi_square(bad)
zb = runs_up_down(bad)[4]
print("\nCrude LCG X(n+1) = (9X(n) + 1) mod 32, one full period of 32 numbers:")
print(f"  chi^2 = {cb:.2f} (pass), runs Z = {zb:.3f} (pass)")
print(f"  yet it has only 32 possible values, period 32, and X(n+1) is known exactly from X(n)")
print(f"  MT19937: period 2^19937 - 1 (about 10^{19937*np.log10(2):.0f}), 623-dimensional equidistribution")

fig, ax = plt.subplots(1, 3, figsize=(16, 4.2))
ax[0].plot(range(1, N + 1), R, "k-", lw=0.8)
for i in range(N - 1):
    ax[0].plot([i + 1, i + 2], R[i:i + 2], color="C2" if s[i] > 0 else "C3", lw=2.5)
ax[0].scatter(range(1, N + 1), R, c="k", s=12, zorder=3)
ax[0].set_title(f"Runs up (green) and down (red): a = {a}")
ax[0].set_xlabel("i"); ax[0].set_ylabel("R(i)"); ax[0].set_xticks(range(1, 21, 2))
ax[1].bar(["[0,.25)", "[.25,.5)", "[.5,.75)", "[.75,1]"], O, color="C0", edgecolor="k")
ax[1].axhline(E, color="C3", ls="--", label="expected 5")
ax[1].set_title(f"Chi-square: chi0^2 = {chi:.2f} < 7.815"); ax[1].legend()
v, c = np.unique(A, return_counts=True)
ax[2].bar(v, c / T, color=np.where(v == a, "C1", "C0"), edgecolor="k")
x = np.linspace(4, 20, 200)
ax[2].plot(x, stats.norm(mu, np.sqrt(var)).pdf(x), "k", label="N(13, 3.233)")
ax[2].set_title(f"Null distribution of a (observed a = {a})"); ax[2].set_xlabel("number of runs a"); ax[2].legend()
fig.tight_layout(); fig.savefig(os.path.join(OUT, "q2_tests.png"), dpi=120)
print("\nSaved outputs/q2_tests.png")
