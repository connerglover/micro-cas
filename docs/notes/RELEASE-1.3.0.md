# MicroCAS 1.3.0

**State:** released as v1.3.0. Host, native and hardware evidence: [STATUS.md](../STATUS.md). Run on a TI-84 EVO by the user on 2026-12-08, installed with the browser installer from a local copy of the release site: 20 inputs in three sessions passed (desolve with one and two conditions, logistic equations, integrals, inequalities, `|`, vectors, a mixed partial, a long session), each with its steps where offered. Reported as pass or fail, without timings or photos. A mixed partial is easiest to type as two nested derivative templates.

## Release notes

**New**

- **Inequalities.** `solve(x^2-5*x+6>0,x)` gives `x<2 or x>3`, and `solve(abs(x-2)<3,x)` gives
  `-1<x<5`. Two-sided input such as `solve(1<2*x+3<=7,x)` works too.
- **Differential equations as in class.** `desolve([dy/dt=1.2y(1-y),y(0)=0.1])` gives
  `y=1/(9*e^(-1.2*t)+1)`, solved for y, with steps: separate the variables, partial fractions, the
  constant, the sign. Linear equations show the integrating factor. A second condition finds an unknown
  rate: `desolve([dp/dt=k(600-p),p(0)=200,p(2)=500])` gives `p=600-400*2^(-t),k=ln(2)`.
  - *The function* can be any single letter: `dp/dt`, `dv/dt`, `p'`. The last argument (`,y`) is optional.
  - *The variable* is the one in `dy/dt`. With `y'` it is `t` when the line has a t and no x, else `x`.
  - `y(0)=3` is a condition, and `y(1-y)` and `k(600-p)` are products.
- **More steps.** Exponential equations, limits at infinity, changed bounds in definite integrals, and the
  derivative in `solve(diff(f,x)=0,x)`. [WORKSHEET-7.md](WORKSHEET-7.md) lists what to type in
  AP Calculus BC unit 7.
- **Substitution with `|`.** `x^2+y|x=3,y=1` gives `10`, and `diff(x^3,x)|x=2` gives `12`. Type `|`
  with 2nd MATH, then 8.
- **Vectors.** `[1,2,3]+[4,5,6]`, `2*[1,2]`, `dot`, `cross`, `norm`, `div` and `curl`. `integrate`,
  `sum`, `limit` and `taylor` of a vector work entry by entry.
- **Mixed partial derivatives.** `diff(x^2*y^3,x,y,2)` differentiates once by x and twice by y.
- **Algebra and calculus commands.** `tangent` (tangent line), `csquare` (complete the square), `quo`
  and `rem` (polynomial division).
- **Number functions.** `gcd lcm mod nCr nPr min max round re im conj arg`, anywhere in an expression.
- **More exact answers.** Equations with several logarithms or several angles, such as
  `solve(sin(2*x)=cos(x),x)`, and integrals such as `integrate(sin(x)/x,x,0,oo)` and
  `integrate(e^(-x^2),x,-oo,oo)`.
- **Names of other calculators.** `fnInt`, `nDeriv`, `arctan`, `root` and others are understood.

**Changed**

- A misspelled command says `Unknown function: sovle`. It was read as a product of letters before.
- A trigonometric equation says which period its list covers, for example `x in [0,2pi)`.
- Taylor polynomials print in rising powers of `x-a`.
- Long sessions need less memory. If memory still runs out, CAS restarts its engine by itself, keeps
  the history and the variables, and runs the command again.
- The new command words can no longer be names of your variables or functions (for example `dot`,
  `div`, `norm`, `rem`, `gcd`).

**Known limits**

- **Stored variables come first.** After `3=>y`, `diff(x^2*y,x,y)` means the third derivative and
  gives `0`. Use `purge(y)` first; then the answer is `2*x`.
- **Trigonometric equations list one period only**, with no general `+2*pi*n`.
- **Some inequalities are refused** with `Cannot solve`: trigonometric ones (`sin(x)>0`), ones with
  parameters (`a*x>1`) or with `floor`, `gcd`, `min` or `max`, and lists of inequalities.
