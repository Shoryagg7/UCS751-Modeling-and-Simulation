# Q4 — Petri Nets and Cellular Automata  `[3 marks]`

[← back to index](../README.md) · code: [`q4.py`](q4.py) · output: [`outputs/output.txt`](outputs/output.txt)

## Question

**a)** Processes A and B compete for one shared resource controlled by a mutex place. Give the formal 5-tuple $PN = (P, T, F, W, M_0)$, construct the incidence matrix $A$, and use a place invariant to prove that both can never be in their critical sections at the same time.
**b)** Explain why Petri nets scale better than DFAs for modelling $n$ concurrent processes.
**c)** Rule 90 CA: $s(i,t+1) = s(i-1,t) \oplus s(i+1,t)$, periodic boundaries, 9 cells, initial state $[0,0,0,0,1,0,0,0,0]$. Trace $t = 1, 2, 3$, and explain why synchronous updates need double-buffering.

---

## (a) Mutual exclusion Petri net

```mermaid
flowchart LR
    Ai(("A_idle ●")) --> Ae["A_enter"] --> Ac(("A_cs")) --> Ax["A_exit"] --> Ai
    Bi(("B_idle ●")) --> Be["B_enter"] --> Bc(("B_cs")) --> Bx["B_exit"] --> Bi
    M(("mutex ●")) --> Ae
    M --> Be
    Ax --> M
    Bx --> M
```

Each process cycles idle → enter → critical section → exit → idle. `enter` also consumes the single mutex token, and `exit` returns it.

**Formal 5-tuple** $PN = (P, T, F, W, M_0)$:

- $P = \lbrace A_{idle},\ A_{cs},\ B_{idle},\ B_{cs},\ mutex\rbrace$ (places)
- $T = \lbrace A_{enter},\ A_{exit},\ B_{enter},\ B_{exit}\rbrace$ (transitions)
- $F \subseteq (P \times T) \cup (T \times P)$ (arcs):

  $F = \lbrace (A_{idle}, A_{enter}),\ (mutex, A_{enter}),\ (A_{enter}, A_{cs}),\ (A_{cs}, A_{exit}),\ (A_{exit}, A_{idle}),\ (A_{exit}, mutex),$
  $\quad\ \ (B_{idle}, B_{enter}),\ (mutex, B_{enter}),\ (B_{enter}, B_{cs}),\ (B_{cs}, B_{exit}),\ (B_{exit}, B_{idle}),\ (B_{exit}, mutex)\rbrace$
- $W : F \to \mathbb{N}^+$, with $W(f) = 1$ for every arc (an ordinary net)
- $M_0 = (A_{idle}, A_{cs}, B_{idle}, B_{cs}, mutex) = (1, 0, 1, 0, 1)$: both processes idle, resource free.

**Incidence matrix** $A = A^+ - A^-$ (Post − Pre), rows = places, columns = transitions; $A[p,t]$ is the net change of tokens in $p$ when $t$ fires:

| $A$ | $A_{enter}$ | $A_{exit}$ | $B_{enter}$ | $B_{exit}$ |
|---|---|---|---|---|
| $A_{idle}$ | −1 | +1 | 0 | 0 |
| $A_{cs}$ | +1 | −1 | 0 | 0 |
| $B_{idle}$ | 0 | 0 | −1 | +1 |
| $B_{cs}$ | 0 | 0 | +1 | −1 |
| $mutex$ | −1 | +1 | −1 | +1 |

**State equation.** If a firing sequence $\sigma$ leads from $M_0$ to $M$, and $\vec\sigma \in \mathbb{N}^{|T|}$ counts how often each transition fires, then

$$M = M_0 + A\,\vec\sigma$$

**Place invariant.** A vector $y \in \mathbb{Z}^{|P|}$ with $y^{T}A = 0$ is a P-invariant. Multiplying the state equation by $y^T$:

$$y^{T}M = y^{T}M_0 + \underbrace{y^{T}A}_{=0}\,\vec\sigma = y^{T}M_0\qquad\text{for every reachable } M$$

So the weighted token count $y^TM$ never changes. $\text{rank}(A) = 2$ (columns $A_{exit} = -A_{enter}$, $B_{exit} = -B_{enter}$), so the left null space has dimension $5 - 2 = 3$. A basis of non-negative invariants:

