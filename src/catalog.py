#@L 7
# Catalog rows: the command's name as the TI-Nspire CX II CAS menus show it (QPL Q3; the argument
# help lives in the hint row, ui.arghelp), the insertion prefix (engine syntax, unchanged), an
# explanation, a runnable example and the categories.
CAT = (
    ('Simplify', 'simplify(', 'Rewrite in a simpler form.', 'simplify(sin(x)^2+cos(x)^2)', 'A'),
    ('Expand', 'expand(', 'Multiply out products and positive powers.', 'expand((x+1)^3)', 'A'),
    ('Factor', 'factor(', 'Factor a polynomial or an integer.', 'factor(x^4-1)', 'A'),
    ('Solve', 'solve(', 'Real solutions of an equation, inequality or system.', 'solve(x^2-5*x+6=0,x)', 'A'),
    ('Common Denominator', 'together(', 'Combine fractions and cancel common factors.', 'together(1/x+1/(x+1))', 'A'),
    ('Partial Fractions', 'partfrac(', 'Split a rational function into partial fractions.', 'partfrac(1/(x^2-1),x)', 'A'),
    ('Derivative', 'diff(', 'Comma after f adds a variable: diff(f,x,y) is a mixed partial; diff(eq,x,y) is dy/dx.', 'diff(x^3,x,2)', 'C'),
    ('Integral', 'integrate(', 'Antiderivative, or the integral from a to b.', 'integrate(x*sin(x),x)', 'C'),
    ('Limit', 'limit(', 'The limit at a point; + or - takes one side.', 'limit(sin(x)/x,x,0)', 'C'),
    ('Taylor Polynomial', 'taylor(', 'Polynomial at a point; order 5 if empty.', 'taylor(sin(x),x=0,7)', 'CS'),
    ('Sum', 'sum(', 'Sum over an index; oo gives an infinite sum.', 'sum(k^2,k,1,n)', 'S'),
    ('Riemann Sum', 'riemann(', 'Approximate area: left, right, mid or trap.', 'riemann(x^2,x,0,1,4,mid)', 'CS'),
    ('Differential Equation Solver', 'desolve(', 'Solve dy/dt=... ; conditions such as y(0)=5 are optional.', "desolve([dy/dt=-2*y,y(0)=5],y)", 'D'),
    ('Polar Area', 'polararea(', 'Area swept by r(t) between two angles.', 'polararea(2*cos(t),t,0,pi)', 'C'),
    ('Parametric Area', 'paramarea(', "Signed area: the integral of y(t)*x'(t).", 'paramarea(t-sin(t),1-cos(t),t,0,2*pi)', 'C'),
    ('Arc Length', 'arclen(', 'Arc length of a graph or parametric curve.', 'arclen(x^(3/2),x,0,4)', 'C'),
    ('Convert to Decimal', 'approx(', 'Decimal value of an expression.', 'approx(sqrt(2))', 'N'),
    ('Delete Variable', 'purge(', 'Delete stored variables or functions.', 'purge(x)', 'F'),
    ('sin', 'sin(', 'Sine; uses the current angle mode.', 'sin(pi/6)', 'T'),
    ('cos', 'cos(', 'Cosine; uses the current angle mode.', 'cos(pi/3)', 'T'),
    ('tan', 'tan(', 'Tangent; uses the current angle mode.', 'tan(pi/4)', 'T'),
    ('sec', 'sec(', 'Secant, the reciprocal of cosine.', 'sec(pi/3)', 'T'),
    ('csc', 'csc(', 'Cosecant, the reciprocal of sine.', 'csc(pi/6)', 'T'),
    ('cot', 'cot(', 'Cotangent, the reciprocal of tangent.', 'cot(pi/4)', 'T'),
    ('sin^-1', 'asin(', 'Inverse sine; result uses the angle mode.', 'asin(1/2)', 'T'),
    ('cos^-1', 'acos(', 'Inverse cosine; result uses the angle mode.', 'acos(1/2)', 'T'),
    ('tan^-1', 'atan(', 'Inverse tangent; result uses the angle mode.', 'atan(1)', 'T'),
    ('sec^-1', 'asec(', 'Inverse secant.', 'asec(2)', 'T'),
    ('csc^-1', 'acsc(', 'Inverse cosecant.', 'acsc(2)', 'T'),
    ('cot^-1', 'acot(', 'Inverse cotangent.', 'acot(1)', 'T'),
    ('sinh', 'sinh(', 'Hyperbolic sine; independent of angle mode.', 'sinh(0)', 'T'),
    ('cosh', 'cosh(', 'Hyperbolic cosine; independent of angle mode.', 'cosh(0)', 'T'),
    ('tanh', 'tanh(', 'Hyperbolic tangent; independent of angle mode.', 'tanh(0)', 'T'),
    ('sinh^-1', 'asinh(', 'Inverse hyperbolic sine.', 'asinh(1)', 'T'),
    ('cosh^-1', 'acosh(', 'Inverse hyperbolic cosine.', 'acosh(2)', 'T'),
    ('tanh^-1', 'atanh(', 'Inverse hyperbolic tangent.', 'atanh(1/2)', 'T'),
    ('ln', 'ln(', 'Natural logarithm, base e.', 'ln(e^2)', 'N'),
    ('Logarithm', 'log(', 'Logarithm, base 10 unless b is supplied.', 'log(100)', 'N'),
    ('e^x', 'exp(', 'Exponential e raised to x.', 'exp(0)', 'N'),
    ('Square Root', 'sqrt(', 'Principal square root.', 'sqrt(72)', 'N'),
    ('Nth Root', 'surd(', 'Real n-th root for odd n.', 'surd(-8,3)', 'N'),
    ('Absolute Value', 'abs(', 'Absolute value, or complex magnitude.', 'abs(3+4*i)', 'N'),
    ('Sign', 'sign(', '-1, 0 or 1, by the sign.', 'sign(-3)', 'N'),
    ('Floor', 'floor(', 'Greatest integer less than or equal to x.', 'floor(7/3)', 'N'),
    ('Ceiling', 'ceil(', 'Least integer greater than or equal to x.', 'ceil(7/3)', 'N'),
    ('pi', 'pi', 'Circle constant, kept exact.', 'pi', 'N'),
    ('e', 'e', 'Natural exponential constant, kept exact.', 'e', 'N'),
    ('i', 'i', 'Imaginary unit; i squared equals -1.', 'i^2', 'N'),
    ('oo (infinity)', 'oo', 'Infinity, for bounds and limits.', 'limit(1/x,x,oo)', 'N'),
)
# The commands and functions added since 1.2 as one text cut into rows of five: a string constant
# of up to 10 characters, such as 'quo(', is an interned name for the whole session
# (docs/notes/STEPS.md, "The name pool"), and the pieces of a split are not.
CAT += tuple(zip(*[iter((
    'Gradient;grad(;The vector of partial derivatives.;grad(x^2*y+sin(z),[x,y,z]);CV;'
    'Dot Product;dot(;The sum of the products of the entries.;dot([1,2,3],[4,5,6]);CV;'
    'Cross Product;cross(;Vector at right angles to two 3D vectors.;cross([1,2,3],[4,5,6]);CV;'
    'Norm (length);norm(;The length of a vector.;norm([3,4]);CV;'
    'Divergence;div(;Divergence of a vector field.;div([x^2,x*y,z],[x,y,z]);CV;'
    'Curl;curl(;Curl of a 3D vector field.;curl([-y,x,0],[x,y,z]);CV;'
    'Complete the Square;csquare(;Write a quadratic as a*(x+h)^2+k.;csquare(x^2+6*x+5,x);A;'
    'Quotient of Polynomials;quo(;Quotient of a polynomial division.;quo(x^3-1,x-2,x);A;'
    'Remainder of Polynomials;rem(;Remainder of a polynomial division.;rem(x^3-1,x-2,x);A;'
    'Analyze a Function;analyze(;Zeros, maxima, minima, where f rises and falls, and inflection points.;analyze(x^3-3*x,x);C;'
    'Area Between Curves;area(;Area between f(x) and g(x) from a to b.;area(x,x^2,x,0,1);C;'
    'Volume of Revolution;volume(;f(x) turned about the x axis. A second curve makes a hole.;volume(sqrt(x),x,0,4);C;'
    'Series Convergence;converge(;Tests a series, or finds the interval of a power series.;converge((-1)^k/k,k);S;'
    "Euler's Method;euler(;y after n steps of dy/dx=f(x,y), with the table.;euler(x+y,0,1,1/2,4);D;"
    'Tangent Line;tangent(;The tangent line y=m*x+c at x=a.;tangent(x^2,x,1);C;'
    'Greatest Common Divisor;gcd(;Largest integer that divides them all.;gcd(12,18);N;'
    'Least Common Multiple;lcm(;Smallest integer they all divide.;lcm(4,6,10);N;'
    'Remainder;mod(;Remainder of x/y, with the sign of y.;mod(17,5);N;'
    'Combinations;nCr(;Ways to choose k of n, order ignored.;nCr(5,2);N;'
    'Permutations;nPr(;Ways to arrange k of n in order.;nPr(5,2);N;'
    'Minimum;min(;The smallest of real numbers.;min(pi,22/7);N;'
    'Maximum;max(;The largest of real numbers.;max(pi,22/7);N;'
    'Round;round(;Round to d decimals (empty: 0).;round(pi,2);N;'
    'Real Part;re(;Real part (variables are real).;re(3+4*i);N;'
    'Imaginary Part;im(;Imaginary part (variables are real).;im(3+4*i);N;'
    'Complex Conjugate;conj(;Changes the sign of the imaginary part.;conj(3+4*i);N;'
    'Polar Angle;arg(;Angle of a complex number, in the angle mode.;arg(1+i);N').split(';'))] * 5))
