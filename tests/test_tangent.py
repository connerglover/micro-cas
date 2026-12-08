"""The classroom commands: tangent, csquare (complete the square), quo and rem (src/tangent.py)."""
import random

import pytest
import sympy

import cascheck as C
import run as R


def go(line):
    C.fresh()
    return R.go(('eval', line))[:2]


def sym(text):
    names = dict((c, sympy.Symbol(c, real=True)) for c in 'abchkmrtxy')
    names.update(e=sympy.E, ln=sympy.log)
    return sympy.sympify(text.replace('^', '**'), locals=names)


@pytest.mark.parametrize('line, answer', [
    ('tangent(x^2,x,1)', 'y=2*x-1'),
    ('tangent(x^2,x=3)', 'y=6*x-9'),
    ('tangent(y=x^3,x,-1)', 'y=3*x+2'),
    ('tangent(x^2,x,a)', 'y=2*a*x-a^2'),
    ('tangent(sin(x),x,pi/3)', 'y=x/2+sqrt(3)/2-pi/6'),
    ('tangent(ln(x),x,2)', 'y=x/2+ln(2)-1'),
    ('tangent(sqrt(x),x,4)', 'y=x/4+1'),
    ('tangent(x^(1/3),x,-8)', 'y=x/12-4/3'),
    ('tangent(sqrt(1-x^2),x,3/5)', 'y=5/4-3*x/4'),
    ('tangent(abs(x-1),x,0)', 'y=1-x'),
    ('tangent(floor(x),x,3/2)', 'y=1'),
    ('tangent(x^3,x,0)', 'y=0'),
    ('tangent(5,x,1)', 'y=5'),
    ('tangent(x^(4/3),x,0)', 'y=0'),
    ('tangent(e^x,x,1)', 'y=x*e'),
    ('tangent(x^1000,x,1)', 'y=1000*x-999'),
    ('tangent(k*x^2+c,x,2)', 'y=4*k*x+c-4*k'),
    ('tangent(t^2,t,1)', 'y=2*t-1'),
    ('tangent(x^2+g(3)*x,x,1)', 'y=x*(g(3)+2)-1'),
    ('tangent(k*sqrt(ln(x)),x,e)', 'y=k*x/(2*e)+k/2'),
    ('tangent(e^x,x,1000)', 'y=x*e^1000-999*e^1000'),       # beyond the float range
    ('tangent(x^(3/2),x,0)', 'y=0'),                        # an end of the domain: one side
    ('csquare(x^2+6*x+5,x)', '(x+3)^2-4'),
    ('csquare(x^2+6x+5)', '(x+3)^2-4'),
    ('csquare((x+1)*(x+5),x)', '(x+3)^2-4'),
    ('csquare(2*x^2-3*x+1,x)', '2*(x-3/4)^2-1/8'),
    ('csquare(-x^2+4*x,x)', '4-(x-2)^2'),
    ('csquare(x^2/3+x/5+1/7,x)', '(x+3/10)^2/3+79/700'),
    ('csquare(a*x^2+b*x+c,x)', 'a*(x+b/(2*a))^2-(b^2-4*a*c)/(4*a)'),
    ('csquare(x^2+b*x,x)', '(x+b/2)^2-b^2/4'),
    ('csquare(x^2+2*y*x+y^2,x)', '(x+y)^2'),
    ('csquare(x^2+5,x)', 'x^2+5'),
    ('csquare(t^2-t)', '(t-1/2)^2-1/4'),
    ('csquare(x^2+6x+5=0,x)', '(x+3)^2=4'),
    ('csquare(2x^2+8x=3,x)', '2*(x+2)^2=11'),
    ('csquare(y=x^2+6x+5,x)', '(x+3)^2=y+4'),               # the square side keeps its sign
    ('csquare(5=x^2+4x,x)', '(x+2)^2=9'),
    ('csquare(x^2+6x+5)+1', '(x+3)^2-3'),
    ('expand(csquare(x^2+6x+5))', 'x^2+6*x+5'),
    ('quo(x^3-1,x-1,x)', 'x^2+x+1'),
    ('rem(x^3-1,x-1,x)', '0'),
    ('quo(x^3+2x+1,2x^2-3)', 'x/2'),
    ('rem(x^3+2x+1,2x^2-3)', '7*x/2+1'),
    ('quo(x+1,x^2,x)', '0'),
    ('rem(x+1,x^2,x)', 'x+1'),
    ('quo(x^2,3,x)', 'x^2/3'),
    ('rem(x^2,3,x)', '0'),
    ('quo(a*x^2+b*x+c,x-r,x)', 'a*x+a*r+b'),
    ('rem(a*x^2+b*x+c,x-r,x)', 'a*r^2+b*r+c'),
    ('quo(x^2-2,x-sqrt(2),x)', 'x+sqrt(2)'),
    ('rem(x^2-2,x-sqrt(2),x)', '0'),
    # a leading coefficient that is 0 in disguise is no leading coefficient
    ('quo(x^2,(sin(b)^2+cos(b)^2-1)*x+1,x)', 'x^2'),
    ('rem(x^40-1,x-2,x)', '1099511627775'),
])
def test_answers(line, answer):
    assert go(line) == ('ans', answer)


