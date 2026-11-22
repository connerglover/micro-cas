#@L 2
# sint family: integration by parts and rational quadratic proof steps.
import node as K
import alg as A
import run as R


def pvars(v, x):                                                #@L 4
    for a, b in (('u', 'v'), ('p', 'q'), ('r', 's')):
        ua, vb = K.sym(a), K.sym(b)
        if ua != x and vb != x and K.free_of(v, ua) and K.free_of(v, vb):
            return ua, vb
    return K.sym('u'), K.sym('v')


def emit_ibp(out, work, f, x, u, dv, du, vp, rest):             #@L 3
    SI = R.MODS['sint']
    ua, vb = pvars(f, x)
    SI.add(out, 'Choose parts', K.UNDEF, SI.pair(ua, u, SI.call('diff', (vb, x)), dv))
    SI.add(out, 'Differentiate and integrate', K.UNDEF, SI.pair(SI.call('diff', (ua, x)), du, vb, vp))
    c, r0 = A.split_const(rest, x)
    rhs = SI.mul(u, vp)
    if rest != K.ZERO:
        rhs = K.add_([rhs, K.mul_(K.neg_(c), [(SI.call('integrate', (r0, x)), K.ONE)])])
        work += ['I', r0, x, 0]
    SI.add(out, 'Integration by parts', SI.call('integrate', (f, x)), rhs)


