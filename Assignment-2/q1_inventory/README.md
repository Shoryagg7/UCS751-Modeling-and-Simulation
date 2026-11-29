# Q1 — (M, N) Periodic Review Inventory System

**Question.** $M = 12$, $N = 4$ days, start with 12 units and no pending orders. Lost sales. An order placed at the end of day $d$ with lead time $L$ arrives at the start of day $d + L + 1$.

| Day | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Demand | 4 | 2 | 3 | 2 | 3 | 4 | 1 | 2 | 5 | 3 | 2 | 1 |
| Lead time | — | — | — | 1 | — | — | — | 2 | — | — | — | 0 |

(a) Simulation table. (b) Average ending inventory, service level, total cost (₹120/order, ₹3/unit/day holding, ₹25/unit lost). (c) Disadvantages vs inherent limitations of simulation.

## (a) Simulation table

Rules: Beginning = previous Ending + order received; Ending $= \max(\text{Beg} - D, 0)$; Shortage $= \max(D - \text{Beg}, 0)$. On review days 4, 8, 12 I order $Q = M - \text{Ending}$ (no order is outstanding on any review day).

| Day | Order recv. | Beg. inv. | Demand | End. inv. | Shortage | Order placed (Q, L) |
|---|---|---|---|---|---|---|
| 1 | – | 12 | 4 | 8 | 0 | |
| 2 | – | 8 | 2 | 6 | 0 | |
| 3 | – | 6 | 3 | 3 | 0 | |
| 4 | – | 3 | 2 | 1 | 0 | **Q = 12 − 1 = 11, L = 1** → day 6 |
| 5 | – | 1 | 3 | 0 | **2** | |
| 6 | **11** | 11 | 4 | 7 | 0 | |
| 7 | – | 7 | 1 | 6 | 0 | |
| 8 | – | 6 | 2 | 4 | 0 | **Q = 12 − 4 = 8, L = 2** → day 11 |
| 9 | – | 4 | 5 | 0 | **1** | |
| 10 | – | 0 | 3 | 0 | **3** | |
| 11 | **8** | 8 | 2 | 6 | 0 | |
| 12 | – | 6 | 1 | 5 | 0 | **Q = 12 − 5 = 7, L = 0** → day 13 |
| **Σ** | | | **32** | **46** | **6** | 3 orders |

## (b) Performance measures

$$\text{Average ending inventory} = \frac{46}{12} = \mathbf{3.833\ units/day}$$

$$\text{Service level} = \frac{32 - 6}{32} = \frac{26}{32} = \mathbf{0.8125}\ (81.25\text{ percent})$$

| Cost | Calculation | ₹ |
|---|---|---|
| Ordering | 3 orders × 120 | 360 |
| Holding | 3 × 46 unit-days | 138 |
| Shortage | 25 × 6 units lost | 150 |
| **Total** | | **648** |

I charge holding on ending inventory, and the day-12 order is charged because it is placed inside the 12 days. If that order were left out (it arrives after the horizon), the total would be ₹528.

## (c) Disadvantages vs inherent limitations

**Disadvantages** are practical drawbacks. They can be reduced with more time, money or skill:
- Building a model needs specialised training, and two modellers can build different models of the same system.
- Data collection, coding and validation are expensive and slow.
- Output is random, so it is hard to interpret; it needs proper statistical analysis.
- Simulation is sometimes used where a simple analytical model would do the job faster.

**Inherent limitations** come from the method itself. No amount of effort removes them:
- **Estimates, not exact answers:** each run is one sample, so results always carry sampling error, quantified by a confidence interval.
- **No built-in optimisation:** simulation evaluates the policies you give it ("what if?"); it does not tell you the best policy.
- **Only as good as the model and inputs:** wrong assumptions or input distributions give wrong answers (garbage in, garbage out).
- **No general formula:** results hold only for the parameter values simulated. There is no closed-form relationship to read cause and effect from.

## Simulation

[`q1.py`](q1.py) implements the policy as a day-by-day simulation: order-up-to based on inventory position, lost sales, and the $d + L + 1$ arrival rule. It reproduces the table exactly (46, 6, 0.8125, ₹648).

I then ran a Monte Carlo study: demand resampled from the 12 observed values, $L \sim U\{0,1,2\}$, 360 days, 500 runs per policy:
- $(12, 4)$ costs ₹51.97/day in the long run, against ₹54.00/day in the 12-day table.
- The best $M$ for $N = 4$ is 13 (₹51.77/day), so $M = 12$ is nearly optimal. Reviewing every 2 days costs more (₹76+/day) because of the extra ordering cost.

![inventory](outputs/q1_inventory.png)

<!-- OUTPUT:START -->
<details>
<summary>Console output of <code>python q1.py</code></summary>

```text
Q1  (M, N) periodic review, M = 12, N = 4, lost sales

Day  Recv  BegInv  Dem  EndInv  Short  OrderQ   L  Arrives
  1     0      12    4       8      0       -   -        -
  2     0       8    2       6      0       -   -        -
  3     0       6    3       3      0       -   -        -
  4     0       3    2       1      0      11   1    day 6
  5     0       1    3       0      2       -   -        -
  6    11      11    4       7      0       -   -        -
  7     0       7    1       6      0       -   -        -
  8     0       6    2       4      0       8   2   day 11
  9     0       4    5       0      1       -   -        -
 10     0       0    3       0      3       -   -        -
 11     8       8    2       6      0       -   -        -
 12     0       6    1       5      0       7   0   day 13

Sum of ending inventory = 46, average = 46/12 = 3.8333 units/day
Total demand = 32, lost = 6, satisfied = 26
Service level = 26/32 = 0.8125
Ordering cost = 3 x 120 = 360
Holding cost  = 3 x 46 = 138
Shortage cost = 25 x 6 = 150
Total cost    = 648
(If the day-12 order, which arrives after the horizon, is not charged: 528)

Monte Carlo: demand resampled from the 12 observed values, L ~ U{0,1,2}, 360 days, 500 runs per policy
  M     N=2 cost/day  service    N=4 cost/day  service
  8            77.14    0.835           58.19    0.665
  9            76.32    0.886           55.97    0.722
 10            76.19    0.926           54.17    0.774
 11            76.78    0.956           52.82    0.821
 12            78.09    0.976           51.97    0.861
 13            80.07    0.988           51.77    0.894
 14            82.51    0.995           51.88    0.923
 15            85.22    0.998           52.50    0.947
 16            88.10    0.999           53.74    0.964
 17            91.08    1.000           55.33    0.977
 18            94.07    1.000           57.44    0.987
 19            97.02    1.000           59.85    0.993
 20           100.05    1.000           62.36    0.996
 21           103.05    1.000           65.22    0.998
 22           106.04    1.000           68.14    0.999
 23           109.09    1.000           71.09    1.000
 24           112.04    1.000           74.06    1.000
Best M for N = 2: M = 10, cost 76.19/day, service 0.926
Best M for N = 4: M = 13, cost 51.77/day, service 0.894
Current policy (12, 4): 51.97/day in the long run vs 54.00/day in the 12-day table

Saved outputs/q1_inventory.png
```

</details>
<!-- OUTPUT:END -->

---
[← back to index](../README.md) · code: [`q1.py`](q1.py) · output: [`outputs/output.txt`](outputs/output.txt)
