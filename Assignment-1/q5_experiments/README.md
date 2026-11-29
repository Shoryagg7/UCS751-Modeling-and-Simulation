# Q5 — Experiment Design, PERT and Variance Reduction  `[3 marks]`

[← back to index](../README.md) · code: [`q5.py`](q5.py) · output: [`outputs/output.txt`](outputs/output.txt)

## Question

**a)** A pilot of 40 runs gives a mean daily cost of ₹3,450 with s = ₹620. With $z_{0.975} = 1.96$, find the total number of runs needed to estimate the mean within ±₹80 at 95% confidence. Explain the square-root law.
**b)** Distinguish terminating from steady-state simulations. Describe Replication–Deletion and Batch Means for handling initialisation bias, with one key trade-off.
**c)** Explain merge-event bias in classical PERT and how Monte Carlo removes it. Explain why Common Random Numbers must use dedicated, synchronised random streams when comparing two $(s, S)$ inventory policies.

---

## (a) Run length for a target precision

The $100(1-\alpha)\%$ CI half-width for a mean from $n$ i.i.d. runs is $h = z_{1-\alpha/2}\,s/\sqrt n$. Setting $h \le E$ and using the pilot $s$:

$$n \ \ge\ \Big(\frac{z\,s}{E}\Big)^2 = \Big(\frac{1.96 \times 620}{80}\Big)^2 = \Big(\frac{1215.2}{80}\Big)^2 = (15.19)^2 = 230.74$$

Round **up**: $\mathbf{n = 231}$ **total runs**, i.e. **191 more** beyond the 40-run pilot. Check: $1.96 \times 620/\sqrt{231} = 79.95 \le 80$ ✓.

(Refinement: $s$ is only an estimate, so strictly a $t$ quantile should be used. Iterating $n = (t_{0.975,\,n-1}\,s/E)^2$ converges to 234; the normal approximation is close.)

**Square-root law.** The standard error of the mean is $\sigma/\sqrt n$, so precision improves only with the **square root** of the effort:

$$h \propto \frac{1}{\sqrt n}\qquad\Longleftrightarrow\qquad n \propto \frac{1}{h^2}$$

To halve the half-width (±80 → ±40) you need **4×** the runs ($(1.96 \cdot 620/40)^2 = 922.9 \to 923$). Ten times the precision costs 100 times the runs. The pilot's 40 runs give $h = 1.96 \cdot 620/\sqrt{40} = 192$ (₹); getting $192/80 = 2.4\times$ more precise costs $2.4^2 = 5.77\times$ the runs ($40 \times 5.77 \approx 231$). This diminishing return is why variance-reduction techniques such as CRN (part c) matter: cutting $\sigma$ in half saves as much as quadrupling $n$.

## (b) Terminating vs steady-state simulation

| | **Terminating** | **Steady-state (non-terminating)** |
|---|---|---|
| Run length | fixed by a natural event: closing time, end of a shift, project completion, a fixed horizon | no natural end; the interest is in the long-run behaviour as $t \to \infty$ |
| Initial conditions | part of the model (e.g. bank opens empty at 9:00) | arbitrary and *unrepresentative*; they bias early output |
| Output measure | e.g. mean daily cost, customers served per day | e.g. long-run mean wait, throughput of a 24/7 plant |
| Analysis | independent replications, classic CI | must handle **initialisation (warm-up) bias** and **autocorrelation** |

**Initialisation bias.** A steady-state model started in an "empty and idle" state produces early observations that are not from the steady-state distribution (an empty queue gives waits that are too short). Averaging them in biases the estimate. A warm-up length $d$ is usually chosen with a **Welch plot**: average the output across replications at each index $j$, smooth with a moving average, and cut where the curve flattens.

**Replication–Deletion.** Make $R$ independent runs (different random-number streams) of length $m$. From *each* run delete the first $d$ observations and average the rest, $\bar Y_r = \frac{1}{m-d}\sum_{j=d+1}^m Y_{rj}$. The $\bar Y_r$ are i.i.d., so a standard $t$ CI applies: $\bar{\bar Y} \pm t_{R-1}\,s_{\bar Y}/\sqrt R$.

**Batch Means.** Make **one** long run, delete the warm-up **once**, and split the rest into $k$ contiguous batches of size $b$. Batch averages $\bar Y_1..\bar Y_k$ are treated as approximately independent (valid when $b$ is much longer than the correlation time) and give $\bar{\bar Y} \pm t_{k-1}\,s/\sqrt k$.

