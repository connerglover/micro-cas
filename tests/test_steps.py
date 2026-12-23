"""Step-by-step working (docs/notes/STEPS.md).

A steps job parses a history entry again and explains its last command; it records nothing
while ordinary commands run and changes nothing in the session. Every line the walkers show is
checked here against the engine: a derivative line by evaluating both sides, an integral line
by differentiating them.
"""
import pytest
import sympy as S

import cascheck as C
import keyscript as KS
import node as K
import run as R
import sdiff as SD


NONE = 'No steps; the answer is OK'


@pytest.fixture(autouse=True)
def fresh():
    C.fresh()
    del R.STEPS[:]


def steps(text):
    """The (title, line) steps of text's working, or the message when there are none."""
    C.answer(text)
    rec = R.go(('steps', len(R.HIST) - 1))
    assert K.NN == K.BASE
    if rec[0] != 'ans':
        assert R.STEPS == []
        return rec[1]
    out = R.STEPS[1:]
    del R.STEPS[:]
    return out


def titles(text):
    return [s[0] for s in steps(text)]


def split(line):
    """lhs, rhs of a step line: cut at the first '=' outside parentheses."""
    d = 0
    for j, ch in enumerate(line):
        d += (ch == '(') - (ch == ')')
        if ch == '=' and not d:
            return line[:j], line[j + 1:]
    raise AssertionError(line)


def split_top(line, sep):
    d = 0
    out = []
    start = 0
    for j, ch in enumerate(line):
        d += (ch == '(') - (ch == ')')
        if ch == sep and not d:
            out.append(line[start:j])
            start = j + 1
    out.append(line[start:])
    return out


def sx_inert(text):
    """Parse text into SymPy keeping integrate(...) unevaluated (S.Integral) so diff is exact."""
    loc = {c: S.Symbol(c, real=True) for c in 'abcdefghijklmnopqrstuvwxyz'}
    loc.update({'e': S.E, 'i': S.I, 'pi': S.pi, 'oo': S.oo, 'ln': S.log,
                'log': lambda x: S.log(x, 10), 'abs': S.Abs, 'O': S.Order,
                'integrate': S.Integral, 'diff': S.diff, 'true': S.true, 'false': S.false})
    return S.sympify(text.replace('^', '**'), locals=loc)


def same_sym(a, b, var, deriv=False):
    """Check a == b (or d/dvar a == d/dvar b) symbolically or at real sample points in SymPy."""
    x = S.Symbol(var, real=True)
    da = sx_inert(a)
    db = sx_inert(b)
    if deriv:
        da = S.diff(da, x)
        db = S.diff(db, x)
    diff = da - db
    try:
        if diff == 0 or S.simplify(diff) == 0:
            return True
    except Exception:
        pass
    ok = 0
    for pt in (S.Rational(2, 7), S.Rational(3, 8), S.Rational(5, 9), S.Rational(13, 7)):
        try:
            val = complex(diff.subs(x, pt).evalf(25))
            if abs(val) < 1e-8:
                ok += 1
        except Exception:
            pass
    return ok >= 2


DIFFS = ['diff(x^2*sin(x),x)', 'diff(sin(x^2)/x,x)', 'diff(3*x^4-2*x+7,x)',
         'diff(e^(2*x)*ln(x),x)', 'diff(sqrt(x^2+1),x)', 'diff(x^x,x)', 'diff(2^x,x)',
         'diff(tan(3*x)^2,x)', 'diff(x*e^x*cos(x),x)', 'diff(ln(x)/(x^2+1),x)',
         'diff(atan(x/2),x)', 'diff(a*x^3+b,x)', 'diff(1/sin(x),x)']