- Conditions after `|` must be `name=value`; `|x>0` is refused. A substitution that is not safe says
  `Cannot substitute here`.
- A number function directly after a letter needs `*`: type `x*gcd(4,6)`.
- Inequalities, vector commands, `tangent`, `csquare`, `quo` and `rem` have no step-by-step working.
- `dy/dt` is a derivative only inside `desolve(`. Slope fields are not drawn.
- `integrate` and `diff` with decimals have no steps (fractions do), and the steps of improper integrals do
  not write the limit.
- In an exponent box the first `(` only opens the box. Type `2^((t-1)/4)` with both parentheses.
- The steps of `integrate(1/(x^4+1),x)` did not fit in memory on the EVO with 1.2.0. This has not been
  tried on the EVO again.

**Install:** use the browser installer ([INSTALL.md](../INSTALL.md)). It replaces 1.2.0 and all earlier
versions. The package has 37 packs in Archive and the program CAS in RAM: 38 files.

## Test on the EVO

### 1. PROBE8, before 1.3.0 is installed

PROBE8 measures how long one archived pack takes to load. The result decides whether packs can be
split further. It contains the pack sizes of **1.2.0**, so run it while 1.2.0 is still installed.

1. Quit CAS. Send `probe/PROBE8.py` to the calculator as a Python program.
2. Run `PROBE8` in the Python app. Photograph each page that ends with `-- pN: screenshot, key --`,
   then press a key. Two pages take up to 4 minutes; press no key while it works.
3. Before it writes the list `PROB8`, it asks: **ENTER** goes on, **CLEAR** skips that part. It does not
   touch L1 to L6.
4. The last page starts with `PROBE8 SUMMARY`. This is the most important photo.

If 1.3.0 is already installed, run it anyway and say so: the times are valid, but not the sizes beside
them. [probe/README.md](../../probe/README.md) explains every line.

### 2. Install and look

1. Install with the browser over 1.2.0. Note the installer's summary. The Python app must list one
   program, `CAS`.
2. Start CAS and note the start time. Type `2+3`, ENTER, and note the engine time.
3. **MODE**, then 4 (About) must show `MicroCAS 1.3.0 / TI-84 EVO`. Note the free heap.

### 3. Fifteen inputs

RAD mode, one session, in this order. The same terms in another order are correct.

| # | Input | Expected | Tests |
|---|---|---|---|
| 1 | `7-2*3+8/4^1` | `3` | keys |
| 2 | `1/3+1/6` | `1/2`, as a fraction | exact numbers |
| 3 | `solve(x^2-5*x+6>0,x)` | `x<2 or x>3` | inequality |
| 4 | `solve(x^2!=4,x)` | `x<-2 or -2<x<2 or x>2`, not cut off | long answer |
| 5 | `solve(sin(2*x)=cos(x),x)` | `pi/6, pi/2, 5*pi/6, 3*pi/2`, and `x in [0,2pi)` below | exact roots, period |
| 6 | `x^2+y\|x=3,y=1` | `10`; `\|` is 2nd MATH, 8 | substitution |
| 7 | `cross([1,2,3],[4,5,6])` | `[-3,6,-3]`; `[` is 2nd −, `]` is 2nd + | vectors |
| 8 | `curl([-y,x,0],[x,y,z])` | `[0,0,2]` | vector field |
| 9 | `diff(x^2*y^3,x,y,2)` | `12*x*y` | mixed partials |
| 10 | `tangent(x^2,x,1)` | `y=2*x-1` | classroom command |
| 11 | `quo(x^3-1,x-2,x)`, then `rem(x^3-1,x-2,x)` | `x^2+2*x+4`, then `7` | polynomial division |
| 12 | 2nd F1, then ALPHA ALPHA `n` `c` `r`, ENTER; fill in 5 and 2 | hints `Number of items n` and `Number chosen k`; `nCr(5,2)` is `10` | menu search, hints |
| 13 | `integrate(e^(-x^2),x,-oo,oo)` | `sqrt(pi)`; `oo` is in the More menu | new integral |
| 14 | `integrate(1/(2+cos(x)),x,0,2*pi)` | `2*sqrt(3)*pi/3` | heaviest old integral |
| 15 | `integrate(x*sin(x),x)`, then ENTER on the empty line | `sin(x)-x*cos(x)` `+ C`, then the steps | steps |

