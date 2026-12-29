#@L 2
# Definite integration helper family.
import math
import node as K
import alg as A
import run as R

# Positive and negative abscissae, with weights, on [-1,1].
G6 = ((-.9324695142031521,.1713244923791704),(-.6612093864662645,.3607615730481386),(-.2386191860831969,.4679139345726910),(.2386191860831969,.4679139345726910),(.6612093864662645,.3607615730481386),(.9324695142031521,.1713244923791704)) #@float-ok
G10 = ((-.9739065285171717,.0666713443086881),(-.8650633666889845,.1494513491505806),(-.6794095682990244,.2190863625159820),(-.4333953941292472,.2692667193099963),(-.1488743389816312,.2955242247147529),(.1488743389816312,.2955242247147529),(.4333953941292472,.2692667193099963),(.6794095682990244,.2190863625159820),(.8650633666889845,.1494513491505806),(.9739065285171717,.0666713443086881)) #@float-ok

def number(e):                                                #@L 3
    if e == K.OO:
        return float('inf')
    if K.isninf(e):
        return -float('inf')
    if K.V[e]:
        return None
    try:
        v = A.nrun(A.nprog(e, ()), ())
        if type(v) is complex:
            return v.real if not v.imag else None
        return v
    except K.CasSoft:
        return None



def sample(program, z, dz, a, b, mode):                        #@L 3
    if mode == 0:
        x = (a + b) * 0.5 + (b - a) * 0.5 * z
        jac = (b - a) * 0.5
        if x <= a or x >= b:
            return 0.0
    elif mode == 1:
        x, jac = a + (1 + z) / (1 - z), 2 / (1 - z) ** 2
    elif mode == 2:
        x, jac = b - (1 - z) / (1 + z), 2 / (1 + z) ** 2
    else:
        x, jac = z / (1 - z*z), (1 + z*z) / (1 - z*z) ** 2
    try:
        value = A.nrun(program, (x,))
        if A.LEFTREAL[0]:
            return None
        if type(value) is complex:
            if abs(value.imag) > 1e-12:
                return None
            value = value.real
        result = value * jac * dz
        return result if -1e300 < result < 1e300 else None
    except K.CasSoft:
        return None



def g_quad(f, x, a, b, budget=R.MODS['def'].MAXEVAL, zero=False):            #@L 2
    # zero: f may vanish here (a piece between two jumps): all-zero samples are then evidence.
    lo, hi = number(a), number(b)
    if lo is None or hi is None:
        yield None
        return
    direction = 1
    if lo > hi:
        lo, hi, direction = hi, lo, -1
    if lo == hi:
        yield K.ZERO
        return
    mode = (2 if lo == -float('inf') else 0) + (1 if hi == float('inf') else 0)
    try:
        program = A.nprog(f, (x,))
    except K.CasSoft:
        yield None
        return
    # Each level halves h, so its new nodes are the odd multiples of h and a running sum carries
    # the rest: no table of samples, whose boxed floats would shred the heap (FASTBOOT.md).
    count = 0
    largest = 0.0
    previous = first = None
    total = 0.0
    for level in range(R.MODS['def'].MAXLEVEL + 1):
        h = 0.5 ** level
        last = int(3.5 / h)
        for j in range(-last | 1, last + 1, 2) if level else range(-last, last + 1):
            if count >= budget:
                yield None
                return
            t = j * h
            et = math.exp(t)
            u = math.pi * 0.25 * (et - 1 / et)
            q = math.exp(-2 * abs(u))
            z = (1 - q) / (1 + q)
            if u < 0:
                z = -z
            if abs(z) >= 1.0:
                continue
            dz = math.pi * (et + 1 / et) * q / (1 + q) ** 2
            value = sample(program, z, dz, lo, hi, mode)
            count += 1
            if count % 64 == 0:
                yield R.TICK
            if value is None:
                yield None
                return
            total += value
            largest = max(largest, abs(value))
            if first is None:
                first = abs(value)
        current = total * h
        # The outermost samples of a level: at an endpoint singularity they have not decayed
        # (the nodes that round to the endpoint are skipped), and what is cut off there is of
        # their size. The answer keeps only the digits above it (1.04719755530957 was good
        # to 8); a smooth integrand's outermost samples are below the last digit.
        edge = (first + abs(value)) * h
        first = None
        if previous is not None and level >= 2 and abs(current - previous) <= R.MODS['def'].QTOL * (1 + abs(current)):
            if largest < 1e-14 and not zero:
                yield None             # no sampled evidence: a narrow peak may be missed
                return
            k = 0
            while k < 15 and edge < abs(current):
                edge *= 10.0
                k += 1
            yield K.flt(direction * (float(('%%.%dg' % k) % current) if k else current))
            return
        previous = current
        yield R.TICK
    yield None


def g_double(inner, x, a, b):                                  #@L 2
    t = K.N[inner]
    if t[0] != K.CALL or len(t) != 6 or K.N[t[1]] != (K.SYM, 'integrate'):
        yield None
        return
    f, y, c, d = t[2:]
    lo, hi = number(a), number(b)
    if K.N[y][0] != K.SYM or x == y or lo is None or hi is None or not -1e200 < lo < 1e200 or not -1e200 < hi < 1e200:
        yield None
        return
    try:
        program, lower, upper = A.nprog(f, (x, y)), A.nprog(c, (x,)), A.nprog(d, (x,))
        previous = None
        for rule in (G6, G10):
            total = 0.0
            for z, w in rule:
                xv = (lo + hi + (hi - lo) * z) * 0.5
                ys = []
                for pr in (lower, upper):
                    v = A.nrun(pr, (xv,))
                    if A.LEFTREAL[0] or type(v) is complex or not -1e200 < v < 1e200:
                        raise K.Undefined()
                    ys.append(v)
                yl, yh = ys
                half = (yh - yl) * 0.5
                if half == 0.0:
                    continue
                for v, weight in rule:
                    value = A.nrun(program, (xv, (yl + yh) * 0.5 + half * v))
                    if A.LEFTREAL[0] or type(value) is complex or not -1e300 < value < 1e300:
                        raise K.Undefined()
                    total += w * weight * value * half * (hi - lo) * 0.5
                yield R.TICK
            if previous is not None and abs(total - previous) <= R.MODS['def'].QTOL * (1 + abs(total)) and max(abs(previous), abs(total)) > 1e-14:
                yield K.flt(total)
                return
            previous = total
    except K.CasSoft:
        pass
    yield None


def g_zeros(signs, x, lo, hi, kinks):                         #@L 2
    """The exact zeros of the insides of the abs nodes; None unless they account for every sign
    change found by the scan (the solver lists one period of a trigonometric equation)."""
    out = ()
    for s, u in signs:
        out += yield R.MODS['defc'].g_points(K.fn_(K.LN, u), x, lo, hi, False)
    for k in kinks:
        v = number(k)
        for p in out:
            if abs(number(p) - v) <= 1e-9 * (hi - lo):
                break
        else:
            out = None
            break
    yield out


def g_variants(F, signs):                                     #@L 2
    """F with every choice of the signs."""
    out = [F]
    for s, u in signs:
        for G in out[:]:
            out.append(A.subst(G, s, K.MONE))
        for j in range(len(out) // 2):
            out[j] = A.subst(out[j], s, K.ONE)
    yield out


def g_branch(F, signs, x, a, b):                              #@L 2
    """F with the signs that hold between a and b."""
    v = (number(a) + number(b)) * 0.5
    for s, u in signs:
        F = A.subst(F, s, K.ONE if A.nrun(A.nprog(u, (x,)), (v,)) > 0 else K.MONE)
    yield F
