"""solve() of an inequality in one variable (src/ineq.py; DESIGN 11.2).

The answers are checked by an evaluator of this file (60-digit mpmath values, zero below
1e-50, the real domain enforced), which shares no code with the engine: the typed inequality
and the printed answer must agree at every endpoint, just beside it, and on a dense grid.
"""
import operator
import random
import re

import mpmath
import pytest

import node as K
import parse as P
import run as R

from test_solve import ans, go, msg, sess  # noqa: F401 - the session fixture is autouse

REL = {'<': operator.lt, '<=': operator.le, '>': operator.gt, '>=': operator.ge,
       '=': operator.eq, '!=': operator.ne}
TINY = mpmath.mpf(10) ** -50
NOSOL = 'No solution'
EVERY = 'Every x is a solution'
CANT = 'Cannot solve'


# -- the independent evaluator ---------------------------------------------------------------------

class Gone(Exception):
    """Outside the real domain."""


class V:
    """A real number of 60 digits, exact zero below TINY."""
    def __init__(self, v):
        v = mpmath.mpf(v)
        self.v = mpmath.mpf(0) if abs(v) < TINY else v

    def __add__(self, o):
        return V(self.v + o.v)

    def __sub__(self, o):
        return V(self.v - o.v)

    def __mul__(self, o):
        return V(self.v * o.v)

    def __neg__(self):
        return V(-self.v)

    def __truediv__(self, o):
        if not o.v:
            raise Gone()
        return V(self.v / o.v)

    def __pow__(self, o):
        if o.v < 0 and not self.v or self.v < 0 and o.v != int(o.v):
            raise Gone()
        return V(self.v ** (int(o.v) if o.v == int(o.v) else o.v))


def ln(a):
    if a.v <= 0:
        raise Gone()
    return V(mpmath.log(a.v))


def sqrt(a):
    if a.v < 0:
        raise Gone()
    return V(mpmath.sqrt(a.v))


def val(s, x):
    s = re.sub(r'\d+\.?\d*', lambda m: "V('%s')" % m.group(0), s).replace('^', '**')
    return eval(s, {'V': V, 'x': x, 'ln': ln, 'sqrt': sqrt, 'abs': lambda a: V(abs(a.v)),
                    'e': V(mpmath.e), 'pi': V(mpmath.pi)})


def holds(s, x):
    """Is the inequality, chain or ' or ' list s true at x?"""
    for part in s.split(' or '):
        z = re.split('(<=|>=|!=|<|>|=)', part)
        try:
            ok = True
            vs = [val(t, x) for t in z[::2]]
            for j in range(1, len(z), 2):
                ok = ok and REL[z[j]]((vs[j >> 1] - vs[(j >> 1) + 1]).v, 0)
            if ok:
                return True
        except Gone:
            pass
    return False


def check(s):
    """Solve s; compare the answer with s itself. True unless it was refused."""
    with mpmath.workdps(60):
        r = go('solve(%s,x)' % s)
        if r[1] == CANT:
            return False
        pts = [mpmath.mpf(k) / 16 + mpmath.mpf(1) / 997 for k in range(-400, 401)]
        pts += [mpmath.mpf(k) / 2 for k in range(-40, 41)]
        if 'e^' not in s and '2^' not in s:             # (an exponential is below TINY there)
            pts += [mpmath.mpf(k) for k in (-1000, -100, 100, 400)]
        ends = []
        if r[1] in (NOSOL, EVERY):
            want = [None, r[1] == EVERY]
        else:
            assert r[0] == 'ans', (s, r)
            want = r[1]
            for t in re.split(' or |<=|>=|!=|<|>|=', r[1]):
                if t != 'x':
                    ends.append(val(t, V(0)).v)
            fl = r[3] & 4               # a decimal endpoint has only float accuracy
            for a in ends:
                d = mpmath.mpf(10) ** -9 * (1 + abs(a))
                pts += [a - d, a + d] + ([] if fl else [a])
            for a in ends:              # two ends of one interval, in order
                pts += [(a + b) / 2 for b in ends if b != a]
        for a in pts:
            a = V(a)
            got = want[1] if type(want) is list else holds(want, a)
            assert holds(s, a) == got, (s, r[1], mpmath.nstr(a.v, 20))
    return True


# -- examples --------------------------------------------------------------------------------------

