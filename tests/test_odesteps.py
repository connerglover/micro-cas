"""Step-by-step working of first-order differential equations (sode.py, docs/notes/STEPS.md).

Every line is checked against a solution that SymPy verifies here in the equation and at the
conditions: with y, the letters and C replaced by their values, both sides agree near x0.
"""
import pytest
import sympy as S

import cascheck as C
import draw as D
import keyscript as KS
import node as K
import run as R

NONE = 'No steps; the answer is OK'
E = S.Rational

# equation, conditions ((x0, y0), ...), the solution (also the answer the walk is given), the
# independent variable and values of the letters
CASES = [
    ("y'=-2(y+17)", ((0, -47),), '-30*e^(-2*x)-17'),
    ("y'=-2(y-20)", ((0, 90),), '70*e^(-2*x)+20'),
    ("y'=k*y", ((1, 2),), '2*e^(k*x-k)', 'x', {'k': E(1, 3)}),
    ("y'=k*y", ((0, 'a'),), 'a*e^(k*x)', 'x', {'k': E(1, 3), 'a': -2}),
    ("y'=k*y", ((1, 2), (5, 3)), '2*(3/2)^((x-1)/4)', 'x', {'k': S.log(E(3, 2)) / 4}),
    ("y'=k(600-y)", ((0, 200),), '600-400*e^(-k*x)', 'x', {'k': E(2, 5)}),
    ("y'=600k-k*y", ((0, 200),), '600-400*e^(-k*x)', 'x', {'k': E(2, 5)}),
    ("y'=k(600-y)", ((0, 700),), '600+100*e^(-k*x)', 'x', {'k': E(2, 5)}),
    ("y'=k(600-y)", ((0, 200), (2, 500)), '600-400*2^(-x)', 'x', {'k': S.log(2)}),
    ("y'=k*(y-70)", ((0, 200), (10, 150)), '70+130*(8/13)^(x/10)', 'x', {'k': S.log(E(8, 13)) / 10}),
    ("y'=a*y+b", ((0, 1),), '((a+b)*e^(a*x)-b)/a', 'x', {'a': E(1, 2), 'b': 3}),
    ("y'=y/5*(1-x/10)", ((0, 3),), '3*e^(x/5-x^2/100)'),
    ("y'=y/5*(1-t/10)", ((0, 3),), '3*e^(t/5-t^2/100)', 't'),
    ("y'=x/y", ((0, 3),), 'sqrt(x^2+9)'),
    ("y'=x/y", ((0, -3),), '-sqrt(x^2+9)'),
    ("y'=-x/y", ((1, -2),), '-sqrt(5-x^2)'),
    ("y'=x*y^2", ((0, 1),), '2/(2-x^2)'),
    ("y'=x*y^2", ((0, -1),), '-2/(x^2+2)'),
    ("y'=(y-1)^2", ((0, 3),), '1+2/(1-2*x)'),
    ("y'=2*sqrt(y)", ((0, 4),), '(x+2)^2'),
    ("y'=k*sqrt(y)", ((0, 1), (2, 9)), '(x+1)^2', 'x', {'k': 2}),
    ("y'=k*y^2", ((0, 1), (2, 5)), '5/(5-2*x)', 'x', {'k': E(2, 5)}),
    ("y'=k*x", ((0, 1), (2, 5)), 'x^2+1', 'x', {'k': 2}),
    ("y'=x^2", ((1, 2),), '(x^3+5)/3'),
    ("y'=3", ((0, 2),), '3*x+2'),
    ("y'=x*y+x", ((0, 1),), '2*e^(x^2/2)-1'),
    ("y'=x*y+x", ((0, -3),), '-2*e^(x^2/2)-1'),
    ("y'=e^(x+y)", ((0, 0),), '-ln(2-e^x)'),
    ("y'=x*e^(-y)", ((0, 0),), 'ln(x^2/2+1)'),
    ("y'=1+y^2", ((0, 1),), 'tan(x+pi/4)'),
    ("y'=x*(1+y^2)/y", ((0, -3),), '-sqrt(10*e^(x^2)-1)'),
    ("y'=y/x", ((-1, 2),), '-2*x'),
    ("y'=2*y/x", ((-1, -3),), '-3*x^2'),
    ("y'=-y/x", ((-2, 3),), '-6/x'),
    ("y'=y/(2x)", ((4, 3),), '3*sqrt(x)/2'),
    ("y'=y*cos(x)", ((0, 3),), '3*e^(sin(x))'),
    ("y'=y*tan(x)", ((3, 2),), '2*cos(3)/cos(x)'),
    ("2*y'+y*x=0", ((0, 2),), '2*e^(-x^2/4)'),
    # logistic: below, above and between the equilibria, typed as a product or a polynomial
    ("y'=y/5*(1-y/100)", ((0, 3),), '300/(97*e^(-x/5)+3)'),
    ("y'=y/5*(1-y/100)", ((0, 20),), '100/(4*e^(-x/5)+1)'),
    ("y'=y/5*(1-y/100)", ((0, 120),), '600/(6-e^(-x/5))'),
    ("y'=y/5*(1-y/100)", ((0, -5),), '-100/(21*e^(-x/5)-1)'),
    ("y'=y/5-y^2/500", ((0, 3),), '300/(97*e^(-x/5)+3)'),
    ("y'=1.2*y*(1-y)", ((0, '0.1'),), '1/(9*e^(-6*x/5)+1)'),
    ("y'=4-y^2", ((0, 0),), '2*(e^(4*x)-1)/(e^(4*x)+1)'),
    ("y'=4-y^2", ((0, 3),), '2*(5*e^(4*x)+1)/(5*e^(4*x)-1)'),
    ("y'=4-y^2", ((0, -3),), '2*(5+e^(4*x))/(e^(4*x)-5)'),
    ("y'=2*y^2-3*y+1", ((0, 0),), '(e^x-1)/(2*e^x-1)'),
    ("y'=2*x*(y-1)*(y-3)", ((0, 2),), '(3+e^(2*x^2))/(1+e^(2*x^2))'),
    ("y'=k*y*(1-y/m)", ((0, 'b'),), 'm/(1+(m-b)/b*e^(-k*x))', 'x', {'k': E(1, 2), 'm': 5, 'b': 2}),
    ("y'=k*y*(1-y)", ((0, E(1, 10)), (5, E(1, 2))), '1/(9^(1-x/5)+1)', 'x', {'k': S.log(9) / 5}),
    # not separable: the integrating factor
    ("y'=2y-4x", ((0, 1),), '2*x+1'),
    ("y'=2y-4x", ((0, -1),), '2*x-2*e^(2*x)+1'),
    ("y'=x+y", ((0, 1),), '2*e^x-x-1'),
    ("y'=sin(x)+y", ((0, 1),), '(3*e^x-sin(x)-cos(x))/2'),
    ("x*y'+y=x^2", ((1, 2),), '(x^3+5)/(3*x)'),
    ("x*y'+y=x^2", ((-1, 2),), '(x^3-5)/(3*x)'),
]
GENERAL = [                                     # no condition: (equation, a solution, the answer)
    ("y'=k*y", '-3*e^(k*x)', 'y=C1*e^(k*x)', {'k': E(1, 3)}),
    ("y'=k(600-y)", '5*e^(-k*x)+600', 'y=C1*e^(-k*x)+600', {'k': E(1, 3)}),
    ("y'=2y-4x", '2*x+7*e^(2*x)+1', 'y=2*x+C1*e^(2*x)+1', {}),
    ("y'=y/x", '-2*x', 'y=C1*x', {}),
    ("y'=x^2", 'x^3/3+4', 'y=x^3/3+C1', {}),
    ("y'=x/y", '-sqrt(x^2+9)', 'y^2/2=x^2/2+C1', {}),
    ("y'=x*y^2", '2/(2-x^2)', '-1/y=x^2/2+C1,y=0', {}),
    ("y'=y*(1-y)", '1/(1+9*e^(-x))', 'y=1/(1+C1*e^(-x)),y=0,y=1', {}),
]


