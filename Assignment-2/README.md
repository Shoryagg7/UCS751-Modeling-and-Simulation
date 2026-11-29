# UCS751 Assignment 2 — Inventory, RNG Testing, Variates, Automata, Output Analysis

For each question I worked out the answer by hand and then checked it with a Python simulation. Assignment sheet: [`Assignment-2.pdf`](Assignment-2.pdf).

| Q | Topic | Solution | Code |
|---|---|---|---|
| 1 | (M, N) periodic review inventory | [README](q1_inventory/README.md) | [q1.py](q1_inventory/q1.py) |
| 2 | Chi-square and runs up/down tests | [README](q2_rng_tests/README.md) | [q2.py](q2_rng_tests/q2.py) |
| 3 | Box–Muller, Poisson, Weibull, Erlang | [README](q3_variates/README.md) | [q3.py](q3_variates/q3.py) |
| 4 | Moore machine, Petri net properties, Nagel–Schreckenberg | [README](q4_automata_nasch/README.md) | [q4.py](q4_automata_nasch/q4.py) |
| 5 | Batch-means CI, antithetic variates, V&V | [README](q5_batch_av_vv/README.md) | [q5.py](q5_batch_av_vv/q5.py) |

## Answers

| Part | Answer |
|---|---|
| 1(a) | Orders: day 4 → 11 units (arrives day 6), day 8 → 8 (day 11), day 12 → 7 (day 13); lost sales 2, 1, 3 on days 5, 9, 10 |
| 1(b) | Avg ending inventory **46/12 = 3.833** · service level **26/32 = 0.8125** · cost 360 + 138 + 150 = **₹648** |
| 1(c) | Disadvantages (cost, time, expertise; can be reduced) vs limitations (estimates only, no optimisation, model-dependent; inherent) |
| 2(a) | O = 3, 5, 7, 5 → $\chi^2_0$ = **1.60 < 7.815**, uniformity not rejected |
| 2(b) | a = **10** runs, μ = 13, σ² = 3.2333 → $Z_0$ = **−1.668**, $\lvert Z_0\rvert$ < 1.96, independence not rejected |
| 3(a) | $Z_1$ = **−1.3471**, $Z_2$ = **−0.9787** → $X_1$ = **39.2232**, $X_2$ = **42.1702** |
| 3(b) | Products 0.45, 0.324, 0.2916, 0.16038 → **N = 3** |
| 3(c) | Weibull $X = \alpha[-\ln(1-U)]^{1/\beta}$ · Erlang $X = -\frac1\lambda\ln\prod_{i=1}^k U_i$ |
| 4(a) | States $q_0..q_{25}$ (credit), F = { $q_{20}$, $q_{25}$ }; ₹25 → pass + ₹5 change |
| 4(c) | v after the steps: (4, 3, 4) → (3, 3, 3) → (3, **2**, 3) → new cells **4, 7, 0** |
| 5(a) | $\bar Y$ = 3.1, S = 0.3024 → **[2.847, 3.353] min** |
| 5(b) | Var = (σ²/2)(1 + ρ); AV helps when ρ < 0, guaranteed for a response monotone in each input |

## Run

```bash
pip install -r requirements.txt
python run_all.py
```

`run_all.py` runs all five scripts (about 20 s). Each script saves its plots and `output.txt` in its `outputs/` folder. Seeds are fixed, so the results are the same on every run.
