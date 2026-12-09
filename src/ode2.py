#@L 2
# desolve: the initial conditions, and the solutions they leave (docs/notes/T3.md).
import node as K
import alg as A
import run as R

def g_conditions(sol, conds, x, y, constants):                  #@L 2
    NO = R.need('norm')
    DF = R.need('diff')
    t = K.N[sol]
    explicit = t[0] == K.EQ and t[1] == y
    value = t[2] if explicit else None
    rows = []
    checks = []
    nv = len(constants)
    width = nv + 1
    for cond in conds:
        order, at, rhs = R.MODS['ode2c'].condition(cond, x, y)
        try:
            if explicit:
                ev = value
                for j in range(order):
                    ev = yield DF.g_deriv(ev, x)
                ev = NO.normal(K.add_([A.subst(ev, x, at), K.neg_(rhs)]))
            elif order == 0:
                ev = A.subst(K.add_([t[1], K.neg_(t[2])]), x, at)
                if K.free_of(ev, y):        # x^3/y^3 = ... at x = 0 holds for every y
                    yield K.mk((K.LST,))
                    return
                ev = NO.normal(A.subst(ev, y, rhs))
            else:
                yield None
                return
        except K.CasSoft:
            yield K.mk((K.LST,))
            return
        checks.append(ev)
        et = K.N[ev]
        if et[0] == K.MUL:
            ps = []
            for j in range(2, len(et), 2):
                exponent = K.N[et[j + 1]]
                if exponent[0] != K.NUM or exponent[2] or exponent[1] >= 0:
                    ps.append((et[j], et[j + 1]))
            ev = K.mul_(et[1], ps)
        ev = NO.normal(ev, 1)
        for c in constants:
            lin = A.linear(ev, c)
            if lin is None:
                yield None
                return
            rows.append(lin[0])
            ev = lin[1]
        rows.append(K.neg_(ev))
    nr = len(conds)
    pivots = []
    row = 0
    for col in range(nv):
        at = row
        while at < nr and rows[at*width + col] == K.ZERO:
            at += 1
        if at == nr:
            continue
        for j in range(width):
            rows[row*width+j], rows[at*width+j] = rows[at*width+j], rows[row*width+j]
        pivot = rows[row*width + col]
        for j in range(width):
            rows[row*width+j] = NO.normal(R.MODS['ode'].div(rows[row*width+j], pivot))
        for i in range(nr):
            if i == row:
                continue
            coeff = rows[i*width+col]
            for j in range(width):
                rows[i*width+j] = NO.normal(K.add_([rows[i*width+j], K.neg_(R.MODS['ode'].mul(coeff, rows[row*width+j]))]))
        pivots.append(col)
        row += 1
    for i in range(nr):
        empty = True
        for j in range(nv):
            if rows[i*width+j] != K.ZERO:
                empty = False
                break
        if empty and rows[i*width+nv] != K.ZERO:
            yield K.mk((K.LST,))
            return
    values = list(constants)
    for i in range(len(pivots)):
        ts = [rows[i*width+nv]]
        for j in range(nv):
            if j not in pivots:
                ts.append(K.neg_(R.MODS['ode'].mul(rows[i*width+j], constants[j])))
        values[pivots[i]] = K.add_(ts)
    try:
        result = A.subst(sol, tuple(constants), tuple(values))
        for check in checks:
            delta = NO.normal(A.subst(check, tuple(constants), tuple(values)))
            ok = yield R.MODS['normb'].g_iszero(delta)
            if ok == A.NO:
                result = K.mk((K.LST,))
                break
    except K.CasSoft:
        result = K.mk((K.LST,))
    yield result


def g_solution(sol, conds, x, y, constants, f, yp, ypp, par):   #@L 2
    # The solutions that one general solution sol of f = 0 leaves: () when the conditions rule it
    # out, or None when it cannot be finished. par: None, or the parameter that the last condition
    # determines: its value, as par = ..., follows the solution.
    NO = R.need('norm')
    none = K.mk((K.LST,))
    rel = sol
    t = K.N[sol]
    implicit = t[1] != y
    if implicit and K.free_of(t[1], x):
        rel = yield R.MODS['ode2b'].g_tidy(sol, y, constants[0])
    v = rel
    at = None
    kv = None
    if conds:
        at = R.MODS['ode2c'].condition(conds[0], x, y)[1]
        if K.V[at]:
            at = None
        v = yield g_conditions(rel, conds if par is None else conds[:1], x, y, constants)
    if v == none:
        yield ()
        return
    if v is not None and par is not None:
        order, a, b = R.MODS['ode2c'].condition(conds[1], x, y)
        t = K.N[v]
        try:
            a = NO.normal(A.subst(t[2], x, a))
            b = A.subst(t[1], y, b)
        except K.CasSoft:
            yield ()
            return
        if order:
            yield None
            return
        if K.free_of(a, par):
            a = yield R.MODS['normb'].g_iszero(K.add_([a, K.neg_(b)]))
            if a == A.NO:
                yield ()
                return
        else:
            ks = yield R.MODS['ode2b'].g_invert(a, b, par, yp, 1)
            if ks is None:
                yield None
                return
            for a in ks:
                a = NO.normal(a, 1)
                try:
                    if not K.V[a] and type(A.nev(a)) is complex:
                        continue
                except K.CasSoft:
                    continue
                if kv is not None and kv != a:
                    yield None          # two values: not determined
                    return
                kv = a
            if kv is None:
                yield ()
                return
            f = A.subst(f, par, kv)
            v = yield R.MODS['ode2c'].g_rebase(v, par, kv)
            if not implicit:
                a = yield R.MODS['ode2c'].g_holds(K.N[v][2], conds, x, y)
                if not a:
                    yield None if a is None else ()
                    return
    out = []
    if v is not None and implicit:
        t = K.N[v]
        es = yield R.MODS['ode2b'].g_invert(t[1], t[2], y, yp, not conds)
        for e in es or ():
            ok = len(A.postorder(e)) < 23   # more nodes: the check could run out of room
            if ok:
                ok = yield R.MODS['ode2c'].g_holds(e, conds, x, y)
            if ok:
                e = K.rel_(K.EQ, y, e)
                ok = yield R.MODS['ode2c'].g_verify(e, f, x, y, yp, ypp, at)
                if ok and e not in out:
                    out.append(e)
                if ok is None and len(es) == 1:
                    yield ()            # asin(y) = x^2+pi/2 has no solution past its one point
                    return
            if not ok and not conds:
                out = []
                break
        if conds and len(out) != 1:
            out = []
        if not out:                     # not isolated: the relation as it was integrated
            v = sol if par is None else None
            if conds and v == sol:
                v = yield g_conditions(sol, conds, x, y, constants)
                if v == none:
                    yield ()
                    return
    if v is None:
        yield None
        return
    if not out:
        ok = yield R.MODS['ode2c'].g_verify(v, f, x, y, yp, ypp, at)
        if ok and implicit:
            v = yield R.MODS['normb'].g_simp(v, 0)
        if not ok:
            yield None
            return
        out.append(v)
    if kv is not None:
        out.append(K.rel_(K.EQ, par, kv))
    yield tuple(out)