EXAMPLES = {
    '2*x+3<7': 'x<2',
    '7>2*x+3': 'x<2',
    '3-x<=1': 'x>=2',
    'x^2-5*x+6>0': 'x<2 or x>3',
    'x^2-5*x+6<=0': '2<=x<=3',
    'x^2<2': '-sqrt(2)<x<sqrt(2)',
    'x^2+x<1': '-(sqrt(5)+1)/2<x<(sqrt(5)-1)/2',
    'x^2!=4': 'x<-2 or -2<x<2 or x>2',
    '(x-1)^2<=0': 'x=1',
    '(x-1)^2>0': 'x<1 or x>1',
    '(x-1)^2*(x-3)>=0': 'x=1 or x>=3',
    '(x-1)^2*(x-3)^2<=0': 'x=1 or x=3',
    '(x-1)/(x+2)>=0': 'x<-2 or x>=1',
    '1/x<1/(x-1)': 'x<0 or x>1',
    '(x^2-1)/(x-1)>=0': '-1<=x<1 or x>1',
    'x/abs(x)>0': 'x>0',
    'abs(x-2)<3': '-1<x<5',
    'abs(x-2)>=3': 'x<=-1 or x>=5',
    'abs(x)>x': 'x<0',
    'abs(abs(x)-2)<1': '-3<x<-1 or 1<x<3',
    'abs(x-1)+abs(x+1)<=2': '-1<=x<=1',
    'sqrt(x)<3': '0<=x<9',
    'sqrt(x)>=x-2': '0<=x<=4',
    'sqrt(x-2)*(x-1)>=0': 'x>=2',
    'sqrt(x)<=0': 'x=0',
    '1/sqrt(x)>1': '0<x<1',
    'ln(x)<1': '0<x<e',
    'ln(x-1)<ln(5-x)': '1<x<3',
    '2*ln(x)-ln(x+6)<=0': '0<x<=3',
    '(1-3*x)*e^(2*x+4)>0': 'x<1/3',
    'sqrt(x^2+4*x-2)<-x': 'x<=-sqrt(6)-2',
    'x*ln(x)<=0': '0<x<=1',
    'ln(x)+x<ln(x)+2': '0<x<2',
    'e^x>2': 'x>ln(2)',
    '2^x>8': 'x>3',
    'e^(2*x)-3*e^x+2>0': 'x<0 or x>ln(2)',
    '1<2*x+3<=7': '-1<x<=2',
    '7>=2*x+3>1': '-1<x<=2',
    '1<x^2<4': '-2<x<-1 or 1<x<2',
}


@pytest.mark.parametrize('s', sorted(EXAMPLES))
def test_examples(s):
    assert ans('solve(%s,x)' % s) == EXAMPLES[s]
    assert check(s)


@pytest.mark.parametrize('s', ['(x-1)^2<0', 'x^2+1<0', 'abs(x)<0', 'sqrt(x)<-1', 'x+1<x',
                               'e^x<=0', 'ln(x)<ln(x)-x^2', '2<x<1'])
def test_no_solution(s):
    assert msg('solve(%s,x)' % s) == NOSOL


@pytest.mark.parametrize('s', ['(x-1)^2>=0', 'x^2+1>0', 'abs(x)>=x', 'x<x+1', 'e^x>0',
                               'x^4+x+1>0'])
def test_every_x(s):
    assert msg('solve(%s,x)' % s) == EVERY


@pytest.mark.parametrize('s', [
    'sin(x)>0', 'tan(x)<=1', 'floor(x)<2',          # periodic, steps
    'a*x>1', 'x<a',                                 # the answer depends on a
    'e^x>x+2', 'x*e^x<1', 'x^x>2',                  # a numeric search proves no list
    'x^3-sqrt(2)*x+1>0',                            # roots of float coefficients
    'x^4-10^100*x-1>0',                             # floats overflow
    'x*i>1', 'f(x)>1', 'asin(x)>0', 'x!>2', 'x^pi>=0'])
def test_refused(s):
    assert msg('solve(%s,x)' % s) == CANT


@pytest.mark.parametrize('s, r', [
    ('(x-2)*(x+3)/(x-2)>0', '-3<x<2 or x>2'),
    ('(x+2)*(x+6)/((x+2)*(x-2))<0', '-6<x<-2 or -2<x<2'),
    ('x/x>0', 'x<0 or x>0'),
    ('sqrt(x)^2<4', '0<=x<4'),
    ('e^(ln(x))<2', '0<x<2'),
    ('sqrt(x)<=sqrt(x)', 'x>=0'),
    ('1/(0.5*x-1)*(0.5*x-1)>0', 'x<2.0 or x>2.0')])
def test_typed_domain_survives_cancelling(s, r):
    assert ans('solve(%s,x)' % s) == r
    assert R.CTX is None                            # the code of the line is not kept


