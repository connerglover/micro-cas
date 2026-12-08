"""T2.7/T3.1/T3.6: definite, improper and nested integrals through the commands."""
import math

import pytest
import sympy as S

import alg as A
import node as K
import parse as P
import run as R
import cascheck as C
from test_diff import drive, nd


@pytest.fixture(autouse=True)
def session(monkeypatch):
    C.fresh()
    R.need('def')


@pytest.mark.parametrize('source,expected', [
    ('integrate(x^2,x,0,1)', '1/3'),
    ('integrate(sin(x),x,0,pi)', '2'),
    ('integrate(sqrt(1-x^2),x,0,1)', 'pi/4'),
    ('integrate(1/(2+cos(x)),x,0,2*pi)', '2*pi/sqrt(3)'),
    ('integrate(1/x^2,x,1,oo)', '1'),
    ('integrate(1/sqrt(x),x,0,1)', '2'),
    ('integrate(exp(-x),x,0,oo)', '1'),
    ('integrate(exp(x),x,-oo,0)', '1'),
    ('integrate(1/(1+x^2),x,-oo,oo)', 'pi'),
    ('integrate(ln(x),x,0,1)', '-1'),
    ('integrate(abs(x),x,-1,1)', '1'),
    ('integrate(x^2,x,1,0)', '-1/3'),
    ('integrate(x^2,x,1,1)', '0'),
    ('integrate(x^3,x,-2,2)', '0'),
    ('integrate(x*y,y,0,x)', 'x^3/2'),
    ('integrate(integrate(x*y,y,0,x),x,0,1)', '1/8'),
    ('polararea(2*cos(t),t,0,pi)', 'pi'),
    ('paramarea(t-sin(t),1-cos(t),t,0,2*pi)', '3*pi'),
    ('arclen(x^(3/2),x,0,4)', '8*(10^(3/2)-1)/27'),
])
def test_exact_definite_integrals(source, expected):
    record = R.go(('eval', source))
    assert record[0] == 'ans', (source, record)
    assert not record[3] & R.F_APPROX, (source, record)
    C.equivalent(record[1], expected)


@pytest.mark.parametrize('source,reason', [
    ('integrate(1/x,x,1,oo)', 0),
    ('integrate(1/x^2,x,-1,1)', 1),
    ('integrate(1/x,x,-1,1)', 1),
    ('integrate(1/(x-1)^2,x,0,2)', 1),
    ('integrate(1/x^2,x,0,1)', 1),
    ('integrate(x,x,0,oo)', 0),
    ('integrate(exp(x^2),x,0,oo)', 0),
    ('integrate(1/(x-1)^2,x,0,oo)', 1),
])
def test_divergence_sentinels(source, reason):
    args = P.rpn(P.tokens(source, 0))
    result = drive(P.g_eval(args, [0, None, 0, 0]))
    assert K.N[result] == (K.DIVG, K.num(reason))


def test_phase_drop_releases_integration_but_keeps_the_norm_family():
    # diff is a part of the norm family: dropping it would evict the largest family pack
    # mid-command, only for the evaluation phase to import it again.
    norm = R.MODS['norm']
    args = P.rpn(P.tokens('integrate(x^2,x,0,1)', 0))
    assert drive(P.g_eval(args, [0, None, 0, 0])) == nd('1/3')
    assert 'norm' in R.LOADED and R.MODS['norm'] is norm
    assert 'int' not in R.LOADED


def test_divergence_message_and_nested_propagation():
    for source in ('integrate(1/x,x,1,oo)',
                   'integrate(integrate(1/x^2,x,-1,1),y,0,1)'):
        record = R.go(('eval', source))
        assert record[0] == 'msg' and record[1].startswith('Diverges')


@pytest.mark.parametrize('source,expected', [
    ('integrate(exp(x^2),x,0,1)', 1.4626517459071816),
    ('integrate(sqrt(1+sin(x)^4*cos(x)^6),x,0,2)', 2.009271279500827),
    ('integrate(exp(-x^2)/(1+x^2),x,-oo,oo)', math.pi * math.e * math.erfc(1)),
])
def test_numeric_integrals(source, expected):
    record = R.go(('eval', source))
    assert record[0] == 'ans' and record[3] & R.F_APPROX, (source, record)
    assert float(C.sx(record[1])) == pytest.approx(expected, rel=1e-6, abs=1e-7)


