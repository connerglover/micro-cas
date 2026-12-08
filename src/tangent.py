#@L 2
# Classroom commands: tangent(f,x,a), csquare(q,x) (complete the square), quo(a,b,x) and
# rem(a,b,x) (docs/notes/T2.md). Part of the sdiff family, so that they cost nothing until used
# and need no pack of their own. Functions here take names that other modules use already: a new
# one would be one more interned name for the whole session (docs/notes/STEPS.md, "The name pool").
import node as K
import alg as A
import parse as P
import run as R

MAXDEG = 40


def product(e):                                                 #@L 4
    # the nodes of e (as A.postorder), and each power in a product by itself: k*sqrt(ln(x)) holds
    # no node sqrt(ln(x))
    out = A.postorder(e)
    for n in out[:]:
        t = K.N[n]
        if t[0] == K.MUL:
            for j in range(2, len(t), 2):
                if t[j + 1] != K.ONE:
                    out.append(K.mul_(K.ONE, [(t[j], t[j + 1])]))
    return out


def g_diff(args, ctx):                                          #@L 2
    # tangent: y = f(a) + f'(a)*(x-a) as y = m*x+c. f is taken as typed, so (x^2-1)/(x-1) has no
    # tangent at 1. f'(a) may be read from any form of f' that is continuous at a (mean value
    # theorem: f is continuous where it is defined, but for sign, floor and ceil).
    R.need('norm')
    NO = R.MODS['norm']
    f, x = args[0], args[1]
    a = x
    if len(args) == 3:
        a = args[2]
    elif K.N[x][0] == K.EQ:                                     # tangent(f,x=a), as taylor
        x, a = K.N[x][1:]
    y = K.sym('y')
    if K.N[f][0] == K.EQ and K.N[f][1] == y:
        f = K.N[f][2]
    if K.N[x][0] != K.SYM or not K.free_of(a, x) or K.LST <= K.N[a][0] <= K.GE or \
            K.LST <= K.N[f][0] <= K.GE:
        raise K.CasError('Expected tangent(f,x,a)')
    if x == y or not K.free_of(f, y) or not K.free_of(a, y):
        raise K.CasError('The line uses y: rename it in f')
    ctx[P.X_MV] = x
    bad = k = 0
    try:
        v = A.subst(f, x, a)
        for n in A.postorder((a, f, v)):
            t = K.N[n]
            if t[0] <= K.FLT and t[2] or n == K.OO or n == K.UNDEF:     # t[2]: imaginary part
                bad = 1
    except K.CasSoft:
        bad = 1
    if not bad and not K.V[a]:
        try:
            s = A.nev(a)
            bad = type(s) is complex
            for n in product(f):        # ln(x)^2 at -1 is real, but ln(x) is not; sqrt(-x^2)
                if bad or K.N[n][0] <= K.ADD or K.V[n] | K.V[x] != K.V[x]:     # at 0: isolated
                    continue
                u = 0
                for h in (-1e-4, 1e-4, 0.0):
                    try:
                        t = type(A.nev(n, {x: s + h + h * A.nabs(s)})) is complex
                    except K.CasSoft:   # beyond the float range: the exact value stands
                        continue
                    if h:
                        u += t or A.LEFTREAL[0]
                    else:
                        bad = t or A.LEFTREAL[1]
                k = k or u > 1
        except K.CasSoft:
            pass
    if bad:
        raise K.CasError('f is not defined there')
    bad = k
    for n in A.postorder(f):            # a corner or a jump: f' is wrong or missing there
        t = K.N[n]
        if K.free_of(n, x):
            continue
        if t[0] == K.CALL or t[0] == K.BIGO:
            bad = 1
        elif t[0] == K.ABS or K.SIGN <= t[0] <= K.CEIL:
            s = A.subst(t[1], x, a)
            if t[0] > K.SIGN and not K.V[s]:                    # floor, ceil: at an integer
                s = K.add_([s, K.neg_(K.fn_(K.FLOOR, K.add_([s, K.HALF])))])
            if (yield R.MODS['normb'].g_iszero(s)) != A.NO:
                bad = 1
    m = None
    d = K.ZERO
    if not bad:
        d = yield R.MODS['diff'].g_deriv(f, x)
        if d is None:                   # 0^x
            raise K.CasError('Cannot find a slope there')
        for s in (d, NO.normal(d)):
            try:
                m = A.subst(s, x, a)
                break
            except K.CasSoft:
                pass
    if m is None and not bad:
        try:
            s = A.subst(NO.normal(K.mul_(K.ONE, [(d, K.MONE)])), x, a)
        except K.CasSoft:
            s = None
        if s == K.ZERO:                 # 1/f' -> 0
            raise K.CasError('Vertical tangent there')
    if m is not None:
        for n in product((v, m, d)):
            t = K.N[n]
            if t[0] <= K.FLT and t[2] or n == K.OO or n == K.UNDEF or \
                    t[0] == K.CALL and not K.free_of(n, x):
                bad = 1
            elif t[0] >= K.COMP and not K.V[n] and A.nprobe(n) == A.UNKNOWN:
                try:                    # not real (acos(2)), or 1/0 in disguise
                    A.nev(n)
                    bad = 1
                except K.CasSoft:       # beyond the float range
                    pass
    if bad or m is None:
        raise K.CasError('Cannot find a slope there')
    s = yield NO.g_autosimp(m)
    m = m if s is None else s
    v = K.add_([v, K.mul_(K.MONE, [(m, K.ONE), (a, K.ONE)])])
    s = yield NO.g_autosimp(v)
    v = v if s is None else s
    yield K.mk((K.EQ, y, K.add_([K.mul_(K.ONE, [(m, K.ONE), (x, K.ONE)]), v])))


