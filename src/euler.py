#@L 2
# converge's other part (converge.py): the growth of a term, Euler's method and the steps of both.
import node as K
import alg as A
import parse as P
import run as R

FLAT = (K.ZERO, K.ONE, K.ZERO, K.ZERO)


def val(n):                                                     #@L 4
    t = K.N[n]
    return t[1] / t[3]                                          #@float-ok


def mul(a, b):                                                  #@L 4
    return K.mul_(K.ONE, [(a, K.ONE), (b, K.ONE)])


def signval(r):                                                 #@L 3
    """1, -1 or 0: the term with the growth r grows without bound, tends to 0, or to c."""
    v = A.nrun(A.nprog(r[1], ()), ())
    for d in (val(r[0]), v - 1 if abs(v - 1) > 1e-12 else 0, val(r[2]), val(r[3])):
        if d:
            return 1 if d > 0 else -1
    return 0


def add(out, title, a, b):                                      #@L 4
    R.STEPS.append(title)
    out.append(a)
    out.append(b)


def call(name, args):                                           #@L 4
    return K.mk((K.CALL, K.sym(name)) + tuple(args))


def ratio(k):                                                   #@L 3
    # limit(abs(f(k+1)/f(k)),k,oo); f, since a(k) reads as a product
    c = K.mul_(K.ONE, [(call('f', (K.add_([k, K.ONE]),)), K.ONE), (call('f', (k,)), K.MONE)])
    return call('limit', (K.fn_(K.ABS, c), k, K.OO))


def g_ratio(b, s, e, u, k):                                     #@L 2
    """The growth of b^e, e not constant; s and u: the growths of b and e. None: unknown."""
    w = A.linear(e, k)
    if K.free_of(b, k):
        if w is not None:
            yield (K.ZERO, K.mul_(K.ONE, [(b, w[0])]), K.ZERO, K.ZERO, K.mul_(K.ONE, [(b, w[1])]))
            return
        g = signval(u)
        c = K.mul_(K.ONE, [(b, u[4])]) if u[4] else None
        if g < 1:
            yield FLAT + (K.ONE if g else c,)
        elif u[0] == K.ZERO and u[1] == K.ONE and u[2] == K.ONE and u[3] == K.ZERO and c:
            yield (K.ZERO, c, K.ZERO, K.ZERO, None)
        elif c:
            g = 99 if (A.nev(u[4]) > 0) == (A.nev(b) > 1) else -99
            c = (u[1] != K.ONE, val(u[0]), val(u[2]) - 1, val(u[3])) > (False, 0, 0, 0)
            if c:                               # faster than k in the exponent, or slower
                yield (K.num(g),) + FLAT[1:] + (None,)
            elif u[2] != K.ZERO:
                yield FLAT[:2] + (K.num(g), K.ZERO, None)
        return
    if w is not None and K.N[w[0]][0] == K.NUM and K.N[w[1]][0] == K.NUM and s[0] == s[3] == K.ZERO and \
            s[1] == K.ONE and s[4] and (s[2] != K.ZERO or s[4] != K.ONE) and (yield R.MODS['limb'].g_lead(b, k, K.OO, 1)):
        yield (mul(s[2], w[0]), K.mul_(K.ONE, [(s[4], w[0])]), mul(s[2], w[1]), K.ZERO, None)
    elif s[:4] == FLAT:                         # (1-1/k)^(k^2)
        v = yield R.MODS['lim'].g_lim(K.mul_(K.ONE, [(e, K.ONE), (K.fn_(K.LN, b), K.ONE), (k, K.MONE)]), k, K.OO)
        if K.N[v][0] <= K.FLT:
            yield (K.ZERO, K.mul_(K.ONE, [(K.E, v)]), K.ZERO, K.ZERO, None)