UNDEF = 'f is not defined there'
SLOPE = 'Cannot find a slope there'
VERT = 'Vertical tangent there'
QUAD = 'Expected a quadratic'
POLY = 'Need polynomials, degree<=40'
WRONG = 'Expected tangent(f,x,a)'


@pytest.mark.parametrize('line, message', [
    ('tangent(ln(x),x,-1)', UNDEF), ('tangent(ln(x),x,0)', UNDEF),
    ('tangent(ln(x)^2,x,-1)', UNDEF),                       # real (-pi^2), but ln(-1) is not
    ('tangent(k*ln(x),x,-1)', UNDEF), ('tangent(1/x,x,0)', UNDEF),
    ('tangent(tan(x),x,pi/2)', UNDEF), ('tangent(asin(x),x,2)', UNDEF),
    ('tangent(k*acos(x),x,2)', UNDEF), ('tangent(1/x,x,oo)', UNDEF),
    ('tangent(x^2,x,i)', UNDEF), ('tangent((x^2-1)/(x-1),x,1)', UNDEF),
    ('tangent(sqrt(x),x,0)', VERT), ('tangent(x^(1/3),x,0)', VERT),
    ('tangent(x^(2/3)+x,x,0)', VERT), ('tangent(asin(x),x,1)', VERT),
    ('tangent(abs(x),x,0)', SLOPE), ('tangent(abs(x-a),x,a)', SLOPE),
    ('tangent(floor(x),x,2)', SLOPE), ('tangent(ceil(x)+x,x,-2)', SLOPE),
    ('tangent(sign(x)*x,x,0)', SLOPE),
    ('tangent(asin(sin(x)),x,pi/2)', SLOPE), ('tangent(g(x),x,1)', SLOPE),
    # a parameter must not hide a value that is not real
    ('tangent(k*ln(x)^2,x,-1)', UNDEF), ('tangent(k*sqrt(x),x,-4)', UNDEF),
    ('tangent(k*sqrt(ln(x)),x,1/2)', UNDEF), ('tangent(k*sqrt(x)*sqrt(x-2),x,-1)', UNDEF),
    ('tangent(sqrt(x-a),x,a-4)', UNDEF), ('tangent(k*acos(2)*x,x,0)', UNDEF),
    ('tangent((1+2i)*x,x,0)', UNDEF), ('tangent(x^2,x,acos(2))', UNDEF),
    ('tangent(x^x,x,-1)', SLOPE),                           # f' has ln(-1)
    ('tangent((-x^2)^(3/2),x,0)', SLOPE),                   # an isolated point of the domain
    ('tangent(0^x,x,1)', SLOPE),
    ('tangent(1/x,x,sin(1)^2+cos(1)^2-1)', SLOPE),          # 1/0 in disguise
    ('tangent(x^2/(x-sin(1)^2-cos(1)^2),x,1)', SLOPE),
    ('tangent(1/x,x,sqrt(2)+sqrt(3)-sqrt(5+2*sqrt(6)))', SLOPE),
    ('tangent(y^2,y,1)', 'The line uses y: rename it in f'),
    ('tangent(x*y,x,1)', 'The line uses y: rename it in f'),
    ('tangent(x^2,x)', WRONG), ('tangent(x^2,2,x)', WRONG), ('tangent([x,x^2],x,1)', WRONG),
    ('tangent(x^2,x,x)', WRONG), ('tangent(x^2,x=1,2)', WRONG),
    ('csquare(x^3+1,x)', QUAD), ('csquare(x+1,x)', QUAD), ('csquare(5,x)', QUAD),
    ('csquare(1/x^2,x)', QUAD), ('csquare([x^2,x],x)', QUAD),
    ('csquare((sin(b)^2+cos(b)^2-1)*x^2+x,x)', QUAD), ('csquare(x^2+x,2)', 'Invalid argument'),
    ('quo(x^2+1,0,x)', 'Division by zero'), ('rem(x^2+1,x-x,x)', 'Division by zero'),
    ('rem(x^2+1,(x+1)^2-x^2-2x-1,x)', 'Division by zero'),
    ('quo(17,5)', 'No variable in the polynomials'),
    ('quo(sin(x),x,x)', POLY), ('rem(1/x,x,x)', POLY), ('quo(x^50,x-1,x)', POLY),
    ('quo(oo*x,x,x)', POLY), ('csquare(oo*x^2+x,x)', QUAD),
    ('rem(x^5,(sqrt(2)+sqrt(3)-sqrt(5+2*sqrt(6)))*x^2+x-1,x)', 'Cannot compare with 0'),
    ('quo([x,1],x,x)', POLY), ('quo(x,x=1,x)', POLY),
])
def test_messages(line, message):
    assert go(line) == ('msg', message)


