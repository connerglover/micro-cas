# Delivery status

Last reviewed: 2026-12-29. Use [AGENTS.md](../AGENTS.md) for operating instructions. This file is
a dated snapshot: check remote heads, build results and hosting again before you report them as
current.

The dated evidence of every delivery and test (v1 to 1.3.1) is in
[notes/HISTORY.md](notes/HISTORY.md); grep it for a version, commit or suite. **Keep this file
under about 12 KB:** when an entry here is superseded, move it unchanged to the top of
"Deliveries" in HISTORY.md.

Three kinds of evidence, never interchangeable:

- **Hardware**: a run on a physical TI-84 EVO.
- **Native**: the compiled packs on the pinned MicroPython v1.12 (1f37194) unix port, 32-bit
  (`cas32`) or 64-bit (`cas64`), with a `ti_draw` stub. It is not an EVO emulator.
- **Host**: desktop Python tests, Node tests and a browser without a calculator.

## Release: 1.3.1

Tag v1.3.1 on `main` (2026-12-24): branch `int/131` (2026-12-10) merged with the work listed under
"Also in 1.3.1". **Published 2026-12-25** (ab92158) by
GitHub Actions run 51735618347, the first tag run there; every job passed. The first run of the tag (at
fc243cf, same program) hit its 45-minute limit and published nothing, so the tag was moved. The live site and
the Release serve the same `microcas-v1.3.1.zip`, 190,371 B, SHA-256
`2d3b3af4ad2771d6017591347f425df6fbbf96716dbea705c28ef23f6a5d612e`. Same 37 packs and CAS as 1.3.0 (38 files); the
new part `sdiffb` is in CASSTD. Notes and the EVO test list: [RELEASE-1.3.1.md](notes/RELEASE-1.3.1.md).

- **What changed:** a comma after the function of a d/dx template adds a variable (`diff(f,x,y)`:
  mixed partial; `diff(eq,x,y)`: dy/dx) (w131/comma, 7e41c47); implicit derivatives of order 2 or more
  use the original equation, `diff(x^2+y^2=25,x,y,2)` = `-25/y^3` (w131/implicit, 2ff4ff1).
- **Hardware evidence: none.** No EVO run of 1.3.1 is recorded.
- **Merged build** (2026-12-24): host (WSL, strict depth, not slow) 6,185 passed on source and on the bundle,
  86 archive tests with the compiled packs; the installer tests and `check_pages.py` pass. Native: every
  gate of `build.yml` passes; 261,868 B of bytecode and launcher source; 33,072 B free after the
  95,000-byte startup; 233 names free. The slow tests and the heap-layout sweep were not repeated.
- **`int/131` alone, package** (ecff02d): `microcas-calculator.zip`, 191,448 B, SHA-256
  `8b293326ea49251aadfc898a1d85f61e836a8dc42b6e4cfdab220e07dd95442b`; 272,866 B as 38 transfer objects,
  268,853 B of bytecode and launcher source. Built twice from clean clones with the same bytes.
- **Host evidence** (ecff02d, 2026-12-10; clean clone, the steps of `build.yml` in order, WSL Ubuntu,
  Python 3.14.4, `--strict-depth`, pytest-xdist): lint and framelint clean; source not-slow suite 5,984
  passed, 184 skipped (they need the package); slow tests 65 passed; `check_release.py` 8/8; bundled suite
  6,082 passed, 86 skipped; archive tests 86 passed; `check_pages.py` 32 files; installer tests 30 passed
  with the `pages` history (26 and 4 skipped in the clone without it).
- **Native evidence** (ecff02d): every gate of `build.yml` passed as the workflow runs it; startup at
  95,000 B leaves 30,528 B free; 29 names are free. In the 8-layout sweep (ASLR off) every gate passed
  8/8 except `ui_ode` at 173,360 B, 7/8: in layout 2 the engine restarted at the last command (`2+3`)
  after all ten steps screens, and the gate counts a restart as a failure. Neither lane showed it alone
  (7e41c47, 2ff4ff1: 8/8); heap at boot is 160 B lower. Grid against 45acf1c: failing runs `ui_long`
  85 to 1, `ui_quartic` 67 to 4, the other suites 0; wrong or missing answers and steps 0.

