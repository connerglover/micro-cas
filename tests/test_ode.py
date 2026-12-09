"""ODE residuals, independent exact solutions, resonance and initial conditions."""
import pytest
import sympy

import node as K
import parse as P
import run as R
import ode as OD
from test_norm import drive, nd, to_sympy


@pytest.fixture(autouse=True)
def session(monkeypatch):
    for name, value in (('ANS', None), ('HIST', []), ('VARS', {}), ('FUNCS', {}),
                        ('MODS', {}), ('LOADED', []), ('USE', {}), ('PINNED', []),
                        ('LIVE', {}), ('NEEDED', []), ('CLOCK', [0])):
        monkeypatch.setattr(R, name, value)
    monkeypatch.setattr(R, 'SET', {'deg': 0})
    monkeypatch.setattr(P, 'SESS', R)
    R.need('ode')


X, Y, YP, YPP = sympy.symbols("x y y' y''", real=True)


def residual(equation, sol):
    """Verify either an explicit solution or a first-order implicit solution."""
    eq = nd(equation)
    t = K.N[eq]
    f = to_sympy(t[1]) - to_sympy(t[2]) if t[0] == K.EQ else to_sympy(eq)
    t = K.N[sol]
    assert t[0] == K.EQ, t
    lhs, rhs = to_sympy(t[1]), to_sympy(t[2])
    if lhs == Y:
        value = rhs
        delta = f.subs({Y: value, YP: sympy.diff(value, X), YPP: sympy.diff(value, X, 2)}, simultaneous=True)
    else:
        implicit = lhs - rhs
        # On each domain interval d(log|u|)=u'/u; equilibrium zeros are separate answers.
        implicit = implicit.replace(
            lambda z: z.func == sympy.log and z.args[0].func == sympy.Abs,
            lambda z: sympy.log(z.args[0].args[0]))
        slope = -sympy.diff(implicit, X) / sympy.diff(implicit, Y)
        delta = f.subs(YP, slope)
    assert sympy.simplify(sympy.expand_trig(delta)) == 0, (f, lhs, rhs, delta)


@pytest.mark.oracle
@pytest.mark.parametrize('equation', [
    "y'=x*y", "y'+y=exp(x)", "y'+2*y=x", "y'=x", "y'=0",
    "y'+2*y/x=x^2", "y'=x*y^2", "y'=x*(1+y^2)", "y'+y=x*y^2",
    "y'=y*(1-y)", "y'=y^3", "y*y'=y",
    "y''+y=0", "y''-3*y'+2*y=0", "y''+2*y'+y=0", "y''=0",
    "y''-3*y'+2*y=exp(3*x)", "y''+y=sin(x)", "y''+y=cos(x)",
    "y''-2*y'+y=exp(x)", "y''+4*y=x^2", "y''=x^2",
    "y''+2*y'+5*y=exp(x)*cos(2*x)", "y''+y=x*sin(x)",
    "y''+y=cos(2*x+1)", "y''+y=sin(2*x+1)",
    "2*y''+3*y'+y=x^2+sin(x)", "y''+y=exp(x)+x+cos(2*x)",
])
def test_general_solution_residual(equation):
    result = R.go(('eval', 'desolve(' + equation + ',y)'))
    assert result[0] == 'ans' and 'desolve(' not in result[1], result
    out = nd(result[1])
    sols = K.N[out][1:] if K.N[out][0] == K.LST else (out,)
    assert sols
    for sol in sols:
        residual(equation, sol)
    K.reset()


@pytest.mark.parametrize('text,expected', [
    ("desolve([y'=x*y,y(0)=2],y)", '2*exp(x^2/2)'),
    ("desolve([y'+y=exp(x),y(0)=1],y)", '(exp(x)+exp(-x))/2'),
    ("desolve([y''+y=0,y(0)=1,y'(0)=0],y)", 'cos(x)'),
    ("desolve([y''+4*y=0,y(0)=0,y'(0)=2],y)", 'sin(2*x)'),
    ("desolve([y''+2*y'+y=0,y(0)=1,y'(0)=0],y)", '(1+x)*exp(-x)'),
    ("desolve([y''+y=sin(x),y(0)=0,y'(0)=0],y)", '(sin(x)-x*cos(x))/2'),
    ("desolve([y''=2,y(1)=3,y'(1)=4],y)", 'x^2+2*x'),
    ("desolve([y'=y^2,y(0)=0],y)", '0'),
    ("desolve([y'+y=x*y^2,y(0)=0],y)", '0'),
    ("desolve([y'=y*(1-y),y(0)=1],y)", '1'),
])
def test_initial_conditions(text, expected):
    result = R.go(('eval', text))
    assert result[0] == 'ans', result
    out = nd(result[1])
    assert K.N[out][0] == K.EQ, result
    assert sympy.simplify(to_sympy(K.N[out][2]) - to_sympy(nd(expected))) == 0, result
    K.reset()


