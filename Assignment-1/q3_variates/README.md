# Q3 — Non-Uniform Random Variate Generation  `[3 marks]`

[← back to index](../README.md) · code: [`q3.py`](q3.py) · output: [`outputs/output.txt`](outputs/output.txt)

## Question

Using the uniform stream $U = \lbrace 0.20,\ 0.75,\ 0.40,\ 0.85,\ 0.15\rbrace$:

**a)** *Inverse transform:* derive the generator for an Exponential distribution with mean 5 min ($\lambda = 0.2$/min) and generate 3 inter-arrival times from $U_1, U_2, U_3$.
**b)** *Composition:* 65% of tickets are standard, with time $\sim U[2,6]$; 35% are complex, with time $\sim$ Exponential(mean 10). Generate one service time from $(U_4, U_5)$.
**c)** *Acceptance–rejection:* generate from $f(x) = 3x^2$ on $[0,1]$ with proposal $g(x) = 1$. Find the tightest $c$ and the expected number of uniforms per accepted variate.

**Convention used throughout:** $X = F^{-1}(U)$ exactly, i.e. $X = -\beta\ln(1-U)$ for an exponential with mean $\beta$. The equivalent shortcut $X = -\beta\ln U$ (valid because $1-U$ is also $U(0,1)$) is shown alongside for reference, but the answers use $\ln(1-U)$ in both (a) and (b).

---

## (a) Inverse transform — Exponential(mean 5)

PDF and CDF with $\lambda = 1/5 = 0.2$:

$$f(x) = \lambda e^{-\lambda x},\qquad F(x) = 1 - e^{-\lambda x},\quad x \ge 0$$

Set $U = F(X)$ and solve for $X$:

$$U = 1 - e^{-\lambda X}\ \Rightarrow\ e^{-\lambda X} = 1 - U\ \Rightarrow\ X = -\frac{1}{\lambda}\ln(1-U) = \boxed{-5\ln(1-U)}$$

This works because $P(X \le x) = P(F^{-1}(U) \le x) = P(U \le F(x)) = F(x)$.

| $i$ | $U_i$ | $1-U_i$ | $X_i = -5\ln(1-U_i)$ | *alt.* $-5\ln U_i$ |
|---|---|---|---|---|
| 1 | 0.20 | 0.80 | $-5(-0.22314) =$ **1.1157 min** | 8.0472 |
| 2 | 0.75 | 0.25 | $-5(-1.38629) =$ **6.9315 min** | 1.4384 |
| 3 | 0.40 | 0.60 | $-5(-0.51083) =$ **2.5541 min** | 4.5815 |

The resulting arrival clock times are $1.1157,\ 8.0472,\ 10.6013$ min. (Under the shortcut convention the three IATs would be 8.0472, 1.4384 and 4.5815. Both are valid exponential variates; they are just different realisations.)

## (b) Composition — mixed ticket types

The service-time density is a mixture:

$$f(x) = 0.65\,f_1(x) + 0.35\,f_2(x),\qquad f_1 = U[2,6] = \tfrac14\ \text{on } [2,6],\qquad f_2(x) = \tfrac{1}{10}e^{-x/10}$$

**Algorithm** (the first uniform picks the component, the second generates from it):

1. If $U_4 \le 0.65$: standard ticket, $X = 2 + 4U_5$ (inverse transform of $U[2,6]$).
2. Else: complex ticket, $X = -10\ln(1-U_5)$ (inverse transform of Exp(mean 10)).

**Generation:** $U_4 = 0.85 > 0.65$, so this is a **complex** ticket:

$$X = -10\ln(1 - 0.15) = -10\ln(0.85) = -10(-0.162519) = \mathbf{1.6252\ min}$$

(With the $-10\ln U$ convention this would be $-10\ln 0.15 = 18.9712$ min. If $U_4$ had been $\le 0.65$ the answer would have been $2 + 4(0.15) = 2.6$ min.) The mixture mean is $0.65 \times 4 + 0.35 \times 10 = 6.1$ min.

## (c) Acceptance–rejection for $f(x) = 3x^2$ on $[0,1]$

