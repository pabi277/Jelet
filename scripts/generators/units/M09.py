"""M09 · Integral Calculus — SymPy-verified procedural generators.

Definite integrals of linear, constant, and quadratic integrands. All answers are
exact rationals derived with sympy.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M09DefiniteLinear(BaseGenerator):
    unit_id = "M09"; subject_id = "MATH"; template = "integral_linear"
    difficulty = "medium"; tags = ["integral-calculus", "definite-integral"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        x0 = sp.Integer(rng.choice([1, 2, 3, 4]))
        x = sp.symbols("x")
        val = sp.simplify(sp.integrate(a * x, (x, 0, x0)))
        values = [val, a * x0, a * x0**2, val + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The value of $\\int_0^{{x_0}} a x\\,dx$ with $a={a}$, $x_0={x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\int_0^{x_0} a x\\,dx = a\\dfrac{x_0^2}{2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Integrate and evaluate",
                     "bodyLatex": f"$\\int_0^{{{x0}}} {a} x\\,dx = {a}\\cdot\\frac{{{x0}^2}}{{2}} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: integral = a*x0^2/2 = {val}.",
            },
        }


class M09DefiniteConstant(BaseGenerator):
    unit_id = "M09"; subject_id = "MATH"; template = "integral_constant"
    difficulty = "easy"; tags = ["integral-calculus", "definite-integral"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4, 5]))
        x0 = sp.Integer(rng.choice([1, 2, 3]))
        val = sp.simplify(sp.integrate(a, (sp.symbols("x"), 0, x0)))
        values = [val, a, x0, val + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The value of $\\int_0^{{x_0}} a\\,dx$ with $a={a}$, $x_0={x0}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\int_0^{x_0} a\\,dx = a x_0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Integrate the constant",
                     "bodyLatex": f"$\\int_0^{{{x0}}} {a}\\,dx = {a}\\cdot{x0} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: integral = a*x0 = {val}.",
            },
        }


class M09DefiniteQuadratic(BaseGenerator):
    unit_id = "M09"; subject_id = "MATH"; template = "integral_quadratic"
    difficulty = "medium"; tags = ["integral-calculus", "definite-integral"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        x0 = sp.Integer(rng.choice([1, 2, 3, 4]))
        x = sp.symbols("x")
        val = sp.simplify(sp.integrate(a * x**2, (x, 0, x0)))
        values = [val, a * x0**2, a * x0**3, val + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The value of $\\int_0^{{x_0}} a x^2\\,dx$ with $a={a}$, $x_0={x0}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\int_0^{x_0} a x^2\\,dx = a\\dfrac{x_0^3}{3}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Power rule",
                     "bodyLatex": f"$\\int_0^{{{x0}}} {a} x^2\\,dx = {a}\\cdot\\frac{{{x0}^3}}{{3}} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: integral = a*x0^3/3 = {val}.",
            },
        }


class M09DefiniteBetween(BaseGenerator):
    unit_id = "M09"; subject_id = "MATH"; template = "integral_between"
    difficulty = "medium"; tags = ["integral-calculus", "definite-integral"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        x1 = sp.Integer(rng.choice([1, 2]))
        x2 = sp.Integer(x1 + sp.Integer(rng.choice([1, 2])))
        x = sp.symbols("x")
        val = sp.simplify(sp.integrate(a * x, (x, x1, x2)))
        values = [val, a * (x2 - x1), a * (x2**2 - x1**2), val + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The value of $\\int_{{x_1}}^{{x_2}} a x\\,dx$ with $a={a}$, $x_1={x1}$, "
                f"$x_2={x2}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\int_{x_1}^{x_2} a x\\,dx = \\dfrac{a}{2}(x_2^2-x_1^2)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate between limits",
                     "bodyLatex": f"$\\int_{{{x1}}}^{{{x2}}} {a} x\\,dx = \\frac{{a}}{{2}}({x2}^2-{x1}^2) = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: integral = a/2*(x2^2-x1^2) = {val}.",
            },
        }
