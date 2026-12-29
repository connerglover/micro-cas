"""analyze, area and volume, and the working of an integral over abs(u) (docs/notes/T3.md)."""
import pytest

import cascheck as C
import keyscript as KS
import run as R
import ti_system as TS


def steps(line):
    C.fresh()
    r = R.go(('eval', line))
    del R.STEPS[:]
    s = R.go(('steps', len(R.HIST) - 1))
    got = R.STEPS[1:]
    del R.STEPS[:]
    return r, s, got


# (line, answer, the maxima, minima and inflection points in order, rises on, falls on, domain)
CURVES = [
    ('analyze(x^3-3x)', 'f(-1)=2,f(1)=-2', ['f(-1)=2', 'f(1)=-2', 'f(0)=0'], 'x<-1 or x>1', '-1<x<1', None),
    ('analyze(x*e^(-x))', 'f(1)=1/e', ['f(1)=1/e', 'f(2)=2/e^2'], 'x<1', 'x>1', None),
    ('analyze(y=ln(x)/x,x)', 'f(e)=1/e', None, '0<x<e', 'x>e', 'x>0'),
    ('analyze(x^4-4x^3)', 'f(3)=-27', ['f(3)=-27', 'f(0)=0', 'f(2)=-16'], 'x>3', 'x<0 or 0<x<3', None),
    ('analyze((x^2+1)/x)', 'f(-1)=-2,f(1)=2', ['f(-1)=-2', 'f(1)=2'], 'x<-1 or x>1', '-1<x<0 or 0<x<1', 'x<0 or x>0'),
    ('analyze(x^(2/3))', 'f(0)=0', ['f(0)=0'], 'x>0', 'x<0', None),                 # a cusp
    ('analyze(1/x^2)', 'No maximum or minimum', [], 'x<0', 'x>0', 'x<0 or x>0'),    # a pole is no maximum
    ('analyze(x^(1/3))', 'No maximum or minimum', ['f(0)=0'], 'x<0 or x>0', None, None),
    ('analyze(x-2sqrt(x))', 'f(1)=-1', ['f(1)=-1'], 'x>1', '0<x<1', 'x>=0'),
    ('analyze(t^2-t)', 'f(1/2)=-1/4', ['f(1/2)=-1/4'], 't>1/2', 't<1/2', None),
]


@pytest.mark.parametrize('line,want,points,up,down,domain', CURVES)
def test_analyze(line, want, points, up, down, domain):
    r, s, got = steps(line)
    assert r[1] == want and s[0] == 'ans' and got[-1] == ('Answer', want)
    by = dict(got)
    if points is not None:
        assert [t for n, t in got if n in ('Maximum', 'Minimum', 'Inflection point')] == points
    assert (by.get('Increasing'), by.get('Decreasing'), by.get('Domain')) == (up, down, domain)


@pytest.mark.parametrize('line,want', [
    ('analyze(5)', 'f is constant'), ('analyze(x^2,2)', 'Expected analyze(f,x)'), ('analyze(sin(x))', 'Cannot solve'),
    ('analyze(x^3+a*x,x)', 'Cannot solve'), ('1+analyze(x^2)', 'Invalid use of a result'),
])
def test_analyze_refuses(line, want):
    C.fresh()
    assert R.go(('eval', line))[:2] == ('msg', want)


@pytest.mark.parametrize('line,want,pieces', [
    ('area(x,x^2,x,0,1)', '1/6', ['1/6']), ('area(x^3,x,x,-1,1)', '1/2', ['1/4', '1/4']),
    ('area(sin(x),cos(x),x,0,2pi)', '4*sqrt(2)', ['sqrt(2)-1', '2*sqrt(2)', 'sqrt(2)+1']),
    ('volume(x,x^2,x,0,2)', '4*pi', ['2*pi/15', '58*pi/15']),
    ('integrate(abs(abs(x)-1),x,-2,3)', '7/2', ['1/2', '1/2', '1/2', '2']),
])
def test_pieces(line, want, pieces):
    r, s, got = steps(line)
    assert r[1] == want and s[0] == 'ans'
    assert got[0][0] == 'Split where the sign changes' and got[-1][1].endswith('=' + want)
    assert [t.rsplit('=', 1)[1] for n, t in got if n == 'One piece'] == pieces


def test_volume_of_one_curve_and_the_constant_in_a_bound():
    assert steps('volume(sqrt(x),x,0,4)')[0][1] == '8*pi'
    # F(3) lost its 3 here, and with it the four lines of the fundamental theorem
    assert ('Upper bound', 'F(3)=2*sqrt(3)+3') in steps('integrate(1+1/sqrt(x),x,2,3)')[2]


def test_a_name_of_your_own_wins():
    C.fresh()
    try:
        for line, want in (('area(r)=pi*r^2', 'area(r) defined'), ('area(3)', '9*pi'), ('5=>volume', '5'), ('volume+1', '6')):
            assert R.go(('eval', line))[1] == want
    finally:
        R.FUNCS.clear()
        R.VARS.clear()


def test_screens():
    page = TS.mark('page')
    s = KS.run(KS.entry('analyze(x^3-3x)') + [TS.mark('home'), 105, page] + [26, page] * 9 + [45])
    assert 'ENTER: steps' in s.snap('home') and not s.offscreen and not s.overdraw
