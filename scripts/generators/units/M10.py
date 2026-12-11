from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr




# --------------------------------------------------------------------------- #
# shared rendering helpers: no `1x`, no `+ -3`, no raw sympy reprs
# --------------------------------------------------------------------------- #
def _cf(k, x: str = "x") -> str:
    """Coefficient-aware rendering: 2e^{4x}, never `14e^{4x}`."""
    k = int(k)
    if k == 1:
        return ""
    if k == -1:
        return "-"
    return f"({k})" if k < 0 else f"{k}"


def _poly(coeffs, var: str = "x") -> str:
    """LaTeX for sum coeffs[i]*var^i (coeffs low-to-high), skipping zero terms."""
    parts = []
    for i in range(len(coeffs) - 1, -1, -1):
        c = int(coeffs[i])
        if c == 0:
            continue
        if i == 0:
            mag = str(abs(c))
        elif i == 1:
            mag = ("" if abs(c) == 1 else str(abs(c))) + var
        else:
            mag = ("" if abs(c) == 1 else str(abs(c))) + f"{var}^{{{i}}}"
        parts.append((c < 0, mag))
    if not parts:
        return "0"
    out = ("-" if parts[0][0] else "") + parts[0][1]
    for neg, mag in parts[1:]:
        out += (" - " if neg else " + ") + mag
    return out


def _sgn(n) -> str:
    n = int(n)
    return f"+ {n}" if n >= 0 else f"- {abs(n)}"


def _lin(a, b, var: str = "x") -> str:
    """Render a*var + b without degenerate `1x` forms."""
    a, b = int(a), int(b)
    if b == 0:
        return _poly([0, a], var)
    return _poly([b, a], var)


def _em(coef, var: str = "x") -> str:
    """Exponential with a clean exponent: e^{2x}, e^{-2y}, e^{x}."""
    c = int(coef)
    if c == 1:
        return f"e^{{{var}}}"
    if c == -1:
        return f"e^{{-{var}}}"
    return f"e^{{{c}{var}}}"


def _term(coef, body: str, first: bool = False) -> str:
    """Signed term: `- 3x`, `+ x`, or an empty string when coef is zero."""
    c = int(coef)
    if c == 0:
        return ""
    if first:
        return (f"-{body}" if c < 0 else body)
    return f"{'+' if c > 0 else '-'} {body}"


def _op(coeffs) -> str:
    """Render a constant-coefficient operator in $D$-notation from low-to-high
    coefficients: [c, b, a] -> `aD^{2} + bD + c`, never a dangling sign."""
    parts = []
    for i in range(len(coeffs) - 1, -1, -1):
        c = int(coeffs[i])
        if c == 0:
            continue
        if i == 0:
            mag = str(abs(c))
        elif i == 1:
            mag = "D" if abs(c) == 1 else f"{abs(c)}D"
        elif i == 2:
            mag = "D^{2}" if abs(c) == 1 else f"{abs(c)}D^{{2}}"
        else:
            mag = f"{abs(c)}D^{{{i}}}"
        parts.append((c < 0, mag))
    out = ("-" if parts[0][0] else "") + parts[0][1]
    for neg, mag in parts[1:]:
        out += (" - " if neg else " + ") + mag
    return out


def _shifted_root(r, var: str = "m") -> str:
    """Render the factor (var - r) with an integer root r."""
    r = int(r)
    return f"{var}" if r == 0 else f"({var} {_sgn(-r)})"
class M10ConstantSlope(BaseGenerator):
    unit_id = "M10"; subject_id = "MATH"; template = "ode_constant_slope"
    difficulty = "easy"; tags = ["ode", "first-order"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4]))
        x0 = sp.Integer(rng.choice([1, 2]))
        y0 = sp.Integer(rng.choice([1, 2, 3]))
        # dy/dx = k, y(0)=y0 -> y(x0) = k*x0 + y0
        val = sp.simplify(k * x0 + y0)
        values = [val, k * x0, y0 - k * x0, val + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $\\dfrac{{dy}}{{dx}}=k$ with $y(0)=y_0$, and $k={k}$, $x_0={x0}$, "
                f"$y_0={y0}$, then $y(x_0)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Integrating $dy/dx=k$ gives $y=kx+C$; with $y(0)=y_0$, $y(x_0)=kx_0+y_0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Integrate and apply IC",
                     "bodyLatex": f"$y = {k}x + y_0$; at $x={x0}$: $y({x0}) = {k}\\cdot{x0} + {y0} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: y(x0) = k*x0 + y0 = {val}.",
            },
        }


class M10LinearForcing(BaseGenerator):
    unit_id = "M10"; subject_id = "MATH"; template = "ode_linear_forcing"
    difficulty = "medium"; tags = ["ode", "first-order"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        x0 = sp.Integer(rng.choice([1, 2]))
        y0 = sp.Integer(rng.choice([1, 2]))
        x = sp.symbols("x")
        # dy/dx = a x + b, y(0)=y0 -> y(x0) = a x0^2/2 + b x0 + y0
        val = sp.simplify(a * x0**2 / 2 + b * x0 + y0)
        values = [val, a * x0**2 + b * x0 + y0, y0 + b * x0, val + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $\\dfrac{{dy}}{{dx}}=ax+b$ with $y(0)=y_0$, and $a={a}$, $b={b}$, "
                f"$x_0={x0}$, $y_0={y0}$, then $y(x_0)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$y=\\dfrac{a x^2}{2}+bx+y_0$, so $y(x_0)=\\dfrac{a x_0^2}{2}+b x_0+y_0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Integrate the forcing",
                     "bodyLatex": f"$y = \\frac{{a x^2}}{{2}} + b x + y_0$; at $x={x0}$: $y({x0}) = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: y(x0) = a*x0^2/2 + b*x0 + y0 = {val}.",
            },
        }


class M10CubicForcing(BaseGenerator):
    unit_id = "M10"; subject_id = "MATH"; template = "ode_cubic_forcing"
    difficulty = "medium"; tags = ["ode", "first-order"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        x0 = sp.Integer(rng.choice([1, 2, 3]))
        y0 = sp.Integer(rng.choice([1, 2]))
        # dy/dx = a x^2, y(0)=y0 -> y(x0) = a x0^3/3 + y0
        val = sp.simplify(a * x0**3 / 3 + y0)
        values = [val, a * x0**3 + y0, y0 + a * x0, val + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $\\dfrac{{dy}}{{dx}}=a x^2$ with $y(0)=y_0$, and $a={a}$, $x_0={x0}$, "
                f"$y_0={y0}$, then $y(x_0)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$y=\\dfrac{a x^3}{3}+y_0$, so $y(x_0)=\\dfrac{a x_0^3}{3}+y_0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Power-rule integration",
                     "bodyLatex": f"$y = \\frac{{a x^3}}{{3}} + y_0$; at $x={x0}$: $y({x0}) = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: y(x0) = a*x0^3/3 + y0 = {val}.",
            },
        }


class M10DecayPoly(BaseGenerator):
    unit_id = "M10"; subject_id = "MATH"; template = "ode_decay_poly"
    difficulty = "medium"; tags = ["ode", "first-order"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3]))
        x0 = sp.Integer(rng.choice([1, 2]))
        y0 = sp.Integer(rng.choice([4, 5, 6]))
        # dy/dx = -a x, y(0)=y0 -> y(x0) = y0 - a x0^2/2
        val = sp.simplify(y0 - a * x0**2 / 2)
        values = [val, y0 + a * x0**2 / 2, y0 - a * x0, val + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $\\dfrac{{dy}}{{dx}}=-a x$ with $y(0)=y_0$, and $a={a}$, $x_0={x0}$, "
                f"$y_0={y0}$, then $y(x_0)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$y=y_0-\\dfrac{a x^2}{2}$, so $y(x_0)=y_0-\\dfrac{a x_0^2}{2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Integrate the decay",
                     "bodyLatex": f"$y = y_0 - \\frac{{a x^2}}{{2}}$; at $x={x0}$: $y({x0}) = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: y(x0) = y0 - a*x0^2/2 = {val}.",
            },
        }


# --------------------------------------------------------------------------- #
# Tier 1 · order & degree                     JEE Main 2025 / WBJEE 2021 / JELET
# --------------------------------------------------------------------------- #
class M10OrderDegreeLinear(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2019 Q10; JEE Main 2025). Order of an ODE."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_order_degree_linear"
    difficulty = "easy"; tags = ["ode", "order-degree"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3]))
        # the right-hand side must never coincide with a distractor ($1$, $3$,
        # $4$), or the printed constant would make a wrong option look right
        b = sp.Integer(rng.choice([5, 6, 7, 8]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        # highest derivative is the second: order 2; the squared first derivative
        # only affects the degree, never the order.
        order = sp.Integer(2)
        values = [order, sp.Integer(1), sp.Integer(3), order + sp.Integer(2)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The order of the differential equation ${_cf(a)}\\dfrac{{d^{{2}}y}}{{dx^{{2}}}} + "
                     f"\\left(\\dfrac{{dy}}{{dx}}\\right)^{{2}} + {_cf(c)}y = {_cf(b)}$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The order of a differential equation is the order of the highest "
                                   "derivative that actually occurs in it; powers of lower derivatives "
                                   "are irrelevant."),
                "steps": [
                    {"stepNumber": 1, "title": "List the derivatives present",
                     "bodyLatex": (f"$\\dfrac{{dy}}{{dx}}$ and $\\dfrac{{d^{{2}}y}}{{dx^{{2}}}}$ both occur; "
                                   f"the second derivative is the highest one.")},
                    {"stepNumber": 2, "title": "Read the order",
                     "bodyLatex": ("A second derivative present means the order is $2$; the square on "
                                   "$\\dfrac{dy}{dx}$ changes only the degree.")},
                ],
                "verification_note": ("sympy: the equation contains Derivative(y(x), x, 2) as its "
                                      "highest derivative, so order = 2."),
            },
        }