**Tightest constant.** We need $f(x) \le c\,g(x)$ for all $x \in [0,1]$, with $g(x) = 1$:

$$c = \max_{0 \le x \le 1}\frac{f(x)}{g(x)} = \max_{0 \le x \le 1} 3x^2 = 3 \quad(\text{at } x = 1)\qquad\Rightarrow\qquad \mathbf{c = 3}$$

Any $c < 3$ would violate $f \le cg$ near $x = 1$; any larger $c$ only wastes trials.

**Algorithm**

1. Generate $Y = U_1 \sim g = U(0,1)$ and an independent $U_2 \sim U(0,1)$.
2. If $U_2 \le \dfrac{f(Y)}{c\,g(Y)} = \dfrac{3Y^2}{3} = Y^2$, **accept** $X = Y$; otherwise **reject** and return to step 1.

**Efficiency.** The acceptance probability per trial is

$$P(\text{accept}) = \int_0^1 P\big(U_2 \le y^2\big)\,g(y)\,dy = \int_0^1 y^2\,dy = \frac13 = \frac1c$$

The number of trials $N$ until the first acceptance is Geometric($p = 1/c$):

$$E[N] = c = \mathbf{3\ \text{trials per accepted variate}},\qquad \text{Var}(N) = \frac{1-p}{p^2} = 6$$

Each trial consumes **two** uniforms ($U_1$ for the candidate, $U_2$ for the test), so

$$E[\text{uniforms per accepted variate}] = 2c = \mathbf{6}$$

| quantity | value |
|---|---|
| tightest bound $c$ | **3** |
| acceptance probability $1/c$ | 0.3333 |
| expected trials (proposals) per accepted variate | **$c = 3$** |
| expected uniforms per accepted variate | **$2c = 6$** |

*Trace with the given stream* (pairs $(U_1,U_2)$, $(U_3,U_4)$):
$(0.20, 0.75)$: $0.75 \le 0.20^2 = 0.04$? No, **reject**. $(0.40, 0.85)$: $0.85 \le 0.16$? No, **reject**. $U_5$ is left over and the stream runs out before any acceptance, which shows how costly a 1-in-3 acceptance rate is. (For this $f$, inverse transform $X = U^{1/3}$ would need just 1 uniform per variate; A–R is shown here as the general technique.)

---

## Simulation

[`q3.py`](q3.py) implements the three generators (`expo`, `composition`, `accept_reject`), first reproduces every hand value above, then draws **100,000 samples from each** (seed 751) and runs a KS test against the true CDF:

| Generator | True CDF used in KS |
|---|---|
| Exponential(mean 5) | $1 - e^{-x/5}$ |
| Composition | $0.65\,\text{clip}\big(\frac{x-2}{4},0,1\big) + 0.35\,(1-e^{-x/10})$ |
| A–R | $x^3$ on $[0,1]$ |

All three are consistent with their target distributions (KS $p$-values 0.19, 0.35 and 0.78; sample means 4.978 / 6.074 / 0.7498 vs 5 / 6.1 / 0.75).

**A–R efficiency** (counted trial by trial in a sequential loop): **299,307 trials for 100,000 acceptances**

- empirical acceptance rate **0.3341** (theory $1/c = 0.3333$)
- **trials per acceptance 2.9931** (theory $c = 3$)
- **uniforms per acceptance 5.9861** (theory $2c = 6$)

"Trials per acceptance" (the expected number of *proposals*, $= c$) and "uniforms per acceptance" (the *random-number cost*, $= 2c$ because each proposal uses two uniforms) are reported separately, so the two are not confused.

![Histograms vs PDFs](outputs/q3_histograms.png)

![Acceptance-rejection geometry](outputs/q3_accept_reject.png)

*A–R geometry: points $(Y, cU_2)$ are uniform on the $1 \times 3$ box; those under $f(x) = 3x^2$ (area 1 of the box's 3) are accepted.*

### Console output

<!-- OUTPUT:START -->
```text
$ python q3_variates/q3.py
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
<!-- OUTPUT:END -->
