"""The inputs of an AP Calculus BC unit 7 review (docs/notes/WORKSHEET-7.md): answers and step titles.

Each answer is also compared with a value worked out by hand. The differential equations are typed
with the calculator's own keys.
"""
import pytest
import sympy as S

import cascheck as C
import keyscript as KS
import run as R
import ti_system as TS

SEP, INT = 'Separate variables', 'Integrate both sides'
USE, SOLC, PUT = 'Use the initial condition', 'Solve for C', 'Put C back in'
PF = ['Set up partial fractions', 'Solve for the coefficients', 'Partial fractions']
LOGISTIC = [SEP] + PF + [INT, 'Combine the logarithms', USE, SOLC, PUT, 'Exponentiate',
                         'Sign from the condition: +', 'Multiply by the denominator']
WOLF = [SEP, INT, USE, SOLC, PUT, 'Isolate the logarithm', 'Exponentiate', 'Sign from the condition: +']
LIM0 = ['Limit of the exponent', 'The exponential goes to 0', 'Evaluate']

# problem, line, answer, the titles of its steps
ODES = [
    ('4', 'desolve([dy/dt=k*y,y(1)=2,y(5)=3])', 'y=2*(3/2)^((t-1)/4),k=ln(3/2)/4',
     [SEP, INT, USE, SOLC, PUT, 'Exponentiate', 'Sign from the condition: +', 'Use the other condition',
      'Isolate the exponential', 'Take logarithms', 'Solve for k', 'Put k back in']),
    ('7c', 'desolve([dy/dx=2y-4x,y(0)=0])', 'y=2*x-e^(2*x)+1',
     ['Standard form', 'Integrating factor', 'Multiply by the factor', INT, USE, SOLC, PUT, 'Divide by the factor']),
    ('8a', 'desolve([dp/dt=p/5*(1-p/100),p(0)=3])', 'p=100/(97*e^(-t/5)/3+1)', LOGISTIC + ['Solve for p']),
    ('8b', 'desolve([dp/dt=p/5*(1-p/100),p(0)=20])', 'p=100/(4*e^(-t/5)+1)', LOGISTIC + ['Solve for p']),
    ('8c', 'desolve([dy/dt=y/5*(1-t/10),y(0)=3])', 'y=3*e^(t/5-t^2/100)',
     [SEP, INT, USE, SOLC, PUT, 'Exponentiate', 'Sign from the condition: +']),
    ('9b', 'desolve([dy/dt=1.2y(1-y),y(0)=0.1])', 'y=1/(9*e^(-1.2*t)+1)', LOGISTIC + ['Solve for y']),
    ('10a', 'desolve([dp/dt=k(600-p),p(0)=200])', 'p=600-400*e^(-k*t)', WOLF + ['Solve for p']),
    ('10b', 'desolve([dp/dt=k(600-p),p(0)=200,p(2)=500])', 'p=600-400*2^(-t),k=ln(2)',
     WOLF + ['Solve for p', 'Use the other condition', 'Isolate the exponential', 'Take logarithms',
             'Solve for k', 'Simplify', 'Put k back in']),
    ('11a', 'desolve([dv/dt=-2(v+17),v(0)=-47])', 'v=-30*e^(-2*t)-17',
     [SEP, INT, USE, SOLC, PUT, 'Exponentiate', 'Sign from the condition: -', 'Solve for v']),
]
OTHERS = [
    ('3', 'integrate(x*e^(2x),x)', 'x*e^(2*x)/2-e^(2*x)/4',
     ['Choose parts', 'Differentiate and integrate', 'Integration by parts', 'Substitution',
      'Rewrite the integral', 'Constant multiple', 'Known integral', 'Substitute back', 'Answer']),
    ('5', 'integrate(cos(x^2),x,1,5)', '-0.29305747150381',
     ['No elementary antiderivative', 'Fundamental theorem', 'Numerical integration']),
    ('6', 'integrate(1/((x-1)(x+3)),x)', 'ln(abs(x-1))/4-ln(abs(x+3))/4',
     PF + ['Sum rule'] + 2 * ['Substitution', 'Rewrite the integral', 'Known integral', 'Substitute back'] + ['Answer']),
    ('7b', 'solve(diff(2x+b,x)=2(2x+b)-4x,b)', 'b=1',
     ['Work out the derivative', 'Move all terms to one side', 'Isolate the variable term', 'Divide both sides']),
    ('9a', 'diff(1.2y(1-y),y)', '1.2-2.4*y', ['Constant multiple', 'Product rule', 'Sum rule', 'Answer']),
    ('7c', 'diff(2x-e^(2x)+1,x,2)', '-4*e^(2*x)', ['Differentiate', 'Differentiate again', 'Answer']),
    ('8a', 'limit(100/(97*e^(-t/5)/3+1),t,oo)', '100', LIM0),
    ('8b', 'limit(100/(4*e^(-t/5)+1),t,oo)', '100', LIM0),
    ('8d', 'limit(3*e^(t/5-t^2/100),t,oo)', '0', ['Highest power of the exponent'] + LIM0),
    ('9a', 'solve(diff(1.2y(1-y),y)=0,y)', 'y=0.5',
     ['Work out the derivative', 'Isolate the variable term', 'Divide both sides']),
    ('9c', 'solve(1/(9*e^(-1.2*t)+1)=1/2,t)', 't=1.83102048111352',
     ['Take reciprocals', 'Subtract from both sides', 'Divide both sides', 'Take ln of both sides',
      'Divide both sides', 'Approximate']),
    ('10c', 'limit(600-400*2^(-t),t,oo)', '600', LIM0),
    ('11b', 'limit(-30*e^(-2*t)-17,t,oo)', '-17', LIM0),
    ('11c', 'solve(-30*e^(-2*t)-17=-20,t)', 't=ln(10)/2',
     ['Add to both sides', 'Divide both sides', 'Take ln of both sides', 'Divide both sides', 'Simplify']),
]


