"""Implicit differentiation: diff of an equation (docs/notes/HISTORY.md).

diff(l=r, x, [y or n]) is dy/dx of the curve l=r, -F_x/F_y with F = l-r; an order above 1
differentiates the last one again along the curve. SymPy's idiff is the oracle.
"""
import pytest
import sympy as S

import cascheck as C
import node as K
import run as R

X, Y, T, RR = S.symbols('x y t r')
NAMES = {'x': X, 'y': Y, 't': T, 'r': RR, 'e': S.E}


@pytest.fixture(autouse=True)
def session():
    C.fresh()
    del R.STEPS[:]
    yield


def ans(text):
    rec = R.go(('eval', text))
    assert rec[0] == 'ans', (text, rec)
    return rec[1]


def expr(text):
    return S.sympify(text.replace('^', '**'), locals=NAMES)


A, B = S.symbols('a b')
NAMES.update({'a': A, 'b': B})


def oncurve(got, want, g):
    """got = want on the curve g = 0: equal, or a polynomial g whose numerator of got-want
    divides to 0 (the answer used the equation)."""
    if S.simplify(got - want) == 0:
        return True
    num = S.numer(S.together(got - want))
    return g.is_polynomial(X, Y) and S.reduced(S.expand(num), [S.expand(S.numer(S.together(g)))],
                                                X, Y)[1] == 0


@pytest.mark.oracle
@pytest.mark.parametrize('eq, order', [
    ('2*y+6*x=0', 1), ('2*y+6*x=0', 2), ('x^2+y^2=25', 1), ('x^2+y^2=25', 2), ('x^2+y^2=25', 3),
    ('x^2+y^2=25', 4), ('x^2-y^2=1', 2), ('x^3+y^3=6*x*y', 1), ('x^3+y^3=6*x*y', 2),
    ('x^3+y^3=6*x*y', 3), ('sin(x*y)=x', 1), ('sin(x*y)=x', 2), ('e^y=x', 2), ('x*y=1', 2),
    ('x*y=1', 3), ('y=x^2', 1), ('y^2=x^3+x', 2), ('x^2/4+y^2/9=1', 2), ('x^2+y^2=r^2', 1),
    ('x^2+y^2=r^2', 2), ('x^2/a^2+y^2/b^2=1', 2), ('x^2+x*y+y^2=7', 2),
    ('cos(y)+x*y=x^2', 1), ('cos(y)+x*y=x^2', 2)])
def test_matches_the_implicit_derivative(eq, order):
    left, right = eq.split('=')
    g = expr(left) - expr(right)
    want = S.idiff(g, Y, X, order)
    got = expr(ans('diff(' + eq + ',x,y' + (',%d' % order if order > 1 else '') + ')'))
    assert oncurve(got, want, g), (eq, order, got, want)


@pytest.mark.parametrize('eq, order, want', [
    ('x^2+y^2=25', 2, '-25/y^3'), ('x^2+y^2=25', 3, '-75*x/y^5'), ('x^2-y^2=1', 2, '-1/y^3'),
    ('x^3+y^3=6*x*y', 2, '16*x*y/(2*x-y^2)^3'), ('x^2/4+y^2/9=1', 2, '-81/(4*y^3)'),
    ('x^2+y^2=r^2', 2, '-r^2/y^3'), ('x^2/a^2+y^2/b^2=1', 2, '-b^4/(a^2*y^3)'),
    ('y^2=x^3+x', 2, '(3*x^4+6*x^2-1)/(4*y^3)'), ('x^2+x*y+y^2=7', 2, '-42/(x+2*y)^3'),
    # not smaller with the equation, or no polynomial: as before
    ('x*y=1', 2, '2*y/x^2'), ('e^y=x', 2, '-e^(-2*y)'),
    ('sin(x*y)=x', 2, 'sin(x*y)/(x*cos(x*y)^3)+2*y/x^2-2/(x^2*cos(x*y))'),
    ('x^3+y^3=6*x*y', 1, '-3*(2*y-x^2)/(6*x-3*y^2)')])
