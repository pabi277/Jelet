"""C08 · Organic Chemistry — SymPy-verified procedural generators.

Degree of unsaturation (DoU), hydrogen count for alkanes (2n+2),
CO₂ produced from complete combustion (n per C), and molecular mass
from the molecular formula.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class C08DegreeUnsaturation(BaseGenerator):
    unit_id = "C08"; subject_id = "CHEM"; template = "org_dou"
    difficulty = "medium"; tags = ["organic", "dou"]

    def make(self, rng: SeededRNG):
        C = sp.Integer(rng.choice([3, 4, 5, 6]))
        # pick a non-negative integer DoU, then derive a valid H = 2C+2-2·DoU
        dou = sp.Integer(rng.choice([0, 1, 2, 3]))
        H = sp.simplify(2 * C + 2 - 2 * dou)
        values = [dou, C, dou / 2, dou + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [dou, dou + 1, dou - 1, dou + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A hydrocarbon has the molecular formula $C_{{{C}}}H_{{{H}}}$. "
                f"The degree of unsaturation is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\text{{DoU}}=\\dfrac{2C+2-H}{2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply DoU = (2C+2−H)/2",
                     "bodyLatex": f"$\\text{{DoU}} = \\frac{{2\\cdot{C}+2-{H}}}{{2}} = {latex_expr(dou)}$."},
                ],
                "verification_note": f"sympy: DoU = (2C+2-H)/2 = {dou}.",
            },
        }


class C08AlkaneHydrogens(BaseGenerator):
    unit_id = "C08"; subject_id = "CHEM"; template = "org_alkane_h"
    difficulty = "easy"; tags = ["organic", "alkane"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([3, 4, 5, 6, 7, 8, 9, 10, 11, 12]))
        H = sp.simplify(2 * n + 2)
        values = [H, 2 * n, H / 2, H + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [H, H + 1, H - 1, H + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"An alkane has $n={n}$ carbon atoms. The number of hydrogen atoms in $C_{{{n}}}H_{{2n+2}}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\text{{H}}=2n+2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply H = 2n+2",
                     "bodyLatex": f"$\\text{{H}} = 2\\cdot{n}+2 = {latex_expr(H)}$."},
                ],
                "verification_note": f"sympy: H = 2n+2 = {H}.",
            },
        }


class C08CombustionCO2(BaseGenerator):
    unit_id = "C08"; subject_id = "CHEM"; template = "org_combustion_co2"
    difficulty = "easy"; tags = ["organic", "combustion"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        molecules = sp.Integer(rng.choice([2, 3, 4]))
        co2 = sp.simplify(n * molecules)
        values = [co2, n + molecules, co2 / 2, co2 + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [co2, co2 + 1, co2 - 1, co2 + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Complete combustion of $m={molecules}$ molecules of a hydrocarbon with $n={n}$ "
                f"carbon atoms per molecule produces how many $CO_2$ molecules?"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$CO_2=\\text{{C per molecule}}\\times\\text{{molecules}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply CO₂ = C × molecules",
                     "bodyLatex": f"$CO_2 = {n}\\cdot{molecules} = {latex_expr(co2)}$."},
                ],
                "verification_note": f"sympy: CO2 = C*molecules = {co2}.",
            },
        }


class C08MolecularMass(BaseGenerator):
    unit_id = "C08"; subject_id = "CHEM"; template = "org_molar_mass"
    difficulty = "easy"; tags = ["organic", "molar-mass"]

    def make(self, rng: SeededRNG):
        C = sp.Integer(rng.choice([2, 3, 4, 5]))
        # valid hydrocarbon H (even, <= 2C+2) via a non-negative DoU
        dou = sp.Integer(rng.choice([0, 1, 2, 3]))
        H = sp.simplify(2 * C + 2 - 2 * dou)
        O = sp.Integer(rng.choice([1, 2]))
        # approximate atomic masses: C=12, H=1, O=16
        MM = sp.simplify(12 * C + H + 16 * O)
        # Hill-system formula: C, H, then O — omit the subscript when it is 1
        formula = f"C_{{{C}}}H_{{{H}}}" + ("O" if O == 1 else f"O_{{{O}}}")
        values = [MM, 12 * C, MM / 2, MM + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [MM, MM + 1, MM - 1, MM + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A compound has the molecular formula ${formula}$. Using atomic masses "
                f"$C=12$, $H=1$, $O=16$, the molecular mass is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$MM=12C+H+16O$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply MM = 12C + H + 16O",
                     "bodyLatex": f"$MM = 12\\cdot{C} + {H} + 16\\cdot{O} = {latex_expr(MM)}$."},
                ],
                "verification_note": f"sympy: MM = 12C+H+16O = {MM}.",
            },
        }
