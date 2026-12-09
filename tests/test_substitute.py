"""Typed names of other systems, unknown functions, and the substitution E | x=2, y=3
(docs/notes/T1.3.md, "Names before a parenthesis" and "Substitution")."""
import random

import pytest
import sympy

import cascheck as C
import draw as D
import keyscript as KS
import parse as P
import run as R


@pytest.fixture(autouse=True)
def session():
    C.fresh()


def out(s):
    return R.go(('eval', s))[1]


@pytest.mark.parametrize('s, want', [
    ('arctan(1)', 'pi/4'), ('arcsin(1/2)', 'pi/6'), ('arccos(0)', 'pi/2'), ('arcsec(2)', 'pi/3'),
    ('arccot(1)', 'pi/4'), ('arcsinh(0)', '0'), ('arsinh(0)', '0'), ('artanh(1/2)', 'ln(3)/2'),
    ('arcsinx', 'asin(x)'), ('arctan x', 'atan(x)'), ('xarcsin(1/2)', 'pi*x/6'),
    ('2arctan(x)^2', '2*atan(x)^2'), ('arclen(x^(3/2),x,0,4)', None),
    ('fnint(x^2,x,0,1)', '1/3'), ('fnInt(x^2,x,0,1)', '1/3'), ('nint(x^2,x,0,1)', '1/3'),
    ('nderiv(x^2,x,3)', '6'), ('nDeriv(x^2,x,3,0.001)', '6'), ('2nderiv(t^3,t,2)+1', '25'),
    ('derivative(x^3,x)', '3*x^2'), ('nsolve(2*x=3,x)', 'x=3/2'), ('zeros(x^2-4,x)', 'x=-2,x=2'),
    ('root(-8,3)', '-2'), ('logbase(8,2)', '3'), ('apart(1/(x^2-1),x)', None),
    ('comdenom(1/x+1/y)', '(x+y)/(x*y)'), ('sgn(-3)', '-1'), ('ceiling(7/3)', '3'),
    ('Solve(x=1,x)', 'x=1'), ('SIN(0)', '0'),
    ('re(3+4*i)', '3'), ('Re(3+4*i)', '3'), ('Im(3+4*i)', '4'), ('im(x)', '0'), ('1+GCD(4,6)', '3'),
])
def test_names_of_other_systems(s, want):
    r = R.go(('eval', s))
    assert r[0] == R.R_ANS, r
    assert want is None or r[1] == want


@pytest.mark.parametrize('s, name', [
    ('csolve(x^2+1=0,x)', 'csolve'), ('texpand(sin(2*x))', 'texpand'), ('sovle(x=1,x)', 'sovle'),
    ('expnad((x+1)^2)', 'expnad'), ('xgcd(4,6)', 'xgcd'), ('dim(2)', 'dim'), ('are(x)', 'are'), ('versin(x)', 'versin'),
    ('haversin(x)', 'haversin'), ('Arcsin(x)', 'Arcsin'), ('cr(5,2)', 'cr'), ('xre(x)', 'xre'),
    ('fmin(x^2,x,0,1)', 'fmin'), ('xdiff(x^2,x)', 'xdiff'), ('foo(2)=5', 'foo'), ('x2(3)', 'x2'),
    ('sin2(x)', 'sin2'), ('xapprox(2)', 'xapprox'), ('abcdefghijklmnopq(2)', 'abcdefghijklm'),
])
def test_unknown_function(s, name):
    assert R.go(('eval', s))[:2] == (R.R_MSG, 'Unknown function: ' + name)
    assert not R.VARS and not R.FUNCS


@pytest.mark.parametrize('s, want', [
    ('xsin(x)', 'x*sin(x)'), ('xysin(x)', 'x*y*sin(x)'), ('2pirsin(x)', '2*pi*r*sin(x)'),
    ('ab(x+1)', 'a*b*(x+1)'), ('2xln(x)', '2*x*ln(x)'), ('xsqrt(4)', '2*x'),
    ('xyzabs(4)', '4*x*y*z'), ('xd(x^2,x)', '2*x^2'), ('g(x)', 'g(x)'),
    ('diff(g(x),x)', 'diff(g(x),x)'), ("desolve([y'=y,y(0)=1],y)", 'y=e^x'),
])
def test_products_and_generic_functions_stay(s, want):
    assert out(s) == want