def test_the_original_equation_as_a_class(eq, order, want):
    assert ans('diff(%s,x,y,%d)' % (eq, order)) == want


def test_no_equation_is_a_mixed_partial():
    assert ans('diff(x^2*y^3,x,y)') == '6*x*y^2'
    assert ans('diff(x^2+y^2-25,x,y,2)') == '0'


def test_the_users_example():
    assert ans('diff(2y+6x=0,x)') == '-3'
    assert ans('diff(x^2+y^2=25,x)') == '-x/y'


def test_the_dependent_variable():
    assert ans('diff(x^2+y^2=25)') == '-x/y'            # x is the default variable
    assert ans('diff(x^2+y^2=25,y)') == '-y/x'          # the only other one depends on y
    assert ans('diff(x^2+t^2=r^2,x,t)') == '-x/t'       # named
    assert ans('diff(x^2+y^2=r^2,x)') == '-x/y'         # several others: y
    assert ans('diff(x^2+y^2=25,x,y)') == '-x/y'


@pytest.mark.parametrize('text, message', [
    ('diff(x^2+t^2=r^2,x)', 'Which variable? diff(eq,x,y)'),    # t or r?
    ('diff(x^2=4,x)', 'Which variable? diff(eq,x,y)'),          # nothing depends on x
    ('diff(x^2+y^2=25,x,x)', 'Invalid argument'),
    ('diff(x^2+y^2=25,x,0)', 'Invalid argument'),
    ('diff(x^2+y^2=25,x,1/2)', 'Invalid argument'),
    ('diff(x^2+r^2=25,x,y)', 'Invalid argument'),               # F_y = 0
    ('diff(sin(y)^2+cos(y)^2=x,x)', 'Invalid argument')])       # F_y = 0 after simplifying
def test_no_derivative_is_a_message(text, message):
    assert R.go(('eval', text))[:2] == ('msg', message)
    assert K.NN == K.BASE


def test_other_relations_and_expressions_are_unchanged():
    assert ans('diff(x^2+y^2<25,x)') == 'diff(x^2+y^2<25,x)'
    assert ans('diff(x^2+y^2,x)') == '2*x'
    assert ans('diff(x^3,x,2)') == '6*x'


def steps(text):
    ans(text)
    rec = R.go(('steps', len(R.HIST) - 1))
    assert rec[0] == 'ans', rec
    out = R.STEPS[1:]
    del R.STEPS[:]
    return out


def test_steps_differentiate_both_sides_and_solve():
    assert steps('diff(x^2+y^2=25,x)') == [
        ('Differentiate both sides', 'diff(x^2+y^2,x)=diff(25,x)'),
        ('Chain rule: y depends on x', '2*x+2*y*diff(y,x)=0'),
        ('Solve for the derivative', 'diff(y,x)=-x/y'),
        ('Answer', 'diff(y,x)=-x/y')]
    got = steps('diff(x^2+y^2=25,x,2)')
    assert got[3:] == [('Differentiate again', 'diff(diff(y,x),x)=-(x^2+y^2)/y^3'),
                       ('Use the original equation', 'x^2+y^2=25'),
                       ('Answer', 'diff(diff(y,x),x)=-25/y^3')]
    got = steps('diff(x^3+y^3=6*x*y,x,y,2)')
    assert [s[0] for s in got[-2:]] == ['Use the original equation', 'Answer']
    assert got[-1][1] == 'diff(diff(y,x),x)=16*x*y/(2*x-y^2)^3'
    got = steps('diff(x^2+y^2=25,x,3)')
    assert [s[0] for s in got[3:]] == ['Differentiate again', 'Differentiate again',
                                       'Use the original equation', 'Answer']
    for eq in ('sin(x*y)=x', 'x*y=1'):     # the equation gives nothing simpler: no such step
        got = steps('diff(%s,x,2)' % eq)
        assert [s[0] for s in got[-2:]] == ['Differentiate again', 'Answer']
        assert got[-1][1] == got[-2][1]
    assert steps('diff(x^2+t^2=r^2,x,t)')[1][0] == 'Chain rule: t depends on x'
