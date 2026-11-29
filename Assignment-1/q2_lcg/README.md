# Q2 — Linear Congruential Generators and Statistical Testing  `[3 marks]`

[← back to index](../README.md) · code: [`q2.py`](q2.py) · output: [`outputs/output.txt`](outputs/output.txt)

## Question

Mixed LCG $X_{n+1} = (9X_n + 5) \bmod 16$, seed $X_0 = 3$.

**a)** Use the Hull–Dobell theorem to check whether the generator has full period $m = 16$; show all three conditions.
**b)** Generate $R_1,\dots,R_8$ ($R = X/16$), rounded to 4 decimals.
**c)** KS uniformity test at $\alpha = 0.05$ on $R_1..R_5$, with $D_{0.05,5} = 0.565$. State the hypotheses and the conclusion.
**d)** Explain why passing 1-D uniformity tests does not guarantee multi-dimensional quality, citing IBM's RANDU.

---

## (a) Hull–Dobell theorem

A mixed LCG $X_{n+1} = (aX_n + c) \bmod m$ with $c \neq 0$ has full period $m$ **if and only if** all three conditions hold. Here $a = 9,\ c = 5,\ m = 16 = 2^4$:

| # | Condition | Check | Holds? |
|---|---|---|---|
| 1 | $\gcd(c, m) = 1$ ($c$ and $m$ coprime) | $\gcd(5, 16) = 1$, since 5 is odd and 16 has only the prime factor 2 | ✅ |
| 2 | $a - 1$ is divisible by **every prime factor** of $m$ | the only prime factor of 16 is 2; $a - 1 = 8 = 2 \times 4$ | ✅ |
| 3 | if $4 \mid m$ then $4 \mid (a-1)$ | $16 = 4 \times 4$ so the condition applies; $8 = 4 \times 2$ | ✅ |

All three hold, so **the generator has full period $m = 16$**: starting from any seed it visits all 16 residues $0..15$ exactly once before repeating. Confirmed empirically (period = 16, 16 distinct values):

`3 → 0 → 5 → 2 → 7 → 4 → 9 → 6 → 11 → 8 → 13 → 10 → 15 → 12 → 1 → 14 → 3`

## (b) First eight random numbers

| $n$ | $X_{n-1}$ | $9X_{n-1}+5$ | $X_n = (\cdot) \bmod 16$ | $R_n = X_n/16$ |
|---|---|---|---|---|
| 1 | 3 | 32 | 0 | **0.0000** |
| 2 | 0 | 5 | 5 | **0.3125** |
| 3 | 5 | 50 | 2 | **0.1250** |
| 4 | 2 | 23 | 7 | **0.4375** |
| 5 | 7 | 68 | 4 | **0.2500** |
| 6 | 4 | 41 | 9 | **0.5625** |
| 7 | 9 | 86 | 6 | **0.3750** |
| 8 | 6 | 59 | 11 | **0.6875** |

(e.g. $50 = 3 \times 16 + 2$, $68 = 4 \times 16 + 4$, $86 = 5 \times 16 + 6$.) With $m = 16$ every $R_n$ is a multiple of $1/16$, so 4 decimals are exact. The low bit alternates even/odd ($0,5,2,7,\dots$), a known weakness of power-of-two moduli: the lowest bit has period 2. Note also $R_1 = 0$ exactly, which would break formulas like $-\ln R$.

## (c) Kolmogorov–Smirnov test on $R_1..R_5$

**Hypotheses**

- $H_0$: $R_1,\dots,R_5$ are i.i.d. $U(0,1)$, i.e. $F(x) = x$ on $[0,1]$.
- $H_1$: the $R_i$ are not $U(0,1)$.

Sort the sample: $R_{(1)} \le \dots \le R_{(5)}$, with $N = 5$:

$$D^+ = \max_i\Big(\frac{i}{N} - R_{(i)}\Big),\qquad D^- = \max_i\Big(R_{(i)} - \frac{i-1}{N}\Big),\qquad D = \max(D^+, D^-)$$

