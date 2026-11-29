"""M07 · Application of Derivative — SymPy-verified procedural generators.

Maximum value of a downward parabola, rate of change, minimiser x-coordinate,
and normal slope.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M07MaxValue(BaseGenerator):
    unit_id = "M07"; subject_id = "MATH"; template = "max_value"
    difficulty = "medium"; tags = ["application-of-derivative", "maxima"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([2, 3, 4, 6]))
        # f(x) = -a x^2 + b x ; vertex at x = b/(2a), max = b^2/(4a)
        maxv = sp.simplify(b**2 / (4 * a))
        values = [maxv, b**2 / (2 * a), -maxv, b**2 / a]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [maxv, maxv + 1, maxv - 1, maxv + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $f(x)=-{a}x^{{2}}+{b}x$ with $a={a}$, $b={b}$, the maximum value of $f(x)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For a downward parabola $-ax^2+bx$, the maximum is $\\dfrac{b^2}{4a}$ at $x=\\dfrac{b}{2a}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Vertex maximum",
                     "bodyLatex": "Max $= \\frac{b^2}{4a} = \\frac{" + str(b**2) + "}{4\\cdot" + str(a) + "} = " + latex_expr(maxv) + "$."},
                ],
                "verification_note": f"sympy: max = b^2/(4a) = {maxv}.",
            },
        }


class M07RateOfChange(BaseGenerator):
    unit_id = "M07"; subject_id = "MATH"; template = "rate_of_change"
    difficulty = "easy"; tags = ["application-of-derivative", "rate-of-change"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        x0 = sp.Integer(rng.choice([1, 2, 3]))
        x = sp.symbols("x")
        f = a * x**2 + b * x
        roc = sp.simplify(sp.diff(f, x).subs(x, x0))
        values = [roc, -roc, roc + 1, a * x0 + b]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [roc, roc + 1, roc - 1, roc + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The rate of change of $f(x)={a}x^{{2}}+{b}x$ at $x=x_0$ with $a={a}$, $b={b}$, "
                f"$x_0={x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Rate of change $=f'(x_0)=2ax_0+b$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate the derivative",
                     "bodyLatex": f"$f'(x_0) = 2\\cdot{a}\\cdot{x0} + {b} = {latex_expr(roc)}$."},
                ],
                "verification_note": f"sympy: rate = 2*a*x0 + b = {roc}.",
            },
        }


class M07MinimizerX(BaseGenerator):
    unit_id = "M07"; subject_id = "MATH"; template = "minimizer_x"
    difficulty = "medium"; tags = ["application-of-derivative", "minima"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4, 5]))
        b = sp.Integer(rng.choice([2, 4, 6, 8, 10]))
        # f(x) = a x^2 + b x ; minimiser at x = -b/(2a)
        xstar = sp.simplify(-sp.Rational(b, 2 * a))
        values = [xstar, sp.Rational(b, 2 * a), -xstar, sp.Rational(b, a)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [xstar, xstar + 1, xstar - 1, xstar + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $f(x)={a}x^{{2}}+{b}x$ with $a={a}$, $b={b}$, the $x$-coordinate at which "
                f"$f(x)$ is minimum is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Minimiser of $ax^2+bx$ is at $x=-\\dfrac{b}{2a}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Set derivative to zero",
                     "bodyLatex": f"$f'(x)=2ax+b=0 \\Rightarrow x = -\\frac{{b}}{{2a}} = -\\frac{{{b}}}{{2\\cdot{a}}} = {latex_expr(xstar)}$."},
                ],
                "verification_note": f"sympy: x* = -b/(2a) = {xstar}.",
            },
        }


class M07NormalSlope(BaseGenerator):
    unit_id = "M07"; subject_id = "MATH"; template = "normal_slope"
    difficulty = "hard"; tags = ["application-of-derivative", "normal"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        x0 = sp.Integer(rng.choice([1, 2, 3]))
        x = sp.symbols("x")
        f = a * x**2 + b * x
        tangent = sp.simplify(sp.diff(f, x).subs(x, x0))
        if tangent == 0:
            raise AssertionError("normal: zero tangent slope")
        normal = sp.simplify(-1 / tangent)
        values = [normal, tangent, -tangent, 1 / tangent]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [normal, normal + 1, normal - 1, normal + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The slope of the normal to $y={a}x^{{2}}+{b}x$ at $x=x_0$ with $a={a}$, $b={b}$, "
                f"$x_0={x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Normal slope $=-\\dfrac{1}{f'(x_0)}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Tangent then normal",
                     "bodyLatex": f"$f'({x0}) = 2\\cdot{a}\\cdot{x0} + {b} = {latex_expr(tangent)}$; normal slope $= -\\frac{{1}}{{{latex_expr(tangent)}}} = {latex_expr(normal)}$."},
                ],
                "verification_note": f"sympy: normal slope = -1/f'(x0) = {normal}.",
            },
        }
