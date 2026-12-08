#@L 3
# integ2 family: the one quartic partial fractions meet that Q cannot split (docs/notes/T2.md).
# x^4+p*x^2+q with no real root (p^2 < 4q) and q a rational square r^2 is the product
# (x^2+s*x+r)(x^2-s*x+r) over R with s = sqrt(2r-p): x^4+1, x^4+16, 9x^4+4 ... The numerator
# n3*x^3+n2*x^2+n1*x+n0 = (A*x+B)(x^2-s*x+r) + (C*x+D)(x^2+s*x+r) has the closed solution
# A, C = n3/2 -+ (n2-n0/r)/(2s) and B, D = n0/(2r) -+ (n1-r*n3)/(2s), so no linear system
# with radical entries is solved. g_rational integrates the two quadratic terms as usual.
# Loaded by integ2b.g_decompose only for such a denominator, and dropped at once.
# The pack also holds two rare closed forms, each a plain function that its caller drops at once
# too: whole(), improper integrals of functions with no elementary primitive (defint.g_defint,
# docs/notes/T3.md), and combine(), an equation in several logarithms or angles written with
# fewer (solveb.g_fac, DESIGN 11.2).
import node as K
import alg as A
import run as R


def q(a, b):                                                    #@L 4
    return K.num(a, 0, b)


def lin(c, x, d):                                               #@L 4
    return K.add_([K.mul_(K.ONE, [(c, K.ONE), (x, K.ONE)]), d])


def quartic(den, rem, m, x):                                    #@L 3
    """den: the denominator's integer coefficients, x^0 first; the fraction is rem/(m*den).
    [(A*x+B, x^2+s*x+r, 1), (C*x+D, x^2-s*x+r, 1)], or None for any other factor."""
    if len(den) != 5:                               # x^3+2, x^5-x-1
        return None
    d0, d1, d2, d3, d4 = den
    ev = rem[0] or len(rem) > 2 and rem[2]          # an odd numerator: u = x^2 is nicer
    if d1 or d3 or not ev or d0 * d4 <= 0 or d2 * d2 >= 4 * d0 * d4:
        return None
    o, i = K.rootsplit(d0 * d4, 2)
    if i != 1:
        return None
    a4 = abs(d4)
    r = q(o, a4)                                    # sqrt(d0/d4) = sqrt(d0*d4)/|d4|
    s = K.mul_(K.ONE, [(K.add_([q(2 * o, a4), q(-d2, d4)]), K.HALF)])
    t = K.mul_(K.HALF, [(s, K.MONE)])               # 1/(2s)
    n = []
    for j in range(4):
        n.append(q(rem[j] if j < len(rem) else 0, m * d4))
    e = K.mul_(K.ONE, [(n[0], K.ONE), (r, K.MONE)])
    g = K.mul_(K.ONE, [(K.add_([n[2], K.neg_(e)]), K.ONE), (t, K.ONE)])
    h = K.mul_(K.ONE, [(K.add_([n[1], K.neg_(K.mul_(K.ONE, [(r, K.ONE), (n[3], K.ONE)]))]), K.ONE),
                       (t, K.ONE)])
    c3 = K.mul_(K.HALF, [(n[3], K.ONE)])
    c0 = K.mul_(K.HALF, [(e, K.ONE)])
    x2 = K.mul_(K.ONE, [(x, K.TWO)])
    out = []
    for sg in (K.MONE, K.ONE):
        u = lin(K.add_([c3, K.mul_(sg, [(g, K.ONE)])]), x, K.add_([c0, K.mul_(sg, [(h, K.ONE)])]))
        base = K.add_([x2, K.mul_(K.neg_(sg), [(s, K.ONE), (x, K.ONE)]), r])
        if u != K.ZERO:
            out.append((u, base, 1))
    return out