## Last verified delivery: v1.3.0

Released 2026-12-08 as tag v1.3.0 (190e276). The package is **37 packs and CAS: 38 files**; the new packs are CASIN2D, CASINQ, CASNUM,
CASVEC, CASODE2, CASSTE, CASSTL and CASSTO. Release notes and the EVO test list: [RELEASE-1.3.0.md](notes/RELEASE-1.3.0.md). What changed, by part:
[HISTORY.md](notes/HISTORY.md).

- **Hardware evidence:** Run on a TI-84 EVO by the user on 2026-12-08, installed with the browser installer from a local copy of the release site: 20 inputs in three sessions passed (desolve with one and two conditions, logistic equations, integrals, inequalities, `|`, vectors, a mixed partial, a long session), each with its steps where offered. Reported as pass or fail, without timings or photos. A mixed partial is easiest to type as two nested derivative templates.
- **Package**: `microcas-calculator.zip`, 190,388 B, SHA-256
  `6e88a646196e44b10aeb1fbbdc5dd41c420f05c1babf5241df19abcea0990b30`; 271,191 B as 38 transfer objects,
  267,178 B of bytecode and launcher source. Built twice from clean clones with the same bytes.
- **Host evidence** (e7669e1, 2026-12-08; clean clone, the steps of `build.yml` in order, WSL Ubuntu,
  Python 3.14.4, `--strict-depth`, with pytest-xdist): source not-slow suite 5,937 passed, 184 skipped
  (they need the package); bundled suite 6,035 passed, 86 skipped (the archive tests); archive tests with
  the compiled packs 86 passed; slow tests 65 passed; `check_release.py` 8/8; `check_pages.py` 32 files;
  installer tests 30 passed with the `pages` history (in a clone without it 4 of them skip).
- **Native evidence** (e7669e1, 2026-12-08): every gate of `build.yml` passed, once as the workflow runs it
  and in 8 of 8 heap layouts with ASLR off; startup at 95,000 B leaves 30,576 B free; 29 names are free.
- **Native heap against 1.2.0** (45acf1c, the same program as the release): 17 heaps from 161,360 to
  193,360 B x 8 layouts. Failing runs of 136, 1.2.0 to 1.3.0: `ui_long` 85 to 0, `ui_steps` 61 to 0,
  `ui_steps_session` 20 to 0, `ui_definite` 13 to 0, `ui_calculus` 19 to 0, `ui_quartic` 67 to 7. Those
  7 are all below 171,600 B and have the right answer and steps: the engine restarted or a message was
  drawn. Wrong or missing answers and steps: 744 to 0.
- **A whole unit 7 worksheet in one session** (22 commands, nearly all with steps; not a gate), native:
  at 173,360 B and 177,456 B the engine restarted in 1 of 8 layouts each and every answer and step came.
  At 169,264 B it restarted in 7 of 8, and in some layouts one command ended in
  `Out of memory: restart CAS`. From 181,840 B up there was none of this.

Known limits, all deliberate:

- A stored variable is replaced by its value first: with `3=>y`, `diff(x^2*y,x,y)` is a third
  derivative (0). The user has to `purge(y)`.
- A trigonometric solve lists one period, and the hint row says so.
- `dy/dt` is a derivative only inside `desolve(`; slope fields are not drawn; `integrate` and `diff` with
  decimals have no steps. Of the 22 parts of the worksheet behind [WORKSHEET-7.md](notes/WORKSHEET-7.md),
  19 have the right answer with the work shown.
- Inequalities are refused (`Cannot solve`) unless the roots are proved complete: no trigonometric
  or step functions, parameters, `gcd`, `min`, `max`, or lists of inequalities.
- `|` takes only `name=value`, and refuses what it cannot prove (`Cannot substitute here`).

## Also in 1.3.1

Measured on `main` before `int/131` was merged.