def test_degree_mode_and_decimals():
    C.fresh()
    R.SET['deg'] = 1
    try:
        kind, text = R.go(('eval', 'tangent(sin(x),x,0)'))[:2]
    finally:
        R.SET['deg'] = 0
    assert (kind, text) == ('ans', 'y=pi*x/180')
    assert go('csquare(x^2+1.5x,x)') == ('ans', '(x+0.75)^2-0.5625')


@pytest.mark.oracle
@pytest.mark.parametrize('f, a', [
    ('x*e^(-x)', '2'), ('sin(x)/x', 'pi/2'), ('x^x', '2'), ('ln(x^2+1)', '-1'), ('atan(2*x)', '1'),
    ('(x^2+1)/(x-3)', '1/2'), ('sqrt(x^2+3*x)', '1'), ('cos(x)^3', 'pi/4'), ('1/sqrt(x)', '9'),
    ('tan(x)', 'pi/6'), ('e^(sin(x))', '0'), ('ln(sin(x))', 'pi/6'), ('cosh(x)', '1')])
def test_tangent_oracle(f, a):
    kind, text = go('tangent(' + f + ',x,' + a + ')')
    assert kind == 'ans' and text[:2] == 'y=' and 'tangent' not in text
    x = sympy.Symbol('x', real=True)
    g, p = sym(f), sym(a)
    want = g.subs(x, p) + g.diff(x).subs(x, p) * (x - p)
    line = sym(text[2:])
    for t in (0, 1):
        assert abs(sympy.N((line - want).subs(x, t), 30)) < 1e-25, text


@pytest.mark.oracle
def test_division_and_square_oracle():
    r = random.Random(7)
    x = sympy.Symbol('x', real=True)
    for case in range(25):
        ps = []
        for n in (r.randint(1, 7), r.randint(1, 4)):
            p = sympy.Integer(r.choice((-3, -1, 1, 2, 5))) * x ** n
            for j in range(n):
                p += sympy.Rational(r.randint(-6, 6), r.choice((1, 1, 2, 3))) * x ** j
            ps.append(p)
        a, b = ps
        if case % 3 == 0:                                   # a symbolic coefficient
            b = b + sympy.Symbol('k', real=True)
        s = ','.join(str(p).replace('**', '^').replace(' ', '') for p in (a, b))
        want = sympy.div(a, b, x)
        for name, w in zip(('quo', 'rem'), want):
            kind, text = go(name + '(' + s + ',x)')
            assert kind == 'ans' and name not in text, s
            assert sympy.expand(sym(text) - w) == 0, (name, s, text)
        q = sympy.Rational(r.randint(1, 9), r.choice((-1, 2))) * x ** 2 + r.randint(-9, 9) * x
        q += sympy.Rational(r.randint(-9, 9), 4)
        kind, text = go('csquare(' + str(q).replace('**', '^') + ')')
        c = sym(text)
        assert kind == 'ans' and sympy.expand(c - q) == 0, text
        assert (c - c.subs(x, sympy.Rational(-1, 2) * q.coeff(x, 1) / q.coeff(x, 2))).is_Add is False
