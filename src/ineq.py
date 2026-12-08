#@L 2
# Inequalities in one variable (docs/DESIGN.md 11.2): solve(a<b,x), also <=, >, >=, != and the
# chain a<b<c. Every requirement is a pair (u, k) on an expression u: k 2 says u > 0, 3 u >= 0,
# 1 u != 0 and 0 nothing (the argument of an abs, whose sign matters). The requirements are the
# domain (radicands, logarithms, denominators) and the inequality itself. The solver's roots of
# every u cut the line; a requirement then holds on a whole piece or nowhere on it, so one
# sample decides (three are tried, and must agree). Nothing is guessed: a root list that is not
# proved complete, an order or a sign that cannot be decided, a parameter, a periodic or a step
# function is Cannot solve. A pack of its own: only an inequality loads it.
import math

import node as K
import alg as A
import run as R


def g_at(cs, x, xs, i, k):                                      #@L 2
    # the signs of the u of cs (a list) at one x, or () as soon as a requirement fails there. x
    # is the i-th of the points xs (k < 0), or a simple rational in the piece before it, from
    # left to right for k = 0, 1, 2. The exact distances of the rational to both neighbours
    # prove that it lies between them, and so that xs is in order.
    SE = R.MODS['solvee']
    m0 = K.NN
    n = len(xs)
    if k < 0:
        v = xs[i]
    else:
        b = SE.nv(xs[i]) if i < n else None
        a = SE.nv(xs[i - 1]) if i else (-4.0 if b is None else b - 8.0 - abs(b))
        if b is None:
            b = a + 8.0 + abs(a)
        g = (b - a) / 8                                                 #@float-ok
        a += (2 * k + 1) * g
        d = 1
        while d < 1 << 99 and math.ceil(a * d) > (a + g) * d:
            d *= 2
        v = K.num(int(math.ceil(a * d)), 0, d)
        if i and SE.nv(K.add_([v, K.neg_(xs[i - 1])]), 1) != 1 or \
                i < n and SE.nv(K.add_([xs[i], K.neg_(v)]), 1) != 1:
            raise K.CasSoft(R.MODS['solve'].M_CANT)
    fl = K.N[v][0] == K.FLT
    g = k >= 0              # inside a piece 'likely 0' is not enough: e^x-1/10^400 underflows
    out = []
    for u, k in cs:
        e = A.subst(u, x, v)
        s = None
        if not fl and SE.nv(e) is None:     # sqrt(0) unfolded, a float just below 0
            try:
                e = R.MODS['norm'].normal(e)
            except K.CasError:
                pass
        if fl and R.MODS['solved'].nchk(u, (x,), (v,)):
            s = 0
        elif SE.nv(e) is not None:
            s = SE.nv(e, 1)
            if s is None and not fl and (yield R.MODS['normb'].g_iszero(e)) > g:
                s = 0                       # else too close to 0 for floats: undecided
        if s is None:
            raise K.CasSoft(R.MODS['solve'].M_CANT)
        if k and (not s and k < 3 or s < 0 and k > 1):
            out = ()
            break
        out.append(s)
    K.keep(m0, None)
    yield out


