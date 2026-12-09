#@L 2
# The everyday functions of numbers (docs/notes/EVERYDAY.md): gcd lcm mod nCr nPr min max round
# re im conj arg. parse.EV names them all in one string (no row of run.CMDS and no string constant
# here spells one: each would be an interned name); the letter after a name is the case of g_fun.
# The answers are ordinary expressions (floor, abs, factorials), never a call that a later
# substitution would leave standing, so sums, derivatives and definitions work with them.
import node as K
import parse as P
import run as R

# the floor of a constant at a jump, or of one with more digits than a double: its formula would
# be right, but the decimal shown with it would not (mod(10^20*pi,1) read 0)
M_GAP = ': not enough digits to decide'


def g_fun(f, a, ctx):                                           #@L 2
    """The function f of parse.EV with the evaluated arguments a."""
    N = K.N
    M = R.MODS['imag']
    k = ord(P.EV[P.EV.find(' ' + f + ':') + len(f) + 2]) - 97   # 0 gcd lcm mod nCr nPr 5 min max
    n = len(a)                                                  # round 8 re im conj arg
    if (k < 2 or k == 5 or k == 6) and n == 1 and N[a[0]][0] == K.LST:
        a = N[a[0]][1:]                 # one list: gcd([12,18,30])
        n = 2 if len(a) else 0
    if k > 7 and n != 1 or k == 7 and not 0 < n < 3 or k < 7 and n < 2 or 1 < k < 5 and n != 2:
        raise K.CasError(P.M_ARGS)
    for x in a:
        K.chk(x)
        if x == K.UNDEF:
            raise K.Undefined()
    if k > 7:
        p = yield M.g_parts(a[0])
        if p is None:
            raise K.CasError(f + ' needs the form a+b*i')
        if k < 10:
            r = p[k - 8]
        elif k == 10:
            r = K.add_([p[0], K.mul_(K.nneg(N[K.I]), [(p[1], K.ONE)])])
        else:
            if p[0] == K.ZERO and p[1] == K.ZERO:
                raise K.Undefined()
            r = yield M.g_arg(p[0], p[1])
            if r is None:
                raise K.CasError(f + ' needs a known sign')
            if ctx[P.X_DEG]:
                r = K.mul_(P.R180, [(r, K.ONE), (K.PI, K.MONE)])
        yield r
        return
    b = []                              # the arguments; a constant must be a real number
    for x in a:
        t = N[x]
        if k < 2 or (k == 3 or k == 4) and not K.V[x]:
            if t[0] != K.NUM or t[2] or t[3] != 1 or k > 2 and t[1] < 0:
                raise K.CasError(f + (' needs integers' if k < 2 else ' needs integers >= 0'))
        elif not ((k == 5 or k == 6) and (x == K.OO or K.isninf(x))):
            p = yield M.g_parts(x)
            if t[0] == K.LST or K.EQ <= t[0] <= K.LE or (
                    not K.V[x] if p is None else p[1] != K.ZERO):
                raise K.CasError(f + ' needs real numbers')
            if p is not None and not K.V[x]:
                x = p[0]
        b.append(x)
    r = b[0]
    if k < 2:
        r = abs(N[r][1])
        for x in b[1:]:
            x = abs(N[x][1])
            p, q = r, x
            while q:
                p, q = q, p % q
            r = p if not k else r * x // p if p else 0
        r = K.num(r)
    elif k == 2:                        # x-y*floor(x/y): the sign of y (TI-Nspire mod)
        if b[1] == K.ZERO:
            raise K.Undefined()
        x = M.mul(r, b[1], K.MONE)
        q = M.nv(x, 1)
        if q is None and not K.V[x]:
            raise K.CasError(f + M_GAP)
        x = K.fn_(K.FLOOR, x) if q is None else K.num(q)
        r = K.add_([r, K.neg_(M.mul(b[1], x))])
        if q is not None and abs(q) > 10 ** 6 and N[r][0] != K.NUM and not K.V[r]:
            raise K.CasError(f + M_GAP)     # 10^12-318309886183*pi: 5 digits of its decimal hold
    elif k < 5:
        x = b[1]
        q = N[x]
        if N[r][0] == K.NUM and q[0] == K.NUM:
            n = N[r][1]
            q = q[1]
            r = 0
            if q <= n:
                if k == 3 and 2 * q > n:
                    q = n - q
                if q > 2000 or q * 4 * len('%x' % n) > K.MAXBITS:
                    raise K.CasError(K.M_BIG)
                r = 1
                for j in range(q):      # each quotient is exact: r is a binomial coefficient
                    r = r * (n - j)
                    if k == 3:
                        r //= j + 1
            r = K.num(r)
        elif q[0] == K.NUM and q[1] < 9:    # n*(n-1)*.../k!
            ps = []
            n = 1
            for j in range(q[1]):
                ps.append((K.add_([r, K.num(-j)]), K.ONE))
                n *= j + 1
            r = K.mul_(K.num(1, 0, n if k == 3 else 1), ps)
        else:                           # n!/((n-k)!*k!)
            ps = [(K.fn_(K.FACT, r), K.ONE), (K.fn_(K.FACT, K.add_([r, K.neg_(x)])), K.MONE)]
            if k == 3:
                ps.append((K.fn_(K.FACT, x), K.MONE))
            r = K.mul_(K.ONE, ps)
    elif k < 7:
        for x in b[1:]:
            if r == x:
                continue
            if r == K.OO or K.isninf(x):
                q = 1
            elif x == K.OO or K.isninf(r):
                q = -1
            else:
                p = K.add_([r, K.neg_(x)])
                q = M.nv(p, 0)
            if q is None:               # (r+x+abs(r-x))/2, at every real point
                p = K.fn_(K.ABS, p)
                r = K.add_([M.mul(K.HALF, r), M.mul(K.HALF, x),
                            M.mul(K.HALF, p if k == 6 else K.neg_(p))])
            elif q < 0 if k == 6 else q > 0:
                r = x
    else:                               # sign(x)*floor(abs(x)*10^d+1/2)/10^d: halves away from 0
        d = 0
        if n == 2:
            t = N[b[1]]
            if t[0] != K.NUM or t[3] != 1 or not -10 < t[1] < 10:
                raise K.CasError(f + ': places from -9 to 9')
            d = t[1]
        t = K.npowi(N[K.TEN], d)
        p = M.nv(r, 0)
        x = K.fn_(K.ABS, r) if p is None else r if p > 0 else K.neg_(r)
        x = K.add_([K.mul_(t, [(x, K.ONE)]), K.HALF])
        q = M.nv(x, 1)
        if q is None and not K.V[x] and M.nv(K.add_([x, K.num(-10 ** 11)]), 0) != 1:
            raise K.CasError(f + M_GAP)     # above 1e11 the jump is past the digits shown
        x = K.fn_(K.FLOOR, x) if q is None else K.num(q)
        p = K.fn_(K.SIGN, r) if p is None else K.num(p)
        r = K.mul_(K.ninv(t), [(p, K.ONE), (x, K.ONE)])
        t = N[r]
        if t[0] == K.NUM and t[3] != 1:
            ctx[P.X_APPROX] = 1         # 0.67: a decimal, as if typed (DESIGN 6.3)
    yield r