INTS = ['integrate(x^2+3*x,x)', 'integrate(x*cos(x^2),x)', 'integrate(x*e^x,x)',
        'integrate(x^2*e^x,x)', 'integrate(x^3*e^x,x)', 'integrate(x^2*ln(x),x)',
        'integrate(atan(x),x)', 'integrate(x*atan(x),x)', 'integrate(sec(x)^3,x)',
        'integrate(1/(x^2-1),x)', 'integrate(sin(x)^2,x)', 'integrate(sin(x)^3,x)',
        'integrate(tan(x)^3,x)', 'integrate(sin(2*x)*cos(3*x),x)', 'integrate(ln(x),x)',
        'integrate(2*x/(x^2+1),x)', 'integrate((x+1)/(x^2-x),x)', 'integrate(5,x)',
        'integrate(1/(x^2+4*x+5),x)', 'integrate((2*x+3)/(x^2+2*x+5),x)', 'integrate(1/(x^2+1)^2,x)',
        'integrate(x^3+3*x^2-sin(x)+e^x+1/x,x)', 'integrate(e^(3*x)*sin(2*x),x)',
        'integrate(sqrt(1-x^2),x)', 'integrate(sqrt(4*x^2+1),x)', 'integrate(1/sqrt(x^2+2*x+5),x)',
        'integrate(x*sqrt(x+1),x)', 'integrate(cos(x)*e^(sin(x)),x)',
        # changes of variable (integ3b), hyperbolic functions, half-angle and products multiplied out
        'integrate(e^sqrt(x),x)', 'integrate(x^3*e^(x^2),x)', 'integrate(1/(e^x+e^(-x)),x)',
        'integrate(sin(ln(x)),x)', 'integrate(1/(x^2*sqrt(x^2+4)),x)', 'integrate(sqrt(4-x^2)/x^2,x)',
        'integrate(sinh(x)^2,x)', 'integrate(1/(2+cos(x)),x)', 'integrate(x*(e^x+e^(-x)),x)',
        'integrate(x*sec(x)^2,x)', 'integrate(1/(x^3+1),x)', 'integrate(sqrt(x)/(1+x),x)',
        # AP Calculus BC unit 7: a rational function is split, never integrated by parts
        'integrate(x/(x^2+5x+6),x)', 'integrate(-3x/(x^2-x-2),x)', 'integrate((5x-3)/(x^2-2x-3),x)',
        'integrate((10x-6)/(x^2-2x-3),x)', 'integrate((2x^3-4x^2-x-3)/(x^2-2x-3),x)',
        'integrate(x^2/(x^2-2x-3),x)', 'integrate(x/(x^2-2x+5),x)', 'integrate(1/((x-1)(x+3)),x)',
        'integrate((x^2+2)/(x*(x-1)^2),x)', 'integrate((x^3+x)/(x-1),x)', 'integrate((2-x)/(x^2+x),x)',
        'integrate(1/cos(x)^2,x)', 'integrate(1/cos(3x+1),x)', 'integrate(1/sin(x)^2,x)',
        'integrate(1/sec(x)^2,x)', 'integrate(1/cos(x)^3,x)', 'integrate(1/csc(2x),x)', 'integrate(1/sin(x),x)']
ALG_TITLES = ('Partial fractions', 'Polynomial division', 'Split the numerator',
              'Complete the square', 'Power-reduction', 'Product-to-sum',
              'Pythagorean identity', 'Trig identity', 'Hyperbolic identity',
              'Write as exponentials')


@pytest.mark.parametrize('text', DIFFS)
def test_every_derivative_line_is_an_identity(text):
    got = steps(text)
    assert type(got) is list and len(got) >= 2
    assert got[-1][0] == 'Answer'
    for title, line in got:
        lhs, rhs = split(line)
        assert C.answer('simplify(' + lhs + '-(' + rhs + '))') == '0', (title, line)


