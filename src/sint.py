#@L 2
# Step-by-step working of an integral (docs/notes/STEPS.md; sdiff.py describes the scheme).
# Builds a verified proof step by step, loading sintb (IBP/quadratics) and sintc (trig/radicals)
# on demand and dropping each pack BEFORE any recursive g_int / strategy check so peak RAM stays
# minimal on the TI-84 EVO.
import node as K
import alg as A
import parse as P
import run as R

WAYS = (('int2', 'g_tabular', 'Integration by parts'), ('int2', 'g_trig', 'Trig identities'),
        ('int2b', 'g_rational', 'Partial fractions'), ('int3', 'g_radical', 'Radical formula'),
        ('int3', 'g_parts', 'Integration by parts'))
RECIP = ((K.SEC, (K.NUM, 2, 0, 1)), (K.CSC, (K.NUM, 2, 0, 1)), (K.SEC, (K.NUM, -1, 0, 1)), (K.CSC, (K.NUM, -1, 0, 1)),
         (K.COS, (K.NUM, -2, 0, 1)), (K.SIN, (K.NUM, -2, 0, 1)), (K.COS, (K.NUM, -1, 0, 1)), (K.SIN, (K.NUM, -1, 0, 1)))
MAXSTEPS = 28
MAXNODES = 560


def add(out, title, a, b):                                      #@L 4
    R.STEPS.append(title)
    out += [a, b]


def call(name, args):                                           #@L 4
    return K.mk((K.CALL, K.sym(name)) + tuple(args))


def mul(a, b):                                                  #@L 4
    return K.mul_(K.ONE, [(a, K.ONE), (b, K.ONE)])


def div(a, b):                                                  #@L 4
    return K.mul_(K.ONE, [(a, K.ONE), (b, K.MONE)])


def pw(a, b):                                                   #@L 4
    return K.mul_(K.ONE, [(a, b)])


def pair(a, b, c, d):                                           #@L 4
    return K.mk((K.LST, K.mk((K.EQ, a, b)), K.mk((K.EQ, c, d))))


def fresh(v, used):                                             #@L 4
    for nm in 'uwtspqrz':
        sym = K.sym(nm)
        if sym not in used and K.free_of(v, sym):
            return sym
    return K.sym('u')


def g_plus(cv, x):                                              #@L 2
    """(c, v), or (-c, -v) when c is negative and the rational function v is shown with a minus of
    its own: -(-(5*x-3)/(x^2-2*x-3)) is one fraction."""
    c, v = cv
    if K.negfirst(c) and K.V[v] == K.V[x] and not K.V[c] and not R.MODS['normc'].kinds(v) & 2 and (
            A.nev(A.subst(v, x, K.num(10 ** 6))) < 0):
        cv = K.neg_(c), K.neg_(v)
    yield cv


def psub(out, work, used, v, x, w, u, du, q, F):                #@L 3
    used.append(w)
    add(out, 'Substitution' if du else u[0], K.UNDEF if du else u[1],
        pair(w, u, call('diff', (w, x)), du) if du else u[2])
    add(out, 'Rewrite the integral', call('integrate', (v, x)), call('integrate', (q, w)))
    work += ['B', F, v, x, 'I', q, w, 0]


def prw(out, work, title, a, b, x):                             #@L 3
    add(out, title, a, b)
    work += ['I', b, x, 0]


def is_basic(v, x):                                             #@L 3
    t = K.N[v]
    if v == x or t[0] in (K.SIN, K.COS, K.SEC, K.CSC, K.SINH, K.COSH, K.ABS, K.SIGN) and t[1] == x:
        return 1 if v == x else 2
    if t[0] == K.MUL and t[1] == K.ONE:
        if len(t) == 4:
            b, p = t[2], t[3]
            return ((4 if p == K.MONE else 1) if b == x and K.free_of(p, x) else
                    2 if K.free_of(b, x) and p == x or K.SIN <= K.N[b][0] <= K.COT and K.N[b][1] == x and (
                        K.N[b][0], K.N[p]) in RECIP else
                    5 if p == K.MONE and b == K.add_([pw(x, K.TWO), K.ONE]) else
                    3 if K.N[p] == (K.NUM, -1, 0, 2) and b == K.add_([K.ONE, K.mul_(K.MONE, [(x, K.TWO)])]) else 0)
        if len(t) == 6 and t[3] == K.ONE and t[5] == K.ONE:
            a, b = K.N[t[2]], K.N[t[4]]
            if a[1] == x and b[1] == x and ((a[0], b[0]) if a[0] < b[0] else (b[0], a[0])) in ((K.TAN, K.SEC), (K.CSC, K.COT)):
                return 2
    return 0


