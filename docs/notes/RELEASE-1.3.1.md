# MicroCAS 1.3.1

**State:** released from `main` as tag v1.3.1 (2026-12-24): the work of `int/131` (2026-12-10) and of `main`
(2026-12-23). No run of this build on a TI-84 EVO is recorded. Host and native evidence: [STATUS.md](../STATUS.md).

## Release notes

**New**

- **A comma after the function adds a variable.** In the d/dx template (2nd fraction key, then
  d/dx on the second page), a comma typed at the end of the function, with the variable box filled,
  adds one more box at the end of the derivative and puts the cursor there. Two key paths:
  - *Mixed partial:* `x`, →, `x^2*y^3`, `,`, `y`, `,`, `2`, ENTER gives `diff(x^2*y^3,x,y,2)` =
    `12*x*y` (once by x, twice by y).
  - *Implicit derivative:* `x`, →, `x^2+y^2=25`, `,`, `y`, ENTER gives `diff(x^2+y^2=25,x,y)` =
    `-x/y`, which is dy/dx on the circle. Add `,2` before ENTER for the second derivative.

  A letter in the new box makes the line a plain call, so later commas are ordinary text. DEL in
  the empty new box removes it with its comma, and ENTER ignores an empty box. The catalog and the
  F5 help of `diff` say how.
- **Implicit derivatives of order 2 or more use the original equation**, as a class does.
  `diff(x^2+y^2=25,x,y,2)` gives `-25/y^3` (1.3.0: `-(x^2+y^2)/y^3`), and
  `diff(x^3+y^3=6*x*y,x,2)` gives `16*x*y/(2*x-y^2)^3`. The steps show `Use the original equation`
  before the answer. This works when the equation is a polynomial in x and y (parameters such as
  `r` or `a` are allowed): `diff(x^2+y^2=r^2,x,2)` is `-r^2/y^3`.
- **Faster.** Seven scripted sessions took about a quarter less time than 1.3.0 on a desktop build of the
  EVO's MicroPython. Part of it depends on `gc.threshold`, which is not confirmed on the EVO.
- **`solve` drops roots where the typed equation is undefined:** `x^2/x=0` has no solution, and the steps
  name the root (`Not allowed in the equation`). It finds more roots of equations with `tan`, `sec`, `cot`
  or `csc`, and shows `May miss roots` after a wide numeric search.

**Known limits**

- `solve` does not check for undefined roots in a line with two `solve(`; `x/x=1` still gives every x.

- dy/dx itself (order 1) is not shortened: `diff(x^3+y^3=6*x*y,x)` stays
  `-3*(2*y-x^2)/(6*x-3*y^2)`, not `(2*y-x^2)/(y^2-2*x)`.
- Equations that are not polynomials (`e^y=x`, `sin(x*y)=x`) and very high orders
  (`diff(x^2+y^2=25,x,y,10)`) keep the answer of 1.3.0. The folium's 5th derivative is still
  `Expression too complex`.
- In the order form with the variable box empty, a comma after the function leaves the template, as
  in 1.3.0 (`diff(f,,2)`).
- The known limits of [RELEASE-1.3.0.md](RELEASE-1.3.0.md) still hold: with `3=>y` stored,
  `diff(x^2*y,x,y)` is a third derivative; use `purge(y)` first.

**Install:** use the browser installer ([INSTALL.md](../INSTALL.md)). It replaces 1.3.0 and every
earlier version. The package has the same 37 packs in Archive and the program CAS in RAM: 38 files.

## Test on the EVO

Install over 1.3.0 with the browser. **MODE**, then 4 (About) must show `MicroCAS 1.3.1 / TI-84 EVO`.
RAD mode, one session, in this order. After a row marked *steps*, press ENTER on the empty line, page
with →, and go back with CLEAR. No line may be cut off or drawn over another.

| # | Keys or input | Expected | Tests |
|---|---|---|---|
| 1 | 2nd fraction key, d/dx; `x`, →, `x^2*y^3`, `,`, `y`, `,`, `2`, ENTER | line `diff(x^2*y^3,x,y,2)`, answer `12*x*y` | comma key path, mixed partial |
| 2 | 2nd fraction key, d/dx; `x`, →, `x^2+y^2=25`, `,`, `y`, ENTER | `-x/y` | comma key path, dy/dx |
| 3 | as 2, with `,2` before ENTER; then *steps* | `-25/y^3`; the step before `Answer` is `Use the original equation` with `x^2+y^2=25` | implicit second derivative |
| 4 | 2nd fraction key, d/dx; `x`, →, `x^3`, `,`, DEL, ENTER | the extra box goes away; `diff(x^3,x)` = `3*x^2` | DEL of the added box |
| 5 | `diff(x^3+y^3=6*x*y,x,2)` | `16*x*y/(2*x-y^2)^3` | heavier implicit derivative (loads CASSTD) |
| 6 | `desolve([dp/dt=p/5*(1-p/100),p(0)=20])`, *steps* | `p=100/(4*e^(-t/5)+1)`; 13 steps to `Solve for p` | 1.3.0 worksheet desolve 2 |
| 7 | `desolve([dp/dt=k(600-p),p(0)=200,p(2)=500])`, *steps* | `p=600-400*2^(-t),k=ln(2)`; 15 steps, the last `Put k back in` | 1.3.0 worksheet desolve 3 |
| 8 | `diff(x^3,x,2)` | `6*x` | order box unchanged |
| 9 | `integrate(x*sin(x),x)`, *steps* | `sin(x)-x*cos(x)` `+ C` | regression: steps |
| 10 | `integrate(1/(2+cos(x)),x,0,2*pi)` | `2*sqrt(3)*pi/3` | regression: heaviest old integral |

`Restarting engine...` followed by the right answer is not a failure, but note it. `Out of memory:
restart CAS`, a wrong answer or a Python error is. Send back the OS version, the free heap of About at
the start and the end, and for each failure the input, the screen text and a photo.
