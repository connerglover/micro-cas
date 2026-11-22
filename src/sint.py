#@L 2
# Step-by-step working of an integral (docs/notes/STEPS.md; sdiff.py describes the scheme).
# Builds a verified proof step by step, loading sintb (IBP/quadratics) and sintc (trig/radicals)
# on demand and dropping each pack immediately so peak RAM stays minimal on the TI-84 EVO.
import node as K
import alg as A
import parse as P
import run as R

WAYS = (('int2', 'g_tabular', 'Integration by parts'), ('int2', 'g_trig', 'Trig identities'),
        ('int2b', 'g_rational', 'Partial fractions'), ('int3', 'g_radical', 'Radical formula'),
        ('int3', 'g_parts', 'Integration by parts'))
MAXSTEPS = 28
MAXNODES = 560


def add(out, title, a, b):                                      #@L 4
    R.STEPS.append(title)
    out.append(a)
    out.append(b)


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
    for nm in ('u', 'w', 't', 's', 'p', 'q', 'r', 'z'):
        sym = K.sym(nm)
        if sym not in used and K.free_of(v, sym):
            return sym
    return K.sym('u')


def psub(out, work, used, v, x, w, u, du, q, F):                #@L 3
    used.append(w)
    add(out, 'Substitution', K.UNDEF, pair(w, u, call('diff', (w, x)), du))
    add(out, 'Rewrite the integral', call('integrate', (v, x)), call('integrate', (q, w)))
    work += ['B', F, v, x, 'I', q, w, 0]


def prw(out, work, title, a, b, x):                             #@L 3
    add(out, title, a, b)
    work += ['I', b, x, 0]


def is_basic(v, x):                                             #@L 3
    t = K.N[v]
    if v == x or t[0] == K.MUL and t[1] == K.ONE and len(t) == 4 and t[2] == x and K.free_of(t[3], x):
        return 2 if t[0] == K.MUL and t[3] == K.MONE else 1
    if t[0] in (K.SIN, K.COS, K.SEC, K.CSC, K.SINH, K.COSH, K.ABS, K.SIGN) and t[1] == x:
        return 2
    if t[0] == K.MUL and t[1] == K.ONE:
        if len(t) == 4:
            b, p = t[2], t[3]
            if K.free_of(b, x) and p == x or K.N[b][0] in (K.SEC, K.CSC) and K.N[b][1] == x and p == K.TWO or (
                    p == K.MONE and b == K.add_([pw(x, K.TWO), K.ONE])):
                return 2
            if K.N[p] == (K.NUM, -1, 0, 2) and b == K.add_([K.ONE, K.mul_(K.MONE, [(x, K.TWO)])]):
                return 3
        elif len(t) == 6 and t[3] == K.ONE and t[5] == K.ONE and K.N[t[2]][1] == x and K.N[t[4]][1] == x and (
                (K.N[t[2]][0], K.N[t[4]][0]) in ((K.SEC, K.TAN), (K.TAN, K.SEC), (K.CSC, K.COT), (K.COT, K.CSC))):
            return 2
    return 0


def fits(v, x):                                                 #@L 3
    t, m, nd = K.N[v], 1 if K.N[v][0] in (K.LN, K.ASIN, K.ACOS, K.ATAN) else 0, 0
    for j in range(2, len(t), 2) if t[0] == K.MUL else ():
        b0, w0 = K.N[t[j]][0], K.N[t[j + 1]]
        if b0 in (K.LN, K.ASIN, K.ACOS, K.ATAN, K.SEC, K.CSC, K.SIN, K.COS, K.SINH, K.COSH) or (
                t[j] == K.E) or (t[j] == x and t[j + 1] == K.ONE):
            m |= 1
        nd += 1 if w0[0] == K.NUM and not w0[2] and w0[3] == 1 and w0[1] < 0 else 0
    m |= 1 if nd == 1 else 0
    for n in A.postorder(v):
        z = K.N[n]
        if K.SIN <= z[0] <= K.TANH:
            return m | 2
        for j in range(2, len(z), 2) if z[0] == K.MUL else ():
            if K.N[z[j + 1]][0] == K.NUM and not K.N[z[j + 1]][2] and K.N[z[j + 1]][3] == 2:
                return m | 2
    return m


def done(out, title, lhs, ctx):                                 #@L 3
    if not title or not out:
        raise K.CasError('No steps for this one')
    add(out, title, lhs, K.UNDEF)
    ctx[P.X_APPROX] = 0
    return K.mk((K.LST,) + tuple(out))


def g_linsub(v, x, used, out, work):                            #@L 2
    w, best = fresh(v, used), None
    for n in A.postorder(v):
        if n != x and n != v and not K.free_of(n, x):
            ab = A.linear(n, x)
            if ab is not None and ab[0] != K.ZERO and (ab[0] != K.ONE or ab[1] != K.ZERO):
                q = A.subst(v, n, w)
                if K.free_of(q, x):
                    best = (n, ab[0], q)
    if best is not None:
        u, a, q = best
        q = R.MODS['norm'].normal(div(q, a))
        r = yield R.scoped(R.MODS['int'].g_int(q, w, 1))
        if r is not None and r[1] == K.ZERO:
            psub(out, work, used, v, x, w, u, a, q, A.subst(r[0], w, u))
            yield True
            return
    yield False


