"""P01 · Units, Dimensions & Measurement — SymPy-verified procedural generators.

Unit conversions (km→m, g→kg), speed conversion (km/h→m/s), and density.
All answers are exact rationals derived with sympy.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class P01KmToM(BaseGenerator):
    unit_id = "P01"; subject_id = "PHYS"; template = "unit_km_to_m"
    difficulty = "easy"; tags = ["units-dimensions", "conversion"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        val = sp.simplify(n * 1000)
        values = [val, n, n * 100, n * 10]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A distance of ${n}\\,\\text{{km}}$ with $n={n}$ expressed in metres is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$1\\,\\text{km}=1000\\,\\text{m}$, so $n\\,\\text{km}=1000n\\,\\text{m}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Multiply by the conversion factor",
                     "bodyLatex": f"${n}\\,\\text{{km}} = {n}\\cdot 1000\\,\\text{{m}} = {latex_expr(val)}\\,\\text{{m}}$."},
                ],
                "verification_note": f"sympy: n km = n*1000 m = {val}.",
            },
        }


class P01GToKg(BaseGenerator):
    unit_id = "P01"; subject_id = "PHYS"; template = "unit_g_to_kg"
    difficulty = "easy"; tags = ["units-dimensions", "conversion"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000, 11000]))
        val = sp.simplify(sp.Rational(n, 1000))
        values = [val, n, sp.Rational(n, 100), sp.Rational(n, 10)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A mass of ${n}\\,\\text{{g}}$ with $n={n}$ expressed in kilograms is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$1\\,\\text{kg}=1000\\,\\text{g}$, so $n\\,\\text{g}=\\dfrac{n}{1000}\\,\\text{kg}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Divide by 1000",
                     "bodyLatex": f"${n}\\,\\text{{g}} = \\frac{{{n}}}{{1000}}\\,\\text{{kg}} = {latex_expr(val)}\\,\\text{{kg}}$."},
                ],
                "verification_note": f"sympy: n g = n/1000 kg = {val}.",
            },
        }


class P01SpeedMs(BaseGenerator):
    unit_id = "P01"; subject_id = "PHYS"; template = "unit_speed_ms"
    difficulty = "medium"; tags = ["units-dimensions", "conversion"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([18, 36, 54, 72, 90, 108, 126, 144, 162, 180]))
        val = sp.simplify(sp.Rational(n * 5, 18))
        values = [val, sp.Rational(n, 3), sp.Rational(n, 10), sp.Rational(n * 5, 18) + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A speed of ${n}\\,\\text{{km/h}}$ with $n={n}$ expressed in m/s is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$1\\,\\text{km/h}=\\dfrac{5}{18}\\,\\text{m/s}$, so $n\\,\\text{km/h}=\\dfrac{5n}{18}\\,\\text{m/s}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the conversion factor",
                     "bodyLatex": f"${n}\\,\\text{{km/h}} = {n}\\cdot\\frac{{5}}{{18}}\\,\\text{{m/s}} = {latex_expr(val)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: n km/h = 5n/18 m/s = {val}.",
            },
        }


class P01Density(BaseGenerator):
    unit_id = "P01"; subject_id = "PHYS"; template = "unit_density"
    difficulty = "easy"; tags = ["units-dimensions", "density"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([100, 200, 300, 400, 500, 600, 700, 800]))
        V = sp.Integer(rng.choice([10, 20, 25, 40, 50, 60, 75, 80]))
        rho = sp.simplify(sp.Rational(m, V))
        values = [rho, sp.Rational(V, m), m * V, rho + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [rho, rho + 1, rho - 1, rho + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A mass of ${m}\\,\\text{{g}}$ occupies a volume of ${V}\\,\\text{{cm}}^3$ with "
                f"$m={m}$, $V={V}$. The density is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\rho=\\dfrac{m}{V}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Divide mass by volume",
                     "bodyLatex": f"$\\rho = \\frac{{{m}}}{{{V}}} = {latex_expr(rho)}\\,\\text{{g/cm}}^3$."},
                ],
                "verification_note": f"sympy: rho = m/V = {rho}.",
            },
        }
