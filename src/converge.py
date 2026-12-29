#@L 2
# Classroom commands with their working: converge(term,[k]), the convergence of a series or the
# interval of a power series, and euler(f,x0,y0,h,n), Euler's method. Part of the grad family, so
# that they need no pack of their own (docs/notes/T3.md). Function names are ones other modules
# use already (docs/notes/STEPS.md, "The name pool").
#
# A term is judged by its growth k^(a*k) * l^k * k^p * ln(k)^q * c, found bottom up. Terms built
# from powers, exp, ln and factorials (no oscillation) are monotone from some k on, so
# comparison with the growth, and the alternating series test, are proofs.
import node as K
import alg as A
import parse as P
import run as R

M_CANT = 'Cannot decide'


def g_piece(f, k):                                              #@L 2
    """f without its signs: (g, r, bound). r: the base -r of an alternating factor, or 0; bound:
    factors sin(k) or cos(k) were replaced by 1, so abs(f) <= g."""
    EU = R.MODS['euler']
    t = K.N[f]
    ps = []
    r = bound = 0
    q = K.ONE                                   # the constant powers as one: 4^k/8^k is (1/2)^k
    for j in range(2, len(t), 2) if t[0] == K.MUL else (0,):
        b, e = (t[j], t[j + 1]) if j else (f, K.ONE)
        u = K.N[b]
        w = A.linear(e, k)
        if K.free_of(b, k) and not K.free_of(e, k) and A.nabs(A.nev(b)) != A.nev(b):
            if w is None or K.N[w[0]][0] != K.NUM or K.N[w[0]][3] != 1 or K.N[w[1]][0] != K.NUM or K.N[w[1]][3] != 1:
                raise K.CasError(M_CANT)
            b = K.neg_(b)
            if K.N[w[0]][1] & 1:
                r = 1 - r
        if b != K.E and K.free_of(b, k) and w is not None and w[0] != K.ZERO:
            q = EU.mul(q, K.mul_(K.ONE, [(b, w[0])]))
            b, e = K.mul_(K.ONE, [(b, w[1])]), K.ONE
        elif (u[0] == K.SIN or u[0] == K.COS) and not K.free_of(b, k):
            w = A.linear(u[1], k)
            if u[0] == K.COS and w is not None and w[1] == K.ZERO and e == K.ONE and w[0] == K.PI:
                r = 1 - r                       # cos(pi*k) = (-1)^k
                continue
            s = yield EU.g_growth(u[1], k)
            if s is None or EU.signval(s) > 0:
                if K.N[e][0] != K.NUM or K.N[e][1] < 0:
                    raise K.CasError(M_CANT)
                bound = 1
                continue
        ps.append((b, e))
    ps.append((R.MODS['norm'].normal(q), k))
    if ps[-1][0] == K.ONE:
        ps.pop()
    yield K.mul_(t[1] if t[0] == K.MUL else K.ONE, ps), r, bound


def g_one(f, k, out):                                           #@L 2
    """2: the sum of f over k converges absolutely, 1: conditionally, 0: diverges. Its working
    goes to out."""
    EU = R.MODS['euler']
    g, alt, bound = yield g_piece(f, k)
    r = yield EU.g_growth(g, k)
    if r is None:
        raise K.CasError(M_CANT)
    if alt or bound:
        EU.add(out, 'Compare: sin, cos at most 1' if bound else 'Without the signs', K.UNDEF, g)
    s = EU.signval(r)
    l = 0 if r[0] == K.ZERO else EU.val(r[0])
    fast = l or abs(A.nev(r[1]) - 1) > 1e-12
    t = K.N[g]
    ps = t[2:] if t[0] == K.MUL else (g, K.ONE)
    geo = fast
    for j in range(0, len(ps), 2):
        if not K.free_of(ps[j], k) or A.linear(ps[j + 1], k) is None:
            geo = False
    if bound and (s > -1 or not fast and not EU.val(r[2]) < -1):
        raise K.CasError(M_CANT)
    if not fast and s > -1:
        c = K.OO if s else r[4]
        EU.add(out, 'The terms do not go to 0', EU.call('limit', (g, k, K.OO)) if c else K.UNDEF, c or g)
        yield 0
        return
    if fast:
        c = K.ZERO if l < 0 else K.OO if l else R.MODS['norm'].normal(r[1])
        e = ': converges' if s < 0 else ': diverges'
        if geo:
            EU.add(out, 'Geometric series' + e, K.sym('r'), K.neg_(c) if alt else c)
        else:
            EU.add(out, 'Ratio test' + e, EU.ratio(k), c)
        yield 2 if s < 0 else 0
        return
    p = EU.val(r[2])
    s = p < -1 or p == -1 and EU.val(r[3]) < -1
    e = ': converges' if s else ': diverges'
    if g == K.mul_(t[1] if t[0] == K.MUL else K.ONE, [(k, r[2])]):
        EU.add(out, 'p-series' + e, K.sym('p'), K.neg_(r[2]))
    else:
        EU.add(out, ('Integral test' if p == -1 and r[3] != K.ZERO else 'Limit comparison') + e, K.UNDEF,
            K.mul_(K.ONE, [(k, r[2]), (K.fn_(K.LN, k), r[3])]))
    if s:
        yield 2
    elif alt:
        EU.add(out, 'Alternating series test', EU.call('limit', (g, k, K.OO)), K.ZERO)
        yield 1
    else:
        yield 0


