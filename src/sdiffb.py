#@L 2
# An implicit derivative with the original equation (sdiff.py, diff.g_diff), as a class finds it:
# diff(x^2+y^2=25,x,y,2) is -25/y^3, not -(x^2+y^2)/y^3. Loaded with sdiff and tangent (rem),
# only for an implicit derivative of order 2 or more.
import node as K
import alg as A
import run as R


def mul(a, b):                                                  #@L 4
    return K.mul_(K.ONE, [(a, K.ONE), (b, K.ONE)])


def g_tidy(e, x, y, n, d):                                      #@L 2
    """d (diff.g_imp) is the derivative of order n > 1 of y on the curve e: l=r. F = l-r a
    polynomial in x and y (numbers and parameters besides): y^(n) = P/F_y^(2n-1), P a polynomial
    from the derivatives of F, then P modulo F in x or y (tangent's rem), where the leading
    coefficient of F is free of both. That form if it is smaller than d and equal to d at 3
    points of the curve (y from F = 0 by Newton's method, complex), else d."""
    NO = R.MODS['norm']
    DF = R.MODS['diff']
    t = K.N[e]
    vs = []
    try:
        f = NO.normal(K.add_([t[1], K.neg_(t[2])]), 1)
    except K.CasError:
        f = K.UNDEF
    for m in A.postorder(f):            # numbers, names, sums and products only
        op = K.N[m][0]
        if op == K.FLT or op >= K.COMP and op != K.ADD and op != K.MUL:
            vs.append(None)
    for u in (x, y):
        k = A.degree(f, u)
        c = A.pco(f, u, k) if k > 0 else None
        if k < 0 or k > 0 and c is None:
            vs.append(None)
        elif k:
            for w, h in c[k]:
                if not (K.free_of(w, x) and K.free_of(w, y)):
                    u = 0
            if u:
                vs.append(u)
    if None in vs or not vs:
        yield d
        return
    fx = yield DF.g_deriv(f, x)
    fy = yield DF.g_deriv(f, y)
    a = yield DF.g_deriv(fx, y)
    b = yield DF.g_deriv(fy, y)
    w = K.add_([mul(a, fy), K.neg_(mul(b, fx))])        # F_y times the derivative of F_y
    p = K.neg_(fx)
    for j in range(1, n):               # (P/F_y^m)' = ((P_x*F_y-P_y*F_x)*F_y-m*P*w)/F_y^(m+2)
        a = yield DF.g_deriv(p, x)
        b = yield DF.g_deriv(p, y)
        p = K.add_([mul(K.add_([mul(a, fy), K.neg_(mul(b, fx))]), fy),
                    K.mul_(K.num(1 - 2 * j), [(p, K.ONE), (w, K.ONE)])])
        try:
            p = NO.normal(p, 1) if K.NN < 400 else K.UNDEF
        except K.CasError:
            p = K.UNDEF
        if p == K.UNDEF:
            yield d
            return
    s = yield NO.g_autosimp(d)
    r = q = d if s is None else s
    for u in vs:
        if 0 <= A.degree(p, u) <= 40 and K.NN < 400:
            c = yield R.MODS['tangent'].g_poly((p, f, u), [0, u, 0, 0], 1)
            c = K.mul_(K.ONE, [(c, K.ONE), (NO.normal(fy), K.num(1 - 2 * n))])
            s = yield NO.g_autosimp(c)
            c = c if s is None else s
            if A.size(c) < A.size(r):
                r = c
    k = 0
    if r != q:
        ws = tuple(DF.variables(f))
        i = ws.index(y)
        try:
            ps = (A.nprog(f, ws), A.nprog(fy, ws), A.nprog(d, ws), A.nprog(r, ws))
            for h in range(3):
                z = []
                for j in range(len(ws)):
                    z.append(0.37 + 0.61 * j + 0.43 * h)
                z[i] = complex(0.5, 0.8 + 0.3 * h)
                for j in range(40):
                    z[i] -= A.nrun(ps[0], z) / A.nrun(ps[1], z)                #@float-ok
                a = A.nrun(ps[2], z)
                if abs(A.nrun(ps[0], z)) < 1e-9:
                    k += 1 if abs(a - A.nrun(ps[3], z)) <= 1e-7 * (1 + abs(a)) else -9
        except (K.CasSoft, ZeroDivisionError):
            k = 0
    yield r if k > 1 else d
