# Q1 — Discrete-Event Simulation of a Single-Server Queue

**Question.** FIFO single-server bank teller; the first customer arrives at $t = 0$.

| Customer | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| IAT (min) | — | 3 | 2 | 5 | 1 | 4 | 6 | 2 |
| Service (min) | 4 | 5 | 3 | 2 | 6 | 3 | 4 | 3 |

(a) Hand-simulation table. (b) Average wait, P(wait), average time in system, ρ. (c) Why mean queue length must be time-weighted.

## (a) Hand-simulation table

$A_i = A_{i-1} + IAT_i$, $SS_i = \max(A_i, SE_{i-1})$, $SE_i = SS_i + S_i$, $W_i = SS_i - A_i$, $T_i = SE_i - A_i$, Idle $= \max(0, A_i - SE_{i-1})$.

| Cust | Arrival | Service | Start | End | Wait | Time in system | Idle |
|---|---|---|---|---|---|---|---|
| 1 | 0 | 4 | 0 | 4 | 0 | 4 | 0 |
| 2 | 3 | 5 | max(3,4) = 4 | 9 | 1 | 6 | 0 |
| 3 | 5 | 3 | max(5,9) = 9 | 12 | 4 | 7 | 0 |
| 4 | 10 | 2 | max(10,12) = 12 | 14 | 2 | 4 | 0 |
| 5 | 11 | 6 | max(11,14) = 14 | 20 | 3 | 9 | 0 |
| 6 | 15 | 3 | max(15,20) = 20 | 23 | 5 | 8 | 0 |
| 7 | 21 | 4 | max(21,23) = 23 | 27 | 2 | 6 | 0 |
| 8 | 23 | 3 | max(23,27) = 27 | 30 | 4 | 7 | 0 |
| **Σ** | | **30** | | | **21** | **51** | **0** |

Every customer arrives before the previous service ends, so the server is never idle.

## (b) Performance measures

$$\bar W_q = \frac{21}{8} = \mathbf{2.625\ min},\qquad P(\text{wait}) = \frac{7}{8} = \mathbf{0.875},\qquad \bar T = \frac{51}{8} = \mathbf{6.375\ min},\qquad \rho = \frac{30}{30} = \mathbf{1.0}$$

ρ = 1 describes this 30-minute window only: the offered load here is $3.75 / 3.29 \approx 1.14$, so the queue was building up.

## (c) Why time-weighted?

$Q(t)$ is piecewise constant and changes only at events, so the correct average weights each value by **how long** it lasts:

$$\hat L_q = \frac1T\int_0^T Q(t)\,dt = \frac1T\sum_k Q(t_k)(t_{k+1} - t_k)$$

An event average weights each value by **how many events** occur in it. Events bunch together in busy periods, simultaneous or "no-change" events distort it, and event epochs are biased sampling points (just after an arrival or a departure). Here the area under $Q(t)$ is 21 (= total waiting time), so $\hat L_q = 21/30 = \mathbf{0.700}$, which satisfies Little's law ($\lambda W_q = \frac{8}{30} \times 2.625 = 0.700$). The naive average over the 16 events is $9/16 = 0.5625$, about 20% too low.

## Simulation

[`q1.py`](q1.py) is an event-scheduling simulation:
- A `heapq` future event list holds arrival and departure events. Each arrival schedules the next one, and each service start schedules its departure. On a tie, the departure is processed first.
- It logs $Q(t)$ after every event and computes the exact time-weighted area.

It reproduces the table exactly. Time-weighted $L_q$ = 0.700 against the naive 0.5625.

![timeline](outputs/q1_queue_timeline.png)

<!-- OUTPUT:START -->
<details>
<summary>Console output of <code>python q1.py</code></summary>

```text
Q1  Single-server FIFO queue - event-driven simulation

Event trace (future event list processed in time order):
 clock  event  cust  Q(t)
   0.0   init     -     0
   0.0    ARR     1     0
   3.0    ARR     2     1
   4.0    DEP     1     0
   5.0    ARR     3     1
   9.0    DEP     2     0
  10.0    ARR     4     1
  11.0    ARR     5     2
  12.0    DEP     3     1
  14.0    DEP     4     0
  15.0    ARR     6     1
  20.0    DEP     5     0
  21.0    ARR     7     1
  23.0    DEP     6     0
  23.0    ARR     8     1
  27.0    DEP     7     0
  30.0    DEP     8     0

Hand-simulation table:
Cust  IAT   Arr  Svc  Start   End   Wq  TiS  Idle
   1    -     0    4      0     4    0    4     0
   2    3     3    5      4     9    1    6     0
   3    2     5    3      9    12    4    7     0
   4    5    10    2     12    14    2    4     0
   5    1    11    6     14    20    3    9     0
   6    4    15    3     20    23    5    8     0
   7    6    21    4     23    27    2    6     0
   8    2    23    3     27    30    4    7     0
 Sum              30                21   51     0

Performance measures:
  Average waiting time in queue   = 21/8 = 2.625 min
  P(customer waits)               = 7/8 = 0.875
  Average time in system          = 51/8 = 6.375 min
  Server utilisation rho          = 30/30 = 1.000
  Total server idle time          = 0 min
  Time-average number in system L = 51/30 = 1.700
  Offered load = mean svc / mean IAT = 3.75/3.29 = 1.14

Mean queue length:
  Time-weighted  Lq = (1/T) * integral Q(t) dt = 21/30 = 0.7000
  Naive event average (mean of Q over 16 events) = 0.5625
  Little's law check: lambda*Wq = (8/30)*2.625 = 0.7000

Saved outputs/q1_queue_timeline.png
```

</details>
<!-- OUTPUT:END -->

---
[← back to index](../README.md) · code: [`q1.py`](q1.py) · output: [`outputs/output.txt`](outputs/output.txt)