def test_typed_domain_of_functions_and_commands():
    go('f(t):=t/(t-1)')
    assert ans('solve(f(x)*(x-1)<3,x)') == 'x<1 or 1<x<3'
    assert ans('solve(diff(x^3-3*x,x)>0,x)') == 'x<-1 or x>1'
    assert ans('solve(integrate(1/t,t,1,2)*x>0,x)') == 'x>0'        # 1/t is not in x
    assert msg('solve(x/x=1,x)') == msg('solve(5<7,x)') == EVERY
    assert msg('solve(log(x,x)<3,x)') == msg('[solve(x<2,x),solve(x>1,x)]') == CANT


@pytest.mark.parametrize('s', ['1<x>3', '5>x<3', 'x>1!=2', '(-2)^x>0', '0^x>=0'])
def test_ambiguous_chains_and_bases(s):
    assert msg('solve(%s,x)' % s) == CANT


@pytest.mark.parametrize('s', [
    'x^7-2*(1000*x-1)^2>0', 'x^5-2*(1000*x-1)^2>0',     # two roots that floats cannot part
    '(x-ln(2))*(x-6931471805599453/10^16)<0',           # LIKELY equal is not equal
    '(x-sqrt(2))*(x-141421356237309504880168/10^23)<0'])
def test_roots_too_close_to_tell(s):
    assert msg('solve(%s,x)' % s) == CANT


def test_descending_chain_prints_as_typed():
    assert ans('7>=2*x+3>1') == '7>=2*x+3>1'
    assert ans('5>x>1') == '5>x>1'


def test_decimal_endpoints():
    r = go('solve(x^3-x-1>=0,x)')
    assert r[1][:13] == 'x>=1.32471795' and r[3] & 4
    assert ans('solve(0.5*x<1.5,x)') == 'x<3.0'
    assert check('x^3-x-1>=0') and check('(x^3-x-1)/(x^2-3)<0')


def test_variable_and_lists():
    assert ans('solve(t^2>=4,t)') == 't<=-2 or t>=2'
    assert ans('solve(y^2<4)') == '-2<y<2'
    assert ans('solve([x^2<4],x)') == '-2<x<2'
    assert msg('solve([x>1,x+y=3],[x,y])') == CANT
    assert msg('solve(x>1,2)') == 'Invalid argument'


def test_large_tiny_and_close_points():
    assert ans('solve(x^2<10^20,x)') == '-10000000000<x<10000000000'
    assert ans('solve(x^2<1/10^20,x)') == '-1/10000000000<x<1/10000000000'
    s = '(x-1)*(x-1-1/10^7)<0'
    assert ans('solve(%s,x)' % s) == '1<x<10000001/10000000'
    r = go('solve((x-1)*(x-1-1/10^30)<0,x)')        # closer than floats tell apart
    assert r[1] == CANT or '<x<' in r[1]


# -- the answer as text: parsed, stored, shown and printed again -----------------------------------

@pytest.mark.parametrize('s', ['x<2 or x>3', '-1<x<=5', 'x=1 or x>=3', '1<=x<2 or x=3 or x>4',
                               'x<-(sqrt(5)+1)/2 or x>2/3'])
def test_answer_text_round_trips(s):
    assert ans(s) == s
    r = R.go(('form', 0))                           # F5: another form of an endpoint, or none
    assert r[0] == 'ans' and (r[1] == s or r[1] == 'x<-sqrt(5)/2-1/2 or x>2/3')


def test_or_needs_its_blanks():
    """' or ' is the operator of the answers; o*r stays what the other spellings mean."""
    assert ans('or') == 'o*r'
    assert P.untok(P.lex('x<1 or x>2')) == 'x<1 or x>2'
    assert go('f(x):=x<1 or x>2')[0] == 'msg'
    assert ans('f(t)') == 't<1 or t>2'


def test_layout():
    import draw as D
    for s in ('x<2 or x>3', '-1<x<5'):
        r = D.mparse(s, D.mlex(s), 1)
        assert r is not None
    tk = D.mlex('x<2 or x>3')
    assert ('o', 4, 6) in tk and ('a', 4, 6) not in tk
    assert D.tree(P.rpn(P.tokens('x<2 or x>3', 0)))[-1][0][1] == ' or '


def test_steps_are_refused():
    ans('solve(x^2<4,x)')
    assert R.go(('steps', 0))[1] == 'No steps; the answer is OK'
    assert not R.HIST[0][4] & R.F_STEPS                     # so the hint row offers none
    R.need('fact')                                  # the fixture reads it


# -- random inequalities ---------------------------------------------------------------------------