def test_implicit_initial_condition():
    result = R.go(('eval', "desolve([y'=x*y^2,y(0)=1],y)"))
    assert result[0] == 'ans' and 'C1' not in result[1], result
    out = nd(result[1])
    residual("y'=x*y^2", out)
    lhs, rhs = K.N[out][1:]
    value = (to_sympy(lhs) - to_sympy(rhs)).subs({X: 0, Y: 1})
    assert sympy.simplify(value) == 0
    K.reset()


def test_inconsistent_initial_conditions():
    result = R.go(('eval', "desolve([y'=y,y(0)=1,y(0)=2],y)"))
    assert result[0] == 'msg' and result[1] == 'No solution', result


def test_independent_variable_three_argument_form():
    result = R.go(('eval', "desolve([y'=t*y,y(0)=1],t,y)"))
    assert result[0] == 'ans', result
    out = nd(result[1])
    assert sympy.simplify(to_sympy(K.N[out][2]) - to_sympy(nd('exp(t^2/2)'))) == 0
    K.reset()


@pytest.mark.parametrize('text', ["desolve(y''+x*y=0,y)", "desolve(y'^2+y=0,y)",
                                  "desolve(y''+y=exp(x^2),y)", "desolve(y'''+y=0,y)",
                                  "desolve(y'''+y'=0,y)"])
def test_unsupported_is_held(text):
    result = R.go(('eval', text))
    assert result[0] == 'ans' and result[1].startswith('desolve('), result


def test_invalid_condition():
    result = R.go(('eval', "desolve([y'=y,y(x)=1],y)"))
    assert result[0] == 'msg' and not result[1].startswith('Internal error'), result


@pytest.mark.parametrize('equation', ["y'=y^3", "y*y'=y"])
def test_division_does_not_lose_equilibrium(equation):
    result = R.go(('eval', 'desolve([' + equation + ',y(0)=0],y)'))
    assert result[0] == 'ans', result
    out = nd(result[1])
    sols = K.N[out][1:] if K.N[out][0] == K.LST else (out,)
    assert nd('y=0') in sols
    K.reset()


@pytest.mark.oracle
@pytest.mark.parametrize('equation, zero', [
    ("y'+y=x*y^3", True),
    ("y'+y=(x+1)*y^3", True),
    ("y'+y=x/y", False),
    ("y'+y=x*y^(1/2)", True),
    ("y'+y=x*y^2", True),
])
def test_bernoulli_rational_exponents(equation, zero):
    result = R.go(('eval', 'desolve(' + equation + ',y)'))
    assert result[0] == 'ans' and 'desolve(' not in result[1], result
    out = nd(result[1])
    sols = K.N[out][1:] if K.N[out][0] == K.LST else (out,)
    assert (nd('y=0') in sols) == zero
    for sol in sols:
        residual(equation, sol)
    # y^(1/2) stays a relation: solved for y it would hold on a part of the line only
    assert any(K.N[sol][1] != nd('y') for sol in sols) == ('1/2' in equation)
    K.reset()


@pytest.mark.parametrize('initial', ('1', '-1'))
def test_cubic_bernoulli_initial_condition_keeps_both_real_branches(initial):
    equation = "y'+y=x*y^3"
    result = R.go(('eval', 'desolve([' + equation + ',y(0)=' + initial + '],y)'))
    assert result[0] == 'ans' and 'desolve(' not in result[1] and 'C1' not in result[1], result
    out = nd(result[1])
    assert K.N[out][0] == K.EQ, result
    residual(equation, out)
    lhs, rhs = K.N[out][1:]
    assert sympy.simplify((to_sympy(lhs) - to_sympy(rhs)).subs({X: 0, Y: int(initial)})) == 0
    K.reset()


def test_cubic_bernoulli_zero_initial_condition_retains_equilibrium():
    result = R.go(('eval', "desolve([y'+y=x*y^3,y(0)=0],y)"))
    assert result[0] == 'ans' and nd(result[1]) == nd('y=0'), result
    K.reset()


