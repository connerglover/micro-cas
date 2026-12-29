"""Vectors (grad.py): list arithmetic, dot, cross, norm, div, curl, and mixed partials."""
import random

import pytest
import sympy as S

import draw as D
import keyscript as KS
import parse as P
import run as R


@pytest.fixture(autouse=True)
def session(monkeypatch):
    for name, value in (('ANS', None), ('HIST', []), ('VARS', {}), ('FUNCS', {}),
                        ('MODS', {}), ('LOADED', []), ('USE', {}), ('PINNED', []),
                        ('LIVE', {}), ('NEEDED', []), ('CLOCK', [0])):
        monkeypatch.setattr(R, name, value)
    monkeypatch.setattr(R, 'SET', {'deg': 0})
    monkeypatch.setattr(P, 'SESS', R)


def ev(line):
    return R.go(('eval', line))[:2]


def sy(text):
    return S.sympify(text.replace('^', '**'), {'e': S.E})


@pytest.mark.parametrize('line, want', [
    ('[1,2,3]+[4,5,6]', '[5,7,9]'),
    ('[1,2,3]-[4,5,7]', '[-3,-3,-4]'),
    ('[1,2]-[1,2]', '[0,0]'),
    ('2*[1,2,3]', '[2,4,6]'),
    ('[1,2,3]*x', '[x,2*x,3*x]'),
    ('0*[1,x]', '[0,0]'),
    ('-[1,x]', '[-1,-x]'),
    ('[1,2,3]/2', '[1/2,1,3/2]'),
    ('[sqrt(2),1/3]*sqrt(2)', '[2,sqrt(2)/3]'),
    ('[a,b]-[x,y]', '[a-x,b-y]'),
    ('[1.5,2]+[1,2]', '[2.5,4.0]'),
    ('grad(x*y)*3', '[3*y,3*x]'),
    ('[x,y]=2*[1,2]', '[x,y]=[2,4]'),
    ('dot([1,2,3],[4,5,6])', '32'),
    ('dot([a,b],[x,y])', 'a*x+b*y'),
    ('cross([1,2,3],[4,5,6])', '[-3,6,-3]'),
    ('cross([a,b,c],[x,y,z])', '[b*z-c*y,c*x-a*z,a*y-b*x]'),
    ('norm([3,4])', '5'),
    ('norm([1,2,3])', 'sqrt(14)'),
    ('norm([x,y])', 'sqrt(x^2+y^2)'),
    ('norm([cos(t),sin(t)])', '1'),
    ('norm([3*t,4*t])', '5*abs(t)'),
    ('norm([i,1])', 'sqrt(2)'),
    ('norm([0,0])', '0'),
    ('[3,4]/norm([3,4])', '[3/5,4/5]'),
])
def test_arithmetic(line, want):
    assert ev(line) == ('ans', want)


@pytest.mark.parametrize('line, text', [
    ('[1,2]+[1,2,3]', 'Vectors differ in length'),
    ('dot([1,2],[1,2,3])', 'Vectors differ in length'),
    ('cross([1,2,3],[1,2])', 'Vectors differ in length'),
    ('[1,2]*[3,4]', 'Use dot(a,b) or cross(a,b)'),
    ('[1,2]/[1,2]', 'Not defined for vectors'),
    ('1/[1,2]', 'Not defined for vectors'),
    ('[1,2]^2', 'Not defined for vectors'),
    ('2^[1,2]', 'Not defined for vectors'),
    ('[1,2]!', 'Not defined for vectors'),
    ('[1,2]+1', 'Expected a vector, e.g. [1,2,3]'),
    ('a-[1,2]', 'Expected a vector, e.g. [1,2,3]'),
    ('norm(5)', 'Expected a vector, e.g. [1,2,3]'),
    ('[]+[]', 'Expected a vector, e.g. [1,2,3]'),
    ('cross([1,0],[0,1])', 'Needs 3 entries'),
    ('curl([x,y])', 'Needs 3 entries'),
    ('[[1,2],[3,4]]*2', 'Invalid use of a result'),
    ('solve(x^2=1,x)*2', 'Invalid use of a result'),
    ('[1,2]*(x=1)', 'Invalid use of a result'),
    ('[1,2]/0', 'Undefined'),
    ('[1,2]+(1=>a)', 'Invalid assignment'),
])
def test_errors(line, text):
    assert ev(line) == ('msg', text)
    assert ev('1+1') == ('ans', '2')


