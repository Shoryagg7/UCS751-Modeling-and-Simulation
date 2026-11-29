# UCS751 Assignment 1 — DES, RNGs, Variates, Petri Nets, Experiment Design

For each question I worked out the answer by hand and then checked it with a Python simulation. Assignment sheet: [`Assignment-1.pdf`](Assignment-1.pdf).

| Q | Topic | Solution | Code |
|---|---|---|---|
| 1 | Single-server queue (event-driven DES) | [README](q1_queue/README.md) | [q1.py](q1_queue/q1.py) |
| 2 | LCG, Hull–Dobell, KS test, RANDU | [README](q2_lcg/README.md) | [q2.py](q2_lcg/q2.py) |
| 3 | Inverse transform, composition, acceptance–rejection | [README](q3_variates/README.md) | [q3.py](q3_variates/q3.py) |
| 4 | Petri net mutual exclusion, Rule 90 CA | [README](q4_petri_ca/README.md) | [q4.py](q4_petri_ca/q4.py) |
| 5 | Run length, warm-up bias, PERT, CRN | [README](q5_experiments/README.md) | [q5.py](q5_experiments/q5.py) |

## Answers

| Part | Answer |
|---|---|
| 1(a) | Start 0, 4, 9, 12, 14, 20, 23, 27 · end 4, 9, 12, 14, 20, 23, 27, 30 · wait 0, 1, 4, 2, 3, 5, 2, 4 · in system 4, 6, 7, 4, 9, 8, 6, 7 · idle 0 |
| 1(b) | $\bar W_q$ = **2.625 min** · P(wait) = **0.875** · $\bar T$ = **6.375 min** · ρ = **1.0** |
| 1(c) | Time-weighted $L_q$ = 21/30 = **0.700** (naive event average 0.5625 is wrong) |
| 2(a) | Full period: gcd(5, 16) = 1, 2 divides 8, 4 divides 8 |
| 2(b) | **0.0000, 0.3125, 0.1250, 0.4375, 0.2500, 0.5625, 0.3750, 0.6875** |
| 2(c) | D = **0.5625 < 0.565** → fail to reject $H_0$ (borderline) |
| 2(d) | RANDU triples lie on **15 planes** although it passes 1-D tests |
| 3(a) | **1.1157, 6.9315, 2.5541 min** |
| 3(b) | Complex ticket → **1.6252 min** |
| 3(c) | **c = 3**; 3 trials = **6 uniforms** per accepted variate |
| 4(a) | Invariant $A_{cs} + B_{cs} + mutex = 1$ → never both in CS |
| 4(b) | DFA $2^n$ states vs Petri net $2n + 1$ places |
| 4(c) | **[0,0,0,1,0,1,0,0,0] · [0,0,1,0,0,0,1,0,0] · [0,1,0,1,0,1,0,1,0]** |
| 5(a) | **231 runs** (191 more) |
| 5(b) | Replication–deletion: independent but wasteful · batch means: efficient but autocorrelated |
| 5(c) | PERT 12.17 vs Monte Carlo **13.62** · CRN with synchronised streams cuts variance by **48%** |

## Run

```bash
pip install -r requirements.txt
python run_all.py
```

`run_all.py` runs all five scripts (about 20 s). Each script saves its plots and `output.txt` in its `outputs/` folder. Seeds are fixed, so the results are the same on every run.