- **Shared float constants, every pack tight, and half as many collections** (2026-12-23;
  [FASTBOOT.md](notes/FASTBOOT.md), chosen from [PERF-REVIEW.md](notes/PERF-REVIEW.md)). Native, against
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

## On main, not released

- **`converge` and `euler`, and wrong or missing answers fixed** (2026-12-29; T3.md). Definite integrals
  with `abs`, `max` or `min` are exact (`integrate(abs(x^2-1),x,0,3)` is 22/3); limits at the edge of the
  domain work (`x*ln(x)` at 0); `solve` gives the exact root where it had a decimal one (`4^x-2^x-2=0`);
  `diff` goes to order 100. Native: 258,530 B instead of 250,411, 33,872 B free after the
  95,000-byte startup instead of 34,016, 217 free names, about 1% more time over the seven sessions. Every
  gate of `build.yml` passes, `ui_new` with four of the new cases; 240 random sessions at four heaps, none
  failed. Host (WSL, strict depth, not slow): 6,311 passed on source and on the bundle; afterwards the
  steps wrote the ratio with `f` instead of `a`, and the gates and the seven affected test files ran again. No EVO run yet.
- **Smaller compiled packs** (2026-12-25; PACKAGING.md, "Squeezing"). Native, against 1.3.1: 250,411 B
  instead of 261,868, 34,016 B free after the 95,000-byte startup instead of 33,072, 4.2% less time over
  the seven sessions. Every gate of `build.yml` passes. 240 random
  sessions at four heaps gave the same answers; at 173,360 B failed and retried pack loads fell from 519
  to 169. The archive, release and build tests pass on it; `src/` is unchanged. No EVO run yet.

## Open checks

On the calculator:

1. Run the test list of [RELEASE-1.3.1.md](notes/RELEASE-1.3.1.md) with a build of 1.3.1, above all
   the two comma key paths. 1.3.0 passed its list on 2026-12-08.
2. Time CAS with `probe/PROBE9.py` on 1.3.0 and again on 1.3.1, then run `probe/PROBE8.py`
   for the import time of a pack, the free heap and the TI list functions
   ([probe/README.md](../probe/README.md)). They decide whether packs can be split further and what to
   speed up next. No start time of a pack release is recorded (v1 took 5 min 30 s).
3. Whether `gc.threshold` exists on the EVO and how wide the name hashes are: both probes print
   `thr Y` or `N`, and `hash 46532` (two bytes) or `196`. FASTBOOT.md gives the results without it.
4. The fix for float powers (`approx(-2)^2`) of the 2026-11-15 audit has native evidence only.
5. Whether a CLEAR that cancels a computation also reaches `wait_key` afterwards. If it does,
   cancelling an F5 started in the history would delete the selected entry.
6. A manual transfer with WebTILP: no EVO run of it is recorded for the pack releases.

For every hardware run, record the OS version, the installer's summary, the start and engine load
times of the status row, the free heap of MODE > About MicroCAS, and a complete traceback for a
failure. `python build/linemap.py --map dist/release.json --tb FILE`, on a build of the same commit,
maps pack lines to source; [PACKAGING.md](notes/PACKAGING.md) says which builds carry line numbers.

Publication:

1. **The release workflow moved to GitHub Actions on 2026-12-17**; v1.3.1 is
   its first release. Forgejo (git.connerglover.com) is retired; GitHub is the only repository. Its Releases
   v1.0.4 to v1.3.0 were copied from Forgejo with their ZIPs (same byte sizes). Cloudflare deploys `pages` by itself and has built every
   push since 2026-10-11 (checked 2026-12-24); no repository secrets ([HOSTING.md](HOSTING.md)).
2. **The repository can be read without an account** (checked 2026-12-07), while AGENTS.md and
   PRODUCT.md say that the repository is private. The user has to decide which is right.

## Unresolved risks