def g_cut(cs, i, x, xs, md):                                    #@L 2
    # the points xs and the roots of u = cs[i][0], ascending (a tuple). Where u holds an abs, it
    # is solved once per piece, with the abs resolved (abs(x) = x has no list of roots).
    SO = R.MODS['solve']
    SE = R.MODS['solvee']
    u = cs[i][0]
    if K.free_of(u, x) or cs.index(cs[i]) < i:
        yield xs
        return
    po = A.postorder(u)
    ab = 0
    for m in po:
        ab |= K.N[m][0] == K.ABS
    qs = []
    for p in xs:
        qs.append((SE.nv(p), p))
    seen = []
    for j in range(len(xs) + 1 if ab else 1):
        g = u
        if ab:
            s = yield g_at(cs[:i], x, xs, j, 1)
            if s is None:
                return
            if not s:
                continue
            new = {}
            for m in po:
                t = K.N[m]
                if t[0] == K.ABS:
                    g = new.get(t[1], t[1])
                    new[m] = K.neg_(g) if s[cs.index((t[1], 0))] < 0 else g
                elif t[0] >= K.COMP:
                    new[m] = A.rebuild(m, new)
            g = new[u]
        # a sum of logarithms is solved as their product, e^g-1 = 0 (the domain is known by now,
        # so more roots do no harm); a product without its factors b^u, which are never 0
        t = K.N[g]
        ws = [(K.E, t[1])] if t[0] == K.ADD else []
        for k in range(2, len(t) if K.ADD <= t[0] <= K.MUL else 0, 2):
            p = K.N[t[k]]
            if t[0] == K.MUL:
                if not K.free_of(t[k], x):
                    ws.append((t[k], t[k + 1]))
            elif p[0] == K.LN:
                ws.append((p[1], t[k + 1]))
            elif K.free_of(t[k], x):
                ws.append((K.E, K.mul_(t[k + 1], [(t[k], K.ONE)])))
            else:
                ws = None
                break
        if ws is not None and K.ADD <= t[0] <= K.MUL:
            g = K.add_([K.mul_(K.ONE, ws)] + ([K.MONE] if t[0] == K.ADD else []))
        if g in seen:
            continue
        seen.append(g)
        R.MODS['solved'].SEARCH[0] = 0
        rs = yield R.scoped(SO.g_roots(g, x, md))
        if rs is None or R.MODS['solved'].SEARCH[0] & 15:   # the list may lack a root
            raise K.CasSoft(SO.M_CANT)
        for r in (() if rs == K.TRUE else rs):
            v = SE.nv(r)
            if v is None:
                raise K.CasSoft(SO.M_CANT)
            qs.append((v, r))
    qs.sort()
    out = []
    for v, r in qs:
        if out and v - p <= 1e-9 * abs(v) + 1e-12:      # found twice, or too close to tell
            if r != out[-1] and K.FLT in (K.N[r][0], K.N[out[-1]][0]):
                raise K.CasSoft(SO.M_CANT)
            s = yield R.MODS['normb'].g_iszero(K.add_([r, K.neg_(out[-1])]))
            if s == 2:
                continue
            if s:                           # LIKELY
                raise K.CasSoft(SO.M_CANT)
        p = v
        out.append(r)
    if len(out) > SO.MAXROOTS:
        raise K.CasSoft(SO.M_MANY)
    yield tuple(out)


def g_ineq(e, x, md):                                           #@L 2
    # the solutions of the relation e: TRUE, the empty list, or intervals and points: x<2,
    # 1<=x<5 as (1<=x)<5, x=1; several in a call named ' or ' (parse.lex): x<2 or x>3
    cs = []
    i = yield R.MODS['range'].g_typed(x, md, cs)
    if i is None:
        return
    if e != K.TRUE:
        R.MODS['range'].reqs(e, x, cs)
    elif i & 4 or not cs:                   # x/x = 1, 5 < 7
        yield e
        return
    xs = ()
    for i in range(len(cs)):
        xs = yield R.scoped(g_cut(cs, i, x, xs, md))
        if xs is None:
            return
    n = len(xs)
    fl = []                                 # piece, point, piece, ...: 1 where e holds
    for i in range(n + 1):
        for k in (0, 1, 2, -1) if i < n else (0, 1, 2):
            v = yield g_at(cs, x, xs, i, k)
            if v is None:
                return
            v = 1 if v else 0
            if k < 1:
                fl.append(v)
            elif v != fl[-1]:
                raise K.CasSoft(R.MODS['solve'].M_CANT)
    out = []
    i = 0
    while i <= 2 * n:
        j = i
        while j <= 2 * n and fl[j]:
            j += 1
        if j > i:                           # e holds on fl[i:j]
            k = j - 1
            if i == k and i & 1:
                r = K.rel_(K.EQ, x, xs[i >> 1])
            elif k - i == 2 * n:
                r = K.TRUE
            else:
                r = x
                if i:
                    r = K.mk((K.LE if i & 1 else K.LT, xs[(i - 1) >> 1], x))
                if k < 2 * n:
                    r = K.mk((K.LE if k & 1 else K.LT, r, xs[k >> 1]))
            out.append(r)
        i = j + 1
    yield out[0] if len(out) == 1 else K.mk(tuple([K.CALL, K.sym(' or ')] + out) if out else
                                            (K.LST,))
