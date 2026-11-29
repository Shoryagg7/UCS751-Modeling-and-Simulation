# Q3 — Non-Uniform Random Variate Generation

**Question.** $U = \lbrace 0.20, 0.75, 0.40, 0.85, 0.15\rbrace$. (a) Inverse transform for Exponential(mean 5); three IATs from $U_1..U_3$. (b) Composition: 65% $U[2,6]$, 35% Exponential(mean 10); one service time from $(U_4, U_5)$. (c) Acceptance–rejection for $f(x) = 3x^2$ on $[0,1]$ with $g(x) = 1$: tightest $c$ and the expected uniforms per variate.

I use $X = F^{-1}(U)$ exactly, i.e. $-\beta\ln(1-U)$, in both (a) and (b). The equivalent shortcut $-\beta\ln U$ is shown for reference.

## (a) Inverse transform

$$F(x) = 1 - e^{-0.2x} = U \ \Rightarrow\ \boxed{X = -5\ln(1-U)}$$

| i | $U_i$ | $X_i = -5\ln(1-U_i)$ | alt. $-5\ln U_i$ |
|---|---|---|---|
| 1 | 0.20 | $-5\ln 0.80 =$ **1.1157** | 8.0472 |
| 2 | 0.75 | $-5\ln 0.25 =$ **6.9315** | 1.4384 |
| 3 | 0.40 | $-5\ln 0.60 =$ **2.5541** | 4.5815 |

## (b) Composition

$f(x) = 0.65\,f_{U[2,6]}(x) + 0.35\,f_{Exp(10)}(x)$. If $U_4 \le 0.65$ the ticket is standard and $X = 2 + 4U_5$; otherwise $X = -10\ln(1 - U_5)$.

$U_4 = 0.85 > 0.65$, so the ticket is **complex**:

$$X = -10\ln(0.85) = \mathbf{1.6252\ min}\quad(\text{alt. } -10\ln 0.15 = 18.9712)$$

## (c) Acceptance–rejection

$$c = \max_{[0,1]}\frac{f(x)}{g(x)} = 3x^2\big|_{x=1} = \mathbf{3}$$

**Algorithm:** take $Y = U_1$ and accept it if $U_2 \le f(Y)/(c\,g(Y)) = Y^2$; otherwise repeat. $P(\text{accept}) = \int_0^1 y^2\,dy = 1/3$, so the number of trials is Geometric(1/3):

$$E[\text{trials}] = c = \mathbf{3},\qquad E[\text{uniforms}] = 2c = \mathbf{6}\ (\text{two uniforms per trial})$$

With the given stream, both pairs $(0.20, 0.75)$ and $(0.40, 0.85)$ are rejected ($0.75 > 0.04$, $0.85 > 0.16$).

## Simulation

[`q3.py`](q3.py) reproduces the values above and draws 100,000 samples from each generator. All three pass a KS test against the true distribution ($p$ = 0.19, 0.35, 0.78).

A–R used 299,307 trials for 100,000 acceptances:
- acceptance rate **0.3341** (theory 1/3);
- **2.993 trials** per accepted variate (theory 3);
- **5.986 uniforms** per accepted variate (theory 6).

![histograms](outputs/q3_histograms.png)
![A-R](outputs/q3_accept_reject.png)

<!-- OUTPUT:START -->
<details>
<summary>Console output of <code>python q3.py</code></summary>

```text
Q3  Non-uniform random variate generation, U = [0.2, 0.75, 0.4, 0.85, 0.15] 

(a) Exponential(mean 5) by inverse transform, X = -5 ln(1-U)   [alt: X = -5 ln U]
  U1 = 0.20:  X = -5 ln(0.80) = -5(-0.22314) = 1.1157   [alt -5 ln(0.20) = 8.0472]
  U2 = 0.75:  X = -5 ln(0.25) = -5(-1.38629) = 6.9315   [alt -5 ln(0.75) = 1.4384]
  U3 = 0.40:  X = -5 ln(0.60) = -5(-0.51083) = 2.5541   [alt -5 ln(0.40) = 4.5815]
  arrival clock times: [ 1.1157  8.0472 10.6013]

(b) Composition: P(standard)=0.65 -> U[2,6];  P(complex)=0.35 -> Exp(mean 10)
  U4 = 0.85 > 0.65 -> complex ticket
  service time = -10 ln(1-U5) = -10 ln(0.85) = -10(-0.162519) = 1.6252 min   [alt -10 ln(0.15) = 18.9712]

(c) Acceptance-rejection for f(x) = 3x^2 on [0,1], g(x) = 1
  c = max f(x)/g(x) = f(1) = 3;  accept Y=U1 if U2 <= f(U1)/(c g(U1)) = U1^2
  P(accept) = 1/c = 0.3333;  E[trials] = c = 3;  E[uniforms] = 2c = 6
  Trace with the given stream (pairs (U1,U2),(U3,U4)):
    (U1, U2) = (0.20, 0.75): U2 <= U1^2 = 0.0400? -> reject
    (U3, U4) = (0.40, 0.85): U4 <= U3^2 = 0.1600? -> reject

Simulation: 100,000 samples per generator (seed 751)
generator              sample mean  true mean     KS D  p-value
Exponential(mean 5)         4.9781     5.0000  0.00343    0.191  consistent
Composition                 6.0743     6.1000  0.00295    0.349  consistent
A-R  f(x)=3x^2              0.7498     0.7500  0.00209    0.776  consistent

A-R efficiency: 299,307 trials for 100,000 acceptances
  acceptance rate          = 0.3341  (theory 1/c = 0.3333)
  trials per acceptance    = 2.9931  (theory c = 3)
  uniforms per acceptance  = 5.9861  (theory 2c = 6)

Saved outputs/q3_histograms.png, outputs/q3_accept_reject.png
```

</details>
<!-- OUTPUT:END -->

---
[← back to index](../README.md) · code: [`q3.py`](q3.py) · output: [`outputs/output.txt`](outputs/output.txt)
