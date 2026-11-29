# Q5 — Experiment Design, PERT and Variance Reduction

**Question.** (a) A pilot of 40 runs gives mean ₹3,450, s = ₹620. How many runs are needed for ±₹80 at 95% (z = 1.96)? Explain the square-root law. (b) Terminating vs steady-state simulations; replication–deletion vs batch means. (c) PERT merge-event bias; why CRN needs synchronised streams when comparing (s, S) policies.

## (a) Run length

$$n = \Big(\frac{z\,s}{E}\Big)^2 = \Big(\frac{1.96 \times 620}{80}\Big)^2 = 15.19^2 = 230.74\ \Rightarrow\ \mathbf{231\ runs\ in\ total\ (191\ more)}$$

**Square-root law:** the half-width is $h = z s/\sqrt n$, so $n \propto 1/h^2$. Halving the error needs 4× the runs (±40 → 923 runs), and 10× the precision needs 100× the runs.

## (b) Steady-state output analysis

- **Terminating** simulations have a natural end (closing time, a fixed horizon), and the initial conditions are part of the model.
- **Steady-state** simulations estimate long-run behaviour. Their arbitrary start (e.g. an empty system) causes **initialisation bias**, so the warm-up period has to be removed.

| | Replication–deletion | Batch means |
|---|---|---|
| Method | $R$ independent runs; delete the first $d$ observations of **each**; average each run; $t$-CI over the $R$ averages | **one** long run; delete $d$ **once**; split the rest into $k$ batches; $t$-CI over the batch means |
| Strength | truly independent observations, so the CI is valid | the warm-up cost is paid only once |
| Weakness | wastes $R \cdot d$ observations | batch means are autocorrelated, so batches that are too small make the CI too narrow |

**Key trade-off:** independence (replication–deletion) against data efficiency (batch means).

## (c) PERT merge bias and CRN

**Merge-event bias.** PERT takes only the single critical path, $\max_i E[P_i]$. But a merge node waits for **all** paths, so $T = \max(P_1, P_2, \dots)$, and by Jensen's inequality $E[\max] \ge \max E$. PERT therefore **underestimates** the mean duration and overstates the chance of finishing on time; the effect is worst when parallel paths have similar means. Monte Carlo removes the bias by sampling every activity, computing the real $\max$ at each merge, and averaging.

**CRN.** $\text{Var}(C_1 - C_2) = \text{Var}(C_1) + \text{Var}(C_2) - 2\,\text{Cov}(C_1, C_2)$. Feeding both policies the same random inputs makes the covariance positive. But two (s, S) policies place orders at different times. With one shared stream, every order uses up a lead-time number, so the policies' demand sequences drift out of step and the correlation is lost. **Dedicated streams**, one for demand and one for lead time, keep day $t$'s demand identical under both policies.

## Simulation

[`q5.py`](q5.py), with fixed seeds throughout:

- **(a)** $n = 231$; the half-width is 79.95. Over 20,000 repetitions, $P(\lvert\bar x - \mu\rvert \le 80) = 0.9506$ at $n = 231$, against 0.58 at $n = 40$. The log-log slope of half-width vs $n$ is −0.51.
- **(b)** M/M/1 with ρ = 0.9 ($W_q = 9$), started empty. The Welch plot settles after about 1000 customers, so I chose $d = 2000$. Without deletion, short runs are biased by up to −34%. At an equal budget, both methods averaged 9.04 over 100 repetitions, with CI coverage of 97% (replication–deletion) and 94–97% (batch means).
- **(c-1)** Two parallel paths of triangular activities: PERT gives $E[T] = 12.17$, Monte Carlo gives **13.62**. $P(T \le 12.17)$ is 0.23, not the 0.5 PERT claims.
- **(c-2)** Policies (20, 40) vs (20, 60), 400 replications:

| streams | Var$(C_1 - C_2)$ | corr | reduction |
|---|---|---|---|
| independent | 14.28 | −0.02 | – |
| **CRN, synchronised** | **7.37** | 0.55 | **48%** |
| CRN, single shared stream | 10.23 | 0.33 | 28% |

![half-width](outputs/q5a_halfwidth.png)
![warm-up](outputs/q5b_warmup.png)
![PERT](outputs/q5c_pert.png)
![CRN](outputs/q5c_crn.png)

<!-- OUTPUT:START -->
<details>
<summary>Console output of <code>python q5.py</code></summary>