def fits(v, x):                                                 #@L 3
    li = (K.LN, K.ASIN, K.ACOS, K.ATAN)
    t, m, nd = K.N[v], 1 if K.N[v][0] in li else 0, 0
    for j in range(2, len(t), 2) if t[0] == K.MUL else ():
        b0, w0 = K.N[t[j]][0], K.N[t[j + 1]]
        m |= 1 if b0 in li or (len(t) > 4 and (
            K.SIN <= b0 <= K.TANH or t[j] == K.E or t[j] == x and t[j + 1] == K.ONE)) else 0
        nd += 1 if w0[0] == K.NUM and not w0[2] and w0[3] == 1 and w0[1] < 0 else 0
    m |= 1 if nd == 1 else 0
    for n in A.postorder(v):
        z = K.N[n]
        if K.SIN <= z[0] <= K.TANH:
            return m | 2
        for j in range(2, len(z), 2) if z[0] == K.MUL else ():
            wz = K.N[z[j + 1]]
            if wz[0] == K.NUM and not wz[2] and wz[3] == 2:
                return m | 2
    return m


def g_linsub(v, x, used, out, work):                            #@L 2
    w, best, ok = fresh(v, used), None, False
    for n in A.postorder(v):
        ab = A.linear(n, x) if n != x and n != v and not K.free_of(n, x) else None
        if ab is not None and ab[0] != K.ZERO and (ab[0] != K.ONE or ab[1] != K.ZERO):
            q = A.subst(v, n, w)
            if K.free_of(q, x):
                best = (n, ab[0], q)
    if best is not None:
        q = R.MODS['norm'].normal(div(best[2], best[1]))
        r = yield R.scoped(R.MODS['int'].g_int(q, w, 1))
        if r is not None and r[1] == K.ZERO:
            psub(out, work, used, v, x, w, best[0], best[1], q, A.subst(r[0], w, best[0]))
            ok = True
    yield ok


def g_apply(act, v, x, used, out, work):                        #@L 2
    IN = R.MODS['int']
    if act[0] == 'hyp':
        r = yield R.scoped(IN.g_int(act[1], x, 1))
        if r is not None and r[1] == K.ZERO:
            prw(out, work, 'Write as exponentials', v, act[1], x)
        yield r is not None and r[1] == K.ZERO
        return
    rad, w, u, du, qw, ex = act[1:]
    r = (yield R.scoped(R.need('int3').g_radical(v, x, 0))) if rad else (yield R.scoped(IN.g_int(qw, w, 1)))
    if rad:
        R.drop(('int3',))
    if r is None or r[1] != K.ZERO:
        yield False
        return
    if du and ex:
        add(out, 'Complete the square', ex[0], ex[1])
    psub(out, work, used, v, x, w, u if du else ex, du, qw, r[0] if rad else A.subst(r[0], w, u))
    yield True


