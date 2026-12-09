"""The everyday functions (src/number.py, docs/notes/EVERYDAY.md): gcd lcm mod nCr nPr min max
round re im conj arg, inside expressions, against math, cmath and SymPy."""
import cmath
import math
import random
from fractions import Fraction

import pytest
import sympy as sp

import node as K
import parse as P
import run as R


@pytest.fixture(autouse=True)
def session(monkeypatch):
    monkeypatch.setattr(P, 'SESS', R)
    for t in (R.VARS, R.FUNCS):
        t.clear()
    del R.HIST[:]
    R.SET['deg'] = 0
    yield
    R.SET['deg'] = 0
    for t in (R.VARS, R.FUNCS):
        t.clear()
    del R.HIST[:]
    assert K.NN == K.BASE and R.NEEDED == [] and R.PINNED == [] and not R.LIVE


def ans(s):
    r = R.go(('eval', s))
    assert r[0] == 'ans', (s, r)
    return r[1]


def msg(s):
    r = R.go(('eval', s))
    assert r[0] == 'msg', (s, r)
    return r[1]


@pytest.mark.parametrize('s, want', [
    ('2*gcd(12,18)+1', '13'), ('gcd(-12,18,30)', '6'), ('gcd([12,18,30])', '6'),
    ('gcd(0,0)', '0'), ('gcd(0,-7)', '7'), ('lcm(4,6,10)', '60'), ('lcm(-4,6)', '12'),
    ('lcm(0,3)', '0'), ('lcm(0,0)', '0'), ('2gcd(4,6)', '4'), ('x*gcd(4,6)', '2*x'),
    ('gcd(sum(k,k,1,4),4)', '2'), ('gcd(6,4)^2', '4'), ('sqrt(lcm(4,9))', '6'),
    # mod has the sign of its second argument, as mod() of the TI-Nspire
    ('mod(17,5)', '2'), ('mod(-17,5)', '3'), ('mod(17,-5)', '-3'), ('mod(-17,-5)', '-2'),
    ('mod(7/2,1)', '1/2'), ('mod(pi,1)', 'pi-3'), ('mod(5.5,2)', '1.5'), ('mod(6,3)', '0'),
    ('mod(x,3)', 'x-3*floor(x/3)'), ('sum(mod(k,3),k,1,7)', '7'), ('limit(mod(x,3),x,4)', '1'),
    ('nCr(5,2)/2', '5'), ('nCr(5,7)', '0'), ('nCr(0,0)', '1'), ('ncr(52,5)', '2598960'),
    ('nPr(10,3)', '720'), ('npr(3,4)', '0'), ('nPr(5,5)', '120'), ('nCr(n,2)', 'n*(n-1)/2'),
    ('nCr(n,0)', '1'), ('nCr(n,k)', 'n!/(k!*(n-k)!)'), ('nPr(n,k)', 'n!/(n-k)!'),
    ('sum(nCr(5,k),k,0,5)', '32'), ('sum(nCr(n,2),n,0,4)', '10'),
    ('min(3,1,2)', '1'), ('max(3,1,2)', '3'), ('max([3,7/2])', '7/2'),
    ('max(sqrt(2),3/2)', '3/2'), ('max(pi,22/7)', '22/7'), ('min(pi,355/113)', 'pi'),
    ('max(oo,3)', 'oo'), ('min(-oo,3)', '-oo'), ('max(-oo,3)', '3'), ('min(x,x+1)', 'x'),
    ('max(x,x)', 'x'), ('sum(min(k,3),k,1,5)', '12'), ('min(2,0.5)', '0.5'),
    # round: halves away from zero; a result with decimals is a decimal, as if typed
    ('round(pi,2)', '3.14'), ('round(2/3,4)', '0.6667'), ('round(-5/2)', '-3'),
    ('round(5/2)', '3'), ('round(1.005,2)', '1.01'), ('round(-2/3,1)', '-0.7'),
    ('round(1250,-2)', '1300'), ('round(pi,9)', '3.141592654'), ('round(0)', '0'),
    ('2*round(pi,2)*x', '6.28*x'), ('round(x,2)', 'sign(x)*floor(100*abs(x)+1/2)/100'),
    ('re(3+4*i)', '3'), ('im(3+4i)', '4'), ('conj(3+4*i)', '3-4*i'), ('real(2-i)', '2'),
    ('imag(2-i)', '-1'), ('conj(1/(1+i))', '1/2+i/2'), ('re(5)', '5'), ('im(pi)', '0'),
    ('arg(1+i)', 'pi/4'), ('angle(-1-i)', '-3*pi/4'), ('arg(-1)', 'pi'), ('arg(7)', '0'),
    ('arg(-2i)', '-pi/2'), ('arg(-3+4i)', 'pi-atan(4/3)'),
    # a symbol is real (DESIGN 8.3)
    ('re(x+i*y)', 'x'), ('im((x+i*y)^2)', '2*x*y'), ('re(e^(i*t))', 'cos(t)'),
    ('conj(x)', 'x'), ('im(x^3)', '0'), ('solve(re(x+2*i)=5,x)', 'x=5'),
    ('re(ln(-2))', 'ln(2)'), ('im(sqrt(-3))', 'sqrt(3)'), ('re((-8)^(1/3))', '-2')])