def work(text, ans):
    """The steps of text when the history holds the answer ans."""
    C.fresh()
    del R.STEPS[:]
    R.HIST.append([text, ans, 'ans', None, R.F_STEPS, None])
    rec = R.go(('steps', 0))
    assert K.NN == K.BASE
    out = R.STEPS[1:]
    del R.STEPS[:]
    return out if rec[0] == 'ans' else rec[1]


def sx(s):
    loc = {c: S.Symbol(c, real=True) for c in 'abcdfghjklmnopqrstuvwxyzABCD'}
    loc.update({'e': S.E, 'pi': S.pi, 'ln': S.log, 'abs': S.Abs, 'integrate': S.Integral,
                'diff': lambda f, v: S.Derivative(f, v), 'yp': S.Symbol('yp', real=True),
                'C1': S.Symbol('C1', real=True)})
    return S.sympify(s.replace("y'", 'yp').replace('^', '**'), locals=loc, rational=True)


def cut(s, sep):
    d, j, out = 0, 0, []
    for i, ch in enumerate(s):
        d += (ch in '([') - (ch in ')]')
        if ch == sep and not d:
            out.append(s[j:i])
            j = i + 1
    return out + [s[j:]]


def zero(e, x, pts):
    for p in pts:
        v = complex(e.subs(x, p).evalf(30))
        assert abs(v) < 1e-9, (e, p, v)


