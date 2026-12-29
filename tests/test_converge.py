"""converge(term,[k]) and euler(f,x0,y0,h,n) (src/converge.py, docs/notes/T3.md)."""
import math

import pytest

import cascheck as C
import keyscript as KS
import run as R
import ti_system as TS

ABS, COND, DIV = 'Converges absolutely', 'Converges conditionally', 'Diverges'

# the verdicts a calculus text gives
SERIES = [
    ('1/k^2', ABS), ('1/k', DIV), ('(-1)^k/k', COND), ('(-1)^(k+1)/k^2', ABS), ('(-1)^n/sqrt(n)', COND),
    ('1/(k*ln(k))', DIV), ('1/(k*ln(k)^2)', ABS), ('ln(k)/k^2', ABS), ('ln(k)/k', DIV), ('(-1)^k*ln(k)/k', COND),
    ('k/(k+1)', DIV), ('(-1)^k*k/(k+1)', DIV), ('(2/3)^k', ABS), ('3*(-3/2)^k', DIV), ('4^k/2^(2k)', DIV),
    ('2^k/k!', ABS), ('k!/k^k', ABS), ('k!/2^k', DIV), ('(2k)!/(k!)^2', DIV), ('(2k)!/(4^k*(k!)^2)', DIV),
    ('(2k)!/(4^k*(k!)^2*k)', ABS), ('(-1)^k*(2k)!/(4^k*(k!)^2)', COND), ('3^k*k!/k^k', DIV), ('2^k*k!/k^k', ABS),
    ('sin(k)/k^2', ABS), ('cos(pi*k)/k', COND), ('sin(1/k)', DIV), ('1-cos(1/k)', ABS), ('ln(1+1/k)', DIV),
    ('sqrt(k)/(k^2+3)', ABS), ('(k^2-1)/(k^3+5)', DIV), ('(k/(2k+1))^k', ABS), ('(1-1/k)^(k^2)', ABS),
    ('(1+1/k)^k', DIV), ('k*e^(-k)', ABS), ('e^(-sqrt(k))', ABS), ('1/(2^k-1)', ABS), ('(3^k+2^k)/5^k', ABS),
    ('(-1)^k/ln(k)', COND), ('1/k^1.5', ABS), ('1/k^(1+1/100)', ABS), ('1/k^(99/100)', DIV),
    ('sin(k)/k', 'Cannot decide'), ('(3+sin(k))/k', 'Cannot decide'), ('1/k^p', 'Cannot decide'),
    ('sin(k)', 'Cannot decide'), ('k*sin(k)', 'Cannot decide'), ('1/sin(k)', 'Cannot decide'),
]
POWER = [
    ('(x-2)^k/(k*3^k)', '-1<=x<5'), ('x^n', '-1<x<1'), ('(x+1)^k/k^2', '-2<=x<=0'), ('k!*x^k', 'x=0'),
    ('(-1)^k*(x-5)^k/(k*2^k)', '3<x<=7'), ('(2x-1)^k/sqrt(k)', '0<=x<1'), ('k*(x/4)^k', '-4<x<4'),
    ('x^(2k)/(3^k*k)', '-sqrt(3)<x<sqrt(3)'), ('(-1)^k*x^(2k+1)/(2k+1)', '-1<=x<=1'),
    ('(3-x)^k/k', '2<x<=4'), ('x^k/k!', 'Converges for every x'), ('(-1)^k*x^(2k)/(2k)!', 'Converges for every x'),
    ('k^k*(x-1)^k/k!', '(e-1)/e<=x<(e+1)/e'),
]


def steps():
    del R.STEPS[:]
    r = R.go(('steps', 0))
    got = R.STEPS[1:]
    del R.STEPS[:]
    return r, got


