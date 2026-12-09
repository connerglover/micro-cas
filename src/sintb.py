#@L 2
# sint family: integration by parts, polynomial division and rational quadratic proof steps.
# Never invokes g_int/int2b/int3/fact while this pack is live so peak RAM stays minimal.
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
    SI, (ua, vb) = R.MODS['sint'], pvars(f, x)
    SI.add(out, 'Choose parts', K.UNDEF, SI.pair(ua, u, SI.call('diff', (vb, x)), dv))
    SI.add(out, 'Differentiate and integrate', K.UNDEF, SI.pair(SI.call('diff', (ua, x)), du, vb, vp))
    rhs, (c, r0) = SI.mul(u, vp), A.split_const(rest, x)
    if rest != K.ZERO:
        rhs = K.add_([rhs, K.mul_(K.neg_(c), [(SI.call('integrate', (r0, x)), K.ONE)])])
        work += ['I', r0, x, 0]
    SI.add(out, 'Integration by parts', SI.call('integrate', (f, x)), rhs)


def g_ibp(v, x, out, work):                                     #@L 2
    SI, IN, DF, NO = R.MODS['sint'], R.MODS['int'], R.MODS['diff'], R.MODS['norm']
    ps = K.N[v][2:] if K.N[v][0] == K.MUL else (v, K.ONE)
    for j in range(0, len(ps), 2):
        b, p, w = ps[j], ps[j + 1], K.N[ps[j + 1]]
        if K.N[b][0] in (K.LN, K.ASIN, K.ACOS, K.ATAN) and w[0] == K.NUM and not w[2] and w[3] == 1 and 1 <= w[1] <= 4:
            u = SI.pw(b, p)
            dv = NO.normal(SI.div(v, u))
            vp = IN.scale(dv, x) if K.free_of(dv, x) else None
            if vp is None:
                c0, d0 = A.split_const(dv, x)
                td = K.N[d0]
                if d0 == x or td[0] == K.MUL and td[1] == K.ONE and len(td) == 4 and td[2] == x and td[3] != K.MONE and K.free_of(td[3], x):
                    np = K.add_([K.ONE if d0 == x else td[3], K.ONE])
                    vp = IN.scale(c0, SI.div(SI.pw(x, np), np))
                else:
                    r0 = yield R.scoped(IN.g_table(d0, x, 0))
                    vp = IN.scale(c0, r0[0]) if r0 is not None else None
            if vp is not None:
                du = yield R.scoped(DF.g_deriv(u, x))
                rest = NO.normal(SI.mul(vp, du))
                if rest != v:
                    emit_ibp(out, work, v, x, u, dv, du, vp, rest)
                    yield True
                    return
    ex, trig, oth, poly = None, None, None, []
    for j in range(0, len(ps), 2):
        b, p, tb = ps[j], ps[j + 1], K.N[ps[j]]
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
        v1, du1 = SI.div(ex, A.linear(K.N[ex][3], x)[0]), (yield R.scoped(DF.g_deriv(trig, x)))
        k1, f2 = A.split_const(NO.normal(SI.mul(v1, du1)), x)
        t2 = NO.normal(SI.div(f2, ex))
        k2, f3 = A.split_const(NO.normal(SI.mul(v1, (yield R.scoped(DF.g_deriv(t2, x))))), x)
        if f3 == v:
            ua, vb = pvars(v, x)
            i1, i2 = SI.call('integrate', (v, x)), SI.call('integrate', (f2, x))
            SI.add(out, 'Choose parts', K.UNDEF, SI.pair(ua, trig, SI.call('diff', (vb, x)), ex))
            SI.add(out, 'Integration by parts', i1, K.add_([SI.mul(trig, v1), K.mul_(K.neg_(k1), [(i2, K.ONE)])]))
            SI.add(out, 'Choose parts', K.UNDEF, SI.pair(ua, t2, SI.call('diff', (vb, x)), ex))
            SI.add(out, 'Integration by parts', i2, K.add_([SI.mul(t2, v1), K.mul_(K.neg_(k2), [(i1, K.ONE)])]))
            alg, kk = NO.normal(K.add_([SI.mul(trig, v1), K.neg_(SI.mul(k1, SI.mul(t2, v1)))])), NO.normal(SI.mul(k1, k2))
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
            du = yield R.scoped(DF.g_deriv(P_, x))
            if ex is not None and trig is not None:
                a0, (op, ang) = A.linear(K.N[ex][3], x)[0], K.N[trig]
                b0, sn, cs = A.linear(ang, x)[0], K.fn_(K.SIN, ang), K.fn_(K.COS, ang)
                nm = K.add_([SI.mul(a0, sn), K.neg_(SI.mul(b0, cs))]) if op == K.SIN else K.add_([SI.mul(a0, cs), SI.mul(b0, sn)])
                vp = NO.normal(SI.div(SI.mul(ex, nm), K.add_([SI.pw(a0, K.TWO), SI.pw(b0, K.TWO)])))
            elif ex is not None:
                vp = SI.div(ex, A.linear(K.N[ex][3], x)[0])
            else:
                op, ang = K.N[trig if trig is not None else K.N[oth][2] if K.N[oth][0] == K.MUL else oth]
                vp = SI.div(K.neg_(K.fn_(K.COS, ang)) if op == K.SIN else K.fn_(K.SIN, ang) if op == K.COS else
                            K.fn_(K.COSH, ang) if op == K.SINH else K.fn_(K.SINH, ang) if op == K.COSH else
                            K.fn_(K.TAN, ang) if op == K.SEC else K.neg_(K.fn_(K.COT, ang)), A.linear(ang, x)[0])
            emit_ibp(out, work, v, x, P_, dv, du, vp, NO.normal(SI.mul(vp, du)))
            yield True
            return
    # not for a rational function: parts lead from x/(x^2+5*x+6) back to it, for ever
    for j in range(0, len(ps), 2) if R.MODS['normc'].kinds(v) & 2 else ():
        if ps[j] == x and ps[j + 1] == K.ONE:
            dv = NO.normal(SI.div(v, x))
            td = K.N[dv]
            if not (td[0] == K.MUL and len(td) == 4 and K.N[td[3]][0] == K.NUM and K.N[td[3]][3] == 2):
                r0 = yield R.scoped(IN.g_table(dv, x, 0))
                if r0 is not None:
                    emit_ibp(out, work, v, x, x, dv, K.ONE, r0[0], NO.normal(r0[0]))
                    yield True
                    return
    yield False


