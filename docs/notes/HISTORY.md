# Delivery history and evidence

Moved here from `docs/STATUS.md` on 2026-12-07. Two headings were renamed ("Current delivery" and
"Remaining acceptance") and relative links were adjusted; the text is otherwise unchanged, up to
the publication of v1.2.0 on 2026-11-22.

Every entry is a dated snapshot. Words such as "pending", "not pushed", "current" and "on `main`"
describe the day of the entry, and a later entry can supersede them: use
[STATUS.md](../STATUS.md) for the present state and the open checks. Hardware evidence is marked
as an EVO run or a user report; every other result is a host or native run. Grep this file for a
version, commit, command or suite name; there is no need to read all of it.

## Deliveries, newest first

### Also in 1.3.1

Measured on `main` before `int/131` was merged.

- **Shared float constants, every pack tight, and half as many collections** (2026-12-23;
  [FASTBOOT.md](FASTBOOT.md), chosen from [PERF-REVIEW.md](PERF-REVIEW.md)). Native, against
  1.3.0: 13.5% less time over seven scripted sessions, 263,142 B instead of 267,178, and 32,304 B free
  after the 95,000-byte startup instead of 30,576. Every gate of `build.yml` passes; 24 free names.
  Host (WSL, strict depth, not slow): 6,123 passed on source and on the bundle, with 86 archive
  tests in each. No EVO run yet.
