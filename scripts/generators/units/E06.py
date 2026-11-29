"""E06 · Basic Semiconductor Devices — SymPy-verified procedural generators.

BJT current relation (IC=β·IB), alpha-beta relation (β=α/(1−α)),
collector current (IC=IE−IB), and resistor bias (I=V/R).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class E06CollectorCurrent(BaseGenerator):
    unit_id = "E06"; subject_id = "FEEE"; template = "semi_ic_beta"
    difficulty = "medium"; tags = ["semiconductors", "bjt"]

    def make(self, rng: SeededRNG):
        beta = sp.Integer(rng.choice([50, 100, 200]))
        IB = sp.Rational(rng.choice([1, 2, 3]), rng.choice([1000, 2000]))
        IC = sp.simplify(beta * IB)
        values = [IC, beta / IB, IC / 2, IC + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [IC, IC + 1, IC - 1, IC + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A BJT has current gain $\\beta={beta}$ and base current "
                f"$I_B={latex_expr(IB)}\\,\\text{{A}}$. The collector current $I_C=\\beta I_B$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$I_C=\\beta I_B$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply IC = β·IB",
                     "bodyLatex": f"$I_C = {beta}\\cdot{latex_expr(IB)} = {latex_expr(IC)}\\,\\text{{A}}$."},
                ],
                "verification_note": f"sympy: IC = beta*IB = {IC}.",
            },
        }


class E06AlphaBeta(BaseGenerator):
    unit_id = "E06"; subject_id = "FEEE"; template = "semi_alpha_beta"
    difficulty = "hard"; tags = ["semiconductors", "alpha"]

    def make(self, rng: SeededRNG):
        alpha = sp.Rational(rng.choice([90, 92, 95, 96, 98, 99, 80, 85, 88, 93]), 100)
        beta = sp.simplify(alpha / (1 - alpha))
        values = [beta, alpha / (1 - alpha) / 2, beta / 2, beta + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [beta, beta + 1, beta - 1, beta + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A BJT has current gain $\\alpha={latex_expr(alpha)}$. The relation "
                f"$\\beta=\\dfrac{{\\alpha}}{{1-\\alpha}}$ gives $\\beta$ as"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\beta=\\dfrac{\\alpha}{1-\\alpha}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply β = α/(1−α)",
                     "bodyLatex": f"$\\beta = \\frac{{{latex_expr(alpha)}}}{{1-{latex_expr(alpha)}}} = {latex_expr(beta)}$."},
                ],
                "verification_note": f"sympy: beta = alpha/(1-alpha) = {beta}.",
            },
        }


class E06EmitterCurrent(BaseGenerator):
    unit_id = "E06"; subject_id = "FEEE"; template = "semi_ie_ib"
    difficulty = "medium"; tags = ["semiconductors", "bjt"]

    def make(self, rng: SeededRNG):
        IE = sp.Integer(rng.choice([2, 3, 4, 5]))
        IB = sp.Rational(rng.choice([1, 2]), rng.choice([100, 200]))
        IC = sp.simplify(IE - IB)
        values = [IC, IE + IB, IC / 2, IC + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [IC, IC + 1, IC - 1, IC + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A BJT has emitter current $I_E={IE}\\,\\text{{mA}}$ and base current "
                f"$I_B={latex_expr(IB)}\\,\\text{{mA}}$. Since $I_C=I_E-I_B$, the collector current is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$I_C=I_E-I_B$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply IC = IE − IB",
                     "bodyLatex": f"$I_C = {IE} - {latex_expr(IB)} = {latex_expr(IC)}\\,\\text{{mA}}$."},
                ],
                "verification_note": f"sympy: IC = IE - IB = {IC}.",
            },
        }


class E06BiasCurrent(BaseGenerator):
    unit_id = "E06"; subject_id = "FEEE"; template = "semi_bias_current"
    difficulty = "easy"; tags = ["semiconductors", "bias"]

    def make(self, rng: SeededRNG):
        V = sp.Integer(rng.choice([5, 10, 12, 20]))
        R = sp.Integer(rng.choice([1, 2, 4, 5]))
        I = sp.simplify(V / R)
        values = [I, V * R, I / 2, I + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [I, I + 1, I - 1, I + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A bias resistor $R={R}\\,\\Omega$ is connected across a supply $V={V}\\,\\text{{V}}$. "
                f"The current $I=V/R$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$I=\\dfrac{V}{R}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply I = V/R",
                     "bodyLatex": f"$I = \\frac{{{V}}}{{{R}}} = {latex_expr(I)}\\,\\text{{A}}$."},
                ],
                "verification_note": f"sympy: I = V/R = {I}.",
            },
        }