def test_degree_mode():
    R.SET['deg'] = 1
    C.equivalent(C.answer('integrate(sin(x),x,0,180)'), '360/pi')


def test_unhandled_symbolic_integral_remains_formal():
    result = C.answer('integrate(exp(x^2),x,0,a)')
    assert 'integrate(' in result


@pytest.mark.parametrize('source', ['integrate(x,x+1,0,1)', 'integrate(x,x,x,1)'])
def test_invalid_arguments(source):
    assert R.go(('eval', source))[0] == 'msg'


def test_quadrature_budget(monkeypatch):
    module = R.MODS['defb']
    calls = [0]
    original = A.nrun
    def counted(*args):
        calls[0] += 1
        return original(*args)
    monkeypatch.setattr(A, 'nrun', counted)
    f, x, a, b = nd('exp(x^2)'), K.sym('x'), K.ZERO, K.ONE
    result = drive(module.g_quad(f, x, a, b))
    assert result is not None and K.N[result][0] == K.FLT
    assert calls[0] <= R.MODS['def'].MAXEVAL + 2


def test_crosscheck_rejects_bad_primitive(monkeypatch):
    def wrong_primitive(f, x, depth=0):
        yield (K.ZERO, K.ZERO)
    monkeypatch.setattr(R.need('int'), 'g_int', wrong_primitive)
    record = R.go(('eval', 'integrate(x^2,x,0,1)'))
    assert record[0] == 'ans' and record[3] & R.F_APPROX
    assert float(C.sx(record[1])) == pytest.approx(1/3, abs=1e-8)


def test_unknown_numeric_integral_remains_formal():
    assert C.answer('integrate(f(x),x,0,1)') == 'integrate(f(x),x,0,1)'


@pytest.mark.parametrize('center', ['1/10', '1/3'])
def test_missed_narrow_peak_is_not_reported_as_zero(center):
    command = 'integrate(exp(-1000000*(x-' + center + ')^2),x,0,1)'
    result = C.answer(command)
    assert 'integrate(' in result or abs(float(C.sx(result)) - 0.00177245385090552) < 1e-8


@pytest.mark.parametrize('baseline,value', [('1', 1), ('x', .5)])
def test_narrow_peak_above_nonzero_baseline(baseline, value):
    command = 'integrate(' + baseline + '+exp(-1000000*(x-1/10)^2),x,0,1)'
    record = R.go(('eval', command))
    if record[0] == 'ans' and 'integrate(' not in record[1]:
        assert float(C.sx(record[1])) == pytest.approx(value + .00177245385090552, abs=1e-8)


@pytest.mark.parametrize('periods', [20, 50])
def test_primitive_jump_capacity_never_silently_truncates(periods):
    command = 'integrate(1/(2+cos(x)),x,0,' + str(2*periods) + '*pi)'
    record = R.go(('eval', command))
    if record[0] == 'ans' and 'integrate(' not in record[1]:
        assert float(C.sx(record[1])) == pytest.approx(2*periods*math.pi/math.sqrt(3), rel=1e-7)


def test_quadratic_rational_peak_remains_accurate():
    result = C.answer('integrate(1+1/(1000000*(x-1/10)^2+1),x,0,1)')
    assert 'integrate(' in result or float(C.sx(result)) == pytest.approx(
        1+(math.atan(100)+math.atan(900))/1000, abs=1e-8)


@pytest.mark.parametrize('peak', ['exp(-1000000000000*(x-1/10)^4)', '1/(1+1000000000000*(x-1/10)^4)'])
def test_unresolved_higher_order_peak_is_held(peak):
    record = R.go(('eval', 'integrate(1+' + peak + ',x,0,1)'))
    assert record[0] == 'msg' or 'integrate(' in record[1]


@pytest.mark.parametrize('command,value', [
    ('integrate(integrate(exp(-x^2-y^2),y,0,1),x,0,1)', .5577462853510337),
    ('integrate(integrate(exp(y^2),y,0,x),x,0,1)', .603510831677659),
    ('integrate(integrate(exp(x*y^2),y,0,1),x,1,0)', -1.207021663355318)])
def test_whole_double_integral_numeric_fallback(command, value):
    record = R.go(('eval', command))
    assert record[0] == 'ans' and record[3] & R.F_APPROX
    assert float(C.sx(record[1])) == pytest.approx(value, abs=2e-8)


# -- step functions and gaps: an approximation, an exact primitive or a message, never the input -

