"""P03 · Laws of Motion — SymPy-verified procedural generators.

Net force (F=ma), acceleration (a=F/m), weight (W=mg), and friction (f=μmg).
g = 10 m/s² throughout so answers are clean integers.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr

G = sp.Integer(10)


class P03NetForce(BaseGenerator):
    unit_id = "P03"; subject_id = "PHYS"; template = "lnm_net_force"
    difficulty = "easy"; tags = ["laws-of-motion", "force"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        a = sp.Integer(rng.choice([2, 3, 4, 5]))
        F = sp.simplify(m * a)
        values = [F, m + a, m + a + 1, F + 2]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [F, F + 1, F - 1, F + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ accelerates at $a={a}\\,\\text{{m/s}}^2$. "
                f"The net force $F$ acting on it is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Newton's second law: $F=ma$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply F = ma",
                     "bodyLatex": f"$F = {m}\\cdot{a} = {latex_expr(F)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: F = m*a = {F}.",
            },
        }


class P03Acceleration(BaseGenerator):
    unit_id = "P03"; subject_id = "PHYS"; template = "lnm_acceleration"
    difficulty = "easy"; tags = ["laws-of-motion", "force"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([10, 20, 30, 40, 50, 60]))
        m = sp.Integer(rng.choice([2, 4, 5]))
        a = sp.simplify(F / m)
        values = [a, F * m, F - m, a + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [a, a + 1, a - 1, a + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A net force $F={F}\\,\\text{{N}}$ acts on a body of mass $m={m}\\,\\text{{kg}}$. "
                f"The acceleration $a$ produced is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$a=\\dfrac{F}{m}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply a = F/m",
                     "bodyLatex": f"$a = \\frac{{{F}}}{{{m}}} = {latex_expr(a)}\\,\\text{{m/s}}^2$."},
                ],
                "verification_note": f"sympy: a = F/m = {a}.",
            },
        }


class P03Weight(BaseGenerator):
    unit_id = "P03"; subject_id = "PHYS"; template = "lnm_weight"
    difficulty = "easy"; tags = ["laws-of-motion", "gravity"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        W = sp.simplify(m * G)
        values = [W, m, m * 5, W + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [W, W + 1, W - 1, W + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The weight of a body of mass $m={m}\\,\\text{{kg}}$ with $g=10\\,\\text{{m/s}}^2$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$W=mg$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply W = mg",
                     "bodyLatex": f"$W = {m}\\cdot 10 = {latex_expr(W)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: W = m*g = {W}.",
            },
        }


class P03Friction(BaseGenerator):
    unit_id = "P03"; subject_id = "PHYS"; template = "lnm_friction"
    difficulty = "medium"; tags = ["laws-of-motion", "friction"]

    def make(self, rng: SeededRNG):
        mu = rng.choice([sp.Rational(1, 5), sp.Rational(3, 10), sp.Rational(2, 5), sp.Rational(1, 2)])
        m = sp.Integer(rng.choice([2, 4, 5, 6]))
        f = sp.simplify(mu * m * G)
        values = [f, mu * m, m * G, f + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [f, f + 1, f - 1, f + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ rests on a surface with coefficient of "
                f"friction $\\mu={float(mu)}$ and $g=10\\,\\text{{m/s}}^2$. The limiting friction $f$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$f=\\mu N=\\mu mg$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply f = μmg",
                     "bodyLatex": f"$f = {latex_expr(mu)}\\cdot{m}\\cdot 10 = {latex_expr(f)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: f = mu*m*g = {f}.",
            },
        }