def test_user_functions_win():
    assert out('area(r)=r^2') == 'area(r) defined'
    assert (out('area(3)'), out('2area(3)'), out('xarea(3)')) == ('9', '18', '9*x')
    assert out('root(x)=x+1') == 'root(x) defined' and out('root(2)') == '3'
    assert out('nderiv(x)=x+7') == 'nderiv(x) defined' and out('nderiv(2)') == '9'
    assert out('far(x)=near(x)+1') == 'far(x) defined'      # defined in any order
    assert out('far(1)') == 'Unknown function: near'
    assert out('near(x)=2*x') == 'near(x) defined' and out('far(1)') == '3'


def test_other_names_in_a_definition():
    assert out('p(t)=nderiv(x^3,x,t)+fnint(x,x,0,t)') == 'p(t) defined'
    assert out('p(2)') == '14'


@pytest.mark.parametrize('s', ['arcsecx', 'arccot x'])
def test_arcsec_needs_a_parenthesis(s):
    assert out(s) == 'Missing ('


@pytest.mark.parametrize('s, want', [
    ('x^2 | x=3', '9'), ('x*y | x=2, y=3', '6'), ('x*y|x=2 and y=3', '6'), ('x*y|x=2|y=3', '6'),
    ('x+2*y|x=y,y=x', '2*x+y'),                             # all at once
    ('diff(x^3,x) | x=2', '12'), ('diff(x^3,x)|x=a+1', '3*(a+1)^2'), ('d(x^3,x)|x=2', '12'),
    ('integrate(x^2,x)|x=3', '9'), ('factor(x^2-1)|x=3', '8'),
    ('(x^2|x=3)+x', 'x+9'), ('[x|x=1,y]', '[1,y]'), ('[x,y]|x=1,y=2', '[1,2]'),
    ('sin(x|x=pi)', '0'), ('(x^2|x=3', '9'), ('((x+y|x=y)|y=3)', '6'),
    ('sqrt(x^2)|x=i', 'i'), ('x^2|x=2.5', '6.25'), ('x^2=4|x=2', 'true'), ('a*x=4|a=2', 'x=2'),
    ('x^2|theta=3', 'x^2'), ('theta^2|theta=3', '9'), ('g(x)|x=2', 'g(2)'),
    ("desolve(y'=y,y)|C1=2", 'y=2*e^x'), ('taylor(sin(x),x=0,3)|x=1/2', '23/48'),
    ('diff(abs(x),x)|x=-2', '-1'), ('diff(a*x^2,x)|a=3', '6*x'), ('diff(x^5,x,n)|n=2', '20*x^3'),
    ('diff(a*x^2,x)|a=x', '2*x^2'), ('arclen(a*x,x,0,1)|a=0', '1'), ('arclen(3*x/4,x,0,a)|a=4', '5'),
    ('diff(x*floor(a),x)|a=5/2', '2'), ('x^2|x=diff(t^2,t)', '4*t^2'),
])
def test_substitution(s, want):
    r = R.go(('eval', s))
    assert (r[0], r[1]) == (R.R_ANS, want)


@pytest.mark.parametrize('s', ['1/x|x=0', 'x/x|x=0', 'diff(1/x,x)|x=0', 'diff(ln(x),x)|x=0',
                               'tan(x)|x=pi/2', 'ln(x)|x=0', 'x/y|x=0,y=0'])
def test_a_pole_is_undefined(s):
    assert R.go(('eval', s))[:2] == (R.R_MSG, 'Undefined')


