"""P09 · Thermal Expansion of Solids — SymPy-verified procedural generators.

Linear / area / volume expansion (beta≈2α, gamma≈3α) and pendulum-clock error from
length change. All coefficients use exact rational forms so answers are clean fractions.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class P09Linear(BaseGenerator):
    unit_id = "P09"; subject_id = "PHYS"; template = "linear_expansion"
    difficulty = "easy"; tags = ["thermal-expansion", "linear"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([11, 12, 13]))        # alpha = p x 10^-6 /K
        L0 = sp.Integer(rng.choice([100, 200, 300]))    # cm
        dT = sp.Integer(rng.choice([20, 30, 50]))       # K
        alpha = sp.Rational(p, 10**6)
        dL = sp.simplify(alpha * L0 * dT)               # cm
        values = [dL, 2 * dL, dL / 2, 3 * dL]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A rod of length $L_0={L0}\\,\\text{{cm}}$ is heated by $\\Delta T={dT}\\,\\text{{K}}$. If its coefficient of "
                f"linear expansion is $\\alpha = {p}\\times 10^{{-6}}\\,\\text{{K}}^{{-1}}$, the increase in length "
                f"(in cm) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Linear expansion: $\\Delta L = \\alpha L_0 \\Delta T$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the formula", "bodyLatex": f"$\\Delta L = {latex_expr(alpha)}\\cdot {L0} \\cdot {dT} = {latex_expr(dL)}\\,\\text{{cm}}$."},
                ],
                "verification_note": f"sympy: dL = alpha*L0*dT = {dL} cm.",
            },
        }


class P09Area(BaseGenerator):
    unit_id = "P09"; subject_id = "PHYS"; template = "area_expansion"
    difficulty = "medium"; tags = ["thermal-expansion", "area"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([11, 12, 13]))
        A0 = sp.Integer(rng.choice([100, 200]))
        dT = sp.Integer(rng.choice([20, 40, 50]))
        alpha = sp.Rational(p, 10**6)
        dA = sp.simplify(2 * alpha * A0 * dT)
        values = [dA, alpha * A0 * dT, 3 * alpha * A0 * dT, 2 * dA]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A metal sheet of area $A_0={A0}\\,\\text{{cm}}^2$ is heated by $\\Delta T={dT}\\,\\text{{K}}$ with "
                f"$\\alpha = {p}\\times 10^{{-6}}\\,\\text{{K}}^{{-1}}$. Its increase in area, $\\Delta A \\approx 2\\alpha A_0 \\Delta T$, is (in cm²)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Area expansion coefficient $\\beta \\approx 2\\alpha$, so $\\Delta A = 2\\alpha A_0 \\Delta T$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the formula", "bodyLatex": f"$\\Delta A = 2\\cdot{latex_expr(alpha)}\\cdot{A0}\\cdot{dT} = {latex_expr(dA)}\\,\\text{{cm}}^2$."},
                ],
                "verification_note": f"sympy: dA = 2*alpha*A0*dT = {dA}.",
            },
        }


class P09Volume(BaseGenerator):
    unit_id = "P09"; subject_id = "PHYS"; template = "volume_expansion"
    difficulty = "medium"; tags = ["thermal-expansion", "volume"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([11, 12, 13]))
        V0 = sp.Integer(rng.choice([100, 200]))
        dT = sp.Integer(rng.choice([20, 40, 50]))
        alpha = sp.Rational(p, 10**6)
        dV = sp.simplify(3 * alpha * V0 * dT)
        values = [dV, alpha * V0 * dT, 2 * alpha * V0 * dT, dV / 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A solid block of volume $V_0={V0}\\,\\text{{cm}}^3$ is heated by $\\Delta T={dT}\\,\\text{{K}}$ with "
                f"$\\alpha = {p}\\times 10^{{-6}}\\,\\text{{K}}^{{-1}}$. Its increase in volume, $\\Delta V \\approx 3\\alpha V_0 \\Delta T$, is (in cm³)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Volume expansion coefficient $\\gamma \\approx 3\\alpha$, so $\\Delta V = 3\\alpha V_0 \\Delta T$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the formula", "bodyLatex": f"$\\Delta V = 3\\cdot{latex_expr(alpha)}\\cdot{V0}\\cdot{dT} = {latex_expr(dV)}\\,\\text{{cm}}^3$."},
                ],
                "verification_note": f"sympy: dV = 3*alpha*V0*dT = {dV}.",
            },
        }


class P09PendulumError(BaseGenerator):
    unit_id = "P09"; subject_id = "PHYS"; template = "pendulum_error"
    difficulty = "hard"; tags = ["thermal-expansion", "pendulum", "clock-error"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([11, 12, 13, 14]))
        dT = sp.Integer(rng.choice([10, 20, 40]))
        alpha = sp.Rational(p, 10**6)
        frac = sp.simplify(alpha * dT / 2)         # fractional change in time period T
        values = [frac, alpha * dT, 2 * alpha * dT, alpha * dT / 4]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A pendulum clock's rod has $\\alpha = {p}\\times 10^{{-6}}\\,\\text{{K}}^{{-1}}$. If the temperature rises by "
                f"$\\Delta T={dT}\\,\\text{{K}}$, the fractional change in its time period "
                f"$(\\Delta T_{{\\text{{period}}}}/T \\approx \\tfrac{1}{2}\\alpha\\Delta T)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$T \\propto \\sqrt{L}$, so $\\Delta T/T = \\tfrac12 \\Delta L/L = \\tfrac12 \\alpha \\Delta T$.",
                "steps": [
                    {"stepNumber": 1, "title": "Length change", "bodyLatex": f"$\\dfrac{{\\Delta L}}{{L}} = \\alpha \\Delta T = {latex_expr(alpha)}\\cdot{dT}$."},
                    {"stepNumber": 2, "title": "Period change", "bodyLatex": f"$\\dfrac{{\\Delta T_{{p}}}}{{T}} = \\tfrac{{1}}{{2}}\\alpha \\Delta T = {latex_expr(frac)}$."},
                ],
                "verification_note": f"sympy: frac = alpha*dT/2 = {frac}.",
            },
        }
