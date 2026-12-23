"""Steps around differential equations (docs/notes/STEPS.md): equations and limits with
exponentials and logarithms, decimal inputs, integrals with a numeric value, changed bounds.

Every line of an equation is checked at the answer's value, every limit and integral line
numerically, with mpmath and apart from the engine.
"""
import re

import mpmath as m
import pytest

import cascheck as C
import keyscript as KS
import run as R
from test_steps import split, split_top, steps, titles

F = dict(ln=m.ln, log=m.log10, sqrt=m.sqrt, sin=m.sin, cos=m.cos, tan=m.tan, atan=m.atan, asin=m.asin,
         abs=abs, e=m.e, pi=m.pi, oo=m.inf)


@pytest.fixture(autouse=True)
def fresh():
    C.fresh()
    del R.STEPS[:]


def num(text, **at):
    """The value of a step's side: an expression in the calculator's own syntax."""
    g = dict(F, **at)
    while 'integrate(' in text:                 # c*integrate(f,x,a,b): the innermost call
        i = text.rindex('integrate(')
        j, d = i + len('integrate('), 1
        while d:
            d += (text[j] == '(') - (text[j] == ')')
            j += 1
        f, x, a, b = split_top(text[i + len('integrate('):j - 1], ',')
        v = m.quad(lambda t: num(f, **{x: t}), m.linspace(num(a), num(b), 12))
        text = text[:i] + '(m%r)' % float(v) + text[j:]
    text = re.sub(r'\(m(\S+?)\)', r'(\1)', text).replace('^', '**')
    text = re.sub(r'(\d)E(-?\d+)', r'\1*10**(\2)', text)
    text = re.sub(r'(?<![\w.])(\d+)(?![\w.])', r'mpf(\1)', text)
    return eval(text, dict(g, mpf=m.mpf))


EQ = [('solve(2*e^(4k)=3,k)', 'ln(3/2)/4', ['Divide both sides', 'Take ln of both sides', 'Divide both sides']),
      ('solve(600-400e^(-2k)=500,k)', 'ln(2)',
       ['Subtract from both sides', 'Divide both sides', 'Take ln of both sides', 'Divide both sides', 'Simplify']),
      ('solve(-17-30e^(-2t)=-20,t)', 'ln(10)/2',
       ['Add to both sides', 'Divide both sides', 'Take ln of both sides', 'Divide both sides', 'Simplify']),
      ('solve(1/(1+9e^(-1.2t))=1/2,t)', '1.83102048111352',
       ['Take reciprocals', 'Subtract from both sides', 'Divide both sides', 'Take ln of both sides',
        'Divide both sides', 'Approximate']),
      ('solve(300*e^(x/5)/(3*e^(x/5)+97)=50,x)', '5*ln(97/3)',
       ['Multiply by the denominator', 'Collect the exponentials', 'Divide both sides', 'Take ln of both sides',
        'Multiply both sides']),
      ('solve(2^x=5,x)', 'ln(5)/ln(2)', ['Take ln of both sides', 'Divide both sides']),
      ('solve(ln(2x+1)=3,x)', 'e^3/2-1/2',
       ['Exponentiate both sides', 'Subtract from both sides', 'Divide both sides', 'Simplify']),
      ('solve(e^(5730k)=1/2,k)', '-ln(2)/5730', None), ('solve(50=20+70*e^(-0.05*t),t)', '16.9459572077441', None),
      ('solve(2*3^(2x+1)=5,x)', 'ln(5/6)/(2*ln(3))', None), ('solve(3*ln(x)-2=ln(x),x)', 'e', None),
      ('solve(1000*1.05^t=2000,t)', None, None), ('solve(3*e^(2x)=5*e^(2x)-4,x)', 'ln(2)/2', None),
      ('solve(10^x=7,x)', 'log(7)', None), ('solve(5*e^(2k)=3,k)', 'ln(3/5)/2', None),
      ('solve(4=100/(1+24*e^(-x/3)),x)', '0', None), ('solve(1.5*x+2=5,x)', '2.0', None),
      ('solve(diff(1.2y(1-y),y)=0,y)', '0.5',
       ['Work out the derivative', 'Isolate the variable term', 'Divide both sides']),
      ('solve(diff(e^(2x)-4x,x)=0,x)', 'ln(2)/2',
       ['Work out the derivative', 'Add to both sides', 'Divide both sides', 'Take ln of both sides', 'Divide both sides'])]


@pytest.mark.parametrize('text,ans,want', EQ)
def test_each_line_of_an_equation_holds_at_the_answer(text, ans, want):
    got = steps(text)
    assert isinstance(got, list), text
    x, v = split(got[-1][1])
    assert x == text[:-1].split(',')[-1] and (ans is None or v == ans)
    assert R.HIST[-1][4] & R.F_STEPS                            # the hint row offers them
    if want:
        assert [t for t, _ in got] == want
    for _, line in got:
        a, b = split(line)
        assert m.almosteq(num(a, **{x: num(v)}), num(b, **{x: num(v)}), 1e-12, 1e-12), line


