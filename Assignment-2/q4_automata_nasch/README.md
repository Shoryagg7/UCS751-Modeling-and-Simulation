# Q4 — Finite Automata, Petri Net Properties, Traffic CA

**Question.** (a) DFA / Moore machine for a ₹20 parking-pass machine that accepts ₹5 and ₹10 coins (with change if ₹25 is inserted). (b) Define k-boundedness/safeness, liveness and deadlock; distinguish concurrency from conflict. (c) One Nagel–Schreckenberg step on a 12-cell ring, $v_{max} = 4$, $p = 0.25$, cars at cells 1, 5, 9 with $v = 3, 2, 4$; only car 2 dawdles. Why is randomisation needed for phantom jams?

## (a) Parking-pass Moore machine

States record the credit inserted so far; the output depends only on the state (Moore).

$M = (Q, \Sigma, \delta, q_0, F)$ with
- $Q = \lbrace q_0, q_5, q_{10}, q_{15}, q_{20}, q_{25}\rbrace$
- $\Sigma = \lbrace 5, 10\rbrace$ (coins)
- $q_0$ = start
- $F = \lbrace q_{20}, q_{25}\rbrace$ (pass dispensed)

As a Moore machine, add the output alphabet $\Delta = \lbrace$no pass, pass + ₹0 change, pass + ₹5 change$\rbrace$ and the output function $\lambda : Q \to \Delta$. After dispensing, the machine starts a new transaction, so $q_{20}$ and $q_{25}$ behave like $q_0$ on the next coin.

| State | Credit | δ(·, ₹5) | δ(·, ₹10) | Output λ | Change |
|---|---|---|---|---|---|
| $q_0$ | 0 | $q_5$ | $q_{10}$ | no pass | 0 |
| $q_5$ | 5 | $q_{10}$ | $q_{15}$ | no pass | 0 |
| $q_{10}$ | 10 | $q_{15}$ | $q_{20}$ | no pass | 0 |
| $q_{15}$ | 15 | $q_{20}$ | $q_{25}$ | no pass | 0 |
| $q_{20}$ ∈ F | 20 → reset | $q_5$ | $q_{10}$ | **pass** | **0** |
| $q_{25}$ ∈ F | 25 → reset | $q_5$ | $q_{10}$ | **pass** | **₹5** |

```mermaid
stateDiagram-v2
    [*] --> q0
    q0 --> q5: 5
    q0 --> q10: 10
    q5 --> q10: 5
    q5 --> q15: 10
    q10 --> q15: 5
    q10 --> q20: 10
    q15 --> q20: 5
    q15 --> q25: 10
    q20 --> q5: 5
    q20 --> q10: 10
    q25 --> q5: 5
    q25 --> q10: 10
```

₹25 can only be reached as 15 + 10 (from $q_{15}$). It is the only overpayment, so the change is always 0 or ₹5.

## (b) Behavioural properties

- **k-bounded:** no place ever holds more than $k$ tokens in any reachable marking ($M(p) \le k$ for all $p$ and all $M \in R(M_0)$). **Safe** = 1-bounded. Boundedness means finite buffers and no overflow.
- **Live:** from every reachable marking, every transition can still eventually fire. Nothing in the system becomes permanently impossible.
- **Deadlock:** a reachable marking in which **no** transition is enabled, so the system is stuck. A live net is deadlock-free, but a deadlock-free net need not be live.
- **Concurrency vs conflict:** two transitions enabled in $M$ are **concurrent** if firing one does not disable the other (they need disjoint tokens, $M \ge Pre(t_1) + Pre(t_2)$), so they can fire in any order or together. They are in **conflict** if they compete for the same token(s) (a shared input place with too few tokens): firing one disables the other, so a choice must be made.

## (c) Nagel–Schreckenberg step

Gap = empty cells to the car in front (on the ring): car 1 → car 2: $5 - 1 - 1 = 3$; car 2 → car 3: 3; car 3 → car 1: $(1 + 12) - 9 - 1 = 3$.

| Car | x | v | 1. Accelerate $\min(v+1, 4)$ | 2. Brake $\min(v, \text{gap})$ | 3. Randomise | 4. Move $(x+v) \bmod 12$ |
|---|---|---|---|---|---|---|
| 1 | 1 | 3 | 4 | min(4, 3) = 3 | 3 | **4** |
| 2 | 5 | 2 | 3 | min(3, 3) = 3 | 3 − 1 = **2** (dawdles) | **7** |
| 3 | 9 | 4 | 4 | min(4, 3) = 3 | 3 | (9 + 3) mod 12 = **0** |

```
t   : . 3 . . . 2 . . . 4 . .      (digit = speed, cells 0..11)
t+1 : 3 . . . 3 . . 2 . . . .
```

