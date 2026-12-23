# Delivery status

Last reviewed: 2026-12-08. Use [AGENTS.md](../AGENTS.md) for operating instructions. This file is
a dated snapshot: check remote heads, build results and hosting again before you report them as
current.

The dated evidence of every delivery and test (v1 to 1.3.0) is in
[notes/HISTORY.md](notes/HISTORY.md); grep it for a version, commit or suite. **Keep this file
under about 12 KB:** when an entry here is superseded, move it unchanged to the top of
"Deliveries" in HISTORY.md.

Three kinds of evidence, never interchangeable:

- **Hardware**: a run on a physical TI-84 EVO.
- **Native**: the compiled packs on the pinned MicroPython v1.12 (1f37194) unix port, 32-bit
  (`cas32`) or 64-bit (`cas64`), with a `ti_draw` stub. It is not an EVO emulator.
- **Host**: desktop Python tests, Node tests and a browser without a calculator.

## Last verified delivery: v1.2.0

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

## Released: 1.3.0

Tagged v1.3.0. The package is **37 packs and CAS: 38 files**; the new packs are CASIN2D, CASINQ, CASNUM,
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

## On main, not released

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

## Open checks

On the calculator:

1. Run the test list of [RELEASE-1.3.0.md](notes/RELEASE-1.3.0.md) with a build of 1.3.0. No EVO run
   of the *published* v1.2.0 is recorded either: the runs used builds made shortly before the tag.
2. Time CAS with `probe/PROBE9.py` on 1.3.0 and again on the build of `main`, then run `probe/PROBE8.py`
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

1. **The release workflow moved to GitHub Actions on 2026-12-17** and has not yet run a `v*` tag
   there. Forgejo (git.connerglover.com) is retired; GitHub is the only repository. Its Releases
   v1.0.4 to v1.3.0 were copied from Forgejo with their ZIPs (same byte sizes). A tag run needs
   the repository secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`
   ([HOSTING.md](HOSTING.md)); until a tag run passes, the GitHub publish job is unverified.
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
  has 29 free names (`main`: 24) and the gate needs 8. The EVO firmware's own count is unknown.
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
- **Cloudflare Pages Direct Upload, a Worker that builds from GitHub, and the Forgejo runner**:
  the GitHub Actions workflow now releases, updates `pages` and deploys the Worker with Wrangler
  ([HOSTING.md](HOSTING.md)). The Cloudflare secrets belong on the GitHub repository.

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