def pieces(g, cuts):
    """The exact integral of g, constant between the sorted cuts, from its midpoint values."""
    return sum(g((p + q) / 2) * (q - p) for p, q in zip(cuts, cuts[1:]))


@pytest.mark.parametrize('command, value', [
    ('integrate(floor(x),x,0,5/2)', 2),
    ('integrate(ceil(x),x,0,5/2)', 4.5),
    ('integrate(floor(x),x,5/2,0)', -2),
    ('integrate(1/floor(x),x,1,7/2)', 1 + 1 / 2 + 1 / 6),
    ('integrate(floor(x),x,0,25)', 300),
    ('integrate(x*floor(x),x,0,17)', 1564),
    ('integrate(x*floor(x),x,0,2)', 1.5),
    ('integrate(floor(x)^2,x,1/2,5/2)', 1 + 2),
    ('integrate(floor(x^2),x,0,2)', pieces(lambda x: math.floor(x * x),
                                           [0, 1, 2 ** .5, 3 ** .5, 2])),
    ('integrate(floor(1/x),x,1/10,1)', pieces(lambda x: math.floor(1 / x),
                                              [1 / k for k in range(10, 0, -1)])),
    ('integrate(sign(sin(x)),x,0,4)', 2 * math.pi - 4),
    ('integrate(sign(x-1/3)*x^2,x,0,1)', (1 - 2 / 27) / 3),
    ('integrate(sqrt(x)*sign(x-1/2),x,0,1)', 2 / 3 * (1 - 2 * .5 ** 1.5)),
    ('integrate(1/sqrt(abs(x)),x,-1,1)', 4),
])
def test_integrals_across_jumps_are_flagged_approximations(command, value):
    r = R.go(('eval', command))
    assert r[0] == R.R_ANS and r[3] & R.F_APPROX, r
    assert float(r[1]) == pytest.approx(value, abs=1e-7), r


@pytest.mark.parametrize('command, value', [('integrate(floor(x),x,0,1)', 0),
                                            ('integrate(floor(x),x,3/2,7/4)', .25)])
def test_step_function_without_a_jump_on_the_interval(command, value):
    r = R.go(('eval', command))
    assert r[0] == R.R_ANS and float(r[1]) == pytest.approx(value), r


@pytest.mark.parametrize('command, text', [
    ('integrate(sign(x),x)', 'abs(x)'),
    ('integrate(sign(2*x+1),x)', 'abs(2*x+1)/2'),
    ('integrate(sign(x),x,-1,2)', '1'),
    # by parts with u = x: sign has the primitive abs, and x*abs(x)/2 is smooth
    ('integrate(x*sign(x),x)', 'x*abs(x)/2'),
    ('integrate(x*sign(x),x,-1,2)', '5/2'),
])
def test_sign_has_an_exact_primitive(command, text):
    r = R.go(('eval', command))
    assert r[:2] == (R.R_ANS, text) and not r[3] & R.F_APPROX


@pytest.mark.parametrize('command', [
    'integrate(floor(x),x)', 'integrate(ceil(x),x)', 'integrate(x^2*sign(x)*floor(x),x)',
    'integrate(x+floor(x),x)', 'integrate(x!,x)', 'diff(x!,x)', 'diff(x*x!,x)',
    'integrate(floor(x),x,a,b)', 'integrate(floor(x)*y,x,0,5/2)',
    'integrate(sign(x-1)*e^(-x^2),x,-oo,oo)'])
def test_a_gap_without_a_value_is_a_message(command):
    r = R.go(('eval', command))
    assert r[:2] == (R.R_MSG, 'No closed form: the function has jumps or gaps'), r
    assert R.go(('eval', '1+1'))[1] == '2'              # the next command runs


@pytest.mark.parametrize('command, text', [
    ('integrate(1/abs(x),x,-1,1)', 'No result: the integrand is not continuous'),
    ('integrate(sin(1/x),x,0,1)', 'No result: the integrand is not continuous'),
    ('integrate(floor(x),x,0,26)', 'Too many break points'),
    ('integrate(floor(x),x,0,1000)', 'Too many break points'),
    ('integrate(floor(1/x),x,0,1)', 'Too many break points'),
])
def test_a_failed_approximation_is_a_message(command, text):
    assert R.go(('eval', command))[:2] == (R.R_MSG, text)