**Key trade-off:**

- *Replication–deletion* gives **truly independent** observations (valid CI, simple, parallel), but **pays the warm-up cost $R$ times**: $R \cdot d$ observations are thrown away, and each run is exposed to residual bias if $d$ is too short.
- *Batch means* **pays the warm-up cost only once**, so it is more data-efficient, but the batch means are **autocorrelated**. If batches are too small, $s^2$ underestimates the variance and the CI is too narrow (under-coverage). Choosing $b$ and $k$ is the hard part.

## (c) Merge-event bias in PERT, and Common Random Numbers

**Merge-event bias.** Classical PERT estimates each activity's mean ($\frac{a+4m+b}{6}$) and variance ($(\frac{b-a}{6})^2$), finds the **single** critical path (the one with the largest mean) and models project duration as $N(\mu_{CP}, \sigma^2_{CP})$. At a **merge node**, where several paths join, the project can start the next step only when *all* incoming paths are finished:

$$T = \max(P_1, P_2, \dots)\qquad\text{and}\qquad E[\max(P_1, P_2)] \ \ge\ \max(E[P_1], E[P_2])$$

(Jensen's inequality, since max is convex). PERT replaces $E[\max]$ by $\max E$ and ignores every near-critical path, so it **systematically underestimates** the expected completion time and **overstates** the probability of finishing on time. The bias is largest when parallel paths have similar means and large variances, because each path has a good chance of being the late one.

**How Monte Carlo removes it.** Sample every activity duration from its distribution, compute the project time with the actual network logic (forward pass with $\max$ at each merge), and repeat thousands of times. The sample mean estimates $E[\max(\cdot)]$ directly; it converges to the true expected duration with no critical-path assumption. Monte Carlo also gives the whole distribution (percentiles, $P(T \le \text{deadline})$) and each path's *criticality index*.

**Common Random Numbers (CRN).** To compare policies 1 and 2 we estimate $\theta = E[C_1 - C_2]$:

$$\text{Var}(\bar C_1 - \bar C_2) = \text{Var}(\bar C_1) + \text{Var}(\bar C_2) - 2\,\text{Cov}(\bar C_1, \bar C_2)$$

CRN drives both policies with the **same** random inputs (the same demands, the same lead times), so both respond to the same "luck". The covariance becomes positive and the variance of the *difference* drops, giving tighter CIs for the same number of runs.

**Why dedicated, synchronised streams?** CRN only works if each random number is used for **the same purpose in both systems**. Two $(s,S)$ policies order at **different times**. With one shared stream feeding both demand and lead times, every order draws a lead-time number, so the policy that orders more often consumes extra numbers. All its later *demands* then come from a shifted part of the stream: the systems become **desynchronised**, day $t$'s demand differs between them, and the correlation (and the variance reduction) is largely lost. CRN can even *increase* variance if the correlation turns negative. The cure is to give each source of randomness its **own dedicated stream**: one generator (or substream) for daily demand and another for lead times. Day $t$'s demand is then identical under both policies however many orders were placed. Synchronisation can be made even tighter by pre-generating per-day and per-order inputs.

---

## Simulation

[`q5.py`](q5.py) has one section for each part. All random numbers use fixed seeds.

### (a) Square-root law and precision check

- **$n$ from the formula:** 230.74 → **231** (191 more); half-width at 231 = 79.954. The $t$-iteration gives 234.
- **Coverage at the computed $n$** (20,000 repetitions, cost $\sim N(3450, 620^2)$): $P(\lvert\bar x - \mu\rvert \le 80) =$ **0.9506** at $n = 231$ (theory 0.9501), against only 0.5819 at the pilot $n = 40$. The realised CI $\bar x \pm 1.96\,s/\sqrt{231}$ covers $\mu$ in 94.7% of repetitions, with mean half-width ₹79.86.
- **Half-width vs $n$:** the log-log slope is **−0.512**, matching the theoretical −1/2.

![Half-width vs n](outputs/q5a_halfwidth.png)

### (b) Warm-up bias, replication–deletion and batch means (M/M/1)

M/M/1 with $\lambda = 0.9,\ \mu = 1$ ($\rho = 0.9$), started **empty**. Waits come from Lindley's recursion $W_{j+1} = \max(0, W_j + S_j - A_{j+1})$. Theory: $W_q = \frac{\rho}{\mu - \lambda} = \mathbf{9}$.

- **Welch plot** (1000 replications × 4000 customers, window 101): the ensemble mean is 4.50 over customers 1–100 and 8.19 over 101–500, then levels off at about 9 after roughly 1000 customers. Warm-up cut **$d = 2000$**.
- **Bias without deletion:** runs of 200 customers estimate $W_q = 5.90$ (**−34%**); runs of 1000 customers give 8.17 (−9%).
- **Equal-budget comparison** (402,000 customers per estimate; the whole procedure repeated 100 times to measure CI coverage):

| Method | discarded | first estimate | mean of 100 estimates | avg half-width | coverage of 9 |
|---|---|---|---|---|---|
| Replication–deletion, $R = 10 \times 40{,}200$ | 20,000 | 8.774 ± 0.566 | 9.041 | 0.703 | 97% |
| Batch means, $k = 10$ (b = 40,000) | 2,000 | 8.821 ± 0.701 | 9.040 | 0.664 | 97% |
| Batch means, $k = 40$ (b = 10,000) | 2,000 | 8.821 ± 0.529 | 9.040 | 0.598 | 97% |
| Batch means, $k = 200$ (b = 2,000) | 2,000 | 8.821 ± 0.515 | 9.040 | 0.558 | 94% |

Both methods remove the warm-up bias (mean of estimates 9.04 against theory 9). Replication–deletion throws away 10× more data (the trade-off). Batch means are more data-efficient, but as batches shrink the lag-1 correlation of batch means rises (−0.17 → +0.06) and coverage starts to slip below nominal (94% at $b = 2000$). That is the batch-size side of the trade-off.

![Welch plot and CIs](outputs/q5b_warmup.png)

### (c-1) PERT merge-event bias

Network: Start → A → B → End and Start → C → D → End (merge at End), with triangular durations $(a, m, b)$: A (2,5,9), B (3,6,12), C (3,6,10), D (2,6,10).

| | value |
|---|---|
| PERT path means ($\frac{a+4m+b}{6}$) | A–B = 11.667, C–D = **12.167** (critical) |
| PERT estimate | $E[T] = 12.167$, $\sigma^2 = 3.139$, so $P(T \le 12.167) = 0.5$ |
| exact path means (triangular, $\frac{a+m+b}{3}$) | both 12.333, so $\max E[P_i] = 12.333$ |
| **Monte Carlo** $E[\max(P_1,P_2)]$ (200,000 runs) | **13.618 ± 0.008** |
| merge-event bias | **+1.28** vs exact $\max E$, **+1.45** vs PERT |
| MC $P(T \le 12.167)$ | **0.233** (PERT claims 0.5) |
| PERT 95th percentile 15.08: MC $P(T \le 15.08)$ | 0.774 (PERT claims 0.95) |
| path C–D longest in | 50.5% of runs, so neither path is "the" critical path |

![PERT vs MC](outputs/q5c_pert.png)

### (c-2) CRN for two $(s, S)$ inventory policies

Periodic daily review, backlogging, 120 days, Poisson(10) daily demand, lead time uniform on {1,2,3,4} days, cost $K = 32$ per order + 3 per unit, holding 1 per unit-day, backlog 5 per unit-day. Policies $(20, 40)$ vs $(20, 60)$, 400 replications each:

| Stream scheme | $\text{Var}(C_1 - C_2)$ | corr$(C_1, C_2)$ | 95% CI half-width of $E[C_1 - C_2]$ | variance reduction |
|---|---|---|---|---|
| (i) independent streams | 14.283 | −0.019 | 0.370 | — |
| (ii) **CRN, dedicated synchronised streams** (one RNG for demand, one for lead time) | **7.370** | **0.546** | **0.266** | **48.4%** |
| (iii) CRN, one shared stream (desynchronises) | 10.226 | 0.327 | 0.313 | 28.4% |

**CRN with synchronised streams gives the lowest variance.** The shared-stream version starts identical, but the first time the policies order on different days its demands shift and lose alignment, so it keeps only part of the benefit. (Here a stream shift still leaves the two demand sequences as lagged copies of each other, so some correlation survives. In richer models, where a desync swaps the *roles* of numbers, the loss is usually worse.)

![CRN comparison](outputs/q5c_crn.png)

### Console output

<!-- OUTPUT:START -->
```text
$ python q5_experiments/q5.py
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
<!-- OUTPUT:END -->