| $y$ (order $A_{idle}, A_{cs}, B_{idle}, B_{cs}, mutex$) | invariant | meaning |
|---|---|---|
| $y_1 = (1,1,0,0,0)$ | $M(A_{idle}) + M(A_{cs}) = 1$ | A is in exactly one local state |
| $y_2 = (0,0,1,1,0)$ | $M(B_{idle}) + M(B_{cs}) = 1$ | B is in exactly one local state |
| $y_3 = (0,1,0,1,1)$ | $M(A_{cs}) + M(B_{cs}) + M(mutex) = 1$ | **mutual exclusion** |

Check $y_3^TA = 0$ column by column:
$A_{enter}: (+1) + (-1) = 0$; $A_{exit}: (-1) + (+1) = 0$; $B_{enter}: (+1) + (-1) = 0$; $B_{exit}: (-1) + (+1) = 0$. ✓

**Proof of mutual exclusion.** For every reachable marking $M$,

$$M(A_{cs}) + M(B_{cs}) + M(mutex) = y_3^TM_0 = 0 + 0 + 1 = 1$$

Token counts are non-negative integers, so $M(A_{cs}) + M(B_{cs}) \le 1 - M(mutex) \le 1$. Both critical sections would need $M(A_{cs}) = M(B_{cs}) = 1$, giving a sum of 2, which is impossible. **Therefore A and B can never be in their critical sections simultaneously.** $\blacksquare$

The proof never enumerates states: it is one line of linear algebra, and it holds for every reachable marking. That matters for part (b).

## (b) Why Petri nets scale better than DFAs

A DFA has **one global state** at a time. To model $n$ concurrent processes with a DFA you must build the **product automaton**: its states are all tuples of local states, so $|Q| = \prod_i |Q_i| = k^n$ for $k$ local states each. With $k = 2$ (idle/cs) that is $2^n$ states, and every interleaving of independent moves needs its own explicit transitions. Adding one process doubles the model, which is the **state-space explosion**.

A Petri net instead represents **distributed, local state**: each process has its own places, a transition touches only its own input and output places, and the global state is simply the marking (token distribution). Concurrency is native: independent transitions are enabled together without enumerating their interleavings. The net's **size grows linearly**: for $n$ processes sharing one mutex there are $2n + 1$ places, $2n$ transitions and $6n$ arcs. Properties can be proven **structurally** from the $(2n+1) \times 2n$ incidence matrix (e.g. the invariant $\sum_j M(P_{j,cs}) + M(mutex) = 1$ proves mutual exclusion for any $n$) without building the state space. Petri nets also compose: adding a process adds a fixed-size subnet plus arcs to the shared place.

| $n$ | DFA states $2^n$ | PN places $2n+1$ | PN transitions $2n$ |
|---|---|---|---|
| 2 | 4 | 5 | 4 |
| 5 | 32 | 11 | 10 |
| 10 | 1,024 | 21 | 20 |
| 20 | 1,048,576 | 41 | 40 |
| 50 | $1.13 \times 10^{15}$ | 101 | 100 |

