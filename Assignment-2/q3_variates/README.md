# Q3 — Special and Transformation Methods for Variates

**Question.** $U = \lbrace 0.25, 0.60, 0.45, 0.72, 0.90, 0.55\rbrace$.
(a) Box–Muller with $U_1, U_2$, scaled to $N(50, 64)$. (b) One Poisson($\alpha = 1.5$) variate starting from $U_3$ ($e^{-1.5} = 0.2231$). (c) Weibull inverse transform; Erlang-$k$ with a single logarithm.

## (a) Box–Muller

$$Z_1 = \sqrt{-2\ln U_1}\,\cos(2\pi U_2),\qquad Z_2 = \sqrt{-2\ln U_1}\,\sin(2\pi U_2)$$

- $\sqrt{-2\ln 0.25} = \sqrt{2.772589} = 1.665109$
- $2\pi(0.60) = 3.769911$ rad $= 216°$, so $\cos = -0.809017$ and $\sin = -0.587785$

$$Z_1 = 1.665109 \times (-0.809017) = \mathbf{-1.3471},\qquad Z_2 = 1.665109 \times (-0.587785) = \mathbf{-0.9787}$$

Scale with $\mu = 50$, $\sigma = \sqrt{64} = 8$, using $X = \mu + \sigma Z$:

$$X_1 = 50 + 8(-1.3471) = \mathbf{39.2232},\qquad X_2 = 50 + 8(-0.9787) = \mathbf{42.1702}$$

## (b) Poisson by multiplying uniforms

$N$ is the smallest $n$ such that $U_1 U_2 \cdots U_{n+1} < e^{-\alpha} = 0.2231$ (equivalently, the number of exponential inter-arrival times that fit in one hour).

| n | U | running product | vs 0.2231 | action |
|---|---|---|---|---|
| 0 | 0.45 | 0.45000 | ≥ | n = 1 |
| 1 | 0.72 | 0.32400 | ≥ | n = 2 |
| 2 | 0.90 | 0.29160 | ≥ | n = 3 |
| 3 | 0.55 | 0.16038 | < | **accept** |

$$\mathbf{N = 3}\ \text{arrivals in the hour (4 uniforms used)}$$

## (c) Weibull and Erlang

**Weibull.** Set $U = F(X) = 1 - e^{-(X/\alpha)^\beta}$ and solve:

$$e^{-(X/\alpha)^\beta} = 1 - U \ \Rightarrow\ (X/\alpha)^\beta = -\ln(1-U) \ \Rightarrow\ \boxed{X = \alpha\,[-\ln(1-U)]^{1/\beta}}$$

($1-U$ may be replaced by $U$.) Example: $\alpha = 2,\ \beta = 1.5,\ U = 0.25$ gives $X = 0.8716$.

**Erlang-$k$ by convolution.** An Erlang-$k$ variable is the sum of $k$ independent exponentials with rate $\lambda$, and each is $-\frac{1}{\lambda}\ln U_i$. Since a sum of logs is the log of the product:

$$X = \sum_{i=1}^{k}\Big(-\frac1\lambda \ln U_i\Big) = \boxed{-\frac1\lambda \ln\Big(\prod_{i=1}^{k} U_i\Big)}$$

This needs $k$ uniforms but only **one** logarithm, which saves $k-1$ costly log calls. Example: $k = 3$, $\lambda = 2$, using $U_3..U_5$: $X = -\frac12\ln(0.45 \cdot 0.72 \cdot 0.90) = 0.6162$.

## Simulation

[`q3.py`](q3.py) reproduces every value above, then draws 200,000 variates per method:

| Generator | sample mean (true) | check |
|---|---|---|
| Box–Muller $N(50, 64)$ | 50.013 (50), sd 8.001 (8) | KS $p = 0.65$; corr$(Z_1, Z_2) = 0.0007$ |
| Poisson(1.5) | 1.498 (1.5), var 1.499 | χ² $p = 0.52$; 2.498 uniforms per variate (theory $\alpha + 1$) |
| Weibull(2, 1.5) | 1.806 (1.806) | KS $p = 0.98$ |
| Erlang-3, $\lambda = 2$ | 1.502 (1.5) | KS $p = 0.21$; equals the 3-log version to $10^{-15}$ |

![variates](outputs/q3_variates.png)

<!-- OUTPUT:START -->
<details>
<summary>Console output of <code>python q3.py</code></summary>

```text
Q3  U = [0.25, 0.6, 0.45, 0.72, 0.9, 0.55] 

(a) Box-Muller with U1 = 0.25, U2 = 0.60
  R = sqrt(-2 ln 0.25) = sqrt(2.772589) = 1.665109
  theta = 2 pi (0.60) = 3.769911 rad = 216 deg; cos = -0.809017, sin = -0.587785
  Z1 = -1.3471,  Z2 = -0.9787
  X = 50 + 8Z:  X1 = 39.2232,  X2 = 42.1702

(b) Poisson(1.5) by multiplying uniforms from U3; stop when product < e^-1.5 = 0.2231
  n = 0: U = 0.45, product = 0.45000 >= 0.2231 -> n = n + 1
  n = 1: U = 0.72, product = 0.32400 >= 0.2231 -> n = n + 1
  n = 2: U = 0.90, product = 0.29160 >= 0.2231 -> n = n + 1
  n = 3: U = 0.55, product = 0.16038 < 0.2231 -> accept N = 3
  N = 3  (4 uniforms used)

(c) Weibull X = alpha (-ln(1-U))^(1/beta);  Erlang-k X = -(1/lambda) ln(U1 U2 ... Uk)
  example alpha = 2, beta = 1.5 with U1 = 0.25: X = 2 (-ln 0.75)^(2/3) = 0.8716
  example Erlang-3, lambda = 2 with U3..U5: X = -(1/2) ln(0.45 x 0.72 x 0.90) = 0.6162

Simulation (seed 42)
  Box-Muller N(50, 64)   mean  50.0127 (true 50.0000)  sd 8.0013 (true 8.0000)  KS p = 0.652
  Weibull(2, 1.5)        mean   1.8058 (true 1.8055)  sd 1.2270 (true 1.2259)  KS p = 0.980
  Erlang-3, lambda = 2   mean   1.5016 (true 1.5000)  sd 0.8711 (true 0.8660)  KS p = 0.214
  Box-Muller corr(Z1, Z2) = +0.0007
  Poisson(1.5): mean 1.4984, var 1.4992 (both 1.5); chi-square p = 0.515
  average uniforms per Poisson variate = 2.4984 (theory alpha + 1 = 2.5)
  Erlang: one log per variate vs 3 logs (sum of exponentials): max difference 1.8e-15

Saved outputs/q3_variates.png
```

</details>
<!-- OUTPUT:END -->

---
[← back to index](../README.md) · code: [`q3.py`](q3.py) · output: [`outputs/output.txt`](outputs/output.txt)
