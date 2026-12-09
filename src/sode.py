#@L 2
# Step-by-step working of a first-order differential equation (docs/notes/STEPS.md; sdiff.py
# describes the scheme): separation of variables, else an integrating factor. The walk decides
# from the equation alone and works out every line itself; the last step is the entry's answer,
# explicit or not. C is the constant of the working, C1 that of a general answer.
import node as K
import alg as A
import parse as P
import run as R


def add(out, title, a, b):                                      #@L 4
    R.STEPS.append(title)
    out += [a, b]


def stop():                                                     #@L 4
    raise K.CasError(R.M_NOSTEPS)


def call(name, args):                                           #@L 4
    return K.mk((K.CALL, K.sym(name)) + args)


def mul(a, b, n=K.ONE):                                         #@L 4
    return K.mul_(K.ONE, [(a, K.ONE), (b, n)])


def sub(a, b):                                                  #@L 4
    return K.add_([a, K.neg_(b)])


def times(e, k):                                                #@L 3
    # e*k, term by term when e is a sum
    t = K.N[e]
    if t[0] != K.ADD:
        return mul(e, k)
    ts = [mul(t[1], k)]
    for j in range(2, len(t), 2):
        ts.append(mul(mul(t[j + 1], t[j]), k))
    return K.add_(ts)


def expo(u, keep):                                              #@L 3
    """e^u, with c*ln(v) in the exponent as v^c. Without keep an integer power of abs(v) is
    written with v: right up to a constant factor wherever v keeps its sign."""
    t = K.N[u]
    ts = [u, K.ONE] if t[0] != K.ADD else (K.ONE,) + t[1:]
    ps = []
    for j in range(0, len(ts), 2):
        e, c = ts[j], ts[j + 1]
        w = K.N[e]
        z = c
        if w[0] == K.MUL and len(w) == 4 and w[3] == K.ONE:
            z = mul(c, w[1])
            w = K.N[w[2]]
        if w[0] == K.LN:
            v = w[1]
            n = K.N[z]
            if K.N[v][0] == K.ABS and not keep and n[0] == K.NUM and not n[2] and n[3] == 1:
                v = K.N[v][1]
            ps.append((v, z))
        else:
            ps.append((K.E, mul(e, c)))
    return K.mul_(K.ONE, ps)


# A few lines are written as by hand where the canonical form differs (600-y, not -(y-600);
# ln(400), not 2*ln(20); 2*0+C): a symbol whose name is that text takes the part's place.
def rat(b):                                                     #@L 5
    # the text of a real rational number, or None
    t = K.N[b]
    return None if t[0] != K.NUM or t[2] else str(t[1]) + ('/' + str(t[3]) if t[3] != 1 else '')


def typed(b):                                                   #@L 4
    s = rat(b)
    return K.sym('(' + s + ')' if '-' in s or '/' in s else s) if s else b


def show(p, y, v, par):                                         #@L 4
    """The sum p=a*y+b of numbers with the symbol v for y (par: in parentheses), else 0."""
    ab = A.linear(p, y)
    a, b = ab or (K.ZERO, K.ZERO)
    s, d = rat(a), rat(b)
    if not s or not d or a == K.ZERO or b == K.ZERO or K.N[v][0] != K.SYM:
        return 0
    n = s[0] == '-'
    t = s[n:].split('/')
    s = ('' if t[0] == '1' else t[0] + '*') + K.N[v][1] + ('/' + t[1] if t[1:] else '')
    s = ('-' if n else '') + s + ('' if d[0] == '-' else '+') + d if not n or d[0] == '-' else d + '-' + s
    return K.sym('(' + s + ')' if par else s)


def ln(v):                                                      #@L 4
    # ln(v), or ln(abs(v)) for an unknown sign
    s = rat(v)
    return (K.ZERO if v == K.ONE else K.sym('ln(' + s + ')') if s and s[0] != '-' else
            K.fn_(K.LN, v if K.csign(v) > 0 else K.fn_(K.ABS, v)))


def left(k, u):                                                 #@L 3
    return mul(k, K.fn_(K.LN, K.fn_(K.ABS, u)))


