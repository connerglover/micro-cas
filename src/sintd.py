#@L 2
# The fundamental theorem for a definite integral's steps (docs/notes/STEPS.md): after the walk
# has explained the antiderivative, F(x) is named, F(b) and F(a) are written out, and a check
# pair '~4' asks printer.steps to keep these four lines only when F(b)-F(a) prints as the
# entry's own answer. A definite integral that needed more than the plain theorem (a jump of
# F inside the interval, an improper bound) keeps its steps without them. Loaded once, after
# the walk, by sint; it calls g_int, so it never runs beside sintb or sintc. Either way it ends
# the steps with 'Evaluate at the bounds' and the entry's answer.
# pfrac: the setup of partial fractions, before sint's 'Partial fractions' line: each term of
# the split gets unknowns (A over a linear power, A*x+B over a quadratic one), then their values.
import node as K
import alg as A
import run as R


def bad(e):                                                     #@L 3
    for n in A.postorder(e):
        if n == K.UNDEF or n == K.OO:
            return True
    return False


def pfrac(v, q, x, out, work):                                  #@L 3
    """Before sint's 'Partial fractions' line v=q: v as the sum of unknowns over each power
    in q (A over a linear one, A*x+B over a quadratic one), then their values. A term of any
    other shape writes the split alone, as before."""
    SI = R.MODS['sint']
    t = K.N[q]
    pat, val, k = [t[1]], [], 0
    for j in range(2, len(t), 2) if t[0] == K.ADD else ():
        f = K.mul_(t[j + 1], [(t[j], K.ONE)])
        z, bw = K.N[f], None
        for i in range(2, len(z), 2) if z[0] == K.MUL else ():
            w = K.N[z[i + 1]]
            if w[0] == K.NUM and not w[2] and w[3] == 1 and w[1] < 0 and not K.free_of(z[i], x):
                bw = (z[i], z[i + 1]) if bw is None else ()
        if bw is None:
            pat.append(f)                           # the polynomial part, as it is
            continue
        num = K.mul_(K.ONE, [(f, K.ONE), (bw[0], K.neg_(bw[1]))]) if bw else None
        lin = bw and A.linear(bw[0], x) is not None
        co = ((K.ZERO, num) if K.free_of(num, x) else None) if lin else bw and A.linear(num, x)
        if co is None or not bw or k > 6:
            val = []
            break
        top = K.sym('ABCDFGHJ'[k])
        if not lin:
            k += 1
            val.append(K.mk((K.EQ, top, co[0])))
            top = K.add_([K.mul_(K.ONE, [(top, K.ONE), (x, K.ONE)]), K.sym('ABCDFGHJ'[k])])
        val.append(K.mk((K.EQ, K.sym('ABCDFGHJ'[k]), co[1])))
        k += 1
        pat.append(K.mul_(K.ONE, [(top, K.ONE), bw]))
    if val:
        SI.add(out, 'Set up partial fractions', v, K.add_(pat))
        SI.add(out, 'Solve for the coefficients', K.UNDEF, K.mk((K.LST,) + tuple(val)))
    SI.add(out, 'Partial fractions', v, q)          # sint.prw: the split, then its integral
    work += ['I', q, x, 0]
    return True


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