@pytest.mark.parametrize('text', INTS)
def test_every_integral_line_is_an_identity(text):
    got = steps(text)
    assert type(got) is list and len(got) >= 2
    assert got[-1][0] == 'Answer' and got[-1][1].endswith('+C')
    last_parts = None
    for title, line in got:
        assert line, (text, title)
        if title == 'Choose parts':
            p0, p1 = split_top(line, ',')
            _, u = split(p0)
            ldv, dv = split(p1)
            last_parts = (u, dv, ldv[ldv.rindex(',') + 1:-1])
            continue
        if title == 'Differentiate and integrate':
            p0, p1 = split_top(line, ',')
            _, du = split(p0)
            _, vp = split(p1)
            u, dv, v = last_parts
            assert same_sym('diff(' + u + ',' + v + ')', du, v), (text, title, line)
            assert same_sym('diff(' + vp + ',' + v + ')', dv, v), (text, title, line)
            continue
        if title == 'Substitution':
            ps = split_top(line, ',')
            w, u = split(ps[0])
            assert w in ('u', 'w', 't', 's', 'p', 'q', 'r', 'z'), (text, line)
            if len(ps) == 2:
                ldw, du = split(ps[1])
                v = ldw[ldw.rindex(',') + 1:-1]
                assert same_sym('diff(' + u + ',' + v + ')', du, v), (text, title, line)
            continue
        if title == 'Trig substitution':
            p0, p1 = split_top(line, ',')
            _, sub = split(p0)
            ldx, dx = split(p1)
            w = ldx[ldx.rindex(',') + 1:-1]
            assert same_sym('diff(' + sub + ',' + w + ')', dx, w), (text, title, line)
            continue
        if title == 'Half-angle substitution':
            w, _ = split(line)
            assert w in ('u', 'w', 't', 's', 'p', 'q', 'r', 'z'), (text, line)
            continue
        if title == 'Rewrite the integral':     # checked by the 'Substitute back' line
            continue
        if title in ('Set up partial fractions', 'Solve for the coefficients'):
            continue                            # checked by test_partial_fraction_setup
        lhs, rhs = split(line)
        if title in ALG_TITLES:                 # the integrand, rewritten by an exact identity
            assert same_sym(lhs, rhs, 'x') or same_sym(lhs, rhs, 'u'), (text, title, line)
            continue
        if rhs.endswith('+C'):
            rhs = rhs[:-2]
        pos = lhs.index('integrate(')
        d = 0
        for k in range(pos + 9, len(lhs)):
            d += (lhs[k] == '(') - (lhs[k] == ')')
            if not d:
                end = k
                break
        v = split_top(lhs[pos + 10:end], ',')[1]
        assert same_sym(lhs, rhs, v, deriv=True), (text, title, line)



@pytest.mark.parametrize('text', ['integrate((x+1)/(x^2-x),x)', 'integrate(1/(x*(x+1)^2),x)',
                                  'integrate((x^3+1)/(x^2-1),x)', 'integrate(1/(x^3+1),x)',
                                  'integrate((x^2+1)/(x^4+1),x)', 'integrate(1/(x^2-1),x,2,3)'])
def test_partial_fraction_setup(text):
    # the template with unknowns, their values, then the split: the values put into the
    # template give the split, and the split is the integrand
    got = steps(text)
    names = [t for t, _ in got]
    k = names.index('Set up partial fractions')
    assert names[k + 1:k + 3] == ['Solve for the coefficients', 'Partial fractions']
    v, pattern = split(got[k][1])
    values = {}
    for eq in split_top(got[k + 1][1], ','):
        name, val = split(eq)
        values[C.sx(name)] = C.sx(val)
    v2, q = split(got[k + 2][1])
    assert v2 == v
    filled = C.sx(pattern).subs(values)
    assert set(values) == C.sx(pattern).free_symbols - {C.sx('x')}
    assert S.simplify(filled - C.sx(q)) == 0, (text, got[k:k + 3])
    assert S.simplify(C.sx(q) - C.sx(v)) == 0

def test_derivative_rules_are_named():
    assert titles('diff(x^2*sin(x),x)') == ['Product rule', 'Power rule', 'Known derivative',
                                            'Answer']
    assert titles('diff(sin(x^2)/x,x)')[:2] == ['Quotient rule', 'Chain rule']
    assert titles('diff(3*x^4-2*x+7,x)') == ['Sum rule', 'Power rule', 'Answer']
    assert titles('diff(x^5,x,3)') == ['Differentiate', 'Differentiate again',
                                       'Differentiate again', 'Answer']
    assert titles('diff(x^x,x)') == ['Logarithmic differentiation', 'Product rule',
                                     'Known derivative', 'Answer']


