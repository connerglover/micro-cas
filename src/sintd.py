#@L 2
# The fundamental theorem for a definite integral's steps (docs/notes/STEPS.md): after the walk
# has explained the antiderivative, F(x) is named, F(b) and F(a) are written out, and a check
# pair '~4' asks printer.steps to keep these four lines only when F(b)-F(a) prints as the
# entry's own answer. A definite integral that needed more than the plain theorem (a jump of
# F inside the interval, an improper bound) keeps its steps without them. Loaded once, after
# the walk, by sint; it calls g_int, so it never runs beside sintb or sintc. Either way it ends
# the steps with 'Evaluate at the bounds' and the entry's answer.
# A single chain of substitutions is also written with its own bounds (g_bounds). g_approx: an
# integral whose value was computed numerically.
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


def g_bounds(args, out):                                        #@L 2
    """The integral after each substitution that opens the walk, with the bounds of its own
    variable: integrate(f,x,a,b)=c*integrate(q,u,u(a),u(b)). Yields the number of lines."""
    SI = R.MODS['sint']
    NO, S = R.MODS['norm'], R.STEPS
    f, x, a, b = args
    c, n = K.ONE, 0
    for j in range(0, len(out) - 2, 2):
        s = S[(j >> 1) + 1]
        if s == 'Rewrite the integral':
            continue
        k = A.split_const(f, x)
        i = SI.call('integrate', (f, x))
        if s == 'Constant multiple' and out[j] == i:
            c, f = SI.mul(c, k[0]), k[1]
            continue
        z = K.N[out[j + 1]]
        if s != 'Substitution' and s != 'Trig substitution' or out[j + 2] != i or z[0] != K.LST:
            break
        q = K.N[out[j + 3]]
        z = K.N[z[1]]
        u = z[2]
        if z[1] == x:                               # x = k*sin(w): w = asin(x/k)
            k = A.split_const(u, q[3])
            t = K.N[k[1]][0]
            if t != K.SIN and t != K.TAN:
                break
            u = K.fn_(K.ASIN if t == K.SIN else K.ATAN, SI.div(x, k[0]))
        try:
            a, b = NO.normal(A.subst(u, x, a)), NO.normal(A.subst(u, x, b))
        except K.CasSoft:
            break
        f, x = q[2], q[3]
        if bad(a) or bad(b):
            break
        SI.add(out, 'Change the bounds', SI.call('integrate', args), SI.mul(c, SI.call('integrate', (f, x, a, b))))
        n += 1
    yield n


def g_approx(args, out):                                        #@L 2
    """The steps of a definite integral with a numeric value. That no elementary antiderivative
    exists is said only where Liouville's theorem shows it at once: e^p, sin(p) and cos(p) for a
    polynomial p of degree 2 or more, and the same over x for degree 1."""
    SI = R.MODS['sint']
    f, x, a, b = args
    v = A.split_const(f, x)[1]
    t = K.N[v]
    p = inv = 0
    for j in range(2, len(t), 2) if t[0] == K.MUL else (0,):
        u, w = (t[j], t[j + 1]) if j else (v, K.ONE)
        k = K.N[u]
        if u == x and w == K.MONE:
            inv = 1
        elif not p and (k[0] == K.SIN or k[0] == K.COS) and w == K.ONE:
            p = k[1]
        elif not p and K.csign(u) > 0 and not K.free_of(w, x):
            p = w
        else:
            p = K.ZERO
            break
    n = A.degree(R.MODS['norm'].normal(p, 1), x) if p else 0
    if n == 1 if inv else n > 1:
        SI.add(out, 'No elementary antiderivative', K.UNDEF, SI.call('integrate', (f, x)))
        if not inv and not (bad(a) or bad(b)):
            SI.add(out, 'Fundamental theorem', SI.call('integrate', args),
                   K.add_([SI.call('F', (b,)), K.mul_(K.MONE, [(SI.call('F', (a,)), K.ONE)])]))
    SI.add(out, 'Numerical integration', SI.call('integrate', args), K.UNDEF)
    yield True


def g_ftc(args, out):                                           #@L 2
    if R.STEPS[-1] == 'Add the pieces':             # all done (g_pieces)
        yield True
        return
    if not out:                                     # sint left the walk out
        yield g_approx(args, out)
        yield True
        return
    f, x, a, b = args
    NO, NB, SI = R.MODS['norm'], R.MODS['normb'], R.MODS['sint']
    if K.free_of(a, x) and K.free_of(b, x) and not (bad(a) or bad(b)):
        r = yield R.scoped(R.MODS['int'].g_int(f, x, 1))
        if r is not None and r[1] == K.ZERO:
            F = yield R.scoped(NB.g_polish(r[0], x, True))
            hi = yield R.scoped(NB.g_polish(NO.normal(A.subst(F, x, b))))
            lo = yield R.scoped(NB.g_polish(NO.normal(A.subst(F, x, a))))
            if not (bad(hi) or bad(lo)):
                Fb, Fa = SI.call('F', (b,)), SI.call('F', (a,))
                n = yield g_bounds(args, out)
                SI.add(out, 'Antiderivative', SI.call('F', (x,)), F)
                SI.add(out, 'Fundamental theorem', SI.call('integrate', args),
                       K.add_([Fb, K.mul_(K.MONE, [(Fa, K.ONE)])]))
                SI.add(out, 'Upper bound', Fb, hi)
                SI.add(out, 'Lower bound', Fa, lo)
                d = K.add_([hi, K.mul_(K.MONE, [(lo, K.ONE)])])
                SI.add(out, '~' + str(4 + n), K.UNDEF, (yield R.scoped(NB.g_polish(NO.normal(d)))))
    SI.add(out, 'Evaluate at the bounds', SI.call('integrate', args), K.UNDEF)
    yield True
