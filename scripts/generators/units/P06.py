"""P06 · Elasticity — SymPy-verified procedural generators.

Hooke's law (F=YAL/L0), Young's modulus (Y=FL0/(AΔL)), stress (σ=F/A),
and strain (ε=ΔL/L0).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class P06HookeForce(BaseGenerator):
    unit_id = "P06"; subject_id = "PHYS"; template = "elas_hooke_force"
    difficulty = "medium"; tags = ["elasticity", "hooke"]

    def make(self, rng: SeededRNG):
        Y = sp.Integer(rng.choice([2, 4, 5]))
        A = sp.Integer(rng.choice([2, 3]))
        L0 = sp.Integer(rng.choice([2, 3, 4]))
        delta = sp.Integer(rng.choice([1, 2]))
        F = sp.simplify(Y * A * delta / L0)
        values = [F, Y * A / L0, F / 2, F + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [F, F + 1, F - 1, F + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A wire has Young's modulus $Y={Y}$, cross-section $A={A}$, length $L_0={L0}$ "
                f"and is stretched by $\\Delta L={delta}$. The restoring force $F$ is (take all lengths in metres and forces in newtons)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$F=\\dfrac{YA\\Delta L}{L_0}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply F = YAΔL/L0",
                     "bodyLatex": f"$F = \\frac{{{Y}\\cdot{A}\\cdot{delta}}}{{{L0}}} = {latex_expr(F)}$."},
                ],
                "verification_note": f"sympy: F = Y*A*dL/L0 = {F}.",
            },
        }


class P06YoungModulus(BaseGenerator):
    unit_id = "P06"; subject_id = "PHYS"; template = "elas_young"
    difficulty = "medium"; tags = ["elasticity", "young"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([10, 20, 30, 40]))
        L0 = sp.Integer(rng.choice([2, 4]))
        A = sp.Integer(rng.choice([2, 4]))
        delta = sp.Integer(rng.choice([1, 2]))
        Y = sp.simplify(F * L0 / (A * delta))
        values = [Y, F * L0 / (A * delta * 2), Y / 2, Y + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Y, Y + 1, Y - 1, Y + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A wire of length $L_0={L0}$ and area $A={A}$ is stretched by $\\Delta L={delta}$ "
                f"under a load $F={F}$. Young's modulus $Y$ is (take all lengths in metres and forces in newtons)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$Y=\\dfrac{FL_0}{A\\Delta L}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Y = FL0/(AΔL)",
                     "bodyLatex": f"$Y = \\frac{{{F}\\cdot{L0}}}{{{A}\\cdot{delta}}} = {latex_expr(Y)}$."},
                ],
                "verification_note": f"sympy: Y = F*L0/(A*dL) = {Y}.",
            },
        }


class P06Stress(BaseGenerator):
    unit_id = "P06"; subject_id = "PHYS"; template = "elas_stress"
    difficulty = "easy"; tags = ["elasticity", "stress"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([10, 20, 30, 40, 50]))
        A = sp.Integer(rng.choice([2, 4, 5]))
        sig = sp.simplify(F / A)
        values = [sig, F * A, F - A, sig + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [sig, sig + 1, sig - 1, sig + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A force $F={F}\\,\\text{{N}}$ acts on a cross-section $A={A}\\,\\text{{m}}^2$. The stress $\\sigma$ is (take all lengths in metres and forces in newtons)",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\sigma=\\dfrac{F}{A}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply σ = F/A",
                     "bodyLatex": f"$\\sigma = \\frac{{{F}}}{{{A}}} = {latex_expr(sig)}\\,\\text{{N/m}}^2$."},
                ],
                "verification_note": f"sympy: stress = F/A = {sig}.",
            },
        }


class P06Strain(BaseGenerator):
    unit_id = "P06"; subject_id = "PHYS"; template = "elas_strain"
    difficulty = "easy"; tags = ["elasticity", "strain"]

    def make(self, rng: SeededRNG):
        L0 = sp.Integer(rng.choice([10, 20, 30, 40]))
        delta = sp.Integer(rng.choice([2, 5, 10]))
        eps = sp.simplify(delta / L0)
        values = [eps, L0 / delta, eps + sp.Rational(1, 100), eps + sp.Rational(1, 200)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [eps, eps + sp.Rational(1, 100), eps + sp.Rational(1, 200), eps + sp.Rational(1, 50)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A wire of original length $L_0={L0}$ is stretched to a change $\\Delta L={delta}$. "
                f"The longitudinal strain $\\varepsilon$ is (take all lengths in metres and forces in newtons)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\varepsilon=\\dfrac{\\Delta L}{L_0}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply ε = ΔL/L0",
                     "bodyLatex": f"$\\varepsilon = \\frac{{{delta}}}{{{L0}}} = {latex_expr(eps)}$."},
                ],
                "verification_note": f"sympy: strain = dL/L0 = {eps}.",
            },
        }
