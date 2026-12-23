# Performance review of 1.3.0 (2026-12-23)

Every possible improvement found, from most worth it to least worth it. **Changes 1, 2 and 3 are
done** (2026-12-23): together 13.5% less time, 4.0 KB smaller, 96.0 -> 89.2 pack loads.
**Changes 5, 6, 7, 8 and 10 are done too** (same day): with them 20.2% less time than 1.3.0 and
8.5 KB smaller. **Changes 4 and 9 were tried or measured and left out**; "Outcome" says why. Details:
[FASTBOOT.md](FASTBOOT.md). The rest is not applied. Numbers in the list are the estimates from
before the work and come from
the native MicroPython 1.12 build in WSL, **not from a calculator**.

- *Time*: seven scripted sessions, best of 12 runs, 173,360-byte heap, against unchanged 1.3.0.
- *Pack loads*: imports per session over 240 random sessions at the same heap (1.3.0: 96.0).
- *Package*: the 38 files in `dist/archive` (1.3.0: 267,178 bytes).

Repeated baselines agreed within about 0.5%, so a time change under 1% is close to noise.

## The list

| # | Change | What it improves | Measured | Effort | Risk |
|---|---|---|---|---|---|
| 1 | Share repeated decimal constants | FASTER + LESS MEMORY + SMALLER PACKAGE | 2.2% less time, 1.8 KB less always-loaded memory, 6% fewer pack loads, 0.7 KB smaller | small (build step) | low |
| 2 | Turn on `TIGHT` for every pack | FASTER + SMALLER PACKAGE | 4.3% less time, 3.5 KB smaller | very small (one setting) | low |
| 3 | Collect garbage half as often while building expressions | FASTER | 3.3% less time | very small (one line) | medium: memory |
| 4 | Merge CASK1 and CASK2 | FASTER + SMALLER PACKAGE | 2% fewer pack loads, 0.9 KB smaller; 0.4% less time alone, 1.6% on top of the others | small | low to medium |
| 5 | Compile the trig rules only when needed | LESS MEMORY | no clear time change; slightly fewer pack loads | very small (delete 3 lines) | low |
| 6 | Shorten the names the shrinker still skips | SMALLER PACKAGE | not built; at most 5.6 KB | medium | medium |
| 7 | Same short parameter names in every function | SMALLER PACKAGE | 1.0 KB smaller, about 1% less time | small (build step) | low |
| 8 | Skip clipping for lines already on the screen | FASTER (drawing) | about 1% less time | very small | low |
| 9 | Do not lay out the whole line again on every key | FASTER (typing) | not built; layout is over a third of typing work | large | high |
| 10 | Work out the caret's argument once per key | FASTER (typing) | not built; at most about 2% of typing work | small | low |
| 11 | Split the largest functions | LESS MEMORY | not built; targets failed loads | medium | medium |
| 12 | Store the loader's tables compactly | LESS MEMORY | not built; perhaps 1 to 2 KB always loaded | medium | medium |
| 13 | Ship the rewrite rules already compiled | FASTER | not built; gain uncertain | large | medium |
| 14 | Tidy the inner loops of `mk`, `chk`, `postorder` | FASTER | 0.7%, 0.5% and 0.2% less time | small | low |
| 15 | Merge the two 2D layout engines | SMALLER PACKAGE + LESS MEMORY | not built; roughly 2 KB of each | very large | high |

Two combined copies were built. Neither changed any answer in the 960 random-session runs.

| | Time | Package | Pack loads |
|---|---|---|---|
| 1, 2, 3, 5, 7, 8 | 15.9% less | 4.6 KB smaller | 96.0 -> 88.7 |
| the same plus 4 | 17.5% less | 6.0 KB smaller | 96.0 -> 87.3 |

## Outcome of 4 to 10

| # | Done | What happened |
|---|---|---|
| 4 | no | Merged and measured: 1.3 KB smaller, sessions equal, **typing 14% slower** (more garbage-collector work). The estimate above was wrong: it did not time typing alone |
| 5 | yes | Rule sets compile at their first use |
| 6 | yes | Most of the 404 skipped names are short; 234 permanent names are free instead of 24. New here: the build also picks spellings that MicroPython finds in one or two steps and that keep its collector from rescanning memory, which is most of the speed gained |
| 7 | yes | Parameters are a, b, c... in every function |
| 8 | yes | Lines on the screen skip the clipping |
| 9 | no | Only 10 of 753 layouts while typing commands could use it safely: nearly all typing is inside a command's brackets |
| 10 | yes | The slot found for the hint row is reused by the next key |