**Why randomisation is essential.** Without step 3 the model is deterministic: below the critical density every car settles at $v_{max}$ and flow stays smooth forever, so jams never form on their own. Random dawdling models imperfect human driving (late reaction, over-braking, slow acceleration). One car slowing slightly forces the car behind to brake, which brakes harder than needed, and so on. The disturbance grows and travels **backwards** as a jam with no cause such as an accident or bottleneck: a **phantom jam**. Randomisation also lowers the maximum flow and gives a realistic fundamental diagram.

## Simulation

[`q4.py`](q4.py):
- **Moore machine:** enumerates all 8 coin sequences that end in a pass and asserts that each ends in $q_{20}$/$q_{25}$ with change = total − 20.
- **Petri net checker:** a reachability/coverability BFS reports boundedness, liveness and deadlock:
  - mutex net: safe, live, deadlock-free;
  - two processes taking two locks in opposite order: **deadlock** when each holds one lock;
  - producer–consumer: **unbounded**;
  - 3-slot buffer: 3-bounded and live.

  It also classifies enabled pairs at a marking as concurrent or in conflict.
- **NaSch:** reproduces the step above (cars at 4, 7, 0). On a 200-cell ring at density 0.16 ($v_{max} = 5$): $p = 0$ gives free flow at mean speed 5.0, while $p = 0.25$ gives mean speed 3.19 with backward-moving jams. Maximum flow falls from 0.83 to 0.52.

![nasch](outputs/q4_nasch.png)

<!-- OUTPUT:START -->
<details>
<summary>Console output of <code>python q4.py</code></summary>

```text
Q4  (a) Moore machine for the Rs 20 parking-pass machine

 state  credit  on Rs5  on Rs10   output  change
    q0       0      q5      q10  no pass       0
    q5       5     q10      q15  no pass       0
   q10      10     q15      q20  no pass       0
   q15      15     q20      q25  no pass       0
   q20       0      q5      q10     PASS       0
   q25       0      q5      q10     PASS       5

All coin sequences that end in a pass: 8
       5+5+5+5 = 20 -> q20, pass, change 0
      5+5+5+10 = 25 -> q25, pass, change 5
        5+5+10 = 20 -> q20, pass, change 0
        5+10+5 = 20 -> q20, pass, change 0
       5+10+10 = 25 -> q25, pass, change 5
        10+5+5 = 20 -> q20, pass, change 0
       10+5+10 = 25 -> q25, pass, change 5
         10+10 = 20 -> q20, pass, change 0
Every sequence ends in q20 or q25 with change = total - 20 (asserted)

(b) Behavioural properties checked by reachability / coverability analysis
  Mutex (A1)                : 3 markings, 1-bounded (safe), live, deadlock-free
  Two locks, opposite order : 6 markings, 1-bounded (safe), NOT live (non-live: A_get1, A_get2, A_rel, B_get2, B_get1, B_rel), deadlock at [(0, 1, 0, 0, 1, 0, 0, 0)]
  Producer-consumer         : UNBOUNDED (marking (1, 1, 1) strictly covers ancestor (1, 0, 1))
  Shared buffer (k = 3)     : 4 markings, 3-bounded, live, deadlock-free

  Concurrency vs conflict at M = [1, 1, 1] (t1: p1->p2, t2: p2->p1, t3: p3->p1, t4: p3->p2)
    t1, t2: concurrent
    t1, t3: concurrent
    t1, t4: concurrent
    t2, t3: concurrent
    t2, t4: concurrent
    t3, t4: CONFLICT

(c) Nagel-Schreckenberg, L = 12, vmax = 4, p = 0.25 (only car 2 dawdles)
 car   x   v  1 accel  gap  2 brake  3 random         4 move
   1   1   3        4    3        3         3 (1+3) mod 12 = 4
   2   5   2        3    3        3         2 (5+2) mod 12 = 7
   3   9   4        4    3        3         3 (9+3) mod 12 = 0
  t   : . 3 . . . 2 . . . 4 . .   (cells 0..11, digit = speed)
  t+1 : 3 . . . 3 . . 2 . . . .
  ring L = 200, density 0.16, vmax = 5, p = 0.0: mean speed (t >= 100) = 5.000, stopped cars per step = 0.00
  ring L = 200, density 0.16, vmax = 5, p = 0.25: mean speed (t >= 100) = 3.186, stopped cars per step = 4.59
  fundamental diagram p = 0.0: max flow 0.830 at density 0.17
  fundamental diagram p = 0.25: max flow 0.515 at density 0.11

Saved outputs/q4_nasch.png
```

</details>
<!-- OUTPUT:END -->

---
[← back to index](../README.md) · code: [`q4.py`](q4.py) · output: [`outputs/output.txt`](outputs/output.txt)
