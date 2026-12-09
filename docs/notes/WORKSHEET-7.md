# AP Calculus BC unit 7 and methods of integration: what to type

Use RAD mode. Type the line, press **ENTER** for the answer, and press **ENTER** again on the empty line
for the steps. In the steps, right is the next page and **CLEAR** goes back.

- `desolve(` is number 4 of the More menu (F4). `oo` (infinity) and `limit(` are in the menus too.
- `y'=...` also works, but `dy/dt` says which letter is the variable. Without it the variable is `t` when the
  line has a t and no x, and `x` otherwise. Any single letter can be the function: `dp/dt`, `dv/dt`, `dN/dt`.
- Put the equation and its conditions in one list: `desolve([equation,condition])`.
- `dy/dt` is a derivative only inside `desolve(`.

| Problem | Type | Answer | Steps |
|---|---|---|---|
| Growth or decay, rate unknown, two values | `desolve([dy/dt=k*y,y(1)=2,y(5)=3])` | `y=2*(3/2)^((t-1)/4),k=ln(3/2)/4` | separate, integrate, C, then k |
| Value of that answer at a time | `2*(3/2)^((t-1)/4)\|t=8`, then F5 for a decimal | `4.066...` | none: one substitution |
| Approach to a limit (heating, cooling, populations) | `desolve([dp/dt=k(600-p),p(0)=200])` | `p=600-400*e^(-k*t)` | separate, logarithm, sign, solve for p |
| The same with a second value | `desolve([dp/dt=k(600-p),p(0)=200,p(2)=500])` | `p=600-400*2^(-t),k=ln(2)` | the same, then k |
| Falling object, negative start | `desolve([dv/dt=-2(v+17),v(0)=-47])` | `v=-30*e^(-2*t)-17` | the sign comes from the condition |
| Logistic | `desolve([dp/dt=p/5*(1-p/100),p(0)=20])` | `p=100/(4*e^(-t/5)+1)` | partial fractions, logarithms, solve for p |
| Logistic with decimals | `desolve([dy/dt=1.2y(1-y),y(0)=0.1])` | `y=1/(9*e^(-1.2*t)+1)` | the same, with fractions |
| Where logistic growth is fastest | `solve(diff(1.2y(1-y),y)=0,y)` | `y=0.5` | the derivative, then the equation |
| Separable, with t on the right | `desolve([dy/dt=y/5*(1-t/10),y(0)=3])` | `y=3*e^(t/5-t^2/100)` | separate, integrate, C |
| Separable, with a square | `desolve([dy/dx=x/y,y(0)=-3])` | `y=-sqrt(x^2+9)` | the branch comes from the condition |
| Linear, not separable | `desolve([dy/dx=2y-4x,y(0)=0])` | `y=2*x-e^(2*x)+1` | integrating factor |
| Which line `y=2x+b` is a solution | `solve(diff(2x+b,x)=2(2x+b)-4x,b)` | `b=1` | the derivative, then the equation |
| Long-term value | `limit(100/(4*e^(-t/5)+1),t,oo)` | `100` | limit of the exponent |
| When a value is reached | `solve(-30*e^(-2*t)-17=-20,t)` | `t=ln(10)/2` | isolate the exponential, take ln |
| Integration by parts | `integrate(x*e^(2x),x)` | `x*e^(2*x)/2-e^(2*x)/4` `+ C` | u, dv, du, v |
| Partial fractions | `integrate(1/((x-1)(x+3)),x)` | `ln(abs(x-1))/4-ln(abs(x+3))/4` `+ C` | A and B, then each integral |
| Substitution in a definite integral | `integrate(sqrt(x)/sqrt(1-x),x,0,1/2)` | `(pi-2)/4` | the new bounds are shown: `2*integrate(sin(w)^2,w,0,pi/4)` |
| No antiderivative: F(5)-F(1) | `integrate(cos(x^2),x,1,5)` | `-0.29305747150381` | says that the value is numerical |

## Watch out for

- **Exponents.** The first `(` in an empty exponent box only opens the box, so `(t-1)/4` becomes
  `2^(t-1)/4`. Type the exponent with both parentheses, as it is printed: `2^((t-1)/4)`. Press right to
  leave the box.
- **A limit with an unknown k** stays as typed, because CAS does not know the sign of k. Use the answer
  that has the value of k in it.
- **Speed** is an absolute value. Solve for the signed velocity (`=-20`): `abs(...)=20` gives an answer
  without steps.
- **`integrate` and `diff` with decimals** give no steps. Type fractions: `1/5` for `0.2`.
- **Improper integrals** are right, but the steps do not write the limit. Add it on paper.

## Not covered

- Slope fields and sketches of solution curves: CAS does not draw.
- Arguments in words, for example that a solution has a maximum because `g'(0)=0` and `g''(0)<0`. CAS gives
  the numbers (`diff(2x-e^(2x)+1,x,2)|x=0` is `-4`); the reasoning from the differential equation is yours.

`tests/test_worksheet7.py` checks the answers and the titles of the steps.