@pytest.mark.parametrize('command, text', [
    ('integrate(e^(-x^2),x)', 'integrate(e^(-x^2),x)'),
    ('integrate(x^x,x)', 'integrate(x^x,x)'),
    ('diff(g(x),x)', 'diff(g(x),x)'),
    ('diff(integrate(floor(x),x),x)', 'floor(x)'),
])
def test_formal_results_of_other_functions_stay(command, text):
    assert R.go(('eval', command))[:2] == (R.R_ANS, text)


# -- memory: the two routes (docs/notes/FASTBOOT.md, "Definite integrals") ------------------------

def needed(monkeypatch, command):
    """The runtime keys a command asks the loader for, and its record."""
    keys = []
    original = R.need
    def spy(key):
        keys.append(key)
        return original(key)
    monkeypatch.setattr(R, 'need', spy)
    return keys, R.go(('eval', command))


@pytest.mark.parametrize('command, text', [
    ('integrate(1/x,x,1,2)', 'ln(2)'),
    ('integrate(ln(x),x,1,2)', '2*ln(2)-1'),
    ('integrate(1/(1+x^2),x,0,1)', 'pi/4'),
    ('integrate(x/(x^2+1),x,0,1)', 'ln(2)/2'),
    ('integrate(1/(x^2-1),x,2,3)', '-(ln(2)-ln(3))/2'),
    ('integrate(1/(2+cos(x)),x,0,2*pi)', '2*sqrt(3)*pi/3'),
    ('integrate(sqrt(x^2+1),x,0,1)', '(sqrt(2)-ln(2)+ln(2*(sqrt(2)+1)))/2'),
])
def test_a_continuous_integrand_never_loads_the_solver(monkeypatch, command, text):
    keys, r = needed(monkeypatch, command)
    assert r[:2] == (R.R_ANS, text), r
    assert 'solve' not in keys, keys


@pytest.mark.parametrize('command', ['integrate(e^(-x^2),x,0,1)', 'integrate(e^(x^2),x,-1,2)'])
def test_a_smooth_feature_is_not_tested_for_divergence(monkeypatch, command):
    keys, r = needed(monkeypatch, command)
    assert r[0] == R.R_ANS and r[3] & R.F_APPROX, r
    assert 'lim' not in keys and 'solve' not in keys, keys


@pytest.mark.parametrize('command, value', [('integrate(floor(x),x,0,3)', 3),
                                            ('integrate(x*ceil(x),x,0,2)', 3.5)])
def test_a_step_integrand_has_no_primitive_to_search_for(monkeypatch, command, value):
    def no_search(f, x, depth=0):
        raise AssertionError('searched for a primitive')
        yield
    monkeypatch.setattr(R.need('int'), 'g_int', no_search)
    keys, r = needed(monkeypatch, command)
    assert r[0] == R.R_ANS and float(r[1]) == pytest.approx(value), r
    assert 'solve' not in keys, keys


@pytest.mark.parametrize('command', ['integrate(e^(-x^2),x,0,1)', 'integrate(sqrt(x^2+1),x,0,1)'])
def test_the_primitive_search_runs_before_the_definite_family_loads(monkeypatch, command):
    R.drop(('def',))
    original = R.need('int').g_int
    resident = []
    def watched(f, x, depth=0):
        resident.append('def' in R.LOADED)
        return original(f, x, depth)
    monkeypatch.setattr(R.MODS['int'], 'g_int', watched)
    R.go(('eval', command))
    assert resident and not any(resident)


def test_quadrature_keeps_no_table_of_samples():
    import tracemalloc
    module = R.MODS['defb']
    f, x = nd('exp(x^2)'), K.sym('x')
    tracemalloc.start()
    result = drive(module.g_quad(f, x, K.ZERO, K.ONE))
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert float(K.N[result][1]) == pytest.approx(1.4626517459071816, abs=1e-9)
    assert peak < 6000, peak


def excludes(source, lo, hi):
    return drive(R.MODS['defd'].g_clear(nd(source), K.sym('x'), lo, hi))