```text
Q5  (a) Run length for +/-80 at 95%
  n = (z s / E)^2 = (1.96 x 620 / 80)^2 = (15.1900)^2 = 230.7361 -> 231 total runs, 191 more beyond the pilot
  check: half-width at n=231: 1.96 x 620 / sqrt(231) = 79.954
  (t-based iteration n = (t_(n-1) s/E)^2 converges to 234)
  square-root law: halving E to 40 needs (1.96x620/40)^2 = 922.9 runs (4x)
  20,000 repetitions with n =  40: P(|xbar - mu| <= 80) = 0.5819  (theory 0.5855)
  20,000 repetitions with n = 231: P(|xbar - mu| <= 80) = 0.9506  (theory 0.9501)
  CI xbar +/- 1.96 s/sqrt(n) at n = 231: coverage of true mean = 0.9467, mean half-width = 79.86
  log-log slope of half-width vs n = -0.512 (theory -0.5)

(b) M/M/1, lambda = 0.9, mu = 1.0, rho = 0.9, theoretical Wq = rho/(mu - lambda) = 9.000
  Welch: 1000 replications x 4000 customers, moving-average window 2w+1 = 101
    ensemble mean of W_j, j =    1- 100: 4.500
    ensemble mean of W_j, j =  101- 500: 8.194
    ensemble mean of W_j, j =  501-1000: 8.886
    ensemble mean of W_j, j = 1001-2000: 9.183
    ensemble mean of W_j, j = 2001-4000: 9.114
  warm-up deletion chosen from the plot: d = 2000 customers
  no deletion, runs of  200 customers: mean estimate 5.901 (bias -3.099, -34.4%)
  no deletion, runs of 1000 customers: mean estimate 8.170 (bias -0.830, -9.2%)
  Equal budget per estimate = 402,000 customers; whole procedure repeated 100 times for coverage
  Replication-deletion: R = 10 runs x 40,200, delete 2000 from EACH run (20,000 discarded)
  Batch means: 1 run x 402,000, delete 2000 ONCE (2,000 discarded), 400,000 kept
  method                      1st estimate +/- half-width mean of 100  avg half  coverage lag-1 corr
  Replication-deletion R=10             8.774 +/- 0.566          9.041     0.703       97%        nan
  Batch means k=10                      8.821 +/- 0.701          9.040     0.664       97%     -0.166
  Batch means k=40                      8.821 +/- 0.529          9.040     0.598       97%     -0.011
  Batch means k=200                     8.821 +/- 0.515          9.040     0.558       94%      0.055

(c) PERT network: Start -> A -> B -> End and Start -> C -> D -> End (merge at End)
 act    (a, m, b)  PERT mean  PERT var  tri mean
   A    (2, 5, 9)      5.167     1.361     5.333
   B   (3, 6, 12)      6.500     2.250     7.000
   C   (3, 6, 10)      6.167     1.361     6.333
   D   (2, 6, 10)      6.000     1.778     6.000
  path A-B: PERT mean 11.667, var 3.611;  exact triangular mean 12.333
  path C-D: PERT mean 12.167, var 3.139;  exact triangular mean 12.333
  PERT: critical path C-D, E[T] = 12.167, P(T <= 12.167) = 0.5 (normal approx)
  Exact max of path means (triangular) = 12.333
  Monte Carlo (200,000 runs): E[max(P1, P2)] = 13.618 +/- 0.008
  merge-event bias = 1.284 vs exact path means, 1.451 vs PERT
  MC P(T <= 12.167) = 0.233;  path C-D is longest in 50.5% of runs
  PERT 95th percentile 15.08;  MC P(T <= 15.08) = 0.774

(c) CRN: (s,S) = (20, 40) vs (20, 60), 120 days, Poisson(10) demand, lead time U{1..4}, 400 replications
scheme                  E[C1]    E[C2]  E[C1-C2]  Var(C1-C2)   corr  95% CI half  var red.
independent             65.54    64.07     1.477      14.283 -0.019        0.370      0.0%
CRN synchronised        65.81    64.03     1.781       7.370  0.546        0.266     48.4%
CRN single stream       65.72    64.12     1.604      10.226  0.327        0.313     28.4%

Saved outputs/q5a_halfwidth.png, q5b_warmup.png, q5c_pert.png, q5c_crn.png
```

</details>
<!-- OUTPUT:END -->

---
[← back to index](../README.md) · code: [`q5.py`](q5.py) · output: [`outputs/output.txt`](outputs/output.txt)
