"""E02 · Transformers — SymPy-verified procedural generators.

Transformation ratio (N2/N1), secondary voltage (V2=V1·N2/N1),
turns ratio from currents (N1/N2=I2/I1), and copper loss (I²R).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class E02TransformationRatio(BaseGenerator):
    unit_id = "E02"; subject_id = "FEEE"; template = "xfmr_ratio"
    difficulty = "easy"; tags = ["transformers", "ratio"]

    def make(self, rng: SeededRNG):
        N1 = sp.Integer(rng.choice([100, 200, 400]))
        N2 = sp.Integer(rng.choice([50, 100, 200, 400]))
        k = sp.simplify(N2 / N1)
        values = [k, N1 / N2, k / 2, k + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [k, k + 1, k - 1, k + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A transformer has primary turns $N_1={N1}$ and secondary turns $N_2={N2}$. "
                f"The transformation ratio $k=N_2/N_1$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$k=\\dfrac{N_2}{N_1}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply k = N2/N1",
                     "bodyLatex": f"$k = \\frac{{{N2}}}{{{N1}}} = {latex_expr(k)}$."},
                ],
                "verification_note": f"sympy: k = N2/N1 = {k}.",
            },
        }


class E02SecondaryVoltage(BaseGenerator):
    unit_id = "E02"; subject_id = "FEEE"; template = "xfmr_v2"
    difficulty = "medium"; tags = ["transformers", "voltage"]

    def make(self, rng: SeededRNG):
        V1 = sp.Integer(rng.choice([100, 200, 400]))
        N1 = sp.Integer(rng.choice([100, 200]))
        N2 = sp.Integer(rng.choice([50, 100, 200, 400]))
        V2 = sp.simplify(V1 * N2 / N1)
        values = [V2, V1 * N2, V2 / 2, V2 + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [V2, V2 + 1, V2 - 1, V2 + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A transformer has primary voltage $V_1={V1}\\,\\text{{V}}$, primary turns "
                f"$N_1={N1}$ and secondary turns $N_2={N2}$. The secondary voltage $V_2$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$V_2=V_1\\dfrac{N_2}{N_1}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply V2 = V1·N2/N1",
                     "bodyLatex": f"$V_2 = {V1}\\cdot\\frac{{{N2}}}{{{N1}}} = {latex_expr(V2)}\\,\\text{{V}}$."},
                ],
                "verification_note": f"sympy: V2 = V1*N2/N1 = {V2}.",
            },
        }


class E02TurnsFromCurrent(BaseGenerator):
    unit_id = "E02"; subject_id = "FEEE"; template = "xfmr_current_ratio"
    difficulty = "medium"; tags = ["transformers", "current"]

    def make(self, rng: SeededRNG):
        I1 = sp.Integer(rng.choice([2, 4, 5, 6]))
        I2 = sp.Integer(rng.choice([4, 5, 10, 12]))
        # N1/N2 = I2/I1
        ratio = sp.simplify(I2 / I1)
        values = [ratio, I1 / I2, ratio / 2, ratio + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ratio, ratio + 1, ratio - 1, ratio + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An ideal transformer has primary current $I_1={I1}\\,\\text{{A}}$ and secondary "
                f"current $I_2={I2}\\,\\text{{A}}$. The turns ratio $N_1/N_2=I_2/I_1$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\dfrac{N_1}{N_2}=\\dfrac{I_2}{I_1}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply N1/N2 = I2/I1",
                     "bodyLatex": f"$\\frac{{N_1}}{{{{N_2}}}} = \\frac{{{I2}}}{{{I1}}} = {latex_expr(ratio)}$."},
                ],
                "verification_note": f"sympy: ratio = I2/I1 = {ratio}.",
            },
        }


class E02CopperLoss(BaseGenerator):
    unit_id = "E02"; subject_id = "FEEE"; template = "xfmr_copper_loss"
    difficulty = "medium"; tags = ["transformers", "loss"]

    def make(self, rng: SeededRNG):
        I = sp.Integer(rng.choice([2, 3, 4, 5]))
        R = sp.Integer(rng.choice([2, 4, 5]))
        P = sp.simplify(I**2 * R)
        values = [P, I * R, P / 2, P + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [P, P + 1, P - 1, P + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A transformer winding carries current $I={I}\\,\\text{{A}}$ and has resistance "
                f"$R={R}\\,\\Omega$. The copper loss $P=I^2R$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$P=I^2R$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply P = I²R",
                     "bodyLatex": f"$P = {I}^2\\cdot{R} = {latex_expr(P)}\\,\\text{{W}}$."},
                ],
                "verification_note": f"sympy: P = I^2*R = {P}.",
            },
        }