def test_integral_methods_are_named():
    assert titles('integrate(x*cos(x^2),x)') == [
        'Substitution', 'Rewrite the integral', 'Constant multiple', 'Known integral',
        'Substitute back', 'Answer']
    assert titles('integrate(x*e^x,x)') == [
        'Choose parts', 'Differentiate and integrate', 'Integration by parts', 'Known integral',
        'Answer']
    assert titles('integrate(x^2*e^x,x)').count('Integration by parts') == 2
    assert 'Collect the integral' in titles('integrate(e^(3*x)*sin(2*x),x)')
    assert 'Collect the integral' in titles('integrate(sec(x)^3,x)')
    assert 'Partial fractions' in titles('integrate((x+1)/(x^2-x),x)')
    assert titles('integrate(sin(x)^2,x)')[:2] == ['Power-reduction', 'Sum rule']
    assert titles('integrate(e^sqrt(x),x)') == [
        'Substitution', 'Rewrite the integral', 'Constant multiple', 'Choose parts',
        'Differentiate and integrate', 'Integration by parts', 'Known integral',
        'Substitute back', 'Answer']
    assert steps('integrate(1/(x^2*sqrt(x^2+4)),x)')[0] == (
        'Substitution', 'u=1/x,diff(u,x)=-1/x^2')
    assert titles('integrate(sinh(x)^2,x)')[:4] == ['Write as exponentials', 'Constant multiple', 'Expand', 'Sum rule']
    assert 'Polynomial division' in titles('integrate(x*atan(x),x)')
    assert titles('integrate(1/(2+cos(x)),x)')[:2] == [
        'Half-angle substitution', 'Rewrite the integral']
    assert titles('integrate(x*(e^x+e^(-x)),x)')[:2] == ['Expand', 'Sum rule']
    assert titles('integrate(1/(x^2+4*x+5),x)')[:2] == ['Complete the square', 'Substitution']
    assert titles('integrate((2*x+3)/(x^2+2*x+5),x)')[:2] == ['Split the numerator', 'Sum rule']
    assert titles('integrate(sqrt(1-x^2),x)')[:3] == [
        'Trig substitution', 'Rewrite the integral', 'Power-reduction']
    # x/(x^2+5*x+6) went round in a circle of parts; a fraction has no minus sign of its own
    for text in ('x/(x^2+5x+6)', '(5x-3)/(x^2-2x-3)', '-x/(x^2-x-2)', '(x+7)/(x^2-x-6)'):
        assert titles('integrate(' + text + ',x)')[:3] == [
            'Set up partial fractions', 'Solve for the coefficients', 'Partial fractions'], text
    assert steps('integrate((5x-3)/(x^2-2x-3),x)')[0][1] == '(5*x-3)/(x^2-2*x-3)=A/(x-3)+B/(x+1)'
    assert steps('integrate(x^2/(x^2-2x-3),x)')[1][1].endswith('=integrate(1,x)+integrate((2*x+3)/(x^2-2*x-3),x)')
    # Nested substitutions never reuse an active substitution variable
    subs = [l.split('=')[0] for t, l in steps('integrate(sqrt(4-x^2)/x^2,x)') if t == 'Substitution']
    assert len(subs) == len(set(subs)) == 3


def test_definite_integral_ends_at_the_entry_answer():
    got = steps('integrate(x^2,x,0,1)')
    assert got == [('Power rule', 'integrate(x^2,x)=x^3/3'),
                   ('Antiderivative', 'F(x)=x^3/3'),
                   ('Fundamental theorem', 'integrate(x^2,x,0,1)=F(1)-F(0)'),
                   ('Upper bound', 'F(1)=1/3'),
                   ('Lower bound', 'F(0)=0'),
                   ('Evaluate at the bounds', 'integrate(x^2,x,0,1)=1/3')]


FTC = ['integrate(x/(x^2+1),x,0,1)', 'integrate(1/x,x,1,2)', 'integrate(1/(1+x^2),x,0,1)',
       'integrate(1/(x^2-1),x,2,3)', 'integrate(sqrt(1-x^2),x,0,1)', 'integrate(x^2,x,0,a)',
       'integrate(1/sqrt(x),x,0,1)', 'integrate(x*e^x,x,0,1)', 'integrate(sin(x),x,0,pi)']


