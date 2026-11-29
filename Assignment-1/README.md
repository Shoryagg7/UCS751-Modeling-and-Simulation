# UCS751: Modeling and Simulation — Assignment 1

Each question has a complete written solution (hand-calculation tables, derivations, proofs, explanations) **and** a Python simulation that recomputes and checks every numerical part. Every number below was produced by the scripts in this repo and checked against the hand working.

The assignment sheet is in [`Assignment-1.pdf`](Assignment-1.pdf).

| Q | Topic | Written answer + results | Code |
|---|---|---|---|
| 1 | Discrete-event simulation of a single-server queue | [q1_queue/README.md](q1_queue/README.md) | [q1.py](q1_queue/q1.py) |
| 2 | LCG, Hull–Dobell, KS test, RANDU | [q2_lcg/README.md](q2_lcg/README.md) | [q2.py](q2_lcg/q2.py) |
| 3 | Inverse transform, composition, acceptance–rejection | [q3_variates/README.md](q3_variates/README.md) | [q3.py](q3_variates/q3.py) |
| 4 | Petri nets (mutual exclusion) and Rule 90 cellular automaton | [q4_petri_ca/README.md](q4_petri_ca/README.md) | [q4.py](q4_petri_ca/q4.py) |
| 5 | Run length, warm-up bias, PERT merge bias, CRN | [q5_experiments/README.md](q5_experiments/README.md) | [q5.py](q5_experiments/q5.py) |

## Summary of final answers

| Part | Answer |
|---|---|
| **1(a)** | Arrivals 0, 3, 5, 10, 11, 15, 21, 23 · start 0, 4, 9, 12, 14, 20, 23, 27 · end 4, 9, 12, 14, 20, 23, 27, 30 · wait 0, 1, 4, 2, 3, 5, 2, 4 · time in system 4, 6, 7, 4, 9, 8, 6, 7 · server idle 0 throughout |
| **1(b)** | $\bar W_q = 21/8 =$ **2.625 min** · $P(\text{wait}) = 7/8 =$ **0.875** · $\bar T = 51/8 =$ **6.375 min** · $\rho = 30/30 =$ **1.0** |
| **1(c)** | $Q(t)$ is piecewise constant, so $L_q = \frac1T\int Q\,dt = 21/30 =$ **0.700** (matches Little's law $\lambda W_q$); the naive event average 9/16 = 0.5625 is about 20% low |
| **2(a)** | Full period 16: $\gcd(5,16)=1$ ✓ · $2 \mid 8$ ✓ · $4 \mid 16 \Rightarrow 4 \mid 8$ ✓ |
| **2(b)** | X = 0, 5, 2, 7, 4, 9, 6, 11 → R = **0.0000, 0.3125, 0.1250, 0.4375, 0.2500, 0.5625, 0.3750, 0.6875** |
| **2(c)** | $D^+ = 0.5625$, $D^- = 0$, $D =$ **0.5625 < 0.565**, so **fail to reject $H_0$** (borderline: margin 0.0025, $p = 0.0505$; low power with N = 5) |
| **2(d)** | RANDU: $X_{k+2} = 6X_{k+1} - 9X_k \bmod 2^{31}$, so all triples lie on **15 planes**. It passes 1-D KS/χ² but fails 3-D tests |
| **3(a)** | $X = -5\ln(1-U)$ → **1.1157, 6.9315, 2.5541 min** (alt. $-5\ln U$: 8.0472, 1.4384, 4.5815) |
| **3(b)** | $U_4 = 0.85 > 0.65$ → complex → $-10\ln(1-0.15) =$ **1.6252 min** (alt. $-10\ln 0.15 = 18.9712$) |
| **3(c)** | **c = 3**; accept if $U_2 \le U_1^2$; **3 trials = 6 uniforms** per accepted variate (simulated: 2.993 trials, 5.986 uniforms) |
| **4(a)** | $M_0 = (1,0,1,0,1)$; P-invariant $y = (0,1,0,1,1)$ gives $M(A_{cs}) + M(B_{cs}) + M(mutex) = 1$, so **never both in CS** (BFS: 3 reachable markings, assertion passes) |
| **4(b)** | DFA product needs $2^n$ global states; the Petri net needs $2n+1$ places and $2n$ transitions |
| **4(c)** | t1 = **[0,0,0,1,0,1,0,0,0]** · t2 = **[0,0,1,0,0,0,1,0,0]** · t3 = **[0,1,0,1,0,1,0,1,0]**; in-place updating gives [0,0,0,1,1,1,1,1,1] at t1 (wrong) |
| **5(a)** | $n = (1.96 \cdot 620/80)^2 = 230.74$ → **231 total runs (191 more)**; half-width $\propto 1/\sqrt n$ (simulated slope −0.51) |
| **5(b)** | M/M/1, ρ = 0.9, $W_q = 9$: no deletion is biased by up to −34%; replication–deletion 9.04 and batch means 9.04 (mean of 100 estimates each), coverage 94–97% |
| **5(c)** | PERT $E[T] = 12.17$ vs Monte Carlo **13.62** (merge-event bias). CRN variance of the difference: independent 14.28 · **synchronised 7.37 (−48%)** · single stream 10.23 |

## How to run

```bash
pip install -r requirements.txt
python run_all.py
```

`run_all.py` runs the five scripts in order (about 20 s in total) and prints every result summary. Each script saves its plots as PNG files, and `run_all.py` saves the console summary to `outputs/output.txt`, both in the question's `outputs/` folder. Every script can also be run on its own, e.g. `python q2_lcg/q2.py`. All random numbers come from fixed seeds, so the output is identical on every run.

Requirements: Python 3 with `numpy`, `scipy`, `matplotlib` only (tested with Python 3.14, NumPy 2.5, SciPy 1.18, Matplotlib 3.11).

## Repository layout

```
Assignment-1/
├── README.md              # this index
├── Assignment-1.pdf       # assignment sheet
├── requirements.txt       # numpy, scipy, matplotlib
├── run_all.py             # runs every script, saves outputs
├── q1_queue/              # heapq event-scheduling DES, Q(t), Gantt chart
│   ├── q1.py  README.md  outputs/
├── q2_lcg/                # LCG class, KS by hand + scipy, RANDU planes
│   ├── q2.py  README.md  outputs/
├── q3_variates/           # inverse transform, composition, A-R + KS checks
│   ├── q3.py  README.md  outputs/
├── q4_petri_ca/           # incidence matrix, P-invariants, reachability BFS, Rule 90
│   ├── q4.py  README.md  outputs/
└── q5_experiments/        # square-root law, Welch / R-D / batch means, PERT MC, CRN
    ├── q5.py  README.md  outputs/
```
