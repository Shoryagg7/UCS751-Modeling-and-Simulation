# Q1 — Discrete-Event Simulation of a Single-Server Queue  `[3 marks]`

[← back to index](../README.md) · code: [`q1.py`](q1.py) · output: [`outputs/output.txt`](outputs/output.txt)

## Question

A single-server bank teller operates FIFO. The first customer arrives at $t = 0$.

| Customer | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Inter-arrival time (min) | — | 3 | 2 | 5 | 1 | 4 | 6 | 2 |
| Service time (min) | 4 | 5 | 3 | 2 | 6 | 3 | 4 | 3 |

**a)** Build the hand-simulation table: Arrival Time, Service Start, Service End, Waiting Time in Queue, Time in System, Server Idle Time.
**b)** Compute the average waiting time in queue, the probability that an arriving customer waits, the average time in system and the server utilisation $\rho$.
**c)** Explain why the mean queue length in a DES must be computed as a time-weighted area, not a simple event average.

---

## (a) Hand-simulation table

Let customer $i$ have inter-arrival time $IAT_i$ and service time $S_i$, with arrival $A_i$, service start $SS_i$ and service end $SE_i$. With one FIFO server:

$$A_1 = 0,\qquad A_i = A_{i-1} + IAT_i$$

$$SS_i = \max(A_i,\ SE_{i-1}),\qquad SE_i = SS_i + S_i \qquad (SE_0 = 0)$$

$$W_{q,i} = SS_i - A_i,\qquad T_i = SE_i - A_i = W_{q,i} + S_i,\qquad \text{Idle}_i = SS_i - SE_{i-1} = \max(0,\ A_i - SE_{i-1})$$

Step by step:

| $i$ | Arrival $A_i$ | Server free at $SE_{i-1}$ | Start $SS_i=\max(A_i,SE_{i-1})$ | End $SE_i=SS_i+S_i$ |
|---|---|---|---|---|
| 1 | $0$ | $0$ | $\max(0,0)=0$ | $0+4=4$ |
| 2 | $0+3=3$ | $4$ | $\max(3,4)=4$ | $4+5=9$ |
| 3 | $3+2=5$ | $9$ | $\max(5,9)=9$ | $9+3=12$ |
| 4 | $5+5=10$ | $12$ | $\max(10,12)=12$ | $12+2=14$ |
| 5 | $10+1=11$ | $14$ | $\max(11,14)=14$ | $14+6=20$ |
| 6 | $11+4=15$ | $20$ | $\max(15,20)=20$ | $20+3=23$ |
| 7 | $15+6=21$ | $23$ | $\max(21,23)=23$ | $23+4=27$ |
| 8 | $21+2=23$ | $27$ | $\max(23,27)=27$ | $27+3=30$ |

**Hand-simulation table**

| Cust | IAT | Arrival | Service | Service start | Service end | Wait in queue | Time in system | Server idle |
|---|---|---|---|---|---|---|---|---|
| 1 | — | 0 | 4 | 0 | 4 | 0 | 4 | 0 |
| 2 | 3 | 3 | 5 | 4 | 9 | 1 | 6 | 0 |
| 3 | 2 | 5 | 3 | 9 | 12 | 4 | 7 | 0 |
| 4 | 5 | 10 | 2 | 12 | 14 | 2 | 4 | 0 |
| 5 | 1 | 11 | 6 | 14 | 20 | 3 | 9 | 0 |
| 6 | 4 | 15 | 3 | 20 | 23 | 5 | 8 | 0 |
| 7 | 6 | 21 | 4 | 23 | 27 | 2 | 6 | 0 |
| 8 | 2 | 23 | 3 | 27 | 30 | 4 | 7 | 0 |
| **Σ** | | | **30** | | | **21** | **51** | **0** |

Every customer after the first arrives before the previous service ends ($A_i < SE_{i-1}$ for $i \ge 2$), so the server is **never idle** between $t=0$ and $t=30$. Customer 1 arrives exactly when the clock starts, so there is no idle time before it either.

## (b) Performance measures

$$\bar W_q = \frac{\sum_i W_{q,i}}{8} = \frac{0+1+4+2+3+5+2+4}{8} = \frac{21}{8} = \mathbf{2.625\ min}$$

$$P(\text{wait}) = \frac{\text{number of customers with } W_{q,i} > 0}{8} = \frac{7}{8} = \mathbf{0.875}$$

(Only customer 1 does not wait.)

$$\bar T = \frac{\sum_i T_i}{8} = \frac{4+6+7+4+9+8+6+7}{8} = \frac{51}{8} = \mathbf{6.375\ min}\quad(=\bar W_q + \bar S = 2.625 + 3.75)$$

$$\rho = \frac{\text{total busy time}}{\text{total simulated time}} = \frac{\sum_i S_i}{SE_8 - 0} = \frac{30}{30} = \mathbf{1.0}$$