@pytest.mark.parametrize('text', FTC)
def test_definite_integral_shows_the_fundamental_theorem(text):
    got = steps(text)
    names = [t for t, _ in got]
    k = names.index('Antiderivative')
    assert names[k:] == ['Antiderivative', 'Fundamental theorem', 'Upper bound', 'Lower bound',
                         'Evaluate at the bounds']
    f, x, a, b = split_top(text[len('integrate('):-1], ',')
    F = split(got[k][1])[1]
    assert split(got[k][1])[0] == 'F(' + x + ')'
    assert same_sym('diff(' + F + ',' + x + ')', f, x), (text, F)
    assert got[k + 1][1].endswith(',' + a + ',' + b + ')=F(' + b + ')-F(' + a + ')')
    for line, at in ((got[k + 2][1], b), (got[k + 3][1], a)):
        lhs, rhs = split(line)
        assert lhs == 'F(' + at + ')'
        val = C.sx(F).subs(C.sx(x), C.sx(at))
        assert S.simplify(val - C.sx(rhs)) == 0, line
    hi, lo = split(got[k + 2][1])[1], split(got[k + 3][1])[1]
    ans = split(got[-1][1])[1]
    assert C.answer('simplify((' + hi + ')-(' + lo + ')-(' + ans + '))') == '0', text


@pytest.mark.parametrize('text', ['integrate(1/(2+cos(x)),x,0,2*pi)', 'integrate(e^(-x),x,0,oo)'])
def test_the_fundamental_theorem_is_left_out_when_it_does_not_give_the_answer(text):
    # 1/(2+cos(x)): the primitive jumps at x=pi, so F(2*pi)-F(0)=0 is not the answer; oo: an
    # improper bound. Both keep the antiderivative's steps and the answer line.
    got = steps(text)
    names = [t for t, _ in got]
    assert 'Fundamental theorem' not in names and 'Antiderivative' not in names
    assert names[-1] == 'Evaluate at the bounds' and not any(t.startswith('~') for t in names)


def test_macros_explain_their_integral():
    got = steps('arclen(x^2,x,0,1)')
    assert got[-1][0] == 'Evaluate at the bounds'
    assert got[-1][1].startswith('integrate(sqrt(4*x^2+1),x,0,1)=')


@pytest.mark.parametrize('line,no', [
    ('solve((x-3)*x^2/x=0,x)', ['x=0']), ('solve(sqrt(x)^2*x=2,x)', ['x=-sqrt(2)']),
    ('solve((x-3)*(x^2-2)^2/(x^2-2)=0,x)', ['x=-sqrt(2)', 'x=sqrt(2)']),
    ('solve(1.5*(x-0.5)*x^2/x=0,x)', ['x=0']), ('solve((x-a)*x^2/x=0,x)', ['x=0']),
    ('solve((x-1)^2*(x-2)=0,x)', []), ('solve((x-1)*(x^2+1)=0,x)', []), ('solve(x^2=2.3,x)', []),
    ('solve(x^2-2*x-1=0,x)', []), ('solve((x-1)*(x^2-x-1)=0,x)', []), ('solve((x^3-x-1)*x=0,x)', [])])
def test_solve_steps_say_which_root_is_not_allowed(line, no):
    assert [b for a, b in steps(line) if a == 'Not allowed in the equation'] == no


def test_solve_factor_quadratic_and_linear():
    assert steps('solve(x^2-5*x+6=0,x)') == [
        ('Factor', 'x^2-5*x+6=(x-2)*(x-3)'), ('A factor is zero', 'x-3=0'),
        ('A factor is zero', 'x-2=0'), ('Solve each equation', 'x=2,x=3')]
    got = steps('solve(x^2+x-1=0,x)')
    assert got == [('Standard form', 'x^2+x-1=0'), ('Read off a, b, c', 'a=1,b=1,c=-1'),
                   ('Quadratic formula', 'x=-(b-sqrt(b^2-4*a*c))/(2*a)'),
                   ('Discriminant', 'b^2-4*a*c=5'), ('With these numbers', 'x=(sqrt(5)-1)/2'),
                   ('And with the other sign', 'x=-(sqrt(5)+1)/2'),
                   ('Simplify', 'x=-(sqrt(5)+1)/2,x=(sqrt(5)-1)/2')]
    assert steps('solve(2*x+3=7,x)') == [
        ('Move all terms to one side', '2*x-4=0'), ('Isolate the variable term', '2*x=4'),
        ('Divide both sides', 'x=2')]
    assert steps('solve(1/x=2,x)')[1] == ('Multiply by the denominator', '2*x-1=0')