@pytest.mark.parametrize('s, want', [
    # the generic value must not be used where its conditions fail
    ('sum(r^k,k,0,oo)|r=2', 'Diverges (the terms do not go to 0)'),
    ('sum(r^k,k,0,oo)|r=1/2', '2'), ('solve(sqrt(x)=a,x)|a=-2', 'No solution'),
    ('solve(a*x=0,x)|a=0', 'Every x is a solution'), ('integrate(x^a,x,0,1)|a=2', '1/3'),
    ('integrate(x^a,x)|a=-1', 'ln(abs(x))'), ('sum(k^2,k,1,n)|n=10', '385'),
    ('integrate(a*x,x,0,1)|a=x', 'x/2'),                    # no capture of the variable
    ('limit(sin(a*x)/x,x,0)|a=2', '2'), ('limit(sin(x)/x,x=a)|a=0', '1'), ('solve(x^2=a,x)|a=4', 'x=-2,x=2'),
    # the variable of an unevaluated command, a corner, a jump
    ('diff(g(x),x)|x=2', 'Cannot substitute here'), ('integrate(x^x,x)|x=2', 'Cannot substitute here'),
    ('diff(abs(x),x)|x=0', 'Cannot substitute here'), ('nderiv(abs(x),x,0)', 'Cannot substitute here'),
    # a definite integral in a line that is evaluated first: its value in a may not hold
    ('integrate(1/t^2,t,1,a)+diff(a,a)|a=-1', 'Cannot substitute here'),
    ('diff(integrate(1/(t-a)^2,t,0,1),a)|a=1/2', 'Cannot substitute here'),
    ('integrate(1/t^2,t,1,a)|a=diff(-t,t)', 'Cannot substitute here'),
    ('(integrate(1/t^2,t,1,a)|a=b)+diff(b,b)|b=-1', 'Cannot substitute here'),
    ('integrate(t,t,0,1)+diff(a^2,a)|a=3', '13/2'), ('integrate(a*t,t,0,1)+diff(b,b)|a=c', 'c/2+1'),
    ('diff(integrate(sin(t),t,0,x),x)|x=pi/2', '1'), ('d(int(a*t,t,0,x),x)|x=3', '3*a'),
    ('diff(floor(x))|x=2', 'Cannot substitute here'),
    ('diff(floor(x),x)|x=2', 'Cannot substitute here'), ('nderiv(floor(x),x,2)', 'Cannot substitute here'),
])
def test_parameters_and_bound_variables(s, want):
    assert out(s) == want


@pytest.mark.parametrize('s', ['x^2|', 'x^2|x', 'x^2|x>0', 'x^2|2=3', 'x^2|x=1,x=2', 'x^2|e=3',
                               'x^2|x+1=3', 'x^2|sin=3', 'x^2|x=', 'x^2|=3'])
def test_bad_conditions(s):
    assert R.go(('eval', s))[:2] == (R.R_MSG, 'Use | name=value')


def test_missing_left_side():
    assert out('|x=3') == 'Missing operand' and out('sin(|x=3)') == 'Missing operand'


def test_stored_values_give_way():
    for s in ('x=5', 'a=7', 'b=x+1', 'f(t)=a*t+x'):
        out(s)
    assert out('x^2|x=3') == '9' and out('diff(x^2,x)|x=3') == '6'
    assert out('x^2|x=x+1') == '36'                         # the value is read outside
    assert out('(x^2|x=3)+x') == '14'
    assert out('nderiv(x^2,x,x)') == '10'
    assert out('f(2)|a=3') == '11' and out('f(2)|a=3,x=1') == '7'
    assert out('x') == '5' and out('a') == '7'


def test_store_and_definition():
    assert out('y=x*z|x=2,z=3') == '6' and R.VARS['y'] == '6'
    assert out('x^2|x=3=>w') == '9' and R.VARS['w'] == '9'
    assert out('g(a)=x^2|x=a') == 'g(a) defined' and out('g(5)') == '25'
    assert out('ans()*x|x=2') == '50'


def test_degrees():
    R.SET['deg'] = 1
    assert out('sin(x)|x=30') == '1/2' and out('diff(x*cos(60),x)|x=1') == '1/2'


