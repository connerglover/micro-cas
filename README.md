<div align="center">

  # MicroCAS

  <b>A computer algebra system with a textbook-style editor for the TI-84 EVO.</b>

  <p>
    <img src="https://img.shields.io/badge/platform-TI--84%20EVO-245cd0?style=flat-square" alt="Platform: TI-84 EVO" />
    <img src="https://img.shields.io/badge/MicroPython-1.12-245cd0?style=flat-square" alt="MicroPython 1.12" />
    <img src="https://img.shields.io/badge/Python-3.4%20subset-245cd0?style=flat-square" alt="Python 3.4 subset" />
  </p>

  <img src=".github/assets/screenshot.png" width="480" alt="MicroCAS on the TI-84 EVO screen" />
</div>

## ✨ Features

- Exact arithmetic, radicals and complex numbers; huge powers stay exact (`3^(2^20)`)
- Simplify, expand, factor, partial fractions, polynomial division and completing the square
- Equations, systems and inequalities: `solve(x^2-5x+6>0,x)` gives `x<2 or x>3`
- Derivatives (also mixed partials and implicit dy/dx: a comma after the function adds a variable), tangent lines, limits, indefinite and definite integrals, Taylor series and sums
- Series convergence with the test used, and the interval of a power series: `converge((x-2)^k/(k*3^k))` gives `-1<=x<5`
- Euler's method with every slope: `euler(x+y,0,1,0.1,3)`
- Step-by-step working for derivatives, integrals, limits, equations and differential equations
- Vectors: arithmetic, dot and cross product, norm, gradient, divergence and curl
- Differential equations as written in class: `desolve([dp/dt=k(600-p),p(0)=200,p(2)=500])` finds `p` and `k` ([what to type](docs/notes/WORKSHEET-7.md))
- Curve sketching: `analyze(x^3-3x)` gives the maxima, minima and inflection points, where the curve rises and falls, and its zeros
- Area between curves with the working (`area(x^3,x,x,-1,1)`), volumes of revolution (`volume(sqrt(x),x,0,4)`), arc length and polar/parametric areas
- Everyday functions such as `gcd`, `lcm`, `mod`, `nCr`, `nPr`, `min`, `max`, `round`, `re` and `im`
- Substitution with `|`: `diff(x^3,x)|x=2` gives `12`
- MathPrint 2D editor with fraction, root, integral, sum and limit templates
- Scrollable history: copy any input or answer back, delete entries, switch answer forms
- Stored variables and functions, Ans, and argument help for every command

## 📦 Installation

The easiest way is the browser installer at **[cas.connerglover.com](https://cas.connerglover.com)**:
open it in desktop Chrome or Edge, connect your EVO with a USB data cable and choose
**Install MicroCAS**. It removes an earlier version and sends every file to the right place.

To install by hand:

1. Download the ZIP from [cas.connerglover.com](https://cas.connerglover.com), or `microcas-<tag>.zip`
   from the [latest Release](https://github.com/connerglover/micro-cas/releases), and extract it.
2. With [WebTILP](https://adriweb.github.io/tilibs/), send every `.8mp2` file to **Archive** and `CAS.8xpy2` to **RAM**.
3. Open the **Python** app and run **CAS**.

[docs/INSTALL.md](docs/INSTALL.md) covers the browser installer, removing an earlier version and first checks.

## ⌨️ Usage

| Key | Action |
|---|---|
| F1-F4 | Command menus: Alg, Calc, Trig, More |
| F5 or < > | Next form of the answer (exact, decimal, ...) |
| 2nd F1-F5 | All commands, templates, relations, setup, help |
| math | Command menu on the tab used last |
| 2nd + fraction | Template picker |
| ENTER | Evaluate; in the history, copy the selected input or answer |
| ENTER on the empty line | Steps of the answer above, when the hint reads `ENTER: steps` |
| up | Scroll the history; left/right select the input or the answer |
| CLEAR | Clear the line, cancel a calculation, or delete the selected history entry |

## 🔨 Building

Requires Python 3.14 (desktop tooling), Node.js and the pinned MicroPython v1.12 `mpy-cross`.

```bash
python -m pip install -r requirements-dev.txt
python tests/support/lint.py src && python tests/support/framelint.py
python -m pytest -q -m "not slow" --strict-depth
python build/release.py
python build/archive.py --mpy-cross /path/to/pinned-v1.12/mpy-cross
node build/package_archive.mjs
python build/archive_zip.py        # dist/microcas-calculator.zip
```

Pushing a `v*` tag runs the [build workflow](.github/workflows/build.yml) on GitHub Actions, which tests the
compiled packs on native MicroPython, attaches `microcas-<tag>.zip` to the tag's Release and
publishes the installer to [cas.connerglover.com](https://cas.connerglover.com).

## 🤝 Contributing

Read [AGENTS.md](AGENTS.md) first: device code targets the calculator's Python 3.4 subset with
bounded call depth and heap. [docs/DESIGN.md](docs/DESIGN.md) describes the engine and
[docs/STATUS.md](docs/STATUS.md) records the last verified delivery and open checks, with the dated
evidence in [docs/notes/HISTORY.md](docs/notes/HISTORY.md). The project was called cas-evo before 1.0.2.