def g_walk(args, ctx):                                          #@L 2
    x = args[1] if len(args) > 1 else K.sym('x')
    if len(args) == 3 or K.N[x][0] != K.SYM:
        raise K.CasError(R.M_NOSTEPS)
    ctx[P.X_MV], IN, NO, M = x, R.need('int'), R.need('norm'), R.MODS
    NB, DF = M['normb'], M['diff']
    S, out, used, work = R.STEPS, [], [x], ['I', args[0], x, 0]
    if args[3:] and R.HIST[R.FORMINDEX][4] & 4: work = []       # F_APPROX: a numeric value (sintd.g_approx)
    while work and len(S) <= MAXSTEPS and K.NN < MAXNODES:
        q, x, f, tag = work.pop(), work.pop(), work.pop(), work.pop()
        if tag == 'B':
            add(out, 'Substitute back', call('integrate', (x, q)), (yield R.scoped(NB.g_polish(f, q, True))))
            continue
        lhs, (c, v) = call('integrate', (f, x)), (yield g_plus(A.split_const(f, x), x))
        t = K.N[v]
        if K.free_of(f, x):
            add(out, 'Integral of a constant', lhs, IN.scale(f, x))
            continue
        if c != K.ONE:
            add(out, 'Constant multiple', lhs, IN.scale(c, call('integrate', (v, x))))
            work += ['I', v, x, 0]
            continue
        if t[0] == K.ADD:
            ts, new = ([call('integrate', (t[1], x))], [t[1]]) if t[1] != K.ZERO else ([], [])
            for j in range(2, len(t), 2):
                c, q = yield g_plus((t[j + 1], t[j]), x)
                ts.append(K.mul_(c, [(call('integrate', (q, x)), K.ONE)]))
                new.append(q)
            add(out, 'Sum rule', lhs, K.add_(ts))
            while new:
                work += ['I', new.pop(), x, 0]
            continue
        bk = is_basic(v, x)
        if bk:
            r0 = (K.fn_(K.ASIN, x) if bk == 3 else K.fn_(K.LN, K.fn_(K.ABS, x)) if bk == 4 else
                  K.fn_(K.ATAN, x) if bk == 5 else ((yield R.scoped(IN.g_table(v, x, 0))) or (None,))[0])
            if r0 is not None:
                add(out, 'Power rule' if bk == 1 else 'Known integral', lhs,
                    r0 if bk > 2 else (yield R.scoped(NB.g_polish(r0, x, True))))
                continue
        if len(S) <= MAXSTEPS - 6 and (yield g_linsub(v, x, used, out, work)):
            continue
        IN.USUB[0] = 0
        r = yield R.scoped(IN.g_usub(v, x, 0))
        if r is not None and IN.USUB[0]:
            u, w = IN.USUB[0], fresh(v, used)
            du = yield R.scoped(DF.g_deriv(u, x))
            q = A.subst(NO.normal(div(v, du)), u, w)
            if K.free_of(v, w) and K.free_of(q, x):
                psub(out, work, used, v, x, w, u, du, q, r[0])
                continue
        fm, ok = fits(v, x), False
        if fm & 1:
            ok = (yield R.need('sintb').g_ibp(v, x, out, work)) or (yield M['sintb'].g_quad(v, x, used, out, work))
            R.drop(('sintb',))
        if not ok and fm & 2:
            ok = (yield R.need('sintc').g_trig(v, x, out, work)) or (yield M['sintc'].g_rad(v, x, used, out, work))
            R.drop(('sintc',))
            if type(ok) is tuple:
                ok = yield g_apply(ok, v, x, used, out, work)
        if ok:
            continue
        qn = NO.normal(v)
        if not (M['normc'].kinds(qn) & 2 or K.V[qn] & ~K.V[x]):
            q = yield R.scoped(R.need('int2b').g_partfrac((v, x), ctx))
            # the split, after its unknowns and their values (sintd, dropped with int2b)
            ok = q != v and K.N[q][0] == K.ADD and R.need('sintd').pfrac(v, q, x, out, work)
            R.drop(('int2b', 'int2', 'sintd'))      # g_decompose has dropped fact itself
            if ok:
                continue
        try:
            q = NO.normal(v, 1)
        except K.CasError:
            q = v
        if q != v and K.N[q][0] == K.ADD:
            add(out, 'Expand', lhs, call('integrate', (q, x)))
            work += ['I', q, x, 0]
            continue
        IN.USUB[0] = 0
        r = yield R.scoped(R.need('int3b').g_substitutions(v, x, 0))
        if r is not None and r[1] == K.ZERO and (yield IN.g_check(r[0], r[1], v, x)):
            u, w = IN.USUB[0], fresh(v, used)
            q = (yield M['int3c'].g_subs(v, x, u[0], u[1], w)) if (type(u) is tuple and u[2] == v and K.free_of(v, w)) else None
            R.drop(('int3b',))
            if q is not None:
                psub(out, work, used, v, x, w, q[0], (yield R.scoped(DF.g_deriv(q[0], x))), q[1], r[0])
            else:
                add(out, 'Substitution', lhs, (yield R.scoped(NB.g_polish(r[0], x, True))))
            continue
        R.drop(('int3b',))
        r, title = (yield R.scoped(IN.g_table(v, x, 0))), 'Known integral'
        if r is None:
            for key, way, title in WAYS:
                r = yield R.scoped(getattr(R.need(key), way)(v, x, 0))  #@calls 2
                R.drop((key,))
                if r is not None and r[1] == K.ZERO and (yield IN.g_check(r[0], r[1], v, x)):
                    break
                r = None
        if r is None or r[1] != K.ZERO:
            raise K.CasError(R.M_NOSTEPS)
        add(out, title, lhs, (yield R.scoped(NB.g_polish(r[0], x, True))))
    if not out and not args[3:]: raise K.CasError(R.M_NOSTEPS)
    if args[3:]: yield R.need('sintd').g_ftc(args, out)   # definite: F(b)-F(a), then the value
    else: add(out, 'Answer', call('integrate', args), K.UNDEF)
    ctx[P.X_APPROX] = 0
    yield K.mk((K.LST,) + tuple(out))