@pytest.mark.parametrize('equation', ("y'+y=x*y^3+x^2*y^2", "y'+y=x*y^a"))
def test_non_bernoulli_exponents_remain_held(equation):
    result = R.go(('eval', 'desolve(' + equation + ',y)'))
    assert result[0] == 'ans' and result[1].startswith('desolve('), result


# -- classroom answers: explicit, on the branch of the initial condition ---------------------------

def ans(text):
    result = R.go(('eval', text))
    assert result[0] == 'ans', (text, result)
    return result[1]


@pytest.mark.parametrize('text, want', [
    ("[y'=y/5*(1-y/100),y(0)=3],y", 'y=100/(97*e^(-x/5)/3+1)'),         # the logistic equation
    ("[y'=y/5*(1-y/100),y(0)=20],y", 'y=100/(4*e^(-x/5)+1)'),
    ("[y'=y/5*(1-y/100),y(0)=-5],y", 'y=-100/(21*e^(-x/5)-1)'),
    ("[y'=y/5*(1-y/100),y(0)=100],y", 'y=100'),
    ("[y'=y/5*(1-y/100),y(0)=0],y", 'y=0'),
    ("y'=y/5*(1-y/100),y", 'y=100/(C1*e^(-x/5)+1),y=0'),
    ("y'=k*y*(1-y/m),y", 'y=m/(C1*e^(-k*x)+1),y=0'),
    ("[y'=y^3-y,y(0)=1/2],y", 'y=1/sqrt(3*e^(2*x)+1)'),
    ("[y'=x*y^2,y(0)=1],y", 'y=-2/(x^2-2)'),
    ("y'=x*y^2,y", 'y=-2/(x^2+C1),y=0'),
    ("y'=x/y,y", 'y=sqrt(x^2+C1),y=-sqrt(x^2+C1)'),
    ("[y'=x/y,y(0)=2],y", 'y=sqrt(x^2+4)'),
    ("[y'=x/y,y(0)=-2],y", 'y=-sqrt(x^2+4)'),
    ("[y'=-x/y,y(3)=-4],y", 'y=-sqrt(25-x^2)'),
    ("[y'=(3x^2+4x+2)/(2(y-1)),y(0)=-1],y", 'y=1-sqrt(x^3+2*x^2+2*x+4)'),
    ("[y'=x*e^(-y),y(0)=0],y", 'y=ln((x^2+2)/2)'),
    ("y'=e^y,y", 'y=-ln(C1-x)'),
    ("[y'=(1+y^2)*x,y(0)=1],y", 'y=tan(x^2/2+pi/4)'),
    ("[y'=sqrt(y),y(0)=1],y", 'y=(x/2+1)^2'),
    ("y'=sqrt(y),y", '2*sqrt(y)=x+C1,y=0'),             # right only where x+C1 >= 0: not solved
    ("[y'=x*y/(y+1),y(0)=1],y", 'y+ln(abs(y))=x^2/2+1'),    # cannot be solved for y
    ("[y'=(1-x/10)*(y+1),y(0)=3],y", 'y=4*e^(x-x^2/20)-1'),
])
def test_explicit_answers(text, want):
    assert ans('desolve(' + text + ')') == want


@pytest.mark.parametrize('text, want', [
    # y( is a product, except y(x) and a condition
    ("[y'=y(1-y),y(0)=1/10],y", 'y=1/(9*e^(-x)+1)'),
    ("[y'=k*y(600-y),y(0)=100],y", 'y=600/(5*e^(-600*k*x)+1)'),
    ("[y'=k(600-y),y(0)=200],y", 'y=600-400*e^(-k*x)'),
    ("[y'(x)=2y(x),y(0)=3],y", 'y=3*e^(2*x)'),
    ("[y'=y,y(a)=b],y", 'y=b*e^(x-a)'),
    ("[y''+y=0,y(0)=1,y'(0)=0],y", 'y=cos(x)'),
    ("y'=2y,y(0)=3,y", 'y=3*e^(2*x)'),
    # decimals: exact inside, integers stay integers
    ("[y'=1.2y(1-y),y(0)=0.1],y", 'y=1/(9*e^(-1.2*x)+1)'),
    ("[y'=0.05(70-y),y(0)=200],y", 'y=130*e^(-0.05*x)+70'),
    ("[y''=-9.8,y(0)=10,y'(0)=3],y", 'y=-4.9*x^2+3*x+10'),
    # any letter; t when the line has a t and no x
    ("[p'=p/5*(1-p/100),p(0)=3],p", 'p=100/(97*e^(-x/5)/3+1)'),
    ("[v'=-2(v+17),v(0)=-47],t,v", 'v=-30*e^(-2*t)-17'),
    ("[f'=f(1-f),f(0)=1/2],f", 'f=1/(e^(-x)+1)'),
    ("[y'=y/5*(1-t/10),y(0)=3],y", 'y=3*e^(t/5-t^2/100)'),
    ("y'=t*x,y", 'y=t*x^2/2+C1'),
    ("xy'=y,y", 'y=C1*x'),
    # dy/dx, typed or as a fraction or a derivative
    ("dy/dx=2y-4x,y", 'y=2*x+C1*e^(2*x)+1'),
    ("[dP/dt=P/5(1-P/100),P(0)=20],P", 'P=100/(4*e^(-t/5)+1)'),
    ("[(dv)/(dt)=-2(v+17),v(0)=-47],v", 'v=-30*e^(-2*t)-17'),
    ("diff(y,x)=2y-4x,y", 'y=2*x+C1*e^(2*x)+1'),
    ("[xdy/dx=y,y(1)=3],y", 'y=3*x'),
])
def test_input(text, want):
    assert ans('desolve(' + text + ')') == want


