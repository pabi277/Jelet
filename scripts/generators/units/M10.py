"""M10 · Ordinary Differential Equations — SymPy-verified procedural generators.

Solutions of first-order ODEs with an initial condition, evaluated at a point.
All integrands are polynomial so the answers are exact rationals.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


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