@pytest.mark.parametrize('source, lo, hi', [
    ('x^2+1', -5, 5), ('x^2-1', 2, 3), ('x^2-1', -.5, .5), ('2+cos(x)', 0, 100),
    ('3+sin(2*x)', -9, 9), ('e^x+1', -3, 3), ('e^x-2', 1, 2), ('x+sqrt(x^2+1)', -1, 1),
    ('x^3+1', 0, 1), ('x^4+x^2+1', -2, 2), ('x^2-2*x+2', 0, 2), ('abs(x)+1', -1, 1),
    ('ln(x)+3', 1, 2), ('atan(x)+2', -9, 9), ('2^x+1', -1, 1), ('sqrt(x)+1', 0, 4),
])
def test_exclusion_proves_there_is_no_zero(source, lo, hi):
    assert excludes(source, lo, hi)


@pytest.mark.parametrize('source, lo, hi', [
    ('x', -1, 1), ('x^2-1', 0, 2), ('x^2-2*x+1', 0, 2), ('(x-1/3)^2', 0, 1), ('x^3-x-1', 1, 2),
    ('cos(x)', 0, 2), ('sin(x)', 3, 4), ('e^x-2', 0, 1), ('ln(x)', 1/2, 2), ('abs(x-1/2)', 0, 1),
    ('x^2-1', 1, 2), ('x^2-1', 0, 1),                   # a zero exactly at an end counts
    ('10000000000*x-10000000000*x^2-2500000000', 0, 1),     # a double root behind cancellation
])
def test_exclusion_never_claims_a_zero_away(source, lo, hi):
    assert not excludes(source, lo, hi)


@pytest.mark.parametrize('source', ['floor(x)+1', 'tan(x)+9', 'x!+1', 'f(x)+1', 'i*x+1', 'y+x'])
def test_exclusion_gives_up_on_what_it_cannot_bound(source):
    assert not excludes(source, 1, 2)


def test_exclusion_is_sound_on_random_polynomials():
    import random
    rng = random.Random(84)
    x = K.sym('x')
    for _ in range(400):
        r = [rng.randint(-40, 40) / 8 for _ in range(rng.randint(1, 4))]
        spread = S.Poly(S.prod([S.Symbol('x') - S.Rational(v) for v in r]), S.Symbol('x'))
        lo = rng.randint(-48, 40) / 8
        hi = lo + rng.randint(1, 48) / 8
        source = str(spread.as_expr()).replace('**', '^')
        C.fresh()
        R.need('def')
        if excludes(source, lo, hi):
            assert not [v for v in r if lo <= v <= hi], (source, lo, hi)


# -- no elementary primitive, a closed form on an infinite interval (integ2c.whole) ----------

@pytest.mark.parametrize('source,expected', [
    ('integrate(sin(x)/x,x,0,oo)', 'pi/2'),
    ('integrate(sin(x)/x,x,-oo,oo)', 'pi'),
    ('integrate(sin(x)/x,x,oo,0)', '-pi/2'),
    ('integrate(sin(-3*x)/(2*x),x,0,oo)', '-pi/4'),
    ('integrate(a*sin(x)/x,x,0,oo)', 'pi*a/2'),
    ('integrate(sin(x)^2/x^2,x,0,oo)', 'pi/2'),
    ('integrate((sin(-2*x)/x)^2,x,0,oo)', 'pi'),
    ('integrate(sin(x)/x+1/(1+x^2),x,-oo,oo)', '2*pi'),
    ('integrate(e^(-x^2),x,-oo,oo)', 'sqrt(pi)'),
    ('integrate(e^(-x^2),x,0,oo)', 'sqrt(pi)/2'),
    ('integrate(e^(-x^2),x,-oo,0)', 'sqrt(pi)/2'),
    ('integrate(e^(-pi*x^2),x,-oo,oo)', '1'),
    ('integrate(e^(-x^2/2)/sqrt(2*pi),x,-oo,oo)', '1'),
    ('integrate(e^(-2*x^2+3*x+1),x,-oo,oo)', 'sqrt(2)*sqrt(pi)*e^(17/8)/2'),
    ('integrate(e^(-(x-1)^2),x,1,oo)', 'sqrt(pi)/2'),
    ('integrate(x^2*e^(-x^2),x,0,oo)', 'sqrt(pi)/4'),
    ('integrate(x^3*e^(-x^2),x,0,oo)', '1/2'),
    ('integrate(x^4*e^(-x^2/2),x,0,oo)', '3*sqrt(2)*sqrt(pi)/2'),
    ('integrate((x^2+x)*e^(-x^2),x,0,oo)', '(sqrt(pi)+2)/4'),
    ('integrate(x*e^(-(x-1)^2),x,-oo,oo)', 'sqrt(pi)'),
    ('integrate(e^(-x^2+b*x),x,-oo,oo)', 'sqrt(pi)*e^(b^2/4)'),
])
@pytest.mark.strict_depth
def test_infinite_closed_forms(source, expected):
    record = R.go(('eval', source))
    assert record[0] == 'ans' and not record[3] & R.F_APPROX, (source, record)
    C.equivalent(record[1], expected)


