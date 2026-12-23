# Calculator probes: what to run and what to send back

These small programs measure how Python behaves on the TI-84 EVO. Their results settle open
questions in `docs/DESIGN.md`. Most of the work is taking screenshots.

## Before you start

1. **Back up the calculator** with TI Connect CE. The last part of PROBE6 and of PROBE5 can freeze
   the calculator (each probe warns you on screen first).
2. **Send these files to the calculator**, the same way as the earlier PROBE files:
   `PROBEK2.py`, `PROBE7.py`, `PRBMEM.py`, `PRBMOD.py`, `PROBE6.py`, `PROBE5.py`, `PRBIMP.py`.
3. **Optional:** also send `PRBMPY.mpy`. If TI Connect CE refuses it, skip it and tell us.
4. To take a screenshot, use TI Connect CE's screen capture or a phone photo. Either is fine.

## How every probe behaves

- You start a probe from the Python app, as with the earlier probes. Every run starts fresh.
- It prints short lines. When the screen is full, it stops at a line like
  `-- p3: screenshot, key --`. **Take a screenshot, then press any key.**
- The last line is `== PROBE6 end, p5 ==`. Take a screenshot of that screen too. The number is
  the page count, so you can check that no screenshot is missing.
- If a probe stops with an error message, take a screenshot and go on with the next probe.

## Run them in this order

| # | probe | what you do | about |
|---|---|---|---|
| 1 | `PROBEK2` | Key codes. It names one key at a time: press that key once. If it says `Again`, press the same key once more. Then it asks you to keep your hands off the keys, to hold RIGHT for 3 seconds, and to press any keys it never named (write down their names), then CLEAR three times. Last, press ON (this may stop the probe; that is fine). | 5 min |
| 2 | `PROBE7` | Drawing. Drawing screens ask a yes/no question: **ENTER = yes, CLEAR = no**. If a screen is blank or shows only text, press CLEAR. When it shows the **glyph sheet**, take a screenshot of it, then press a key. | 3 min |
| 3 | `PRBMEM` | Memory. Nothing to do but screenshots. | 1 min |
| 4 | `PROBE6` | **The most important one.** When it says `POLL`, press ENTER, then tap CLEAR about once a second until the countdown (2 1 0 2 1 0) ends, then let go. The last part is risky. | 1 min |
| 5 | `PROBE5` | Nothing to do but screenshots. The last part is risky. | 1 min |

## If the calculator freezes

This can only happen near the end of PROBE6 (after a `sort mode` line) or PROBE5 (after a `nest`
line). That is a result, not a failure.

1. Take a photo of the screen. The last line on it is the answer.
2. If no key works for a minute, reset the calculator as its manual describes.
3. If the probe files are gone, send them again. Then go on with the next probe in the list.

## What to send back

- All screenshots, in order, grouped by probe. Names like `PROBE6-1.png` help but are not needed.
- From PROBEK2: the names of the extra keys you pressed, in the order you pressed them (or
  "none").
- For a freeze: which probe, and the photo of its last screen.
- Whether TI Connect CE accepted `PRBMPY.mpy`.

## PROBE9: how fast MicroCAS is (1.2.0 or later)

This probe is on its own. It runs the installed CAS, unchanged, types into it by itself and measures
how long CAS takes. Run it **once before and once after you install a new build**: the two photos
are the comparison.

1. Send `PROBE9.py`. MicroCAS must be installed. Quit CAS if it is open.
2. Run `PROBE9` in the Python app and **press nothing**. You see CAS open, type and calculate seven
   things, then quit. It takes from half a minute to a few minutes.
3. Photograph the last screen; it ends with `== PROBE9 end: photo ==`. Say which MicroCAS it was.

If CAS stays open and waits, press `2nd` `MODE` and photograph what is on the screen then.

**How to read it** (for developers; all times in ms)

| line | meaning |
|---|---|
| `PROBE9 v1 ok thr Y` | CAS ran and quit (`E:` and a name: what stopped it). `thr Y`: this Python has `gc.threshold`, which CAS uses if it is there |
| `hash H gc G free F` | `hash("a")`: 46532 means name hashes of two bytes, 196 one byte. With CAS and its history in memory: ms of one garbage collection, and the bytes free after it |
| `key M max X n 74` | mean and longest time from a key to the next `wait_key`, while `integrate(x^2*sin(3*x)/(x+1),x)` is typed and cleared twice |
| `start S, 2+3 T` | from `import CAS` to the first key; ENTER on the first line, which loads what is left of the engine |
| `expand`, `integ`, `again`, `limit`, `sum` | ENTER until the answer is drawn: `expand((x+1)^12)`, `integrate(x^2,x)` twice (the second has its packs if they were kept), `limit(sin(3*x)/x,x,0)`, `sum(k^2,k,1,100)` |

