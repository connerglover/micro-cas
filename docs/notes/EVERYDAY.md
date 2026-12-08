# The everyday functions (`src/number.py`, `src/numberb.py`, pack `CASNUM`)

`gcd lcm mod nCr nPr min max round re im conj arg`, with `real`, `imag`, `angle` (the TI-84 words)
and `ncr`, `npr` (the keypad types lower case) as second names. They work anywhere in an expression.

## Registration

`parse.EV` holds all the words in one string, each with a case letter (`' gcd:a lcm:b ...'`). A row
of `run.CMDS`, or a string constant per word, would cost one interned name each
([STEPS.md](STEPS.md), "The name pool"); a string longer than 10 characters costs none. For the same
reason `number.g_fun` is one generator that dispatches on the letter, the runtime keys are `real`
and `imag` (names MicroPython has already) and the catalog rows are one string that `catalog` splits.
`classify` and `okname` search the string; `g_eval` loads the pack when it meets a call, so there is
no preload and no `CMDS` entry.

The words are functions **only before a `(`**. `re^(2x)` is still `r*e^(2x)` and `3im` is `3*i*m`
(`ti_implicit`); `re(3+4i)` is no longer `r*e*(3+4i)`. None of the words can be stored or defined.

## Meaning

| function | rule |
| --- | --- |
| `gcd`, `lcm` | two or more integers, or one list. Not negative; `gcd(0,0)=0`, `lcm(0,n)=0`. Anything else: `gcd needs integers` |
| `mod(x,y)` | `x-y*floor(x/y)`, so the result has the sign of `y` (the TI-Nspire's `mod`; `remainder(` of the TI-84 takes whole numbers only, where the two agree). Any real numbers; `y=0` is Undefined |
| `nCr(n,k)`, `nPr(n,k)` | integers from 0, and 0 when `k>n`. With symbols `n*(n-1)/2` for `k` below 9, otherwise `n!/((n-k)!*k!)`, for integers `0<=k<=n` |
| `min`, `max` | two or more real numbers, or one list; `oo` is allowed. With symbols `(x+y+abs(x-y))/2` |
| `round(x,d)` | `d` decimals, -9 to 9, 0 when left out. A half goes away from 0, as on TI calculators. A result that is not an integer is a decimal, as if typed (DESIGN 6.3). With symbols `sign(x)*floor(abs(x)*10^d+1/2)/10^d` |
| `re`, `im`, `conj` | every symbol is real (DESIGN 8.3) |
| `arg` | above `-pi`, at most `pi`; in the angle mode. `arg(0)` is Undefined, and no sign is guessed: `arg(x)` says `arg needs a known sign` |

**No answer holds a call of these functions.** With symbols each one is written with `floor`, `abs`,
`sign` and factorials, which every later step folds: `sum(nCr(5,k),k,0,5)` is 32 and
`limit(mod(x,3),x,4)` is 1. An unevaluated `nCr(5,k)` would stay standing when `sum` replaced `k`.
`gcd` and `lcm` have no such form. A polynomial gcd is not the integer one (`gcd(k,6)` would be 1,
and `sum(gcd(k,6),k,1,6)` would read 6 instead of 15), so they refuse symbols. A definition
`f(n)=gcd(n,12)` works: it is text until `n` is a number.

**Comparison** (`nv`): the sign or the floor of a constant is taken from its double only when it is
further from the jump than the propagated error (`A.ntol` at 1e-14 per leaf). Otherwise `min` and
`max` keep the formula with `abs`, whose value and decimal are right either way. `mod` and `round`
of a constant then say `mod: not enough digits to decide`: the formula with `floor` is right, but
the decimal shown with it jumps (`mod(10^20*pi,1)` read 0). `round` keeps its formula above 1e11
units of the last place, where the jump is past the digits shown.

**Real and imaginary parts** (`g_parts`) are built bottom up: sums, products, integer powers up to
16, `e^z`, powers and logarithms of complex constants with principal values, real odd roots of
negative numbers as everywhere else (DESIGN 6). A subexpression that is not certainly real for every
real value of its symbols (`sqrt(x)`, `ln(x)`, `f(x)`) is refused: `re needs the form a+b*i`.

Left out: the infix `5 nCr 2` (the app reads key codes, so no TI token reaches the parser), gcd of
polynomials, `sin` and the other functions of a non-real argument inside `re` and `im`, and lists as
the argument of the one-argument functions.

A word of `parse.EV` is not cut out of a longer name, as `sin` is: `xgcd(4,6)`, `dim(2)`, `are(x)`
and `fmin(...)` are unknown functions, not `x*gcd(4,6)`, `d*im(2)` or `f*min(...)`. `Re(`, `Im(` and
`GCD(` are read in any letter case, like the names of commands.