def test_the_steps_of_a_decimal_equation_use_its_decimals():
    got = steps('solve(1/(1+9e^(-1.2t))=1/2,t)')
    assert got[0][1] == '9*e^(-1.2*t)+1=2' and got[3][1] == '-1.2*t=ln(1/9)'
    assert steps('solve(x^2-2.5x+1=0,x)') == [
        ('Factor', 'x^2-2.5*x+1=(x-2)*(x-0.5)'), ('A factor is zero', 'x-2=0'), ('A factor is zero', 'x-0.5=0'),
        ('Solve each equation', 'x=0.5,x=2.0')]
    got = steps('solve(x^2+1.5x-3=0,x)')
    assert got[2] == ('Quadratic formula', 'x=-(b-sqrt(b^2-4*a*c))/(2*a)') and got[-1][0] == 'Approximate'
    assert sorted(round(float(num(split(s[1])[1])), 12) for s in got[4:6]) == [-2.637458608818, 1.137458608818]


def test_symbols_beside_the_unknown():
    assert steps('solve(a*e^(k*t)=b,t)') == [
        ('Divide both sides', 'e^(k*t)=b/a'), ('Take ln of both sides', 'k*t=ln(b/a)'),
        ('Divide both sides', 't=ln(b/a)/k')]


LIM = [('limit(3*e^(x/5-x^2/100),x,inf)', '0', ['Highest power of the exponent', 'Limit of the exponent',
                                               'The exponential goes to 0', 'Evaluate']),
       ('limit(100/(1+97*e^(-x/5)/3),x,inf)', '100', ['Limit of the exponent', 'The exponential goes to 0', 'Evaluate']),
       ('limit(300*e^(x/5)/(3*e^(x/5)+97),x,inf)', '100', ['Divide top and bottom', 'Limit of the exponent',
                                                         'The exponential goes to 0', 'Evaluate']),
       ('limit(-17-30e^(-2t),t,inf)', '-17', None), ('limit(1/(1+9e^(-1.2t)),t,inf)', '1.0', None),
       ('limit(600-400e^(-ln(2)*t),t,inf)', '600', None), ('limit(2^(-x)+3,x,oo)', '3', None),
       ('limit(e^x/(e^x+1),x,-oo)', '0', None), ('limit(e^(1/x),x,oo)', '1', None),
       ('limit((2x^2+1)/(x^2-x),x,oo)', '2', ['Keep the highest powers', 'Evaluate']),
       ('limit((1-x)/(x^2+4),x,-oo)', '0', None), ('limit(((x+1)^2-x^2)/x,x,oo)', '2', None)]


@pytest.mark.parametrize('text,ans,want', LIM)
def test_limits_at_infinity(text, ans, want):
    got = steps(text)
    if isinstance(got, str):
        assert want is None and '(x+1)^2' in text               # no chain rather than a wrong one
        return
    assert split(got[-1][1])[1] == ans
    if want:
        assert [t for t, _ in got] == want
    for _, line in got:
        a, b = split(line)
        v = []
        for s in (a, b):
            if s.startswith('limit('):                          # near the infinite point
                f, x, p = split_top(s[6:-1], ',')
                s = num(f, **{x: m.mpf(4e6) * (1 if p == 'oo' else -1)})
            else:
                s = num(s)
            v.append(s if abs(s) < 1e4 else m.inf * m.sign(s))
        assert v[0] == v[1] or abs(v[0] - v[1]) < 1e-3, line


def test_a_numeric_integral_says_so():
    assert steps('integrate(cos(x^2),x,1,5)') == [
        ('No elementary antiderivative', 'integrate(cos(x^2),x)'),
        ('Fundamental theorem', 'integrate(cos(x^2),x,1,5)=F(5)-F(1)'),
        ('Numerical integration', 'integrate(cos(x^2),x,1,5)=-0.29305747150381')]
    assert R.HIST[-1][4] & 52 == 36                             # ENTER opens them (ui.key)
    assert titles('integrate(sin(x)/x,x,1,2)') == ['No elementary antiderivative', 'Numerical integration']
    assert titles('integrate(sqrt(1+x^3),x,0,2)') == ['Numerical integration']   # nothing proved
    assert titles('integrate(e^(x^2)*cos(x^3),x,0,1)') == ['Numerical integration']