After the list: the periodic garbage collection is off while the user types (28% less typing time
natively, up to 1.7% more pack loads; FASTBOOT.md, "Garbage between nodes"). It needs `gc.threshold`,
which `probe/PROBE9.py` looks for on the calculator. What to build next (a second collector pass, large
functions, loader tables) waits for the times of PROBE8 and PROBE9.

## Details

1. **Share repeated decimal constants.** Every `0.0`, `1.0` or `0.5` in a function becomes its own
   16-byte object and its own text in the pack. Bind each one used 3+ times once per pack. CASK1 fell
   from 29,360 to 27,584 bytes of heap. Half-failed pack loads halved (652 -> 329) and the low-memory
   `ui_ode` failures went from 10 of 54 to 0. Belongs in `build/packs.py`.
2. **`TIGHT` for every pack** (`build/manifest.py`). It is on for CASUI and CASUX only. It makes `len`,
   `range`, `min` and `max` quick to find and shortens access to the core packs. Adding `type`,
   `tuple`, `int` and `abs` gave about 0.6% more speed for 0.5 KB, but only add those to the engine
   packs: they fill CASUI's name table (97 of 97), which `tests/test_release.py` rightly rejects.
3. **Garbage collection** (`src/node.py`, `mk`): every 8th new node instead of every 4th (and 32
   instead of 16 for loops). Collection was 36% of computing time. Every 16th gave 4.8%. Half-failed
   loads rose about 10% on its own; with change 1 they stay well under 1.3.0's. Do change 1 first.
4. **Merge CASK1 and CASK2** (`build/manifest.py`): they are always loaded together. `MEMFREE` exists
   in both `node` and `run`, so one needs a new name.
5. **Rules only when needed** (`src/run.py:365-367`): `diff(x^2,x)` compiles both trig rule sets and
   uses neither. `rset` already compiles on first use, so the preload can go.
6. **Skipped names** (`build/shrink.py`): 373 names stay long, such as `split_const`, `quadratic` and
   `FORMINDEX`. 5.6 KB is the ceiling: some are also runtime strings and must stay.
7. **Parameter names**: these are stored in the pack. Using a, b, c... everywhere lets them be shared.
8. **Line drawing** (`src/draw.py`, `line`, `text`): draw directly when both ends are on the screen,
   and use one fewer variable in `text` so its frame does not need heap memory.
9. **Typing layout** (`src/draw.py`, `mlex` to `mrender`): only re-lay out the part that changed.
10. **Caret argument** (`src/ui.py`): `choices()` and `redraw()` each call `argpos()` for the same key.
11. **Largest functions**: `redraw` needs 3.2 KB, `mul_` 2.4 KB, `key` and `fn_` 2.0 KB.
12. **Loader tables** (`src/run.py`): `CMDS`, `PARTS`, `WSLOT` and others take about 3.3 KB as dicts.
13. **Compiled rules**: rule compiling was about 11% of time under desktop Python, but change 5 barely
    moved native time, so measure before building this.
14. **Inner loops**: these run the most bytecode, yet barely affect time. `mk` also checks a
    test-only flag (`DEBUG_ARENA`) for every child.
15. **Layout engines** (`src/draw.py`): answers and typed input each have a complete one.

## Tried or checked, not worth doing

- **Loader limits** (`ROOMCOST`, `KEEPFREE`, `SHEDAT`): no gain, or more memory failures.
- **Moving the complex-number functions out of CASK1**: 4.6% more pack loads, nearly twice the
  half-failed ones.
- **Skipping multiplication by 1 in `add_`**: no gain.
- **Stronger ZIP compression**: saves 3 bytes.
- **Removing dead code**: a name search found no unused functions.
- **Every small speed-up at once** (2, 3 at every 16th, 5, 14): fast, but more failed loads on a
  small heap (514 -> 881).

## Before shipping any of this

- Changes 1, 2, 3, 5, 7 and 8 together passed 6,180 of 6,186 host tests; 1.3.0 passes all 6,186. No
  failure was a wrong answer. Two check the old collection interval, one the rule preload and one
  CASUI's name table (see 2). The other two come from how the copy was built.
- Change 4 passed the native runs above; the host tests were not run on it.
- Loading packs from Archive may cost much more on the calculator than in this test. If so, the
  changes that cut pack loads (1 and 4) are worth more than shown. `probe/PROBE8.py` measures
  it (its pack sizes are those of the build after 1.3.0).
- The unmerged `int/131` branch was not measured.
- The copies and scripts are in WSL at `~/cas-native/perf` (`patches/` has the experiments).