def lin(g):
    a = g.choice([1, 1, 1, 2, 3, -1, -2])
    b = g.randint(-6, 6)
    return '(%d*x%+d)' % (a, b)


def poly(g):
    return '(%s)' % '+'.join('(%d)*x^%d' % (g.randint(-5, 5), k) for k in range(g.randint(2, 3)))


def rand(g, kind):
    r = g.choice(['<', '<=', '>', '>='])
    c = g.randint(-4, 6)
    if kind == 0:
        f = '*'.join('%s^%d' % (lin(g), g.randint(1, 2)) for _ in range(g.randint(1, 4)))
        return f + r + '0'
    if kind == 1:
        return poly(g) + r + poly(g)
    if kind == 2:
        return '%s/%s%s%s' % (g.choice([lin, poly])(g), g.choice([lin, poly])(g), r,
                              g.choice([str(c), '%d/%s' % (c or 7, lin(g))]))
    if kind == 3:
        return 'abs(%s)%sabs(%s)%s%d' % (g.choice([lin, poly])(g), g.choice('+-'), lin(g), r, c)
    if kind == 4:
        return 'abs(%s)%s%s' % (poly(g), r, lin(g))
    if kind == 5:
        return 'sqrt(%s)%s%s' % (g.choice([lin, poly])(g), r, g.choice([lin(g), str(c)]))
    if kind == 6:
        return g.choice(['ln(%s)%s%d', 'ln(%s)^2%s%d', 'e^%s%s%d', '1/ln(%s)%s%d',
                         '2^%s%s%d']) % (lin(g), r, c)
    if kind == 7:
        return 'ln(%s)%sln(%s)' % (lin(g), r, lin(g))
    if kind == 8:
        return 'e^(2*x)%+d*e^x%s%d' % (c, r, g.randint(-6, 6))
    if kind == 11:                      # factors and functions that the constructors cancel
        a = lin(g)
        return g.choice(['{0}*{1}/({0}*{2}){3}0', 'sqrt({0})*{1}/sqrt({0}){3}{2}',
                         '{0}/{0}{3}{1}', 'sqrt({0})^2{3}{1}', 'e^(ln({0}))*{1}{3}{2}',
                         'ln({0})+{1}{3}ln({0})+{2}', 'abs({0})/{0}{3}{1}']).format(
                             a, lin(g), lin(g), r)
    if kind == 9:
        return '%d%s%s%s%d' % (c, r, g.choice([lin, poly])(g), r, g.randint(-4, 9))
    return 'sqrt(%s)%s2*sqrt(%s)' % (lin(g), r, lin(g))


@pytest.mark.parametrize('kind', range(12))
def test_random_against_sampling(kind):
    g = random.Random(1300 + kind)
    n = 40
    done = 0
    for _ in range(n):
        s = rand(g, kind)
        if check(s):
            done += 1
        K.reset()
    assert done >= n * 0.9, (kind, done)


@pytest.mark.parametrize('s', ['sin(2*x)>cos(x)', 'ln(x)+ln(x+10^9)<ln(2)', 'x^40+x+1>0'])
def test_an_unproved_root_list_is_refused(s):
    assert R.go(('eval', 'solve(%s,x)' % s))[1] == 'Cannot solve'       # solved.SEARCH & 15


def test_every_bit_of_an_incomplete_list_refuses(monkeypatch):
    R.need('solve')
    R.need('ineq')
    S = R.MODS['solve']
    g = S.g_roots
    for bit in (0, 1, 2, 4, 8, 16):
        def roots(f, x, md):
            r = yield g(f, x, md)
            R.MODS['solved'].SEARCH[0] |= bit
            yield r
        monkeypatch.setattr(S, 'g_roots', roots)
        want = 'x<-2 or x>2' if bit in (0, 16) else 'Cannot solve'
        assert R.go(('eval', 'solve(x^2>4,x)'))[1] == want, bit


def test_values_past_the_floats():
    # e^1000 overflows and e^x-1/10^400 underflows: neither is 'likely 0'
    for s in ('ln(x)>1000', 'ln(x)<1000', 'e^x<1/10^400'):
        assert msg('solve(%s,x)' % s) == CANT, s
    assert ans('solve(ln(x)>700,x)') == 'x>e^700'
    assert ans('solve(abs(x)-x<=0,x)') == 'x>=0'
    assert ans('solve(x/e^1000=1,x)') == 'x=e^1000'
    assert ans('solve(x^2/e^1000=2,x)') == 'x=-sqrt(2)*e^500,x=sqrt(2)*e^500'
