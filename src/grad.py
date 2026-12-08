#@L 2
# CVGRAD: vectors, the lists [a,b,c] (DESIGN 11.3): list arithmetic for g_eval, dot, cross, norm,
# and the derivatives grad, div and curl. A pack of its own without DEPS: [1,2]+[3,4] loads no
# other family; what needs the derivative fold or the simplifier loads norm itself.
import node as K
import alg as A
import parse as P
import run as R


def parts(a, n=0):                                              #@L 4
    # The entries of the vector a, n of them if n. A solution list (x=1,x=2) or a list of
    # lists is no vector.
    t = K.N[a]
    if t[0] != K.LST or len(t) < 2:
        raise K.CasError('Expected a vector, e.g. [1,2,3]')
    for c in t[1:]:
        if K.LST <= K.N[c][0] <= K.LE:
            raise K.CasError(K.M_RESULT)
    if n and len(t) != n + 1:
        raise K.CasError('Vectors differ in length')
    return t[1:]


def vec(o, a, b):                                               #@L 3
    # The operator o of g_eval where a or b is a list (a is b for neg and !). Only a sum of two
    # vectors of one length and a vector times or over a scalar have a meaning. [1,2]-[1,2] is
    # [0,0], so this cannot wait for the node constructors, which fold it to 0.
    s = K.MONE
    v = None
    if o == '+' or o == '-':
        u = parts(a)
        v = parts(b, len(u))
    elif o == 'neg':
        u = parts(b)
    else:
        u, s = (a, b) if K.N[a][0] == K.LST else (b, a)
        if o == '*' and K.N[s][0] == K.LST:
            raise K.CasError('Use dot(a,b) or cross(a,b)')
        if o != '*' and (o != '/' or K.N[b][0] == K.LST):
            raise K.CasError('Not defined for vectors')
        if K.EQ <= K.N[s][0] <= K.LE:
            raise K.CasError(K.M_RESULT)
        u = parts(u)
    out = [K.LST]
    for j in range(len(u)):
        if v is None:
            out.append(K.mul_(K.ONE, [(u[j], K.ONE), (s, K.MONE if o == '/' else K.ONE)]))
        else:
            out.append(K.add_([u[j], v[j] if o == '+' else K.neg_(v[j])]))
    return K.mk(tuple(out))


def g_apply(it, args, ctx):                                     #@L 2
    # The command item it of g_eval on every entry of the list args[0]: x*[1,2] is [x,2*x] before
    # integrate sees it, and the strategies know no lists.
    out = [K.LST]
    for c in K.N[args[0]][1:]:
        code = [('', c)]
        for a in args[1:]:
            code.append(('', a))
        code.append(it)
        c = yield P.g_eval(code, ctx)
        if c is None:
            return
        out.append(c)
    yield K.mk(tuple(out))


def g_fin(r):                                                   #@L 2
    # r simplified if it has a symbol; numbers are exact as built, and load nothing.
    for n in A.postorder(r):
        if K.N[n][0] == K.SYM:
            s = yield R.need('norm').g_autosimp(r)
            if s is not None:
                r = s
            break
    yield r


def g_dot(args, ctx):                                           #@L 2
    # The sum of a_i*b_i, without conjugates.
    u = parts(args[0])
    v = parts(args[1], len(u))
    out = []
    for j in range(len(u)):
        out.append(K.mul_(K.ONE, [(u[j], K.ONE), (v[j], K.ONE)]))
    yield (yield g_fin(K.add_(out)))


def g_norm(args, ctx):                                          #@L 2
    # The root of the sum of abs(a_i)^2: norm([i,1]) is sqrt(2), not 0.
    out = []
    for c in parts(args[0]):
        out.append(K.mul_(K.ONE, [(K.fn_(K.ABS, c), K.TWO)]))
    r = yield g_fin(K.add_(out))
    yield (yield g_fin(K.mul_(K.ONE, [(r, K.HALF)])))


def g_cross(args, ctx):                                         #@L 2
    u = parts(args[0])
    v = parts(args[1], len(u))
    if len(u) != 3:
        raise K.CasError('Needs 3 entries')
    out = [K.LST]
    for j in (1, 2, 0):
        k = (j + 1) % 3
        out.append(K.add_([K.mul_(K.ONE, [(u[j], K.ONE), (v[k], K.ONE)]),
                           K.mul_(K.MONE, [(u[k], K.ONE), (v[j], K.ONE)])]))
    yield (yield g_fin(K.mk(tuple(out))))


def coords(args, n, xs):                                        #@L 3
    # The variables of grad (n 0), or of div and curl for a field of n entries. Not given: xs, the
    # symbols of the expression in name order. A field with fewer symbols than entries or with
    # parameters ([a*x,2]) would pair the wrong ones: x,y,z in this order if it has no other
    # symbol, its own n symbols if none is x, y or z, else the user must say.
    if len(args) > 1:
        t = K.N[args[1]]
        xs = t[1:]
        bad = t[0] != K.LST or n and len(xs) != n
        for j in range(len(xs)):
            if not bad and (K.N[xs[j]][0] != K.SYM or n and xs[j] in xs[:j]):
                bad = True
        if bad:
            raise K.CasError(R.MODS['diff'].M_ARG)
    elif n:
        std = (K.sym('x'), K.sym('y'), K.sym('z'))
        a = b = 0
        for x in xs:
            a += x in std[:n]
            b += x in std
        if n < 4 and a == len(xs):
            return std[:n]
        if b or len(xs) != n:
            raise K.CasError('Which variables? Add [x,y,z]')
    return xs


def g_grad(args, ctx):                                          #@L 2
    DF = R.need('diff')
    out = [K.LST]
    for x in coords(args, 0, DF.variables(args[0])):
        out.append((yield DF.g_deriv(args[0], x)))
    yield (yield g_fin(K.mk(tuple(out))))


def g_div(args, ctx):                                           #@L 2
    DF = R.need('diff')
    u = parts(args[0])
    xs = coords(args, len(u), DF.variables(args[0]))
    out = []
    for j in range(len(u)):
        out.append((yield DF.g_deriv(u[j], xs[j])))
    yield (yield g_fin(K.add_(out)))


def g_curl(args, ctx):                                          #@L 2
    # The cross product of (d/dx, d/dy, d/dz) and the field.
    DF = R.need('diff')
    u = parts(args[0])
    if len(u) != 3:
        raise K.CasError('Needs 3 entries')
    xs = coords(args, 3, DF.variables(args[0]))
    out = [K.LST]
    for j in (1, 2, 0):
        k = (j + 1) % 3
        a = yield DF.g_deriv(u[k], xs[j])
        b = yield DF.g_deriv(u[j], xs[k])
        out.append(K.add_([a, K.neg_(b)]))
    yield (yield g_fin(K.mk(tuple(out))))