def test_lists_that_are_no_vectors_keep_their_meaning():
    assert ev('solve(x^2=1,x)') == ('ans', 'x=-1,x=1')
    assert ev('ans()') == ('ans', 'x=-1,x=1')
    assert ev('solve([x+y=3,x-y=1],[x,y])') == ('ans', 'x=2,y=1')
    assert ev('[1,2]=[1,2]') == ('ans', 'true')
    assert ev('[[1,2],[3,4]]') == ('ans', '[[1,2],[3,4]]')
    assert ev("desolve([y'=y,y(0)=1],y)") == ('ans', 'y=e^x')
    assert ev('diff([x^2,x],x)') == ('ans', '[2*x,1]')


def test_ans_variables_and_functions():
    assert ev('[1,2,3]=>w') == ('ans', '[1,2,3]')
    assert ev('2w+w') == ('ans', '[3,6,9]')
    assert ev('ans()/3') == ('ans', '[1,2,3]')
    assert ev('w*w') == ('msg', 'Use dot(a,b) or cross(a,b)')
    assert ev('ans()-w') == ('ans', '[0,0,0]')
    ev('f(t)=t*[1,2]')
    assert ev('f(3)+[1,1]') == ('ans', '[4,7]')


@pytest.mark.parametrize('line, want', [
    # these had an answer with [1,2] as a constant factor before lists were multiplied out
    ('integrate([1,2]*x,x)', '[x^2/2,x^2]'),
    ('integrate([1,2]*x,x,0,1)', '[1/2,1]'),
    ('sum([1,2]*k,k,1,n)', '[(n^2+n)/2,n^2+n]'),
    ('limit([1,2]*sin(x)/x,x,0)', '[1,2]'),
    ('taylor([1,2]*e^x,x,0,1)', '[1+x+O(x^2),2+2*x+O(x^2)]'),
    ('riemann([1,2]*x,x,0,1,2,mid)', '[1/2,1]'),
    ('integrate([cos(t),sin(t)],t,0,pi)', '[0,2]'),
    ('integrate([1.5*x,1],x,0,1)+[1,1]', '[1.75,2.0]'),
    ('integrate([x,e^(-x^2)],x)', '[x^2/2,integrate(e^(-x^2),x)]'),
    ('limit([1/x,1],x,0)', '[undef,1]'),
    ('norm(sum([k,0],k,1,3))', '6'),
])
def test_calculus_of_a_vector_goes_entry_by_entry(line, want):
    assert ev(line) == ('ans', want)


def test_numeric_arithmetic_loads_the_vector_pack_only():
    for line in ('[1,2]+[3,4]', 'dot([1,2],[3,4])', 'norm([3,4])', 'cross([1,2,3],[4,5,6])'):
        assert ev(line)[0] == 'ans'
        assert R.LOADED == ['grad']


@pytest.mark.parametrize('line, want', [
    ('diff(x^2*y,x,y)', '2*x'),
    ('diff(x^2*y^3,x,y,2)', '12*x*y'),
    ('diff(x^2*y^3,y,2,x)', '12*x*y'),
    ('diff(x^2*y^3*z^2,x,2,y,3,z,1)', '24*z'),
    ('d(x*y*z,x,y,z)', '1'),
    ('diff(x^4,x,0,y)', '0'),
    ('diff(x^4,x,2)', '12*x^2'),
    ('diff(x^4,x,0)', 'x^4'),
    ('diff(g(x,y),x,y)', 'diff(diff(g(x,y),x),y)'),
    ('diff(x^2+y^2=1,x,y,2)', '-1/y^3'),            # implicit, with the equation (sdiff.g_tidy)
    ('diff(y=x^2*z,x,y)', '2*x*z'),
])
def test_mixed_partials(line, want):
    assert ev(line) == ('ans', want)


@pytest.mark.parametrize('line', [
    'diff(x^4,x,2,3)', 'diff(x^4,x,1/2)', 'diff(x^4,2,x)', 'diff(x*y,x,2*y)', 'diff(x^4,x,-1)',
    'diff(x*y,x,100,y)', 'diff(x^2+y^2=1,x,2,y)', 'diff(x^2+y^2=1,x,y,2,x)'])
def test_bad_orders(line):
    assert ev(line) == ('msg', 'Invalid argument')


def test_mixed_partials_against_sympy():
    x, y = S.symbols('x y')
    for f in ('x^3*sin(x*y)', 'e^(x*y)/(y^2+1)', 'ln(x^2+y^2)', 'x^y'):
        got = ev('diff(%s,x,y,2)' % f)
        assert got[0] == 'ans'
        error = sy(got[1]) - S.diff(sy(f), x, y, 2)
        for px, py in ((S.Rational(3, 7), S.Rational(5, 4)), (2, S.Rational(1, 3))):
            assert abs(S.N(error.subs({x: px, y: py}), 30)) < 1e-20