def g_poly(args, ctx, j):                                       #@L 2
    # quo (j = 0), rem (1) and csquare (2) in x: the last argument, or the only variable of the
    # others, else x. The coefficients are any expressions free of x; a symbolic leading
    # coefficient is taken as not 0.
    R.need('norm')
    NO = R.MODS['norm']
    fs = args[:1 + (j < 2)]
    if len(args) > len(fs):
        x = args[-1]
    else:
        ps = R.MODS['diff'].variables(K.mk((K.LST,) + fs))
        x = ps[0] if len(ps) == 1 else K.sym('x')
    if K.N[x][0] != K.SYM:
        raise K.CasError('Invalid argument')
    ctx[P.X_MV] = x
    m = 'Need polynomials, degree<=40' if j < 2 else 'Expected a quadratic'
    ps = []
    for e in fs:
        t = K.N[e]
        if t[0] == K.EQ and j > 1:
            e = K.add_([t[1], K.neg_(t[2])])
            if K.free_of(t[1], x):      # y=x^2+6*x+5 -> (x+3)^2=y+4
                e = K.neg_(e)
        co = None
        if (K.N[e][0] < K.LST or K.N[e][0] > K.GE) and K.OO not in A.postorder(e):
            e = NO.normal(e, 1)
            n = A.degree(e, x)
            if 0 <= n <= MAXDEG:
                co = A.pco(e, x, n)
        if co is None:
            raise K.CasError(m)
        p = []
        for ts in co:
            c = []
            for u, k in ts:
                c.append(K.mul_(K.mk(k), [(u, K.ONE)]))
            p.append(NO.normal(K.add_(c)))
        while p:                        # the leading coefficient must be known not to be 0
            n = yield R.MODS['normb'].g_iszero(p[-1])
            if n == A.NO:
                break
            if n == A.LIKELY:
                raise K.CasError('Cannot compare with 0')
            p.pop()
        ps.append(p)
    if j > 1:                           # a*x^2+b*x+c = a*(x+h)^2+k, h = b/(2a), k = c-a*h^2
        if len(p) != 3:
            raise K.CasError(m)
        u = NO.normal(K.mul_(K.HALF, [(p[1], K.ONE), (p[2], K.MONE)]))
        k = NO.normal(K.add_([p[0], K.mul_(K.MONE, [(p[2], K.ONE), (u, K.TWO)])]))
        e = K.mul_(K.ONE, [(p[2], K.ONE), (K.add_([x, u]), K.TWO)])
        yield K.mk((K.EQ, e, K.neg_(k))) if t[0] == K.EQ else K.add_([e, k])
        return
    a, b = ps
    if not b:
        raise K.CasError('Division by zero')
    if K.free_of(args[0], x) and K.free_of(args[1], x):
        raise K.CasError('No variable in the polynomials')      # quo(17,5): 17/5 or 3
    n = len(b) - 1
    q = [K.ZERO] * max(0, len(a) - n)
    mark = K.NN
    while len(a) > n:                   # long division
        i = len(a) - 1 - n
        t = NO.normal(K.mul_(K.ONE, [(a.pop(), K.ONE), (b[n], K.MONE)]))
        q[i] = t
        for e in range(n):
            if t != K.ZERO and b[e] != K.ZERO:
                a[i + e] = NO.normal(K.add_([a[i + e], K.mul_(K.MONE, [(t, K.ONE), (b[e], K.ONE)])]))
        t = K.keep(mark, tuple(q + a))
        a = list(t[len(q):])
        q = list(t[:len(q)])
        yield R.TICK
    ts = []
    for c in (a if j else q):
        ts.append(K.mul_(K.ONE, [(c, K.ONE), (x, K.num(len(ts)))]))
    yield K.add_(ts)


def g_ratio(args, ctx):                                         #@L 2
    yield (yield g_poly(args, ctx, 0))


def g_piece(args, ctx):                                         #@L 2
    yield (yield g_poly(args, ctx, 1))


def g_form(args, ctx):                                          #@L 2
    yield (yield g_poly(args, ctx, 2))
