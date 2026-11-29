"""M06 · Differential Calculus — SymPy-verified procedural generators.

First derivative at a point, second derivative, a tangent slope, and a limit that
resolves to a derivative value.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M06DerivativeValue(BaseGenerator):
    unit_id = "M06"; subject_id = "MATH"; template = "derivative_value"
    difficulty = "medium"; tags = ["differential-calculus", "derivative"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2]))
        x0 = sp.Integer(rng.choice([1, 2]))
        x = sp.symbols("x")
        f = a * x**2 + b * x + c
        fp = sp.diff(f, x)
        val = sp.simplify(fp.subs(x, x0))
        values = [val, 2 * a * x0 - b, -val, a * x0 + b]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $f(x)={a}x^{{2}}+{b}x+{c}$ with $a={a}$, $b={b}$, $c={c}$, the value of "
                f"$f'(x)$ at $x=x_0$ with $x_0={x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$f'(x)=2ax+b$, so $f'(x_0)=2ax_0+b$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate and evaluate",
                     "bodyLatex": f"$f'(x) = 2 a x + b = 2\\cdot{a}\\cdot x + {b}$; at $x={x0}$: $f'({x0}) = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: f'(x0) = 2*a*x0 + b = {val}.",
            },
        }


class M06SecondDerivative(BaseGenerator):
    unit_id = "M06"; subject_id = "MATH"; template = "second_derivative"
    difficulty = "medium"; tags = ["differential-calculus", "second-derivative"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        x0 = sp.Integer(rng.choice([1, 2]))
        x = sp.symbols("x")
        f = a * x**3 + b * x**2 + c * x
        fpp = sp.diff(f, x, 2)
        val = sp.simplify(fpp.subs(x, x0))
        values = [val, 6 * a * x0 + b, -val, 3 * a * x0**2 + b]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $f(x)={a}x^{{3}}+{b}x^{{2}}+{c}x$ with $a={a}$, $b={b}$, $c={c}$, the value of "
                f"$f''(x)$ at $x=x_0$ with $x_0={x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$f''(x)=6ax+2b$, so $f''(x_0)=6ax_0+2b$.",
                "steps": [
                    {"stepNumber": 1, "title": "Second derivative",
                     "bodyLatex": f"$f''(x) = 6 a x + 2 b$; at $x={x0}$: $f''({x0}) = 6\\cdot{a}\\cdot{x0} + 2\\cdot{b} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: f''(x0) = 6*a*x0 + 2*b = {val}.",
            },
        }


class M06TangentSlope(BaseGenerator):
    unit_id = "M06"; subject_id = "MATH"; template = "tangent_slope"
    difficulty = "medium"; tags = ["differential-calculus", "tangent"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2]))
        x0 = sp.Integer(rng.choice([1, 2]))
        x = sp.symbols("x")
        f = a * x**2 + b * x
        slope = sp.simplify(sp.diff(f, x).subs(x, x0))
        values = [slope, -slope, slope + 1, a * x0]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [slope, slope + 1, slope - 1, slope + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The slope of the tangent to $y={a}x^{{2}}+{b}x$ at $x=x_0$ with $a={a}$, "
                f"$b={b}$, $x_0={x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Tangent slope $=\\dfrac{dy}{dx}\\big|_{x=x_0}=2ax_0+b$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate",
                     "bodyLatex": f"$\\frac{{dy}}{{dx}} = 2 a x + b$; at $x={x0}$: slope $= 2\\cdot{a}\\cdot{x0} + {b} = {latex_expr(slope)}$."},
                ],
                "verification_note": f"sympy: tangent slope = 2*a*x0 + b = {slope}.",
            },
        }


class M06LimitValue(BaseGenerator):
    unit_id = "M06"; subject_id = "MATH"; template = "limit_value"
    difficulty = "medium"; tags = ["differential-calculus", "limits"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        x = sp.symbols("x")
        aa = sp.Integer(a)
        expr = (x**2 - aa**2) / (x - aa)
        lim = sp.simplify(sp.limit(expr, x, aa))
        values = [lim, 2 * aa, -lim, aa]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [lim, lim + 1, lim - 1, lim + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The value of $\\lim_{{x\\to {a}}}\\dfrac{{x^2-{a}^2}}{{x-{a}}}$ with $a={a}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\lim_{x\\to a}\\dfrac{x^2-a^2}{x-a}=\\lim_{x\\to a}(x+a)=2a$.",
                "steps": [
                    {"stepNumber": 1, "title": "Factor and cancel",
                     "bodyLatex": f"$\\dfrac{{x^2-{a}^2}}{{x-{a}}} = x+{a}$; as $x\\to {a}$, the limit is $2\\cdot{a} = {latex_expr(lim)}$."},
                ],
                "verification_note": f"sympy: limit = 2*a = {lim}.",
            },
        }
