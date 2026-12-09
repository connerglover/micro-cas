#@L 2
# The explicit form of a first-order solution (docs/notes/T3.md): the relation G(y) = F(x) + C1
# made ready, solved for y on the branch of the initial condition, and checked.
import node as K
import alg as A
import run as R


def mul(a, b, e=K.ONE):                                         #@L 4
    return K.mul_(K.ONE, [(a, K.ONE), (b, e)])


def content(ps):                                                #@L 4
    # the greatest rational (a NUM tuple) that divides the numbers ps[1], ps[3], ... into integers;
    # None when one of them is no rational number
    p, q = 0, 1
    for j in range(1, len(ps), 2):
        t = K.N[ps[j]]
        if t[0] != K.NUM or t[2]:
            return None
        n, d = p * t[3], abs(t[1]) * q
        q *= t[3]
        while d:
            n, d = d, n % d
        p = n
    return K.N[K.num(p, 0, q)] if p else None


def moebius(v, y):                                              #@L 3
    # the roots (a, b) of a v that is a multiple of (y-a)/(y-b), or None
    t = K.N[v]
    if t[0] != K.MUL or len(t) != 6:
        return None
    r = {}
    for j in (2, 4):
        ln = A.linear(t[j], y)
        if ln is None or ln[0] == K.ZERO:
            return None
        r[t[j + 1]] = mul(K.neg_(ln[1]), ln[0], K.MONE)
    return (r[K.ONE], r[K.MONE]) if K.ONE in r and K.MONE in r else None


def g_tidy(sol, y, c):                                          #@L 2
    # G(y) = F(x) + c with the constant factors of G in c: e^ of both sides for logarithms,
    # ln|v| = F + c as v = c*e^F (c takes the sign and the old constant; c = 0 is an equilibrium),
    # (y-a)/(b-y) = c*e^F for a quotient, the square completed, 1/y = (n*F + c)/n
    NO = R.need('norm')
    t = K.N[sol]
    f = A.subst(t[2], c, K.ZERO)
    k, u = A.split_const(t[1], y)
    t = K.N[u]
    ps = t[2:] if t[0] == K.ADD else (u, K.ONE)
    g = content(ps)
    ls = []
    for j in range(0, len(ps), 2):
        a = K.N[ps[j]]
        if a[0] != K.LN or g is None:
            g = None
            break
        a = A.split_const(a[1], y)[1]
        if K.N[a][0] == K.ABS:
            a = K.N[a][1]
        ls.append((a, mul(ps[j + 1], K.mk(g), K.MONE)))
    if g is not None:
        v = A.split_const(NO.normal(K.mul_(K.ONE, ls)), y)[1]
        f = mul(f, mul(k, K.mk(g)), K.MONE)
        r = moebius(v, y)
        if r is not None:
            a, b = r
            if a == K.ZERO:             # y = b/(1+c*e^-F), the classroom form of a logistic
                a, b, f = b, a, K.neg_(f)
            v = mul(K.add_([y, K.neg_(a)]), K.add_([b, K.neg_(y)]), K.MONE)
        elif K.N[v][0] == K.MUL:
            v = K.neg_(v)               # (1-y^2)/y^2 = c*e^F gives 1+c*e^F
        f = mul(c, R.MODS['ode'].exponential(NO.normal(f, 1)))
    else:
        v = u
        q = A.quadratic(u, y)
        if q is not None and q[0] != K.ZERO and q[1] != K.ZERO:
            k = mul(k, q[0])
            v = mul(K.ONE, K.add_([y, mul(K.HALF, mul(q[1], q[0], K.MONE))]), K.TWO)
        f = NO.normal(mul(f, k, K.MONE), 1)
        t = K.N[f]
        g = content(t[2:] if t[0] == K.ADD else t[:2] if t[0] == K.MUL else (0, K.ONE))
        if K.N[v][0] == K.MUL and K.N[v][3] == K.MONE and g is not None:
            g = K.num(g[3])             # -1/y = x^2/2 + c: y = -2/(x^2+c)
            if t[0] == K.MUL and K.N[t[1]][1] < 0:
                c = K.neg_(c)
            f = mul(K.add_([NO.normal(mul(f, g), 1), c]), g, K.MONE)
        else:
            f = K.add_([f, c])
    yield K.rel_(K.EQ, v, f)


