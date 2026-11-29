# Q2 — LCG and Statistical Testing

**Question.** $X_{n+1} = (9X_n + 5) \bmod 16$, $X_0 = 3$. (a) Hull–Dobell full-period check. (b) $R_1..R_8$. (c) KS test on $R_1..R_5$, $\alpha = 0.05$, $D_{0.05,5} = 0.565$. (d) Why 1-D uniformity is not enough (RANDU).

## (a) Hull–Dobell ($a = 9,\ c = 5,\ m = 16 = 2^4$)

| Condition | Check | |
|---|---|---|
| $\gcd(c, m) = 1$ | $\gcd(5, 16) = 1$ | ✅ |
| every prime factor of $m$ divides $a - 1$ | the only prime is 2; $a - 1 = 8$ | ✅ |
| $4 \mid m \Rightarrow 4 \mid (a-1)$ | $4 \mid 16$ and $4 \mid 8$ | ✅ |

All three hold, so the generator has **full period 16**. Cycle: `3 → 0 → 5 → 2 → 7 → 4 → 9 → 6 → 11 → 8 → 13 → 10 → 15 → 12 → 1 → 14 → 3`.

## (b) Random numbers

| n | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| $9X_{n-1} + 5$ | 32 | 5 | 50 | 23 | 68 | 41 | 86 | 59 |
| $X_n$ | 0 | 5 | 2 | 7 | 4 | 9 | 6 | 11 |
| $R_n = X_n/16$ | **0.0000** | **0.3125** | **0.1250** | **0.4375** | **0.2500** | **0.5625** | **0.3750** | **0.6875** |

## (c) KS test

$H_0$: $R_i \sim U(0,1)$; $H_1$: not uniform. With $N = 5$ sorted values:

| i | $R_{(i)}$ | $i/N - R_{(i)}$ | $R_{(i)} - (i-1)/N$ |
|---|---|---|---|
| 1 | 0.0000 | 0.2000 | 0.0000 |
| 2 | 0.1250 | 0.2750 | −0.0750 |
| 3 | 0.2500 | 0.3500 | −0.1500 |
| 4 | 0.3125 | 0.4875 | −0.2875 |
| 5 | 0.4375 | **0.5625** | −0.3625 |

$D^+ = 0.5625$, $D^- = 0$, so $D = \mathbf{0.5625} < 0.565$: **fail to reject $H_0$**.

The result is extremely borderline (margin 0.0025; exact critical value 0.5633, $p = 0.0505$). All five values lie below 0.44, and with $N = 5$ the test has very little power. This is weak evidence of uniformity, not proof.

## (d) RANDU

1-D tests check only the distribution of single numbers. Simulations use **tuples** of consecutive numbers, which must be uniform in $k$ dimensions. LCG tuples always lie on parallel hyperplanes.

RANDU uses $X_{n+1} = 65539X_n \bmod 2^{31}$ with $65539 = 2^{16} + 3$. Then $a^2 \equiv 6a - 9 \pmod{2^{31}}$, so

$$X_{k+2} = 6X_{k+1} - 9X_k \bmod 2^{31}\ \Rightarrow\ 9u_k - 6u_{k+1} + u_{k+2} \in \lbrace -5, \dots, 9\rbrace$$

Every triple therefore lies on just **15 planes**; a good generator could reach about 2344. RANDU passes 1-D KS/χ² tests, yet 3-D simulations that used it were badly wrong.

## Simulation

[`q2.py`](q2.py) has an `LCG` class with a Hull–Dobell check and confirms the period of 16 empirically. The hand-coded KS test agrees with `scipy.stats.kstest` (D = 0.5625).

For RANDU (seed 12345, 300,003 numbers):
- the identity holds for every $k$;
- it **passes** 1-D KS ($p = 0.13$) and χ² ($p = 0.615$);
- only the 15 integers −5..9 occur;
- it **fails** a 3-D χ² test on a $20^3$ grid ($p \approx 0$, 2,077 of 8,000 cells empty). PCG64 passes the same test.

![RANDU](outputs/q2_randu.png)
![LCG and KS](outputs/q2_lcg_ks.png)

<!-- OUTPUT:START -->
<details>
<summary>Console output of <code>python q2.py</code></summary>

```text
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

</details>
<!-- OUTPUT:END -->

---
[← back to index](../README.md) · code: [`q2.py`](q2.py) · output: [`outputs/output.txt`](outputs/output.txt)