def pdiv(nv, dv, x):                                            #@L 4
    PO, ds = R.MODS['poly'], []
    for e in (nv, dv):
        pc = A.pco(e, x, 12)
        if pc is None:
            return None
        p, den = [], 1
        for ts in pc:
            u = K.Q0
            for t0, k0 in ts:
                if t0 != K.ONE or k0[0] != K.NUM or k0[2]:
                    return None
                u = K.nadd(u, k0)
            g = PO.pcont([den, u[3]])
            for i in range(len(p)) if u[3] != g else ():
                p[i] *= u[3] // g
            den = den * u[3] // g
            p.append(u[1] * (den // u[3]))
        ds.append((p, den))
    b = PO.padd([], ds[1][0], ds[0][1])
    qp, rp, m = PO.pdivrem(PO.padd([], ds[0][0], ds[1][1]), b) if b else ([], [], 1)
    if not qp:
        return None
    qs, rs = [], []
    for arr, out, d0 in ((qp, qs, m), (rp, rs, m * ds[0][1] * ds[1][1])):
        for j in range(len(arr)):
            if arr[j]:
                out.append(K.mul_(K.num(arr[j], 0, d0), [(x, K.num(j))]))
    return K.add_(qs + ([K.mul_(K.ONE, [(K.add_(rs), K.ONE), (dv, K.MONE)])] if rs else []))


def g_quad(v, x, used, out, work):                              #@L 2
    SI, NO = R.MODS['sint'], R.MODS['norm']
    t, num, qbase, qn = K.N[v], [], None, 0
    for j in range(2, len(t), 2) if t[0] == K.MUL else ():
        w = K.N[t[j + 1]]
        if w[0] == K.NUM and not w[2] and w[3] == 1 and w[1] < 0:
            qbase, qn = (None, -1) if qn else (t[j], -w[1])
        else:
            num.append((t[j], t[j + 1]))
    if qbase is None or qn < 0:
        yield False
        return
    nv = K.mul_(t[1], num) if num else t[1]
    rw = pdiv(nv, qbase, x) if qn == 1 and A.degree(nv, x) >= A.degree(qbase, x) >= 1 else None
    if rw is not None:
        SI.prw(out, work, 'Polynomial division', v, rw, x)
        yield True
        return
    abc = A.quadratic(qbase, x)
    pq = A.linear(nv, x) if abc is not None else None
    if pq is None or abc[0] == K.ZERO or K.V[abc[0]] or K.V[abc[1]] or K.V[abc[2]]:
        yield False
        return
    a, b, c, p, q = abc[0], abc[1], abc[2], pq[0], pq[1]
    if A.nev(a) < 0:
        qbase, a, b, c = K.neg_(qbase), K.neg_(a), K.neg_(b), K.neg_(c)
        nv, p, q = (K.neg_(nv), K.neg_(p), K.neg_(q)) if qn & 1 else (nv, p, q)
    disc = NO.normal(K.add_([SI.pw(b, K.TWO), K.mul_(K.num(-4), [(a, K.ONE), (c, K.ONE)])]))
    dv, dq = A.nev(disc), K.add_([SI.mul(SI.mul(K.TWO, a), x), b])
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
                   K.add_([SI.mul(al, SI.mul(dq, SI.pw(qbase, K.num(-qn)))), SI.mul(bt, SI.pw(qbase, K.num(-qn)))]), x)
            yield True
            return
    if p == K.ZERO and dv < 0 and qn >= 2:
        dn, lo = NO.normal(SI.mul(K.num(qn - 1), K.neg_(disc))), SI.pw(qbase, K.num(1 - qn))
        trm = NO.normal(SI.div(SI.mul(nv, dq), SI.mul(dn, SI.pw(qbase, K.num(qn - 1)))))
        cf = NO.normal(SI.div(SI.mul(nv, SI.mul(K.TWO, SI.mul(a, K.num(2 * qn - 3)))), dn))
        SI.add(out, 'Reduction formula', SI.call('integrate', (v, x)), K.add_([trm, SI.mul(cf, SI.call('integrate', (lo, x)))]))
        work += ['I', lo, x, 0]
        yield True
        return
    td = K.N[disc]
    rsq = td[0] == K.NUM and not td[2] and td[1] > 0 and int(td[1] ** 0.5 + 0.5) ** 2 == td[1] and int(td[3] ** 0.5 + 0.5) ** 2 == td[3]  #@float-ok
    if p == K.ZERO and qn == 1 and (dv < 0 or (dv > 0 and not rsq)):
        s = NO.normal(K.neg_(disc)) if dv < 0 else disc
        w, ss = SI.fresh(v, used), SI.pw(s, K.HALF)
        u, du = NO.normal(SI.div(dq, ss)), NO.normal(SI.div(SI.mul(K.TWO, a), ss))
        q_ = NO.normal(SI.div(SI.mul(K.TWO, nv), SI.mul(ss, K.add_([SI.pw(w, K.TWO), K.ONE if dv < 0 else K.MONE]))))
        prim = K.fn_(K.ATAN, u) if dv < 0 else K.mul_(K.HALF, [(K.fn_(K.LN, K.fn_(K.ABS, SI.div(K.add_([u, K.MONE]), K.add_([u, K.ONE])))), K.ONE)])
        if b != K.ZERO:
            k0 = NO.normal(SI.div(s, SI.mul(K.num(4), a)))
            SI.add(out, 'Complete the square', qbase, K.add_([SI.mul(a, SI.pw(K.add_([x, SI.div(b, SI.mul(K.TWO, a))]), K.TWO)), k0 if dv < 0 else K.neg_(k0)]))
        SI.psub(out, work, used, v, x, w, u, du, q_, NO.normal(SI.div(SI.mul(SI.mul(K.TWO, nv), prim), ss)))
        yield True
        return
    yield False