def check(got, sol, var, x0, vals):
    """Every line of got holds for y=sol; C and D are free constants, fixed by their first use."""
    x, y, yp = sx(var), sx('y'), sx('yp')
    vals = {sx(k): v for k, v in vals.items()}
    ys = sx(sol).subs(vals)
    pts = [x0 + E(j, 50) for j in (1, 2, 3)] if x0 < 0 else [x0 + E(j, 50) for j in (1, 4, 7)]
    let = dict(vals)
    for title, line in got:
        assert line and len(title) <= 28, (title, line)
        if title == 'Solve for the coefficients':
            for part in cut(line, ','):
                a, b = cut(part, '=')
                let[sx(a)] = sx(b).subs(vals)
    for name, v in [(cut(s, '=')[0], cut(s, '=')[1]) for t, s in got if t == 'Solve for C']:
        let[sx(name)] = sx(v).subs(vals)
    for title, line in got[:-1]:
        if title == 'Solve for the coefficients':
            continue
        lhs, rhs = [sx(s) for s in cut(line, '=')]
        if title == 'Integrating factor':
            zero(S.diff(rhs, x) / rhs - lhs.exp.function, x, pts)       # mu'/mu = p
            continue
        if title in ('Separate variables', 'Undo the derivative'):
            f = lhs.function.subs(y, ys) * S.diff(ys, x) if lhs.has(S.Integral) else S.diff(ys, x)
            zero(f.subs(let) - rhs.args[0].subs(let), x, pts)
            continue
        if title == 'Constant solutions':
            assert rhs == 0 and lhs.has(y)
            continue
        if title == 'Multiply by the factor':
            zero(S.diff(lhs.expr.subs(y, ys), x) - rhs, x, pts)
            continue
        e = (lhs - rhs).subs(yp, S.diff(ys, x)).subs(y, ys).doit()
        for c in (sx('C'), sx('D')):
            if e.has(c) and c not in let:           # its value from one point, then all of them
                n = e.subs(let).subs(x, pts[0])
                r = S.nsolve(n, c, 1) if title != 'Exponentiate' else S.solve(n, c)[0]
                let[c] = S.N(r, 30)
        e = e.subs(let)
        free = e.free_symbols - {x}
        assert not free, (title, line, free)
        for p in pts:
            v = complex(e.subs(x, p).evalf(30))
            assert abs(v) < 1e-8, (title, line, p, v)


