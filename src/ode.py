#@L 2
# CVODE: first-order separation/linear equations and constant-coefficient second order.
import node as K
import alg as A
import parse as P
import run as R

MAXDEG = 6


def mul(a, b):                                                 #@L 4
    return K.mul_(K.ONE, [(a, K.ONE), (b, K.ONE)])



def div(a, b):                                                 #@L 4
    return K.mul_(K.ONE, [(a, K.ONE), (b, K.MONE)])



def power(a, b):                                               #@L 4
    return K.mul_(K.ONE, [(a, b)])



def exponential(u):                                            #@L 3
    # Integer powers of |u| in an integrating factor can use u on either domain interval.
    t = K.N[u]
    terms = [(u, K.ONE)] if t[0] != K.ADD else [(K.ONE, t[1])]
    if t[0] == K.ADD:
        for j in range(2, len(t), 2):
            terms.append((t[j], t[j + 1]))
    ps = []
    for e, c in terms:
        w = K.N[e]
        if w[0] == K.MUL and len(w) == 4 and w[3] == K.ONE:
            c = mul(c, w[1])
            e = w[2]
            w = K.N[e]
        if w[0] == K.LN:
            base = w[1]
            ct = K.N[c]
            if K.N[base][0] == K.ABS and ct[0] == K.NUM and ct[2] == 0 and ct[3] == 1:
                base = K.N[base][1]
            ps.append((base, c))
        else:
            ps.append((K.E, mul(e, c)))
    return K.mul_(K.ONE, ps)



def coefficients(f, x):                                        #@L 4
    d = A.degree(f, x)
    if d < 0 or d > MAXDEG:
        return None
    cs = A.pco(f, x, max(1, d))
    if cs is None:
        return None
    out = []
    for j in range(d + 1):
        ts = []
        for u, k in cs[j]:
            ts.append(K.add_([u], k))
        out.append(K.add_(ts))
    return out



def polynomial(cs, x):                                         #@L 3
    out = K.ZERO
    for j in range(len(cs) - 1, -1, -1):
        out = K.add_([mul(out, x), cs[j]])
    return out



