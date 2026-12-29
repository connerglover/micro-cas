#@L 2
# The working of a definite integral over abs(u) (docs/notes/STEPS.md), loaded by sint only for one.
# A pack of its own: finding the zeros loads the solver beside it.
import node as K
import alg as A
import run as R


def g_pieces(args, out):                                        #@L 2
    """An integral over abs(u), area(f,g,x,a,b) above all: cut where a u changes sign, the abs
    gone from each piece, and the value of each. False: no abs, or a zero that is no exact one."""
    SI = R.MODS['sint']
    f, x, a, b = args
    ab = []
    for n in A.postorder(f):
        if K.N[n][0] == K.ABS and not K.free_of(n, x):
            ab.append(n)
    ab.reverse()                                # the outer ones first: abs(abs(x)-1)
    if not ab or K.V[f] != K.V[x] or K.V[a] | K.V[b]:
        yield False
        return
    lo, hi = A.nev(a), A.nev(b)
    if lo > hi:
        yield False
        return
    R.drop(('int',))                            # never beside def: memory
    R.need('def')
    qs = [(lo, a), (hi, b)]
    for n in ab:
        for p in (yield R.MODS['defc'].g_points(K.fn_(K.LN, K.N[n][1]), x, lo, hi, False)):
            v = A.nev(p)
            if lo < v < hi and (v, p) not in qs:
                qs.append((v, p))
    R.drop(('def',))
    qs.sort()
    new = []
    for j in range(len(qs) - 1):
        g = f
        v = (qs[j][0] + qs[j + 1][0]) * 0.5
        for n in ab:
            u = K.N[n][1]
            g = A.subst(g, n, u if A.nrun(A.nprog(u, (x,)), (v,)) > 0 else K.neg_(u))
        new.append(SI.call('integrate', (g, x, qs[j][1], qs[j + 1][1])))
    SI.add(out, 'Split where the sign changes', SI.call('integrate', args), K.add_(new))
    NO, NB = R.MODS['norm'], R.MODS['normb']
    R.need('int')
    for n in new:
        g, x, a, b = K.N[n][2:]
        r = yield R.scoped(R.MODS['int'].g_int(g, x, 1))
        if r is None or r[1] != K.ZERO:
            raise K.CasError(R.M_NOSTEPS)
        r = K.add_([A.subst(r[0], x, b), K.neg_(A.subst(r[0], x, a))])
        SI.add(out, 'One piece', n, (yield R.scoped(NB.g_polish(NO.normal(r)))))
    SI.add(out, 'Add the pieces', SI.call('integrate', args), K.UNDEF)
    yield True
