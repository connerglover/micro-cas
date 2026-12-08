#@L 2
# Second part of number: the sign and floor of constants, and real and imaginary parts
# (docs/notes/EVERYDAY.md). Reached as R.MODS['imag'].
import math

import node as K
import alg as A


def nv(T, s):                                                   #@L 3
    # the sign (s 0) or the floor (s 1) of the real constant T; None when T has symbols or is
    # not real, or when its value is too close to a jump to tell. A.ntol allows each leaf a
    # relative error of 1e-9; 1e-14 is still 45 units in the last place of a double.
    t = K.N[T]
    if t[0] == K.NUM:
        return None if t[2] else t[1] // t[3] if s else K.nsign(t)
    if K.V[T]:
        return None
    try:
        p = A.nprog(T, ())
        r = [0.0] * len(p)
        v = A.nrun(p, (), r)
        w = A.ntol(p, r, [0.0] * len(p))
        if type(v) is complex or w < 0.0:
            return None
        w = w * 1e-5
        if s:
            p = int(math.floor(v - w))
            return p if w < 0.5 and p == int(math.floor(v + w)) else None
        return 1 if v > w else -1 if v < -w else None
    except (K.CasSoft, OverflowError):
        return None


def mul(a, b, e=K.ONE):                                         #@L 4
    # a * b^e
    return K.mul_(K.ONE, [(a, K.ONE), (b, e)])


def ss(p):                                                      #@L 3
    # r^2 + m^2
    return K.add_([mul(K.ONE, p[0], K.TWO), mul(K.ONE, p[1], K.TWO)])


def cm(p, q):                                                   #@L 3
    # the product of two complex numbers, each a pair (real part, imaginary part)
    return (K.add_([mul(p[0], q[0]), K.neg_(mul(p[1], q[1]))]),
            K.add_([mul(p[0], q[1]), mul(p[1], q[0])]))


def g_arg(r, m):                                                #@L 2
    # the argument of r+m*i, above -pi and at most pi; nothing when a sign is not known or the
    # number is 0
    a = nv(r, 0)
    b = nv(m, 0)
    if a is None or b is None or not a and not b:
        return
    if not a:
        yield K.mul_(K.num(b, 0, 2), [(K.PI, K.ONE)])
        return
    x = K.fn_(K.ATAN, mul(m, r, K.MONE))
    if a < 0:
        x = K.add_([x, K.PI if b >= 0 else K.neg_(K.PI)])
    yield x


def g_parts(e):                                                 #@L 2
    """(real part, imaginary part) of e with every symbol real (DESIGN 8.3), or nothing when
    that is not certain: sqrt(x) and ln(x) are not real for every real x."""
    N = K.N
    ps = {}
    for n in A.postorder(e):
        t = N[n]
        op = t[0]
        p = None
        if op == K.NUM:
            p = (K.num(t[1], 0, t[3]), K.num(t[2], 0, t[3]))
        elif op == K.FLT:
            p = (K.flt(t[1]) if t[1] else K.ZERO, K.flt(t[2]) if t[2] else K.ZERO)
        elif K.isreal(n):
            p = (n, K.ZERO)
        elif op == K.ADD:
            u = [ps[t[1]][0]]
            v = [ps[t[1]][1]]
            for j in range(2, len(t), 2):
                p = cm(ps[t[j]], ps[t[j + 1]])
                u.append(p[0])
                v.append(p[1])
            p = (K.add_(u), K.add_(v))
        elif op == K.MUL:
            p = ps[t[1]]
            for j in range(2, len(t), 2):
                z = ps[t[j]]
                y = ps[t[j + 1]]
                w = N[t[j + 1]]
                q = u = None            # the power z^y as e^q, or its value u
                if w[0] == K.NUM and not w[2] and (w[3] == 1 or w[3] & 1 and z[1] == K.ZERO):
                    if z[1] == K.ZERO:  # an integer power, or a real odd root
                        u = (mul(K.ONE, z[0], t[j + 1]), K.ZERO)
                    elif -17 < w[1] < 17:
                        u = z
                        for k in range(abs(w[1]) - 1):
                            u = cm(u, z)
                        if w[1] < 0:    # 1/(r+m*i) = (r-m*i)/(r^2+m^2)
                            v = ss(u)
                            u = (mul(u[0], v, K.MONE), K.neg_(mul(u[1], v, K.MONE)))
                elif t[j] == K.E:
                    q = y
                else:                   # e^(y*(ln|z|+i*x)); a real y keeps |z|^y
                    x = yield g_arg(z[0], z[1])
                    if x is not None:
                        v = z[0] if x == K.ZERO else K.neg_(z[0])
                        if z[1] != K.ZERO:
                            v = mul(K.ONE, ss(z), K.HALF)
                        if y[1] == K.ZERO:
                            p = cm(p, (mul(K.ONE, v, y[0]), K.ZERO))
                            q = (K.ZERO, mul(x, y[0]))
                        else:
                            q = cm(y, (K.fn_(K.LN, v), x))
                if q is not None:
                    x = mul(K.ONE, K.E, q[0])
                    u = (mul(x, K.fn_(K.COS, q[1])), mul(x, K.fn_(K.SIN, q[1])))
                if u is None:
                    return
                p = cm(p, u)
        elif op == K.LN:
            z = ps[t[1]]
            x = yield g_arg(z[0], z[1])
            if x is None:
                return
            if z[1] == K.ZERO:
                p = (K.fn_(K.LN, z[0] if x == K.ZERO else K.neg_(z[0])), x)
            else:
                p = (mul(K.HALF, K.fn_(K.LN, ss(z))), x)
        elif op == K.ASIN or op == K.ACOS:
            z = ps[t[1]]
            if z[1] == K.ZERO and nv(K.add_([K.ONE, K.neg_(mul(z[0], z[0]))]), 0) == 1:
                p = (n, K.ZERO)
        elif op >= K.FN0:               # a function that is real at every real point
            z = ps[t[1]]
            if z[1] == K.ZERO:
                p = (K.fn_(op, z[0]), K.ZERO)
        if p is None:
            return
        ps[n] = p
    yield ps[e]
