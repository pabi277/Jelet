"""P04 · Work, Power & Energy — SymPy-verified procedural generators.

Work (W=Fd), kinetic energy (KE=mv²/2), power (P=W/t), and potential energy (PE=mgh).
g = 10 m/s² so answers are clean.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr

G = sp.Integer(10)


class P04Work(BaseGenerator):
    unit_id = "P04"; subject_id = "PHYS"; template = "wpe_work"
    difficulty = "easy"; tags = ["work-power-energy", "work"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7]))
        d = sp.Integer(rng.choice([2, 3, 4, 5]))
        W = sp.simplify(F * d)
        values = [W, F + d, F * d + 1, W + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [W, W + 1, W - 1, W + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A constant force $F={F}\\,\\text{{N}}$ acts over a displacement "
                f"$d={d}\\,\\text{{m}}$. The work done $W$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$W=Fd$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply W = Fd",
                     "bodyLatex": f"$W = {F}\\cdot{d} = {latex_expr(W)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: W = F*d = {W}.",
            },
        }


class P04KineticEnergy(BaseGenerator):
    unit_id = "P04"; subject_id = "PHYS"; template = "wpe_kinetic"
    difficulty = "medium"; tags = ["work-power-energy", "kinetic"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 4, 6]))
        v = sp.Integer(rng.choice([3, 5, 7, 9]))
        KE = sp.simplify(m * v**2 / 2)
        values = [KE, m * v, m * v**2, KE + 1]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [KE, KE + 1, KE - 1, KE + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ moves at $v={v}\\,\\text{{m/s}}$. Its kinetic "
                f"energy $KE$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$KE=\\dfrac{1}{2}mv^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply KE = mv²/2",
                     "bodyLatex": f"$KE = \\frac{{m\cdot v^2}}{{2}} = {latex_expr(KE)}\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: KE = m*v^2/2 = {KE}.",
            },
        }


class P04Power(BaseGenerator):
    unit_id = "P04"; subject_id = "PHYS"; template = "wpe_power"
    difficulty = "medium"; tags = ["work-power-energy", "power"]

    def make(self, rng: SeededRNG):
        W = sp.Integer(rng.choice([20, 40, 60, 100, 120, 140]))
        t = sp.Integer(rng.choice([2, 4, 5, 7]))
        P = sp.simplify(W / t)
        values = [P, W * t, W - t, P + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [P, P + 1, P - 1, P + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A work of $W={W}\\,\\text{{J}}$ is done in $t={t}\\,\\text{{s}}$. The power $P$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$P=\\dfrac{W}{t}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply P = W/t",
                     "bodyLatex": f"$P = \\frac{{{W}}}{{{t}}} = {latex_expr(P)}\\,\\text{{W}}$."},
                ],
                "verification_note": f"sympy: P = W/t = {P}.",
            },
        }


class P04PotentialEnergy(BaseGenerator):
    unit_id = "P04"; subject_id = "PHYS"; template = "wpe_potential"
    difficulty = "easy"; tags = ["work-power-energy", "potential"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        h = sp.Integer(rng.choice([2, 3, 4, 5]))
        PE = sp.simplify(m * h * G)
        values = [PE, m * h, m + h, PE + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [PE, PE + 1, PE - 1, PE + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ is raised to a height $h={h}\\,\\text{{m}}$ "
                f"with $g=10\\,\\text{{m/s}}^2$. Its gravitational potential energy $PE$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$PE=mgh$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply PE = mgh",
                     "bodyLatex": f"$PE = {m}\\cdot 10\\cdot{h} = {latex_expr(PE)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: PE = m*g*h = {PE}.",
            },
        }
