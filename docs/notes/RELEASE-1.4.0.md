# MicroCAS 1.4.0

**State:** prepared on `main` (2026-12-29), not tagged and not published. No run of this build on a
TI-84 EVO is recorded. Host and native evidence: [STATUS.md](../STATUS.md).

## Release notes

**New**

- **`analyze(f)`** finds the maxima and minima of a function: `analyze(x^3-3*x)` gives
  `f(-1)=2,f(1)=-2`. Its steps show the domain, the zeros, where the curve rises and falls, where it bends
  up and down, and the inflection points.
- **`area(f,g,x,a,b)`** is the area between two curves, also when they cross: `area(x^3,x,x,-1,1)` is
  `1/2`. The steps split the interval where the sign changes and add the pieces.
- **`volume(f,x,a,b)`** and **`volume(f,g,x,a,b)`** turn a region about the x axis (discs, washers):
  `volume(sqrt(x),x,0,4)` is `8*pi`.
- **`converge(a)`** tells whether a series converges and names the test; with a power series it gives the
  interval: `converge((x-2)^k/(k*3^k))` is `-1<=x<5`.
- **`euler(f,x0,y0,h,n)`** does Euler's method and shows every step.

**Fixed**

- Definite integrals with `abs`, `max` or `min` are exact, with their steps:
  `integrate(abs(x^2-1),x,0,3)` is `22/3`.
- Limits at the edge of the domain work: `limit(x*ln(x),x,0)` is `0`.
- `solve` gives the exact root in cases where it gave a decimal: `4^x-2^x-2=0` gives `x=1`.
- `diff` goes up to order 100.

**Names.** A function of your own called `area` or `volume` still works, and replaces the command until
you `purge` it. Your own functions named `analyze`, `converge` or `euler` need another name.

**Install:** use the browser installer ([INSTALL.md](../INSTALL.md)). It replaces every earlier version.
The package has 39 packs in Archive and the program CAS in RAM: 40 files.

## Test on the EVO

Install over the older version with the browser. **MODE**, then 4 (About) must show
`MicroCAS 1.4.0 / TI-84 EVO`. RAD mode, one session, in this order. After a row marked *steps*, press
ENTER on the empty line, page with →, and go back with CLEAR.

| # | Input | Expected |
|---|---|---|
| 1 | `analyze(x^3-3*x)`, *steps* | `f(-1)=2,f(1)=-2` |
| 2 | `area(x^3,x,x,-1,1)`, *steps* | `1/2` |
| 3 | `volume(sqrt(x),x,0,4)`, *steps* | `8*pi` |
| 4 | `converge((x-2)^k/(k*3^k))`, *steps* | `-1<=x<5` |
| 5 | `euler(x-y,0,1,1/2,2)`, *steps* | `1/2` |
| 6 | `integrate(abs(x^2-1),x,0,3)`, *steps* | `22/3` |
| 7 | `area(r)=pi*r^2`, then `area(3)`, then `purge(area)` | `area(r) defined`, `9*pi`, `area deleted` |
| 8 | the ten rows of [RELEASE-1.3.1.md](RELEASE-1.3.1.md) | as listed there |

`Restarting engine...` followed by the right answer is not a failure, but note it. `Out of memory:
restart CAS`, a wrong answer or a Python error is.