@pytest.mark.parametrize('term,want', SERIES)
def test_series(term, want):
    C.fresh()
    r = R.go(('eval', 'converge(' + term + ')'))
    assert r[:2] == ('msg', want)
    assert R.ANS is None
    r, got = steps()
    if want == 'Cannot decide':
        assert r[0] == 'msg' and not got
    else:
        assert r[0] == 'ans' and got[-1] == ('Answer', want) and len(got) > 1 and all(t[1] for t in got)


@pytest.mark.parametrize('term,want', POWER)
def test_power_series(term, want):
    C.fresh()
    r = R.go(('eval', 'converge(' + term + ')'))
    assert r[1] == want
    r, got = steps()
    assert r[0] == 'ans' and got[0][0] == 'Ratio test' and got[-1] == ('Answer', want)


def test_working_of_an_interval():
    C.fresh()
    R.go(('eval', 'converge((x-2)^k/(k*3^k),k)'))
    assert [t for t, _ in steps()[1]] == [
        'Ratio test', 'Below 1: the radius', 'End point', 'Without the signs', 'p-series: diverges',
        'Alternating series test', 'Converges there', 'End point', 'p-series: diverges', 'Diverges there', 'Answer']


def test_the_ratio_draws_as_a_quotient():
    # a(k+1)/a(k) would be drawn as a(k+1)/a times (k): only f, g and h are read as calls
    C.fresh()
    R.go(('eval', 'converge(2^k/k!)'))
    assert steps()[1][0] == ('Ratio test: converges', 'limit(abs(f(k+1)/f(k)),k,oo)=0')


def test_a_verdict_is_no_number():
    C.fresh()
    assert R.go(('eval', '1+converge(1/k)'))[:2] == ('msg', 'Invalid use of a result')
    assert R.go(('eval', 'converge(5)'))[1] == 'Expected converge(term,k)'


@pytest.mark.parametrize('line,f,x,y,h,n', [
    ('euler(x+y,0,1,1/2,4)', lambda x, y: x + y, 0, 1, .5, 4),
    ('euler(-2t*y,0,1,0.25,4)', lambda x, y: -2 * x * y, 0, 1, .25, 4),
    ('euler(sin(x)+y,0,1,1/4,3)', lambda x, y: math.sin(x) + y, 0, 1, .25, 3),
    ('euler(y^2,0,1/3,1/7,12)', lambda x, y: y * y, 0, 1 / 3, 1 / 7, 12),
    ('euler(x-y,2,1,-0.1,30)', lambda x, y: x - y, 2, 1, -.1, 30),
])
def test_euler(line, f, x, y, h, n):
    C.fresh()
    r = R.go(('eval', line))
    for _ in range(n):
        x, y = x + h, y + h * f(x, y)
    assert r[0] == 'ans' and abs(float(r[2] or r[1]) - y) < 1e-8 * (1 + abs(y)), (r, y)
    s, got = steps()
    assert (s[0] == 'ans') == (n < 25)
    if n < 11:
        assert [t for t, _ in got] == [w % (j + 1) for j in range(n) for w in ('Slope %d', 'Step %d')] + ['Answer']


@pytest.mark.parametrize('line', ['euler(x+z,0,1,1/2,4)', 'euler(x,0,1,1/2,1.5)', 'euler(x,0,1,1/2,0)', 'euler(x,a,1,1,2)'])
def test_euler_arguments(line):
    C.fresh()
    assert R.go(('eval', line))[:2] == ('msg', 'Expected euler(f,x0,y0,h,n)')


@pytest.mark.parametrize('line', ['converge((-1)^k/k)', 'converge((x-2)^k/(k*3^k))', 'euler(x+y,0,1,0.5,4)'])
def test_screens(line):
    page = TS.mark('page')
    s = KS.run(KS.entry(line) + [TS.mark('home'), 105, page] + [26, page] * 9 + [45])
    assert 'ENTER: steps' in s.snap('home')
    assert any(label == 'page' and t.startswith('Steps 1-') for label, t, n in s.snaps)
    assert not s.offscreen and not s.overdraw