@pytest.mark.parametrize('part,line,ans,want', ODES, ids=[c[0] + ' ' + c[1] for c in ODES])
def test_a_differential_equation_by_its_keys(part, line, ans, want):
    """Typed, answered, then ENTER on the empty line and every page of the steps. Nothing is drawn
    outside the screen, over other text, or as wrapped plain text."""
    page = TS.mark('page')
    s = KS.run(KS.entry(line) + [TS.mark('home'), 105, page] + [26, page] * 14 + [45])
    assert [e[1] for e in s.hist] == [ans]
    assert 'ENTER: steps' in s.snap('home')
    pages = '\n'.join(t for label, t, n in s.snaps if label == 'page')
    assert pages.startswith('Steps 1-')
    for j in range(len(want)):
        assert '%d %s' % (j + 1, want[j]) in pages, (j, want[j])
    assert '%d ' % (len(want) + 1) not in [t[:len(str(len(want))) + 1] for t in pages.split('\n')]
    assert ' of %d' % len(want) in pages
    assert not s.offscreen and not s.overdraw


@pytest.mark.parametrize('part,line,ans,want', ODES + OTHERS, ids=[c[0] + ' ' + c[1] for c in ODES + OTHERS])
def test_the_answer_and_the_titles(part, line, ans, want):
    C.fresh()
    del R.STEPS[:]
    assert C.answer(line) == ans
    assert R.go(('steps', 0))[0] == 'ans'
    got = R.STEPS[1:]
    del R.STEPS[:]
    assert [t for t, _ in got] == want
    assert all(x for _, x in got) and ans in got[-1][1]


def test_the_substitution_of_problem_2():
    """sqrt(x)=sin(w) turns the integral into 2*sin(w)^2 from 0 to pi/4."""
    C.fresh()
    del R.STEPS[:]
    assert C.answer('integrate(sqrt(x)/sqrt(1-x),x,0,1/2)') == '(pi-2)/4'
    assert R.go(('steps', 0))[0] == 'ans'
    got = R.STEPS[1:]
    del R.STEPS[:]
    assert ('Trig substitution', 'u=sin(w),diff(u,w)=cos(w)') in got
    assert ('Change the bounds', 'integrate(sqrt(x)/sqrt(1-x),x,0,1/2)=2*integrate(sin(w)^2,w,0,pi/4)') in got


def test_the_value_of_problem_4_is_typed_as_the_answer_prints():
    """A second ( in the exponent box is a group of its own: 2^((t-1)/4), not 2^(t-1)/4."""
    s = KS.run('2*(3/2)^((t-1)/4)|t=8{enter}')
    assert s.hist[0][0] == '2*(3/2)^((t-1)/4)|t=8'
    assert s.hist[0][3] == '4.066209016'
    assert abs(2 * 1.5 ** 1.75 - 4.066209016) < 1e-9


def test_the_hand_solutions():
    """The answers above against the differential equations themselves."""
    t, k = S.symbols('t k', real=True)
    half = S.Rational(1, 2)
    for y, f, at in (
            (2 * S.Rational(3, 2) ** ((t - 1) / 4), lambda y: S.log(S.Rational(3, 2)) / 4 * y, ((1, 2), (5, 3))),
            (2 * t - S.exp(2 * t) + 1, lambda y: 2 * y - 4 * t, ((0, 0),)),
            (300 / (97 * S.exp(-t / 5) + 3), lambda y: y / 5 * (1 - y / 100), ((0, 3),)),
            (100 / (4 * S.exp(-t / 5) + 1), lambda y: y / 5 * (1 - y / 100), ((0, 20),)),
            (3 * S.exp(t / 5 - t ** 2 / 100), lambda y: y / 5 * (1 - t / 10), ((0, 3),)),
            (1 / (9 * S.exp(-6 * t / 5) + 1), lambda y: 6 * y * (1 - y) / 5, ((0, half / 5),)),
            (600 - 400 * S.exp(-k * t), lambda y: k * (600 - y), ((0, 200),)),
            (600 - 400 * 2 ** (-t), lambda y: S.log(2) * (600 - y), ((0, 200), (2, 500))),
            (-30 * S.exp(-2 * t) - 17, lambda y: -2 * (y + 17), ((0, -47),))):
        assert S.simplify(S.diff(y, t) - f(y)) == 0
        for a, b in at:
            assert S.simplify(y.subs(t, a) - b) == 0
    assert S.solve(1 / (9 * S.exp(-6 * t / 5) + 1) - half, t)[0].evalf() == pytest.approx(1.83102048111352)
    assert (-30 * S.exp(-2 * t) - 17).subs(t, S.log(10) / 2) == -20
    assert float(S.Integral(S.cos(t ** 2), (t, 1, 5)).evalf()) == pytest.approx(-0.29305747150381)