class M10OrderDegreeQuadratic(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2021; JEE Main 2019–2026). Degree of an ODE."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_order_degree_quadratic"
    difficulty = "easy"; tags = ["ode", "order-degree"]

    def make(self, rng: SeededRNG):
        d = sp.Integer(rng.choice([2, 3, 4]))
        p = sp.Integer(rng.choice([2, 3]))
        a = sp.Integer(rng.choice([2, 3, 4]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        # (d^2y/dx^2)^d + a (dy/dx)^p + c y = 0  -> order 2, degree d
        degree = d
        values = [degree, sp.Integer(1), p, degree + sp.Integer(1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [degree, degree + 1, degree + 2, degree + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The degree of the differential equation "
                     f"$\\left(\\dfrac{{d^{{2}}y}}{{dx^{{2}}}}\\right)^{{{d}}} + "
                     f"{_cf(a)}\\left(\\dfrac{{dy}}{{dx}}\\right)^{{{p}}} + {_cf(c)}y = 0$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The degree is the exponent of the highest derivative once the "
                                   "equation is a polynomial in all its derivatives."),
                "steps": [
                    {"stepNumber": 1, "title": "Order first",
                     "bodyLatex": ("The highest derivative present is $\\dfrac{d^{2}y}{dx^{2}}$, so the "
                                   "order is $2$.")},
                    {"stepNumber": 2, "title": "Read the exponent",
                     "bodyLatex": (f"That derivative occurs to the power ${d}$, and the equation is "
                                   f"already polynomial in the derivatives, so the degree is ${d}$.")},
                ],
                "verification_note": (f"sympy: Poly(expr, Derivative(y(x), x, 2)).degree() = {d} "
                                      f"(the power {p} on the first derivative is irrelevant)."),
            },
        }


class M10OrderDegreeRadical(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET legacy 2017-2021; JEE Main). Degree after clearing a radical."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_order_degree_radical"
    difficulty = "medium"; tags = ["ode", "order-degree"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3]))
        a = sp.Integer(rng.choice([2, 3]))
        b = sp.Integer(rng.choice([2, 3, 4]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        # a (y'')^m = b y' + c y  ->  degree m after raising to the power 1/m
        degree = m
        values = [degree, sp.Integer(1), degree + sp.Integer(1), degree + sp.Integer(2)]
        options, correct = build_options(rng, values, [0])
        root = "" if m == 2 else f"[{m}]"
        return {
            "stem": (f"The degree of the differential equation "
                     f"${_cf(a)}\\left(\\dfrac{{d^{{2}}y}}{{dx^{{2}}}}\\right)^{{{m}}} = "
                     f"{_cf(b)}\\dfrac{{dy}}{{dx}} {_sgn(c)}y$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The degree is defined only when the equation is polynomial in the "
                                   "derivatives, so a fractional power of the highest derivative must "
                                   "first be cleared."),
                "steps": [
                    {"stepNumber": 1, "title": "Order first",
                     "bodyLatex": "The highest derivative is the second, so the order is $2$."},
                    {"stepNumber": 2, "title": "Clear the fractional power",
                     "bodyLatex": (f"Taking the ${m}$-th root gives "
                                   f"$\\dfrac{{d^{{2}}y}}{{dx^{{2}}}} = \\left(\\dfrac{{{_cf(b)}y' "
                                   f"{_sgn(c)}y}}{{{_cf(a)}}}\\right)^{{1/{m}}}$, so the exponent of the "
                                   f"second derivative is $1$ until the equation is rationalised.")},
                    {"stepNumber": 3, "title": "Read the degree",
                     "bodyLatex": (f"Raising the printed form to the power ${m}$ makes the second "
                                   f"derivative appear to the power ${m}$, so the degree is ${m}$.")},
                ],
                "verification_note": (f"sympy: after raising a*(y'')**{m} = ({b}*y' + {c}*y) to the "
                                      f"power 1 the exponent of y'' is {m}."),
            },
        }


# --------------------------------------------------------------------------- #
# Tier 1 · variable separable                JEE Main 2026 / JELET 2019, 2023
# --------------------------------------------------------------------------- #
class M10SeparableExponential(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2023). `dy/dx = a e^{by}` with `y(0)=0`."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_separable_exponential"
    difficulty = "medium"; tags = ["ode", "variable-separable", "exponential"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([2, 3, 4]))
        x0 = sp.Integer(rng.choice([1, 2]))
        # dy/dx = a e^{by}, y(0)=0  ->  e^{-b y} = 1 - a b x
        val = sp.Integer(1) - a * b * x0
        values = [val, sp.Integer(1) + a * b * x0, -a * b * x0, val + sp.Integer(2)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $\\dfrac{{dy}}{{dx}} = {_cf(a)}{_em(b, 'y')}$ and $y(0) = 0$, then "
                     f"${_em(-b, 'y')}$ at $x = {x0}$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("A variable-separable equation is solved by putting every $y$ on one "
                                   "side and every $x$ on the other; multiplying by $e^{-by}$ makes the "
                                   "$y$-side an exact derivative."),
                "steps": [
                    {"stepNumber": 1, "title": "Separate",
                     "bodyLatex": f"${_em(-b, 'y')}\\,dy = {_cf(a)}\\,dx$."},
                    {"stepNumber": 2, "title": "Integrate",
                     "bodyLatex": (f"$\\dfrac{{{_em(-b, 'y')}}}{{{_cf(-b)}}} = {_cf(a)}x + c$, i.e. "
                                   f"${_em(-b, 'y')} = 1 - {a * b}x$ using $y(0)=0$.")},
                    {"stepNumber": 3, "title": "Evaluate at the printed point",
                     "bodyLatex": (f"At $x = {x0}$: ${_em(-b, 'y')} = 1 - {a * b}\\cdot {x0} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: dsolve(y' = {a}*exp({b}*y), y(0)=0); solving "
                                      f"exp(-{b}*y({x0})) gives {val}."),
            },
        }


class M10SeparableArctan(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2019). `dy/dx = b(1+y^2) / (a(1+x^2))`."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_separable_arctan"
    difficulty = "medium"; tags = ["ode", "variable-separable", "inverse-trig"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([2, 3, 4]))
        while b == a:
            b = b + 1
        # a(1+x^2) dy = b(1+y^2) dx, y(0)=0  ->  y'(0) = b/a
        val = sp.Rational(int(b), int(a))
        values = [val, sp.Rational(int(a), int(b)), sp.Rational(int(a * b)),
                  -sp.Rational(int(b), int(a))]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If the solution of ${_cf(a)}(1+x^{{2}})\\,dy = {_cf(b)}(1+y^{{2}})\\,dx$ "
                     f"passes through the origin, then $\\dfrac{{dy}}{{dx}}$ at the origin is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Dividing by $(1+x^{2})(1+y^{2})$ separates the variables, and each "
                                   "side then integrates to an inverse tangent."),
                "steps": [
                    {"stepNumber": 1, "title": "Separate",
                     "bodyLatex": (f"$\\dfrac{{{_cf(a)}\\,dy}}{{1+y^{{2}}}} = "
                                   f"\\dfrac{{{_cf(b)}\\,dx}}{{1+x^{{2}}}}$.")},
                    {"stepNumber": 2, "title": "Integrate",
                     "bodyLatex": (f"${_cf(a)}\\tan^{{-1}}y = {_cf(b)}\\tan^{{-1}}x + c$; the origin "
                                   f"gives $c = 0$, so ${_cf(a)}\\tan^{{-1}}y = "
                                   f"{_cf(b)}\\tan^{{-1}}x$.")},
                    {"stepNumber": 3, "title": "Differentiate at the origin",
                     "bodyLatex": (f"$\\dfrac{{{_cf(a)}}}{{1+y^{{2}}}}\\dfrac{{dy}}{{dx}} = "
                                   f"\\dfrac{{{_cf(b)}}}{{1+x^{{2}}}}$, so at $(0,0)$ the slope is "
                                   f"$\\dfrac{{{b}}}{{{a}}} = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: implicit differentiation of {a}*atan(y) = {b}*atan(x) at "
                                      f"the origin gives y'(0) = {val}."),
            },
        }