def g_sum(args, ctx, out=None):                                 #@L 2
    """converge(f,[k]). Numbers and k alone: a message. With one more symbol x, in factors
    (a*x+b)^(m*k+n): the interval of convergence, its end points tested."""
    R.need('norm')
    R.need('lim')
    NO = R.MODS['norm']
    EU = R.MODS['euler']
    out = [] if out is None else out
    f = args[0]
    xs = []
    for n in A.postorder(f):
        if K.N[n][0] == K.SYM:
            xs.append(n)
    if len(args) > 1:
        k = args[1]
    else:
        k = xs[0] if len(xs) == 1 else 0
        for n in xs if not k else ():
            if K.N[n][1] == 'k' or K.N[n][1] == 'n' and not k:
                k = n
    if not k or K.N[k][0] != K.SYM or K.LST <= K.N[f][0] <= K.GE:
        raise K.CasError('Expected converge(term,k)')
    if k in xs:
        xs.remove(k)
    ctx[P.X_MV] = xs[0] if xs else k
    if not xs:
        v = yield g_one(f, k, out)
        yield K.mk((K.DIVG, K.sym(('Diverges', 'Converges conditionally', 'Converges absolutely')[v])))
        return
    x = xs[0]
    t = K.N[f]
    ps = []
    x0 = None
    m = K.ZERO
    for j in range(2, len(t), 2) if t[0] == K.MUL else (0,):
        b, e = (t[j], t[j + 1]) if j else (f, K.ONE)
        if K.free_of(b, x) and K.free_of(e, x):
            ps.append((b, e))
        elif not (K.free_of(b, k) and K.free_of(e, k)):
            u = A.linear(b, x)
            w = A.linear(e, k)
            if len(xs) > 1 or u is None or w is None or K.V[u[0]] | K.V[u[1]] or K.N[w[0]][0] != K.NUM or EU.val(w[0]) <= 0:
                raise K.CasError(M_CANT)
            c = NO.normal(K.mul_(K.MONE, [(u[1], K.ONE), (u[0], K.MONE)]))
            if x0 is not None and c != x0:
                raise K.CasError(M_CANT)
            x0 = c
            m = K.add_([m, w[0]])
            ps.append((K.fn_(K.ABS, u[0]), EU.mul(w[0], k)))
    if x0 is None:
        raise K.CasError(M_CANT)
    g, alt, bound = yield g_piece(K.mul_(K.ONE, ps), k)
    r = yield EU.g_growth(g, k)
    if r is None or bound:
        raise K.CasError(M_CANT)
    l = EU.val(r[0])
    c = K.ZERO if l < 0 else K.OO if l else NO.normal(r[1])
    d = K.add_([x, K.neg_(x0)])
    EU.add(out, 'Ratio test', EU.ratio(k), c if l else K.mul_(K.ONE, [(c, K.ONE), (K.fn_(K.ABS, d), m)]))
    if l > 0:
        yield K.mk((K.EQ, x, x0))
        return
    if l:
        yield K.mk((K.DIVG, K.sym('Converges for every ' + K.N[x][1])))
        return
    c = NO.normal(K.mul_(K.ONE, [(c, K.mul_(K.MONE, [(m, K.MONE)]))]))
    EU.add(out, 'Below 1: the radius', K.sym('R'), c)
    ends = []
    for e in (K.neg_(c), c):
        e = NO.normal(K.add_([x0, e]))
        EU.add(out, 'End point', x, e)
        v = yield g_one(A.subst(f, x, e), k, out)
        EU.add(out, 'Converges there' if v else 'Diverges there', x, e)
        ends += [e, K.LE if v else K.LT]
    yield K.mk((ends[3], K.mk((ends[1], ends[0], x)), ends[2]))