(A PN's *reachability graph* can still be large, but the *model* stays small and many questions are answered without exploring it.)

## (c) Rule 90 cellular automaton

$s(i, t+1) = s(i-1, t) \oplus s(i+1, t)$, cells $i = 0..8$, periodic: $s(-1) \equiv s(8)$, $s(9) \equiv s(0)$.

**$t = 0 \to 1$** (only cell 4 is 1, so cells 3 and 5 each have exactly one live neighbour):

| $i$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| $s(i-1,0)$ | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| $s(i+1,0)$ | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| $s(i,1)$ = XOR | 0 | 0 | 0 | **1** | 0 | **1** | 0 | 0 | 0 |

**$t = 1 \to 2$**: $s(2) = s(1)\oplus s(3) = 0\oplus1 = 1$; $s(4) = s(3)\oplus s(5) = 1\oplus1 = 0$; $s(6) = s(5)\oplus s(7) = 1\oplus0 = 1$; all others 0.
**$t = 2 \to 3$**: $s(1) = 0\oplus1 = 1$; $s(3) = s(2)\oplus s(4) = 1\oplus0 = 1$; $s(5) = s(4)\oplus s(6) = 0\oplus1 = 1$; $s(7) = s(6)\oplus s(8) = 1\oplus0 = 1$.

| $t$ | state |
|---|---|
| 0 | `[0, 0, 0, 0, 1, 0, 0, 0, 0]` |
| 1 | **`[0, 0, 0, 1, 0, 1, 0, 0, 0]`** |
| 2 | **`[0, 0, 1, 0, 0, 0, 1, 0, 0]`** |
| 3 | **`[0, 1, 0, 1, 0, 1, 0, 1, 0]`** |

This is the start of the Sierpiński (Pascal's triangle mod 2) pattern. At $t = 4$ the pattern reaches cells 0 and 8, and after that it wraps round the periodic ring.

**Why double-buffering?** A CA is **synchronous**: every cell at $t+1$ must be computed from the *complete old* configuration at $t$. If we overwrite cells in place while sweeping left to right, then when cell $i$ is updated its left neighbour $i-1$ already holds its **$t+1$ value**, so the rule actually evaluated is $s(i-1, t+1) \oplus s(i+1, t)$, a different (sequential, order-dependent) dynamical system. Concretely, at $t = 0 \to 1$: cell 3 becomes 1; then cell 4 reads the *new* $s(3) = 1$ and computes $1 \oplus 0 = 1$, although the correct value is $0 \oplus 0 = 0$. The error then cascades round the ring:

| $t$ | correct (two buffers) | in-place sweep (wrong) |
|---|---|---|
| 1 | `[0,0,0,1,0,1,0,0,0]` | `[0,0,0,1,1,1,1,1,1]` |
| 2 | `[0,0,1,0,0,0,1,0,0]` | `[1,1,0,1,0,1,0,1,0]` |
| 3 | `[0,1,0,1,0,1,0,1,0]` | `[1,1,0,0,1,1,0,0,1]` |

The fix is to keep two arrays: read only from `old`, write only to `new`, then swap (`old, new = new, old`). This keeps the update order-independent, which is also what makes CAs easy to parallelise. In NumPy, `np.roll(s, 1) ^ np.roll(s, -1)` builds a new array, so it is double-buffered automatically.

---

## Simulation

What I did in [`q4.py`](q4.py):

1. **Net construction** (`mutex_net(n)`) builds the Pre/Post matrices for $n$ processes; the incidence matrix is `A = post - pre`.
2. **Invariants:** `rank(A) = 2`, `scipy.linalg.null_space(A.T)` gives a 3-D left null space. A 0/1 search over $y$ with `y @ A == 0` returns the minimal semi-positive invariants $y_1, y_2, y_3$ above, each checked to lie in the numerical null space (residual about $10^{-16}$).
3. **Reachability graph (BFS):** 3 markings, $M_0=(1,0,1,0,1)$, $M_1=(0,1,1,0,0)$ (A in CS), $M_2=(1,0,0,1,0)$ (B in CS), with 4 arcs. The script **asserts** that no reachable marking has $A_{cs}=B_{cs}=1$ and that $A_{cs}+B_{cs}+mutex=1$ everywhere.
4. **Random token game:** 20,000 firings, choosing uniformly among the enabled transitions: A in CS 25.3% of steps, B 24.7%, mutex free 50.0%, **0 steps with both in CS**.
5. **State-space growth (b):** for $n = 1..12$ a BFS on the net *without* the mutex counts exactly $2^n$ reachable markings (the DFA product states), against $2n+1$ places. With the mutex the reachable set is only $n+1$.
6. **Rule 90:** a double-buffered `rule90` and a deliberately wrong `rule90_inplace`. Both traces are printed and match the tables above. The space-time diagrams are below.

![State-space explosion](outputs/q4_state_space.png)

![Rule 90](outputs/q4_rule90.png)

*Left: the 9-cell ring for 12 steps (the pattern hits the edges at $t = 4$ and then wraps round). Middle: a double-buffered 129-cell run gives the Sierpiński triangle. Right: the same rule updated in place gives a completely different, wrong pattern.*

### Console output

<!-- OUTPUT:START -->
```text
$ python q4_petri_ca/q4.py
Q4  (a) Petri net for mutual exclusion of processes A and B

P  = ['A_idle', 'A_cs', 'B_idle', 'B_cs', 'mutex']
T  = ['A_enter', 'A_exit', 'B_enter', 'B_exit']
F  = [('A_idle', 'A_enter'), ('mutex', 'A_enter'), ('A_enter', 'A_cs'), ('A_cs', 'A_exit'), ('A_exit', 'A_idle'), ('A_exit', 'mutex'), ('B_idle', 'B_enter'), ('mutex', 'B_enter'), ('B_enter', 'B_cs'), ('B_cs', 'B_exit'), ('B_exit', 'B_idle'), ('B_exit', 'mutex')]
W  = 1 for every arc in F
M0 = {'A_idle': 1, 'A_cs': 0, 'B_idle': 1, 'B_cs': 0, 'mutex': 1}

Incidence matrix A = Post - Pre (rows = places, cols = transitions):
          A_enter   A_exit  B_enter   B_exit
A_idle         -1        1        0        0
A_cs            1       -1        0        0
B_idle          0        0       -1        1
B_cs            0        0        1       -1
mutex          -1        1       -1        1
rank(A) = 2  ->  dim of left null space = 3
Orthonormal basis of {y : y^T A = 0} (scipy.linalg.null_space):
[[ 0.7858  0.4024  0.1917 -0.1917 -0.3835]
 [-0.0864 -0.6805  0.2971 -0.2971 -0.5941]
 [ 0.      0.     -0.7071 -0.7071  0.    ]]
Minimal semi-positive P-invariants (0/1 search, y^T A = 0):
  y = [0 0 1 1 0]  ->  B_idle + B_cs = y^T M0 = 1   (in null space: residual 3.8e-16)
  y = [0 1 0 1 1]  ->  A_cs + B_cs + mutex = y^T M0 = 1   (in null space: residual 7.7e-16)
  y = [1 1 0 0 0]  ->  A_idle + A_cs = y^T M0 = 1   (in null space: residual 5.0e-16)

Reachability graph: 3 markings, 4 arcs
  marking order: ['A_idle', 'A_cs', 'B_idle', 'B_cs', 'mutex']
  M0 = (1, 0, 1, 0, 1)
  M1 = (0, 1, 1, 0, 0)
  M2 = (1, 0, 0, 1, 0)
  M0 --A_enter--> M1
  M0 --B_enter--> M2
  M1 --A_exit--> M0
  M2 --B_exit--> M0
ASSERT passed: no reachable marking has A_cs = B_cs = 1;  A_cs + B_cs + mutex = 1 everywhere

Random token game: 20,000 firings (uniform choice among enabled transitions)
  firings: {'A_enter': 5052, 'A_exit': 5052, 'B_enter': 4948, 'B_exit': 4948}
  fraction of steps with A in CS = 0.253, B in CS = 0.247, mutex free = 0.500
  steps with both in CS = 0

(b) State-space growth for n concurrent 2-state processes
  n  DFA states 2^n  BFS reachable (no mutex)  PN places 2n+1  PN transitions 2n  reachable w/ mutex
  1               2                         2               3                  2                   2
  2               4                         4               5                  4                   3
  3               8                         8               7                  6                   4
  4              16                        16               9                  8                   5
  5              32                        32              11                 10                   6
  6              64                        64              13                 12                   7
  7             128                       128              15                 14                   8
  8             256                       256              17                 16                   9
  9             512                       512              19                 18                  10
 10            1024                      1024              21                 20                  11
 11            2048                      2048              23                 22                  12
 12            4096                      4096              25                 24                  13
 20       1.049e+06                                        41                 40
 50       1.126e+15                                       101                100

(c) Rule 90, 9 cells, periodic boundaries
  t    double-buffered (correct)     in-place left-to-right (wrong)
  0    [0, 0, 0, 0, 1, 0, 0, 0, 0]        [0, 0, 0, 0, 1, 0, 0, 0, 0]
  1    [0, 0, 0, 1, 0, 1, 0, 0, 0]        [0, 0, 0, 1, 1, 1, 1, 1, 1]
  2    [0, 0, 1, 0, 0, 0, 1, 0, 0]        [1, 1, 0, 1, 0, 1, 0, 1, 0]
  3    [0, 1, 0, 1, 0, 1, 0, 1, 0]        [1, 1, 0, 0, 1, 1, 0, 0, 1]
Hand-check t=1, cell 3: s(2,0) XOR s(4,0) = 0 XOR 1 = 1
In-place: after writing cell 3 := 1, cell 4 reads the NEW s(3) = 1: 1 XOR s(5)=0 -> 1 (should be 0 XOR 0 = 0)

Saved outputs/q4_state_space.png, outputs/q4_rule90.png
```
<!-- OUTPUT:END -->