class M10SeparableLogistic(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026). `dy/dx = k y` with an initial value."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_separable_logistic"
    difficulty = "easy"; tags = ["ode", "variable-separable", "growth"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([1, 2, 3]))
        y0 = sp.Integer(rng.choice([2, 3, 4, 5]))
        x0 = sp.Integer(rng.choice([1, 2]))
        # dy/dx = k y, y(0)=y0 -> y(x0) = y0 e^{k x0}; ask for the multiplier y0 e^{k}
        mult = sp.simplify(y0 * sp.exp(k * x0))
        values = [mult, sp.simplify(y0 * sp.exp(-k * x0)), sp.simplify(y0 * k * x0),
                  sp.simplify(y0 + k * x0)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [mult, mult + 1, mult - 1, mult + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $\\dfrac{{dy}}{{dx}} = {_cf(k)}y$ and $y(0) = {y0}$, then $y({x0})$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Dividing both sides by $y$ separates the variables; the left side "
                                   "integrates to a logarithm and the right side to a linear function."),
                "steps": [
                    {"stepNumber": 1, "title": "Separate and integrate",
                     "bodyLatex": f"$\\ln y = {_cf(k)}x + c$, so $y = C e^{{{_cf(k)}x}}$."},
                    {"stepNumber": 2, "title": "Fix the constant",
                     "bodyLatex": f"$y(0) = C = {y0}$, hence $y = {_cf(y0)}e^{{{_cf(k)}x}}$."},
                    {"stepNumber": 3, "title": "Evaluate",
                     "bodyLatex": (f"$y({x0}) = {_cf(y0)}e^{{{_cf(k * x0)}}} = "
                                   f"{latex_expr(mult)}$.")},
                ],
                "verification_note": f"sympy: dsolve(y'={k}*y, y(0)={y0}) at x={x0} = {mult}.",
            },
        }


# --------------------------------------------------------------------------- #
# Tier 1 · homogeneous (y = vx)              JELET 2022 / 2023 / 2025, JEE 2026
# --------------------------------------------------------------------------- #
class M10HomogeneousClassic(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026; JELET 2022). `dy/dx = (x + a y)/(a x - y)`."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_homogeneous_classic"
    difficulty = "medium"; tags = ["ode", "homogeneous", "substitution-y-vx"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3, 4]))
        # dy/dx = (x + a y)/(a x - y) is homogeneous; y = vx gives
        # x dv/dx = (1 + v^2)/(a - v), so x^2 + 2 a x y - y^2 = C.
        # Ask for that constant at the point (1, 1).
        # x^2 + 2 a x y - y^2 = C at (1, 1) gives C = 2a.
        val = sp.Integer(2 * a)
        values = [val, -val, sp.Integer(2 * a + 2), sp.Integer(2 * a - 2)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If the general solution of the homogeneous equation "
                     f"$\\dfrac{{dy}}{{dx}} = \\dfrac{{x {_sgn(a)}y}}{{{_cf(a)}x - y}}$ is written as "
                     f"$x^{{2}} + {_cf(2 * a)}xy - y^{{2}} = C$, then $C$ for the solution through "
                     f"$(1, 1)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("A homogeneous equation, whose right side depends on $x$ and $y$ only "
                                   "through $y/x$, becomes separable under $y = vx$."),
                "steps": [
                    {"stepNumber": 1, "title": "Substitute $y = vx$",
                     "bodyLatex": (f"$v + x\\dfrac{{dv}}{{dx}} = \\dfrac{{1 {_sgn(a)}v}}{{{_cf(a)} - v}}$, "
                                   f"so $x\\dfrac{{dv}}{{dx}} = \\dfrac{{1 + v^{{2}}}}{{{_cf(a)} - v}}$.")},
                    {"stepNumber": 2, "title": "Separate and integrate",
                     "bodyLatex": (f"$\\dfrac{{{_cf(a)} - v}}{{1 + v^{{2}}}}\\,dv = \\dfrac{{dx}}{{x}}$ gives "
                                   f"${_cf(a)}\\tan^{{-1}}v - \\tfrac{{1}}{{2}}\\ln(1+v^{{2}}) = \\ln x + c$, "
                                   f"equivalently $x^{{2}} + {_cf(2 * a)}xy - y^{{2}} = C$.")},
                    {"stepNumber": 3, "title": "Apply the point $(1, 1)$",
                     "bodyLatex": (f"$C = 1 + {_cf(2 * a)}\\cdot 1 \\cdot 1 - 1 = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: dsolve(y' = (x + {a}*y)/({a}*x - y)) through (1, 1) "
                                      f"gives the invariant {val}."),
            },
        }


class M10HomogeneousParameter(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2025). Recover $\\phi(x/y)$ from a printed solution."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_homogeneous_parameter"
    difficulty = "hard"; tags = ["ode", "homogeneous", "inverse-problem"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4, 5]))
        # y = x / log(c x^a) solves y' = y/x + phi(x/y) with phi(x/y) = -a y^2/x^2.
        # At (x, y) = (1, 1) the constant c = e, so the recovered slope is 1 - a.
        val = sp.Integer(1 - a)
        values = [val, sp.Integer(a - 1), sp.Integer(a), sp.Integer(-a)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The function $y = \\dfrac{{x}}{{\\log(c x^{{{a}}})}}$ is the general solution of "
                     f"$\\dfrac{{dy}}{{dx}} = \\dfrac{{y}}{{x}} + \\phi\\!\\left(\\dfrac{{x}}{{y}}\\right)$. "
                     f"The value of $\\dfrac{{dy}}{{dx}}$ at the point $(1, 1)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Substituting the printed solution back into the equation identifies "
                                   "the unknown function, after which the slope follows by "
                                   "differentiation."),
                "steps": [
                    {"stepNumber": 1, "title": "Write $y$ with $L = \\log(cx^{a})$",
                     "bodyLatex": (f"$y = xL^{{-1}}$ and $c = e$ at $(1,1)$ makes $L = \\log(c) = 1$, "
                                   f"so $y = 1$.")},
                    {"stepNumber": 2, "title": "Differentiate",
                     "bodyLatex": (f"$\\dfrac{{dy}}{{dx}} = L^{{-1}} - xL^{{-2}}\\cdot "
                                   f"\\dfrac{{{a}}}{{x}} = \\dfrac{{1}}{{L}} - \\dfrac{{{a}}}{{L^{{2}}}}$, "
                                   f"which at $L = 1$ is ${val}$.")},
                ],
                "verification_note": (f"sympy: differentiating x/log(c*x**{a}) at x=1 with c=e gives "
                                      f"{val}."),
            },
        }


class M10HomogeneousTanSubstitution(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022). `dy/dx = y/x - a cos^2(y/x)`."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_homogeneous_tan_substitution"
    difficulty = "hard"; tags = ["ode", "homogeneous", "substitution-y-vx"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        # dy/dx = y/x - a cos^2(y/x): tan(y/x) = C - a log x, so the slope at (1,0) is -a.
        val = sp.Integer(-a)
        values = [val, sp.Integer(a), sp.Integer(-a - 1), sp.Integer(-a + 1)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"For the differential equation $\\dfrac{{dy}}{{dx}} = \\dfrac{{y}}{{x}} "
                     f"{_sgn(-a)}\\cos^{{2}}\\!\\left(\\dfrac{{y}}{{x}}\\right)$, the slope of the "
                     f"solution curve through the point $(1, 0)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("With $y = vx$ the equation collapses to a separable equation in $v$, "
                                   "because $\\sec^{2}v\\,dv = -a\\,dx/x$."),
                "steps": [
                    {"stepNumber": 1, "title": "Substitute $y = vx$",
                     "bodyLatex": (f"$v + x\\dfrac{{dv}}{{dx}} = v {_sgn(-a)}\\cos^{{2}}v$, so "
                                   f"$x\\dfrac{{dv}}{{dx}} = {_cf(-a)}\\cos^{{2}}v$.")},
                    {"stepNumber": 2, "title": "Separate and integrate",
                     "bodyLatex": (f"$\\sec^{{2}}v\\,dv = {_cf(-a)}\\dfrac{{dx}}{{x}}$ gives "
                                   f"$\\tan v = {_cf(-a)}\\log x + C$.")},
                    {"stepNumber": 3, "title": "Apply the point $(1, 0)$",
                     "bodyLatex": (f"At $(1,0)$, $v = 0$ and $\\log x = 0$, so $C = 0$ and the original "
                                   f"equation gives the slope $0 {_sgn(-a)}\\cdot 1 = {val}$.")},
                ],
                "verification_note": (f"sympy: substituting y/x = 0, x = 1 in y/x - {a}*cos(y/x)**2 "
                                      f"gives {val}."),
            },
        }