def test_answers(s, want):
    assert ans(s) == want


@pytest.mark.parametrize('s, want', [
    ('gcd(12)', P.M_ARGS), ('gcd([])', P.M_ARGS), ('mod(1,2,3)', P.M_ARGS), ('re(1,2)', P.M_ARGS),
    ('round(1,2,3)', P.M_ARGS), ('nCr(5)', P.M_ARGS), ('gcd(1/2,3)', 'gcd needs integers'),
    ('gcd(x,6)', 'gcd needs integers'), ('sum(gcd(k,6),k,1,6)', 'gcd needs integers'),
    ('lcm(i,2)', 'lcm needs integers'), ('mod(5,0)', 'Undefined'), ('mod(i,3)', 'mod needs real numbers'),
    ('mod(oo,3)', 'mod needs real numbers'), ('nCr(-1,2)', 'nCr needs integers >= 0'),
    ('nCr(5/2,2)', 'nCr needs integers >= 0'), ('nPr(n,-1)', 'nPr needs integers >= 0'),
    ('nCr(100000,50000)', K.M_BIG), ('min(i,2)', 'min needs real numbers'),
    ('min(x+i,2)', 'min needs real numbers'), ('max(x=1,2)', 'max needs real numbers'),
    ('round(1+i,2)', 'round needs real numbers'), ('round(pi,x)', 'round: places from -9 to 9'),
    ('round(pi,10)', 'round: places from -9 to 9'), ('arg(0)', 'Undefined'),
    ('arg(x)', 'arg needs a known sign'), ('re(sqrt(x))', 're needs the form a+b*i'),
    ('im(ln(x))', 'im needs the form a+b*i'), ('re([1,2])', 're needs the form a+b*i'),
    ('conj(f(x))', 'conj needs the form a+b*i')])
def test_refusals(s, want):
    assert msg(s) == want


def test_the_names_are_functions_only_before_a_parenthesis():
    assert ans('3re^(2x)') == '3*r*e^(2*x)'
    assert ans('x*arg') == 'a*g*r*x' and ans('im') == 'i*m'
    for v in ('gcd', 'mod', 're', 'round'):
        assert not R.okname(v)
    assert msg('5=>re') == R.M_BADNAME
    assert msg('f(n)=gcd(n,12)') == 'f(n) defined' and ans('f(18)+1') == '7'
    for w in P.EV.split():
        assert P.classify(w.split(':')[0]) == P.C_FN
    assert P.classify('gcd:a') == P.C_UNK