@pytest.mark.parametrize('w,p', [(1, 1), (-2, 1), (3, 2), (-1, 3), (2, 4), (1, 5), (-1, 8)])
def test_sine_powers_over_powers(w, p):
    # by parts p-1 times: the (p-1)-th derivative of sin(w*x)^p over (p-1)!*x, a sum of
    # c*e^(i*k*x)/x; with the pair of -k each gives i*c*sign(k)*pi/2
    z = S.Symbol('z')
    g = S.expand(((z ** w - z ** -w) / (2 * S.I)) ** p)
    for j in range(p - 1):
        g = S.expand(S.I * z * S.diff(g, z) / (j + 1))
    want = 0
    for t in S.Add.make_args(g):
        c, k = t.as_coeff_exponent(z)
        want += S.I * c * S.sign(k) * S.pi / 2
    got = C.answer('integrate(sin(%d*x)^%d/x^%d,x,0,oo)' % (w, p, p))
    assert S.simplify(C.sx(got) - want) == 0


@pytest.mark.parametrize('n', range(9))
def test_gaussian_moments_against_sympy(n):
    x = S.Symbol('x', real=True)
    f = x ** n * S.exp(-3 * x ** 2 + 2 * x)
    for source, lo, hi in (('-oo,oo', -S.oo, S.oo), ('1/3,oo', S.Rational(1, 3), S.oo),
                           ('-oo,1/3', -S.oo, S.Rational(1, 3))):
        got = C.answer('integrate(x^%d*e^(-3*x^2+2*x),x,%s)' % (n, source))
        g = S.expand(f.subs(x, x + S.Rational(1, 3)) * S.exp(3 * x ** 2 - S.Rational(1, 3)))
        want = S.integrate(S.expand(g) * S.exp(-3 * x ** 2), (
            x, lo - S.Rational(1, 3), hi - S.Rational(1, 3))) * S.exp(S.Rational(1, 3))
        assert abs(S.N(C.sx(got) - want, 20)) < 1e-12 and '.' not in got, (source, got)


@pytest.mark.parametrize('source', [
    'integrate(sin(a*x)/x,x,0,oo)', 'integrate(e^(-a*x^2),x,-oo,oo)',
    'integrate(e^(-a^2*x^2),x,-oo,oo)', 'integrate(a^(-x^2),x,-oo,oo)',
    'integrate(sin(x)^2/x,x,0,oo)',     # divergent, but continuous at 0
])
def test_no_closed_form_for_an_unknown_sign(source):
    assert C.answer(source).startswith('integrate(')


def test_infinite_closed_forms_keep_divergence():
    for source in ('integrate(sin(x)/x+x,x,0,oo)', 'integrate(sin(x)/x+1/x,x,0,oo)',
                   'integrate(e^(x^2),x,0,oo)', 'integrate(sin(x)/x^2,x,0,oo)'):
        assert R.go(('eval', source))[1].startswith('Diverges'), source
    record = R.go(('eval', 'integrate(e^(-(x-1)^2),x,0,oo)'))       # needs erf
    assert record[3] & R.F_APPROX and abs(float(record[1]) - 1.633051058265) < 1e-9


def test_a_numeric_zero_limit_is_no_divergence():
    record = R.go(('eval', 'integrate(x^2*e^(-x^2)+1/(x^2+1),x,1,oo)'))     # limit 0.0
    want = math.exp(-1) / 2 + math.sqrt(math.pi) * math.erfc(1) / 4 + math.pi / 4
    assert record[0] == 'ans' and abs(float(record[1]) - want) < 1e-8
    assert C.answer('integrate(x^10*e^(-x^2)+e^(-x^2),x,0,oo)').startswith('integrate(')
    assert R.go(('eval', 'integrate(2+sin(x)/x,x,1,oo)'))[1].startswith('Diverges')


def test_a_removable_singularity_with_an_irrational_limit():
    assert C.answer('integrate(sin(sqrt(2)*x)/x,x,-1,oo)').startswith('integrate(')