def test_a_call_of_another_letter_is_refused():
    assert R.go(('eval', "desolve(y'=y(k),y)"))[1] == 'Write y*(a), not y(a)'
    assert R.go(('eval', "p'+1"))[1] == "Invalid use of '"      # p' needs desolve


@pytest.mark.parametrize('text, want', [
    ("[y'=k*y,y(1)=2,y(5)=3],y", 'y=2*(3/2)^((x-1)/4),k=ln(3/2)/4'),
    ("[y'=k(600-y),y(0)=200,y(2)=500],y", 'y=600-400*2^(-x),k=ln(2)'),
    ("[y'=k*y,y(0)=8,y(3)=4,y(6)=2],y", 'y=8*2^(-x/3),k=-ln(2)/3'),
    ("[y'=k*y(600-y),y(0)=100,y(1)=200],y", 'y=600/(5*(5/2)^(-x)+1),k=ln(5/2)/600'),
    ("[y'=k*sqrt(y),y(0)=9,y(2)=4],y", 'y=(x/2-3)^2,k=-1'),
    ("[y'=k*y,y(0)=0,y(1)=0],y", 'y=0'),                        # for every k
])
def test_a_second_condition_determines_the_parameter(text, want):
    assert ans('desolve(' + text + ')') == want


def test_the_parameter_must_be_real_and_unique():
    assert R.go(('eval', "desolve([y'=k*y,y(0)=1,y(1)=-2],y)"))[1] == 'No solution'
    assert R.go(('eval', "desolve([y'=k*y,y(0)=8,y(3)=4,y(6)=3],y)"))[1] == 'No solution'
    # the solution through the first point has a pole before the second
    for s in ("[y'=k*y^2,y(0)=1,y(2)=-1],y", "[y'=k*y^2,y(0)=1,y(2)=-2],y", "[y'=k/x^2,y(-1)=1,y(1)=2],y",
              "[y'=k*y*(1-y/10),y(0)=20,y(1)=-5],y"):
        assert ans('desolve(' + s + ')').startswith('desolve(')
    assert ans("desolve([y'=k*y^2,y(0)=1,y(1/2)=2],y)") == 'y=-1/(x-1),k=1'
    for s in ("desolve([y'=k^2*y,y(0)=1,y(1)=2],y)", "desolve([y'=k*(m-y),y(0)=1,y(1)=2],y)"):
        assert ans(s).startswith('desolve(')


def test_worksheet_number_and_follow_up_commands():
    s = ans("desolve([y'=k*y,y(1)=2,y(5)=3],y)").split(',k=')[0][2:]
    assert abs(float(ans('approx(' + s.replace('x', '8') + ')')) - 4.066) < 5e-4
    s = ans("desolve([y'=y/5*(1-y/100),y(0)=3],y)")[2:]
    assert ans('limit(' + s + ',x,inf)') == '100'
    assert ans('solve(' + s + '=50,x)') in ('x=5*ln(97)-5*ln(3)', 'x=5*ln(97/3)')