def g_growth(f, k):                                             #@L 2
    """The growth (a, l, p, q, c) of f as k -> oo; a, p and q are numbers, c None when it is some
    constant that nothing needs. None: unknown."""
    d = {}
    NO = R.MODS['norm']
    for n in A.postorder(f):
        t = K.N[n]
        r = None
        s = d.get(t[1]) if t[0] >= K.FN0 else None
        if K.free_of(n, k):
            r = FLAT + (n,)
        elif n == k:
            r = (K.ZERO, K.ONE, K.ONE, K.ZERO, K.ONE)
        elif t[0] == K.MUL:
            r = FLAT + (t[1],)
            for j in range(2, len(t), 2):
                s, e = d.get(t[j]), t[j + 1]
                if s is not None and not K.free_of(e, k):
                    if d.get(e) is None:
                        s = None
                    else:
                        s = yield g_ratio(t[j], s, e, d[e], k)
                    e = K.ONE
                if s is None or K.N[e][0] != K.NUM or K.N[e][2]:
                    r = None
                    break
                r = (K.add_([r[0], mul(s[0], e)]), mul(r[1], K.mul_(K.ONE, [(s[1], e)])),
                     K.add_([r[2], mul(s[2], e)]), K.add_([r[3], mul(s[3], e)]),
                     mul(r[4], K.mul_(K.ONE, [(s[4], e)])) if r[4] and s[4] else None)
        elif t[0] == K.ADD:
            top = None
            for j in range(0, len(t), 2):       # the fastest term; equal ones add up
                u, e = (t[j], t[j + 1]) if j else (t[1], K.ONE)
                s = FLAT + (u,) if K.free_of(u, k) else d.get(u)
                if s is None:
                    r = None
                    break
                if u == K.ZERO:
                    continue
                g = (val(s[0]), A.nev(s[1]), val(s[2]), val(s[3]))
                c = mul(s[4], e) if s[4] else None
                if top is None or g > top:
                    top = g
                    r = s[:4] + (c,)
                elif g == top:
                    r = r[:4] + (NO.normal(K.add_([r[4], c])) if r[4] and c else None,)
            if r is not None and (r[4] is None or r[4] == K.ZERO):
                r = None
        elif t[0] == K.LN and s is not None:
            if s[0] != K.ZERO:
                r = (K.ZERO, K.ONE, K.ONE, K.ONE, s[0])
            elif signval(FLAT[:1] + (s[1],) + FLAT[2:]):
                r = (K.ZERO, K.ONE, K.ONE, K.ZERO, K.fn_(K.LN, s[1]))
            elif s[2] != K.ZERO:
                r = (K.ZERO, K.ONE, K.ZERO, K.ONE, s[2])
            elif s[3] == K.ZERO and s[4]:
                c = NO.normal(K.fn_(K.LN, s[4]))
                r = FLAT + (c,) if c != K.ZERO else None
        elif t[0] == K.FACT:                    # Stirling
            w = A.linear(t[1], k)
            if w is not None and K.N[w[0]][0] == K.NUM and K.N[w[1]][0] == K.NUM and val(w[0]) > 0:
                r = (w[0], K.mul_(K.ONE, [(w[0], w[0]), (K.E, K.neg_(w[0]))]), K.add_([w[1], K.HALF]), K.ZERO, None)
        elif t[0] == K.ABS:
            r = s
        elif t[0] == K.ATAN and s is not None and s[4] and signval(s) > 0:
            r = FLAT + (mul(K.HALF, K.PI),)
        if r is None and (t[0] == K.ADD or t[0] == K.LN or K.FN0 <= t[0] < K.ABS and s is not None and signval(s) < 1):
            v = yield R.MODS['limb'].g_lead(n, k, K.OO, 1)
            if v is not None:
                r = (K.ZERO, K.ONE, K.num(-v[0]), K.ZERO, v[1])
            for j in (1, 2, 3, 4, 6) if r is None else ():      # sqrt(k+1)-sqrt(k)
                v = yield R.MODS['lim'].g_lim(K.mul_(K.ONE, [(n, K.ONE), (k, K.num(j, 0, 2))]), k, K.OO)
                if K.N[v][0] == K.NUM and v != K.ZERO:
                    r = (K.ZERO, K.ONE, K.num(-j, 0, 2), K.ZERO, v)
                    break
        d[n] = r
        yield R.TICK
    yield d[f]


def g_diff(args, ctx, out=None):                                #@L 2
    """euler(f,x0,y0,h,n): y after n steps of size h of dy/dx = f(x,y)."""
    R.need('norm')
    NO = R.MODS['norm']
    f, x0, v, h, n = args
    y = K.sym('y')
    x = K.sym('x')
    t = K.sym('t')
    if K.free_of(f, x) and not K.free_of(f, t):
        x = t
    n = K.N[n]
    if n[0] != K.NUM or n[2] or n[3] != 1 or not 0 < n[1] <= 200 or K.V[f] & ~(K.V[x] | K.V[y]) or \
            K.V[x0] | K.V[v] | K.V[h] or K.LST <= K.N[f][0] <= K.GE:
        raise K.CasError('Expected euler(f,x0,y0,h,n)')
    ctx[P.X_MV] = x
    mark = K.NN
    for j in range(n[1]):
        m = NO.normal(A.subst(f, (x, y), (x0, v)))
        x0 = NO.normal(K.add_([x0, h]))
        v = NO.normal(K.add_([v, mul(h, m)]))
        t = K.N[v]
        if t[0] != K.NUM or t[3] > 1000000:     # roots, e^x or long fractions: decimals
            v = P.approx(v)
        if out is not None:
            if n[1] < 11:
                add(out, 'Slope %d' % (j + 1), call('diff', (y, x)), m)
            if n[1] < 25:
                add(out, 'Step %d' % (j + 1), K.mk((K.CALL, y, x0)), v)
        else:
            x0, v = K.keep(mark, (x0, v))
        yield R.TICK
    yield v


def g_walk(args, ctx):                                          #@L 2
    """The working (salg.g_walk): the command once more, writing its steps."""
    out = []
    if R.STEPS[0] == 'euler':
        yield g_diff(args, ctx, out)
    else:
        yield R.MODS['converge'].g_sum(args, ctx, out)
    if not out:
        raise K.CasError(R.M_NOSTEPS)
    if ctx[P.X_APPROX]:
        for j in range(len(out)):
            out[j] = P.approx(out[j])
        ctx[P.X_APPROX] = 0
    add(out, 'Answer', K.UNDEF, K.UNDEF)
    yield K.mk((K.LST,) + tuple(out))