def test_a_lone_equation_is_solved_and_explained():
    got = steps('x^2=4')
    assert got[0] == ('Move all terms to one side', 'x^2-4=0')
    assert got[-1] == ('Solve each equation', 'x=-2,x=2')


def test_limits_direct_and_lhopital():
    assert steps('limit(x^2+1,x,2)') == [('Direct substitution', 'x=2'),
                                         ('Evaluate', 'limit(x^2+1,x,2)=5')]
    got = steps('limit((1-cos(x))/x^2,x,0)')
    assert [s[0] for s in got] == ["L'Hopital's rule: 0/0", "L'Hopital's rule: 0/0",
                                   'Direct substitution', 'Evaluate']
    assert got[-1][1].endswith('=1/2')
    assert titles('limit(e^x/x^2,x,oo)')[0] == "L'Hopital's rule: oo/oo"



@pytest.mark.parametrize('text,root', [('solve(x^3-6*x^2+11*x-6=0,x)', 3),
                                       ('solve(2*x^3-3*x^2-3*x+2=0,x)', -1),
                                       ('solve(x^4-5*x^2+4=0,x)', -1), ('solve(x^3-x=0,x)', 0)])
def test_a_cubic_or_higher_shows_a_rational_root_and_the_division(text, root):
    got = steps(text)
    assert [t for t, _ in got[:3]] == ['Rational root test', 'Divide by the factor', 'Factor']
    assert got[0][1] == 'x=%d' % root
    for _, line in got[1:3]:                       # each side expands to the same polynomial
        lhs, rhs = split(line)
        assert S.expand(C.sx(lhs) - C.sx(rhs)) == 0, line
    p = C.sx(split(got[1][1])[0])
    assert p.subs(C.sx('x'), root) == 0


@pytest.mark.parametrize('text', ['limit((x^2-1)/(x-1),x,1)', 'limit((x^3-8)/(x-2),x,2)',
                                  'limit((x^2-4)/(x^2-3*x+2),x,2)',
                                  'limit((x^2-2*x+1)/(x^2-1),x,1)'])
def test_a_polynomial_zero_over_zero_cancels_before_lhopital(text):
    got = steps(text)
    assert [t for t, _ in got] == ['Factor', 'Cancel the common factor', 'Direct substitution',
                                   'Evaluate']
    for eq in split_top(got[0][1], ','):
        lhs, rhs = split(eq)
        assert S.expand(C.sx(lhs) - C.sx(rhs)) == 0, eq
    lhs, rhs = split(got[1][1])
    f, g = (C.sx(side[len('limit('):side.index(',x,')]) for side in (lhs, rhs))
    assert S.cancel(f - g) == 0, got[1]

@pytest.mark.parametrize('text', ['integrate(e^(-x^2),x)', 'solve(sin(x)=0,x)', 'factor(x^2-1)',
                                  '2+3', 'solve([x+y=2,x-y=0],[x,y])', 'solve(e^(2*x)-5*e^x+6=0,x)',
                                  'solve(x=cos(x),x)', 'solve(e^x+ln(x)=3,x)', 'integrate(cos(1.5*x),x,0,1)',
                                  'limit(e^x-e^(2*x),x,oo)', 'limit(abs(x)/x,x,0,1)',
                                  'taylor(sin(x),x,3)'])
def test_no_steps_is_a_message(text):
    assert steps(text) == NONE


def test_a_steps_job_leaves_the_session_alone():
    C.answer('a=3')
    C.answer('diff(a*x^2,x)')
    hist = [list(e) for e in R.HIST]
    ans, vs = R.ANS, dict(R.VARS)
    rec = R.go(('steps', 1))
    assert rec[0] == 'ans' and R.STEPS[0] == 'diff'
    assert [list(e) for e in R.HIST] == hist and R.ANS == ans and R.VARS == vs
    R.go(('eval', '1+1'))                       # the next command clears the working
    assert R.STEPS == []


