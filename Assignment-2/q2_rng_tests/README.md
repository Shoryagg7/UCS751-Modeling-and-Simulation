# Q2 — Statistical Testing of a PRNG

**Question.** Test the $N = 20$ numbers
`0.32 0.58 0.74 0.89 0.45 0.61 0.23 0.14 0.67 0.82 0.91 0.50 0.38 0.71 0.85 0.42 0.19 0.63 0.77 0.28`
(a) Chi-square uniformity test, 4 intervals, $\alpha = 0.05$, $\chi^2_{0.05,3} = 7.815$. (b) Runs up and down test, $z_{0.025} = 1.96$. (c) Why passing both tests does not prove randomness; one advantage of MT19937 over LCGs.

## (a) Chi-square test

$H_0$: the numbers are $U(0,1)$. $H_1$: they are not. Expected count per interval $E_i = 20/4 = 5$.

| Interval | Numbers | $O_i$ | $(O_i - E_i)^2/E_i$ |
|---|---|---|---|
| [0.00, 0.25) | 0.23, 0.14, 0.19 | 3 | 0.8 |
| [0.25, 0.50) | 0.32, 0.45, 0.38, 0.42, 0.28 | 5 | 0.0 |
| [0.50, 0.75) | 0.58, 0.74, 0.61, 0.67, 0.50, 0.71, 0.63 | 7 | 0.8 |
| [0.75, 1.00] | 0.89, 0.82, 0.91, 0.85, 0.77 | 5 | 0.0 |

$$\chi^2_0 = \sum \frac{(O_i - E_i)^2}{E_i} = \mathbf{1.60} < 7.815$$

**Fail to reject $H_0$**: no evidence against uniformity ($p = 0.659$).

## (b) Runs up and down test

$H_0$: the numbers are independent. Sign of $R_{i+1} - R_i$ (19 signs):

```
+ + + − + − − + + + − − + + − − + + −
+++ | − | + | −− | +++ | −− | ++ | −− | ++ | −      → a = 10 runs
```

$$\mu_a = \frac{2N - 1}{3} = \frac{39}{3} = 13,\qquad \sigma_a^2 = \frac{16N - 29}{90} = \frac{291}{90} = 3.2333,\qquad \sigma_a = 1.7981$$

$$Z_0 = \frac{a - \mu_a}{\sigma_a} = \frac{10 - 13}{1.7981} = \mathbf{-1.6684}$$

$|Z_0| = 1.668 < 1.96$, so **fail to reject $H_0$**: no evidence of dependence ($p = 0.095$). There are slightly fewer runs than expected, but not significantly fewer.

## (c) Why "not rejected" is not proof of randomness

- A hypothesis test can only **reject** $H_0$. Failing to reject means the data are *consistent* with $H_0$, not that $H_0$ is true. With $N = 20$ the tests have little power, so many non-random sequences pass.
- Each test checks only **one property** (1-D frequencies, or up/down patterns). A generator can pass both and still fail other tests: correlation between pairs or triples (e.g. RANDU's planes), gaps, a short period.
- The sequence is **deterministic**: knowing the algorithm and seed predicts every number. Tests check statistical *behaviour*; they cannot prove "true" randomness, and no finite set of tests can.

**MT19937 vs LCG:** Mersenne Twister has period $2^{19937} - 1$ (about $10^{6002}$) and is **equidistributed in up to 623 dimensions** (32-bit precision). An LCG's period is at most $m$ (about $2^{31}$–$2^{64}$), and its $k$-tuples fall on a small number of hyperplanes.

## Simulation

[`q2.py`](q2.py) codes both tests and reproduces $\chi^2_0 = 1.60$, $a = 10$, $Z_0 = -1.6684$; `scipy.stats` confirms them.

- **Null check:** 100,000 MT19937 sequences of length 20 give mean runs 13.006 (formula 13) and variance 3.228 (formula 3.233). Rejection rates are 4.6% (runs) and 4.1% (χ²), close to the 5% level.
- **Part (c) demo:** the crude LCG $X_{n+1} = (9X_n + 1) \bmod 32$ gets a *perfect* pass over its period ($\chi^2 = 0$, $Z = 0$), yet it has only 32 values and each number gives away the next.

![tests](outputs/q2_tests.png)

<!-- OUTPUT:START -->
<details>
<summary>Console output of <code>python q2.py</code></summary>

```text
Q2  Testing N = 20 numbers

(a) Chi-square, H0: R ~ U(0,1)
      interval   O    E  (O-E)^2/E
[0.00, 0.25)    3    5       0.80
[0.25, 0.50)    5    5       0.00
[0.50, 0.75)    7    5       0.80
[0.75, 1.00]    5    5       0.00
  chi0^2 = 1.60, critical chi^2(0.05, 3) = 7.815
  1.60 < 7.815 -> fail to reject H0;  scipy chisquare p = 0.6594

(b) Runs up and down, H0: numbers are independent
  signs: + + + - + - - + + + - - + + - - + + -
  runs : +++ | - | + | -- | +++ | -- | ++ | -- | ++ | -
  a = 10,  mu_a = (2N-1)/3 = 13.0000,  var_a = (16N-29)/90 = 3.2333,  sigma_a = 1.7981
  Z0 = (10 - 13) / 1.7981 = -1.6684
  |Z0| = 1.6684 < 1.96 -> fail to reject H0;  two-sided p = 0.0952

Null check with 100,000 MT19937 sequences of length 20:
  runs a: simulated mean 13.0056 (formula 13.0000), variance 3.2281 (formula 3.2333)
  P(a <= 10) = 0.0828;  rejection rate of runs test = 0.0464
  P(chi^2 >= 1.60) = 0.6902;  rejection rate of chi-square test = 0.0413

Crude LCG X(n+1) = (9X(n) + 1) mod 32, one full period of 32 numbers:
  chi^2 = 0.00 (pass), runs Z = 0.000 (pass)
  yet it has only 32 possible values, period 32, and X(n+1) is known exactly from X(n)
  MT19937: period 2^19937 - 1 (about 10^6002), 623-dimensional equidistribution

Saved outputs/q2_tests.png
```

</details>
<!-- OUTPUT:END -->

---
[← back to index](../README.md) · code: [`q2.py`](q2.py) · output: [`outputs/output.txt`](outputs/output.txt)