@pytest.mark.parametrize('case', CASES, ids=lambda c: '%s %s' % (c[0], c[1]))
def test_every_line_holds_for_the_solution(case):
    eq, conds, sol = case[:3]
    var = case[3] if len(case) > 3 else 'x'
    vals = case[4] if len(case) > 4 else {}
    text = 'desolve([%s%s],y)' % (eq, ''.join(',y(%s)=%s' % c for c in conds))
    x = sx(var)
    ys = sx(sol).subs({sx(k): v for k, v in vals.items()})      # the solution itself
    x0 = S.sympify(conds[0][0])
    l, r = [sx(s) for s in cut(_times(eq), '=')]
    ode = (l - r).subs(sx('yp'), S.diff(ys, x)).subs(sx('y'), ys)
    zero(ode.subs({sx(k): v for k, v in vals.items()}), x, [x0 + E(1, 50), x0 + E(1, 7)])
    for a, b in conds:
        d = ys.subs(x, a) - sx(str(b)).subs({sx(k): v for k, v in vals.items()})
        assert abs(complex(d.evalf(30))) < 1e-12
    for ans in ('y=' + sol, 'x-y=0'):               # an explicit and an implicit stored answer
        if var == 't' and ans[0] == 'x':
            continue
        got = work(text, ans)
        assert type(got) is list, (text, got)
        assert got[-1][1] == ans
        check(got, sol, var, x0, vals)
        assert ('Answer' in got[-1][0]) == (ans[0] == 'x' and 'Divide' not in got[-1][0]
                                             and 'back' not in got[-1][0]), got[-1]


def _times(s):
    for a, b in (('2(', '2*('), ('k(', 'k*('), ('600k', '600*k'), ('2y', '2*y'), ('4x', '4*x'),
                 ('2x', '2*x')):
        s = s.replace(a, b)
    return s


@pytest.mark.parametrize('eq,sol,ans,vals', GENERAL)
def test_a_general_solution_names_its_constant(eq, sol, ans, vals):
    got = work('desolve(%s,y)' % eq, ans)
    assert type(got) is list, got
    assert got[-1] == (('Divide, C1: any constant' if eq == "y'=2y-4x" else
                        'Answer, C1: any constant'), ans)
    assert any(t == 'Constant solutions' for t, _ in got) == (',y=' in ans)
    check(got, sol, 'x', S.Integer(1), vals)


def test_the_skydiver_reads_as_the_class_writes_it():
    C.fresh()
    C.answer("desolve([y'=-2(y+17),y(0)=-47],y)")
    assert R.HIST[0][4] & R.F_STEPS
    assert R.go(('steps', 0))[0] == 'ans'
    assert R.STEPS[1:] == [
        ('Separate variables', 'integrate(1/(y+17),y)=integrate(-2,x)'),
        ('Integrate both sides', 'ln(abs(y+17))=C-2*x'),
        ('Use the initial condition', 'ln(abs((-47)+17))=C-2*0'),
        ('Solve for C', 'C=ln(30)'),
        ('Put C back in', 'ln(abs(y+17))=ln(30)-2*x'),
        ('Exponentiate', 'abs(y+17)=30*e^(-2*x)'),
        ('Sign from the condition: -', 'y+17=-30*e^(-2*x)'),
        ('Solve for y', 'y=-30*e^(-2*x)-17')]


def test_the_logistic_equation_shows_its_partial_fractions():
    got = work("desolve([y'=y/5*(1-y/100),y(0)=3],y)", 'y=300/(97*e^(-x/5)+3)')
    assert got[:6] == [
        ('Separate variables', 'integrate(100/(y*(100-y)),y)=integrate(1/5,x)'),
        ('Set up partial fractions', '100/(y*(100-y))=A/y+B/(100-y)'),
        ('Solve for the coefficients', 'A=1,B=1'),
        ('Partial fractions', '100/(y*(100-y))=1/y+1/(100-y)'),
        ('Integrate both sides', 'ln(abs(y))-ln(abs(100-y))=x/5+C'),
        ('Combine the logarithms', 'ln(abs(y/(100-y)))=x/5+C')]


