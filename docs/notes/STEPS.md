# Step-by-step working (2026-11-14)

User request: other third-party CAS programs show "steps" (FlowCE, CalcPlex); add them in the
manner of FlowCE, without spending the EVO's heap. Branch `steps`.

## What FlowCE does (read from its source, commit 68cddf6)

- Steps are **regenerated on demand**, never logged: its steps screen parses the typed input
  again and a separate walk decides which rule explains each part. The CAS still computes every
  result; a chain is shown only once checked.
- A step is a rule number and its parts, with the math line built only when it is drawn.
- `enter` on the empty input line opens a scrolling steps page: numbered rule titles with 2D
  working, the answer last; an input it cannot explain reads "No steps; the answer is OK", and a walk the heap cannot
  hold, even in a new engine, reads "Steps need too much memory" (a command's keeps "restart CAS").

MicroCAS follows that shape. CalcPlex publishes no source; its page describes the same entry
(`ENTER: steps` under an answer, `clear` to return).

## Design

1. **Nothing is recorded while a command runs.** An ordinary command differs from before in
   three small ways: `run.start` sets the record flag `F_STEPS` (32) when the line's last
   command is one a walk explains, a successful substitution writes its `u` into one list cell
   (`integ.USUB`), and `go` empties `run.STEPS`. A session that never asks for steps never
   imports a steps pack.
2. **A steps job.** `run.go(('steps', i))` parses history entry `i` again through the usual
   input pipeline, in the entry's own angle mode. `run.start` replaces the entry's last command
   (`diff`, `integrate`, `solve`, `limit`, `desolve`, and the macros that expand to them) with the
   registry entry `'?'`, which it writes for the job and `go` removes again: `'?'` cannot be
   typed. `g_eval` therefore evaluates the arguments exactly as before and hands them to that
   command's walk, `g_walk`. An entry that used `ans()`, a definition or a `purge` is refused:
   running it again would not repeat it.
3. **A walk only builds nodes**: a title in `run.STEPS` and a pair `lhs, rhs` per step,
   returned as one list node. The texts are made afterwards by `printer.steps`, at the point
   where `go` has already let the command's families give way to the printer, exactly as for an
   answer. (The first version printed each line during the walk; the printer pack then sat
   beside the integration families and three of nine steps jobs ran out of memory at the
   189,776-byte heap.) A step is two strings, `(title, 'lhs=rhs')`, in the history's own text.
   A substitution (`integ.g_usub`, or a change of variable of `integ3b`) leaves what it chose in
   `integ.USUB`: ids inside the integrand and plain numbers, never a node made during the
   search, which the scope's `keep` would have moved.
   Caps: 24 steps, 560 nodes in the table when a walk stops, 150 characters per line and 2,400
   in all (a line past a cap keeps its title).
4. **The answer is not computed again.** The last step is the entry's own answer text. A
   definite integral is explained by its antiderivative's steps, then (`sintd.g_ftc`, pack
   CASSTF) `Antiderivative` `F(x)=...`, `Fundamental theorem` `integrate(f,x,a,b)=F(b)-F(a)`,
   `Upper bound` and `Lower bound` with F at each endpoint, and `Evaluate at the bounds` with
   the stored answer. The definite-integral path (CASDEF, limits at the endpoints, quadrature)
   never runs for steps; `g_ftc` integrates once more (the walk never assembles F). A soft
   check pair (title `~4`) makes `printer.steps` drop the four theorem lines unless
   F(b)-F(a) prints as the entry's answer: a primitive that jumps inside the interval
   (`1/(2+cos(x))` on 0..2*pi), an infinite bound, or an endpoint where F is undefined keeps
   the antiderivative's steps and the answer line only.
5. **The session is untouched**: no history entry, no Ans, no store. `finish` returns at once
   for a steps job and empties `STEPS` on any failure.
