#@L 3
# integ2 family: the one quartic partial fractions meet that Q cannot split (docs/notes/T2.md).
# x^4+p*x^2+q with no real root (p^2 < 4q) and q a rational square r^2 is the product
# (x^2+s*x+r)(x^2-s*x+r) over R with s = sqrt(2r-p): x^4+1, x^4+16, 9x^4+4 ... The numerator
# n3*x^3+n2*x^2+n1*x+n0 = (A*x+B)(x^2-s*x+r) + (C*x+D)(x^2+s*x+r) has the closed solution
# A, C = n3/2 -+ (n2-n0/r)/(2s) and B, D = n0/(2r) -+ (n1-r*n3)/(2s), so no linear system
# with radical entries is solved. g_rational integrates the two quadratic terms as usual.
# Loaded by integ2b.g_decompose only for such a denominator, and dropped at once.
import node as K


def q(a, b):                                                    #@L 4
    return K.num(a, 0, b)


def lin(c, x, d):                                               #@L 4
    return K.add_([K.mul_(K.ONE, [(c, K.ONE), (x, K.ONE)]), d])


def quartic(den, rem, m, x):                                    #@L 3
    """den: the denominator's integer coefficients, x^0 first; the fraction is rem/(m*den).
    [(A*x+B, x^2+s*x+r, 1), (C*x+D, x^2-s*x+r, 1)], or None for any other factor."""
    d0, d1, d2, d3, d4 = den if len(den) == 5 else (0,) * 5         # not x^3+2, x^5-x-1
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