def g_walk(args, ctx):                                          #@L 2
    x = args[1] if len(args) > 1 else K.sym('x')
    if len(args) == 3 or K.N[x][0] != K.SYM:
        raise K.CasError('No steps for this one')
    ctx[P.X_MV] = x
    R.need('norm')
    IN = R.need('int')
    S, out, used, work = R.STEPS, [], [x], ['I', args[0], x, 0]
    while work and len(S) <= MAXSTEPS and K.NN < MAXNODES:
        q, x, f, tag = work.pop(), work.pop(), work.pop(), work.pop()
        if tag == 'B':
            add(out, 'Substitute back', call('integrate', (x, q)),
                (yield R.MODS['normb'].g_polish(f, q, True)))
            continue
        lhs = call('integrate', (f, x))
        c, v = A.split_const(f, x)
        t = K.N[v]
        if K.free_of(f, x):
            add(out, 'Integral of a constant', lhs, IN.scale(f, x))
            continue
        if c != K.ONE:
            add(out, 'Constant multiple', lhs, IN.scale(c, call('integrate', (v, x))))
            work += ['I', v, x, 0]
            continue
        if t[0] == K.ADD:
            ts, new = ([call('integrate', (t[1], x))] if t[1] != K.ZERO else []), ([t[1]] if t[1] != K.ZERO else [])
            for j in range(2, len(t), 2):
                ts.append(K.mul_(t[j + 1], [(call('integrate', (t[j], x)), K.ONE)]))
                new.append(t[j])
            add(out, 'Sum rule', lhs, K.add_(ts))
            while new:
                work += ['I', new.pop(), x, 0]
            continue
        bk = is_basic(v, x)
        if bk == 3:
            add(out, 'Known integral', lhs, K.fn_(K.ASIN, x))
            continue
        if bk:
            r = yield R.scoped(IN.g_table(v, x, 0))
            if r is not None:
                add(out, 'Power rule' if bk == 1 else 'Known integral', lhs,
                    (yield R.MODS['normb'].g_polish(r[0], x, True)))
                continue
        if len(S) <= MAXSTEPS - 6 and (yield g_linsub(v, x, used, out, work)):
            continue
        IN.USUB[0] = 0
        r = yield R.scoped(IN.g_usub(v, x, 0))
        u = IN.USUB[0]
        if r is not None and u:
            w, du = fresh(v, used), (yield R.MODS['diff'].g_deriv(u, x))
            q = A.subst(R.MODS['norm'].normal(div(v, du)), u, w)
            if K.free_of(v, w) and K.free_of(q, x):
                psub(out, work, used, v, x, w, u, du, q, r[0])
                continue
        fm, ok = fits(v, x), False
        if fm & 1:
            SB = R.need('sintb')
            ok = (yield SB.g_ibp(v, x, out, work)) or (yield SB.g_quad(v, x, used, out, work))
            SB = None
            R.drop(('sintb',))
        if not ok and fm & 2:
            SC = R.need('sintc')
            ok = (yield SC.g_trig(v, x, out, work)) or (yield SC.g_rad(v, x, used, out, work))
            SC = None
            R.drop(('sintc',))
        if ok:
            continue
        qn = R.MODS['norm'].normal(v)
        if not (R.MODS['normc'].kinds(qn) & 2 or K.V[qn] & ~K.V[x]):
            R.need('int2b')
            q = yield R.scoped(R.MODS['int2b'].g_partfrac((v, x), ctx))
            R.drop(('int2b', 'int2', 'fact'))
            if q != v and K.N[q][0] == K.ADD:
                prw(out, work, 'Partial fractions', v, q, x)
                continue
        try:
            q = R.MODS['norm'].normal(v, 1)
        except K.CasError:
            q = v
        if q != v and K.N[q][0] == K.ADD:
            add(out, 'Expand', lhs, call('integrate', (q, x)))
            work += ['I', q, x, 0]
            continue
        R.need('int3b')
        IN.USUB[0] = 0
        r = yield R.scoped(R.MODS['int3b'].g_substitutions(v, x, 0))
        if r is not None and r[1] == K.ZERO and (yield IN.g_check(r[0], r[1], v, x)):
            u, w = IN.USUB[0], fresh(v, used)
            q = (yield R.MODS['int3c'].g_subs(v, x, u[0], u[1], w)) if (
                type(u) is tuple and u[2] == v and K.free_of(v, w)) else None
            R.drop(('int3b',))
            if q is not None:
                psub(out, work, used, v, x, w, q[0], (yield R.MODS['diff'].g_deriv(q[0], x)), q[1], r[0])
            else:
                add(out, 'Substitution', lhs, (yield R.MODS['normb'].g_polish(r[0], x, True)))
            continue
        R.drop(('int3b',))
        r, title = (yield R.scoped(IN.g_table(v, x, 0))), 'Known integral'
        if r is None:
            for key, way, title in WAYS:
                mod = R.need(key)
                r = yield R.scoped(getattr(mod, way)(v, x, 0))          #@calls 2
                mod = None
                R.drop((key,))
                if r is not None and r[1] == K.ZERO and (yield IN.g_check(r[0], r[1], v, x)):
                    break
                r = None
        if r is None or r[1] != K.ZERO:
            raise K.CasError('No steps for this one')
        add(out, title, lhs, (yield R.MODS['normb'].g_polish(r[0], x, True)))
    yield done(out, 'Evaluate at the bounds' if len(args) == 4 else 'Answer',
               call('integrate', args), ctx)
