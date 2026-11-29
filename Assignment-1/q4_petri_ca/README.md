# Q4 — Petri Nets and Cellular Automata

**Question.** (a) Mutex Petri net for processes A and B: give the 5-tuple and incidence matrix, and prove mutual exclusion with a place invariant. (b) Why Petri nets scale better than DFAs. (c) Rule 90 on 9 cells (periodic), starting from `[0,0,0,0,1,0,0,0,0]`: give $t = 1..3$, and explain double-buffering.

## (a) Mutual exclusion

```mermaid
flowchart LR
    Ai(("A_idle ●")) --> Ae["A_enter"] --> Ac(("A_cs")) --> Ax["A_exit"] --> Ai
    Bi(("B_idle ●")) --> Be["B_enter"] --> Bc(("B_cs")) --> Bx["B_exit"] --> Bi
    M(("mutex ●")) --> Ae
    M --> Be
    Ax --> M
    Bx --> M
```

- $P = \lbrace A_{idle}, A_{cs}, B_{idle}, B_{cs}, mutex\rbrace$
- $T = \lbrace A_{enter}, A_{exit}, B_{enter}, B_{exit}\rbrace$
- $F$ = the 12 arcs shown in the diagram
- $W \equiv 1$
- $M_0 = (1, 0, 1, 0, 1)$

| $A$ = Post − Pre | $A_{enter}$ | $A_{exit}$ | $B_{enter}$ | $B_{exit}$ |
|---|---|---|---|---|
| $A_{idle}$ | −1 | +1 | 0 | 0 |
| $A_{cs}$ | +1 | −1 | 0 | 0 |
| $B_{idle}$ | 0 | 0 | −1 | +1 |
| $B_{cs}$ | 0 | 0 | +1 | −1 |
| $mutex$ | −1 | +1 | −1 | +1 |

**Proof.** Every reachable marking satisfies $M = M_0 + A\vec\sigma$. If $y^TA = 0$, then $y^TM = y^TM_0$ for all reachable $M$.

Take $y = (0, 1, 0, 1, 1)$. Its products with the columns of $A$ are $(+1 - 1),\ (-1 + 1),\ (+1 - 1),\ (-1 + 1)$, all 0. So

$$M(A_{cs}) + M(B_{cs}) + M(mutex) = y^TM_0 = 1$$

Tokens are non-negative integers, so $M(A_{cs}) + M(B_{cs}) \le 1$: **A and B are never in their critical sections together.** $\blacksquare$

The other invariants, $(1,1,0,0,0)$ and $(0,0,1,1,0)$, show that each process is always in exactly one state.

## (b) State-space explosion

A DFA has a single global state. Modelling $n$ concurrent processes therefore needs the **product** automaton, with $k^n$ states ($2^n$ for idle/cs), plus explicit transitions for every interleaving.

A Petri net keeps state **local**: each process has its own places, and the global state is just the token distribution. The model grows **linearly**: $2n + 1$ places and $2n$ transitions. Properties such as mutual exclusion can be proven from the incidence matrix without enumerating states.

| n | 2 | 5 | 10 | 20 | 50 |
|---|---|---|---|---|---|
| DFA states $2^n$ | 4 | 32 | 1,024 | 1,048,576 | $1.1 \times 10^{15}$ |
| PN places $2n+1$ | 5 | 11 | 21 | 41 | 101 |

## (c) Rule 90

$s(i, t+1) = s(i-1, t) \oplus s(i+1, t)$

| t | state |
|---|---|
| 0 | `[0,0,0,0,1,0,0,0,0]` |
| 1 | **`[0,0,0,1,0,1,0,0,0]`** (cells 3 and 5: 0 ⊕ 1 = 1; cell 4: 0 ⊕ 0 = 0) |
| 2 | **`[0,0,1,0,0,0,1,0,0]`** |
| 3 | **`[0,1,0,1,0,1,0,1,0]`** |

**Double-buffering:** all cells must update from the *old* state at the same time. If I overwrite the array while sweeping left to right, cell $i$ reads the *new* value of cell $i-1$. For example, cell 4 at $t = 1$ would read the new $s(3) = 1$ and compute $1 \oplus 0 = 1$ instead of 0, which gives `[0,0,0,1,1,1,1,1,1]`. Reading from one array and writing to a second avoids this.

## Simulation

[`q4.py`](q4.py):
- **Invariants:** builds $A$ with NumPy and finds rank 2, so the left null space is 3-dimensional (`scipy.linalg.null_space`). The three invariants above are the minimal non-negative ones.
- **Reachability BFS:** 3 markings; the script **asserts** that $A_{cs} = B_{cs} = 1$ never happens.
- **Random firing:** 20,000 random firings, 0 violations.
- **Part (b):** a BFS counts exactly $2^n$ markings for $n \le 12$ independent processes.
- **Rule 90:** prints the correct and the in-place traces, and plots both.

![state space](outputs/q4_state_space.png)
![rule 90](outputs/q4_rule90.png)

<!-- OUTPUT:START -->
<details>
<summary>Console output of <code>python q4.py</code></summary>

```text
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

</details>
<!-- OUTPUT:END -->

---
[← back to index](../README.md) · code: [`q4.py`](q4.py) · output: [`outputs/output.txt`](outputs/output.txt)
