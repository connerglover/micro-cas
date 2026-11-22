#@L 2
# The fundamental theorem for a definite integral's steps (docs/notes/STEPS.md): after the walk
# has explained the antiderivative, F(x) is named, F(b) and F(a) are written out, and a check
# pair '~4' asks printer.steps to keep these four lines only when F(b)-F(a) prints as the
# entry's own answer. A definite integral that needed more than the plain theorem (a jump of
# F inside the interval, an improper bound) keeps its steps without them. Loaded once, after
# the walk, by sint; it calls g_int, so it never runs beside sintb or sintc. Either way it ends
# the steps with 'Evaluate at the bounds' and the entry's answer.
import node as K
import alg as A
import run as R


def bad(e):                                                     #@L 3
    for n in A.postorder(e):
        if n == K.UNDEF or n == K.OO:
            return True
    return False


def g_ftc(args, out):                                           #@L 2
    f, x, a, b = args
    NO, NB, SI = R.MODS['norm'], R.MODS['normb'], R.MODS['sint']
    if K.free_of(a, x) and K.free_of(b, x) and not (bad(a) or bad(b)):
        r = yield R.scoped(R.MODS['int'].g_int(f, x, 1))
        if r is not None and r[1] == K.ZERO:
            F = yield R.scoped(NB.g_polish(r[0], x, True))
            hi = yield R.scoped(NB.g_polish(NO.normal(A.subst(F, x, b)), x, True))
            lo = yield R.scoped(NB.g_polish(NO.normal(A.subst(F, x, a)), x, True))
            if not (bad(hi) or bad(lo)):
                Fb, Fa = SI.call('F', (b,)), SI.call('F', (a,))
                SI.add(out, 'Antiderivative', SI.call('F', (x,)), F)
                SI.add(out, 'Fundamental theorem', SI.call('integrate', args),
                       K.add_([Fb, K.mul_(K.MONE, [(Fa, K.ONE)])]))
                SI.add(out, 'Upper bound', Fb, hi)
                SI.add(out, 'Lower bound', Fa, lo)
                d = K.add_([hi, K.mul_(K.MONE, [(lo, K.ONE)])])
                SI.add(out, '~4', K.UNDEF, (yield R.scoped(NB.g_polish(NO.normal(d), x, True))))
    SI.add(out, 'Evaluate at the bounds', SI.call('integrate', args), K.UNDEF)
    yield True