- **Long sessions can run out of memory.** In v1.2.0 the heap is not full but split: natively an
  import finds 29 to 56 KB free and no run over about 1.2 KB. Quitting and running CAS again gives
  the heap back in one piece. 1.3.0 collects between nodes, restarts the engine by itself, and has
  `ui_long` as a gate at 173,360 B ("Garbage between nodes" and "The soft restart" in
  [FASTBOOT.md](notes/FASTBOOT.md)). This is native evidence only. Below the gate heaps the engine
  can still restart: `ui_quartic` in 4 of 136 runs, at 161,360 and 165,456 B (b4b1d78). About 1.7 KB
  of resident code can be added before such messages become more frequent ("What a command costs" in
  [STEPS.md](notes/STEPS.md)).
- **The EVO's heap is not calibrated.** PROBE3 measured 185,296 B free at program start, and
  173,360 B were free after a probe that imported several `ti_*` modules. By the free heap that
  About shows, the EVO matches a native heap of about 162,400 B, below every calculus gate, but
  native suites fail at that heap on commands that pass on the EVO. Treat it as a lower bound.
- **Native results depend on heap layout**: on the length of the run's path, and from run to run
  while ASLR is on. One pass at one heap can be luck; see "How to verify".
- **Interned names.** A session that reaches name 1,261 needs one 5,136-byte block, which a split
  heap may not have. The native gate `names` protects the margin ([STEPS.md](notes/STEPS.md)): 1.3.0
  has 29 free names (1.3.1: 233) and the gate needs 8. The EVO firmware's own count is unknown.
- **Integrals without a primitive** come back as typed, for example `1/(x^4+2)`. This is missing
  mathematics, not memory: a memory failure always says so.
- **Left as they are on purpose** (2026-11-15 audit): `integrate(1/x,x,-a,a)` with symbolic bounds
  is F(b)-F(a); inverse hyperbolics near 0 and off the real domain; lowercase `1e3` reads as `e3`;
  `purge` of a missing name, and `Done` leaving Ans.

Do not reopen finished feature milestones without a new defect or request.

## Superseded approaches

Do not go back to these. The details are in [HISTORY.md](notes/HISTORY.md#superseded-approaches).

- **One large source file**: TI Connect Evo rejected it. Several files are authorized.
- **Renaming `.py` or `.mpy` files**: this does not convert them to EVO libraries.
- **Source libraries**: sent to Archive they are not compiled libraries; all sent to RAM they
  exhausted memory. Ship compiled packs in Archive and only the launcher in RAM.
- **v1's 236 compiled libraries** (`CVP*`, `CVF*`, `CV*`, admitted by phase): 5 min 30 s to start on
  the EVO, then a crash in `ti_graphics.setColor`. packs-v1 replaced them
  ([FASTBOOT.md](notes/FASTBOOT.md)).
- **`CASEVO` and `CVTEST` in RAM**: the launcher is `CAS`, and the diagnostic is a CI-only build.
- **Reading files back before an installer cleanup**: the installer now goes by the names in one
  directory listing (user decision, 2026-10-22).
- **Cloudflare Pages Direct Upload, Wrangler in the workflow, and the Forgejo runner**: GitHub Actions
  releases and updates `pages`; Cloudflare deploys that branch ([HOSTING.md](HOSTING.md)).

## How to verify

- The commands, and which of them a change needs, are in AGENTS.md, "Development and validation".
  The authoritative list of native suites and heaps is the `GATES` table in
  `.github/workflows/build.yml`.
- A publication is checked as in "Last verified delivery": `deployment.json` on `pages`, the live
  package, the Release asset and its SHA-256.
- The workflow's build steps make the pinned `mpy-cross`, cas32 and cas64. The development machine
  has them in its Ubuntu WSL distribution under `~/cas-native`; verify a local path before you use
  it.
- Run native comparisons under `setarch -R` (ASLR off), at the same output path length for both
  builds, and over several heaps.
- On Windows the interpreter is `.venv/Scripts/python`, and the 6 cases that need POSIX timers
  skip. Copy `dist/` from the native build before the archive tests.
- Canonical output directories are `dist/archive`, `dist/archive-smoke` and
  `dist/archive-transfer`. Never rebuild one while another check uses it.
- Documentation only: check paths and links, run `tests/test_workflow.py` and
  `tests/test_release.py` (it reads the version in INSTALL.md), and `git diff --check`.