def g_ibp(v, x, out, work):                                     #@L 2
    SI, IN, DF, NO = R.MODS['sint'], R.MODS['int'], R.MODS['diff'], R.MODS['norm']
    t = K.N[v]
    pairs = []
    if t[0] == K.MUL:
        for j in range(2, len(t), 2):
            pairs.append((t[j], t[j + 1]))
    else:
        pairs.append((v, K.ONE))
    # 1. Cyclic sec(x)^3 and csc(x)^3
    if len(pairs) == 1 and K.N[pairs[0][0]][0] in (K.SEC, K.CSC) and K.N[pairs[0][0]][1] == x and (
            K.N[pairs[0][1]] == (K.NUM, 3, 0, 1)):
        op, sc = K.N[pairs[0][0]][0], pairs[0][0]
        tn = K.fn_(K.TAN if op == K.SEC else K.COT, x)
        vp = tn if op == K.SEC else K.neg_(tn)
        ua, vb = pvars(v, x)
        lhs, isc, sv = SI.call('integrate', (v, x)), SI.call('integrate', (sc, x)), SI.mul(sc, vp)
        st2 = SI.mul(sc, SI.pw(tn, K.TWO))
        SI.add(out, 'Choose parts', K.UNDEF, SI.pair(ua, sc, SI.call('diff', (vb, x)), SI.pw(sc, K.TWO)))
        SI.add(out, 'Differentiate and integrate', K.UNDEF, SI.pair(SI.call('diff', (ua, x)), SI.mul(sc, vp), vb, vp))
        SI.add(out, 'Integration by parts', lhs, K.add_([sv, K.neg_(SI.call('integrate', (st2, x)))]))
        SI.add(out, 'Pythagorean identity', st2, K.add_([v, K.neg_(sc)]))
        SI.add(out, 'Substitute identity', lhs, K.add_([sv, K.neg_(lhs), isc]))
        SI.add(out, 'Collect the integral', SI.mul(K.TWO, lhs), K.add_([sv, isc]))
        r = yield R.scoped(IN.g_table(sc, x, 0))
        if r is not None:
            SI.add(out, 'Known integral', isc, r[0])
            SI.add(out, 'Solve for the integral', lhs, K.mul_(K.HALF, [(K.add_([sv, r[0]]), K.ONE)]))
        yield True
        return
    # 2. Log or inverse-trig factor as u: ln(g)^k, asin/acos/atan(g)
    for b, p in pairs:
        w = K.N[p]
        if K.N[b][0] in (K.LN, K.ASIN, K.ACOS, K.ATAN) and w[0] == K.NUM and not w[2] and w[3] == 1 and 1 <= w[1] <= 4:
            u = SI.pw(b, p)
            dv = NO.normal(SI.div(v, u))
            vp = yield R.scoped(IN.g_int(dv, x, 2))
            if vp is not None and vp[1] == K.ZERO:
                du = yield DF.g_deriv(u, x)
                rest = NO.normal(SI.mul(vp[0], du))
                if rest != v:
                    chk = yield R.scoped(IN.g_int(rest, x, 2))
                    if chk is not None and chk[1] == K.ZERO:
                        emit_ibp(out, work, v, x, u, dv, du, vp[0], rest)
                        yield True
                        return
    # 3. Polynomial * (exp / sin / cos / sinh / cosh / sec^2 / csc^2) or cyclic exp * sin/cos
    ex = trig = oth = None
    poly = []
    for b, p in pairs:
        tb = K.N[b]
        if b == K.E and A.linear(p, x) is not None and ex is None:
            ex = SI.pw(b, p)
        elif tb[0] in (K.SIN, K.COS) and p == K.ONE and A.linear(tb[1], x) is not None and trig is None:
            trig = b
        elif (tb[0] in (K.SINH, K.COSH) and p == K.ONE or tb[0] in (K.SEC, K.CSC) and p == K.TWO
              ) and A.linear(tb[1], x) is not None and oth is None:
            oth = SI.pw(b, p)
        else:
            poly.append((b, p))
    P_ = K.mul_(K.ONE, poly) if poly else K.ONE
    deg = A.degree(P_, x)
    if deg == 0 and ex is not None and trig is not None and oth is None:
        v1 = yield R.scoped(IN.g_table(ex, x, 0))
        du1 = yield DF.g_deriv(trig, x)
        if v1 is not None:
            k1, f2 = A.split_const(NO.normal(SI.mul(v1[0], du1)), x)
            t2 = NO.normal(SI.div(f2, ex))
            du2 = yield DF.g_deriv(t2, x)
            k2, f3 = A.split_const(NO.normal(SI.mul(v1[0], du2)), x)
            if f3 == v:
                ua, vb = pvars(v, x)
                i1, i2 = SI.call('integrate', (v, x)), SI.call('integrate', (f2, x))
                SI.add(out, 'Choose parts', K.UNDEF, SI.pair(ua, trig, SI.call('diff', (vb, x)), ex))
                SI.add(out, 'Integration by parts', i1, K.add_([SI.mul(trig, v1[0]), K.mul_(K.neg_(k1), [(i2, K.ONE)])]))
                SI.add(out, 'Choose parts', K.UNDEF, SI.pair(ua, t2, SI.call('diff', (vb, x)), ex))
                SI.add(out, 'Integration by parts', i2, K.add_([SI.mul(t2, v1[0]), K.mul_(K.neg_(k2), [(i1, K.ONE)])]))
                alg = NO.normal(K.add_([SI.mul(trig, v1[0]), K.neg_(SI.mul(k1, SI.mul(t2, v1[0])))]))
                kk = NO.normal(SI.mul(k1, k2))
                cf = NO.normal(K.add_([K.ONE, K.neg_(kk)]))
                SI.add(out, 'Substitute into first', i1, K.add_([alg, SI.mul(kk, i1)]))
                SI.add(out, 'Collect the integral', SI.mul(cf, i1), alg)
                SI.add(out, 'Solve for the integral', i1, NO.normal(SI.div(alg, cf)))
                yield True
                return
    if 1 <= deg <= 8:
        dv = (ex if ex is not None and trig is None and oth is None else
              trig if trig is not None and ex is None and oth is None else
              oth if oth is not None and ex is None and trig is None else
              SI.mul(ex, trig) if ex is not None and trig is not None and oth is None else None)
        if dv is not None:
            vp = yield R.scoped(IN.g_int(dv, x, 2) if ex is not None and trig is not None
                                else IN.g_table(dv, x, 0))
            if vp is not None and vp[1] == K.ZERO:
                du = yield DF.g_deriv(P_, x)
                emit_ibp(out, work, v, x, P_, dv, du, vp[0], NO.normal(SI.mul(vp[0], du)))
                yield True
                return
    for b, p in pairs:
        if b == x and p == K.ONE:
            dv = NO.normal(SI.div(v, x))
            td = K.N[dv]
            if td[0] == K.MUL and len(td) == 4 and K.N[td[3]][0] == K.NUM and K.N[td[3]][3] == 2:
                continue
            vp = yield R.scoped(IN.g_table(dv, x, 0))
            if vp is not None:
                chk = yield R.scoped(IN.g_int(vp[0], x, 2))
                if chk is not None and chk[1] == K.ZERO:
                    emit_ibp(out, work, v, x, x, dv, K.ONE, vp[0], NO.normal(vp[0]))
                    yield True
                    return
    yield False


def is_rat_sq(n):                                               #@L 4
    t = K.N[n]
    if t[0] != K.NUM or t[2] or t[1] <= 0:
        return False
    a, b = int(t[1] ** 0.5 + 0.5), int(t[3] ** 0.5 + 0.5)       #@float-ok
    return a * a == t[1] and b * b == t[3]