def test_a_second_condition_finds_the_letter():
    got = work("desolve([y'=k(600-y),y(0)=200,y(2)=500],y)", 'y=600-400*2^(-x)')
    assert got[-6:] == [
        ('Solve for y', 'y=600-400*e^(-k*x)'),
        ('Use the other condition', '500=600-400*e^(-2*k)'),
        ('Isolate the exponential', 'e^(-2*k)=1/4'),
        ('Take logarithms', '-2*k=ln(1/4)'),
        ('Solve for k', 'k=-ln(1/4)/2'),
        ('Put k back in', 'y=600-400*2^(-x)')]


@pytest.mark.parametrize('text,ans,tail', [
    # the steps end at the solver's own answer, with the same k
    ("desolve([dp/dt=k(600-p),p(0)=200,p(2)=500],p)", 'p=600-400*2^(-t),k=ln(2)',
     [('Solve for k', 'k=-ln(1/4)/2'), ('Simplify', 'k=ln(2)')]),
    ("desolve([y'=k*y,y(1)=2,y(5)=3],y)", 'y=2*(3/2)^((x-1)/4),k=ln(3/2)/4',
     [('Take logarithms', '4*k=ln(3/2)'), ('Solve for k', 'k=ln(3/2)/4')]),
    ("desolve([dT/dt=k(T-70),T(0)=200,T(10)=150],T)", 'T=130*(13/8)^(-t/10)+70,k=ln(8/13)/10',
     [('Solve for k', 'k=ln(8/13)/10')]),
    ("desolve([y'=k*y,y(0)=80,y(3)=20.5],y)", None,
     [('Solve for k', 'k=ln(41/160)/3'), ('Approximate', 'k=-0.45386724950984')]),
    ("desolve(dy/dt=k*y,y(0)=1,y(1)=6,y)", 'y=6^t,k=ln(6)', [('Solve for k', 'k=ln(6)')]),
    # conditions without a list, t inferred, other letters, decimals
    ("desolve(dv/dt=-2(v+17),v(0)=-47)", 'v=-30*e^(-2*t)-17', [('Sign from the condition: -', 'v+17=-30*e^(-2*t)')]),
    ("desolve([y'=y/5*(1-t/10),y(0)=3],y)", 'y=3*e^(t/5-t^2/100)', [('Exponentiate', 'abs(y)=3*e^(t/5-t^2/100)')]),
    ("desolve(dy/dt=1.2y(1-y),y(0)=0.1,y)", 'y=1/(9*e^(-1.2*t)+1)',
     [('Multiply by the denominator', 'y=e^(6*t/5)/9-y*e^(6*t/5)/9')]),
    # a relation; a start on an equilibrium
    ("desolve([y'=x*y/(y+1),y(0)=1],y)", 'y+ln(abs(y))=x^2/2+1', [('Put C back in', 'y+ln(abs(y))=x^2/2+1')]),
    ("desolve([y'=y/5*(1-y/100),y(0)=100],y)", 'y=100', [('Rate at the condition', '-100*(100-100)/500=0')]),
    ("desolve([y'=sin(y),y(0)=pi],y)", 'y=pi', [('Rate at the condition', "y'=0")])])
def test_the_steps_end_at_the_answer_of_the_solver(text, ans, tail):
    C.fresh()
    del R.STEPS[:]
    rec = R.go(('eval', text))
    assert rec[0] == 'ans' and rec[3] & (R.F_STEPS | R.F_APPROX) == R.F_STEPS
    assert ans is None or rec[1] == ans
    assert R.go(('steps', 0))[0] == 'ans'
    got = R.STEPS[1:]
    del R.STEPS[:]
    assert got[-1][1] == rec[1] and got[-1 - len(tail):-1] == tail, got


def test_no_steps_where_the_start_leaves_more_than_one_solution():
    for text in ("desolve([y'=sqrt(y),y(0)=0],y)", "desolve([y'=2x*sqrt(1-y^2),y(0)=1],y)",
                 "desolve([y'=y^(2/3),y(0)=0],y)"):
        C.fresh()
        del R.STEPS[:]
        assert R.go(('eval', text))[0] == 'ans' and R.go(('steps', 0))[1] == NONE