def whole(f, x, a, b):                                          #@L 3
    """The exact integral of f from a to b (a < b, one of them infinite) when every term of f
    is c*x^n*e^q (q quadratic with a negative leading number, a finite bound only at its
    vertex) or c*sin(w*x)^p/x^p (w a nonzero number, a finite bound only 0); else None. c, and
    the rest of q, may hold parameters: both formulas hold for all real values of them."""
    sides = ((-1,) if K.isninf(a) else ()) + ((1,) if b == K.OO else ())
    ends = len(sides)
    end = a if not K.isninf(a) else b               # the finite bound when ends is 1
    t = K.N[f]
    total = []
    for i in range(2, len(t), 2) if t[0] == K.ADD and t[1] == K.ZERO else (0,):
        c, v = A.split_const(t[i] if i else f, x)
        if i:
            c = K.mul_(t[i + 1], [(c, K.ONE)])
        n = p = 0
        u = e = None                                # (): the angle, the exponent is no such form
        t2 = K.N[v]
        ps = t2[2:] if t2[0] == K.MUL else (v, K.ONE)
        for j in range(0, len(ps), 2):
            w = K.N[ps[j + 1]]
            k = w[1] if w[0] == K.NUM and not w[2] and w[3] == 1 else 0
            if ps[j] == x and k:
                n = k
            elif K.N[ps[j]][0] == K.SIN and k > 0 and u is None:
                u, p = A.linear(K.N[ps[j]][1], x) or (), k
            elif K.free_of(ps[j], x) and e is None:
                e = A.quadratic(K.mul_(K.ONE, [(ps[j + 1], K.ONE), (K.fn_(K.LN, ps[j]), K.ONE)]), x) or ()
            else:
                return None
        w = e or u
        if not w or e == () or u == () or K.V[w[0]]:
            return None
        try:
            s = A.nrun(A.nprog(w[0], ()), ())       # only its sign matters
        except K.CasSoft:
            return None
        if type(s) is complex or not 1e-9 < abs(s) < 1e9:                       #@float-ok
            return None
        if u:                                       # pi/(2^p*(p-1)!) sum (-1)^k C(p,k)(p-2k)^(p-1)
            if e or n != -p or p > 8 or u[1] != K.ZERO or (ends == 1 and end != K.ZERO):
                return None
            g = 0
            h = m = 1                               # h: (-1)^k C(p,k); m: 2^p*(p-1)!
            for k in range((p + 1) // 2):
                g += h * (p - 2 * k) ** (p - 1)
                h = -h * (p - k) // (k + 1)
            for k in range(1, p):
                m *= 2 * k
            total.append(K.mul_(q(g * ends * (1 if s > 0 else -1), 2 * m),
                                [(c, K.ONE), (K.PI, K.ONE), (u[0], K.num(p - 1))]))
            continue
        if s > 0 or not 0 <= n <= 8:
            return None
        h = K.mul_(K.num(-1, 0, 2), [(e[0], K.MONE)])       # 1/(2*alpha), alpha = -e[0]
        m = K.mul_(K.ONE, [(e[1], K.ONE), (h, K.ONE)])      # the vertex
        if ends == 1 and end != m:
            return None
        # with x = m+y: the sum of C(n,j)*m^(n-j)*y^j, and I(j), the integral of
        # y^j*e^(-alpha*y^2) from 0, is (j-1)/(2*alpha)*I(j-2)
        mom = [K.mul_(K.HALF, [(K.mul_(K.TWO, [(K.PI, K.ONE), (h, K.ONE)]), K.HALF)]), h]
        ts, k = [], 1
        for j in range(n + 1):
            if j > 1:
                mom.append(K.mul_(K.num(j - 1), [(mom[j - 2], K.ONE), (h, K.ONE)]))
            g = (1 in sides) + (-1 in sides) * (-1) ** j
            if g and (m != K.ZERO or j == n):
                z = [(mom[j], K.ONE)]
                if j < n:
                    z.append((m, K.num(n - j)))
                ts.append(K.mul_(K.num(g * k), z))
            k = k * (n - j) // (j + 1)
        g = K.add_([e[2], K.mul_(K.HALF, [(m, K.ONE), (e[1], K.ONE)])])
        total.append(K.mul_(K.ONE, [(c, K.ONE), (K.add_(ts), K.ONE), (K.E, g)]))
    return K.add_(total)


def cheb(n, o, c):                                              #@L 4
    """cos(n*u) (o = 1) or sin(n*u)/sin(u) (o = 0) as a polynomial in c = cos(u), n > 0."""
    a = [o]
    b = [0, 1] if o else [1]
    for i in range(1, n):
        r = [0]
        for k in b:
            r.append(2 * k)
        for i in range(len(a)):
            r[i] -= a[i]
        a, b = b, r
    r = [K.num(b[0])]
    for i in range(1, len(b)):
        r.append(K.mul_(K.num(b[i]), [(c, K.num(i))]))
    return K.add_(r)


def combine(G, ks, dp, x):                                      #@L 3
    """An expression that is zero wherever the factor G of an equation is (a polyc dict over
    the kernels ks; dp: the two or more that hold x), in fewer logarithms or angles; 0 when
    there is none. It can have more zeros than G: solve checks every root in the equation."""
    fa = R.MODS['fact']
    mono = []                                       # G as a sum of k*kernel (j) or k*rest (-1)
    for z in G:                                                 #@unordered-ok (constructors sort)
        j = -1
        for i in dp:
            if z[i]:
                j = i if sum(z) == 1 else -2
                break
        mono.append((G[z], j, z))
    if K.N[ks[dp[0]]][0] == K.LN:                   # sum k*ln(u) = -rest: prod u^k = e^-rest
        ab = ([], [])
        for k, j, z in mono:
            if j == -1 and sum(z) == 1 and K.N[ks[z.index(1)]][0] == K.LN:
                j = z.index(1)                      # ln(2)
            if j == -2 or abs(k) > 12 or (j >= 0 and K.N[ks[j]][0] != K.LN):
                return 0
            ab[k > 0].append((K.N[ks[j]][1], K.num(abs(k))) if j >= 0 else
                             (K.E, fa.mkpoly({z: abs(k)}, ks, 1)))
        return K.add_([K.mul_(K.ONE, ab[1]), K.mul_(K.MONE, ab[0])])
    us = []
    for j in dp:                                    # every angle linear in x
        ab = A.linear(K.N[ks[j]][1], x)
        if ab is None:
            return 0
        us.append(ab)
    if len(mono) == len(dp) == 2 and mono[0][1] >= 0 and mono[1][1] >= 0 and abs(
            mono[0][0]) == abs(mono[1][0]) and K.N[ks[dp[0]]][0] <= K.COS and K.N[
            ks[dp[1]]][0] <= K.COS:
        # cos(P)-cos(Q) = -2*sin((P+Q)/2)*sin((P-Q)/2), and cos(P)+cos(Q) the same with cos;
        # sin(u) = cos(u-pi/2)
        p = []
        for j in (0, 1):
            p.append(lin(us[j][0], x, us[j][1]))
            if K.N[ks[dp[j]]][0] == K.SIN:
                p[j] = K.add_([p[j], K.mul_(q(-1, 2), [(K.PI, K.ONE)])])
        o = K.SIN if mono[0][0] == -mono[1][0] else K.COS
        h = []
        for k in (K.ONE, K.MONE):
            h.append((K.fn_(o, K.add_([K.add_([p[0], K.add_([p[1]], k)])], K.HALF)), K.ONE))
        return K.mul_(K.ONE, h)
    ns = []                                         # the angles as n*u, n a whole number
    d = 1
    g = 0
    for a, b in us:
        r = K.mul_(K.ONE, [(a, K.ONE), (us[0][0], K.MONE)])
        t = K.N[r]
        if t[0] != K.NUM or t[2] or b != K.add_([us[0][1]], r):
            return 0
        ns.append(t)
        a, b = d, t[3]
        while b:
            a, b = b, a % b
        d = d * t[3] // a
    for j in range(len(ns)):
        ns[j] = b = ns[j][1] * d // ns[j][3]
        while b:
            g, b = b, g % b
    g = abs(g)
    sn = 1                                          # every one a polynomial in sin(u)?
    k = h = 0                                       # k: a bound of the degree, for the heap
    for j in range(len(ns)):
        ns[j] //= g
        h = max(h, abs(ns[j]))
        o = K.N[ks[dp[j]]][0]
        p = 0
        for z in G:                                             #@unordered-ok
            p = max(p, z[dp[j]])
        k += p * abs(ns[j]) * (1 if o <= K.COS else 2)
        if o > K.COS or ns[j] & 1 != (o == K.SIN):
            sn = 0
    if h < 2 or k > 6:
        return 0
    u = K.add_([lin(us[0][0], x, us[0][1])], q(g, d))
    s = K.fn_(K.SIN, u)
    c = s if sn else K.fn_(K.COS, u)
    k2 = list(ks)
    for j in range(len(dp)):
        n = abs(ns[j])
        o = K.N[ks[dp[j]]][0]
        if sn:                                      # cos(n*u), n even, or sin(n*u), n odd:
            g = h = K.add_([cheb(n, 1, c)], K.MONE if n & 2 else K.ONE)     # +-T(n) of sin(u)
        else:
            h = cheb(n, 1, c)
            g = K.mul_(K.ONE, [(s, K.ONE), (cheb(n, 0, c), K.ONE)])
        if ns[j] < 0:
            g = K.neg_(g)
        k2[dp[j]] = K.mul_(K.ONE, [(g, K.num((1, 0, 1, 0, -1, -1)[o - K.SIN])),
                                   (h, K.num((0, 1, -1, -1, 0, 1)[o - K.SIN]))])
    return fa.mkpoly(G, k2, 1)