SUBS = [('integrate(sqrt(x)/sqrt(1-x),x,0,1/2)', '2*integrate(sin(w)^2,w,0,pi/4)'),
        ('integrate(x*e^(x^2),x,-1,2)', 'integrate(e^u/2,u,1,4)'),
        ('integrate(ln(x)/x,x,1,e)', 'integrate(u,u,0,1)'),
        ('integrate(x/(x^2+1),x,0,1)', 'integrate(1/w,w,1,2)/2'),
        ('integrate(sqrt(4-x^2),x,0,1)', 'integrate(4*cos(u)^2,u,0,pi/6)'),
        ('integrate(1/(x^2+4),x,0,2)', 'integrate(1/(2*(u^2+1)),u,0,1)'),
        ('integrate(2x*cos(x^2),x,0,2)', '2*integrate(cos(u)/2,u,0,4)')]


@pytest.mark.parametrize('text,want', SUBS)
def test_a_substitution_changes_the_bounds(text, want):
    got = [s[1] for s in steps(text) if s[0] == 'Change the bounds']
    assert split(got[-1])[1] == want
    for line in got:
        a, b = split(line)
        assert abs(num(a) - num(b)) < 1e-6, line


def test_no_changed_bounds_where_the_theorem_does_not_hold():
    assert 'Change the bounds' not in titles('integrate(x*e^(-x^2),x,0,oo)')


LOGS = [('solve(2*e^(4k)=3,k)', 'k=ln(3/2)/4'), ('solve(e^(2x)=7,x)', 'x=ln(7)/2'),
        ('solve(50=20+70*e^(-10k),k)', 'k=ln(7/3)/10'), ('solve(e^(4k)=a,k)', 'k=ln(a)/4'),
        ('solve(e^(2x)-5e^x+6=0,x)', 'x=ln(2),x=ln(3)'), ('solve(e^(4x)-5e^(2x)+6=0,x)', 'x=ln(2)/2,x=ln(3)/2'),
        ('solve(5*3^(4*x)=7,x)', 'x=ln(7/5)/(4*ln(3))'), ('solve(e^(x+1)=3/2,x)', 'x=ln(3/2)-1'),
        ('solve(e^(5730k)=1/2,k)', 'k=-ln(2)/5730'), ('solve(e^x-e^(-x)=2,x)', None),
        ('solve(x^2=ln(3)-ln(2),x)', 'x=-sqrt(ln(3/2)),x=sqrt(ln(3/2))')]


@pytest.mark.parametrize('text,want', LOGS)
def test_logarithmic_answers_are_one_logarithm(text, want):
    got = C.answer(text)
    assert want is None or got == want
    x = text[:-1].split(',')[-1]
    if 'a' not in text[6:] and 'ln(' not in text:
        eq = re.sub(r'(\d)([ekx])', r'\1*\2', split_top(text[6:-1], ',')[0])
        for s in split_top(got, ','):
            a, b = eq.split('=')
            v = {x: num(s.split('=')[1])}
            assert m.almosteq(num(a, **v), num(b, **v), 1e-12, 1e-12), got


def test_f5_returns_to_the_one_logarithm():
    C.answer('solve(2*e^(4k)=3,k)')
    seen = []
    for _ in range(3):
        R.go(('form', len(R.HIST) - 1))
        seen.append(R.HIST[-1][1])
    assert seen[2] == R.ANS == 'k=ln(3/2)/4' and seen[0] != seen[1] != seen[2]


def test_a_common_logarithm_is_multiplied_out():
    assert steps('solve(log(x)=2,x)') == [('Multiply both sides', 'ln(x)=2*ln(10)'), ('Exponentiate both sides', 'x=100')]


def test_changed_bounds_in_degrees():
    R.SET['deg'] = 1
    try:
        got = [s[1] for s in steps('integrate(x*cos(x^2),x,1,5)') if s[0] == 'Change the bounds']
    finally:
        R.SET['deg'] = 0
    # u is the angle in radians: 90/pi*(sin(25 deg)-sin(1 deg)) on both sides
    assert got == ['integrate(x*cos(x^2),x,1,5)=integrate(90*cos(180*u/pi)/pi,u,pi/180,5*pi/36)']


def test_a_dropped_simplify_step_needs_a_line_before_it():
    import node as K
    import printer as PR
    x = K.sym('x')
    S = ['solve', 'A check', '', 'Simplify']            # the step before is a check: no line
    e = ['', 'x=2', R.R_ANS, None, 0, None]
    PR.steps(K.mk((K.LST, x, K.TWO, K.UNDEF, K.mk((K.EQ, x, K.TWO)), K.UNDEF, K.UNDEF)), e, [0, None, 0, 0], S)
    assert S == ['solve', ('A check', 'x=2'), ('Simplify', 'x=2')]


def test_the_hint_row_of_a_numeric_integral():
    s = KS.run('integrate(cos(x^2),x,1,5{enter}{snap:a}{enter}{snap:b}')
    assert 'Approximation  ENTER: steps' in s.snaps[0][1] and s.snaps[1][1].startswith('Steps 1-')
    s = KS.run('solve(x=cos(x),x{enter}{snap:a}')               # a numeric root has no working
    assert 'approx' in s.snaps[0][1] and 'May miss roots' in s.snaps[0][1]