def g_sign(e):                                                  #@L 2
    # 1 or -1; 0: a value with a letter in it
    v = 0 if K.V[e] else A.nev(e)
    if type(v) is complex:
        stop()
    yield (v > 0) - (v < 0)


def whole(h, y):                                                #@L 3
    """(c, h', factored) with h=c*h': a polynomial of degree 1 or 2 with rational numbers gets
    whole ones, and with two rational roots it becomes two factors."""
    q = A.quadratic(h, y)
    m, d = 0, 1
    for c in q or ():
        t = K.N[c]
        if t[0] != K.NUM or t[2]:
            return K.ONE, h, False
        d *= t[3]
    for c in q or ():
        a, b = m, abs(K.N[c][1] * (d // K.N[c][3]))
        while b:
            a, b = b, a % b
        m = a
    if not m:
        return K.ONE, h, False
    a, b, c = q
    if a != K.ZERO:
        r = K.mul_(K.ONE, [(sub(mul(b, b), mul(K.num(4), mul(a, c))), K.HALF)])
        t = K.N[r]
        if t[0] == K.NUM and not t[2] and t[1]:
            ps = []
            for s in (r, K.neg_(r)):
                t = K.N[mul(sub(s, b), mul(K.TWO, q[0]), K.MONE)]
                ps.append(sub(mul(K.num(t[3]), y), K.num(t[1])))
                a = mul(a, K.num(1, 0, t[3]))
            return a, mul(ps[0], ps[1]), True
    return K.num(m, 0, d), K.add_([h], K.num(d, 0, m)), False


def g_split(g, x, y):                                           #@L 2
    """g as (c, h, factored): c free of y, h free of x; 0 when g does not separate. A
    product stays as it was typed."""
    NO = R.MODS['norm']
    c, h = A.split_const(g, y)
    lone = K.N[h][0] == K.ADD
    free = K.free_of(h, x)
    for v in (K.ZERO, K.ONE, K.TWO) if not free or lone and K.V[h] & ~K.V[y] else ():
        try:
            k = NO.normal(A.subst(h, y, v))
            r = h if k == K.ZERO else NO.normal(mul(h, k, K.MONE))
        except K.CasSoft:
            continue
        if K.free_of(r, x) and (not free or not K.V[r] & ~K.V[y]) and r != h:
            a, r, v = whole(r, y)               # x*y+x: x*(y+1); 600*k-k*y: k*(600-y)
            yield NO.normal(mul(c, mul(k, a))), r, v
            return
    if not free:
        yield 0
        return
    if lone and A.degree(h, y) == 2:
        a, r, v = whole(h, y)
        if v:
            yield mul(c, a), r, v
            return
    yield c, h, False


def factors(h, y):                                              #@L 3
    """h=p*q with p, q linear in y: (p, a1, b1, q, a2, b2); or None."""
    t = K.N[h]
    if t[0] != K.MUL or len(t) != 6 or t[3] != K.ONE or t[5] != K.ONE:
        return None
    p, q = A.linear(t[2], y), A.linear(t[4], y)
    return None if p is None or q is None else (t[2],) + p + (t[4],) + q


def g_prim(f, x):                                               #@L 2
    r = yield R.scoped(R.MODS['int'].g_int(f, x))
    if r is None or r[1] != K.ZERO:
        stop()
    yield (yield R.scoped(R.MODS['normb'].g_polish(r[0], x, True)))


def g_first(g, x, y, yp, conds, out, ex):                       #@L 2
    """y'=g. Yields the title of the answer step."""
    NO = R.MODS['norm']
    C = K.sym('C')
    a, b = conds[:2] if conds else (None, None)
    s = yield g_split(g, x, y)
    if not s:                                   # y'=r*y+q: the integrating factor
        s = A.linear(NO.normal(g, 1), y)
        if s is None or len(conds) > 2:
            stop()
        p = K.neg_(s[0])
        add(out, 'Standard form', K.add_([yp, mul(p, y)]), s[1])
        m = expo((yield g_prim(p, x)), 0)
        add(out, 'Integrating factor', K.mul_(K.ONE, [(K.E, call('integrate', (p, x)))]), m)
        q = NO.normal(mul(m, s[1]))
        u = mul(m, y)
        add(out, 'Multiply by the factor', call('diff', (u, x)), q)
        G = yield g_prim(q, x)
        add(out, 'Integrate both sides', u, K.add_([G, C]))
        if not conds:
            yield 'Divide, C1: any constant'
            return
        add(out, 'Use the initial condition', A.subst(u, (x, y), (typed(a), typed(b))),
            K.add_([A.subst(G, x, typed(a)), C]))
        c = NO.normal(A.subst(sub(u, G), (x, y), (a, b)))
        add(out, 'Solve for C', C, c)
        add(out, 'Put C back', u, K.add_([G, c]))
        yield 'Divide by the factor'
        return
    c, h, f = s
    if f:
        add(out, 'Factor the right side', yp, mul(c, h))
    t = K.N[h]
    if t[0] == K.MUL and t[1] != K.ONE:         # the factors only
        c = mul(c, t[1])
        h = mul(h, t[1], K.MONE)
    w = factors(h, y)
    n = A.linear(h, y)
    ps = [w[0], w[3]] if w else [h]
    for j in range(len(ps)) if K.negfirst(c) and (w or n) else ():
        p = ps[j]                               # k*(600-y), not -k*(y-600), when 600 is above y
        t = K.N[A.linear(p, y)[1]]
        if show(p, y, y, 0) and t[1] < 0 and (not conds or (yield g_sign(A.subst(p, y, b))) < 0):
            c = K.neg_(c)
            ps[j] = K.neg_(p)
            break
    if w:
        p, q = ps if ps[1] != y else (y, ps[0])
        a1, b1 = A.linear(p, y)
        a2, b2 = A.linear(q, y)
        P1, Q1 = show(p, y, y, 1) or p, show(q, y, y, 1) or q
        i = mul(P1, Q1)
        if K.N[P1][0] == K.N[Q1][0] == K.SYM:   # y before its partner
            i = K.sym('(' + K.N[P1][1] + '*' + K.N[Q1][1] + ')')
        i = mul(K.ONE, i, K.MONE)
    else:
        h = ps[0]
        n = A.linear(h, y)
        i = mul(K.ONE, n and show(h, y, y, 1) or h, K.MONE)
    t = K.N[c]
    if t[0] == K.MUL and len(t) == 4 and t[3] == K.ONE:
        c = times(t[2], t[1])                   # 1/5-x/50, not -(x-10)/50
    if h == K.ONE:
        add(out, 'Undo the derivative', y, call('integrate', (c, x)))
    else:
        if conds and NO.normal(A.subst(h, y, b)) == K.ZERO:     # a constant solution
            if A.degree(h, y) < 1 or len(conds) > 2:
                stop()
            add(out, 'Rate at the condition', A.subst(g, y, typed(b)), K.ZERO)
            yield 'The rate is 0: y is constant'
            return
        add(out, 'Separate variables', call('integrate', (i, y)), call('integrate', (c, x)))
    G = yield g_prim(c, x)
    # the left side F: k*ln(abs(u)) for a linear h or two linear factors, a power, or any other
    u = k = None
    if w:
        d = NO.normal(sub(mul(a1, b2), mul(a2, b1)))
        if d == K.ZERO:
            stop()
        k = mul(K.ONE, d, K.MONE)
        A1, B1 = K.sym('A'), K.sym('B')
        a0, b0 = mul(a1, k), K.neg_(mul(a2, k))
        add(out, 'Set up partial fractions', i, K.add_([mul(A1, P1, K.MONE), mul(B1, Q1, K.MONE)]))
        add(out, 'Solve for the coefficients', K.UNDEF,
            K.mk((K.LST, K.mk((K.EQ, A1, a0)), K.mk((K.EQ, B1, b0)))))
        add(out, 'Partial fractions', i, K.add_([mul(a0, P1, K.MONE), mul(b0, Q1, K.MONE)]))
        add(out, 'Integrate both sides', sub(left(k, show(p, y, y, 0) or p), left(k, show(q, y, y, 0) or q)),
            K.add_([G, C]))
        u, U1 = mul(p, q, K.MONE), mul(P1, Q1, K.MONE)
    elif n is not None and n[0] != K.ZERO:
        u, k = h, mul(K.ONE, n[0], K.MONE)
        U1 = show(h, y, y, 0) or h
    if u:                                       # U1: u as it is shown
        F = left(k, U1)
    else:
        F = y if h == K.ONE else (yield g_prim(i, y))
        k, u = A.split_const(F, y)
        t = K.N[u]
        u = None
        if t[0] == K.LN:
            t = t[1]
            U1 = u = K.N[t][1] if K.N[t][0] == K.ABS else t
    add(out, 'Combine the logarithms' if w else 'Integrate both sides', F, K.add_([G, C]))
    if not conds:
        if u:
            G = times(G, mul(K.ONE, k, K.MONE))
            add(out, 'Exponentiate', K.fn_(K.ABS, U1), mul(
                K.mul_(K.ONE, [(K.E, mul(C, k, K.MONE))]), expo(G, 1)))
            if u != y:
                add(out, 'Write D for the constant', U1 if w else u, mul(K.sym('D'), expo(G, 0)))
        if ex < 0:
            add(out, 'Constant solutions', h, K.ZERO)
        yield 'Answer, C1: any constant'
        return
    if u:
        e = NO.normal(A.subst(u, y, b))         # u at the condition: its sign is u's for good
        i = yield g_sign(e)
        c = mul(k, ln(K.neg_(e) if i < 0 else e))
        j = typed(b)
        if w:
            j = mul(show(p, y, j, 1) or A.subst(p, y, j), show(q, y, j, 1) or A.subst(q, y, j), K.MONE)
        else:
            j = show(u, y, j, 0) or A.subst(u, y, j)
        j = left(k, j)
    else:
        c = A.subst(F, y, b)
        j = A.subst(F, y, typed(b))
    add(out, 'Use the initial condition', j, K.add_([A.subst(G, x, typed(a)), C]))
    c = sub(c, A.subst(G, x, a))
    add(out, 'Solve for C', C, c)
    if h == K.ONE and len(conds) < 3:
        yield 'Put C back'
        return
    add(out, 'Put C back', F, K.add_([G, c]))
    ki = mul(K.ONE, k, K.MONE)
    name = K.N[y][1]
    j = None                                    # the letter that a second condition fixes
    if len(conds) > 2:
        for t in A.postorder(g):
            if K.N[t][0] == K.SYM and t != x and t != y:
                if j or len(conds) > 4 or not K.free_of(h, t):
                    stop()
                j = t
        if not j:
            stop()
        if not u and h != K.ONE and (K.N[h][0] != K.MUL or len(K.N[h]) > 4 or K.N[h][2] != y
                                     or (yield g_sign(b)) * (yield g_sign(conds[3])) < 1):
            stop()
    if not u:
        v = A.split_const(F, y)[1]
        if v != F:
            add(out, 'Isolate the ' + name + ' term', v, times(K.add_([G, c]), ki))
        t = K.N[v]
        v = 'Solve for ' + name if ex > 0 else 'Answer'
        if ex > 0 and t[0] == K.MUL and len(t) == 4 and t[2] == y and t[3] == K.TWO:
            i = yield g_sign(b)
            if i:
                v = 'Square root, ' + name + '<>'[i > 0] + '0'
        if j:
            c = A.subst(K.add_([G, c]), x, conds[2])
            F = A.subst(F, y, conds[3])
            add(out, 'Use the other condition', F, c)
            F = sub(F, c)
    else:
        if k != K.ONE:
            add(out, 'Isolate the logarithm', left(K.ONE, U1),
                times(K.add_([G, c]), ki))
        G = times(G, ki)
        v = expo(G, 1)
        add(out, 'Exponentiate', K.fn_(K.ABS, U1),
            mul(mul(K.fn_(K.ABS, e), A.subst(v, x, a), K.MONE), v))
        t = expo(G, 0)
        i = ('Sign from the condition: ' + '+-'[i < 0] if i and t == v else
             'Signs from the condition')
        v = mul(mul(e, A.subst(t, x, a), K.MONE), t)
        if u == y and not j and ex > 0:
            yield i
            return
        add(out, i, U1 if w else u, v)
        if w:
            add(out, 'Multiply by the denominator', p, times(q, v))
            i = mul(K.ONE, v, K.MONE)           # (b2-b1/v)/(a1/v-a2), without the fractions
            v = K.neg_(mul(K.ONE, a2, K.MONE))  # of numbers: 300/(97*e^(-x/5)+3)
            t = mul(mul(a1, v), i)
            z = K.N[K.N[t][1]] if K.N[t][0] == K.MUL else K.Q1
            z = K.num(z[3])
            v = mul(times(sub(b2, mul(b1, i)), mul(v, z)), K.add_([z, mul(t, z)]), K.MONE)
        elif u == h:
            v = times(sub(v, n[1]), k)
        else:
            v = None
        if v and u != y and (j or ex < 1):
            add(out, 'Solve for ' + name, y, v)
        if j:
            if not v:
                stop()
            c, b = conds[2:]
            add(out, 'Use the other condition', b, A.subst(v, x, c))
            v = NO.normal(mul(A.subst(u, y, b), e, K.MONE))
            if (yield g_sign(v)) < 1:
                stop()
            F = NO.normal(sub(A.subst(G, x, c), A.subst(G, x, a)))
            add(out, 'Isolate the exponential', K.mul_(K.ONE, [(K.E, F)]), v)
            v = ln(v)
            add(out, 'Take logarithms', F, v)
            F = K.add_([F, K.neg_(v)])
        v = 'Solve for ' + name if ex > 0 else 'Answer'
    if j:
        n = A.linear(NO.normal(F), j)
        if n is None or n[0] == K.ZERO:
            stop()
        name = K.N[j][1]
        add(out, 'Solve for ' + name, j, K.neg_(mul(n[1], n[0], K.MONE)))
        v = 'Put ' + name + ' back'
    yield v


def g_walk(args, ctx):                                          #@L 2
    NO = R.need('norm')
    e = R.HIST[R.FORMINDEX]
    s = e[5][0][1] if e[5] else e[1]
    if R.STEPS[0] + '(' in s:                   # an unevaluated answer
        stop()
    t = K.N[args[0]]
    conds = t[2:] if t[0] == K.LST else ()
    eq = t[1] if t[0] == K.LST and len(t) > 1 else args[0]
    y = None
    for n in A.postorder(eq):
        t = K.N[n]
        if t[0] == K.SYM and t[1][-1] == "'":
            if y or t[1][-2] == "'":            # an order above 1
                stop()
            y = K.sym(t[1][:-1])
            yp = n
    if y is None or len(args) > 1 and args[-1] != y:
        stop()
    if len(args) > 2:
        x = args[1]
    else:                                       # the answer's own variable: x, else t
        w = ''
        for ch in s:
            w += ch if ch.isalpha() else ' '
        x = K.sym('t' if ' t ' in ' ' + w + ' ' and ' x ' not in ' ' + w + ' ' else 'x')
    ctx[P.X_MV] = x
    cs = []
    for n in conds:
        t = K.N[n]
        w = K.N[t[1]] if t[0] == K.EQ else t
        if w[0] != K.CALL or len(w) != 3 or w[1] != y:
            stop()
        cs += [w[2], t[2]]
    out = []
    t = K.N[eq]
    if t[0] == K.EQ and t[1] == yp and K.free_of(t[2], yp):
        g = t[2]
    else:
        t = A.linear(NO.normal(sub(t[1], t[2]) if t[0] == K.EQ else eq, 1), yp)
        if t is None or t[0] == K.ZERO:
            stop()
        g = NO.normal(K.neg_(mul(t[1], t[0], K.MONE)))
        add(out, 'Solve for the derivative', yp, g)
    n = K.N[y][1] + '='                         # 1: an explicit answer; -1: more than one
    n = -1 if ',' + n in s else 1 if s.startswith(n) else 0
    R.need('int')
    t = yield g_first(g, x, y, yp, cs, out, n)
    if t is None:
        stop()
    add(out, t, K.UNDEF, K.UNDEF)
    ctx[P.X_APPROX] = 0                         # a decimal in the input: the lines stay exact
    yield K.mk((K.LST,) + tuple(out))
