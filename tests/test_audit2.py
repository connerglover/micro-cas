"""Problems of a calculus class that echoed the question back, or gave a decimal, before 1.3.2."""
import mpmath
import pytest

import cascheck as C
import run as R

ABSOLUTE = [
    ('abs(x^2-1)', 0, 3, '22/3'), ('abs(cos(x))', 0, 'pi', '2'), ('abs(sin(x))', 0, '2*pi', '4'),
    ('abs(x^3-x)', -1, 2, '11/4'), ('abs(e^x-2)', 0, 1, None), ('abs(ln(x))', '1/2', 2, None),
    ('x*abs(x-1)', 0, 2, '1'), ('min(x,x^2)', 0, 2, '11/6'), ('max(sin(x),cos(x))', 0, 'pi', 'sqrt(2)+1'),
    ('sqrt(abs(x))', -1, 4, '6'), ('1/sqrt(abs(x))', -1, 1, '4'), ('abs(x^2-4x+3)/x', 1, 4, None), ('abs((x-1)^2*x)', -1, 3, '49/6'),
    ('abs(abs(x)-1)', -2, 3, None), ('abs(sin(x)-cos(x))', 0, 20, None), ('abs(x^5-x-1)', 0, 2, None),
    ('abs(x^2-1)', 3, 0, '-22/3'), ('sign(x)*abs(x^2-1)', -1, 3, None),
]
SMOOTH = [
    ('e^sin(x)', 0, 1), ('1/ln(x)', 2, 3), ('1/(1+x^6)', 0, 1), ('sqrt(sin(x)^2/cos(x)^2+1)', 0, '1/2'),
    ('sqrt(1/x+x^5)', 1, 2), ('e^(-x^3)', 0, 1), ('cos(x)/(2+sin(x^2))', 0, 2),
]


def value(line):
    C.fresh()
    r = R.go(('eval', line))
    assert r[0] == 'ans' and 'integrate(' not in r[1], (line, r)
    return r[1], float(r[2] or C.sx(r[1]))


def quad(f, a, b):
    py = f.replace('^', '**').replace('abs(', 'fabs(').replace('e**', 'exp(1)**').replace('4x', '4*x').replace('ln(', 'log(')
    env = dict((n, getattr(mpmath, n)) for n in 'exp fabs sin cos log sqrt sign pi mpf'.split())
    env['min'], env['max'] = min, max
    a, b = (float(eval(str(v), dict(env))) for v in (a, b))
    pts = [a + (b - a) * j / 400 for j in range(401)]
    return float(mpmath.quad(lambda x: eval(py, dict(env, x=x)), pts))


@pytest.mark.parametrize('f,a,b,want', ABSOLUTE)
def test_absolute_values(f, a, b, want):
    text, v = value('integrate(%s,x,%s,%s)' % (f, a, b))
    assert want is None or text == want
    assert abs(v - quad(f, a, b)) < 1e-5 * (1 + abs(v))


@pytest.mark.parametrize('f,a,b', SMOOTH)
def test_smooth_integrands_get_a_decimal(f, a, b):
    assert abs(value('integrate(%s,x,%s,%s)' % (f, a, b))[1] - quad(f, a, b)) < 1e-9


def test_a_narrow_peak_is_still_refused():
    C.fresh()
    for f in ('1/(10^-9+(x-1/3)^4)', 'e^(-10^6*(x-1/3)^4)'):
        r = R.go(('eval', 'integrate(%s,x,0,1)' % f))
        assert 'integrate(' in r[1], r


@pytest.mark.parametrize('line,want', [
    ('limit(ln(x),x,0)', '-oo'), ('limit(x*ln(x),x,0)', '0'), ('limit(x^x,x,0)', '1'), ('limit(1/sqrt(x),x,0)', 'oo'),
    ('limit(sqrt(x)*ln(x),x,0)', '0'), ('limit(ln(x)/x,x,0,1)', '-oo'), ('limit(1/sqrt(4-x^2),x,2,-1)', 'oo'),
    ('limit(1/x^(2/3),x,0)', 'oo'), ('limit(1/x^(1/3),x,0)', 'Does not exist: -oo from the left, oo from the right'),
    ('limit(e^(-1/x)*ln(x),x,0,1)', '0'),
    ('solve(4^x-2^x-2=0,x)', 'x=1'), ('solve(x*2^x=8,x)', 'x=2'), ('solve(e^x=1+x,x)', 'x=0'),
    ('solve(x^2=2^x,x)', 'x=-0.766664695962123,x=2,x=4'), ('solve(cos(x)=x,x)', 'x=0.739085133215161'),
    ('diff(cos(x),x,27)', 'sin(x)'), ('diff(cos(x),x,101)', 'Invalid argument'),
])
def test_answers(line, want):
    C.fresh()
    assert R.go(('eval', line))[1] == want
