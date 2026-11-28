"""E01 · Electrical Components & Measuring Instruments — SymPy-verified generators.

Ohm's law (V=IR), series resistance (R=R1+R2), parallel resistance
(1/R=1/R1+1/R2), and Wheatstone bridge balance (R1/R2=R3/R4).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class E01OhmsLaw(BaseGenerator):
    unit_id = "E01"; subject_id = "FEEE"; template = "elec_ohms_law"
    difficulty = "easy"; tags = ["electrical", "ohm"]

    def make(self, rng: SeededRNG):
        R = sp.Integer(rng.choice([2, 4, 5, 10]))
        I = sp.Integer(rng.choice([2, 3, 4]))
        V = sp.simplify(R * I)
        values = [V, R + I, V / 2, V + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [V, V + 1, V - 1, V + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A resistor $R={R}\\,\\Omega$ carries a current $I={I}\\,\\text{{A}}$. The voltage $V$ across it is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$V=IR$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply V = IR",
                     "bodyLatex": f"$V = {I}\\cdot{R} = {latex_expr(V)}\\,\\text{{V}}$."},
                ],
                "verification_note": f"sympy: V = I*R = {V}.",
            },
        }


class E01SeriesResistance(BaseGenerator):
    unit_id = "E01"; subject_id = "FEEE"; template = "elec_series_r"
    difficulty = "easy"; tags = ["electrical", "series"]

    def make(self, rng: SeededRNG):
        R1 = sp.Integer(rng.choice([2, 3, 4, 5]))
        R2 = sp.Integer(rng.choice([3, 4, 5, 6]))
        R = sp.simplify(R1 + R2)
        values = [R, R1 * R2, R / 2, R + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [R, R + 1, R - 1, R + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"Two resistors $R_1={R1}\\,\\Omega$ and $R_2={R2}\\,\\Omega$ are in series. The total resistance $R$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$R=R_1+R_2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply R = R1 + R2",
                     "bodyLatex": f"$R = {R1} + {R2} = {latex_expr(R)}\\,\\Omega$."},
                ],
                "verification_note": f"sympy: R = R1+R2 = {R}.",
            },
        }


class E01ParallelResistance(BaseGenerator):
    unit_id = "E01"; subject_id = "FEEE"; template = "elec_parallel_r"
    difficulty = "medium"; tags = ["electrical", "parallel"]

    def make(self, rng: SeededRNG):
        R1 = sp.Integer(rng.choice([2, 4, 6, 8]))
        R2 = sp.Integer(rng.choice([3, 6, 12, 24]))
        R = sp.simplify(1 / (sp.Rational(1, R1) + sp.Rational(1, R2)))
        values = [R, R1 + R2, R / 2, R + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [R, R + 1, R - 1, R + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two resistors $R_1={R1}\\,\\Omega$ and $R_2={R2}\\,\\Omega$ are in parallel. "
                f"The total resistance $R$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\dfrac{1}{R}=\\dfrac{1}{R_1}+\\dfrac{1}{R_2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply 1/R = 1/R1 + 1/R2",
                     "bodyLatex": f"$\\frac{{1}}{{R}} = \\frac{{1}}{{{R1}}} + \\frac{{1}}{{{R2}}}$, so $R = {latex_expr(R)}\\,\\Omega$."},
                ],
                "verification_note": f"sympy: R = 1/(1/R1+1/R2) = {R}.",
            },
        }


class E01WheatstoneBalance(BaseGenerator):
    unit_id = "E01"; subject_id = "FEEE"; template = "elec_wheatstone"
    difficulty = "medium"; tags = ["electrical", "wheatstone"]

    def make(self, rng: SeededRNG):
        R1 = sp.Integer(rng.choice([2, 3, 4]))
        R2 = sp.Integer(rng.choice([2, 3, 4]))
        R3 = sp.Integer(rng.choice([2, 3, 4]))
        # R4 = R2*R3/R1 for balance
        R4 = sp.simplify(R2 * R3 / R1)
        values = [R4, R2 * R3, R4 / 2, R4 + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [R4, R4 + 1, R4 - 1, R4 + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A Wheatstone bridge has $R_1={R1}$, $R_2={R2}$ and $R_3={R3}$. For balance, "
                f"$\\dfrac{{R_1}}{{R_2}}=\\dfrac{{R_3}}{{R_4}}$. The unknown $R_4$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$R_4=\\dfrac{R_2 R_3}{R_1}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply R4 = R2·R3/R1",
                     "bodyLatex": f"$R_4 = \\frac{{{R2}\\cdot{R3}}}{{{R1}}} = {latex_expr(R4)}\\,\\Omega$."},
                ],
                "verification_note": f"sympy: R4 = R2*R3/R1 = {R4}.",
            },
        }
