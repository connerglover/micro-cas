#@L 2
# analyze(f,[x]): a curve sketch in words (docs/notes/T3.md): the domain, the zeros, where f rises
# and falls, its maxima and minima, where it bends and its inflection points. All of it comes from
# the solver and the inequalities of ineq.py, so what those cannot prove is refused, not guessed.
# Function names are ones other modules use already (docs/notes/STEPS.md, "The name pool").
import node as K
import alg as A
import parse as P
import run as R


def ends(r, x):                                                 #@L 4
    """The pieces of the solution r of an inequality as (left end, right end), None for no end."""
    t = K.N[r]
    out = []
    for r in t[2:] if t[0] == K.CALL else (r,):
        t = K.N[r]
        if t[0] == K.LT or t[0] == K.LE:
            a, b = t[1:]
            if a == x:
                out.append((None, b))
            elif b == x:
                out.append((a, None))
            else:                               # (a<x)<b
                out.append((K.N[a][1], b))
    return out


def g_at(f, x, a):                                              #@L 2
    """f at a, simplified; None where it is not defined."""
    try:
        v = A.subst(f, x, a)
        s = yield R.MODS['norm'].g_autosimp(v)
        v = v if s is None else s
        s = A.nev(v)
        if type(s) is complex or v == K.OO or K.isninf(v):
            v = None
    except (K.CasSoft, K.CasError):
        v = None
    yield v


def g_cut(f, d, x, md, out, ts):                                #@L 2
    """The working of one derivative d of f, titles ts: where d > 0, where d < 0, and the points
    of f between the two, from left to right."""
    ps = []
    for o in (K.GT, K.LT):
        r = K.rel_(o, d, K.ZERO)
        if r != K.FALSE:
            r = yield R.MODS['ineq'].g_ineq(r, x, md)
            if r is None:
                raise K.CasSoft(R.MODS['solve'].M_CANT)
        t = ts[len(ps)]
        ps.append([(None, None)] if r == K.TRUE else ends(r, x))
        if r == K.TRUE:
            out += (t + ' for every ' + K.N[x][1], K.UNDEF, f)
        elif ps[-1]:
            out += (t, K.UNDEF, r)
    pts = []                                    # (its decimal, title, point, value)
    for j in (0, 1):
        for a, b in ps[j]:
            for u, v in ps[1 - j]:
                if b is not None and u == b:
                    v = yield g_at(f, x, b)
                    if v is not None:
                        pts.append((A.nev(b), ts[2 + j], b, v))
    pts.sort()
    yield pts


def g_form(args, ctx, out=None):                                #@L 2
    """The maxima and minima of f as f(a)=b; the whole working goes to out, three entries a step:
    title, left side, right side."""
    out = [] if out is None else out
    f = args[0]
    y = K.sym('y')
    if K.N[f][0] == K.EQ and K.N[f][1] == y:
        f = K.N[f][2]
        c = []                                  # the domain is read from what was typed
        for t in R.CTX:
            if t[1] != '=' and (c or t[1] != 'y'):
                c.append(t)
        R.CTX = c
    SO = R.need('solve')
    R.need('ineq')
    DF = R.need('diff')
    if len(args) > 1:
        x = args[1]
    else:
        x = DF.variables(f)
        x = x[0] if len(x) == 1 else K.sym('x')
    if K.N[x][0] != K.SYM or K.LST <= K.N[f][0] <= K.GE:
        raise K.CasError('Expected analyze(f,x)')
    if K.free_of(f, x):
        raise K.CasError('f is constant')
    ctx[P.X_MV] = x
    md = 1 if ctx[P.X_DEG] else 0
    t = R.CTX[-1]
    if t[0] != 'F':
        raise K.CasError(K.M_RESULT)
    R.CTX[-1] = ('F', 'solve') + tuple(t[2:])   # the domain of what was typed (ineqb.g_typed)
    r = yield R.MODS['ineq'].g_ineq(K.TRUE, x, md)
    if r is None:
        raise K.CasSoft(SO.M_CANT)
    if r != K.TRUE:
        out += ('Domain', K.UNDEF, r)
    v = yield g_at(f, x, K.ZERO)
    if v is not None:
        out += ('Crosses the y axis', K.mk((K.CALL, K.sym('f'), K.ZERO)), v)
    r = yield SO.g_solve((K.mk((K.EQ, f, K.ZERO)), x), ctx)
    if r is None or r == K.TRUE:
        out += ('Zeros: cannot solve', f, K.ZERO)
    elif len(K.N[r]) == 1:
        out += ('No zeros', K.UNDEF, f)
    else:
        out += ('Zeros', K.UNDEF, r)
    ms = []
    d = f
    for ts in (('Increasing', 'Decreasing', 'Maximum', 'Minimum'),
               ('Bends up', 'Bends down', 'Inflection point', 'Inflection point')):
        s = yield DF.g_deriv(d, x)
        if s is None:
            raise K.CasSoft(SO.M_CANT)
        v = yield R.MODS['norm'].g_autosimp(s)
        s = s if v is None else v
        out += ('Second derivative' if d != f else 'Derivative', K.mk((K.CALL, K.sym('diff'), d, x)), s)
        d = s
        r = yield g_cut(f, d, x, md, out, ts)
        if r is None:                   # a failure in a generator called arrives as None
            raise K.CasSoft(SO.M_CANT)
        for n, t, a, v in r:
            r = K.mk((K.CALL, K.sym('f'), a))
            out += (t, r, v)
            if ts[0] == 'Increasing':
                ms.append(K.mk((K.EQ, r, v)))
    if ms:
        yield K.mk((K.LST,) + tuple(ms))
    else:
        yield K.mk((K.DIVG, K.sym('No maximum or minimum')))


def g_walk(args, ctx):                                          #@L 2
    """The working (salg.g_walk): the command once more, writing its steps."""
    s = []
    yield g_form(args, ctx, s)
    out = [K.LST]
    for j in range(0, len(s), 3):
        R.STEPS.append(s[j])
        out += s[j + 1:j + 3]
    R.STEPS.append('Answer')
    yield K.mk(tuple(out) + (K.UNDEF, K.UNDEF))
