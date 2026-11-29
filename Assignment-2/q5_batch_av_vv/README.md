# Q5 — Batch Means, Antithetic Variates, Verification & Validation

**Question.** (a) 95% CI from $k = 8$ batch means $3.1, 2.7, 3.4, 2.9, 3.6, 2.8, 3.2, 3.1$ with $t_{7,0.975} = 2.365$. (b) Prove $\text{Var}[(X^{(1)} + X^{(2)})/2] = \frac{\sigma^2}{2}(1 + \rho)$; when is AV guaranteed to help? (c) Verification vs validation, two techniques each.

## (a) Batch-means confidence interval

$$\bar Y = \frac{24.8}{8} = 3.1$$

| $j$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| $Y_j - \bar Y$ | 0 | −0.4 | 0.3 | −0.2 | 0.5 | −0.3 | 0.1 | 0 |
| $(Y_j - \bar Y)^2$ | 0 | 0.16 | 0.09 | 0.04 | 0.25 | 0.09 | 0.01 | 0 |

$$S^2 = \frac{0.64}{7} = 0.091429,\qquad S = 0.302372,\qquad \frac{S}{\sqrt 8} = 0.106904$$

$$\bar Y \pm t_{7,0.975}\frac{S}{\sqrt k} = 3.1 \pm 2.365 \times 0.106904 = 3.1 \pm 0.2528$$

$$\mathbf{95\ percent\ CI = [2.847,\ 3.353]\ minutes}$$

## (b) Antithetic variates

Let $\text{Var}(X^{(1)}) = \text{Var}(X^{(2)}) = \sigma^2$ and $\text{Cov}(X^{(1)}, X^{(2)}) = \rho\sigma^2$. Then

$$\text{Var}\Big[\frac{X^{(1)} + X^{(2)}}{2}\Big] = \frac14\Big[\text{Var}(X^{(1)}) + \text{Var}(X^{(2)}) + 2\,\text{Cov}(X^{(1)}, X^{(2)})\Big] = \frac14\big[2\sigma^2 + 2\rho\sigma^2\big] = \frac{\sigma^2}{2}(1 + \rho)\quad\blacksquare$$

Two **independent** runs give $\sigma^2/2$ ($\rho = 0$). So AV reduces variance exactly when $\rho < 0$, and it makes things worse if $\rho > 0$.

**Condition:** run 1 uses $U$ and run 2 uses $1 - U$. If the response is a **monotone function of each input uniform** (increasing or decreasing in each one, though not necessarily the same direction for all), then $X^{(1)}$ and $X^{(2)}$ are negatively correlated. So $\rho \le 0$ and AV cannot increase the variance. Queue waiting time is one example: it increases with every service time and decreases with every inter-arrival time, so it is monotone in each input when all inputs come from inverse transforms.

## (c) Verification vs validation

| | **Verification** | **Validation** |
|---|---|---|
| Question | "Did I build the model **right**?" | "Did I build the **right** model?" |
| Compares | the computer program with the conceptual model / specification | the model with the **real system** |
| Errors found | coding and logic bugs | wrong assumptions, missing features, poor input distributions |
| Techniques | 1. **Trace / hand-check:** step through the event list and compare with a hand simulation. 2. **Known-answer tests:** run special cases with analytic solutions (e.g. M/M/1) and check conservation laws such as Little's law. (Also: code review, animation, degenerate inputs.) | 1. **Face validity:** experts judge whether behaviour and outputs look realistic. 2. **Compare output with historical system data** using statistical tests or CIs. (Also: input validation with goodness-of-fit tests, Turing test, sensitivity analysis.) |

## Simulation

[`q5.py`](q5.py):
- **(a)** gives the same CI as `scipy.stats.t.interval`: [2.8472, 3.3528] ($t = 2.3646$).
- **(b)** 20,000 antithetic pairs per case:

| response | ρ | Var(AV) / Var(independent) |
|---|---|---|
| $e^U$ (monotone) | −0.968 | **0.032** |
| M/M/1 mean wait, 50 customers (monotone) | −0.374 | **0.629** |
| $(U - 0.5)^2$ (not monotone) | +1.000 | **2.02 (worse)** |

  In every case the measured variance matches $(\sigma^2/2)(1+\rho)$.
- **(c)** applies the techniques to a heapq event-driven M/M/1 simulator.
  - Verification passes:
    - trace test against the Assignment 1 hand table (waits 0, 1, 4, 2, 3, 5, 2, 4);
    - analytic test: $W_q = 4.066 \pm 0.180$ vs theory 4;
    - Little's law: $L_q = 3.259$ vs $\lambda W_q = 3.257$.
  - Validation is shown against a *synthetic* "real system" (lognormal service times, made up for the demo):
    - a KS test rejects the exponential-service assumption ($p \approx 10^{-21}$);
    - a Welch t-test shows the model's $W_q$ (4.05) differs from the system's (3.01), so that model would **not** be valid.

![batch and AV](outputs/q5_batch_av.png)

<!-- OUTPUT:START -->
<details>
<summary>Console output of <code>python q5.py</code></summary>

```text
Q5  (a) Batch-means CI, k = 8
 j   Y_j  Y_j - Ybar  squared
 1   3.1         0.0     0.00
 2   2.7        -0.4     0.16
 3   3.4         0.3     0.09
 4   2.9        -0.2     0.04
 5   3.6         0.5     0.25
 6   2.8        -0.3     0.09
 7   3.2         0.1     0.01
 8   3.1         0.0     0.00
  Ybar = 24.8/8 = 3.1000
  S^2 = 0.64/7 = 0.091429,  S = 0.302372
  SE = S/sqrt(8) = 0.106904;  half-width = 2.365 x SE = 0.2528
  95% CI = [2.8472, 3.3528] minutes
  scipy t(7, 0.975) = 2.3646;  scipy CI = [2.8472 3.3528]

(b) Antithetic variates, 20,000 pairs per case: Var(pair average) = (sigma^2/2)(1 + rho)
response                                       rho   Var indep      Var AV  (s2/2)(1+rho)  ratio
f(U) = exp(U)  (monotone)                  -0.9680  1.2077e-01  3.8689e-03     3.8641e-03  0.032
M/M/1 mean wait, 50 customers (monotone)   -0.3736  3.2013e+00  2.0121e+00     1.9799e+00  0.629
f(U) = (U - 0.5)^2  (not monotone)         +1.0000  2.7912e-03  5.6380e-03     5.6380e-03  2.020

(c) Verification and validation of a heapq event-driven M/M/1 simulator
  V1 trace test vs Assignment 1 hand table: waits [0, 1, 4, 2, 3, 5, 2, 4] == [0,1,4,2,3,5,2,4] PASS
  V2 analytic test: M/M/1 rho = 0.8, Wq = 4.00; simulated 4.066 +/- 0.180 (PASS)
  V3 Little's law: Lq = 3.259 vs lambda*Wq = 3.257
  Val1 input validation: synthetic 'observed' service times (n = 500) vs fitted exponential: KS p = 2.33e-21 -> exponential rejected
  Val2 output validation: model Wq 4.049 vs 'system' Wq 3.013; Welch t-test p = 8.55e-05 -> model NOT valid for this system

Saved outputs/q5_batch_av.png
```

</details>
<!-- OUTPUT:END -->

---
[← back to index](../README.md) · code: [`q5.py`](q5.py) · output: [`outputs/output.txt`](outputs/output.txt)
