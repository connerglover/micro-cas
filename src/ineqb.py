#@L 2
# Inequalities, part b: the requirements of a relation (see ineq). Its runtime key is
# 'range', a name that the packs intern already (docs/notes/STEPS.md, the name pool).
# The constructors cancel factors and undo functions as they build the relation: the domain of
# what was typed is read from its code (g_typed): (x-2)/(x-2)>0, sqrt(x)^2<4, e^ln(x)<2.
import node as K
import alg as A
import parse as P
import run as R


def reqs(e, x, cs):                                             #@L 3
    # the requirements of e (a relation or not) into cs, inner ones first; a soft failure for
    # what has none
    for m in A.postorder(e):
        t = K.N[m]
        o = t[0]
        ps = []
        ok = o == K.ADD or o == K.MUL or K.NE <= o <= K.LE or K.ATAN <= o <= K.ABS
        if o < K.COMP:
            ok = m == x or m == K.PI or m == K.E or o <= K.FLT and not t[2]
        elif o == K.ABS or o == K.LN:
            ps.append((t[1], 0 if o == K.ABS else 2))
        elif o == K.MUL:
            for j in range(2, len(t), 2):
                w = K.N[t[j + 1]]
                if w[0] != K.NUM:                   # not x^x, x^pi, (-2)^x
                    ok = ok and K.csign(t[j]) > 0
                elif not w[3] & 1:
                    ps.append((t[j], 2 if w[1] < 0 else 3))
                elif w[1] < 0:                      # an odd root is real everywhere (6.2)
                    ps.append((t[j], 1))
        if not ok:
            raise K.CasSoft(R.MODS['solve'].M_CANT)
        cs.extend(ps)
    st = [e] if K.NE <= K.N[e][0] <= K.LE else []
    while st:                               # a<b<c is (a<b)<c, and c>b>a is a<(b<c)
        o, a, b = K.N[st.pop()]
        if K.LT <= K.N[a][0] <= K.LE:
            st.append(a)
            a = K.N[a][2]
        elif K.LT <= K.N[b][0] <= K.LE:
            st.append(b)
            b = K.N[b][1]
        cs.append((K.add_([b, K.neg_(a)]), o - K.LT + 2))


def g_defined(xs, ss, deg):                                     #@L 2
    # the solutions ss (value tuples of xs) of an equation or a system at which every quotient,
    # power and function typed inside solve( has a real value
    cs = []
    r = yield g_typed(None, deg, cs)
    if r is None:
        yield ss
        return
    out = []
    for s in ss:
        ok = 1
        for e, o in cs:
            t = K.N[e]                  # d: what must not be zero, a divisor or the u of ln(u)
            d = e if o == '/' else t[1] if t[0] == K.LN else R.MODS['solve'].nd(e)[1]
            try:
                v = A.subst(e, xs, s) and A.subst(d, xs, s)
            except K.CasSoft:
                v = K.UNDEF
            if v == K.UNDEF or not R.MODS['solvee'].realat((e,), xs, s):
                ok = 0
            elif K.V[v]:
                ok = R.MODS['norm'].normal(v) != K.ZERO
            elif R.MODS['solved'].nchk(d, xs, s):
                ok = R.MODS['solved'].rform(v) != 1 and (
                    yield R.MODS['normb'].g_iszero(v)) == A.NO
            if not ok:
                break
        if ok:
            out.append(s)
    yield out


def g_typed(x, deg, cs):                                        #@L 2
    # the domain of every quotient, power and function typed inside solve( into cs: each is
    # built on its own (R.CTX is the code of the line). Yields the kinds of its relations: 1 for
    # > and >=, 2 for < <= !=, 4 for =. What other commands hold has no say: diff(1/x,x).
    # With no x (g_defined), cs gets the pairs (built, its operator) that are not constant.
    c = []
    st = []                                 # the start in c of each operand
    ps = []                                 # (start, end, operator) of what is to be built
    fs = []
    for it in R.CTX or ():
        k = it[0]
        if k == 'P':
            continue
        o = it[1]
        n = it[2] if k == 'F' else o if k == 'L' else 0
        if k == 'o':
            n = 1 if o == 'neg' or o == '!' or o == "'" else 2
        elif k == 'n' and type(o) is float:
            o = K.N[P.exact(o)]
            it = (k, (o[1], o[3]))
        i = st[len(st) - n] if n else len(c)
        j = st[-1] if n else i
        del st[len(st) - n:]
        st.append(i)
        c.append(it)
        if k == 'F' and R.ALIAS.get(o, o) in R.CMDS:
            j = 0
            while j < len(ps) and ps[j][0] < i:
                j += 1
            if R.ALIAS.get(o, o) == 'solve':
                fs.append(ps[j:])
            del ps[j:]
        elif k == 'F' or o in P.RELOPS or o == '^' or o == '|':
            ps.append((i, len(c), o))
        elif o == '/':
            ps.append((j, len(c) - 1, o))
    w = 0
    for ps in fs:
        for i, j, o in ps:
            if o in P.RELOPS:
                w |= 4 if o == '=' else 1 if o[0] == '>' else 2
    if x is None:
        w = 0
        if len(fs) > 1:                     # shortcut: which solve( is this? unchecked, until
            fs = ()                         # two on a line matter
    if w == 4:                              # equations only: sin(x)^2 = sin(x)^2 has no say here
        yield w
        return
    for i, j, o in (fs[0] if fs else ()):
        if o in P.RELOPS:
            continue
        if o == '|':                        # its domain is not in terms of x
            if x is None:
                continue
            raise K.CasSoft(R.MODS['solve'].M_CANT)
        e = yield P.g_eval(c[i:j], [deg, None, 0, 1])
        if e is None:
            return
        if x is None:
            if K.V[e]:
                cs.append((e, o))
            continue
        for it in c[i:j]:                   # log(x,x) is 1, which shows no domain
            if o == 'log' and it[1] == K.N[x][1] and K.free_of(e, x):
                w = 3
        if not K.free_of(e, x):
            reqs(e if o != '/' else K.mul_(K.ONE, [(e, K.MONE)]), x, cs)
    if len(fs) > 1 or w == 3:               # which solve( is this? 1<x>3 is built as 3<(1<x)
        raise K.CasSoft(R.MODS['solve'].M_CANT)
    yield w