def g_desolve(args, ctx):                                       #@L 2
    # desolve(eq), (eq, y) or (eq, x, y); eq may be a list, and equations after the first are its
    # conditions, also as arguments. The function: the last name, else the primed one. The
    # variable: the one named, or the v of y'(v) (dy/dv is read as that), or t when the line has
    # a t and no x, or x.
    names = []
    conds = []
    for a in args[1:]:
        if K.N[a][0] == K.EQ:
            conds.append(a)
        else:
            names.append(a)
    data = K.N[args[0]]
    eq = args[0]
    if data[0] == K.LST and len(data) > 1:
        eq = data[1]
        conds = list(data[2:]) + conds
    y = names[-1] if names else K.sym('y')
    x = names[0] if len(names) > 1 else None
    calls = []
    for e in A.postorder(eq):
        z = K.N[e]
        if z[0] == K.SYM and z[1][1:2] == "'" and not names:
            y = K.sym(z[1][0])
        elif z[0] == K.CALL and len(z) == 3:
            calls.insert(0 if K.N[z[1]][1][1:] else len(calls), e)
    old = []
    new = []
    for e in calls:                     # y'(s) names the variable, y(s) only if it is x or t
        z = K.N[e]
        if K.N[y][0] == K.SYM and K.N[z[1]][1].rstrip("'") == K.N[y][1]:
            if x is None and (z[1] != y or K.N[z[2]][1:] in (('x',), ('t',))):
                x = z[2]
            if x != z[2]:
                raise K.CasError('Write y*(a), not y(a)')
            old.append(e)
            new.append(z[1])
    if x is None:
        x = K.sym('x')
        z = K.mk(tuple([K.LST, eq] + conds))
        if y == x or K.free_of(z, x) and not K.free_of(z, K.sym('t')):
            x = K.sym('t')
    if K.N[x][0] != K.SYM or K.N[y][0] != K.SYM or x == y:
        raise K.CasError('Expected independent and dependent variables')
    if old:
        eq = A.subst(eq, tuple(old), tuple(new))
    if len(conds) > 6:
        raise K.CasError('Too many initial conditions')
    t = K.N[eq]
    f = K.add_([t[1], K.neg_(t[2])]) if t[0] == K.EQ else eq
    NO = R.need('norm')
    f = NO.normal(f, 1)
    yp, ypp = K.sym(K.N[y][1] + "'"), K.sym(K.N[y][1] + "''")
    c1, c2 = K.sym('C1'), K.sym('C2')
    out = None
    constants = (c1,)
    higher = False
    par = []                            # the parameters of the equation
    for e in A.postorder(f):
        z = K.N[e]
        if z[0] != K.SYM:
            continue
        if z[1].rstrip("'") == K.N[y][1] and len(z[1]) > len(K.N[y][1]) + 2:
            higher = True
            break
        if e not in (x, y, yp):
            par.append(e)
    if higher:
        pass                            # third order or more: formal
    elif not K.free_of(f, ypp):
        out = yield R.MODS['odec'].g_second(f, x, y, yp, ypp, c1, c2)
        constants = (c1, c2)
    elif not K.free_of(f, yp):
        out = yield R.MODS['odeb'].g_first(f, x, y, yp, c1)
        lead = A.linear(f, yp)
        if out is not None and lead is not None and not K.free_of(lead[0], y):
            out = list(out)
            for root in R.MODS['odeb'].equilibria(NO.normal(lead[0]), y):
                check = NO.normal(A.subst(f, (y, yp), (root, K.ZERO)))
                extra = K.rel_(K.EQ, y, root)
                if check == K.ZERO and extra not in out:
                    out.append(extra)
    slope = None
    if conds and out is not None and len(constants) == 1:
        R.need('ode2')
        slope, b = yield R.MODS['ode2c'].g_at(conds[0], eq, f, x, y, yp)
        if slope == K.ZERO:             # a start on an equilibrium: sin(y) at pi, sqrt(1-y^2) at 1
            b = K.rel_(K.EQ, y, b)
            if b not in out:
                out = tuple(out) + (b,)
        elif slope == K.I:
            out = ()
    more = par and len(conds) > len(constants)
    par = par[0] if more and len(par) == 1 and len(constants) == 1 else None
    results = []
    for sol in tuple(out or ()):
        O2 = R.need('ode2')
        v = yield O2.g_solution(sol, tuple(conds), x, y, constants, f, yp, ypp, par)
        if v is None:
            out = None
            if par is None:
                break
            continue                    # an equilibrium may still meet both conditions
        if par is not None and len(v) == 1:
            out = results = list(v)     # an equilibrium, for every value of the parameter
            break
        for e in v:
            for t in results:
                t = K.N[t]
                try:                    # the equilibrium that C1 = 0 already gives
                    if t[1] == y == K.N[e][1] and NO.normal(A.subst(t[2], c1, K.ZERO)) == K.N[e][2]:
                        e = results[0]
                        break
                except K.CasSoft:
                    pass
            if e not in results:
                results.append(e)
    if out is None or not results and (more and par is None or
                                       len(conds) == 1 and slope == K.ONE):
        out = K.mk(tuple([K.CALL, K.sym('desolve')] + list(args)))
    elif len(results) == 1:
        out = results[0]
    else:
        if not results:
            R.FLAGS |= R.F_SOLN
        out = K.mk(tuple([K.LST] + results))
    if ctx[P.X_APPROX]:                 # decimals, but 1/(1+9*e^(-1.2*x)) keeps its integers
        ctx[P.X_APPROX] = 0
        if K.N[out][0] == K.EQ and A.degree(K.N[out][2], x) > 0:
            out = NO.normal(out, 1)     # not -0.1*(49*x^2-30*x)
        out = P.approx(out)
        old = []
        new = []
        for e in A.postorder(out):
            z = K.N[e]
            if z[0] == K.FLT and not z[2] and z[1] == int(z[1]):
                old.append(e)
                new.append(K.num(int(z[1])))
        if old:
            out = A.subst(out, tuple(old), tuple(new))
    elif par is not None and len(results) == 2 and R.CTX and R.CTX[-1][:2] == ('F', 'desolve'):
        v = R.MODS['ode2c'].single(K.N[results[1]][2])
        out = K.mk((K.LST, results[0], R.MODS['ode2c'].onelog(results[1], v)))
    yield out
