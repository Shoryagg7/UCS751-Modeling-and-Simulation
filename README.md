# UCS751 — Modeling and Simulation

| | |
|---|---|
| **Name** | Shorya Gupta |
| **Subgroup** | 4Q18 |

My assignment solutions for UCS751. Every question has a full written answer (tables, derivations, proofs) and a Python simulation that checks the numbers and produces the plots.

## Assignments

| # | Topics | Questions |
|---|---|---|
| [**Assignment 1**](Assignment-1/README.md) | Discrete-event simulation · LCGs and RANDU · inverse transform, composition, acceptance–rejection · Petri nets and Rule 90 · run length, warm-up bias, PERT, CRN | [Q1](Assignment-1/q1_queue/README.md) · [Q2](Assignment-1/q2_lcg/README.md) · [Q3](Assignment-1/q3_variates/README.md) · [Q4](Assignment-1/q4_petri_ca/README.md) · [Q5](Assignment-1/q5_experiments/README.md) |
| [**Assignment 2**](Assignment-2/README.md) | (M, N) inventory · chi-square and runs tests · Box–Muller, Poisson, Weibull, Erlang · Moore machine, Petri net properties, Nagel–Schreckenberg traffic · batch means, antithetic variates, V&V | [Q1](Assignment-2/q1_inventory/README.md) · [Q2](Assignment-2/q2_rng_tests/README.md) · [Q3](Assignment-2/q3_variates/README.md) · [Q4](Assignment-2/q4_automata_nasch/README.md) · [Q5](Assignment-2/q5_batch_av_vv/README.md) |

## Structure

```
Assignment-N/
├── README.md          summary of all answers
├── Assignment-N.pdf   question paper
├── run_all.py         runs every question
├── requirements.txt   numpy, scipy, matplotlib
└── qK_<topic>/
    ├── qK.py          simulation
    ├── README.md      question, full working, results, plots
    └── outputs/       plots (PNG) and console output
```

## Running

```bash
cd Assignment-1          # or Assignment-2
pip install -r requirements.txt
python run_all.py
```

Requires Python 3 with NumPy, SciPy and Matplotlib only. All simulations use fixed seeds, so every number in the READMEs is reproducible.