def test_steps_of_a_substituted_command():
    r = R.go(('eval', 'solve(a*x=4,x)|a=2'))
    assert r[1] == 'x=2' and r[3] & R.F_STEPS
    assert R.go(('steps', len(R.HIST) - 1))[0] == R.R_ANS and R.STEPS
    assert not R.go(('eval', 'diff(x^2,x)|x=2'))[3] & R.F_STEPS


def test_against_sympy():
    """Random rational expressions and their derivatives at rational points."""
    r = random.Random(13)
    x, y = sympy.symbols('x y')
    for _ in range(60):
        c = [r.randint(-4, 4) for _ in range(6)]
        e = '(%d*x^2+(%d)*x*y+(%d))/(x^2+(%d)*y+(%d))+(%d)*y^3' % tuple(c)
        p, q = (sympy.Rational(r.randint(-5, 5), r.randint(1, 4)) for _ in range(2))
        for s, f in ((e, None), ('diff(%s,x)' % e, x), ('nderiv', y)):
            v = sympy.sympify(e.replace('^', '**'))
            line = '%s|x=%s,y=%s' % (s, p, q)
            if s == 'nderiv':
                line = 'nderiv(%s,y,%s)|x=%s' % (e, q, p)
            den = (x**2 + c[3]*y + c[4]).subs({x: p, y: q})
            got = R.go(('eval', line))
            if den == 0:
                assert got[1] == 'Undefined', line
                continue
            v = (v.diff(f) if f is not None else v).subs({x: p, y: q})
            assert sympy.Rational(got[1]) == v, line


def test_bars_is_idempotent():
    for s in ('x*y|x=2,y=3', '[x|x=1,(y|y=2)]', 'f(x|x=1,2)', '1+2', 'x|x=(y|y=3)'):
        t = P.bars(P.lex(s))
        assert P.bars(t) == t, s


def test_the_test_menu_types_it_and_the_editor_draws_it():
    s = KS.run('x^(2{2nd,math}8x=3{enter}')
    h = s.mods['run'].HIST
    assert h[-1][:2] == ['x^2|x=3', '9']
    s = KS.run('x^(2{2nd,math}8x=3{enter}{up}{left}{enter}{enter}')     # the input pasted back
    h = s.mods['run'].HIST
    assert len(h) == 2 and h[0][:2] == h[1][:2] == ['x^2|x=3', '9']
    s = KS.run('x{2nd,math}8{enter}')                       # an operand is missing
    assert not s.mods['run'] or not s.mods['run'].HIST
    for mode in (1, 2):
        assert D.mlayout('x^(2)|x=3,y=(1)/(2)', mode) is not None


# -- together with the other commands of 1.3.0 -------------------------------------------------------