def test_steps_of_a_mixed_partial():
    assert ev('diff(x^2*y^2,x,y)') == ('ans', '4*x*y')
    assert R.go(('steps', len(R.HIST) - 1))[0] == 'ans'
    assert R.STEPS[1:] == [('Differentiate', 'diff(x^2*y^2,x)=2*x*y^2'),
                           ('Differentiate again', 'diff(2*x*y^2,y)=4*x*y'),
                           ('Answer', 'diff(x^2*y^2,x,y)=4*x*y')]


@pytest.mark.parametrize('line, want', [
    ('div([x^2,y^2,z^2],[x,y,z])', '2*(x+y+z)'),
    ('div([x*y,y*z,z*x])', 'x+y+z'),
    ('div([x^2,3])', '2*x'),                    # fewer symbols than entries: x,y
    ('div([r*s,s^2])', '3*s'),                  # its own symbols, in name order
    ('div([a*x,2],[x,y])', 'a'),
    ('div([z,x^2],[z,x])', '2*x+1'),
    ('2div([x,y])', '4'),
    ('curl([-y,x,0])', '[0,0,2]'),
    ('curl([y*z,x*z,x*y],[x,y,z])', '[0,0,0]'),
    ('curl([0,0,x],[x,y,z])', '[0,-1,0]'),
    ('curl(grad(x*y*z^2))', '[0,0,0]'),
    ('div(curl([x^2*y,y*z,x*z*sin(y)]))', '0'),
])
def test_div_and_curl(line, want):
    assert ev(line) == ('ans', want)


@pytest.mark.parametrize('line, text', [
    ('div([a*x,2])', 'Which variables? Add [x,y,z]'),       # a is a parameter, or a coordinate
    ('div([x*z,z])', 'Which variables? Add [x,y,z]'),
    ('curl([a,b,x])', 'Which variables? Add [x,y,z]'),
    ('div([x,y],[x,x])', 'Invalid argument'),
    ('div([x,y],[x,y,z])', 'Invalid argument'),
    ('div([x,y],x)', 'Invalid argument'),
    ('curl([x,y,z],[x,y,2])', 'Invalid argument'),
    ('div(x)', 'Expected a vector, e.g. [1,2,3]'),
])
def test_div_and_curl_errors(line, text):
    assert ev(line) == ('msg', text)


def test_vector_calculus_against_sympy():
    xyz = S.symbols('x y z')
    pool = ('x*y*z', 'sin(x*y)', 'e^(y*z)', 'x^2/(z^2+1)', 'ln(x^2+y^2)', 'z*cos(x)', 'y^3', '7')
    rnd = random.Random(5)
    at = dict(zip(xyz, (S.Rational(3, 7), S.Rational(5, 4), S.Rational(2, 3))))
    for k in range(6):
        f = [rnd.choice(pool) for j in range(3)]
        g = [sy(u) for u in f]
        field = '[' + ','.join(f) + '],[x,y,z])'
        d = [[S.diff(u, v) for v in xyz] for u in g]
        want = [d[0][0] + d[1][1] + d[2][2],
                d[2][1] - d[1][2], d[0][2] - d[2][0], d[1][0] - d[0][1]]
        got = [sy(ev('div(' + field)[1])] + list(sy(ev('curl(' + field)[1]))
        for a, b in zip(got, want):
            assert abs(S.N((a - b).subs(at), 30)) < 1e-20, f
        u, v = S.Matrix(g), S.Matrix([g[1], g[2], g[0]])
        swap = '[' + ','.join((f[1], f[2], f[0])) + ']'
        args = '([' + ','.join(f) + '],' + swap + ')'
        got = [sy(ev('dot' + args)[1])] + list(sy(ev('cross' + args)[1]))
        got.append(sy(ev('norm(' + swap + ')')[1]))
        for a, b in zip(got, [u.dot(v)] + list(u.cross(v)) + [S.sqrt(v.dot(v))]):
            assert abs(S.N((a - b).subs(at), 30)) < 1e-20, f


@pytest.mark.parametrize('line, want', [
    ('diff(sin(x*y),x,2,y)', '-x*y^2*cos(x*y)-2*y*sin(x*y)'),
    ('diff(x^2*y^3,x,y,2)', '12*x*y'),
    ('diff(x^2*y^3*z^2,x,2,y,3,z)', '24*z'),
    ('cross([1,2,3],[4,5,6])', '[-3,6,-3]'),
    ('div([x^2,x*y,z],[x,y,z])', '3*x+1'),
])
def test_typed_key_by_key(line, want):
    s = KS.run(line + '{enter}')
    assert s.ans == want


def test_a_name_in_the_order_box_is_drawn_as_a_call():
    def kinds(line):
        return [n[0] for n in D.mparse(line, D.mlex(line), 0)[0]]
    assert 'T' in kinds('diff(x^2*y,x,2)') and 'T' in kinds('diff(x^2*y,x,)')
    assert 'T' not in kinds('diff(x^2*y,x,y)')