def test_entries_that_would_run_twice_are_refused():
    C.answer('x^3')
    C.answer('diff(ans(),x)')
    assert R.go(('steps', 1)) == ('msg', NONE, None, 0)   # Ans has moved on
    R.go(('eval', 'f(x)=x^2'))
    assert R.go(('steps', 2))[0] == 'msg' and 'f' in R.FUNCS   # a definition: not run again
    R.go(('eval', 'purge(f)'))
    C.answer('f=5')
    assert R.go(('steps', 3))[0] == 'msg' and R.VARS['f'] == '5'  # nor a purge
    assert R.STEPS == [] and len(R.HIST) == 5


def test_the_first_steps_job_warms_up_once():
    C.answer('diff(x^2,x)')
    del R.WARM[:]
    C.answer('1+1')
    R.need('fact')                              # a lazy pack of an earlier command
    assert R.go(('steps', 0))[0] == 'ans' and R.WARM == [1]
    assert 'fact' not in R.LOADED               # the heap was emptied before the warm-up
    assert 'stepv' not in R.LOADED and 'menu' not in R.LOADED   # imported once, then let go
    R.need('fact')
    assert R.go(('steps', 0))[0] == 'ans' and R.WARM == [1]
    assert 'fact' in R.LOADED                   # only once a session


def test_the_walk_is_no_command_to_type():
    C.answer('diff(x^2,x)')
    assert R.go(('steps', 0))[0] == 'ans'
    assert '?' not in R.CMDS                    # the job's own registry entry is gone again
    assert R.go(('eval', '?(x^2,x)'))[0] == 'msg' and R.okname('steps')


def test_the_entry_mode_is_used_not_the_current_one():
    R.SET['deg'] = 1
    try:
        C.answer('diff(sin(x),x)')
    finally:
        R.SET['deg'] = 0
    rec = R.go(('steps', 0))
    assert rec[0] == 'ans'
    assert R.STEPS[-1][1] == 'diff(sin(x),x)=' + R.HIST[0][1]
    assert 'pi' in R.STEPS[-1][1]


def test_the_last_step_is_the_exact_answer_whatever_form_is_shown():
    C.answer('limit((1-cos(x))/x^2,x,0)')
    assert R.go(('form', 0))[1].startswith('0.5')       # F5: the decimal form
    assert R.go(('steps', 0))[0] == 'ans'               # the chain still ends at 1/2
    assert R.STEPS[-1] == ('Evaluate', 'limit(-(cos(x)-1)/x^2,x,0)=1/2')


def test_the_walk_is_bounded():
    text = 'diff(' + '+'.join('sin(%d*x)^%d' % (k, k) for k in range(2, 16)) + ',x)'
    got = steps(text)
    assert len(got) <= SD.MAXSTEPS + 2 and got[-1][0] == 'Answer'
    assert sum(len(s[1]) for s in got) <= 2400 and all(len(s[1]) <= 150 for s in got)


def test_cancel_and_failure_leave_no_working():
    C.answer('diff(x*cos(x^2),x)')
    assert R.go(('steps', 0))[0] == 'ans'       # a session's first steps job empties the heap
    M = R.need('sdiff')                         # of lazy packs (go): patch the copy after it
    m = M.MAXSTEPS
    M.MAXSTEPS = -1                             # a walk that explains nothing
    try:
        assert R.go(('steps', 0))[1] == NONE
    finally:
        M.MAXSTEPS = m
    assert R.STEPS == [] and K.NN == K.BASE
    assert R.go(('steps', 0))[0] == 'ans'       # and the next job works


# -- the screen ------------------------------------------------------------------------------

def test_the_hint_row_offers_steps():
    s = KS.run('diff(x^2,x){enter}{snap:a}{clear}{snap:b}')
    assert 'ENTER: steps' in s.snaps[0][1]
    assert 'ENTER: steps' not in s.snaps[1][1]          # CLEAR dismissed the answer
    s = KS.run('2+3{enter}{snap}')
    assert 'ENTER: steps' not in s.snaps[0][1]
    s = KS.run('integrate(x^2,x,0,1){enter}{snap}')     # beside the decimal line
    assert '~ 0.3333333333  ENTER: steps' in s.snaps[0][1]


