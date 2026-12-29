#@L 2
# Definite/improper integration: singularity splitting, exact primitives and tanh-sinh.
import node as K
import alg as A
import run as R

MAXEVAL = 400
MAXLEVEL = 6
MAXPOINTS = 16
QTOL = 2e-8
CHECKTOL = 1e-6
M_ARG = 'Invalid argument'


def g_endpoint(F, x, point, side):                             #@L 2
    value = None
    if point != K.OO and not K.isninf(point):
        try:
            value = A.subst(F, x, point)
            if value == K.UNDEF:
                value = None
        except K.CasSoft:
            pass
    if value is None:
        limits = R.need('lim')
        t = K.N[F]
        if t[0] == K.ADD:
            terms = [t[1]]
            good = True
            for j in range(2, len(t), 2):
                v = yield limits.g_lim(t[j], x, point, side)
                if K.N[v][0] in (K.CALL, K.DNE):
                    good = False
                    break
                terms.append(K.mul_(t[j + 1], [(v, K.ONE)]))
            if good:
                value = K.add_(terms)
                if value == K.UNDEF:
                    value = None
        if value is None:
            value = yield limits.g_lim(F, x, point, side)
    if K.N[value][0] == K.CALL and K.N[K.N[value][1]][1] == 'limit':
        value = None
    yield value



def g_defint(args, primitive):                                 #@L 2
    # primitive: integ.g_prim's result, found before this pack loaded
    f, x, a, b = args
    if K.LST <= K.N[a][0] <= K.GE or K.LST <= K.N[b][0] <= K.GE:
        raise K.CasError(M_ARG)
    if K.N[f][0] == K.DIVG:
        yield f
        return
    if K.N[x][0] != K.SYM or not K.free_of(a, x) or not K.free_of(b, x):
        raise K.CasError(M_ARG)
    if a == b:
        yield K.ZERO
        return
    lo, hi = R.MODS['defb'].number(a), R.MODS['defb'].number(b)
    add = None                          # the part without a primitive, when it has a closed form
    direction = K.ONE
    if lo is not None and hi is not None and lo > hi:
        a, b, lo, hi, direction = b, a, hi, lo, K.MONE
    numeric = lo is not None and hi is not None and not (K.V[f] & ~K.V[x])
    if primitive is not None and primitive[1] != K.ZERO and (b == K.OO or K.isninf(a)):
        add = R.need('int2d').whole(primitive[1], x, a, b)
        R.drop(('int2d',))
        if add is not None and primitive[0] == K.ZERO:      # a theorem needs no cross-check
            yield K.mul_(direction, [(R.MODS['norm'].normal(add), K.ONE)])
            return
    points = ()
    steps = None
    kinks = ()                          # where the inside of an abs changes sign
    signs = primitive[2] if primitive is not None and len(primitive) > 2 else ()
    if numeric:
        points = yield R.MODS['defc'].g_points(f, x, lo, hi)
        if -float('inf') < lo and hi < float('inf'):
            steps = yield R.MODS['defd'].g_steps(f, x, lo, hi)
            kinks = (yield R.MODS['defd'].g_steps(f, x, lo, hi, True)) or ()
    exact = None
    zeros = ()
    if signs and primitive[1] == K.ZERO:
        zeros = yield R.MODS['defb'].g_zeros(signs, x, lo, hi, kinks)
    if zeros is not None and primitive is not None and (add is not None or primitive[1] == K.ZERO):
        F = primitive[0]
        if numeric:
            jumps = zeros
            for G in (yield R.MODS['defb'].g_variants(F, signs)):
                jumps += yield R.MODS['defc'].g_points(G, x, lo, hi)
            allpoints = []
            ordered = []
            for p in points + jumps:
                v = R.MODS['defb'].number(p)
                if lo < v < hi and p not in allpoints:
                    allpoints.append(p)
                    ordered.append((v, p))
            ordered.sort()
            edges = [a]
            for v, p in ordered:
                edges.append(p)
            edges.append(b)
        else:
            edges = [a, b]
        total = [add or K.ZERO]
        good = True
        for j in range(len(edges) - 1):
            if signs:
                F = yield R.MODS['defb'].g_branch(primitive[0], signs, x, edges[j], edges[j + 1])
            left = yield g_endpoint(F, x, edges[j], 1)
            right = yield g_endpoint(F, x, edges[j + 1], -1)
            for value, endpoint in ((left, edges[j]), (right, edges[j + 1])):
                if value is None:
                    good = False
                elif value == K.OO or K.isninf(value) or K.N[value][0] == K.DNE:
                    reason = K.ZERO if endpoint == K.OO or K.isninf(endpoint) else K.ONE
                    yield K.mk((K.DIVG, reason))
                    return
            if left is not None and right is not None:
                total.append(K.add_([right, K.neg_(left)]))
        if good:
            exact = R.MODS['norm'].normal(K.add_(total))
    estimate = None
    if (exact is None or K.N[exact][0] == K.FLT) and primitive is not None and (
            b == K.OO or K.isninf(a)):              # no limit, or a numeric one
        add = R.need('int2d').whole(R.MODS['norm'].normal(f, 1), x, a, b)
        R.drop(('int2d',))
        if add is not None:
            exact = R.MODS['norm'].normal(add)
            numeric = False
    if numeric:
        if exact is None:
            poles = points
            if points:                  # a peak of a smooth f cannot diverge: no limits pack
                poles = yield R.MODS['defc'].g_points(f, x, lo, hi, False)
            if poles or lo == -float('inf') or hi == float('inf'):
                divergent = yield R.MODS['defc'].g_divergence(f, x, a, b, poles)
                if divergent is not None:
                    yield divergent
                    return
        edges = yield R.MODS['defd'].g_edges(a, b, lo, hi, points + (steps or ()) + kinks)
        values = []
        step = steps is not None
        floor = 128 if kinks else 64 if step else 32    # a linear piece between jumps converges at level 3
        good = step
        if not good:
            good = yield R.MODS['defc'].g_safe(f, x, lo, hi)
        for j in range(len(edges) - 1) if good else ():
            value = yield R.MODS['defb'].g_quad(f, x, edges[j], edges[j + 1], max(floor, MAXEVAL // (len(edges) - 1)), step)
            if value is None:
                values = []
                break
            values.append(value)
        if values:
            estimate = K.add_(values)
            if step:                    # the bisected jumps leave noise far below QTOL
                estimate = K.flt(round(R.MODS['defb'].number(estimate), 10))    #@float-ok
    if exact is not None:
        ev, qv = R.MODS['defb'].number(exact), R.MODS['defb'].number(estimate) if estimate is not None else None
        if ev is not None and qv is not None and abs(ev - qv) > CHECKTOL * (1 + abs(qv)):
            exact = estimate
            R.FLAGS |= R.F_APPROX
        result = exact
    else:
        result = estimate
        if result is None:
            result = yield R.MODS['defb'].g_double(f, x, a, b)
        if result is not None:
            R.FLAGS |= R.F_APPROX
    if result is None:
        if numeric:
            yield R.MODS['defd'].g_broken(f, x, points)
        result = K.mk((K.CALL, K.sym('integrate'), f, x, a, b))
    yield K.mul_(direction, [(result, K.ONE)])