- **Shorter names, chosen for MicroPython's tables and collector; rule sets compiled on first use;
  parameters a, b, c; less work per line drawn and per key** (2026-12-23; FASTBOOT.md, "Globals
  tables"). Native, against 1.3.0 and including the entry above: 20.2% less time over the seven
  sessions, 258,672 B, 33,088 B free after the 95,000-byte startup, 234 free names. Every gate of
  `build.yml` passes. Host (WSL, strict depth, not slow): 6,141 passed
  on source and on the bundle, with 86 archive tests in each. No EVO run yet.

- **No periodic collection while typing** (2026-12-23; FASTBOOT.md, "Garbage between nodes"). Native,
  against 1.3.0 and including the entries above: 26.5% less time over the seven sessions, 258,673 B,
  33,088 B free after the 95,000-byte startup. Typing alone takes 28% less than before this entry. Every
  gate of `build.yml` passes; 240 random sessions at four heaps gave the same answers and none failed.
  Host (WSL, strict depth, not slow): 6,147 passed on source and on the bundle.
  It has an effect only if the EVO has `gc.threshold`.
- **Probes** (2026-12-23): PROBE9 is new and times the installed CAS by itself, any version from 1.2.0;
  PROBE8 v2 has the pack sizes of this build, and works with 1.3.0. Native and desktop runs only.
- **`solve` no longer gives roots where the typed equation is undefined, and says when it may miss some**
  (2026-12-23; DESIGN 11.2). `x^2/x=0`, `sqrt(x)^2=-1` and `e^ln(x)=-2` have no solution; not checked: a
  line with two `solve(`. Roots beside a pole of tan, sec, cot or csc are found; a wide numeric search
  shows `May miss roots`. The steps name a dropped root (`Not allowed in the equation`). Native: 260,285 B,
  the seven sessions take the same time as before, 33,088 B free after startup, every gate of `build.yml`
  passes, and 240 random sessions gave the same answers. One of them failed once at 165,360 B and passed
  when repeated; `ui_ode` fails in some layouts at 157,264 B. Host (WSL, strict depth, not slow): 6,138
  passed on source and on the bundle. No EVO run yet.
- **Deleted**: `build/codec.py`, `shim/ti_graphics.py` and their tests; nothing used them.

- **1.3.1 prepared (2026-12-10; not tagged, not published).** Branch `int/131` from v1.3.0 (190e276),
  two merges. Same 37 packs and CAS (38 files), so the installer needs no new legacy record. Notes and the
  EVO test list: [RELEASE-1.3.1.md](RELEASE-1.3.1.md); evidence: [STATUS.md](../STATUS.md).
  1. **A comma after the function adds a variable** (w131/comma, 7e41c47; [MATHPRINT.md](MATHPRINT.md)
     §0.10, rule 2f′): `diff(f|,x)` → `diff(f,x,|)`; DEL takes the empty box with its comma, ENTER drops
     it (`draw.ARGS` `diff:22KLM*`). The editor module is at its line budget, 1,446 of 1,446.
  2. **Implicit derivatives of order 2 or more use the equation** (w131/implicit, a3e2d41 and 2ff4ff1;
     [STEPS.md](STEPS.md)): the new part `sdiffb` (`g_tidy`, key `replace`, in CASSTD) divides the
     numerator by the equation with tangent's `rem` and keeps the result only if it is smaller and equal
     to the old answer at 3 points of the curve. The steps add `Use the original equation`. `ui_new`
     types `diff(x^3+y^3=6*x*y,x,y,2)`.
  3. **Merge fix**: the key session of the comma lane expected the 1.3.0 answer `-(x^2+y^2)/y^3` for
     `diff(x^2+y^2=25,x,y,2)`; with the equation it is `-25/y^3`.

- **v1.2.0, the last verified delivery until 1.3.0 (moved from STATUS.md on 2026-12-10, unchanged).**
  - **Published 2026-11-22** from tag `v1.2.0` (3f2ff33) by Forgejo run 17; both jobs passed. The
    package is 29 compiled packs and the launcher CAS: 30 files, 232,741 B.
  - **Checked 2026-12-07** (downloads only, no calculator): <https://cas.connerglover.com> serves
    this package over HTTPS with the isolation headers. Its ZIP and the Forgejo Release asset
    `microcas-v1.2.0.zip` are the same 166,633 bytes, SHA-256
    `3e1487fa1fef8c5cf62c4749b0bd879f9822c279a7b6e1057dfb07636e46d592`. `pages` is at 6bba7b1 and
    names source commit 3f2ff33. `origin/main` is 45acf1c, which adds only the publication record.
  - **Host evidence** (ff85d4f, the program of the release): Windows not-slow suite 4,676 passed, 6
    skipped; archive tests 86 passed; installer tests 29 passed; `check_pages.py` 32 files.
  - **Native evidence** (ff85d4f): every heap gate that `build.yml` had then, probe 55/55 on cas32
    (212,000 B) and cas64 (500,000 B), startup at 95,000 B with 27,120 B free. One
    `ui_steps_session` run at 169,264 B failed and then passed 8 of 8 reruns (heap-layout noise).
  - **Hardware evidence** (user, 2026-11-21 and 2026-11-22, builds shortly before the tag):
    - bb64b1c, installed from a local server: five integrals and their steps back to back, 5/5.
    - 36f2a5c: the same five 5/5; a 21-command mixed session without Out of memory; the messages
      pass. Two steps screens ran out of memory: the steps of `integrate(1/(2+cos(x)),x,0,2*pi)`
      right after `integrate(x^2,x,0,3)`, and those of `integrate(1/(x^4+1),x)`.
    - 4b4b6ba: the first of these passes. The steps of `1/(x^4+1)` still report Out of memory.
    - 5098c75: About shows 40,224 to 40,240 B free after a collection.
  - **Earlier hardware acceptance**: v1.0.0 (2026-10-22) and v1.0.3 (2026-11-05), both reported by
    the user without timings or transcripts.

- **1.3.0 prepared (2026-12-07; not tagged, not published).** Package:
  37 packs and CAS, 38 files (new: CASIN2D, CASINQ, CASNUM, CASVEC, CASODE2, CASSTE, CASSTL, CASSTO). Every file name of 1.2.0 is still in the
  package, so the installer overwrites it and needs no new legacy record. Notes for users and the EVO
  test list: [RELEASE-1.3.0.md](RELEASE-1.3.0.md).
  1. **Memory** (b219b04, f971716): collection between nodes, compact packs without line tables, names
     kept below 1,261, the soft restart ([FASTBOOT.md](FASTBOOT.md), [STEPS.md](STEPS.md)); `ui_long`,
     `ui_restart` and `names` are `build.yml` gates. Then room for menus and soft packs, CASIN2D split
     from CASIN2C, and the gate `ui_new` (703ab78).
  2. **Inequalities** in `solve` (`ineq`, `ineqb`; DESIGN 11.2). Refused unless the root list is proved
     complete. `nroots` lost real roots in wide brackets before; it is fixed for equations too.
  3. **Exact answers**: several logarithms or angles in one equation, Gaussian and sine integrals, false
     `Diverges` messages removed, lost solutions of numeric systems found.
  4. **Everyday functions** ([EVERYDAY.md](EVERYDAY.md)); **vectors**, `div`, `curl` and mixed partials
     ([T3.md](T3.md)); **`tangent`, `csquare`, `quo`, `rem`** ([T2.md](T2.md)).
  5. **Parser** ([T1.3.md](T1.3.md)): `Unknown function`, names of other systems, `|` substitution.
  6. **Display**: Taylor polynomials in rising powers of `x-a`, the period of a trigonometric list.
  7. **User's view**: each new command was found in the catalog, inserted, filled in
     and evaluated with the desktop key scripts. Fixed: `ncr` did not find nCr, the new functions had
     the hint `Argument`, and an inequality offered steps that do not exist.

  8. **Differential equations as in class** ([T3.md](T3.md), [STEPS.md](STEPS.md)): `dy/dt`, any letter for
     the function, solutions solved for y, a second condition for an unknown rate, and steps (CASODE2, CASSTO).
  9. **Worksheet check** (2026-12-08, fbbb6f8 to 7ef5c6a): a unit 7 review typed with the key scripts, and
     about 110 similar lines. 19 of its 22 parts have the right answer with the work shown; two are drawings, and
     one asks for an argument from the equation itself. Fixed: steps of `x/(x^2+5x+6)` that went round in a
     circle of parts; a double minus before partial fractions; half-angle steps for `1/cos(x)^2`;
     `dy/dx=cos(y)^2` left unsolved; no derivative line in `solve(diff(f,x)=0,x)`; `2^((t-1)/4)` that
     could not be typed. `tests/test_worksheet7.py` and [WORKSHEET-7.md](WORKSHEET-7.md) are new.
     Six new rows in the integral table made the worksheet session run out of memory natively at 173,360 B;
     `integ.recip` does the same without them.

  **Host evidence:** in STATUS.md (2026-12-08).
  **Native evidence:** with every part merged (b4b1d78, 17 heaps x 8 layouts) every gate passed 8/8,
  no answer differed, no command failed, 43 names were free and `ui_quartic` restarted in 4 of 136
  runs, below the gate heaps. Final code (7ef5c6a): in STATUS.md.
  **Hardware evidence:** none.
  **Known limits:** in STATUS.md and the release notes.
- **Remaining improvements of 2026-11-22 (on `main`, local; not pushed, not tagged; version
  1.2.0).** The six items the user listed after the 5/5 hardware pass; the code was written
  while WSL was down, then checked natively once it was back (Ubuntu 26.04, toolchain rebuilt
  from `build.yml` under `~/cas-native`: 1f37194 `mpy-cross`, cas32, cas64).
  1. **Long-session Out of memory: diagnosed, not fixed.** `build/micro_smoke.py` `ui_long`
     (21 mixed calculus commands, mostly partial fractions; lists each failing command) is the
     reproducer, not a `build.yml` gate. With ASLR on, native runs of the same binary differ
     from run to run (the 32-bit binary is PIE and the collector scans the C stack
     conservatively); `setarch -R` makes them repeatable. Findings, cas32:
     - The failures are **not** node-list growth: at every failure `K.NN` is 52-78 with
       `len(K.N)` 64-128. They are 977-2,074-byte requests, mostly a strategy pack imported
       mid-command (`norm`, `int`, `int2`, `int2b` loaded), or the first family with nothing
       loaded, with 29-56 KB free. The heap map (`micropython.mem_info(1)` at the first
       failure, 169,360 B) shows 36,240 B free with no run over 74 blocks (1,184 B): the upper
       40 KB, where evicted packs were, is free but split every 1-2 KB by small tuples, lists
       and strings, the command's own nodes. The retry meets the same pattern.
     - So the node-list retry of 6545971 never triggered and was **removed** again (run.go is
       as at 1fe4a37 apart from the loader tables). A second try, preloading the failed
       attempt's families in the retry before the input pack and any node, measured worse
       (48 failed commands over 16 heaps x 2 runs against 52, but two failures inside the
       gated range at 177,360 and 181,360) and was not kept.
     - With ASLR off, every build from 1fe4a37 to HEAD fails `ui_long` commands only below
       171,360 B; above it, 0-1 command fails, but at some heaps (177,360-181,360,
       187,360-189,360) the UI draws an `Out of memory` outside a command (a layout or menu
       import) with every answer right. Both are layout-dependent and predate this work.
       A real fix needs nodes kept out of the holes packs leave (an arena, or packs loaded
       before a command's nodes exist); not attempted.
  2. **Steps to the proof standard.** Definite integrals: `Antiderivative`, `Fundamental
     theorem` `F(b)-F(a)`, `Upper bound`, `Lower bound` (7664732; `sintd.g_ftc`, pack CASSTF),
     kept only when F(b)-F(a) prints as the stored answer (soft check `~4` in
     `printer.steps`), so `1/(2+cos(x))` on 0..2*pi and infinite bounds keep the old lines.
     7d8ee8c: `Set up partial fractions` / `Solve for the coefficients` (`sintd.pfrac`,
     dropped with int2b), `Factor` / `Cancel the common factor` for 0/0 limits of two
     polynomials before L'Hopital, `Rational root test` / `Divide by the factor` for degree 3
     or more. `sdiff` lines were already one rule each.
  3. **Native gate `ui_steps_session`** (1fe4a37): the five hardware-session integrals and
     their steps back to back, at 173,360 and 169,264 B in `build.yml`. 177,456 was dropped: on
     bb64b1c and every later build 179,360 and 183,360 fail (the fifth integral's steps, Out of
     memory), ASLR on or off, while 169,360-177,360 pass.
  4. **Steps screen** (a40a844): a scroll bar at x=316 when the steps do not fit, and the
     footer `Up/dn: step  Lt/Rt: page  CLEAR`. `stepview` is at 120/120 lines, so smarter
     breaking of wide fractions and radicals needs that budget raised (not done).
  5. **Quartic denominators** (efca677): `integ2c`, pack **CASIN2C**, splits an irreducible
     `x^4+p*x^2+q` (no real root, `q` a rational square) over R in closed form: `1/(x^4+1)`,
     `(x^2+1)/(x^4+1)`, `1/(x^4+16)`, `1/(9*x^4+4)` integrate (SymPy checks in
     `test_integ_advanced.py`), with full steps; odd numerators stay with `u = x^2`;
     `1/(x^4+2)` stays unevaluated.
  6. **Release prep** (96976a0): 1.2.0; the 5/5 hardware pass recorded below. Packages are now
     **29 packs + CAS = 30 files** (CASSTF, CASIN2C); only additions since v1.1.1, so the
     installer's legacy manifests are unchanged.
  **Evidence (a433b98, native runs not hardware):** Ubuntu WSL with the rebuilt 1f37194
  toolchain: lint, framelint, `release.py`, `transfer.py`, `archive.py` (30 files, 229,450 B,
  512 B launcher in RAM), `test_archive_release.py` 86 passed, `check_release.py` 8/8, every
  32-bit `build.yml` gate (startup 95,000: 27,296 B free; `ui` and `ui_edit` 173,360;
  `ui_calculus` 189,776 and 185,680; `ui_definite` 177,456; `ui_steps` 189,776 and 193,872;
  `ui_steps_session` 173,360 and 169,264; probe 212,000: 55/55), cas64 500,000 all suites +
  55/55. Linux source tier 4,767 passed and bundled 4,767 passed (at a40a844, the code before
  the run.go revert), then at a433b98 `test_run`/`test_packs`/`test_micro_smoke`/
  `test_workflow` 142 passed, bundled `test_run`/`test_steps`/`test_integ_advanced` 280
  passed, slow 65 passed. Windows: the same tiers pass except tests that need
  `signal.SIGALRM` (6) and, for `website/tests`, 4 legacy-record tests that compare against
  the CRLF working copy (`core.autocrlf` off, `text=auto`); all 30 pass in an LF checkout.
  Packaging on Windows: `package_archive.mjs` 30 objects 232,609 B, `archive_zip.py`
  `dist/microcas-calculator.zip` 171,291 B, `website.py` 30 verified files, `check_pages.py`
  32 files Cloudflare ready. **Not done:** EVO hardware run of this build; push and tag (wait
  for the user's approval).
  **Pre-release polish (2026-11-22, after the above):** the memory message reads
  `Out of memory: restart CAS` (a retry in the same session meets the same split heap; a
  restart gets one free block back) and the steps message reads `No steps; the answer is OK`
  (`R.M_NOSTEPS`, shared so CVSINT stays inside its 9 KB budget); both fit the 27-column
  status row. `.gitattributes` checks `website/` out with LF, so the legacy-record tests pass
  on Windows, and the three POSIX-timer tests (6 cases) skip where `signal.setitimer` is
  missing. Evidence at 36f2a5c: every native check above passes (archive 30 files, 229,389 B;
  startup 27,216 B free; probe 55/55), Linux targeted tiers 142 + 280 and slow 65 passed;
  Windows not-slow 4,825 passed, 6 skipped, after the native `dist/` copy; `website/tests` 29
  passed, 1 skipped (older release ZIPs not in `dist`).
  **EVO run of 36f2a5c (user, 2026-11-22):** A, the five-integral session, 5/5; B 5/5, but the
  steps of `integrate(1/(2+cos(x)),x,0,2*pi)` failed right after `integrate(x^2,x,0,3)`; C,
  `1/(x^4+1)` answered but its steps reported a MemoryError, the other two passed; D, the
  messages, pass; E, the 21-command session, no Out of memory. Native (cas32, `setarch -R`)
  the steps of `1/(x^4+1)` failed alone at 169-179 KB and after A and B at every heap up to
  191 KB. A debug build showed two causes: the node table growing midway past 128 and 192
  slots (784 and 1,040 B) with 26 KB free but no hole over 1 KB, and, once that was fixed,
  pack imports of 2-2.6 KB midway with 37-49 KB free. ae12599 grows the table to 256 slots
  at the start of a steps job (these walks need 159-238 nodes); over 13 heaps (169,360 to
  193,936 in 2 KB steps) the failures fell from 6 to 5 for #11 alone and from 11 to 9 after
  B; after A, B and C it still fails at 12 of 13. Tried and dropped, measured on the same
  heaps: a retry for every failed steps job (no change), keeping the walk's strategy packs
  cached between steps (within noise) and preloading them before the walk (3/10/11 failures,
  and `ui_steps_session` 169,264 failed). The steps of the longest partial-fraction walks
  remain at the device limit; they need the node arena of item 1.
  **EVO run of 4b4b6ba (user, 2026-11-22):** #6 then #7 pass; the steps of `1/(x^4+1)` still
  report `Out of memory: restart CAS` (caught, not a traceback). About showed 12,656 B free
  with only the menu loaded, an uncollected figure, so 5098c75 collects first: three runs then
  read 40,224-40,240 B. Natively, the same screen (2nd F4, About) reads 50,928 B after a
  collection on a 173,360 B heap and 40,464 B on 162,656, so by this measure the EVO matches
  a heap of about 162,400 B, below the smallest CI gate (173,360). The match does not carry
  over to computation: at 162,400 natively `ui_calculus`, `ui_definite`, the steps suites
  and #6 then #7 all fail, and at 164,448 the steps scenarios still fail, while the EVO
  passes B and A. The native port spends memory differently from the device, so the
  About-matched heap is a lower bound, not a calibration. ff85d4f: a steps job's Out of
  memory reads `Steps need too much memory` (ui.show; in run.py it pushed CVRUN past 23 KB).
  **Release evidence for v1.2.0 (ff85d4f, tagged at the user's request 2026-11-22):** Windows
  not-slow suite 4,676 passed, 6 skipped (archive tests separately 86 passed); native checks:
  archive 229,582 B, startup 27,120 B free, every gate, probe 55/55, cas64 55/55, except one
  `ui_steps_session` 169,264 failure with ASLR on that passed 8/8 reruns with ASLR on and with
  `setarch -R` (layout noise at that gate's margin). Package 30 files, 232,741 B; ZIP
  171,550 B; check_pages 32 files; website tests 29 passed, 0 failed.
  **Published 2026-11-22:** the first v1.2.0 tag run (16) failed in the source-pack check on
  current MicroPython (as v1.1.1's run 15 had), and v1.1.0's run 14 updated pages but never
  deployed (no Cloudflare token). 8a4cc01/3f2ff33 dropped that check and simplified the
  workflow to two jobs; v1.2.0 was moved to 3f2ff33 (nothing had been released from it).
  Run 17 passed both jobs: Release `microcas-v1.2.0.zip` (166,633 B) on Forgejo, pages from
  3f2ff33, and cas.connerglover.com serves the 30-file, 232,741 B package.
- **Proof-style integration steps & peak-RAM OOM fixes (on `main`, local, 2026-11-21; not pushed,
  not tagged, version still 1.1.1).** User request: improve the steps algorithm so integrals
  (especially integration by parts and other techniques) produce real step-by-step proofs citing
  each rule rather than printing a single technique name followed by the answer, while keeping
  memory consumption as low as possible. Previously 94 of 127 classic calculus integrals gave <= 2
  steps (a black-box dump + Answer). Rewritten as a proof-building walk across three small
  on-demand family packs:
  `CASSTI` (`src/sint.py`, 4,982 B: linearity, bare elementary forms with direct primitives for
  `1/x`, `1/(x^2+1)`, `1/sqrt(1-x^2)`, linear substitution `u=a*x+b, diff(u,x)=a`, u-sub with
  `diff(u,x)` and non-colliding nested variables, partial fractions, `integ3c` changes of variable,
  expand, deferred `g_apply` finalization, cheap preconditions `fits`), `CASSTB` (`src/sintb.py`,
  5,825 B: integration by parts with `Choose parts`, `Differentiate and integrate`, `Integration
  by parts` `u*v - int(v*du)` recursing into the remainder; cyclic IBP for
  `e^(ax+b)*sin/cos(cx+d)` with `Collect the integral` / `Solve for the integral`; resident
  `Polynomial division` via `poly.pdivrem`; rational quadratics with `Split the numerator`,
  `Complete the square`, `Reduction formula`), and `CASSTC` (`src/sintc.py`, 5,133 B: trig
  `tan/cot/tanh`, `Power-reduction`, `Product-to-sum`, `Pythagorean identity`, `sec^3`/`csc^3`
  cyclic IBP, `Reduction formula`, linear-radical sub, quadratic radical complete-the-square shift
  and `Trig substitution` `x=r*sin/tan/sec(u)`, `Write as exponentials`, `Half-angle substitution`
  `u=tan(arg/2)` + rewrite + solve in `u`).
  **Hardware feedback & peak-RAM fixes:** On a physical TI-84 EVO running commit `83acf70`, a
  5-integral session passed 4/5 (`x^2*e^x`, `e^(3*x)*sin(2*x)`, `(2*x+3)/(x^2+2*x+5)`,
  `sqrt(4*x^2+1)`) and hit `Out of memory` on #3 (`integrate(x*atan(x),x)`). Root causes diagnosed
  on `cas32` and fixed:
  1. `integ2b.g_decompose` loaded `CASFAC` (7.5 KB) unconditionally even for linear or
     irreducible-quadratic denominators (`x^2+1`, `x^2+2*x+5`) while `CASIN3` was live during
     `eval`; it now skips `fact` for degree-1 and Q-irreducible degree-2 denominators and drops
     `fact` immediately after `ufac`.
  2. `sintb` and `sintc` never call `g_int`/`g_radical` (and avoid `g_table`/`g_check` for
     elementary IBP and `sec^3`/`csc^3` primitives) while live: `sintb` performs `Polynomial
     division` (`x^2/(x^2+1) = 1 - 1/(x^2+1)`) using resident `poly.pdivrem` without loading
     `CASIN2`/`CASIN2B`/`CASFAC`, and `sintc` defers `g_int`/`int3.g_radical` checks to
     `sint.g_apply` after `R.drop(('sintc',))`.
  3. `integ.g_check`, `integ.g_usub`, and `sint`/`sintb`/`sintc` wrap `g_deriv`/`g_polish`/
     `g_rewrite`/`g_int`/`g_check` calls in `R.scoped(...)`, `diff.g_deriv` simplifies
     `diff(ln(abs(u)),x)` directly to `u'/u`, and `normb.g_polish`/`normb.g_iszero` avoid
     importing `CASAX` (6.9 KB) on no-op polishes or expressions that already normalize to zero.
  Also: `sdiff.py` decomposes logarithmic differentiation (`diff(b^p,x) = b^p*diff(p*ln(b),x)`),
  and `stepview.py` breaks wide multi-assignment lines at top-level `,` before `=`. On the 127
  classic integrals, only the 9 axiomatic elementary forms remain 2-step; all other 118 produce
  full multi-step proofs. `tests/test_steps.py` (80 tests), `build/micro_smoke.py`,
  `docs/INSTALL.md`, `docs/notes/STEPS.md`, `AGENTS.md`, `tests/test_archive_release.py` updated
  for 27 packs + CAS (28 files).
  **Evidence** (host and pinned 1f37194 native runtime under WSL, not hardware re-test): lint,
  framelint, source tier 4,722 + `test_shrink.py` 28/28 + 299 targeted (`shrink`, `steps`, `diff`,
  `int*`) (`--strict-depth`, not slow), bundled tier 4,723 passed (`--strict-depth --bundled`),
  `check_release.py` 8/8, archive 28 files 226,315 B (512 B launcher in RAM), 86 archive tests,
  every 32-bit `build.yml` gate (startup 95,000: 27,360 B free; `ui` 173,360; `ui_edit` 173,360;
  `ui_calculus` 189,776 and 185,680; `ui_definite` 177,456; `ui_steps` 189,776 and 193,872;
  `probe` 212,000: 55/55), `cas64` 500,000 all suites + 55/55. **Memory sweep (`cas32`):**
  `ui_steps` passes at every 2,000-byte step from **170,000 B to 194,000 B** (12 KB lower than
  v1.1.1's 182,000 B floor); all 5 user test integrals pass isolated down to **164,000 B** and
  all 5 back-to-back in one session at **173,360 B** (13,904 B free at end), 177,456 B, and
  182,000 B; the 12-case hard integral stress suite passes **12/12** at both 173,360 B and
  185,680 B. Packaging & site: `package_archive.mjs` (28 objects, 229,259 B), `archive_zip.py`
  (`dist/microcas-calculator.zip`, 168,320 B), `build/website.py` and `check_pages.py` (32 files,
  Cloudflare ready), served locally at `http://localhost:4173`. **Hardware acceptance
  (2026-11-21, `bb64b1c`, physical TI-84 EVO, installed from the local server):** all 5 test
  integrals (`integrate(x^2*e^x,x)`, `integrate(e^(3*x)*sin(2*x),x)`, `integrate(x*atan(x),x)`,
  `integrate((2*x+3)/(x^2+2*x+5),x)`, `integrate(sqrt(4*x^2+1),x)`) answered and opened their
  steps back to back in one session, 5/5 (was 4/5 on `83acf70`). Prepared as **1.2.0**
  (`build/manifest.py`, `src/menu.py`, `docs/INSTALL.md` and the two tests that repeat it); only
  packs were added since v1.1.1 (CASSTB, CASSTC), so `website/legacy-*.json` is unchanged. Not
  pushed or tagged. **New native gate `ui_steps_session`** (`build/micro_smoke.py`
  `SESSION_CASES`, `build.yml` at 173,360 and 177,456): those five integrals typed and their steps
  opened and paged back to back, each with at least its host step count. Generated and
  unit-tested on the host (`tests/test_micro_smoke.py`); **not yet run on cas32**: the WSL
  distribution holding the pinned runtimes was missing on 2026-11-21, so the gate rests on the
  earlier cas32 measurement of the same sequence (13,904 B free at 173,360).
- **v1.1.1 (on `main`, 2026-11-16; tagged at the user's request): integrals that came back
  unevaluated.** User report: a harder integral often returns as typed; is it memory, and
  would clearing memory between steps help? **Not memory.** On the pinned 1f37194 runtime a
  memory failure reads `Out of memory`; an integral that comes back as typed is one no
  strategy reached, and the same integrals came back on the desktop with no memory limit: 22
  of 75 everyday ones. Fixed (details in [notes/T2.md](T2.md)): `integ3b`/`integ3c`
  (pack CASIN3B, 979 -> about 3,600 B) is now the general change of variable
  (`t = (a*x+b)^(1/n)`, `x^n`, `e^(a*x)`, `ln(x)`, `1/x` under the root of a quadratic) and
  writes hyperbolic functions as exponentials; `g_int` ends by multiplying the integrand out;
  `g_parts` takes `u = x` beside a table factor; `g_rational` no longer stops at a quadratic
  factor the canonical form keeps with a sign (`1/(x^3+1)`). 73 of the 75 now have a
  primitive; `1/(x^4+1)` and `(x^2+1)/(x^4+1)` do not (irreducible factor above degree two).
  `x*sign(x)` gained the exact `x*abs(x)/2`, and `integrate(1/(x*sqrt(x^2-1)),x,1,2)` is the
  exact `pi/3`. Steps show the substitution, the integral in `u` and its own steps
  ([notes/STEPS.md](STEPS.md)). A wrong sign was caught on the way: `t = x^2` gave
  `abs(x)/sqrt(1-x^2)` and `g_check` accepted it (its usable points were positive); such
  changes are now written back in `x` and the integrand's roots and refused otherwise
  (`integ3c.stray`). `tests/test_integ_advanced.py` (+53: each primitive differentiated by
  SymPy at a point on either side of 0 where the integrand lives there), `test_steps.py`
  (+10 integrals). A search that fails stays under 500 trampoline steps (budget 20,000).
  Evidence, pinned runtime: lint, framelint, source 4,702 passed, bundled 4,702, 65 slow,
  check_release 8/8, archive 26 files 212,222 B (was 208,474), 86 archive tests, every 32-bit
  gate at its `build.yml` heap (startup 27,456 free; `ui` shed 63,408; `ui_edit` 60,304;
  `ui_calculus` 72,464 / 68,432; `ui_definite`; `ui_steps` at both heaps), probe 55/55
  (59,440 final), cas64 55/55. A one-off native session typed 20 of the new integrals: all 20
  answered at 189,776. Not run: EVO hardware, the Node packaging and website steps.
  **Open, older than this change: Out of memory late in a long session.** The same one-off
  session and a second one of 20 integrals that 1.0.4 already solved report `Out of memory`
  for 1 to 4 of the 20 at 185,680, 177,456 and 173,360 (1.0.4 on the second session: 1 at
  189,776, 2 at 177,456; this build: 1 and 2), mostly partial fractions, which hold `norm`,
  `int`, `int2`, `int2b` and `fact` at once. Diagnosed with a print in `go`: the refused
  request is 784 bytes with about 29 KB free, `node.N` growing from 128 to 192 slots, so it
  is fragmentation, and the retry rebuilds the same layout and fails the same way. Tried and
  dropped: reserving 256 slots before the packs load and 512 in the retry (worse at 177,456
  and 173,360), and evicting a failed strategy's pack at once in the retry (within noise).
- **v1.1.0 (on `main`, 2026-11-16; the user asked for the last release to be retagged as
  1.1.0).** The program of v1.0.4 with the version text changed (`build/manifest.py`,
  `src/menu.py`, `docs/INSTALL.md` and the two tests that repeat it) on top of e2bc59e, the
  commit after v1.0.4 that fixed the release script's repository name. No engine change.
  Local checks: release build, `tests/test_release.py`, `test_menu.py`, `test_build.py`,
  `test_packs.py` (206 passed) and the bundled release and menu tests (115). Tag `v1.0.4` and
  its Release are left in place.
- **v1.0.4 (on `main`, 2026-11-15; tagged at the user's request).** The steps work, the audit
  fixes and implicit differentiation below, released together. `main` also takes the
  `forgejo-ci` branch: the release workflow is `.forgejo/workflows/build.yml` on the Forgejo
  runner, which publishes the Release (`tools/publish-release.sh`) and deploys the `cas`
  Worker with Wrangler ([HOSTING.md](../HOSTING.md)). The user installed the pre-release build
  from a local server on an EVO and reported that it seems to work; no itemised hardware run is
  recorded. Tag `v1.0.4` names f73e020. Forgejo run 5: the build job passed and `pages` was
  updated (6e9bf4c, calculator ZIP 151,515 B); the two publishing steps failed. The Release
  step asked for `conner/src` (the script's checkout folder; fixed after the tag with
  `FORGEJO_REPO`), so the Release was created by hand through the API with the run's ZIP from
  `pages` as `microcas-v1.0.4.zip`. The Wrangler step had no `CLOUDFLARE_API_TOKEN`: the
  secrets of HOSTING.md are not set on the Forgejo repository, so **cas.connerglover.com
  still serves v1.0.3** until they are added and the job is re-run (or `pages` is deployed
  with a logged-in Wrangler). No Release on the GitHub mirror.
- **Implicit differentiation (branch `audit-fixes`, local, 2026-11-15; not pushed, not
  tagged, version still 1.0.3).** User request: no separate function; an equation typed into
  `diff` gives the implicit derivative. `diff(l=r, x, [y or n])` is dy/dx = -F_x/F_y with
  F = l-r (`diff.g_imp`); an order above 1 differentiates the last one along the curve. The
  dependent variable is the third argument when it is a name, else the equation's only other
  variable, else `y` (`diff.dep`); otherwise the message `Which variable? diff(eq,x,y)`.
  F_y = 0 (by `g_iszero`) is `Invalid argument`. The answer is the bare derivative
  (`diff(2y+6x=0,x)` -> `-3`, `diff(x^2+y^2=25,x)` -> `-x/y`), so Ans stays usable; other
  relations (`<`) stay unevaluated as before. Steps (`sdiff.g_walk`): Differentiate both
  sides, Chain rule: y depends on x, Solve for the derivative, Differentiate again.
  `tests/test_implicit.py` (22 tests, SymPy `idiff` as the oracle). The `diff` module budget
  went from 138 lines / 5 KB to 165 / 6 (2,971 B compiled). Evidence, pinned 1f37194 runtime:
  lint, framelint, source tier 4,455 passed, bundled 4,549, 65 slow, check_release 8/8,
  archive 26 files 208,474 B (was 207,384), 86 archive tests, every 32-bit gate at its
  `build.yml` heap with the readings unchanged (startup 27,568 free; `ui` shed 63,616;
  `ui_calculus` 72,720 / 68,688; `ui_definite`; `ui_steps` at both heaps), probe 55/55
  (70,848 final), cas64 55/55. A one-off native suite typed five implicit derivatives and
  opened and paged their steps at 189,776, 185,680, 177,456 and 173,360: all pass. Not run:
  EVO hardware.
- **Audit fixes (branch `audit-fixes`, local, 2026-11-15; not pushed, not tagged, version
  still 1.0.3).** User request: review the program for memory, wrong answers, general bugs
  and calculation methods, then fix all of it. Three reviews ran (a differential test of
  about 6,500 commands against SymPy, a host profile of 203 commands, a UI/runtime fuzz).
  **Memory** (pinned 1f37194 runtime, `main` at eda400c built at the same path length):
  `build/packs.py` drops the module-level int constants whose every read became a literal
  (191 names: an interned name, a dict slot and a store each); `node.B` is a 16-bit array;
  `node.keep` shares one mutable entry per rule (`RULECACHE[name][-2]`) and rebuilds a tuple
  only when a child moved; `norm.normal` forgets a subtree's fraction at its last use;
  integration strategies are tested for necessary conditions before their pack loads.
  Startup at 95,000: 21,264 -> 27,568 B free; `ui` at 173,360, idle packs shed: 59,312 ->
  63,616; `ui_calculus` at 185,680: 64,272 -> 68,688. Lowest heap from which every 1,000-byte
  step passes: `ui_steps` 188,000 -> 182,000 (and 175,000 to 180,000 pass), `ui_definite`
  171,000 -> 163,000, `ui_calculus` 177,000 -> 168,000. Archive 203,690 -> 207,384 B.
  Tried and dropped: `node.NX` as a fixed 16-bit array (floors got worse).
  **Wrong answers fixed** (`tests/test_audit.py`, 72 tests): float powers by squaring
  (`node.npowi`: MicroPython 1.12 takes `complex ** n` in polar form, so `approx(-2)^2` was
  `4.0-9.8E-16*i` on the pinned runtime only); an expression that still holds `oo` is no
  finite value (`limitb.held`: `limit(2^x/x,x,oo)` gave 0, and convergent improper integrals
  and sums said Diverges); no L'Hopital through floor/ceil, one floor term is squeezed; the
  numeric limit samples off the powers of ten and keeps only agreed digits; `solve(abs(x)=x)`
  is `Cannot solve`, not `Every x`; systems keep the branch where an equation vanishes for
  every value of the eliminated unknown; a root where a subexpression leaves the reals is
  dropped (`A.LEFTREAL[1]`); the numeric root search reaches +-1E6, finds touching roots, and
  an empty search says `No root found`; ODE equilibria of degree 3 to 8; products whose
  factors overflow a double go by logarithms (`alg.nlog`: `1.0001^7000`); quadrature shows
  the digits its endpoint samples support; huge degrees fail softly.
  **Session fixes:** F5 on an older entry leaves Ans; a store that keeps nothing says
  `Not stored` (a `Done` result, a relation's `true`); `+ C` only while the line is still an
  antiderivative; steps are refused for a message entry and not offered for a stored result
  or a decimal input; a break in a steps job leaves no steps; 256 expansions per line.
  **Faster:** rationals by the gcd of the small parts (`sum(1/(k^2+1),k,1,1000)` 659 -> 19 ms
  host); `mul_` skips radical bookkeeping without radicals; integer factoring proves large
  primes by Miller-Rabin with 13 bases (12 pass 318665857834031151167461) instead of 330,000
  divisions; trig rule sets are skipped where none can fire (identical output on 2,100 random
  commands); a sum that keeps a term per step stays formal at once.
  **Left as they are, on purpose:** `integrate(1/x,x,-a,a)` with symbolic bounds is F(b)-F(a);
  inverse hyperbolics near 0 and off the real domain; lowercase `1e3` is `e3`; `purge` of a
  missing name and `Done` leaving Ans (both asserted by tests). **Not attempted** (estimates
  with a risk of wrong answers): a Gauss rule before tanh-sinh, lazy rule-set compilation,
  one-sided reuse in two-sided limits.
  **Evidence** (host and native, not hardware), under WSL with the pinned runtime: lint,
  framelint, not-slow `--strict-depth` source tier (4,433 passed, 180 artifact skips) and
  `--bundled` (4,527 passed), 65 slow tests, `check_release.py` (8/8), `archive.py` (26
  files, 207,384 B), `tests/test_archive_release.py` (86), cas32 startup 95,000, `ui` and
  `ui_edit` 173,360, `ui_calculus` 189,776 and 185,680, `ui_definite` 177,456, `ui_steps`
  189,776 and 193,872, probe 212,000 (55/55, 71,488 final), cas64 500,000 (55/55). Not run:
  `package_archive.mjs`, `archive_zip.py`, the website build. Several per-file line and KB
  budgets in `build/manifest.py` and the part-size bounds of `tests/test_solve.py` were
  raised for the new code; no heap gate changed.
  **Pending:** an EVO run (the float-power fix and the lower floors are native evidence
  only), and the user's choice of merge, version and tag.
- **Step-by-step working (on `main`, pushed 2026-11-14 at the user's request; not tagged, version
  still 1.0.3).** User request: steps as FlowCE and CalcPlex show them, in FlowCE's manner, with
  the heap as the first concern. ENTER on the empty line after an exact derivative, integral,
  limit or solved equation (the hint row reads `ENTER: steps`) opens a steps screen: numbered
  rule titles with 2D working, the entry's answer last. Design and everything measured on the
  way: [notes/STEPS.md](STEPS.md). In short: nothing is recorded while a command runs; a
  `steps` job parses the history entry again and one walk per command (packs CASSTD, CASSTI,
  CASSTA; the screen CASSTV) builds nodes only, printed after the families gave way; a
  definite integral is not computed again. 26 files (25 packs and CAS), 203,690 B.
  **Cost to a session that never asks for steps** (pinned 1f37194 runtime, same path length
  as `main`): 224 B at boot, about 750 B with the engine loaded (table in
  [FASTBOOT.md](FASTBOOT.md#steps-2026-11-14)); the ten commands of the steps suite typed
  without steps pass from 176,000 B on both builds.
  **Found on the way, and true of `main` too:** MicroPython's pool for interned names 1,261 to
  2,540 is one 5,136-byte block allocated when name 1,261 is interned, wherever it fits; its
  failure reads `allocating 1280 bytes`. Every session of some length crosses that line. Met
  while a menu is imported beside the view pack on a split heap it cannot be had, and the menu
  then cannot open at all; on `main` the tested session missed that by ten names. The first
  steps job of a session now crosses the line deliberately on an emptied heap
  (`stepview.warm`). A session without steps is as exposed as before; crossing at engine load
  would cost about 7 KB there and break the 177,456 gate, so that is left as a decision.
  **Evidence** (host and native, not hardware), run under WSL with the pinned runtime: lint,
  framelint, not-slow `--strict-depth` source (4,540 passed) and `--bundled` (4,453 passed, 86
  artifact skips before the archive existed), 65 slow tests, `check_release.py` (8/8),
  `archive.py` (26 files, 203,690 B), `tests/test_archive_release.py` (86), cas32 startup
  95,000 (21,264 B free), `ui` 173,360 (59,312), `ui_edit` 173,360 (56,256), `ui_calculus`
  189,776 (68,304) and 185,680 (64,272), `ui_definite` 177,456, the new `ui_steps` at 189,776
  and 193,872 (nine commands with their steps opened and paged), probe 212,000 (55/55, 69,392
  final), cas64 500,000 (all suites, 55/55, 260,672 final), `package_archive.mjs` (26 objects,
  206,422 B) and `archive_zip.py` (153,081 B). `ui_steps` passes at every heap from 188,000 to
  198,000 in 1,000-byte steps; from 180,000 to 187,000 the steps of the two heaviest integrals
  report `Out of memory` and the session goes on. On this Windows clone the not-slow source
  tier has the same 6 failures as the unchanged commit (`test_hugepow`, `test_norm`,
  `test_sums`) and the Node installer tests the same 4 (CRLF copies of
  `website/legacy-*.json`). Not run: the website build.
  **Pending:** an EVO run, which alone can show the time of the first steps request of a
  session (it imports CASSTV and CASMNU once and reloads the command's families), whether the
  steps of the heaviest integrals fit, and how the steps screen reads on the device; and the
  user's choice of merge, version and tag (INSTALL.md, which ships in the ZIP, describes the
  steps key).
- **Definite integrals fit the heap (on `main`, local, 2026-11-06; not pushed, not tagged, version
  still 1.0.3).** User report: definite integrals answered `Out of memory` on the EVO while the
  antiderivative passed. Reproduced at 173,360 B on the pinned runtime: 7 of 8 everyday definite
  integrals failed, by heap fragmentation rather than exhaustion. A continuous integrand is now
  proved so by interval arithmetic (`defintd.g_clear`) and loads no solver or limits pack; the
  primitive is found before CASDEF loads (`integ.g_prim`, called by the parser); floor and ceil
  integrands skip the primitive search; quadrature keeps a running sum, not a table. Worst single
  command 183,712 -> 169,376-172,448 B, worst session 185,664 -> 172,352-174,400 B; table and limits
  in [FASTBOOT.md](FASTBOOT.md). New native suite `ui_definite`, in `build.yml` at 177,456 B
  (rejected by the old build). **Evidence** (host and native, not hardware), run under WSL with the
  pinned 1f37194 runtime: lint, framelint, not-slow `--strict-depth` source (4,296 passed) and
  `--bundled` (4,390 passed) with 1 failure each, `test_publish_site`, because that scratch copy
  omitted `website/`; it passes in the repository (27 with `test_workflow` and `test_micro_smoke`).
  65 slow tests, `check_release.py` (8/8), `archive.py` (22 files, 193,101 B),
  `tests/test_archive_release.py` (86), cas32 startup 95,000 (21,776 B free), `ui` 173,360 (60,064),
  `ui_edit` 173,360 (56,912), `ui_calculus` 189,776 (69,056) and 185,680 (65,024), `ui_definite`,
  probe 212,000 (55/55, 70,272 final), cas64 500,000 (55/55, 262,400 final), `package_archive.mjs`
  (22 objects, 195,409 B), `archive_zip.py` (143,854 B). 1,531 definite-integral inputs give
  identical records to v1.0.3; 14,659 `g_clear` proofs on random expressions had no counterexample.
  Not run: the website build. **Pending:** an EVO run, and the user's choice of push, version and tag.
- **v1.0.3: discontinuous calculus and choice boxes (on `main`, 2026-11-05; tagged at the user's request).**
  User requests. (1) A derivative or integral of a discontinuous function no longer repeats the
  input. Definite integrals of floor, ceil and sign are split at their jumps (`src/defintd.py`,
  in the CASDEF pack) and answered as flagged approximations; `sign` has an exact primitive;
  anything with no value is a message (`No closed form: the function has jumps or gaps`, `No
  result: the integrand is not continuous`, `Too many break points`). Formal results of smooth
  or unknown functions stay (`integrate(e^(-x^2),x)`, `diff(g(x),x)`). The answer row now reads
  `Approximation, not exact` with the label `approx` for every F_APPROX answer, which the UI
  never showed before. (2) Choice boxes (`ui.CHOICE`, MATHPRINT.md): the Riemann method and the
  limit side take number keys only. `MAXJUMPS` is 24: 32 jumps fit the native 185,680 and 189,776
  heaps and 40 ran out of memory, so `ui_calculus` now runs a 24-jump integral (9 commands).
  **Evidence** (host and native, not hardware): lint, framelint, not-slow `--strict-depth` source
  and `--bundled` (4,420 passed, 6 failed; the same 6 in `test_hugepow`, `test_norm` and `test_sums`
  fail on the unchanged commit on this Windows clone, `test_sums` for want of `signal.SIGVTALRM`),
  44 slow tests before the `MAXJUMPS` change, `check_release.py` (8/8), `archive.py` (22 files,
  191,164 B), `tests/test_archive_release.py` (86), and with the pinned 1f37194 runtime under WSL:
  cas32 startup 95,000 (21,776 B free), `ui` 173,360 (60,048), `ui_edit` 173,360 (56,928),
  `ui_calculus` 189,776 (69,040) and 185,680 (65,008), probe 212,000 (55/55, 72,240 final), cas64
  500,000 (55/55, 264,736 final). Not run: `package_archive.mjs`, `archive_zip.py`, the Node tests
  and the website build (no installer change). **Accepted on the user's EVO (user report, 2026-11-05)** from the locally built installer; no device timings or transcripts were recorded. **Pending:** a release tag, if the user wants one.
- **Faster installer cleanup and website README link (on `main`, 2026-10-22; not tagged).**
  User request: the installer reads the calculator's directory listing once, deletes every
  Python object named in a recorded release (`website/legacy-*.json`) or the current package
  that the send would not overwrite in place, then sends the package. It no longer reads
  each same-name file back over USB and hashes it (one `calc_recv_var` per file, 22 on an
  upgrade from packs-v1 and up to 238 from v1), and no longer loads TIVarsLib in the
  browser to fingerprint the package. Trade-off the user chose: a user's own program
  named `CAS` or with a recorded `CAS*`/`CV*` name is overwritten or deleted instead of
  kept; the help text and INSTALL.md say to rename such a program first. The site copy
  matches; README links the installer at cas.connerglover.com. Evidence: `node --test
  website/tests/installer.test.js` 29 passed, 1 skipped (on this Windows clone the four
  legacy-record reproducibility tests need LF copies of `website/legacy-*.json`;
  `core.autocrlf=true` makes them fail with or without this change);
  `tests/test_publish_site.py` and `tests/test_workflow.py` (22 passed). Not run: the
  website build and `check_pages.py` (no compiled archive in this clone) and a USB
  install on an EVO. The live site (pages from v1.0.1) still says cas-evo until a tag
  run publishes the MicroCAS site.
- **v1.0.1 merged to `main` (2026-10-22).** `origin/main` is 880db52 (the v1.0.1 final
  acceptance below). `git ls-remote` shows a remote annotated tag `v1.0.1` naming 880db52;
  its tag run and Release asset (`cas-evo-v1.0.1.zip`) were not checked from this clone, so
  the tag and its delivery remain the user's step to confirm. No EVO run of v1.0.1 is recorded.
- **v1.0.2 on `mathprint`: the product is named MicroCAS (user decision, 2026-10-22; local,
  not pushed or tagged).** MicroCAS is the name inside the code and on every screen,
  page and document a user or reader sees; the GitHub repository stays **cas-evo** (its URLs,
  `connerglover/cas-evo`, the publisher's generator path) and the Cloudflare Worker stays
  `cas`. The RAM launcher stays **CAS** (`CAS.8xpy2`) and the pack names (CASUI, CASUX,
  CASK1, ...) are unchanged. Changed: Setup row `About MicroCAS` and the About screen
  `MicroCAS 1.0.2 / TI-84 EVO`; `VERSION` 1.0.2 (`release.json`/`archive.json` `release`);
  the download `dist/microcas-calculator.zip` (Release asset `microcas-<tag>.zip`, CI
  artifacts `microcas-calculator` and `microcas-web-installer`, build input
  `dist/microcas-packs.zip`); the installer site (title, headings, copy, messages, licenses
  page; the help says earlier versions released as cas-evo are recognized); README,
  INSTALL.md (names the former cas-evo files), AGENTS.md, PRODUCT.md, root and engine
  DESIGN.md, HOSTING.md, PACKAGING.md, UI.md and device-python.md. Kept: the internal
  module `casevo` (entry source `src/casevo.py`, `manifest.ENTRY`), the legacy device
  name `CASEVO` and the `website/legacy-*.json` records (file names and hashes of earlier
  releases, so the installer still recognizes and replaces them), the transport's
  `/casevo-*` scratch paths, `CAS_EVO_*` test variables, `website/package.json`'s package
  name, probe sources and dated historical notes. `build/release.py` still removes a stale
  `cas-evo-packs.zip` and `build/website.py` a stale `cas-evo-calculator.zip`.
  **Host and native evidence** (final acceptance 2026-10-22; not hardware): lint,
  framelint, the not-slow suite with `--strict-depth -n 4` (4,350 passed), `release.py`
  (launcher `CAS.py` 512 B), `transfer.py` on `CAS.py` and `dev/CVTEST.py` (5,533 B), the
  same suite `--bundled` (4,350 passed), `check_release.py` (packaged self-test, strict depth
  8/8), `archive.py` with the pinned v1.12 `mpy-cross` (22 files, 188,955 B; only the About
  texts changed), `tests/test_archive_release.py` (86), cas32 startup 95,000 (21,840 B
  free), `ui` 173,360 (60,672 B free after shedding idle packs), `ui_edit` 173,360
  (57,712), `ui_calculus` 189,776 (74,960) and 185,680 (70,928), probe 212,000 (55/55,
  63,376 final), cas64 500,000 (all suites, 55/55, 267,072 final), `package_archive.mjs`
  (22 objects, 191,263 B), `archive_zip.py` (`microcas-calculator.zip`, 25 entries,
  136,945 B, reproducible), `sha256sum --check SHA256SUMS` and the Node installer tests
  (31). The calculator ZIP was copied to `dist/microcas-v1.0.2.zip`, SHA-256
  `8a26acc166c0ff9176fc2bdcfcda32e4c6738de124059bbef227145ae7a25081`. `build/website.py` could not finish here: fetching the WebTILP source archive got
  HTTP 403 from this session's proxy, so `check_pages.py` on a full site was not run (its
  unit tests pass). **Pending:** the user's merge and `v1.0.2` tag (INSTALL.md ships in the
  ZIP), the tag run's `microcas-v1.0.2.zip` asset and pages update, and an EVO run.
- **v1.0.0 accepted on the user's EVO (user report, 2026-10-22).** The user merged
  `mathprint` into `main`, tagged `v1.0.0` and reported that it works on their TI-84 EVO,
  F-key row included. The remote tag `v1.0.0` is annotated and names 22b0464 (the F-key row
  and its review fixes; `origin/main` and `origin/mathprint` are the same commit); this
  clone's local `v1.0.0` tag still names 8bb69b5 and was left alone. No device timings or
  transcripts were recorded.
- **v1.0.1 in progress on `mathprint` (local, not pushed or tagged; 2026-10-22).** User
  requests: CLEAR on a highlighted history cell deletes that entry, input and answer,
  selects the older one (the newer one when the oldest went) and returns to the edit line
  when the history is empty; Ans and variables stay (MATHPRINT.md §0.14). Every text the
  calculator shows was re-read for the current UI (§0.15): `Press math` on the empty page,
  capitalized status texts and engine messages, help tips that match the F-key row (quit is
  2nd MODE), `Order (empty: 1)`-style argument help, shorter catalog explanations. Version
  1.0.1 (`build/manifest.py`, About, INSTALL.md, `release.json`/`archive.json`). The code
  was minimized with the same methods and results (UI: shared state read once, menu keys
  through `ui.kmap`; core: one-character token table, merged comma and sign rules; families:
  repeated pure calls and dead branches removed, the test-only `polyb.bezout` and
  `polyc.mrel` dropped), and the line/KB budgets of the touched modules lowered.
  **Host and native evidence** (not hardware): lint, framelint, the not-slow suite with
  `--strict-depth -n 6` in source and bundled tiers (4,313 passed; four bezout/mrel unit
  tests went with them), the slow suite of the touched engine modules (65 passed),
  `build/release.py`, `build/archive.py` with the pinned v1.12 `mpy-cross`,
  `tests/test_archive_release.py`, and every native heap of `build.yml` on cas32/cas64
  (startup 95,000; ui and ui_edit 173,360; ui_calculus 189,776 and 185,680; probe 212,000
  at 55/55; cas64 500,000 at 55/55). Compiled v1.0.0 → v1.0.1: CASUX 31,218 → 30,884 B,
  CASUI 3,490 → 3,486 B, CASMNU 8,732 → 8,511 B, CASALG 19,817 → 19,076 B, CASPR 12,173 →
  11,925 B, archive 206,030 → 203,960 B; native cas32 result heap after shedding `ui`
  58,976 B, `ui_edit` 56,016 B, `ui_calculus` (185,680) 69,232 B; T1-T3 corpus CPU time
  unchanged (19.65 s v1.0.0, 19.39 s v1.0.1, three interleaved rounds).
  Review: about 8,000 inputs collected from the tests, corpora and golden files, run through
  `run.go` in RAD and DEG with four F5 forms each, give identical records, history, Ans and
  variables on v1.0.0 (22b0464) and v1.0.1 apart from the intended message texts. It found
  one bug that was already in v1.0.0: F5 on an answer whose form is too long to print, for
  example `(x+1)^150`, showed `Internal error: TypeError`. That form is now skipped (archive
  203,965 B; native heaps unchanged). Not checked on hardware: whether a CLEAR pressed to
  cancel a computation also reaches `wait_key` afterwards. If it did, cancelling an F5 started
  in the history would also delete the selected entry.
  Final acceptance at dbd2458 reran the whole chain: both not-slow tiers (4,315 passed),
  the archive tests (86), every native heap above (cas32 result heap before shedding: `ui`
  33,456 B, `ui_edit` 30,496 B, `ui_calculus` at 189,776 47,744 B), `package_archive.mjs`
  (22 transfer objects), `archive_zip.py` (142,596 B zipped, copied to
  `cas-evo-v1.0.1.zip`), `SHA256SUMS` and the Node installer tests (31).
  Engine int constants (user request, after f218b91): the engine packs (`INLINE` kinds core,
  family, soft, aux) now read module-level ints such as `K.NUM` or `P.X_DEG` as literals,
  as the UI packs already did (rule: PACKAGING.md; run's patched loader tables such as
  `EVDICT` excluded). Compiled archive 203,965 → 188,805 B (CASK1 22,177 → 20,852,
  CASK2 17,963 → 16,647, CASALG 19,076 → 17,263, CASPR 11,925 → 10,569, CASIN 12,128 →
  10,688, CASLIM 10,845 → 9,200; CASUI/CASUX unchanged), `release.py` estimates 184,332 →
  175,324 B, ZIP 142,596 → 136,777 B. Native cas32 (both builds run through the same
  `dist/archive-smoke` path; heap readings depend on that path's length): startup 95,000
  leaves 19,936 → 21,840 B free; result heap `ui` 33,456 → 38,208 B, `ui_edit` 30,496 →
  35,248 B, `ui_calculus` 47,744 → 52,496 B (189,776) and 43,712 → 48,464 B (185,680); probe
  212,000 at 55/55, final heap 68,032 → 63,376 B only because the loader, with more room,
  now keeps CASLIM resident at the end (with CASLIM cleared: about 71,800 B); cas64 500,000
  at 55/55, final heap 264,064 → 267,072 B. Every native transcript is identical apart from
  heap readings.
  Differential: the 4,987 distinct inputs of the tests, corpora and golden files in RAD and
  DEG (9,974 evaluations) plus three F5 forms of each answer (19,863), run through the
  packed release, give the same 29,837 result records before and after. Speed unchanged:
  native cas32 corpus timing (330 inputs × 3) 1,669 → 1,681 ms (mean of three, noise), the
  55 probe diagnostics 526 → 496 ms (cas32), host differential 50.1 → 50.0 s. Checks: lint,
  framelint, both not-slow tiers with `--strict-depth` (4,338 passed each; a `-n 6` bundled
  run had one host-timing flake in `test_dense_line_host_time_guard`, which passes alone and
  reads `dist/device`, not the packs), `check_release.py` (strict depth 8/8, as before),
  `tests/test_archive_release.py`, `build/linemap.py`, `package_archive.mjs` (22 objects),
  `archive_zip.py` (copied to `cas-evo-v1.0.1.zip`) and the Node installer tests (31).
  Review of the inliner: two constructed cases compiled wrongly and now do not (a
  comprehension in a default argument rebinding a constant's name; keyword-only and
  positional-only parameters, which the device lint already rejects, now fail the build), and
  the `setattr(m, k, None)` exemption holds only in run. The shipped packs are byte-identical;
  every changed AST node of the merged packs (2,473, 167 names) is a reference replaced by its
  own value; the differential (29,837 records) and the native suites were rerun with the same
  results.
  Final acceptance at a71ee7f (engine constants): lint, framelint, the not-slow suite in
  source and bundled tiers with `--strict-depth -n 6` (4,342 passed each), the slow suite
  (65 passed), `release.py`, `transfer.py`, `check_release.py` (strict depth 8/8),
  `archive.py` (22 files, 188,805 B), `tests/test_archive_release.py` (86), every native
  heap above, `build/linemap.py` on engine-pack lines and tracebacks, `package_archive.mjs`
  (22 objects, 191,113 B), `archive_zip.py` (136,777 B zipped, copied to
  `cas-evo-v1.0.1.zip`, SHA-256
  `56252014b93109d5d075f55be0fe15e9feb5a5b6524be7cc4975e28717612b74`), `SHA256SUMS` and the
  Node installer tests (31).
  Earlier-history indicator (user request, after 0b967ac): while older entries are hidden
  above the history page, a stroked up arrow (`draw.GLYPHS['|up']`) and `Press up for
  earlier entries` sit at rows 21..35 in SUB; an entry with older ones above stays below row
  38, so the band is reserved only while entries are hidden (MATHPRINT.md §7.1). Full redraws
  only; `tests/test_history_more.py` (6: long/short history, tall entries, scroll mode at
  newest and oldest, CLEAR until it fits, no draws while typing). README rewritten (short,
  screenshot in `.github/assets/`).
  Final acceptance at 00abb82: lint, framelint, the not-slow suite in source and bundled tiers
  with `--strict-depth -n 4` (4,349 passed each), `release.py`, `transfer.py`,
  `check_release.py` (strict depth 8/8), `archive.py` (22 files, 188,953 B; CASUX 30,884 →
  31,011 B, CASUI 3,486 → 3,508 B), `tests/test_archive_release.py` (86), cas32 startup
  95,000 (21,840 B free, unchanged), `ui` 173,360 (result 38,208 → 38,000 B), `ui_edit`
  173,360 (35,248 → 35,040 B), `ui_calculus` 189,776 (52,496 → 52,288 B) and 185,680
  (48,464 → 48,256 B), probe 212,000 (55/55, 63,376 B final) and cas64 500,000 (all suites,
  55/55), `package_archive.mjs` (22 objects, 191,261 B), `archive_zip.py` (136,902 B zipped,
  copied to `cas-evo-v1.0.1.zip`, SHA-256
  `785dc3283453dd93b1654f6be72c4a9cd450639cbff4e7867b476185251cb46a`), `SHA256SUMS` and the
  Node installer tests (31).
  **Pending:** an EVO run of v1.0.1, and the user's merge and `v1.0.1` tag to deliver it
  (INSTALL.md ships in the ZIP).
- **Hardware acceptance (user report, 2026-10-22).** The user ran the MathPrint
  test builds on their TI-84 EVO and reported that they work (the latest build
  delivered before this report was `cas-evo-678d16d.zip`: launcher CAS, no
  CVTEST, Nspire names, argument boxes and the argument help row). This is the
  first actual EVO acceptance of the MathPrint editor; no device timings or
  transcripts were recorded.
- **Release v1.0.0 on `mathprint` (tag `v1.0.0`; 2026-10-22).** User requests: the theme function is gone (one light palette,
  no F3 row, `R.SET = {'deg': 0}`); MathPrint is the only entry (the Classic
  setting and its code paths are removed; the internal 1D fallback for
  over-cap/out-of-memory lines and after a panic stays); the answer's form label
  (`exact`, `decimal`, ...) moved from the footer (`exact  F4`) to the top right
  of the status row, left of the modifier chip, hidden while a status message
  needs the room; the empty page reads `Press math or menu`; F2 (tab `hist`)
  and up scroll the history instead of opening the recall menu (VARS keeps Ans,
  variables and functions), with TI-Nspire cell selection: up/down between
  entries, left the input, right the answer (a wide answer scrolls first), the
  band behind that cell only, ENTER copies the cell into the edit line
  (MATHPRINT.md §0.12). The workflow now runs only for `v*` tags, published
  Releases and manual dispatch, attaches `cas-evo-<tag>.zip` to the tag's
  Release (creating it if needed) and publishes the website from tags only
  (HOSTING.md); `release.json` and `archive.json` record `release: 1.0.0`.
  **Host and native evidence** (not hardware): lint, framelint, the not-slow
  suite in source and bundled tiers (4,268 passed each), `build/release.py`,
  `build/transfer.py`, `build/archive.py` with the pinned v1.12 `mpy-cross`,
  `tests/test_archive_release.py`, `build/package_archive.mjs`,
  `build/archive_zip.py`, checksums, `node --test website/tests/*.test.js`
  (31 passed), the workflow YAML loads, and every native heap of `build.yml`
  passes on cas32/cas64. Compiled sizes: CASUX 31,480 → 30,998 B, CASUI
  3,794 → 3,515 B, CASMNU 9,068 → 8,696 B, archive 206,945 → 205,799 B; native
  cas32 `ui` boot heap 120,416 → 121,104 B free and result 31,920 → 32,528 B,
  `ui_calculus` (189,776) result 45,872 → 46,816 B. `build/website.py` could not
  download the WebTILP source archive in this sandbox (HTTP 403), so the website
  assembly and `check_pages.py` ran only in earlier CI. **Pending:** the first tag
  run (Release upload and pages publication have not been observed; the account
  was out of Actions minutes) and an EVO run of the changes made after the
  accepted 678d16d build (status-row form label, history selection and copy,
  theme and Classic removal).
- **v1.0.0 F-key row (on `mathprint` after the `v1.0.0` tag; 2026-10-22).** The
  user's approved design (MATHPRINT.md §0.13): the plain row reads `Alg Calc Trig
  More Forms` (F1-F4 open the menu on the Algebra, Calculus, Trig and More tabs;
  F5 cycles the focused or selected answer's forms, as < >, and does nothing
  without an answer); while the 2nd chip is lit it reads `All Tmpl Test Setup
  Help` (All tab, template picker, TEST picker, Setup, help for the command at
  the caret), repainted only when the layer changes. MATH opens the tab used
  last (Algebra at first, tabs switched inside the menu count); 2nd MATH, VARS,
  MODE and 2nd 0 are unchanged. The `hist` tab is gone: up scrolls the history,
  CLEAR or down past the newest entry leaves it. INSTALL.md (which ships in the
  ZIP), DESIGN.md §16, notes/UI.md and MATHPRINT.md are updated. **Host and
  native evidence** (not hardware): lint, framelint, the new
  `tests/test_fkeys.py`, the not-slow suite in source and bundled tiers (4,299
  passed bundled; source 4,298 plus the host-timing guard
  `test_dense_line_host_time_guard`, which failed once under `-n 6` load and
  passes alone), `build/release.py`, `build/transfer.py`, `build/archive.py`
  with the v1.12 `mpy-cross`, and every cas32/cas64 native heap of `build.yml`.
  Estimates CASUX ~29,031 → ~29,218 B, CASUI ~3,417 → ~3,388 B; compiled
  CASUX 30,998 → 31,218 B, CASUI 3,515 → 3,490 B, CASMNU 8,696 → 8,732 B,
  archive 205,799 → 206,030 B; native cas32 `ui` boot heap 121,104 → 120,848 B
  free, result after shedding 59,136 → 58,208 B, `ui_calculus` (185,680) 69,184
  → 68,464 B, `ui_edit` 55,968 → 55,376 B. **Pending:** an EVO run of the
  F-key row, and a new release tag to deliver it (and the updated INSTALL.md)
  to users; nothing is pushed or tagged.
- **packs-v1 is merged into local `main`**: `perf/fast-boot` was fast-forwarded
  from 177779f through the verified fixes at **1e06608**, as requested on
  2026-10-12. It is not pushed and CI has not run on it. Remote main remains
  177779f; pages still publishes source commit 25b83b0 until main is pushed
  and CI passes. The merge changed no tested source bytes;
  see [v1 delivery](#v1-delivery-published-superseded) below.
- **MathPrint branch `mathprint` (local, not pushed; 2026-10-20).** The 2D
  editor ([notes/MATHPRINT.md](MATHPRINT.md)) grew CASUX from 11.6 KB to
  34.8 KB of bytecode. The shrink review (MATHPRINT.md §0.9) brings it to
  29.3 KB (native import heap 41.8 KB to 34.6 KB) without dropping a feature:
  native cas32 `ui` result-screen heap 26,960 to 34,320 B free (54,016 before
  MathPrint), boot 115.5 KB to 123.0 KB (142.4 KB before), `ui_calculus` passing
  from 179,632 B, `ui_edit` from 166,384 B; every CI heap passes. Harness
  evidence only; no EVO run of the MathPrint build yet. The empty page no
  longer shows the "cas-evo" title and tagline.
- **QPL changes on `mathprint` (local, not pushed; 2026-10-21).** Q1: the
  diagnostic CVTEST no longer ships (it took 5.5 KB of calculator RAM); the
  package is 21 packs plus one launcher, 22 files, and CVTEST is built to
  `dist/dev/` for the native CI suites only. Q2: the launcher is `CAS` (was
  CASEVO). The installer now records packs-v1 and the two delivered MathPrint
  test ZIPs (`website/legacy-*.json`), so it upgrades their packs and removes
  their CASEVO/CVTEST on an exact match instead of stopping. Q3: menus,
  catalog, find, help and the template picker use the Nspire's command names.
  Q4: every empty argument of a plain call is a box. Q5: the hint row explains
  the argument at the caret and whether it is required (MATHPRINT.md §0.11).
  CASUX 29,736 → 31,480 B, CASUI 3,777 → 3,794 B, CASMNU 9,039 → 9,068 B;
  native cas32 `ui` boot heap 122,576 → 120,560 B and result 34,000 → 32,064 B
  free; every CI heap passes (startup, ui, ui_edit, ui_calculus at 189,776 and
  185,680, the 55-case probe at 212,000, cas64). Harness evidence only.
- **Device report on v1, 2026-10-11.** The v1 package (236 archived libraries
  plus two RAM launchers) took **5 min 30 s** on the user's EVO and then failed
  with `TypeError: function takes 1 positional arguments but 3 were given` at
  line 64 of `CVP00051.py`, `G.setColor(*COLORS['BG'])`, the first drawing call
  of `ui.boot`. `ti_graphics.setColor` takes one positional argument on the EVO.
  Boot needed 51 archive imports (about 6.5 s each if the reported boot time is
  amortized across them; individual device imports were not timed), and
  function pages evicted each other, so alternating calls re-imported them
  continuously. The analysis is in [notes/FASTBOOT.md](FASTBOOT.md).
- **What changed.** The UI draws only through `ti_draw` with the semantics
  CalcPlex documents from the device, and the lint rejects `ti_graphics` in
  `src/`. CASEVO imports only the UI and draws its first screen after two archive
  imports (CASUI, CASUX); the engine loads on the first ENTER, or a menu that
  needs it, with boot and engine load times in the status line. Device modules
  are merged into **21 packs** (ui, core, family, soft, view and aux kinds;
  `build/manifest.py` `PACKS`) plus the two launchers: 23 files, largest pack
  22,121 bytes compiled; the archive holds 191,697 bytes in all. Identifier
  shrinking works across packs. Phase payloads, function pages and namespace
  initializers are gone (`build/phases.py`, `build/function_pages.py`,
  `build/archive_modules.py`, `build/memory_report.py`, `build/check_archive.py`
  and their tests were removed). The loader evicts whole packs, clears evicted packs (`EVDICT`),
  removes half-run modules after a failed import and retries after MemoryError.
  The browser installer removes v1 files whose contents exactly match the
  recorded release (`website/legacy-v1.json`). The T1/T2/T3 and UI feature set
  is unchanged.
- **Giant exact powers** (from CalcPlex's design: keep giant powers as powers
  instead of freezing). `3^(2^20)` gives `3^1048576` and `2^100000*2` gives
  `2^100001` at once, where v1 said "number too large". The code is the aux pack
  CASBIG, loaded only when a command meets a giant power. The final review
  preserves ordinary folded integers and rejects unsupported giant algebra
  before it can produce false nonzero tests or roots. Denominators are no longer
  factored in a number kernel or past
  degree 64, which had made `1/(2^100000+1)` (and, before this work,
  `1/(x^2000+1)`) run for minutes without a cancel check.
- **CI gates** (`.github/workflows/build.yml`), all on the compiled packs with
  native MicroPython v1.12: startup at 95,000 bytes (32-bit, `startup`), UI
  arithmetic at 173,360 (`ui`), the UI calculus session at 189,776
  (`ui_calculus`), the 55 diagnostics at 212,000 (`probe`), and the UI,
  calculus and diagnostic suites at 500,000 bytes on 64-bit. v1 ran all three
  32-bit suites at 173,360. That figure was the free heap after a probe imported
  `ti_plotlib`, `ti_graphics`, `ti_image` and more, which CASEVO does not
  import; PROBE3 measured **185,296 bytes free at program start**, and 189,776
  is that plus the 4,480 bytes the harness uses. The 55 diagnostics run at
  212,000 because one long session fragments the heap (below).

The historical table below records the initial 2026-10-11 build. Final reviewed
results follow it; do not use the older free-heap figures as current evidence.
The measured results come from a 32-bit **MicroPython v1.12 harness (unix
port compiled to wasm32)**, which reproduces CI's recorded v1 CVTEST free heap
(66,768 versus 66,704 bytes). They are harness measurements, not device
acceptance. The original UI arithmetic script had a stale plus-key code; its
result is superseded by the corrected `2+3=5` check in the final review.

| check | v1 | packs-v1 |
| --- | --- | --- |
| archive imports to the first key | 51 | 2 (CASUI, CASUX) |
| imports, first `2+3` after boot | 25 | 4 |
| imports, 7 UI calculus cases (5 definite integrals) | 2,806 (host count) | 29 (host count); 43 at 212,000 B, 51 at 196,000 |
| imports, 10 light commands | - | 24 at 185,296 B, 34 at 173,360 |
| files on the calculator | 238 | 23 |
| startup on a 95,000-byte heap | 13,520 B free | 16,912 B free |
| `2+3` UI session, 173,360-byte heap | pass | pass |
| 7 UI calculus cases, 173,360 | pass | fail (definite integrals: Out of memory) |
| 7 UI calculus cases, 189,776 | pass | pass, under 2 KB to spare |
| CVTEST 55 cases, 173,360 | 55/55 | 40/55 |
| CVTEST 55 cases, 189,776 | 55/55 | 53/55 |
| CVTEST 55 cases, 196,000 / 204,000 / 212,000 | 55/55 | 54/55 / 55/55 / 55/55 |

**Known limitation.** Packs keep whole families and the full core resident, so
the heaviest definite integrals need roughly 15-40 KB more heap than v1 and sit
near the measured device limit. Long CVTEST sessions end in a fragmented heap:
at the failures 25 KB was free but the largest free run was under 1.2 KB. Only
EVO runs can show whether these cases fit on the calculator.

- Cloudflare and hosting are unchanged from the v1 delivery. Cloudflare
  dashboard connection, a live Worker, DNS and HTTPS at
  **cas.connerglover.com** have not been verified; use [HOSTING.md](../HOSTING.md).

### Final review, 2026-10-12

- **Acceptance:** 3,138 source tests and 3,138 bundled tests pass with
  `-m 'not slow' --strict-depth`, including the archive compiler-input tests;
  each run deselects 65 slow cases and has no artifact-dependent skips. The
  154 focused checks also pass, including ten slow giant-power oracle seeds.
  Device lint, frame lint, packaged self-test (8/8 depth), Markdown link targets
  and `git diff --check` pass. Local CPython is 3.15.0; CI's pinned 3.14 run
  remains pending publication.
- Failed integration strategies now remain cached until memory is needed, while
  releasing their generator pins. Host packed-engine imports for
  `integrate(sin(x)^21,x)` fell from 703 to 10, and for the power-25 case from
  1,664 to 9, with the same results. Explicit phase eviction is retained.
- Exact finite sums poll CLEAR each term and keep a formal `sum(...)` or
  `riemann(...)` when the accumulator exceeds about 13,200 bits. No implicit
  floating-point replacement is made. Giant-power regressions cover cancellation,
  false roots, infinity, ordinary large integer preservation and complex bases.
  A 2,422-case comparison against main found no result text/kind differences
  except cases where main already returned `number too large` (67 cases).
- The corrected native smoke script types the EVO plus key (85), verifies the
  expected answer, requires the correct suite completion marker and rejects
  tracebacks even if the runtime returns exit status zero.
- Final pinned MPY v5.3 bytes pass startup at **95,000 B** (16,192 B free),
  UI arithmetic at **173,360 B**, seven UI calculus commands at **189,776 B**,
  and **55/55 diagnostics at 212,000 B** on the 32-bit wasm unix harness.
  The native 64-bit **500,000 B** run passes all three suites, including 55/55.
  Workflow budgets are unchanged. At the extra 189,776 B diagnostic stress
  budget, **54/55** pass: case 35's heavy definite integral runs out of memory
  in the long session. This limitation remains; these runs are not EVO acceptance.
- A 750-key recovery session passes at the measured 185,296 B start heap and
  the tested heaps from 155,500 to 196,000 B. Lower-heap instrumentation failures
  are recorded in [FASTBOOT.md](FASTBOOT.md#final-review-2026-10-12).
- **Local deliverable:** `dist/cas-evo-calculator.zip`, **133,020 bytes**;
  SHA-256 `9726c531537f724064a50209750e8e56984d6d931c1a3f115d869dd60c684e1d`.
  It contains 23 transfer files totalling **194,120 container bytes**; raw
  bytecode/source is **191,697 bytes**, including **6,045 launcher source bytes**.
  TIVarsLib round-trips and all transfer hashes pass, and the compiled bytes
  match the native-tested snapshot. The bundled installation guide reflects
  the reviewed memory result.
- **Installer:** 25 Node tests pass; the rebuilt 29-file site passes static
  integrity checks. Real browser checks verified 23 files, hash validation,
  `crossOriginIsolated`, WebTILP WASM initialization (`init() == 1`), matching
  and empty file filters, and no overflow at 1280/390 px. USB was not attempted.
- **Publication:** the GitHub connector confirms remote main at **177779f** and
  pages still records source **25b83b0**, run **38174533070**. Normal Git fetch
  cannot authenticate (`could not read Username for 'https://github.com'`).
  Connector read access works; this is a local Git credential limitation, not
  a claim that all account access is absent. No source or deployment branch has
  been replaced through the API. Local main now includes the verified feature
  branch; only this delivery record changes after 1e06608.

## Remaining acceptance (list of 2026-10, superseded)

1. Restore local Git authentication, push `main`, and confirm the full build
   and publication runs pass. Record the run, the calculator ZIP SHA-256 and
   the pages commit here. The requested local merge is complete.
2. On the physical EVO:
   - Install through the web installer, which removes exact-match files of a
     recorded earlier release (v1, packs-v1, the MathPrint test builds) and
     lists any it keeps. Record the installer's summary.
   - Run CAS. Note the boot time in the status line (`ready` and seconds).
     Type `2+3` and press ENTER: the status line shows `Loading engine...`, then
     the answer `5` with `engine` and the engine load time. Then try a definite
     integral such as `integrate(1/(2+cos(x)),x,0,2*pi)` (expected
     `2*sqrt(3)*pi/3`) and note whether it answers or reports Out of memory.
   - Open F3 > About and report the free heap (the diagnostic CVTEST no longer
     ships; its 55 cases run in CI on native MicroPython).
   - Record the OS version and, for any failure, the complete traceback.
     `python build/linemap.py --map dist/release.json --tb FILE`, run on a build
     of the same commit, maps pack lines to source. A native host check is not
     an emulator.
3. Connect Cloudflare Worker `cas` (docs/HOSTING.md) to the generated pages branch, deploy, attach
   the custom domain, and verify HTTPS, isolation headers, package downloads and
   WASM initialization. Repository visibility remains private.

The device numbers decide the next memory work: the cost of one archive import
(fixed, or growing with the number of files) and the free heap at CAS start.
Do not reopen finished feature milestones without a new defect or request.
Address device feedback while preserving the complete v1 feature set.

## v1 delivery (published, superseded)

These facts describe the v1 package that main and pages still publish. They
remain evidence for the installer, publication and v1 bytes, not for packs-v1.

- T1/T2/T3 and calculator UI features are implemented. The v1 compiled loader
  addressed the reported startup `MemoryError: phase compile memory` in CASEVO
  and CVTEST.
- The v1 calculator download `cas-evo-calculator.zip` held 236 compiled `.8mp2`
  libraries for Archive (phase payloads `CVP*`, function pages `CVF*` and engine
  modules `CV*`) and two `.8xpy2` launchers for RAM. Its transfer objects
  totalled 266,520 bytes; launcher sources totalled 6,760 bytes.
- The web installer is implemented and tested locally. Its download includes
  the full calculator package, WASM, fonts, licenses, corresponding-source ZIPs,
  and a local Python server.
- `v1` was fast-forward merged into `main` at **25b83b0**. Both were pushed; main
  remains the default source branch and v1 is retained. The generated **pages**
  branch is intended for a Cloudflare Worker connected through GitHub.
- Main verification/publication run:
  https://github.com/connerglover/cas-evo/actions/runs/38174533070.
  **Both build and publication passed.** It created pages commit
  **2849055909cabe6137bcdda0ada89b579628da11**, with source commit
  25b83b0eb8cf4a90b9ba0ee0c734cae55b47247b recorded in deployment.json.

### Verified evidence (v1)

| Milestone | Evidence |
| --- | --- |
| Compiled loader, 3eee7ba | Successful Actions run 38169620143; actual MPY v5 bytecode passed both native heap budgets |
| Browser installer, 9f83514 | [Run 38170910971](https://github.com/connerglover/cas-evo/actions/runs/38170910971); both artifacts downloaded and compared with locally tested files |
| Initial hosting checks, 01f2317 | [Run 38173653858](https://github.com/connerglover/cas-evo/actions/runs/38173653858) passed; the former Pages deployment job was skipped because account settings were absent |
| Branch separation, 25b83b0 | Five local publication tests, actionlint 1.7.12, full-site asset checks and Wrangler 4.149.0 dry run pass; full main CI and automatic pages publication pass |

The main run passed **2,842 source tests**, **2,920 bundled tests**, **85 archive
tests**, and **12 installer Node tests**, plus native MPY v5 diagnostics at both
heap budgets and the 95,000-byte startup regression. Source/bundled runs excluded
55 slow tests and skipped 154/76 artifact-dependent cases respectively. The
extra source/bundled passes versus the earlier baseline are the five publisher
tests, not new calculator features.

All **28 published public/ files** were compared byte-for-byte with the downloaded
installer artifact from this run. The pages commit has no source-history parent;
its root contains only deployment metadata/configuration, README/ignore rules and
public/. The calculator ZIP SHA-256 is
`00bb90a3faa14b1eb900ebb23c4a36d41bc79a166486f2cc364bfe52c27a1a0c`.
The later agent-guide replacement changes documentation only; deployed artifact
provenance remains the tested source commit 25b83b0.

The earlier installer artifact's 238 objects matched the native-tested bytes;
its calculator ZIP matched the calculator artifact ZIP. Vendor hashes, website
manifest and committed browser sources were checked. Actions artifacts expire
after 14 days, so use a current successful build instead of relying on an old ID.

Native memory evidence for the loader fix:

- Reproduced the old startup exception on 32-bit MicroPython v1.12 with a
  95,000-byte total heap. Compiling source carriers without removing embedded
  `exec` still failed.
- The replacement reached CVTEST's first page at the same heap with 13,520 bytes
  free. This is a startup regression budget, not full-engine acceptance.
- Final MPY v5 bytes passed UI arithmetic/quit, seven UI calculus/recovery cases,
  and CVTEST 55/55 on 32-bit/173,360-byte and 64-bit/500,000-byte total heaps.
  The final baseline probes reported 66,704 and 341,120 bytes free respectively.
- 85 archive semantic/corpus/recovery/depth tests passed. The baseline full
  source and bundled suites passed 2,837 and 2,915 tests before publication tests
  were added. The normal command excludes 55 slow cases; those differ from the
  55 native CVTEST calculations.

Browser evidence: 12 Node tests covered real TIVarsLib round-trips/migration,
storage/order/stop/timeouts, location verification and every transfer-object
hash. Real browser WASM initialized. The 238-file listing, matching/empty search
and overflow were checked at 1440, 1280 and 390 px. The Impeccable finish review
returned ship. Existing design direction is recorded in root DESIGN.md and
.impeccable; a new task should use that context rather than repeat discovery.

## Superseded approaches

- The oversized single-file transfer was rejected by TI Connect Evo; multiple
  files are authorized. Renaming files is not format conversion.
- The source-only build at 88a443b/run 38164295044 passed modern host tests but
  failed on the user's EVO. `cas-evo-v1.zip` became v1's intermediate build
  input; packs-v1 uses `cas-evo-packs.zip` instead.
- Sending ordinary source companions to Archive is not the compiled-library
  installation. Sending all companions to RAM exhausted memory. Ship compiled
  archived libraries plus only the small RAM launchers.
- The v1 archive design (236 compiled libraries: phase payloads `CVP*`, function
  pages `CVF*`, engine modules `CV*` with namespace-dictionary initializers, and
  admission by phase) fitted the 173,360-byte native gates but booted in 5 min
  30 s on the EVO and crashed in `ti_graphics.setColor`. packs-v1 replaces it;
  see [notes/FASTBOOT.md](FASTBOOT.md).
- The original Cloudflare Pages Direct Upload job was replaced by generated
  branch publication. The current target is a Cloudflare Worker watching pages.
  No Cloudflare token needs to be copied into GitHub for this integration.

## Local reproduction notes

Canonical CI output directories are `dist/archive`, `dist/archive-smoke` and
`dist/archive-transfer`.
Earlier native validation used `dist/archive-final` and
`dist/archive-final-transfer`; ignored logs included `dist/archive-final-32.log`
and `dist/archive-final-64.log`. Treat their availability as local, not guaranteed
in a fresh checkout. Never rebuild an output tree while another check uses it.

The previous native environment used WSL cachyos and `/tmp/cas-evo-mpy5-ti`.
MicroPython v1.12 needed `-DMICROPY_NLR_SETJMP=1` with modern GCC for correct
exception handling, and 32-bit Linux needed `-D_FILE_OFFSET_BITS=64` for stat on
the NTFS mount. The local 32-bit executable used a private
`/tmp/cas-evo-i686` loader/library path. These are host harness details, not changes
to the calculator bytecode ABI. Prefer the current workflow's reproducible build
commands; verify any historical local path before using it.

The packs-v1 32-bit measurements used a local MicroPython v1.12 unix port
compiled to wasm32 with emscripten (Asyncify register scanning for the GC) under
`/tmp/cas-evo-mp/evo32` on the macOS host, and a native 64-bit build under
`/tmp/cas-evo-mp/evo`. Both are local and temporary; CI's gcc builds are the
reference.

Optional read-only reference checkouts have lived at
`C:/Users/conner/.cache/cas-evo-ref`. They are algorithm/protocol references, not
deployment input. giac is an algorithm reference; its code is not shipped.

An earlier attempt to start an extra temporary local server was blocked by
automatic approval review. Existing-server and file-equivalence checks were
used instead. Do not claim that the blocked launch ran or retry it as a workaround.