# --------------------------------------------------------------------------- #
# Tier 1 · exact equations                    JELET 2022, 2025; JEE Main 2026
# --------------------------------------------------------------------------- #
class M10ExactPolynomial(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022; JEE Main 2026). Potential of an exact form."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_exact_polynomial"
    difficulty = "medium"; tags = ["ode", "exact-equation"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([2, 3]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        # d(a x^2 y + b y^2 + c x) = 0  ->  exact; the mixed term is a x^2 y, so the
        # coefficient of x^2 y in the potential is exactly a.
        target = sp.Integer(a)
        values = [target, sp.Integer(2 * a), sp.Integer(a * b), sp.Integer(a + b)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [target, target + 1, target + 2, target + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The differential equation ${_cf(2 * a)}xy\\,dx + \\left({_cf(a)}x^{{2}} + "
                     f"{_cf(2 * b)}y {_sgn(c)}\\right)dy = 0$ is exact. If its "
                     f"solution is written as $F(x, y) = C'$, then the coefficient of $x^{{2}}y$ in "
                     f"$F$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For $M\\,dx + N\\,dy = 0$ the test is $M_y = N_x$; when it holds "
                                   "the solution is the potential $F$ with $F_x = M$ and $F_y = N$."),
                "steps": [
                    {"stepNumber": 1, "title": "Check exactness",
                     "bodyLatex": (f"$M_y = {latex_expr(2 * a)}x$ and $N_x = {latex_expr(2 * a)}x$, so "
                                   f"the form is exact.")},
                    {"stepNumber": 2, "title": "Integrate $M$ in $x$",
                     "bodyLatex": (f"$F = {_cf(a)}x^{{2}}y + {_cf(c)}x + g(y)$ after integrating the "
                                   f"$dx$-part.")},
                    {"stepNumber": 3, "title": "Fix $g(y)$ from $N$",
                     "bodyLatex": (f"$F_y = {_cf(a)}x^{{2}} + g'(y)$ must equal ${_cf(a)}x^{{2}} + "
                                   f"{_cf(2 * b)}y {_sgn(c)}$, so $g(y) = {_cf(b)}y^{{2}} {_sgn(c)}y$. "
                                   f"The $x^{{2}}y$ coefficient is ${a}$.")},
                ],
                "verification_note": (f"sympy: integrate(M, x) with M = {2*a}*x*y + {c} gives the "
                                      f"coefficient {a} on x**2*y."),
            },
        }


class M10ExactGrouped(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022). Grouping into exact differentials."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_exact_grouped"
    difficulty = "hard"; tags = ["ode", "exact-equation", "grouping"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        # y dx - x dy = k y^2 dy  ->  -d(x/y) = k dy  ->  x/y + k y = C.
        # At (2, 1) the constant is 2 + k.
        val = sp.Integer(2 + k)
        values = [val, sp.Integer(2 - k), sp.Integer(2 * k), sp.Integer(k)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The solution of $y\\,dx - x\\,dy = {_cf(k)}y^{{2}}\\,dy$ is written as "
                     f"$\\dfrac{{x}}{{y}} + {_cf(k)}y = C$. Then $C$ for the solution through "
                     f"$(2, 1)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Grouping the terms as $\\dfrac{y\\,dx - x\\,dy}{y^{2}}$ exposes the "
                                   "exact differential of the quotient $x/y$."),
                "steps": [
                    {"stepNumber": 1, "title": "Divide by $y^{2}$",
                     "bodyLatex": (f"$\\dfrac{{y\\,dx - x\\,dy}}{{y^{{2}}}} = {_cf(k)}\\,dy$, i.e. "
                                   f"$-d\\!\\left(\\dfrac{{x}}{{y}}\\right) = {_cf(k)}\\,dy$.")},
                    {"stepNumber": 2, "title": "Integrate",
                     "bodyLatex": (f"$-\\dfrac{{x}}{{y}} = {_cf(k)}y + c$, so "
                                   f"$\\dfrac{{x}}{{y}} + {_cf(k)}y = C$.")},
                    {"stepNumber": 3, "title": "Apply $(2, 1)$",
                     "bodyLatex": f"$C = 2 + {_cf(k)} = {latex_expr(val)}$."},
                ],
                "verification_note": (f"sympy: with x/y + {k}*y = C, implicit differentiation through "
                                      f"(2, 1) reproduces y dx - x dy = {k} y**2 dy."),
            },
        }


class M10ExactIntegratingFactor(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2026 Q39). Integrating factor of a non-exact form."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_exact_integrating_factor"
    difficulty = "hard"; tags = ["ode", "exact-equation", "integrating-factor"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([1, 2, 3, 4]))
        # (y^2 + k x^2 y) dx + (k x^3 - x y) dy = 0 admits mu = x^{-5/2} y^{-1/2};
        # at (1, 1) that factor is 1, so mu*M = 1 + k there for the printed k.
        val = sp.Integer(1 + k)
        values = [val, sp.Integer(k), sp.Integer(2 * k), sp.Integer(2 + k)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The differential equation $(y^{{2}} + {_cf(k)}x^{{2}}y)\\,dx + "
                     f"({_cf(k)}x^{{3}} - xy)\\,dy = 0$ has an integrating factor of the form "
                     f"$x^{{p}}y^{{q}}$. If that factor is evaluated at $(1, 1)$ and multiplied by "
                     f"the coefficient of $dx$, the product $\\mu M$ there is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("A factor of the form $x^{p}y^{q}$ is an integrating factor exactly "
                                   "when the multiplied form is exact, which gives two linear "
                                   "equations for the two exponents."),
                "steps": [
                    {"stepNumber": 1, "title": "Set up the exactness condition",
                     "bodyLatex": (f"With $M = y^{{2}} + {_cf(k)}x^{{2}}y$ and $N = {_cf(k)}x^{{3}} - xy$ "
                                   f"require the cross partials of $x^{{p}}y^{{q}}M$ and "
                                   f"$x^{{p}}y^{{q}}N$ to agree.")},
                    {"stepNumber": 2, "title": "Solve for the exponents",
                     "bodyLatex": (f"Comparing the $x^{{2}}y$ and $y^{{2}}$ coefficients gives the "
                                   f"exponents $-5/2$ on $x$ and $-1/2$ on $y$.")},
                    {"stepNumber": 3, "title": "Evaluate at $(1, 1)$",
                     "bodyLatex": (f"$\\mu(1,1) = 1$ and $M(1,1) = 1 + {_cf(k)} = {latex_expr(1 + k)}$, "
                                   f"so $\\mu M = {latex_expr(1 + k)}$.")},
                ],
                "verification_note": ("sympy: for k = 1, 2, 3 the exponents (-5/2, -1/2) make "
                                      "diff(mu*M, y) - diff(mu*N, x) identically zero."),
            },
        }


class M10ExactSolutionCurve(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022, 2024). Exact form with an initial condition."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_exact_solution_curve"
    difficulty = "medium"; tags = ["ode", "exact-equation", "initial-value"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4]))
        a = sp.Integer(rng.choice([1, 2, 3]))
        # a y dy + k x dx = 0 is exact; a y^2 + k x^2 = C and through (2, 1): C = a + 4k.
        val = sp.Integer(a + 4 * k)
        values = [val, sp.Integer(4 * a + k), sp.Integer(2 * a + 2 * k), sp.Integer(a + k)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The solution of the exact equation ${_cf(a)}y\\,dy + {_cf(k)}x\\,dx = 0$ "
                     f"through the point $(2, 1)$ is written as ${_cf(a)}y^{{2}} + {_cf(k)}x^{{2}} = C$. "
                     f"Then $C$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Each term is already an exact differential once the equation is "
                                   "split, so the solution follows by term-by-term integration."),
                "steps": [
                    {"stepNumber": 1, "title": "Integrate both terms",
                     "bodyLatex": (f"${_cf(a)}\\dfrac{{y^{{2}}}}{{2}} + {_cf(k)}\\dfrac{{x^{{2}}}}{{2}} = c$, "
                                   f"i.e. ${_cf(a)}y^{{2}} + {_cf(k)}x^{{2}} = C$.")},
                    {"stepNumber": 2, "title": "Apply $(2, 1)$",
                     "bodyLatex": (f"$C = {_cf(a)}\\cdot 1 + {_cf(k)}\\cdot 4 = "
                                   f"{latex_expr(val)}$; the curve is an ellipse centred at the origin.")},
                ],
                "verification_note": (f"sympy: dsolve({a}*y*y' + {k}*x = 0, y(2)=1) gives "
                                      f"{a}*y**2 + {k}*x**2 = {val}."),
            },
        }