def test_degree_mode():
    R.SET['deg'] = 1
    assert ans('arg(1+i)') == '45' and ans('arg(-1)') == '180'
    assert ans('re(e^(i*pi/3))') == '1/2'           # e^z has no angle mode


def test_integers_against_math():
    rnd = random.Random(7)
    for k in range(60):
        a, b = rnd.randint(-900, 900), rnd.randint(-900, 900)
        g = math.gcd(a, b)
        assert ans('gcd(%d,%d)' % (a, b)) == str(g)
        assert ans('lcm(%d,%d)' % (a, b)) == str(abs(a * b) // g if g else 0)
        if b:
            assert ans('mod(%d,%d)' % (a, b)) == str(a % b)
            q = Fraction(a, 7) % Fraction(b, 5)
            assert ans('mod(%d/7,%d/5)' % (a, b)) == str(q)
        n, r = rnd.randint(0, 60), rnd.randint(0, 60)
        assert ans('nCr(%d,%d)' % (n, r)) == str(math.comb(n, r))
        assert ans('nPr(%d,%d)' % (n, r)) == str(math.perm(n, r))


def test_round_against_exact_decimals():
    rnd = random.Random(11)
    for k in range(60):
        p, q, d = rnd.randint(-9999, 9999), rnd.randint(1, 99), rnd.randint(-2, 5)
        x = Fraction(p, q) * Fraction(10) ** d
        n = (abs(x) + Fraction(1, 2)).__floor__() * (1 if x >= 0 else -1)
        want = Fraction(n) / Fraction(10) ** d
        assert Fraction(ans('round(%d/%d,%d)' % (p, q, d))) == want


CPX = ['1+2i', '-3+i', '-1-5i', '2-7i', '(1+i)/(2-3i)', '(2-i)^5', '(1+2i)^-3', 'sqrt(1+2i)',
       'sqrt(-1-2i)', '(1-i)^(1/3)', 'e^(1+2i)', '2^(1-i)', '(-3)^i', '(1+i)^(2-i)', 'ln(-2+i)',
       'ln(ln(1/2))', 'sqrt(1-sqrt(2))', '(2-sqrt(5))^(3/4)', 'asin(1/3)+i*pi', 'i*sqrt(2)+pi^i',
       'sqrt(2)*i-sqrt(3)', 'e^(i*pi/5)/(1+i*sqrt(3))', '1/(pi-i*e)']


@pytest.mark.parametrize('s', CPX)
def test_complex_constants_against_sympy(s):
    t = s.replace('pi', 'P').replace('asin', 'S').replace('sqrt', 'Q')
    t = t.replace('2i', '2*i').replace('3i', '3*i').replace('5i', '5*i').replace('7i', '7*i')
    z = complex(sp.N(sp.sympify(t.replace('^', '**'), locals={
        'P': sp.pi, 'S': sp.asin, 'Q': sp.sqrt, 'i': sp.I, 'e': sp.E, 'ln': sp.log}), 20))
    for f, want in (('re', z.real), ('im', z.imag), ('arg', cmath.phase(z)),
                    ('re(conj', z.real), ('im(conj', -z.imag)):
        r = R.go(('eval', 'approx(%s(%s))%s' % (f, s, ')' if '(' in f else '')))
        assert r[0] == 'ans' and abs(float(r[1]) - want) < 1e-9 * (1 + abs(want)), (f, s, r, want)


@pytest.mark.parametrize('s, fn', [
    ('max(x,2)', lambda x: max(x, 2)), ('min(x,2,x^2)', lambda x: min(x, 2, x * x)),
    ('mod(x,3/2)', lambda x: x % 1.5), ('round(x,1)', lambda x: math.copysign(
        math.floor(abs(x) * 10 + 0.5) / 10, x)), ('nCr(x,3)', lambda x: x * (x - 1) * (x - 2) / 6),
    ('re((x+i)^3)', lambda x: ((x + 1j) ** 3).real), ('im(1/(x+2i))', lambda x: (1 / (x + 2j)).imag),
    ('im(e^((1+i)*x))', lambda x: cmath.exp((1 + 1j) * x).imag)])
def test_symbolic_answers_at_real_points(s, fn):
    text = ans(s)
    for x in (Fraction(-37, 10), Fraction(-3, 5), Fraction(1, 3), Fraction(19, 10), Fraction(43, 7)):
        r = R.go(('eval', 'approx(' + text.replace('x', '(%d/%d)' % (x.numerator, x.denominator)) + ')'))
        assert r[0] == 'ans' and abs(float(r[1]) - fn(float(x))) < 1e-9, (s, x, r)


def test_close_numbers_are_not_guessed():
    # equal numbers in two forms: the sign of their difference is not known, the formula is exact
    r = R.go(('eval', 'max(sqrt(2)+sqrt(3),sqrt(5+2*sqrt(6)))'))
    assert r[0] == 'ans' and 'abs(' in r[1] and r[2] == '3.14626437'
    assert ans('max(10^20+1,10^20)') == str(10 ** 20 + 1)


@pytest.mark.parametrize('s', [
    'mod(10^20*pi,1)', 'approx(mod(10^17*pi,1))',       # the decimal was 0
    'mod((1+sqrt(2))^2-2*sqrt(2),3)',                   # 0; the decimal was 3
    'round((1+sqrt(2))^2-2*sqrt(2)-1/2)',               # 3; the decimal was 2
    'mod(5,sin(1)^2+cos(1)^2-1)',                       # a divisor that is 0
    'round(e^1000,2)'])
def test_no_wrong_decimal_at_a_jump(s):
    assert msg(s).endswith(': not enough digits to decide')


def test_round_with_many_digits():
    assert ans('round(12*e,9)') == '32.619381942' and ans('round(100*pi,9)') == '314.159265359'
    r = R.go(('eval', 'round(10^20*pi,2)'))         # the jump is far below the digits shown
    assert r[0] == 'ans' and r[2] == '3.141592654E20'


def test_parts_of_a_pure_imaginary_decimal():
    assert ans('arg(approx(pi)*i)') == 'pi/2'
    assert msg('arg(approx(0))') == 'Undefined'
    assert ans('max(approx(0),-1)') in ('0', '0.0')


def test_catalog_rows_and_argument_help():
    import draw as D
    import ui as U
    by = dict((row[1], row) for row in R.need('cat').CAT)
    seen = set()
    for w in P.EV.split():
        name, case = w.split(':')
        if case in seen:
            continue
        seen.add(case)                              # the first word of a case is the menu's
        row = by[name + '(']
        assert len(row) == 5 and row[3].startswith(name + '(') and ans(row[3]), row
        hint = U.arghelp(name, 0, 1)
        assert ';' + name + ':' in D.ARGS and hint.endswith(' (required)') and 'Argument' not in hint
    assert len(seen) == 12 and U.arghelp('round', 1, 2) == 'Decimals (empty: 0)'
    assert U.arghelp('gcd', 2, 3) == 'Integer (optional)'
    assert U.arghelp('nCr', 0, 2) == 'Number of items n (required)'
    assert U.arghelp('nPr', 1, 2) == 'Number chosen k (required)'
    assert U.arghelp('max', 1, 2) == 'Real number (required)'
    assert U.arghelp('arg', 0, 1) == 'Number, e.g. 3+4i (required)'
    assert U.tidy('round(x,)') == 'round(x)'


def test_mod_keeps_the_digits_it_shows():
    # 10^12-318309886183*pi is exact, but its decimal would be 2.484008789 for 2.483967894
    assert msg('mod(10^12,pi)') == msg('mod(10^13,e)') == 'mod: not enough digits to decide'
    assert ans('mod(10^5,pi)') == '100000-31830*pi'
    assert ans('mod(10^12,7)') == str(10 ** 12 % 7)