6. **Ten small packs**, each a loader family of its own: CASSTD (`sdiff`, and the classroom
   commands of `tangent`, T2.md, and `sdiffb`: an implicit derivative of order 2 or more with the
   original equation, which `diff` itself loads for one), CASSTI (`sint`, the
   integral walk driver), CASSTB (`sintb`: integration by parts, resident polynomial division and
   quadratic rationals), CASSTC (`sintc`: trig identities/reductions, `sec^3`/`csc^3` cyclic IBP,
   radicals/trig-sub, hyperbolics and half-angle sub), CASSTF (`sintd`: the fundamental theorem of a
   definite integral, loaded once after the walk), CASSTA (`salg`: equations), beside it CASSTE
   (`sexp`: exponentials and logarithms in an equation) or CASSTL (`slim`: limits), CASSTO
   (`sode`, `sodec`, `sodeb`: first-order differential equations) and
   the screen CASSTV (`stepview`). `sint` checks cheap preconditions (`fits`) before loading
   `sintb` or `sintc` and drops each immediately when done; neither `sintb` nor `sintc` calls
   `g_int`/`g_radical` while live (`sintc` defers heavy checks to `sint.g_apply` after
   `R.drop(('sintc',))`), so `CASSTB` and `CASSTC` are never resident simultaneously and never sit
   beside `CASIN2B` / `CASFAC` / `CASIN3`.
   Caps: 28 steps (`sint.MAXSTEPS`), 560 nodes in the table when a walk stops, 150 characters per
   line and 2,400 in all (a line past a cap keeps its title).
7. **The screen** (`stepview.view`, a modal page like the menus) lays out only the steps on
   the screen with the engine-free `draw.mlayout` (the history-input layout and its cache) and
   keeps no layout of its own. A line too wide for one row is cut at its `=`, and a side still
   too wide at the `+` or `-` nearest its middle; anything past the layout caps is wrapped
   text. Before its first page, and before it returns to the home page, it makes room as the
   loader does: the least recently used family gives way until 12 KB are free. `ui.show`
   empties `run.STEPS` when the screen closes.

## The name pool (`stepview.warm`)

MicroPython 1.12 keeps interned names (qstrs) in pools that double: 20, 40, ... 640, 1,280
entries. The pool for names 1,261 to 2,540 is **one block of 5,136 bytes**, allocated for good
at the moment name 1,261 is interned, wherever a run that long is free. Its failure reads
`memory allocation failed, allocating 1280 bytes`: the number is the pool's entries. Met on a
split heap the block cannot be had, and every later import that brings a new name fails too. It can also
crash the interpreter: a test that interned 60 extra names before CAS ended in a segmentation fault
at 173,360 (native). 1.2.0 crashed so without extra names in 3 of 880 random sessions.

**No session reaches the line now, and none may.** Measured on the pinned runtime
(`micropython.qstr_info()`), with about 40 names of the test shims and scripts counted:

| | names |
| --- | --- |
| first screen | 442 |
| engine and one sum | 812 |
| the eight definite integrals | 974 |
| 21 mixed calculus commands (`ui_long`) | 1,147 |
| 12 commands of every kind, a menu after each | 1,159 |
| 31 commands, every menu, the forms | 1,175 |
| the same after a steps screen, then six more | 1,213 |

Before 1.3.0 the first steps job of a session crossed the line on purpose: `warm` interned up to
80 spare names, of which 73 reached it after the lightest session. Sessions have since become some
120 names shorter, so the 80 no longer reached the line. They only used up the
names left below it: a session that opened one steps screen met the line later, inside any
command or menu. The spare names are gone, and with them 0.8 KB of names in every session with
steps and the pool (5,136 bytes) in those that met the line.

`warm` still runs once, before the first steps job: `go` empties the heap of every lazy pack and
the screen and menu packs are imported there, so that their names land low instead of beside the
view pack. Leaving it out was measured too: `ui_steps_session` at 169,264 then passed 10 of 13
layouts instead of 13.

The native suite `names` (a `build.yml` gate) opens a steps screen, loads every pack, interns
every one-character string and fails unless `NAMES_LEAST` names are still free (8; 30 are). When it
fails, take names out: string constants of up to 10 characters, and module names the shrinker keeps
(`dist/release.json` `names` lists the ones it changed), are names too. `build/archive.py` compiles with
`mpy-cross -s CASALG`, not `-s CASALG.py`, which saves one name a pack (14 free became 46). An
early build did worse with it (`ui_steps_session` failed 52 runs of 221 instead of 35); with the
collections of 1.3.0 both fail 0 of 136. Crossing the line at engine
load would cost about 7 KB in every session. The calculator's firmware holds its own set of
built-in names, so its exact count is not known: only a measurement on the calculator can show
that the 30 are enough there.