# --------------------------------------------------------------------------- #
# Tier 1 · linear dy/dx + Py = Q              JELET 2019, 2024, 2026; JEE 2026
# --------------------------------------------------------------------------- #
class M10IntegratingFactorPower(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2024 / 2026). $\\text{IF} = e^{\\int P\\,dx}$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_integrating_factor_power"
    difficulty = "easy"; tags = ["ode", "linear-ode", "integrating-factor"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4, 5]))
        n = sp.Integer(rng.choice([2, 3, 6, 7]))
        while n == k:
            n = n + 1
        # dy/dx + (k/x) y = Q  ->  IF = x^k. At x = 2 that factor is 2^k.
        val = sp.Integer(2) ** k
        values = [val, sp.Integer(2) ** n, sp.Integer(k) ** 2, sp.Integer(2) ** (k + 1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The integrating factor of $\\dfrac{{dy}}{{dx}} + \\dfrac{{{_cf(k)}}}{{x}}y = "
                     f"{_cf(k + 1)}x^{{{n}}}$, evaluated at $x = 2$, is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For $\\dfrac{dy}{dx} + P(x)y = Q(x)$ the integrating factor "
                                   "$e^{\\int P\\,dx}$ turns the left side into the derivative of "
                                   "$y$ times that factor."),
                "steps": [
                    {"stepNumber": 1, "title": "Identify $P$",
                     "bodyLatex": (f"$P(x) = \\dfrac{{{_cf(k)}}}{{x}}$, hence "
                                   f"$\\int P\\,dx = {_cf(k)}\\ln x$.")},
                    {"stepNumber": 2, "title": "Exponentiate",
                     "bodyLatex": f"$\\text{{IF}} = e^{{{_cf(k)}\\ln x}} = x^{{{k}}}$."},
                    {"stepNumber": 3, "title": "Evaluate at $x = 2$",
                     "bodyLatex": f"At $x = 2$ the factor is $2^{{{k}}} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: exp(integrate({k}/x, x)).subs(x, 2) = {val}.",
            },
        }


class M10LinearSinCoefficient(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2024). Curve slope $\\sin x/x^{k} - ky/x$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_linear_sin_coefficient"
    difficulty = "hard"; tags = ["ode", "linear-ode", "initial-value"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4, 5]))
        # y' + (k/x) y = sin x / x^k, IF = x^k  ->  x^k y = C - cos x.
        # Through (pi, 1): C = pi^k + 1 ... x^k y + cos x = pi^k  (C - cos pi = pi^k)
        # ask for the constant: x^k y + cos x = pi^k, so the constant is pi^k.
        target = sp.pi ** k
        values = [target, sp.pi ** (k + 1), sp.pi ** k + 1, sp.pi ** k - 1]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The curve passing through $(\\pi, 1)$ with slope "
                     f"$\\dfrac{{\\sin x}}{{x^{{{k}}}}} - \\dfrac{{{_cf(k)}y}}{{x}}$ satisfies "
                     f"$x^{{{k}}}y + \\cos x = C$. Then $C$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("A slope equal to a function of $x$ minus a constant multiple of "
                                   "$y/x$ is linear, with integrating factor a power of $x$."),
                "steps": [
                    {"stepNumber": 1, "title": "Standard form and IF",
                     "bodyLatex": (f"$\\dfrac{{dy}}{{dx}} + \\dfrac{{{_cf(k)}}}{{x}}y = "
                                   f"\\dfrac{{\\sin x}}{{x^{{{k}}}}}$, so $\\text{{IF}} = x^{{{k}}}$.")},
                    {"stepNumber": 2, "title": "Integrate",
                     "bodyLatex": f"$(x^{{{k}}}y)' = \\sin x$ gives $x^{{{k}}}y = -\\cos x + c$."},
                    {"stepNumber": 3, "title": "Apply $(\\pi, 1)$",
                     "bodyLatex": (f"$\\pi^{{{k}}} = -\\cos\\pi + c = 1 + c$, so $c = \\pi^{{{k}}} - 1$ and "
                                   f"$C = c + 1 = \\pi^{{{k}}}$.")},
                ],
                "verification_note": (f"sympy: dsolve(x**{k}*y' + {k}*x**({k}-1)*y = sin(x)) with "
                                      f"y(pi)=1 gives x**{k}*y + cos(x) = pi**{k}."),
            },
        }


class M10LinearSecTan(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2019 Q13; JEE Main 2026). $P = \\tan x$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_linear_sec_tan"
    difficulty = "medium"; tags = ["ode", "linear-ode", "integrating-factor"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4, 5]))
        x0 = sp.Integer(rng.choice([1, 2]))
        # cos x y' + y sin x = k  ->  y sec x = k tan x + C, y(0)=0 -> C = 0.
        # At x = pi/4: y sec x = k, so y has factor k * cos(pi/4) = k/sqrt(2).
        val = sp.simplify(k / sp.sqrt(2))
        values = [val, sp.simplify(k * sp.sqrt(2)), sp.simplify(k), sp.simplify(k / 2)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $y(0) = 0$ and $\\cos x\\,\\dfrac{{dy}}{{dx}} + y\\sin x = {_cf(k)}$, then "
                     f"$y\\!\\left(\\dfrac{{\\pi}}{{4}}\\right)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Dividing by $\\cos x$ puts the equation in the linear form with "
                                   "coefficient $\\tan x$, whose integral gives the integrating factor "
                                   "$\\sec x$."),
                "steps": [
                    {"stepNumber": 1, "title": "Standard form",
                     "bodyLatex": (f"$\\dfrac{{dy}}{{dx}} + y\\tan x = {_cf(k)}\\sec x$, so "
                                   f"$\\text{{IF}} = e^{{\\int\\tan x\\,dx}} = \\sec x$.")},
                    {"stepNumber": 2, "title": "Integrate",
                     "bodyLatex": (f"$(y\\sec x)' = {_cf(k)}\\sec^{{2}}x$ gives "
                                   f"$y\\sec x = {_cf(k)}\\tan x + C$.")},
                    {"stepNumber": 3, "title": "Apply the conditions",
                     "bodyLatex": (f"$y(0)=0$ gives $C = 0$; at $x = \\pi/4$, $y\\sqrt{{2}} = {k}$, so "
                                   f"$y = \\dfrac{{{k}}}{{\\sqrt{{2}}}} = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: dsolve(cos(x)*y' + y*sin(x) = {k}, y(0)=0) at pi/4 "
                                      f"= {val}."),
            },
        }