### 4. Differential equations

Quit and start CAS again. `desolve(` is F4, then 4. After each answer press ENTER on the empty line, page
through the steps with right, and go back with CLEAR. No line may be cut off or drawn over another.

| # | Input | Expected | Steps, first to last |
|---|---|---|---|
| 1 | `desolve([dv/dt=-2(v+17),v(0)=-47])` | `v=-30*e^(-2*t)-17` | 8: `Separate variables` ... `Sign from the condition: -`, `Solve for v` |
| 2 | `desolve([dp/dt=p/5*(1-p/100),p(0)=20])` | `p=100/(4*e^(-t/5)+1)` | 13: with `Partial fractions` and `Combine the logarithms`, to `Solve for p` |
| 3 | `desolve([dp/dt=k(600-p),p(0)=200,p(2)=500])` | `p=600-400*2^(-t),k=ln(2)` | 15: `Use the other condition` is 10, the last is `Put k back in` |
| 4 | `desolve([dy/dx=2y-4x,y(0)=0])` | `y=2*x-e^(2*x)+1` | 8: `Standard form`, `Integrating factor` ... `Divide by the factor` |
| 5 | `desolve([dy/dt=1.2y(1-y),y(0)=0.1])` | `y=1/(9*e^(-1.2*t)+1)` | 13, to `Solve for y` |
| 6 | `2*(3/2)^((t-1)/4)\|t=8`, then F5 | `4.066209016` as a decimal | none; tests the two `(` in the exponent box |

`Restarting engine...` followed by the right answer is not a failure, but note it.

### 5. One long session

Quit and start CAS again. Type all of these without quitting. This kind of session ran out of memory
most easily in 1.2.0.

| # | Input | Expected |
|---|---|---|
| 1 | `integrate(1/(x^2-1),x)` | `ln(abs((x-1)/(x+1)))/2` |
| 2 | `integrate(x^2*e^x,x)` | `x^2*e^x-2*x*e^x+2*e^x` |
| 3 | `integrate(1/(x^3+1),x)` | `sqrt(3)*atan(sqrt(3)*(2*x-1)/3)/3+ln(abs(x+1))/3-ln(abs(-x^2+x-1))/6` |
| 4 | `solve(abs(x-2)<3,x)` | `-1<x<5` |
| 5 | `integrate(1/(x*(x+1)^2),x)` | `1/(x+1)+ln(abs(x))-ln(abs(x+1))` |
| 6 | `integrate((x^2+1)/(x^3-x),x)` | `-ln(abs(x))+ln(abs(x+1))+ln(abs(x-1))` |
| 7 | ENTER on the empty line | the steps of 6; CLEAR goes back |
| 8 | `grad(x*y,[x,y])` | `[y,x]` |
| 9 | `integrate(1/(x^4-1),x)` | `-atan(x)/2-ln(abs(x+1))/4+ln(abs(x-1))/4` |
| 10 | `integrate(x/(x^2+1),x,0,1)` | `ln(2)/2` |
| 11 | `taylor(ln(x),x=1,3)` | `(x-1)-(x-1)^2/2+(x-1)^3/3+O((x-1)^4)` |
| 12 | `2+3` | `5`, with the whole history still there (press up) |

- `Restarting engine...` followed by the right answer is **not** a failure, but note the command and
  the time shown after `Restarted`.
- `Out of memory: restart CAS`, a wrong answer, a lost history or a Python error **is** a failure.
- At the end, open About again and note the free heap.

### What to send back

The EVO's OS version, the photos of PROBE8, the start and engine times, the free heap at the start and
at the end, and for each failure the input, the text on the screen and a photo.