The probe takes some of the heap (natively it leaves CAS enough at 165,360 B), so CAS
may load a few more packs than it does alone. `tests/test_probes.py` checks the key codes against these texts.

## PROBE8: import time, heap and TI lists (for MicroCAS 1.3.0 or the build after it)

This probe is on its own: you do not need to run the others again.

**Before you run it**

1. MicroCAS **1.3.0 or a later build** must be installed. The probe loads some of its archived packs
   and does not change them. The sizes in the probe are those of the build after 1.3.0; the packs of
   1.3.0 are up to 6 % larger, which does not matter for the result. Tell us which version it was.
2. Look in the calculator's list names (`2nd` `LIST`, NAMES). The probe writes **one list, named
   PROB8**. It never writes L1 to L6. If you already have a list PROB8 of your own, rename it
   first.
3. Send `PROBE8.py` only. Quit CAS if it is open.

**Run it**

1. Open the Python app and run `PROBE8`. Photograph each page that ends with
   `-- pN: screenshot, key --`, then press a key once.
2. Pages 2 and 3 load nine packs three times each. A line appears after each pack. It can take
   **about 4 minutes** if one load takes 6 seconds. Do not press keys while it works.
3. The page `C This test WRITES one list` tells you what is in PROB8 now. Press **ENTER** to go
   on, or CLEAR to skip the list test. Nothing is written before this key.
4. The last page starts with `PROBE8 SUMMARY` and ends with `== PROBE8 end, pN ==`.

**What to photograph:** every page. The most important ones are the pages of pack times (a line
for each pack) and the **SUMMARY page**. If you can send only one photo, send the SUMMARY.
Afterwards you can delete the list PROB8 and the program PROBE8.

If a line ends in `E:` and a name, that part failed and the probe went on. If the probe stops or
the calculator resets, photograph the last screen: it is a result too.

**How to read it** (for developers)

| line | meaning |
|---|---|
| `start S gc G`, `heap H`, `big B` | free bytes at program start, then after a collection; free + used; the largest `bytearray`. The compiled probe itself is in the heap (natively about 14 KB), so `start` is below the 185,296 of PROBE3, and the holes left by its compilation lower `big`. SUMMARY: `B start gc big`. |
| `thr Y hash H` | whether `gc.threshold` exists, and `hash("a")` (see PROBE9) |
| `miss M held U` | ms to look for a module that does not exist (the search alone); **microseconds** of an import that is already loaded |
| `CASLIM 8852 F A B` | pack, bytecode bytes, ms of the first import, ms of two re-imports after `run.unload`-style removal from `sys.modules` |
| `A1 fix X kb Y off Z` | first imports: ms = X + Y * KB (1024 bytes), worst error Z ms. `A2` is the same for the mean re-import. Splitting one pack into two that are both loaded costs about one more `fix`. The fit leaves out CASK1 and CASK2, whose module bodies also do work. If Z is as large as X, do not trust the line: use the pack times. |
| `eng gc G ms` | one garbage collection with only CASK1 and CASK2 loaded |
| `eng free F big B` | free bytes and largest block with only CASK1 and CASK2 loaded |
| `int same as T` | small ints came back equal, with type T |
| `flt 1/3 d-3.3e-15`, `flt ok N of 8` | recalled minus stored for each float that is not exact; how many of 8 were exact |
| `maxint N` | the largest odd integer that comes back exact (99999999999999 means 14 decimal digits, 9007199254740991 a 53-bit double), if exactness ends at one size |
| `maxlen N then W` | the longest list that comes back whole, and why a longer one failed |
| `ms100 st X rc Y` | ms of one `store_list` and one `recall_list` of 100 items (mean of 5). The SUMMARY has the longest list. |
| `s:E` `r:E` `n:K` `v:I` `t:T` | why a list test failed: store raised E; recall raised E; K items came back; item I (from 0) changed; recall returned a T |

## Later (not now)

When the M0.5 task has made `PRBL100.py`, `PRBL200.py` and `PRBL300.py`, send them and run
`PRBMEM` and `PROBE6` again. Until then, PROBE6 shows `imp6 E:ImportError` and PRBMEM shows
`PRBL100 missing`; both are expected.

## For developers

- Each probe also runs on the desktop: `cd probe` and then
  `python -c "from PROBE6 import *"`. With no `ti_*` modules it never waits and skips the key,
  poll and drawing parts. `tests/test_probes.py` runs every probe that way and again with stub
  `ti_system`/`ti_graphics` modules.
- Rules for probe code: Python 3.4 subset, ASCII only, every printed line at most 30 characters,
  at most 8 lines per page plus the prompt line. Deep code (depth 9 and 10) may call only
  natives.
- How to read each result line: `docs/notes/M0.3.md`.