def g_quad(v, x, used, out, work):                              #@L 2
    SI, NO = R.MODS['sint'], R.MODS['norm']
    t = K.N[v]
    if t[0] != K.MUL:
        yield False
        return
    num, qbase, qn = [], None, 0
    for j in range(2, len(t), 2):
        w = K.N[t[j + 1]]
        if w[0] == K.NUM and not w[2] and w[3] == 1 and w[1] < 0:
            if qbase is not None:
                yield False
                return
            qbase, qn = t[j], -w[1]
        else:
            num.append((t[j], t[j + 1]))
    abc = A.quadratic(qbase, x) if qbase is not None else None
    nv = K.mul_(t[1], num) if num else t[1]
    pq = A.linear(nv, x) if abc is not None else None
    if pq is None or abc[0] == K.ZERO or K.V[abc[0]] or K.V[abc[1]] or K.V[abc[2]]:
        yield False
        return
    a, b, c = abc
    if A.nev(a) < 0:
        qbase, a, b, c = K.neg_(qbase), K.neg_(a), K.neg_(b), K.neg_(c)
        if qn & 1:
            nv, pq = K.neg_(nv), (K.neg_(pq[0]), K.neg_(pq[1]))
    p, q = pq
    disc = NO.normal(K.add_([SI.pw(b, K.TWO), K.mul_(K.num(-4), [(a, K.ONE), (c, K.ONE)])]))
    dv = A.nev(disc)
    dq = K.add_([SI.mul(SI.mul(K.TWO, a), x), b])
    if disc == K.ZERO and p == K.ZERO:
        sq = SI.mul(a, SI.pw(K.add_([x, SI.div(b, SI.mul(K.TWO, a))]), K.TWO))
        rew = SI.mul(nv, SI.pw(sq, K.num(-qn)))
        SI.add(out, 'Complete the square', qbase, sq)
        SI.add(out, 'Rewrite the integral', SI.call('integrate', (v, x)), SI.call('integrate', (rew, x)))
        work += ['I', rew, x, 0]
        yield True
        return
    if dv < 0 and p != K.ZERO:
        al = NO.normal(SI.div(p, SI.mul(K.TWO, a)))
        bt = NO.normal(K.add_([q, K.neg_(SI.mul(al, b))]))
        if bt != K.ZERO:
            SI.prw(out, work, 'Split the numerator', v,
                   K.add_([SI.mul(al, SI.mul(dq, SI.pw(qbase, K.num(-qn)))),
                           SI.mul(bt, SI.pw(qbase, K.num(-qn)))]), x)
            yield True
            return
    if p == K.ZERO and dv < 0 and qn >= 2:
        dn = NO.normal(SI.mul(K.num(qn - 1), K.neg_(disc)))
        trm = NO.normal(SI.div(SI.mul(nv, dq), SI.mul(dn, SI.pw(qbase, K.num(qn - 1)))))
        cf = NO.normal(SI.div(SI.mul(nv, SI.mul(K.TWO, SI.mul(a, K.num(2 * qn - 3)))), dn))
        lo = SI.pw(qbase, K.num(1 - qn))
        SI.add(out, 'Reduction formula', SI.call('integrate', (v, x)),
               K.add_([trm, SI.mul(cf, SI.call('integrate', (lo, x)))]))
        work += ['I', lo, x, 0]
        yield True
        return
    if p == K.ZERO and qn == 1 and (dv < 0 or (dv > 0 and not is_rat_sq(disc))):
        s = NO.normal(K.neg_(disc)) if dv < 0 else disc
        w, ss = SI.fresh(v, used), SI.pw(s, K.HALF)
        u, du = NO.normal(SI.div(dq, ss)), NO.normal(SI.div(SI.mul(K.TWO, a), ss))
        q_ = NO.normal(SI.div(SI.mul(K.TWO, nv), SI.mul(ss, K.add_([SI.pw(w, K.TWO), K.ONE if dv < 0 else K.MONE]))))
        r = yield R.scoped(R.MODS['int'].g_int(q_, w, 1))
        if r is not None and r[1] == K.ZERO:
            if b != K.ZERO:
                k0 = NO.normal(SI.div(s, SI.mul(K.num(4), a)))
                SI.add(out, 'Complete the square', qbase,
                       K.add_([SI.mul(a, SI.pw(K.add_([x, SI.div(b, SI.mul(K.TWO, a))]), K.TWO)),
                               k0 if dv < 0 else K.neg_(k0)]))
            SI.psub(out, work, used, v, x, w, u, du, q_, A.subst(r[0], w, u))
            yield True
            return
    yield False