| $i$ | $R_{(i)}$ | $i/N$ | $i/N - R_{(i)}$ | $(i-1)/N$ | $R_{(i)} - (i-1)/N$ |
|---|---|---|---|---|---|
| 1 | 0.0000 | 0.2 | 0.2000 | 0.0 | 0.0000 |
| 2 | 0.1250 | 0.4 | 0.2750 | 0.2 | −0.0750 |
| 3 | 0.2500 | 0.6 | 0.3500 | 0.4 | −0.1500 |
| 4 | 0.3125 | 0.8 | 0.4875 | 0.6 | −0.2875 |
| 5 | 0.4375 | 1.0 | **0.5625** | 0.8 | −0.3625 |

$$D^+ = 0.5625,\quad D^- = 0.0000,\quad D = \mathbf{0.5625}$$

**Decision:** $D = 0.5625 < D_{0.05,5} = 0.565$, so **we fail to reject $H_0$** at $\alpha = 0.05$. The 5 numbers give no significant evidence against uniformity.

**Comment.** This is as borderline as it gets: the margin is only $0.565 - 0.5625 = 0.0025$. `scipy` gives the exact critical value $0.5633$ and $p = 0.0505$, so the decision holds, but only just. Read "fail to reject" as **weak evidence, not proof of uniformity**:

- All five values lie in $[0, 0.44)$; the upper half of $[0,1)$ is never hit. The sample clearly does not look uniform.
- With $N = 5$ the KS test has **very low power**: the empirical CDF must be more than 0.565 away from the line $F(x) = x$ before the test rejects. Only gross departures can be detected.
- Full period also guarantees that *over a whole cycle* the 16 values are exactly $\lbrace 0, 1/16, \dots, 15/16\rbrace$, so this generator would pass any 1-D test over a full period. The short-run pattern is what is suspicious, and part (d) shows why 1-D tests miss such structure.

## (d) Why 1-D uniformity is not enough: RANDU

Chi-square and KS tests check only the **marginal** distribution of single numbers. A simulation, however, uses numbers in **$k$-tuples**: $(x, y, z)$ coordinates of a point, an inter-arrival time and service time drawn back to back, the two uniforms of an acceptance–rejection trial. What matters is that $(U_n, U_{n+1}, \dots, U_{n+k-1})$ is uniform on the unit hypercube $[0,1)^k$. A sequence can have a perfect 1-D histogram while consecutive values are strongly dependent.

For every LCG, overlapping $k$-tuples lie on a small number of **parallel hyperplanes** (Marsaglia, 1968): at most $(k!\,m)^{1/k}$ of them. A badly chosen multiplier gives far fewer.

**RANDU** (IBM System/360, 1960s): $X_{n+1} = 65539\,X_n \bmod 2^{31}$. Since $65539 = 2^{16} + 3$:

$$a^2 = (2^{16}+3)^2 = 2^{32} + 6\cdot 2^{16} + 9 \equiv 6\cdot 2^{16} + 9 = 6(2^{16}+3) - 9 = 6a - 9 \pmod{2^{31}}$$

$$\Rightarrow\quad X_{k+2} = (6X_{k+1} - 9X_k) \bmod 2^{31}$$

Dividing by $2^{31}$ gives $9u_k - 6u_{k+1} + u_{k+2} \in \mathbb{Z}$. With $u \in [0,1)$ that integer lies strictly between $-6$ and $10$, so it takes only the **15 values $-5,\dots,9$**. Every triple therefore lies on one of **15 parallel planes** with normal $(9,-6,1)$, spaced $1/\sqrt{118} \approx 0.092$ apart. A good generator could have up to $(6 \cdot 2^{31})^{1/3} \approx 2344$. The space between the planes is never sampled. A 3-D Monte Carlo integral, a random-walk or particle simulation, or any model consuming three numbers per step sees a lattice instead of random points. Yet RANDU's 1-D histogram is flat and it passes 1-D KS and chi-square tests. Results computed with it in the 1960s–70s had to be re-checked.

So it's important to test generators in more than one dimension (serial/gap tests, spectral test, TestU01, PractRand) and use modern generators (PCG64, Mersenne Twister, Philox).

---

## Simulation

What I did in [`q2.py`](q2.py):