# right sides g(x)*h(y) and initial values on both sides of every equilibrium and pole
@pytest.mark.oracle
@pytest.mark.parametrize('h, values', [
    ('y*(1-y/10)/2', (-3, 0, 4, 10, 15)), ('(y-1)*(y+2)', (-3, -2, 0, 1, 5)), ('3/y', (-2, 1)),
    ('y^2+4', (-2, 0, 3)), ('-2*y^3', (-1, 0, 2)), ('1/(y+1)', (-3, 0)), ('e^(-2*y)', (-1, 0, 1)),
    ('(y^2+1)/y', (-2, 1)), ('-1/y^2', (-2, 3)), ('-(y-3)/4', (-1, 3, 8)), ('(y+1)^2', (-3, -1, 2)),
])
@pytest.mark.parametrize('g', ['1', 'x', '(1-x/10)', 'cos(x)'])
def test_the_branch_of_the_initial_value(g, h, values):
    for v in values:
        for x0 in (0, 1):
            eq = "y'=%s*(%s)" % (g, h)
            r = ans('desolve([%s,y(%d)=%d],y)' % (eq, x0, v))
            assert r.startswith('y='), (eq, v, r)
            value = to_sympy(nd(r[2:]))
            rhs = to_sympy(nd('%s*(%s)' % (g, h)))
            K.reset()
            assert abs(complex(value.subs(X, x0)) - v) < 1e-9, (eq, v, r)
            # (Abs and sign of SymPy's real cube root: their derivative is right off the zeros)
            for d in (-2e-3, 1e-3, 3e-3):
                at = sympy.Float(x0 + d, 40)
                e = 10 ** sympy.Float(-12, 40)
                slope = (value.subs(X, at + e) - value.subs(X, at - e)) / (2 * e)
                a = slope - rhs.subs({X: at, Y: value.subs(X, at)})
                assert abs(complex(a.evalf(30))) < 1e-7 * (1 + abs(v)) ** 3, (eq, v, r)


# -- the review of the explicit answers (docs/notes/T3.md) ------------------------------------------

@pytest.mark.parametrize('text, want', [
    ("[y'=y^2*sin(x),y(pi)=1/2],y", 'y=1/(cos(x)+3)'),          # was an internal error
    ("y'=y^2*sin(x),y", 'y=1/(C1+cos(x)),y=0'),
    # a start on an equilibrium that is no root of a polynomial
    ("[y'=sin(y),y(0)=pi],y", 'y=pi'),
    ("[y'=3/4*(4-y^2)/y,y(-2)=2],y", 'y=2'),
    ("[y'=2x*sqrt(1-y^2),y(0)=1],y", 'y=1'),                    # asin(y)=x^2+pi/2 has no other point
    ("[y'=5x^2*sqrt(1-y^2),y(0)=1],y", 'asin(y)=5*x^3/3+pi/2,y=1'),     # solved: wrong where x > 0
    ("[y'=2y/x,y(0)=0],y", 'y=C1*x^2'),
    ("[y'=k*x^2,y(0)=0,y(4)=0],y", 'y=0,k=0'),
    # too large to solve for y: the relation, as before
    ("[y'=sec(x)^2*(y^2+4)*y,y(1/2)=e],y",
     '5*(2*ln(abs(y))-ln(abs(y^2+4)))/8=-5*tan(1/2)+5*tan(x)-5*ln(e^2+4)/8+5/4'),
    ("dy/dy=3,y", 'desolve(y^2=3,y)'),
    ("[y'=i*y,y(0)=1],y", 'y=e^(i*x)'),
    # 1/cos, 1/sec and their like are in the table; atan only on its own branch
    ("[y'=cos(y)^2,y(0)=0],y", 'y=atan(x)'),
    ("[y'=x*cos(y)^2,y(0)=pi/4],y", 'y=atan(x^2/2+1)'),
    ("[y'=cos(y)^2,y(0)=pi],y", 'tan(y)=x'),
    ("[y'=x*sec(y),y(0)=0],y", 'y=asin(x^2/2)'),
])
def test_review_answers(text, want):
    assert ans('desolve(' + text + ')') == want


@pytest.mark.parametrize('text', [
    "y'=sqrt(y),y(0)=-2", "y'=2x*sqrt(1-y^2),y(0)=2", "y'=ln(x),y(-1)=0",       # not real there
    "y'=3y/x+sin(2x)*y^3,y(0)=1",       # x^6/y^2 = ... holds at x=0 for every y
    "y'=k*y,y(0)=100,y(2)=0",
])
def test_no_solution(text):
    assert R.go(('eval', 'desolve([' + text + '],y)'))[1] == 'No solution'


@pytest.mark.parametrize('text', [
    "y'=k*y,y'(0)=3,y(0)=1",            # k=3
])
def test_unsolved_is_not_no_solution(text):
    assert ans('desolve([' + text + '],y)').startswith('desolve(')
