"""P08 · Fluid Mechanics / Hydrostatics — SymPy-verified procedural generators.

Archimedes upthrust (F=ρVg), pressure (P=F/A), hydraulic lift (F2=F1·A2/A1),
and Bernoulli speed from height (v=√(2gh)).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr

G = sp.Integer(10)


class P08Upthrust(BaseGenerator):
    unit_id = "P08"; subject_id = "PHYS"; template = "flu_upthrust"
    difficulty = "medium"; tags = ["fluids", "archimedes"]

    def make(self, rng: SeededRNG):
        rho = sp.Integer(rng.choice([1, 2, 3, 4]))
        V = sp.Integer(rng.choice([1, 2, 3, 4]))
        F = sp.simplify(rho * V * G)
        values = [F, rho * V, F / 2, F + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [F, F + 1, F - 1, F + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body displaces a volume $V={V}\\,\\text{{m}}^3$ of a liquid of density "
                f"$\\rho={rho}$ with $g=10$. The upthrust $F$ is (SI units; take g = 10 where the formula uses it)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$F=\\rho V g$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply F = ρVg",
                     "bodyLatex": f"$F = {rho}\\cdot{V}\\cdot 10 = {latex_expr(F)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: F = rho*V*g = {F}.",
            },
        }


class P08Pressure(BaseGenerator):
    unit_id = "P08"; subject_id = "PHYS"; template = "flu_pressure"
    difficulty = "easy"; tags = ["fluids", "pressure"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([10, 20, 30, 40, 50]))
        A = sp.Integer(rng.choice([2, 4, 5]))
        P = sp.simplify(F / A)
        values = [P, F * A, F - A, P + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [P, P + 1, P - 1, P + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A force $F={F}\\,\\text{{N}}$ acts on an area $A={A}\\,\\text{{m}}^2$. The pressure $P$ is (SI units; take g = 10 where the formula uses it)",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$P=\\dfrac{F}{A}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply P = F/A",
                     "bodyLatex": f"$P = \\frac{{{F}}}{{{A}}} = {latex_expr(P)}\\,\\text{{Pa}}$."},
                ],
                "verification_note": f"sympy: P = F/A = {P}.",
            },
        }


class P08Hydraulic(BaseGenerator):
    unit_id = "P08"; subject_id = "PHYS"; template = "flu_hydraulic"
    difficulty = "medium"; tags = ["fluids", "hydraulic"]

    def make(self, rng: SeededRNG):
        F1 = sp.Integer(rng.choice([10, 20, 30, 40]))
        A1 = sp.Integer(rng.choice([2, 4]))
        A2 = sp.Integer(rng.choice([2, 4, 8]))
        F2 = sp.simplify(F1 * A2 / A1)
        values = [F2, F1 * A2, F2 / 2, F2 + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [F2, F2 + 1, F2 - 1, F2 + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"In a hydraulic lift, a small force $F_1={F1}$ acts on area $A_1={A1}$. The larger "
                f"piston has area $A_2={A2}$. The force $F_2$ on it is (SI units; take g = 10 where the formula uses it)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$F_2=F_1\\dfrac{A_2}{A_1}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply F2 = F1·A2/A1",
                     "bodyLatex": f"$F_2 = {F1}\\cdot\\frac{{{A2}}}{{{A1}}} = {latex_expr(F2)}$."},
                ],
                "verification_note": f"sympy: F2 = F1*A2/A1 = {F2}.",
            },
        }


class P08BernoulliSpeed(BaseGenerator):
    unit_id = "P08"; subject_id = "PHYS"; template = "flu_bernoulli_speed"
    difficulty = "hard"; tags = ["fluids", "bernoulli"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]))
        v = sp.simplify(sp.sqrt(2 * G * h))
        values = [v, sp.sqrt(G * h), v * 2, sp.sqrt(2 * h)]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [v, v + 1, v - 1, v + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A liquid falls through a height $h={h}\\,\\text{{m}}$ with $g=10\\,\\text{{m/s}}^2$. "
                f"The speed $v$ gained is (SI units; take g = 10 where the formula uses it)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$v=\\sqrt{2gh}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply v = √(2gh)",
                     "bodyLatex": f"$v = \\sqrt{{2\\cdot 10\\cdot{h}}} = {latex_expr(v)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: v = sqrt(2*g*h) = {v}.",
            },
        }
