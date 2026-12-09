#@L 2
# desolve: a condition's parts, the value of a parameter put in, and the check of a solution.
import node as K
import alg as A
import run as R


def condition(cond, x, y):                                      #@L 3
    # (order, a, b) of the initial condition y(a)=b, y'(a)=b or y''(a)=b
    ct = K.N[cond]
    lhs = K.N[ct[1]] if ct[0] == K.EQ else ct
    if lhs[0] != K.CALL or len(lhs) != 3 or K.N[lhs[1]][0] != K.SYM:
        raise K.CasError('Expected initial conditions y(a)=b')
    name = K.N[lhs[1]][1]
    order = len(name) - len(K.N[y][1])
    if name.rstrip("'") != K.N[y][1] or order > 2:
        raise K.CasError('Invalid initial condition')
    if not K.free_of(lhs[2], x) or not K.free_of(ct[2], x):
        raise K.CasError('Initial conditions must be constant')
    return order, lhs[2], ct[2]


def g_at(cond, eq, f, x, y, yp):                                #@L 2
    # (y' at the first condition of f = 0, its value b): ZERO when y = b solves the equation, ONE
    # for a real number (a solution exists), I when the equation is not real there (sqrt(y) at
    # -1), else None
    order, a, b = condition(cond, x, y)
    v = None
    try:
        if order:
            raise K.CasSoft()
        if R.MODS['norm'].normal(A.subst(f, (y, yp), (b, K.ZERO))) == K.ZERO:
            yield K.ZERO, b
            return
        ln = A.linear(f, yp)
        s = R.MODS['ode2b'].mul(ln[1], ln[0], K.MONE)
        a = A.nev(a)
        n = 0                           # on both sides: 2x*sqrt(1-y^2) is 0 at (0,2)
        for d in (0.001, -0.001):
            n += type(A.nev(s, {x: a + d, y: A.nev(b)})) is complex
        for e in A.postorder((eq, cond)):
            t = K.N[e]
            if t[0] == K.NUM and t[2]:
                n = 0                   # typed with i
        if n == 2:
            v = K.I
        elif type(A.nev(s, {x: a, y: A.nev(b)})) is not complex:
            v = K.ONE
    except K.CasSoft:
        pass
    yield v, b


def g_holds(e, conds, x, y):                                    #@L 2
    # do the conditions y(a)=b hold for y = e? None: not certain. One is y'(a)=b, or e may have a
    # pole between the first and the last (y'=k*y^2, 1/(1-x)): not one solution through both
    NO = R.need('norm')
    for cond in conds:
        order, at, rhs = condition(cond, x, y)
        if order:
            yield None
            return
        try:
            v = NO.normal(K.add_([A.subst(e, x, at), K.neg_(rhs)]))
            v = yield R.MODS['normb'].g_iszero(v)
        except K.CasSoft:
            v = A.NO
        if v == A.NO:
            yield False
            return
    ok = True
    if len(conds) > 1 and not K.V[A.subst(e, x, at)]:
        try:
            a = A.nev(condition(conds[0], x, y)[1])
            d = (A.nev(at) - a) * 0.03125
            for j in range(33):
                n = A.nev(e, {x: a + j * d})
                s = A.nev(e, {x: a + (j + 0.001) * d}) - n
                if type(n) is complex or type(s) is complex:
                    ok = None
                    break
                if j and s * t > 0 and (n - v) * s < 0:     # rises at both ends, but is lower
                    ok = None
                    break
                v, t = n, s
        except K.CasSoft:
            ok = None
    yield ok


def single(v):                                                  #@L 3
    # (g, b): v = g*ln(b) with b and g > 0 rational, or None
    t = K.N[v]
    ps = ()
    if t[0] == K.LN:
        ps = (v, K.ONE)
    elif t[0] == K.MUL and len(t) == 4 and t[3] == K.ONE:
        ps = (t[2], t[1])
    elif t[0] == K.ADD and t[1] == K.ZERO:
        ps = t[2:]
    g = R.MODS['ode2b'].content(ps)
    b = K.ONE
    for j in range(0, len(ps), 2):
        t = K.N[ps[j]]
        if g is None or t[0] != K.LN or K.N[t[1]][0] != K.NUM:
            return None
        b = R.MODS['ode2b'].mul(b, t[1], R.MODS['ode2b'].mul(ps[j + 1], K.mk(g), K.MONE))
    return (K.mk(g), b) if g is not None and K.N[b][0] == K.NUM else None