**What a command costs** (native, measured with commands that did nothing):

| way to add it | names | resident bytes |
| --- | --- | --- |
| a word in `parse.EV`, its work under a new letter of `number.g_fun` (pack CASNUM) | 0 | about 10 |
| a row of `MACROS` (text that other commands compute) | 1 | about 50 to 80 |
| a row of `run.CMDS` that calls an existing generator | 1 | about 40 |
| a new pack beside that (`integ2d`: key, pack and a helper) | 3 | about 30 |

Write argument tables, catalog rows and word lists as one string of more than 10 characters: it costs
no name. Every new function that another pack calls, every keyword and every short string constant is
one name. A block of dead memory in the
resident pack showed what is left for code there:

| extra resident bytes | failing sweep runs of 816 | random sessions with a memory message, of 3,000 |
| --- | --- | --- |
| 0 | 0 | 7 |
| 1,024 | 5 | 6 |
| 2,048 | 3 | 13 |
| 4,096 | 12 | 37 |
| 8,192 | 29 | 167 |

Every `build.yml` gate passes at all five. Treat 2 KB as the limit, and 22 names (30 less the
gate's 8).

## Walkers

| command | module | rules shown |
| --- | --- | --- |
| `diff` | `sdiff` | Sum rule, Constant multiple, Product rule, Quotient rule, Power rule, Chain rule, Known derivative, Logarithmic differentiation (`diff(b^p, x) = b^p*diff(p*ln(b), x)` then recurses into `p*ln(b)`); an order above 1 is one line per derivative (up to 6); an equation (implicit differentiation): Differentiate both sides, Chain rule: y depends on x, Solve for the derivative, then Differentiate again per further order, then Use the original equation (the equation as a line) when `sdiffb.g_tidy` finds a smaller form with it (`diff(x^2+y^2=25,x,2)`: `-25/y^3`) |
| `integrate` | `sint`, `sintb`, `sintc` | Proof-style decomposition: Integral of a constant, Constant multiple, Sum rule, Power rule, Known integral (bare elementary forms only), Linear substitution (`u=a*x+b, diff(u,x)=a`), u-Substitution (`u=g(x), diff(u,x)=g'(x)` with fresh nested variables `u, w, t, s, p, q, r, z`), Integration by parts (`Choose parts`, `Differentiate and integrate`, `Integration by parts` `u*v - int(v*du)` recursing into the remainder; cyclic IBP for `e^(ax+b)*sin/cos(cx+d)` and `sec^3`/`csc^3` with `Substitute into first` / `Substitute identity`, `Collect the integral`, `Solve for the integral`), `Polynomial division` (resident via `poly.pdivrem`), Rational quadratics (`Split the numerator`, `Complete the square`, `Reduction formula`), Trig identities (`tan/cot/tanh` rewrite, `Power-reduction`, `Product-to-sum`, `Pythagorean identity`, `Reduction formula`), Radicals (linear radical sub, quadratic complete-the-square shift, `Trig substitution` `x=r*sin/tan/sec(u)`), `Write as exponentials`, `Half-angle substitution` `u=tan(arg/2)` + rewrite + solve in `u`, `Set up partial fractions` (unknowns `A`, `B`, ... over each linear power, `A*x+B` over each quadratic one; `sintd.pfrac`), `Solve for the coefficients`, `Partial fractions` (then its terms one by one), `integ3c` changes of variable, `Expand`; then `Answer` (`+C`) or `Evaluate at the bounds` |
| `solve` with x in one exponential or logarithm | `sexp` | Multiply by the denominator / Collect the exponentials (or the logarithms) when x stands in several places; then one inverse operation a line: Add to / Subtract from both sides, Divide / Multiply both sides, Take reciprocals, Take ln of both sides, Exponentiate both sides; Simplify (left out when the line before is the answer) |
| `solve` | `salg` | Move all terms to one side, Multiply by the denominator, Isolate the variable term / Divide both sides, Rational root test / Divide by the factor (degree 3 or more), Factor / A factor is zero, Not allowed in the equation (a root the answer dropped, `g_dropped`), Standard form / Read off a, b, c / Quadratic formula / Discriminant / With these numbers / And with the other sign |
| `limit` at infinity | `slim.g_infinite` | Keep the highest powers (quotients of polynomials); Divide top and bottom (by a growing exponential), Highest power of the exponent, Limit of the exponent, The exponential goes to 0 / grows |
| `limit` | `slim` | Direct substitution, Factor / Cancel the common factor (0/0 of two polynomials, before L'Hopital), L'Hopital's rule (0/0 and oo/oo, at most three times) |
| `desolve` | `sode`, `sodec`, `sodeb` | Solve for the derivative, Factor the right side, Separate variables, Set up partial fractions / Solve for the coefficients / Partial fractions / Combine the logarithms (two linear factors: logistic), Integrate both sides, Use the initial condition, Solve for C, Put C back in, Isolate the logarithm, Exponentiate, Sign from the condition, Multiply by the denominator, Isolate the y term, Square root, Solve for y; a second condition: Use the other condition, Isolate the exponential, Take logarithms, Solve for k, Put k back in; not separable but linear: Standard form, Integrating factor, Multiply by the factor, Integrate both sides, ..., Divide by the factor |

The integral walk mirrors `integ.g_int` and calls the same strategies in the same order, so a
line appears only for a primitive the engine found and checked (`integ.g_check`). A limit chain
carries a check pair that `printer.steps` compares with the entry's answer: a chain that ends
anywhere else shows nothing. Derivative lines are identities by construction.
`tests/test_steps.py` checks every derivative line by evaluating both sides and every integral
line by differentiating them.

**Decimal input** (`solve` and `limit` only; `run.start`). The engine computes with the exact value
of a decimal, so the walk is exact as well, and `salg.dec` writes every coefficient with a finite
decimal expansion as a decimal again: `-1.2*t=ln(1/9)`, then `Approximate` and the entry's decimal.
A check pair goes through `P.approx` first, as the entry's answer did.

**Logarithms in one piece.** `fn_` splits `ln(3/2)` into `ln(3)-ln(2)`. A line of `sexp` and an answer
of `solve` (`solvee.onelog`, only for the line's own last command and an exact input) show the
single logarithm as a *call* named `ln`, which prints the same and which nothing evaluates: a LN node
on 3/2 would break the node invariants. Read back, the text splits again, so F5 back to the exact form
restores the stored text (`run.finish`). `solveb.g_fac` takes
`P(b^(g*u))=0` in the kernel `b^(g*u)`, so `2*e^(4*k)=3` gives `ln(3/2)/4`, not the logarithm of a
fourth root, `e^(4*k)=a` has one root and `e^(5730*k)=1/2` no list of 5,731 coefficients.

**The check of an equation.** `sexp` reads the entry's answer text and compares its value with the
last value of its chain (numbers to 1e-10, symbols by `A.nprobe`). Anything else shows no steps:
two answers, two different exponentials, a quadratic in `e^x`, `x^2` in the exponent.

**Changed bounds** (`sintd.g_bounds`). When the walk of a definite integral opens with substitutions
(constant factors between them allowed), the integral is written once more per substitution with
the bounds of its own variable: `2*integrate(sin(w)^2,w,0,pi/4)`. These lines belong to the soft
check of the fundamental theorem (`~4` plus their number) and go with it.

**A numeric value** (`sintd.g_approx`). An integral whose answer carries F_APPROX has no walk: the last line
is `Numerical integration` with the entry's value. `No elementary antiderivative` stands before it
only where Liouville's theorem decides at a glance: `c*e^p`, `c*sin(p)`, `c*cos(p)` with a polynomial p of
degree 2 or more (then also F(b)-F(a), since the integrand is continuous everywhere), and the
same over `x` for degree 1. The hint row offers these steps beside `Approximation`; a numeric root of
`solve` (F_APPROX and F_SOLN) still offers none.

No steps (the status row reads `No steps; the answer is OK`): indefinite integrals with no elementary
primitive, systems, inequalities, other non-polynomial equations, polynomial
equations of degree 3 or more that do not factor, limits that need series or one-sided
analysis, approximate answers, and every other command.

`1/cos(x)^n` becomes `sec(x)^n` (and so for sin, sec, csc) as a `Trig identity`, by the function that the
integrator uses (`integ.recip`). Rational functions are never integrated by parts. `solve` of an equation
with `diff(` starts with `Work out the derivative`.

## Differential equations (`sode.py`)

- **The walk does not run the solver** (CASODE) and does not read its method: it takes the equation as typed,
  separates it whenever it separates (also when it is linear, as classes do), and uses `g_int` for the two
  integrals. Each line follows from the one before. The last step is the entry's answer; its text is only read
  for three facts: whether it is `y=...`, whether it lists further solutions, and the independent variable
  when neither an argument nor `y'(t)` (as `dy/dt` is read) names it (`x`, or `t` when the answer has `t` and no `x`). With an answer that is not explicit the
  walk adds its own `Solve for y` line where it can.
- **Signs.** `abs(u)` loses its bars with the sign that u has at the condition; u keeps it, since a solution
  cannot cross a zero of the right side. `abs(x)` from `ln(abs(x))` is handled the same way. A condition on an
  equilibrium has two lines (the rate is 0 there), and only where the right side has a finite derivative in y: the
  solution is unique there. `y'=sqrt(y), y(0)=0` has no steps.
- **A second condition** gives the value of the only letter left, when the equation is linear in it after
  logarithms; both conditions must lie on one branch. Otherwise there are no steps. When the answer writes the value
  in another way (`k=ln(2)` after `k=-ln(1/4)/2`, a decimal), one more line says so: `Simplify` or `Approximate`.
- **Lines as written by hand.** The constructors turn `1/(600-y)` into `-1/(y-600)`, `ln(400)` into `2*ln(20)` and
  `2*0+C` into `C`. Those parts are symbols whose name is the wanted text, so the node table stays
  canonical. They occur in displayed lines only, never in a node that is computed with.
- C is the constant of the working, C1 the solver's in a general answer (they may differ by a factor), D the constant
  factor `+-e^C`.
- A, B, C and D give way to a later letter (`sode.letter`) when the equation or a condition has that one: `dC/dt=-k*C`
  is worked with R. Before this, its working read `ln(abs(C))=C-k*t`.
- `Constant solutions` is shown only when the last solution listed has no C1. The answer `y=sqrt(x^2+C1),y=-sqrt(x^2+C1)`
  lists the two signs of a root, and `1/y=0` is no step there.
- No steps when `i` is in the equation, a condition or C, or when the sign of a value is past the floats:
  `ln(abs(y))` is the real antiderivative.
- The loader keys are names that exist anyway (`desolve`, `join`, `split`), and no string constant is short: the
  pack costs two interned names (measured: 43 free before, 41 after). A decimal in the equation is worked as a fraction.
- No steps: second order (no hint either), Bernoulli, exact and homogeneous equations, integrals without an elementary
  form, an unevaluated answer.
- `tests/test_odesteps.py` gives each line the true solution, which SymPy checks, and compares both sides. The
  native suite `ui_ode` (a gate at 173,360) opens the steps of five equations with other commands between them.

## Keys

- After an exact answer whose last command has a walk, the hint row reads `ENTER: steps`
  (beside the decimal line when there is one). ENTER on the empty line opens the steps. For any
  other entry, and after CLEAR dismissed the answer, ENTER on the empty line repeats the last
  input as before.
- On the steps screen: up/down move one step, right a page, left three steps back; CLEAR,
  ENTER or F1 return. A key that moves nothing repaints nothing.

## Memory

Measurements: [FASTBOOT.md](FASTBOOT.md#steps-2026-11-14) and [HISTORY.md](HISTORY.md).

What did not work, for whoever changes this next:

- Evicting families around the steps screen (before it, after it, or all of them at the end of
  the job) made later imports fail more often, not less: a large free region is where small
  long-lived objects (layout caches, the entry's model) end up spread, while a pack evicted
  only when its space is needed leaves a clean hole.
- Dropping the UI's layout caches when an import fails did not help; the failure was the name
  pool above.
- Importing the walker packs once at engine load made every heap pass, but only by moving the
  name-pool line to a lucky moment, at the price of four imports in every session.