@pytest.mark.parametrize('s, want', [
    ('diff(x^2*y^2,x,y)|x=1,y=2', '8'), ('diff(x^2*y^2,x,y)|y=2', '8*x'),
    ('diff(x^2*y^3,x,y,2)|y=2', '24*x'), ('diff(x^2*y^3,x,y,n)|n=2', '12*x*y'),
    ('diff(x^5,x,n)|n=2', '20*x^3'), ('diff(a*x^2*y,x,y)|a=3', '6*x'),
    ('diff(x^5*y,x,n,y)|n=2,y=3', None), ('diff(x^5,x,n)|n=2,x=1', None),
    ('diff(x^2+y^2=1,x)|x=3,y=4', '-3/4'), ('diff(x^2+y^2=1,x)|y=4', '-x/4'),
    ('tangent(x^2,x,a)|a=1', 'y=2*x-1'), ('tangent(x^2,x=a)|a=1', 'y=2*x-1'),
    ('tangent(x^2,x,1)|x=3', 'y=5'), ('(tangent(x^2,x,a)|a=1)|x=3', 'y=5'),
    ('tangent(floor(x),x,a)|a=2,x=3', None),
    ('tangent(abs(x-a),x,1)|a=1', 'Cannot find a slope there'),
    ('csquare(x^2+b*x+c,x)|b=6,c=5', '(x+3)^2-4'), ('csquare(x^2+6*x+5,x)|x=1', '12'),
    ('quo(a*x^2+1,a*x,x)|a=0', 'Division by zero'), ('quo(a*x^2+1,a*x,x)|a=0,x=1', None),
    ('quo(x^3-1,x-1,x)|x=2', '7'), ('rem(x^2+a,x-1)|a=2', '3'),
    ('div([x^2,y^2],[x,y])|x=1,y=2', '6'), ('curl([-y*x,x,0],[x,y,z])|x=1', '[0,0,2]'),
    ('grad(x^2*y)|x=1,y=2', '[4,1]'), ('grad(floor(x),[x])|x=2', None),
    ('norm([x,1])|x=i', 'sqrt(2)'), ('dot([x,1],[2,y])|x=1,y=5', '7'),
    ('(integrate([1,x],x)+[1,2])|x=2', '[3,4]'), ('integrate([1,2]*x,x,0,a)|a=1', '[1/2,1]'),
    ('gcd(a,6)|a=4', '2'), ('re(x)|x=3+4*i', '3'), ('nCr(n,2)|n=5', '10'),
    ('solve(x^2>4,x)|x=3', 'true'), ('solve(x^2>4,x)|x=1', 'false'),
    ('solve(x^2>4,x)|x=t', 't<-2 or 2<t'),
    ('solve((x-1)^2*(x-3)^2<=0,x)|x=3', 'true'), ('x<2 or x>3|x=1', 'true'), ('(x<2 or x>3)|x=5/2', 'false'),
    ('x<2 or x>y|x=1', 'true'), ('1<2 or 3<2', 'true'),
    ('solve(a*x>1,x)|a=2', 'x>1/2'), ('solve((x-2)*(x+a)/(x-2)>0,x)|a=3', '-3<x<2 or x>2'),
    ('solve(((x-2)/(x-2)|x=t)>0,t)', 't<2 or t>2'),         # the typed domain of the final code
    ('solve(((x-2)/(x-2)+diff(x,x)|x=t)>0,t)', 'Cannot solve'),
    ('x^2|x=1 or x=2', 'Use | name=value'),
])
def test_with_the_new_commands(s, want):
    assert out(s) == (want or 'Cannot substitute here')


@pytest.mark.parametrize('s, want', [
    ('diff(mod(x,3),x)|x=3', None), ('nderiv(mod(x,3),x,3)', None),     # no derivative at a jump
    ('diff(round(x),x)|x=1/2', None),
    ('factor(conj(x)*x)|x=i', None), ('factor(abs(x)^2-1)|x=i', None),  # conj(x) = x: x is real
    ('conj(x)*x|x=i', '1'), ('diff(x^2,x)|x=i', '2*i'), ('factor(conj(x)*x)|x=3', '9'),
])
def test_what_a_command_loses(s, want):
    assert out(s) == (want or 'Cannot substitute here')


def test_the_remainder_of_a_series_in_ans():
    out('taylor(ln(x),x=1,3)')
    assert out('ans()|x=1') == '0'
    out('taylor(ln(x),x=1,2)')
    assert out('ans()|x=1/2') == '-5/8'


@pytest.mark.parametrize('s, want', [
    ('1<2<3', 'true'), ('1<5<3', 'false'), ('3>2>1', 'true'), ('3>2>5', 'false'),
    ('1<x<3|x=5', 'false'), ('1<x<3|x=2', 'true'), ('1<=x<3|x=1', 'true'), ('1<x<3', '1<x<3'),
    ('solve(1<2<x,x)', 'x>2'), ('1<2<3<2', 'false'), ('1<2<sqrt(5)', '2<sqrt(5)'),
    ('[1<2,true<3]', '[true,true<3]'), ('solve(x=x,x)<3', 'true<3'),
])
def test_chain_of_numbers(s, want):
    assert out(s) == want


@pytest.mark.parametrize('s, want', [
    ('xarcsec(2)', 'pi*x/3'), ('xarccsc(2)', 'pi*x/6'), ('abarccot(1)', 'pi*a*b/4'),
    ('2arcsec(2)', '2*pi/3'),
])
def test_factor_before_arcsec(s, want):
    assert out(s) == want
