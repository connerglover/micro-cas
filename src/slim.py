#@L 2
# Step-by-step working of a limit (docs/notes/STEPS.md): direct substitution, a common factor,
# L'Hopital's rule, and at infinity the highest powers and the limits of the exponents. Loaded
# by salg, whose helpers it uses. A chain is shown only when it ends at the entry's own answer
# (the check pair, an empty title, that printer.steps compares).
import node as K
import alg as A
import parse as P
import run as R


def top(p, x):                                                  #@L 3
    # the term of the highest power of x in the polynomial p; None: p is no polynomial in x
    n = A.degree(p, x)
    if n < 1 or n > 99:
        return p if not n else None
    ts = []
    for u, k in (A.pco(p, x, n) or ((),))[-1]:
        ts.append(K.mul_(K.mk(k), [(u, K.ONE), (x, K.num(n))]))
    p = K.add_(ts)
    return None if p == K.ZERO else p               # (x+1)^2-x^2: the power cancels


def g_infinite(f, x, a, out):                                   #@L 2
    """limit(f, x, a) at a = oo or -oo: its lines and the check pair, or nothing. Yields True
    when there is a chain."""
    SA = R.MODS['salg']
    LB = R.MODS['limb']
    S = R.STEPS
    n0, g = len(S), f
    for turn in range(2):
        n1 = len(S)
        big = 0
        n, d = SA.frac(g)
        ks = SA.kernels(g, x)
        q = None if ks else top(n, x)
        z = None if q is None else top(d, x)
        if z is not None and (z != d or q != n):
            q = K.mul_(K.ONE, [(q, K.ONE), (z, K.MONE)])
            SA.add(out, 'Keep the highest powers', SA.call('limit', (g, x, a)), SA.call('limit', (q, x, a)))
            z = yield LB.g_direct(q, x, a, 1)
        else:
            q, z = g, None
            for b, p in ks[:4]:
                if not p:
                    z = None
                    break
                w = p
                z = yield LB.g_direct(p, x, a, 1)
                if z is None:
                    w = top(p, x)
                    if w is None or w == p:
                        break
                    SA.add(out, 'Highest power of the exponent', SA.call('limit', (p, x, a)), SA.call('limit', (w, x, a)))
                    z = yield LB.g_direct(w, x, a, 1)
                    q = A.subst(q, p, w)
                if z is None:
                    break
                SA.add(out, 'Limit of the exponent', SA.call('limit', (p, x, a)), z)
                z = yield LB.g_direct(K.mul_(K.ONE, [(b, w)]), x, a, 1)
                if z is None:
                    break
                SA.add(out, 'The exponential goes to 0' if z == K.ZERO else 'The exponential grows' if z == K.OO else
                       'Limit of the exponential', SA.call('limit', (K.mul_(K.ONE, [(b, p)]), x, a)), z)
                if z == K.OO:
                    big = K.mul_(K.ONE, [(b, K.neg_(p))])
            if z is not None:
                z = yield LB.g_direct(q, x, a, 1)
        if z is not None:
            SA.add(out, '', K.UNDEF, z)
            yield True
            return
        del S[n1:]
        del out[2 * n1 - 2:]
        if not big or d == K.ONE:
            break
        q = []                                      # both grow: divide both by the exponential
        for m in (n, d):
            t = K.N[m]
            if t[0] != K.ADD:
                q.append(SA.mul(m, big))
                continue
            w = [SA.mul(t[1], big)]
            for j in range(2, len(t), 2):
                w.append(K.mul_(t[j + 1], [(t[j], K.ONE), (big, K.ONE)]))
            q.append(K.add_(w))
        w = K.mul_(K.ONE, [(q[0], K.ONE), (q[1], K.MONE)])
        SA.add(out, 'Divide top and bottom', SA.call('limit', (g, x, a)), SA.call('limit', (w, x, a)))
        g = w
    del S[n0:]
    del out[2 * n0 - 2:]
    yield False


def g_limit(args, ctx, out):                                    #@L 2
    """limit(f, x, a, [side]) and limit(f, x=a, [side]): direct substitution, after up to
    three uses of L'Hopital's rule on 0/0 or oo/oo. Yields the answer step's title, or None."""
    f, x = args[0], args[1]
    t = K.N[x]
    side = K.ZERO
    if t[0] == K.EQ:
        if len(args) > 3:
            yield None
            return
        x, a = t[1], t[2]
        if len(args) == 3:
            side = args[2]
    else:
        if len(args) < 3:
            yield None
            return
        a = args[2]
        if len(args) == 4:
            side = args[3]
    q = K.N[side]
    if K.N[x][0] != K.SYM or q[0] != K.NUM or q[2] or q[3] != 1 or q[1] not in (-1, 0, 1):
        yield None
        return
    ctx[P.X_MV] = x
    R.need('lim')
    LB = R.MODS['limb']
    SA = R.MODS['salg']
    tail = (x, a, side) if q[1] else (x, a)
    if a == K.OO or K.isninf(a):
        if (yield g_infinite(f, x, a, out)):
            yield 'Evaluate'
            return
    for k in range(4):
        r = yield LB.g_direct(f, x, a, q[1] or 1)
        if r is not None:
            SA.add(out, '', K.UNDEF, r)         # the check: r is the entry's answer
            SA.add(out, 'Direct substitution', x, a)
            yield 'Evaluate'
            return
        n, d = SA.frac(f)
        if d == K.ONE:
            break
        rn = yield LB.g_direct(n, x, a, q[1] or 1)
        rd = yield LB.g_direct(d, x, a, q[1] or 1)
        if rn is None or rd is None:
            break
        if rn == rd == K.ZERO and A.degree(n, x) > 0 and A.degree(d, x) > 0:
            g = R.MODS['norm'].normal(f)         # 0/0 of two polynomials: their common factor
            gn, gd = SA.frac(g)
            c = R.MODS['norm'].normal(K.mul_(K.ONE, [(n, K.ONE), (gn, K.MONE)]))
            if g != f and not K.free_of(c, x):
                eq = K.mk((K.EQ, n, SA.mul(c, gn)))
                SA.add(out, 'Factor', K.UNDEF, eq if K.free_of(gd, x) else K.mk((K.LST, eq, K.mk((K.EQ, d, SA.mul(c, gd))))))
                SA.add(out, 'Cancel the common factor', SA.call('limit', (f,) + tail),
                    SA.call('limit', (g,) + tail))
                f = g
                continue
        title = "L'Hopital's rule: 0/0"
        if rn != K.ZERO or rd != K.ZERO:
            if not ((rn == K.OO or K.isninf(rn)) and (rd == K.OO or K.isninf(rd))):
                break
            title = "L'Hopital's rule: oo/oo"
        n = yield R.MODS['diff'].g_deriv(n, x)
        d = yield R.MODS['diff'].g_deriv(d, x)
        g = K.mul_(K.ONE, [(n, K.ONE), (d, K.MONE)])
        s = yield R.MODS['norm'].g_autosimp(g)
        if s is not None:
            g = s
        SA.add(out, title, SA.call('limit', (f,) + tail), SA.call('limit', (g,) + tail))
        f = g
    yield None