1. **`LCG` class** with `next()` / `take(n)`. A `hull_dobell(a, c, m)` function checks the three conditions programmatically. The period is measured empirically (16).
2. **KS test by hand**: sorts the values and builds the $D^+/D^-$ table, then cross-checks with `scipy.stats.kstest` (same $D = 0.5625$, $p = 0.0505$) and the exact critical value `scipy.stats.kstwo.ppf(0.95, 5) = 0.5633`.
3. **RANDU** (seed 12345, 300,003 numbers):
   - asserts $X_{k+2} \equiv 6X_{k+1} - 9X_k \pmod{2^{31}}$ for every $k$;
   - **passes 1-D tests**: KS $p = 0.130$, chi-square (20 bins) $p = 0.615$;
   - computes $9u_k - 6u_{k+1} + u_{k+2}$ for 100,001 non-overlapping triples: only the 15 integers $-5..9$ occur;
   - **fails a 3-D test**: chi-square over a $20^3$ grid gives $\chi^2 = 80{,}025$ on 7,999 d.f. ($p \approx 0$), with 2,077 of 8,000 cells completely empty. NumPy's PCG64 with the same number of triples passes ($p = 0.12$, 0 empty cells).

![RANDU planes](outputs/q2_randu.png)

*Top-left: a generic view looks random. Top-right: the view is computed to lie inside the planes (orthogonal to the normal $(9,-6,1)$), and the 15 planes appear. Bottom-left: the projection onto the normal is 15 spikes. Bottom-right: the 1-D histogram is flat.*

![LCG period and KS](outputs/q2_lcg_ks.png)

*Left: one full period of the (9, 5, 16) LCG visits all 16 states. Right: the empirical CDF of $R_1..R_5$ against the $U(0,1)$ CDF; the largest gap $D^+ = 0.5625$ is at $R_{(5)} = 0.4375$.*

### Console output

<!-- OUTPUT:START -->
```text
$ python q2_lcg/q2.py
Q2  LCG X(n+1) = (9 X(n) + 5) mod 16, X(0) = 3

(a) Hull-Dobell conditions:
  1. gcd(c, m) = gcd(5, 16) = 1  -> True
  2. prime factors of m = [2]; a-1 = 8 divisible by each -> True
  3. 4 | m (16 % 4 = 0) so need 4 | (a-1): 8 % 4 = 0 -> True
  Empirical period (first return of X(1)) = 16; distinct values in 16 steps = 16
  Full cycle: 0 5 2 7 4 9 6 11 8 13 10 15 12 1 14 3

(b) First eight numbers:
  n  X(n-1)   9X+5  X(n)    R(n)
  1       3     32     0  0.0000
  2       0      5     5  0.3125
  3       5     50     2  0.1250
  4       2     23     7  0.4375
  5       7     68     4  0.2500
  6       4     41     9  0.5625
  7       9     86     6  0.3750
  8       6     59    11  0.6875

(c) KS test on R(1)..R(5): H0: R ~ U(0,1)  vs  H1: R not U(0,1), alpha = 0.05
 i    R(i)   i/N  i/N-R(i)  R(i)-(i-1)/N
 1  0.0000   0.2    0.2000        0.0000
 2  0.1250   0.4    0.2750       -0.0750
 3  0.2500   0.6    0.3500       -0.1500
 4  0.3125   0.8    0.4875       -0.2875
 5  0.4375   1.0    0.5625       -0.3625
  D+ = 0.5625, D- = 0.0000, D = 0.5625, D_crit = 0.565
  D < D_crit -> fail to reject H0 (margin 0.0025)
  scipy.stats.kstest: D = 0.5625, p-value = 0.0505
  exact critical value from scipy: D(0.05, 5) = 0.5633

(d) RANDU X(k+1) = 65539 X(k) mod 2^31, seed 12345, 300,003 numbers
  Identity X(k+2) = 6X(k+1) - 9X(k) mod 2^31 verified for every k (65539^2 = 6*65539 - 9 mod 2^31)
  1-D KS:               D = 0.00213, p = 0.130 -> passes
  1-D chi-sq (20 bins): X2 = 16.63, p = 0.615 -> passes
  9u(k) - 6u(k+1) + u(k+2) takes only the integer values [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
  -> all 100,001 triples lie on 15 parallel planes, spacing 1/sqrt(118) = 0.0921
  3-D chi-sq RANDU (20^3 cells): X2 =   80025.0, p = 0, empty cells = 2077/8000 -> FAILS
  3-D chi-sq PCG64 (20^3 cells): X2 =    8147.8, p = 0.12, empty cells = 0/8000 -> passes

Saved outputs/q2_randu.png, outputs/q2_lcg_ks.png
```
<!-- OUTPUT:END -->
