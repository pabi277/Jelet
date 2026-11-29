"""E04 · DC Sources & Circuits — SymPy-verified procedural generators.

RC time constant (τ=RC), RL time constant (τ=L/R), Thevenin resistance
(Rth=R1∥R2), and current divider (I2=I·R1/(R1+R2)).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class E04RCTimeConstant(BaseGenerator):
    unit_id = "E04"; subject_id = "FEEE"; template = "dc_rc_tau"
    difficulty = "easy"; tags = ["dc-circuits", "rc"]

    def make(self, rng: SeededRNG):
        R = sp.Integer(rng.choice([2, 4, 5, 10]))
        C = sp.Integer(rng.choice([1, 2, 4]))
        tau = sp.simplify(R * C)
        values = [tau, R + C, tau / 2, tau + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [tau, tau + 1, tau - 1, tau + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An RC circuit has resistance $R={R}\\,\\Omega$ and capacitance $C={C}\\,\\text{{F}}$. "
                f"The time constant $\\tau=RC$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\tau=RC$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply τ = RC",
                     "bodyLatex": f"$\\tau = {R}\\cdot{C} = {latex_expr(tau)}\\,\\text{{s}}$."},
                ],
                "verification_note": f"sympy: tau = R*C = {tau}.",
            },
        }


class E04RLTimeConstant(BaseGenerator):
    unit_id = "E04"; subject_id = "FEEE"; template = "dc_rl_tau"
    difficulty = "medium"; tags = ["dc-circuits", "rl"]

    def make(self, rng: SeededRNG):
        L = sp.Integer(rng.choice([2, 4, 6, 8]))
        R = sp.Integer(rng.choice([2, 4, 5]))
        tau = sp.simplify(L / R)
        values = [tau, L * R, tau / 2, tau + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [tau, tau + 1, tau - 1, tau + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An RL circuit has inductance $L={L}\\,\\text{{H}}$ and resistance $R={R}\\,\\Omega$. "
                f"The time constant $\\tau=L/R$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\tau=\\dfrac{L}{R}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply τ = L/R",
                     "bodyLatex": f"$\\tau = \\frac{{{L}}}{{{R}}} = {latex_expr(tau)}\\,\\text{{s}}$."},
                ],
                "verification_note": f"sympy: tau = L/R = {tau}.",
            },
        }


class E04TheveninResistance(BaseGenerator):
    unit_id = "E04"; subject_id = "FEEE"; template = "dc_thevenin_r"
    difficulty = "medium"; tags = ["dc-circuits", "thevenin"]

    def make(self, rng: SeededRNG):
        R1 = sp.Integer(rng.choice([2, 4, 6, 8]))
        R2 = sp.Integer(rng.choice([3, 6, 12, 24]))
        Rth = sp.simplify(1 / (sp.Rational(1, R1) + sp.Rational(1, R2)))
        values = [Rth, R1 + R2, Rth / 2, Rth + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Rth, Rth + 1, Rth - 1, Rth + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The Thevenin resistance of a network is the parallel combination of "
                f"$R_1={R1}\\,\\Omega$ and $R_2={R2}\\,\\Omega$. The value $R_{{th}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$R_{th}=\\dfrac{R_1R_2}{R_1+R_2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Rth = R1∥R2",
                     "bodyLatex": f"$R_{{th}} = \\frac{{{R1}\\cdot{R2}}}{{{R1}+{R2}}} = {latex_expr(Rth)}\\,\\Omega$."},
                ],
                "verification_note": f"sympy: Rth = 1/(1/R1+1/R2) = {Rth}.",
            },
        }


class E04CurrentDivider(BaseGenerator):
    unit_id = "E04"; subject_id = "FEEE"; template = "dc_current_divider"
    difficulty = "medium"; tags = ["dc-circuits", "divider"]

    def make(self, rng: SeededRNG):
        I = sp.Integer(rng.choice([6, 10, 12]))
        R1 = sp.Integer(rng.choice([2, 4]))
        R2 = sp.Integer(rng.choice([2, 4]))
        I2 = sp.simplify(I * R1 / (R1 + R2))
        values = [I2, I * R2, I2 / 2, I2 + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [I2, I2 + 1, I2 - 1, I2 + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A current $I={I}\\,\\text{{A}}$ splits between two parallel resistors "
                f"$R_1={R1}\\,\\Omega$ and $R_2={R2}\\,\\Omega$. The current $I_2$ through $R_2$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$I_2=I\\dfrac{R_1}{R_1+R_2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply I2 = I·R1/(R1+R2)",
                     "bodyLatex": f"$I_2 = {I}\\cdot\\frac{{{R1}}}{{{R1}+{R2}}} = {latex_expr(I2)}\\,\\text{{A}}$."},
                ],
                "verification_note": f"sympy: I2 = I*R1/(R1+R2) = {I2}.",
            },
        }