def test_a_constant_solution():
    assert work("desolve([y'=y*(1-y),y(0)=1],y)", 'y=1') == [
        ('Rate at the condition', '-1*(1-1)=0'), ('The rate is 0: y is constant', 'y=1')]


@pytest.mark.parametrize('text,ans', [
    ("desolve([y'=y*(1-y),y(0)=1/2],y)", "desolve([y'=y*(1-y),y(0)=1/2],y)"),   # unevaluated
    ("desolve(y''+y=0,y)", 'y=C1*cos(x)+C2*sin(x)'),
    ("desolve([y'=sqrt(y),y(0)=0],y)", 'y=0,y=x^2/4'),              # not unique
    ("desolve([y'=x/y,y(0)=0],y)", 'y=x'),
    ("desolve([y'=k*y^2,y(0)=1,y(2)=-5],y)", 'y=1'),                # across a pole
    ("desolve([y'=k*y,y(0)=1,y(2)=-5],y)", 'y=1'),
    ("desolve([y'=a*k*y,y(0)=1,y(2)=5],y)", 'y=1'),                 # two letters
    ("desolve([y'=x+y,y(0)=1,y(1)=3],y)", 'y=1'),
    ("desolve([y'=y,y'(0)=1],y)", 'y=e^x'),
    ("desolve(y'=y+x*y^2,y)", 'y=0'),                               # Bernoulli
    ("desolve(y'=y*e^(x^2),y)", 'y=0')])                            # no elementary integral
def test_no_steps(text, ans):
    assert work(text, ans) == NONE


def test_the_hint_is_for_first_order_only():
    C.fresh()
    C.answer("desolve(y''+y=0,y)")
    assert not R.HIST[0][4] & R.F_STEPS


@pytest.mark.parametrize('text,ans,lines', [
    ("desolve([y'=C*y,y(0)=5],y)", 'y=5*e^(C*x)',
     [('Integrate both sides', 'ln(abs(y))=C*x+R'), ('Solve for R', 'R=ln(5)')]),
    ("desolve([y'=k*y,y(0)=C],y)", 'y=C*e^(k*x)', [('Put R back in', 'ln(abs(y))=k*x+ln(abs(C))')]),
    ("desolve([y'=C*y+x,y(0)=1],y)", 'y=1', [('Solve for R', 'R=(C^2+1)/C^2')]),
    ("desolve([y'=C*x,y(0)=1],y)", 'y=1', [('Put R back in', 'y=1')]),
    ("desolve([y'=A*y*(B-y),y(0)=1],y)", 'y=1',
     [('Set up partial fractions', '1/(y*(y-B))=Q/(y-B)+P/y')]),
    ("desolve(y'=D*y+2,y)", 'y=C1*e^(D*x)-2/D', [('Write S for the constant', 'D*y+2=S*e^(D*x)')])])
def test_a_constant_of_the_working_is_not_a_letter_of_the_equation(text, ans, lines):
    got = work(text, ans)
    for t in lines:
        assert t in got, got


def test_the_two_signs_of_a_root_are_not_constant_solutions():
    got = work("desolve(y'=x/y,y)", 'y=sqrt(x^2+C1),y=-sqrt(x^2+C1)')
    assert [t for t, _ in got] == ['Separate variables', 'Integrate both sides', 'Answer, C1: any constant']
    got = work("desolve(y'=y^2,y)", 'y=-1/(x+C1),y=0')
    assert ('Constant solutions', 'y^2=0') in got


def test_the_second_condition_goes_into_the_line_before_it():
    got = work("desolve([y'=k*x/y,y(0)=-2,y(1)=-5],y)", 'y=-sqrt(21*x^2+4),k=21')
    assert got[-4:] == [
        ('Isolate the y term', 'y^2=k*x^2+4'), ('Use the other condition', '(-5)^2=1^2*k+4'),
        ('Solve for k', 'k=21'), ('Put k back in', 'y=-sqrt(21*x^2+4),k=21')]