def test_enter_on_the_empty_line_opens_the_steps():
    s = KS.run('diff(x^2*sin(x),x){enter}{enter}{snap:one}{right}{snap:two}{left}{snap:back}'
               '{clear}{snap:home}')
    one, two, back, home = [x[1] for x in s.snaps]
    assert one.startswith('Steps 1-1 of 4') and '1 Product rule' in one
    assert 'Up/dn: step  Lt/Rt: page  CLEAR' in one
    assert two.startswith('Steps 2-') and '2 Power rule' in two
    assert back == one
    assert 'ENTER: steps' in home and 'Alg Calc Trig More Forms' in home
    R = s.mods['run']
    assert R.STEPS == [] and len(R.HIST) == 1



def test_a_scroll_bar_shows_the_page_place_only_when_the_steps_do_not_fit():
    import ti_draw as G
    def bar():
        return [y for y in range(23, 188) if G.pixel(317, y) != G.pixel(1, 30)]
    KS.run('diff(x^2*sin(x),x){enter}{enter}')          # 4 steps, more than one page
    first = bar()
    assert first and first[0] == 23
    KS.run('diff(x^2*sin(x),x){enter}{enter}{right}{right}')
    later = bar()
    assert later and later[0] > first[0]
    KS.run('diff(x^2,x){enter}{enter}')                 # all on one page: no bar
    assert bar() == []

def test_enter_still_repeats_an_entry_without_steps():
    s = KS.run('2+3{enter}{enter}')
    assert [e[0] for e in s.mods['run'].HIST] == ['2+3', '2+3']
    s = KS.run('diff(x^2,x){enter}{clear}{enter}')      # dismissed: ENTER repeats, as before
    assert len(s.mods['run'].HIST) == 2


def test_no_steps_is_shown_in_the_status_row():
    s = KS.run('integrate(e^(-x^2),x){enter}{enter}{snap}')
    assert s.snaps[0][1].split('\n')[0].startswith('RAD No steps; the answer is OK')
    assert len(s.mods['run'].HIST) == 1


def test_a_key_that_moves_nothing_repaints_nothing():
    s = KS.run('limit(x^2+1,x,2){enter}{enter}{snap:a}{down}{up}{left}{snap:b}')
    assert s.snaps[0][1] == s.snaps[1][1]
    assert s.snaps[0][2] == s.snaps[1][2]               # no draw call between the two


def test_a_steps_job_takes_its_node_table_first(monkeypatch):
    # The steps of integrate(1/(x^4+1),x) need 222 nodes. Grown midway, the table met only
    # holes under 1 KB on the EVO (HISTORY.md), so a steps job takes 256 slots before it parses;
    # an ordinary command does not, and the reset gives the slots back.
    sizes = []
    room = R.room
    monkeypatch.setattr(R, 'room', lambda *a: sizes.append(len(K.N)) or room(*a))
    C.answer('integrate(1/(x^4+1),x)')
    assert sizes and max(sizes) < 256
    del sizes[:]
    assert R.go(('steps', len(R.HIST) - 1))[0] == 'ans'
    assert sizes[0] >= 256 and [len(t) for t in (K.H, K.NX, K.V)] == [len(K.N)] * 3
    del R.STEPS[:]
    assert len(K.N) == K.NINIT


def test_a_steps_job_out_of_memory_names_the_steps(monkeypatch):
    # A restart rarely frees enough for a walk that is itself too big (the EVO's #11), so the
    # status row names the steps when a steps job runs out; the answer stays in history, and
    # an ordinary command keeps the restart advice.
    C.answer('integrate(1/(x^4+1),x)')
    n = len(R.HIST)

    def full(*a):
        raise MemoryError('no room')

    monkeypatch.setattr(R, 'room', full)
    rec = R.go(('steps', n - 1))
    assert rec[1] is R.M_OOM and len(R.HIST) == n and not R.STEPS
    s = KS.run('2+3{enter}')
    u, r = s.mods['ui'], s.mods['run']
    u.show(('steps', 0), r.REC_OOM)
    assert u.STATUS == 'Steps need too much memory' and len(u.STATUS) <= 27
    u.show(('eval', '2+3'), r.REC_OOM)
    assert u.STATUS == 'Out of memory: restart CAS'