def g_invert(u, s, y, z, full):                                 #@L 2
    # every real y with u(y) = s, or None; z is a symbol that occurs in neither. full = 0: the
    # caller checks the branch, so one angle of sin(y) = s or tan(y) = s will do.
    NO = R.need('norm')
    work = [(u, s)]
    out = []
    n = 0
    while work:
        u, s = work.pop()
        n += 1
        if n > 24 or K.free_of(u, y):
            yield None
            return
        if u == y:
            out.append(s)
            continue
        k, u = A.split_const(u, y)
        if k != K.ONE:
            s = mul(s, k, K.MONE)
            if K.V[k]:                  # an integrating factor
                s = NO.normal(s, 1)
        t = K.N[u]
        op = t[0]
        ln = A.linear(u, y)
        if ln is not None:
            work.append((y, mul(K.add_([s, K.neg_(ln[1])]), ln[0], K.MONE)))
        elif op == K.LN:
            work.append((t[1], R.MODS['ode'].exponential(NO.normal(s, 1))))
        elif op == K.ABS:
            work.append((t[1], K.neg_(s)))
            work.append((t[1], s))
        elif op == K.ATAN or op == K.ASIN:
            work.append((t[1], K.fn_(K.TAN if op == K.ATAN else K.SIN, s)))
        elif (op == K.SIN or op == K.TAN) and not full:
            work.append((t[1], K.fn_(K.ASIN if op == K.SIN else K.ATAN, s)))
        elif op == K.MUL and len(t) == 4:
            a, b = t[2], t[3]
            w = K.N[b]
            if K.free_of(a, y) and (a == K.E or K.N[a][0] == K.NUM):
                s = NO.normal(s)
                if s == K.ZERO:
                    continue
                s = K.fn_(K.LN, s)
                work.append((b, s if a == K.E else mul(s, K.fn_(K.LN, a), K.MONE)))
            elif w[0] == K.NUM and not w[2]:
                s = mul(K.ONE, s, mul(K.ONE, b, K.MONE))
                if w[1] % 2 == 0:
                    work.append((a, K.neg_(s)))
                work.append((a, s))
            else:
                yield None
                return
        else:
            a, b = u, K.ONE             # u = a/b, and the polynomial a - z*b
            if op == K.MUL:
                a = K.ONE
                for j in range(2, len(t), 2):
                    w = K.N[t[j + 1]]
                    if w[0] == K.NUM and w[1] < 0:
                        b = mul(b, t[j], K.neg_(t[j + 1]))
                    else:
                        a = mul(a, t[j], t[j + 1])
            elif op == K.ADD:           # one term in y: the others go to the right
                j = 2
                while K.free_of(t[j], y):
                    j += 2
                w = mul(t[j], t[j + 1])
                k = K.add_([u, K.neg_(w)])
                if K.free_of(k, y):
                    work.append((w, K.add_([s, K.neg_(k)])))
                    continue
            q = A.quadratic(NO.normal(K.add_([a, K.neg_(mul(z, b))]), 1), y)
            if q is None or q[0] == K.ZERO and q[1] == K.ZERO:
                yield None
                return
            a, b, w = q
            if a == K.ZERO:
                s = A.subst(mul(K.neg_(w), b, K.MONE), z, s)
                work.append((y, s if K.free_of(w, z) else NO.normal(s)))
            elif b == K.ZERO:
                b = K.TWO
                if K.free_of(w, z):     # y^-2 = s: y = 1/sqrt(s)
                    a, w, b = w, a, K.num(-2)
                work.append((mul(K.ONE, y, b), A.subst(mul(K.neg_(w), a, K.MONE), z, s)))
            else:                       # y = -b/(2a) +- sqrt(b^2/(4a^2) - w/a)
                b = mul(K.HALF, mul(b, a, K.MONE))
                w = K.add_([mul(b, b), K.neg_(mul(w, a, K.MONE))])
                w = NO.normal(A.subst(w, z, s))
                t = K.N[w]
                if t[0] == K.MUL and t[3] == K.MONE:        # 1/sqrt(s), not sqrt(1/s)
                    w = mul(K.ONE, mul(K.ONE, w, K.MONE), K.num(-1, 0, 2))
                else:
                    w = mul(K.ONE, w, K.HALF)
                b = K.neg_(A.subst(b, z, s))
                work.append((y, K.add_([b, K.neg_(w)])))
                work.append((y, K.add_([b, w])))
    yield out