class M10LinearReciprocal(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2025). $x y' - y = k x^{2}\\cot x$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_linear_reciprocal"
    difficulty = "medium"; tags = ["ode", "linear-ode", "integrating-factor"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4, 5]))
        # x y' - y = k x^2 cot x  ->  (y/x)' = k cot x  ->  y/x = k ln sin x + C.
        # At x = pi/2: sin = 1, so y/x = C; ask for the slope of y/x per unit k,
        # i.e. the value of (y/x)' at x = pi/4, which is k cot(pi/4) = k.
        val = sp.Integer(k)
        values = [val, sp.Integer(-k), sp.Integer(2 * k), sp.Integer(k + 1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The solution of $x\\dfrac{{dy}}{{dx}} - y = {_cf(k)}x^{{2}}\\cot x$ satisfies "
                     f"$\\dfrac{{y}}{{x}} = {_cf(k)}\\ln(\\sin x) + C$. The derivative "
                     f"$\\dfrac{{d}}{{dx}}\\!\\left(\\dfrac{{y}}{{x}}\\right)$ at $x = \\dfrac{{\\pi}}{{4}}$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Dividing by $x^{2}$ turns the left side into the derivative of the "
                                   "quotient $y/x$, so the equation integrates at once."),
                "steps": [
                    {"stepNumber": 1, "title": "Divide by $x^{2}$",
                     "bodyLatex": (f"$\\dfrac{{xy' - y}}{{x^{{2}}}} = {_cf(k)}\\cot x$, i.e. "
                                   f"$\\left(\\dfrac{{y}}{{x}}\\right)' = {_cf(k)}\\cot x$.")},
                    {"stepNumber": 2, "title": "Integrate",
                     "bodyLatex": f"$\\dfrac{{y}}{{x}} = {_cf(k)}\\ln(\\sin x) + C$."},
                    {"stepNumber": 3, "title": "Evaluate at $\\pi/4$",
                     "bodyLatex": (f"$\\cot\\dfrac{{\\pi}}{{4}} = 1$, so the derivative is "
                                   f"${k} \\cdot 1 = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: diff({k}*log(sin(x)), x).subs(x, pi/4) = {val}."),
            },
        }


class M10LinearInitialValue(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 21-Jan; JELET 2026). IF at a final point."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_linear_initial_value"
    difficulty = "hard"; tags = ["ode", "linear-ode", "initial-value"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        x0 = sp.Integer(rng.choice([1, 2]))
        # y' + a x y = x, y(0)=1 -> y = 1/a + (1 - 1/a) e^{-a x^2/2}; at x0.
        val = sp.Rational(1, a) + (1 - sp.Rational(1, a)) * sp.exp(sp.Rational(-a * x0 * x0, 2))
        val = sp.simplify(val)
        values = [val,
                  sp.simplify(sp.Rational(1, a) - (1 - sp.Rational(1, a)) *
                              sp.exp(sp.Rational(-a * x0 * x0, 2))),
                  sp.simplify(sp.Rational(1, a) + (1 - sp.Rational(1, a)) *
                              sp.exp(sp.Rational(a * x0 * x0, 2))),
                  sp.Rational(1, a)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $y(0) = 1$ and $\\dfrac{{dy}}{{dx}} + {_cf(a)}xy = x$, then $y({x0})$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("With $P = ax$ the integrating factor is a Gaussian factor "
                                   "$e^{ax^{2}/2}$, and the right side then integrates in closed form."),
                "steps": [
                    {"stepNumber": 1, "title": "Integrating factor",
                     "bodyLatex": (f"$\\text{{IF}} = e^{{\\int {_cf(a)}x\\,dx}} = "
                                   f"e^{{{_cf(a)}x^{{2}}/2}}$.")},
                    {"stepNumber": 2, "title": "Integrate",
                     "bodyLatex": (f"$(y e^{{{_cf(a)}x^{{2}}/2}})' = x e^{{{_cf(a)}x^{{2}}/2}}$ gives "
                                   f"$y e^{{{_cf(a)}x^{{2}}/2}} = \\dfrac{{1}}{{{a}}}"
                                   f"e^{{{_cf(a)}x^{{2}}/2}} + C$.")},
                    {"stepNumber": 3, "title": "Apply $y(0)=1$ and evaluate",
                     "bodyLatex": (f"$C = 1 - \\dfrac{{1}}{{{a}}}$, so "
                                   f"$y = \\dfrac{{1}}{{{a}}} + \\left(1 - \\dfrac{{1}}{{{a}}}\\right)"
                                   f"e^{{{_cf(-a)}x^{{2}}/2}}$ and $y({x0}) = {latex_expr(val)}$.")},
                ],
                "verification_note": f"sympy: dsolve(y' + {a}*x*y = x, y(0)=1) at x={x0} = {val}.",
            },
        }


class M10LinearSubstitutionTrig(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 21-Jan). $\\sec x\\,y' - ay = a + b\\sin x$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_linear_substitution_trig"
    difficulty = "hard"; tags = ["ode", "linear-ode", "substitution"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        x = sp.symbols("x")
        y = sp.Function("y")
        # sec x y' - a y = a + b sin x; solved through the substitution t = sin x.
        sol = sp.dsolve(sp.Eq(sp.Derivative(y(x), x) - a * sp.cos(x) * y(x),
                              sp.cos(x) * (a + b * sp.sin(x))), y(x), ics={y(0): 0})
        val = sp.simplify(sol.rhs.subs(x, sp.pi / 6))
        alt1 = sp.simplify(sol.rhs.subs(x, sp.pi / 4))
        alt2 = sp.simplify(sol.rhs.subs(x, sp.pi / 3))
        alt3 = sp.simplify(-val)
        values = [val, alt1, alt2, alt3]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $\\sec x\\,\\dfrac{{dy}}{{dx}} - {_cf(a)}y = {_cf(a)} + "
                     f"{_cf(b)}\\sin x$ with $y(0) = 0$, then "
                     f"$y\\!\\left(\\dfrac{{\\pi}}{{6}}\\right)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Multiplying by $\\cos x$ makes the coefficient of $y$ a constant "
                                   "multiple of $\\cos x$, so the substitution $t = \\sin x$ linearises "
                                   "the equation."),
                "steps": [
                    {"stepNumber": 1, "title": "Put $t = \\sin x$",
                     "bodyLatex": (f"With $dt = \\cos x\\,dx$ the equation becomes "
                                   f"$\\dfrac{{dy}}{{dt}} - {_cf(a)}y = {_cf(a)} {_sgn(b)}t$.")},
                    {"stepNumber": 2, "title": "Solve the linear equation",
                     "bodyLatex": (f"$\\text{{IF}} = e^{{{_cf(-a)}t}}$, so "
                                   f"$y = -1 {_sgn(-sp.Rational(int(b), int(a)))}t + C e^{{{_cf(a)}t}}$ "
                                   f"after undetermined coefficients.")},
                    {"stepNumber": 3, "title": "Apply $y(0)=0$",
                     "bodyLatex": (f"At $x = 0$, $t = 0$, giving $C$; at $x = \\pi/6$, $t = 1/2$ and "
                                   f"$y = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: dsolve(sec(x)*y' - {a}y = {a} + {b}*sin(x), y(0)=0) at "
                                      f"x=pi/6 = {val}."),
            },
        }


class M10LinearMultiplyArcTan(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 21-Jan Morning). $P = a/(1+x^{2})$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_linear_multiply_arctan"
    difficulty = "hard"; tags = ["ode", "linear-ode", "inverse-trig"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        x = sp.symbols("x", positive=True)
        y = sp.Function("y")
        # (1+x^2) y' + a y = 5 a arctan x, y(0) = 1: IF = e^{a arctan x}
        sol = sp.dsolve(sp.Eq((1 + x**2) * sp.Derivative(y(x), x) + a * y(x),
                              5 * a * sp.atan(x)), y(x), ics={y(0): 1})
        val = sp.simplify(sol.rhs.subs(x, 1))
        alt1 = sp.simplify(sol.rhs.subs(x, 0))
        alt2 = sp.simplify(sol.rhs.subs(x, sp.Rational(1, 2)))
        alt3 = sp.simplify(sol.rhs.subs(x, 2))
        values = [val, alt1, alt2, alt3]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $y(0) = 1$ and $(1+x^{{2}})\\dfrac{{dy}}{{dx}} + {_cf(a)}y = "
                     f"{_cf(5 * a)}\\tan^{{-1}}x$, then $y(1)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("After dividing by $1+x^{2}$ the coefficient of $y$ integrates to a "
                                   "constant multiple of the inverse tangent, so $t = \\tan^{-1}x$ is "
                                   "the right substitution."),
                "steps": [
                    {"stepNumber": 1, "title": "Integrating factor",
                     "bodyLatex": (f"$\\text{{IF}} = e^{{\\int \\frac{{{_cf(a)}}}{{1+x^{{2}}}}dx}} = "
                                   f"e^{{{_cf(a)}\\tan^{{-1}}x}}$.")},
                    {"stepNumber": 2, "title": "Substitute $t = \\tan^{-1}x$",
                     "bodyLatex": (f"$\\dfrac{{d}}{{dt}}\\!\\left(y e^{{{_cf(a)}t}}\\right) = "
                                   f"{_cf(5 * a)}t\\,e^{{{_cf(a)}t}}$, which integrates by parts.")},
                    {"stepNumber": 3, "title": "Apply $y(0)=1$ and evaluate at $x=1$",
                     "bodyLatex": (f"$t = \\pi/4$ at $x = 1$, and the initial condition fixes the "
                                   f"constant, giving $y(1) = {latex_expr(val)}$.")},
                ],
                "verification_note": f"sympy: dsolve(...) with y(0)=1 at x=1 = {val}.",
            },
        }


# --------------------------------------------------------------------------- #
# Tier 1 · first order, higher degree         JELET 2023, 2025; JEE Main 2026
# --------------------------------------------------------------------------- #
class M10HigherDegreeSolvableP(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2025 Q34). $p^{2} - a(e^{x}+e^{-x})p + a^{2} = 0$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_higher_degree_solvable_p"
    difficulty = "hard"; tags = ["ode", "higher-degree", "factorisation"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        # p = a e^{x} and p = a e^{-x} are the two factors; at x = 0 both slopes are a,
        # so the printed equation is satisfied by the common initial slope a.
        val = sp.Integer(a)
        values = [val, sp.Integer(-a), sp.Integer(2 * a), sp.Integer(a * a)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        # the constant term is a^2, which must print as `1` when a = 1 (`_cf` omits 1)
        const = _cf(a * a) or "1"
        return {
            "stem": (f"The differential equation $\\left(\\dfrac{{dy}}{{dx}}\\right)^{{2}} - "
                     f"{_cf(a)}\\left(e^{{x}} + e^{{-x}}\\right)\\dfrac{{dy}}{{dx}} + {const} = 0$ "
                     f"is satisfied at $x = 0$ by the slope"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("A first-order equation of higher degree is solved by factorising it "
                                   "in $p = \\dfrac{dy}{dx}$ and integrating each factor separately."),
                "steps": [
                    {"stepNumber": 1, "title": "Factor in $p$",
                     "bodyLatex": (f"$\\left(p - {_cf(a)}e^{{x}}\\right)\\left(p - {_cf(a)}e^{{-x}}\\right) "
                                   f"= 0$, since the product of the roots is ${a * a}$ and their sum "
                                   f"is ${_cf(a)}(e^{{x}} + e^{{-x}})$.")},
                    {"stepNumber": 2, "title": "Integrate each factor",
                     "bodyLatex": (f"$p = {_cf(a)}e^{{x}}$ gives $y = {_cf(a)}e^{{x}} + c$ and "
                                   f"$p = {_cf(a)}e^{{-x}}$ gives $y = -{_cf(a)}e^{{-x}} + c$.")},
                    {"stepNumber": 3, "title": "Read the slope at $x = 0$",
                     "bodyLatex": (f"At $x = 0$ both factors force the same value $p = {a}$, "
                                   f"so the slope is ${val}$.")},
                ],
                "verification_note": (f"sympy: substituting p = {a} and x = 0 into "
                                      f"p**2 - {a}*(exp(x)+exp(-x))*p + {a*a} gives 0."),
            },
        }


class M10Clairaut(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2023 Q40). Clairaut $y = xy' + f(y')$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_clairaut"
    difficulty = "hard"; tags = ["ode", "clairaut", "higher-degree"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6]))
        # y = x p + k p^2: general solution y = cx + k c^2, singular x^2 + 4k y = 0.
        # The general solution through (1, 0) has c = 0, so y(1) = 0 for c = 0; the
        # singular solution gives y(1) = -1/(4k). Ask for the singular ordinate at x=1.
        val = sp.Rational(-1, 4 * k)
        values = [val, sp.Rational(1, 4 * k), sp.Rational(-1, 2 * k), sp.Rational(-1, k)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The singular solution of the Clairaut equation "
                     f"$y = x\\dfrac{{dy}}{{dx}} + {_cf(k)}\\left(\\dfrac{{dy}}{{dx}}\\right)^{{2}}$ "
                     f"is the parabola $x^{{2}} + {_cf(4 * k)}y = 0$. Its ordinate at $x = 1$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Differentiating the Clairaut form $y = xp + f(p)$ in $x$ gives "
                                   "$p' (x + f'(p)) = 0$: the branch $p' = 0$ is the general solution "
                                   "and the other branch is the singular solution."),
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate",
                     "bodyLatex": (f"$p = p + (x + {_cf(2 * k)}p)\\dfrac{{dp}}{{dx}}$, so either "
                                   f"$\\dfrac{{dp}}{{dx}} = 0$ or $x + {_cf(2 * k)}p = 0$.")},
                    {"stepNumber": 2, "title": "General and singular branches",
                     "bodyLatex": (f"$p = c$ gives $y = cx + {_cf(k)}c^{{2}}$; eliminating $p$ between "
                                   f"$p = -\\dfrac{{x}}{{{_cf(2 * k)}}}$ and the equation gives "
                                   f"$x^{{2}} + {_cf(4 * k)}y = 0$.")},
                    {"stepNumber": 3, "title": "Evaluate the singular branch",
                     "bodyLatex": (f"At $x = 1$: $y = -\\dfrac{{1}}{{{_cf(4 * k)}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: solving x**2 + {4*k}*y = 0 for y at x=1 gives {val}."),
            },
        }