$\rho = 1$ only describes this short 30-minute horizon, where the server never got a break. It does not say the system is unstable in the long run. Over these 8 customers the offered load is (mean service 3.75) / (mean IAT $23/7 \approx 3.29$) $\approx 1.14$, so the queue was building up.

Extra measures (computed in the simulation, used in part c):

- Time-average number in queue: $L_q = \frac{1}{30}\int_0^{30} Q(t)\,dt = 21/30 = 0.700$
- Time-average number in system: $L = 51/30 = 1.700$
- Little's law check: $\lambda \bar W_q = (8/30)(2.625) = 0.700 = L_q$ ✓

## (c) Why mean queue length must be time-weighted

$Q(t)$ is a **continuous-time, piecewise-constant** process. It changes only at event epochs $t_0 < t_1 < \dots < t_K$ and stays constant between them. The quantity we want is the long-run average number in queue over time:

$$\hat L_q = \frac{1}{T}\int_0^T Q(t)\,dt = \frac{1}{T}\sum_{k} Q(t_k)\,(t_{k+1}-t_k)$$

i.e. each value of $Q$ is weighted by **how long** the system stays in that state. A simple event average $\frac{1}{K}\sum_k Q(t_k)$ weights each state by **how many events** happened in it instead. That is wrong for three reasons:

1. **Events are not evenly spaced in time.** Events bunch up in busy periods and are sparse in long quiet stretches, so the event average over-represents some states and under-represents others. In this problem, $Q=1$ holds for long stretches (e.g. 5 minutes, from 15 to 20) but counts as one sample, while the busy stretch 9–12 squeezes several events into a short time.
2. **The value depends on bookkeeping, not the system.** Simultaneous events (customer 6 departs and customer 8 arrives at $t=23$), or extra events that don't change $Q$, alter the event average even though the physical queue is unchanged. The time integral is unaffected because zero-length intervals contribute nothing.
3. **Event epochs are biased sampling points.** Just after an arrival the queue has gone up; just after a departure it has gone down. Sampling only at such moments does not give a representative snapshot of the queue. (Arrivals see time averages only under special conditions, such as PASTA for Poisson arrivals, and that applies to arrival epochs only.)

For these data the area under $Q(t)$ is

| Interval | [3,4) | [5,9) | [10,11) | [11,12) | [12,14) | [15,20) | [21,23) | [23,27) | elsewhere |
|---|---|---|---|---|---|---|---|---|---|
| $Q(t)$ | 1 | 1 | 1 | 2 | 1 | 1 | 1 | 1 | 0 |
| area | 1 | 4 | 1 | 2 | 2 | 5 | 2 | 4 | 0 |

$$\int_0^{30} Q\,dt = 21 = \sum_i W_{q,i}\quad\Rightarrow\quad \hat L_q = 21/30 = \mathbf{0.700}$$

The area equals the total waiting time: every customer-minute spent waiting adds exactly one unit of area. This is why the time-weighted $L_q$ satisfies Little's law ($L_q = \lambda W_q = 0.700$). The naive average of $Q$ over the 16 arrival and departure events is $9/16 = 0.5625$, which is about **20% too low** and breaks Little's law.

---

## Simulation

I wrote [`q1.py`](q1.py) as a proper **event-scheduling simulation**, so it generates the table itself instead of just looping over it:

- **Future event list (FEL):** a `heapq` priority queue of `(time, type, customer)` records. Only the first arrival is scheduled at the start. Each arrival schedules the *next* arrival (bootstrapping), and each service start schedules its own departure.
- **Events:** `ARR` (join the queue, or seize the server if it is idle) and `DEP` (free the server and start the head of the queue). On time ties a departure is processed before an arrival (`DEP=0 < ARR=1`), which is the usual convention. It is what happens at $t=23$.
- **Clock:** jumps from event to event, popping the earliest FEL record.
- **Statistics:** after each event the pair (clock, $Q$) is logged. $L_q$ is the exact area $\sum Q(t_k)(t_{k+1}-t_k)/T$, and the naive event average is printed next to it.

The simulation gives exactly the same values as my hand working in (a) and (b): waits `0 1 4 2 3 5 2 4`, $\bar W_q = 2.625$, $P(\text{wait}) = 0.875$, $\bar T = 6.375$, $\rho = 1.000$, idle time 0.

![Q(t) and Gantt timeline](outputs/q1_queue_timeline.png)

*Top: $Q(t)$ as a step function; the shaded area is 21 customer-minutes. The time-weighted mean (0.700) sits above the naive event mean (0.5625). Bottom: Gantt chart (grey = waiting, colour = in service). The server row has no gaps.*

### Console output

<!-- OUTPUT:START -->
```text
$ python q1_queue/q1.py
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
<!-- OUTPUT:END -->