def onelog(e, v):                                               #@L 3
    # e: k = ln(3)/4-ln(2)/4 as k = ln(3/2)/4, the form of the steps, when v = single(its value)
    # is a quotient; as in solvee.onelog a call named ln, for the answer's text only
    if v is None:
        return e
    t = K.N[v[1]]
    if t[1] == 1 or t[3] == 1 or max(t[1], t[3]) > 99999:
        return e
    return K.rel_(K.EQ, K.N[e][1], R.MODS['ode2b'].mul(v[0], K.mk((K.CALL, K.sym('ln'), v[1]))))


def g_rebase(e, k, v):                                          #@L 2
    # e with the parameter k = v; where v = g*ln(b), b > 1 rational, e^(k*p) becomes b^(g*p)
    old = [k]
    new = [v]
    g = single(v)
    if g is not None:
        g, b = g
        t = K.N[b]
        if t[1] < t[3]:
            b = R.MODS['ode2b'].mul(K.ONE, b, K.MONE)
            g = K.neg_(g)
        for m in A.postorder(e):
            t = K.N[m]
            if t[0] != K.MUL:
                continue
            for j in range(2, len(t), 2):
                ln = A.linear(t[j + 1], k) if t[j] == K.E else None
                if ln is not None and ln[0] != K.ZERO:
                    qs = [(b, R.MODS['ode2b'].mul(ln[0], g)), (K.E, ln[1])]
                    for n in range(2, len(t), 2):
                        if n != j:
                            qs.append((t[n], t[n + 1]))
                    old.append(m)
                    new.append(K.mul_(t[1], qs))
    e = A.subst(e, tuple(old), tuple(new))
    yield A.subst(e, k, v)


def g_verify(sol, f, x, y, yp, ypp, at):                        #@L 2
    # does sol solve f = 0? at: None, or the point of the initial condition. Around it a residual
    # counts that is 0 only on the solution's own interval (y' = sqrt(y), y = (x/2+1)^2): it is
    # 0 at four points on either side; LIKELY needs no clear miss there. None: 0 at none of them.
    mark = K.NN
    NO = R.need('norm')
    DF = R.need('diff')
    t = K.N[sol]
    good = False
    try:
        if t[1] == y:
            d1 = yield DF.g_deriv(t[2], x)
            d2 = K.ZERO
            if not K.free_of(f, ypp):
                d2 = yield DF.g_deriv(d1, x)
            f = A.subst(f, (y, yp, ypp), (t[2], d1, d2))
        else:
            d2 = K.add_([t[1], K.neg_(t[2])])
            d1 = yield DF.g_deriv(d2, x)
            d2 = yield DF.g_deriv(d2, y)
            f = A.subst(f, yp, R.MODS['ode2b'].mul(K.neg_(d1), d2, K.MONE))
        d1 = NO.normal(f)
        ok = yield R.MODS['normb'].g_iszero(d1)
        good = ok == R.MODS['normb'].YES or ok == A.LIKELY
        if ok != R.MODS['normb'].YES and at is not None and t[1] == y:
            at = A.nev(at)
            n = s = 0
            for j in range(-4, 5):
                d1 = {x: at + j * 0.015625}
                d2 = A.nabs(A.nev(f, d1))
                d1 = 1e-9 * (1.0 + A.nabs(A.nev(t[2], d1)))
                if j:
                    n += d2 < d1
                    s += d2 > 1000.0 * d1
            good = None if s == 8 else n == 8 or good and not s
    except K.CasSoft:
        pass
    K.keep(mark, None)
    yield good