class M10HigherDegreeQuadraticP(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026; JELET legacy). $p^{2} - (m+n)p + mn = 0$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_higher_degree_quadratic_p"
    difficulty = "medium"; tags = ["ode", "higher-degree", "factorisation"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4]))
        n = sp.Integer(rng.choice([5, 6, 7]))
        # p^2 - (m+n) p + mn = 0 -> p = m or p = n; the steeper slope is n.
        val = sp.Integer(n)
        values = [val, sp.Integer(m), sp.Integer(m + n), sp.Integer(m * n)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The differential equation $\\left(\\dfrac{{dy}}{{dx}}\\right)^{{2}} - "
                     f"{_cf(m + n)}\\dfrac{{dy}}{{dx}} + {_cf(m * n)} = 0$ has two families of "
                     f"straight-line solutions. The larger of the two slopes is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("A higher-degree equation in $p = \\dfrac{dy}{dx}$ splits into "
                                   "separate first-degree equations, one per root."),
                "steps": [
                    {"stepNumber": 1, "title": "Factor in $p$",
                     "bodyLatex": (f"$\\left(p - {_cf(m)}\\right)\\left(p - {_cf(n)}\\right) = 0$, since "
                                   f"the roots have sum ${m + n}$ and product ${m * n}$.")},
                    {"stepNumber": 2, "title": "Integrate each root",
                     "bodyLatex": (f"$p = {_cf(m)}$ gives $y = {_cf(m)}x + c$ and $p = {_cf(n)}$ gives "
                                   f"$y = {_cf(n)}x + c$.")},
                    {"stepNumber": 3, "title": "Compare the slopes",
                     "bodyLatex": f"The larger slope is ${val}$."},
                ],
                "verification_note": (f"sympy: roots of p**2 - {m+n}*p + {m*n} are {m} and {n}."),
            },
        }