@pytest.mark.parametrize('text,ans', [
    ("desolve([y'=i*y,y(0)=1],y)", 'y=e^(i*x)'),
    ("desolve([y'=sqrt(y),y(0)=-4],y)", '2*sqrt(y)=x+4*i'),
    ("desolve([y'=y/sqrt(x),y(-1)=2],y)", 'y=2*e^(2*sqrt(x)-2*i)'),
    ("desolve([y'=ln(x),y(-1)=2],y)", 'y=-x+x*ln(x)+i*pi+1'),
    ("desolve([y'=y,y(0)=e^1000],y)", 'y=e^(x+1000)')])         # past the floats: TypeError
def test_no_steps_without_a_real_value(text, ans):
    assert work(text, ans) == NONE


# -- the screen ------------------------------------------------------------------------------

@pytest.mark.parametrize('case', CASES, ids=lambda c: '%s %s' % (c[0], c[1]))
def test_no_line_falls_back_to_text(case, monkeypatch):
    import stepview as V
    import ti_system as TS
    import ui as U
    text = 'desolve([%s%s],y)' % (case[0], ''.join(',y(%s)=%s' % c for c in case[1]))
    R.STEPS[:] = ['desolve'] + work(text, 'y=' + case[2])
    keys = [26] * 20 + [45]                     # every page, then CLEAR
    flat = []
    monkeypatch.setattr(U, 'R', R, raising=False)
    monkeypatch.setattr(TS, 'wait_key', lambda: keys.pop(0))
    monkeypatch.setattr(D, 'wrap', lambda s, n: flat.append(s) or [s])
    V.view()
    del R.STEPS[:]
    assert flat == [] and not keys


def test_the_steps_open_in_a_session_and_the_next_command_runs():
    s = KS.run("desolve([y'=-2(y+17),y(0)=-47],y){enter}{snap}{enter}{snap}{right}{snap}{right}"
               "{snap}{clear}diff(x^2,x){enter}")
    home, one, two, three = [x[1] for x in s.snaps]
    assert 'ENTER: steps' in home
    assert one.startswith('Steps 1-') and ' of 8' in one and '1 Separate variables' in one
    R2 = s.mods['run']
    assert R2.STEPS == [] and [e[1] for e in R2.HIST] == ['y=-30*e^(-2*x)-17', '2*x']


@pytest.mark.parametrize('line', ["desolve([y'=1.2*y*(1-y),y(0)=0.1],y)", "desolve([y'=0.5*y,y(0)=2],y)"])
def test_the_steps_open_with_decimals_typed(line, monkeypatch):
    """Also when the solver works exactly and leaves ctx[X_APPROX] at 0: then record marks the
    answer as a numeric fallback, and ENTER would run the line again."""
    import printer
    rec = printer.record
    monkeypatch.setattr(printer, 'record', lambda v, job: (lambda r: r[:3] + (r[3] | R.F_APPROX,))(rec(v, job)))
    C.fresh()
    assert R.go(('eval', line))[3] & (R.F_STEPS | R.F_APPROX) == R.F_STEPS
    monkeypatch.undo()
    s = KS.run(line + '{enter}{snap}{enter}{snap}')
    assert 'ENTER: steps' in s.snaps[0][1] and s.snaps[1][1].startswith('Steps 1-')


def test_the_derivative_may_name_its_variable():
    """y'(t), as dy/dt is read, and conditions as arguments: the steps of the plain form."""
    ans = 'y=-30*e^(-2*t)-17'
    want = work("desolve([y'=-2(y+17),y(0)=-47],t,y)", ans)
    assert len(want) == 8 and want[0][1] == 'integrate(1/(y+17),y)=integrate(-2,t)'
    assert work("desolve([y'(t)=-2(y+17),y(0)=-47],y)", ans) == want
    assert work("desolve([y'(t)=-2*(y(t)+17),y(0)=-47])", ans) == want
    assert work("desolve(y'(t)=-2(y+17),y(0)=-47,y)", ans) == want
    assert work("desolve([y'(t)=-2(y+17),y(0)=-47],x,y)", ans) == NONE