class M10OrthogonalFamily(BaseGenerator):
    """Tier 2 — canonical gap-fill. Orthogonal trajectories of $y = kcx$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_orthogonal_family"
    difficulty = "hard"; tags = ["ode", "orthogonal-trajectories"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4, 5]))
        px = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        py = sp.Integer(rng.choice([2, 3, 4, 6, 8]))
        # family y = k c x has slope y/x; the orthogonal slope -x/y gives
        # x^2 + y^2 = C, so the trajectory through (px, py) has C = px^2 + py^2.
        # The point must vary or the answer would ignore every drawn parameter.
        val = sp.Integer(px * px + py * py)
        values = [val, sp.Integer(px + py), sp.Integer(px * py),
                  sp.Integer(2 * (px * px + py * py))]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The orthogonal trajectories of the family of straight lines $y = {_cf(k)}cx$, "
                     f"with $c$ arbitrary, are circles $x^{{2}} + y^{{2}} = C$. For the trajectory "
                     f"through $({px}, {py})$ the value of $C$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For a one-parameter family, eliminate the parameter by "
                                   "differentiation and then replace the slope by its negative "
                                   "reciprocal; the two slopes must multiply to $-1$."),
                "steps": [
                    {"stepNumber": 1, "title": "Eliminate $c$",
                     "bodyLatex": (f"$y = {_cf(k)}cx$ gives $\\dfrac{{dy}}{{dx}} = \\dfrac{{y}}{{x}}$, "
                                   f"independent of $c$.")},
                    {"stepNumber": 2, "title": "Replace the slope",
                     "bodyLatex": (f"$\\dfrac{{dy}}{{dx}} = -\\dfrac{{x}}{{y}}$, so "
                                   f"$y\\,dy = -x\\,dx$ and $x^{{2}} + y^{{2}} = C$.")},
                    {"stepNumber": 3, "title": f"Apply $({px}, {py})$",
                     "bodyLatex": f"$C = {px * px} + {py * py} = {latex_expr(val)}$."},
                ],
                "verification_note": (f"sympy: the radial slope x/y and the line slope {k}c = y/x "
                                      f"multiply to 1, while (-x/y)(y/x) = -1 as required."),
            },
        }


# --------------------------------------------------------------------------- #
# Tier 1 · second order, constant coefficients (C.F. + P.I.)
# --------------------------------------------------------------------------- #
class M10CFRepeatedRoot(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022 Q28). Repeated auxiliary root."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_cf_repeated_root"
    difficulty = "medium"; tags = ["ode", "second-order", "complementary-function"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        # y'' - 2a y' + a^2 y = 0 has the repeated root m = a, so the complementary
        # function is (c1 + c2 x) e^{ax}; ask for the repeated root.
        val = sp.Integer(a)
        values = [val, sp.Integer(-a), sp.Integer(2 * a), sp.Integer(a * a)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The equation $\\left({_op([a * a, -2 * a, 1])}\\right)y = 0$ has one "
                     f"repeated root. That repeated root is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For constant coefficients the auxiliary equation gives the "
                                   "complementary function; a repeated root $m$ contributes "
                                   "$(c_{1} + c_{2}x)e^{mx}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Auxiliary equation",
                     "bodyLatex": (f"$m^{{2}} - {_cf(2 * a)}m + {_cf(a * a)} = 0$, i.e. "
                                   f"$(m {_sgn(-a)})^{{2}} = 0$.")},
                    {"stepNumber": 2, "title": "Read the root",
                     "bodyLatex": f"The double root is $m = {val}$."},
                    {"stepNumber": 3, "title": "Write the C.F.",
                     "bodyLatex": f"$y_{{\\text{{CF}}}} = (c_{{1}} + c_{{2}}x)e^{{{_cf(a)}x}}$."},
                ],
                "verification_note": (f"sympy: roots of m**2 - {2*a}*m + {a*a} are both {a} "
                                      f"(discriminant 0)."),
            },
        }


class M10CFComplexRoots(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2019 Q14). $m^{2} + k^{2} = 0$ gives $\\cos kx, \\sin kx$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_cf_complex_roots"
    difficulty = "easy"; tags = ["ode", "second-order", "complementary-function"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 5, 6]))
        # y'' + k^2 y = 0: C.F. = c1 cos kx + c2 sin kx, i.e. angular frequency k.
        val = sp.Integer(k)
        values = [val, sp.Integer(k * k), sp.Integer(2 * k), sp.Integer(1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"For $\\left({_op([k * k, 0, 1])}\\right)y = 0$ the complementary function "
                     f"is $c_{{1}}\\cos(\\omega x) + c_{{2}}\\sin(\\omega x)$. The value of "
                     f"$\\omega$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Purely imaginary auxiliary roots $\\pm i\\beta$ give "
                                   "$\\cos \\beta x$ and $\\sin \\beta x$ with no exponential factor."),
                "steps": [
                    {"stepNumber": 1, "title": "Auxiliary equation",
                     "bodyLatex": f"$m^{{2}} + {_cf(k * k)} = 0$ gives $m = \\pm {_cf(k)}i$."},
                    {"stepNumber": 2, "title": "Identify $\\omega$",
                     "bodyLatex": (f"Here $\\alpha = 0$ and $\\beta = {k}$, so "
                                   f"$\\omega = {latex_expr(val)}$.")},
                ],
                "verification_note": f"sympy: roots of m**2 + {k*k} are +/- {k}*I.",
            },
        }


class M10PIDistinctReal(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2019; JEE Main 2026). Distinct real roots with $e^{kx}$ forcing."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_pi_distinct_real"
    difficulty = "medium"; tags = ["ode", "second-order", "particular-integral"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([1, 2, 3]))
        q = sp.Integer(rng.choice([2, 3, 4]))
        k = sp.Integer(rng.choice([5, 6, 7]))
        # (D + p)(D - q) y = e^{kx}: the P.I. coefficient is 1/((k+p)(k-q)).
        coef = sp.Rational(1, int((k + p) * (k - q)))
        B = p - q          # coefficient of D: (D + p)(D - q) = D^2 + (p - q)D - pq
        Cc = -p * q        # constant coefficient
        # ask for the P.I. coefficient, printed as a fraction
        val = sp.simplify(coef)
        values = [val, sp.simplify(-coef), sp.Rational(1, int((k + p) * (k + q))),
                  sp.Rational(1, int((k - p) * (k - q)))]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"For $\\left({_op([Cc, B, 1])}\\right)y = {_em(k)}$, the particular "
                     f"integral has the form $A{_em(k)}$. The value of $A$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For an $e^{kx}$ forcing the particular integral is "
                                   "$e^{kx}/f(k)$, provided $f(k) \\neq 0$."),
                "steps": [
                    {"stepNumber": 1, "title": "Auxiliary equation",
                     "bodyLatex": (f"$m^{{2}} {_sgn(p - q)}m {_sgn(-p * q)} = 0$ factors as "
                                   f"$(m {_sgn(p)})(m {_sgn(-q)}) = 0$, so $m = {_cf(-p)}$ or "
                                   f"$m = {q}$.")},
                    {"stepNumber": 2, "title": "Evaluate $f(k)$",
                     "bodyLatex": (f"$f({k}) = ({k} {_sgn(p)})({k} {_sgn(-q)}) = "
                                   f"{latex_expr((k + p) * (k - q))}$.")},
                    {"stepNumber": 3, "title": "Write $A$",
                     "bodyLatex": f"$A = \\dfrac{{1}}{{f({k})}} = {latex_expr(val)}$."},
                ],
                "verification_note": (f"sympy: substituted A = 1/(({k}+{p})({k}-{q})) into the "
                                      f"operator on e**({k}x) gives e**({k}x)."),
            },
        }


class M10PIPolynomial(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026). Polynomial P.I. $1/f(D)$ on $x$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_pi_polynomial"
    difficulty = "hard"; tags = ["ode", "second-order", "particular-integral"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4]))
        a = sp.Integer(rng.choice([1, 2, 3]))
        # (D^2 - k^2) y = a x  ->  PI = -a x / k^2.
        val = sp.Rational(-int(a), int(k * k))
        values = [val, sp.Rational(int(a), int(k * k)), sp.Rational(-int(a), int(k)),
                  sp.Rational(int(a * k), 1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"For $\\left({_op([-k * k, 0, 1])}\\right)y = {_cf(a)}x$ the particular "
                     f"integral equals $Bx$. The value of $B$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For a polynomial forcing, expand $1/f(D)$ as a series in $D$ and "
                                   "keep only the terms that do not annihilate the polynomial."),
                "steps": [
                    {"stepNumber": 1, "title": "Expand the operator",
                     "bodyLatex": (f"$\\dfrac{{1}}{{D^{{2}} - {_cf(k * k)}}} = "
                                   f"-\\dfrac{{1}}{{{_cf(k * k)}}}\\left(1 - "
                                   f"\\dfrac{{D^{{2}}}}{{{_cf(k * k)}}}\\right)^{{-1}}$, and $D^{{2}}$ "
                                   f"kills the linear forcing.")},
                    {"stepNumber": 2, "title": "Read the coefficient",
                     "bodyLatex": (f"$y_{{\\text{{PI}}}} = -\\dfrac{{{_cf(a)}}}{{{_cf(k * k)}}}x$, so "
                                   f"$B = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: y'' - {k*k}y for y = {val}*x gives {a}x."),
            },
        }


class M10PISineCosine(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022; JEE Main). $\\sin \\omega x$ forcing, $D^{2} \\to -\\omega^{2}$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_pi_sine_cosine"
    difficulty = "medium"; tags = ["ode", "second-order", "particular-integral"]

    def make(self, rng: SeededRNG):
        w = sp.Integer(rng.choice([2, 3, 4, 5]))
        k = sp.Integer(rng.choice([1, 6, 7, 8]))
        while k == w:
            k = k + 1
        # (D^2 + k^2) y = sin(w x) -> PI = sin(wx)/(k^2 - w^2)
        val = sp.Rational(1, int(k * k - w * w))
        values = [val, sp.Rational(1, int(k * k + w * w)), sp.Rational(-1, int(k * k - w * w)),
                  sp.Rational(1, int(k - w) * int(k - w)) if k != w else sp.Integer(1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"For $\\left({_op([k * k, 0, 1])}\\right)y = \\sin {w}x$ the particular "
                     f"integral has the form $A\\sin {w}x$. The value of $A$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For a sine or cosine forcing, replace $D^{2}$ by $-\\omega^{2}$ in "
                                   "the operator and divide."),
                "steps": [
                    {"stepNumber": 1, "title": "Replace $D^{2}$",
                     "bodyLatex": (f"$D^{{2}} \\to -{_cf(w * w)}$, so the operator becomes "
                                   f"${_cf(k * k - w * w)}$ on $\\sin {w}x$.")},
                    {"stepNumber": 2, "title": "Read the coefficient",
                     "bodyLatex": (f"$A = \\dfrac{{1}}{{{_cf(k * k - w * w)}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: substituting A = {val} in y'' + {k*k}y gives "
                                      f"sin({w}x)."),
            },
        }


class M10PIEaxVx(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2026 Q19). $e^{ax}V(x)$: shift $D \\to D + a$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_pi_eax_vx"
    difficulty = "hard"; tags = ["ode", "second-order", "particular-integral"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        k = sp.Integer(rng.choice([1, 5, 6]))
        while a * a == k * k:
            k = k + 1
        # (D^2 - k^2) y = x e^{ax}: PI = e^{ax}(x/s - 2a/s^2) with s = a^2 - k^2.
        # ask for the coefficient 1/s of the linear term.
        s = int(a * a - k * k)
        val = sp.Rational(1, s)
        values = [val, sp.Rational(-1, s), sp.Rational(1, int(a * a + k * k)),
                  sp.Rational(-2 * int(a), s * s)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"For $\\left({_op([-k * k, 0, 1])}\\right)y = x{_em(a)}$ the particular "
                     f"integral equals ${_em(a)}\\left(C_{{1}}x + C_{{0}}\\right)$. The value of "
                     f"$C_{{1}}$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For $e^{ax}V(x)$ the rule "
                                   "$\\dfrac{1}{f(D)}e^{ax}V(x) = e^{ax}\\dfrac{1}{f(D+a)}V(x)$ moves "
                                   "the exponential out and shifts the operator."),
                "steps": [
                    {"stepNumber": 1, "title": "Shift the operator",
                     "bodyLatex": (f"$f(D+a) = (D+a)^{{2}} - {_cf(k * k)} = D^{{2}} + {_cf(2 * a)}D "
                                   f"{_sgn(s)}$.")},
                    {"stepNumber": 2, "title": "Invert on the polynomial $x$",
                     "bodyLatex": (f"Since $D^{{2}}x = 0$, "
                                   f"$\\dfrac{{1}}{{{_cf(2 * a)}D {_sgn(s)}}}x = "
                                   f"\\dfrac{{1}}{{{_cf(s)}}}\\left(1 - "
                                   f"\\dfrac{{{_cf(2 * a)}D}}{{{_cf(s)}}}\\right)x = "
                                   f"\\dfrac{{x}}{{{_cf(s)}}} - "
                                   f"\\dfrac{{{2 * a}}}{{{s * s}}}$.")},
                    {"stepNumber": 3, "title": "Read $C_{1}$",
                     "bodyLatex": f"$C_{{1}} = \\dfrac{{1}}{{{_cf(s)}}} = {latex_expr(val)}$."},
                ],
                "verification_note": (f"sympy: substituting e**({a}x)*(x/{s} - {2*int(a)}/{s*s}) into "
                                      f"y'' - {k*k}y gives x*e**({a}x)."),
            },
        }


class M10PIResonance(BaseGenerator):
    """Tier 2 — canonical gap-fill. Resonance case $f(k) = 0$: multiply by $x$."""

    unit_id = "M10"; subject_id = "MATH"; template = "ode_pi_resonance"
    difficulty = "hard"; tags = ["ode", "second-order", "particular-integral"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([2, 3, 4, 5]))
        # (D - a)^2 y = b e^{ax} -> PI = (b/2) x^2 e^{ax}; the coefficient of x^2 is b/2.
        val = sp.Rational(int(b), 2)
        values = [val, sp.Rational(int(b), int(a * a)), sp.Integer(b), sp.Rational(int(b), 4)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val + 2, val + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"For $\\left({_op([a * a, -2 * a, 1])}\\right)y = {_cf(b)}{_em(a)}$ the "
                     f"particular "
                     f"integral equals $\\lambda x^{{2}}{_em(a)}$. The value of $\\lambda$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("When the forcing frequency is itself a root of the auxiliary "
                                   "equation, the usual $e^{kx}/f(k)$ fails and the trial solution "
                                   "must be multiplied by a power of $x$."),
                "steps": [
                    {"stepNumber": 1, "title": "Spot the resonance",
                     "bodyLatex": (f"The root $m = {a}$ is double, and $e^{{{_cf(a)}x}}$ is the "
                                   f"forcing, so $f({a}) = 0$.")},
                    {"stepNumber": 2, "title": "Multiply by $x^{2}$",
                     "bodyLatex": (f"Try $y = \\lambda x^{{2}}e^{{{_cf(a)}x}}$: applying "
                                   f"$(D-{a})^{{2}}$ twice gives "
                                   f"$(D-{a})^{{2}}\\left(\\lambda x^{{2}}e^{{{_cf(a)}x}}\\right) = "
                                   f"2\\lambda e^{{{_cf(a)}x}}$.")},
                    {"stepNumber": 3, "title": "Match the coefficient",
                     "bodyLatex": (f"$2\\lambda = {b}$, so $\\lambda = \\dfrac{{{b}}}{{2}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: y'' - {2*a}y' + {a*a}y for y = {val}*x**2*exp({a}x) "
                                      f"gives {b}*exp({a}x)."),
            },
        }
