"""P02 · Kinematics — SymPy-verified procedural generators.

Final velocity, displacement, acceleration, and average velocity from the
standard equations of motion.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class P02FinalVelocity(BaseGenerator):
    unit_id = "P02"; subject_id = "PHYS"; template = "kinematics_final_velocity"
    difficulty = "easy"; tags = ["kinematics", "velocity"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([2, 4, 6, 8, 10, 12]))
        a = sp.Integer(rng.choice([1, 2, 3, 4]))
        t = sp.Integer(rng.choice([2, 3, 4, 5]))
        v = sp.simplify(u + a * t)
        values = [v, u - a * t, a * t, v + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [v, v + 1, v - 1, v + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body starts with velocity $u={u}\\,\\text{{m/s}}$ and accelerates at "
                f"$a={a}\\,\\text{{m/s}}^2$ for $t={t}\\,\\text{{s}}$. Its final velocity $v$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$v=u+at$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply v = u + at",
                     "bodyLatex": f"$v = {u} + {a}\\cdot{t} = {latex_expr(v)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: v = u + a*t = {v}.",
            },
        }


class P02Displacement(BaseGenerator):
    unit_id = "P02"; subject_id = "PHYS"; template = "kinematics_displacement"
    difficulty = "medium"; tags = ["kinematics", "displacement"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([2, 4, 6]))
        a = sp.Integer(rng.choice([1, 2, 3]))
        t = sp.Integer(rng.choice([2, 3, 4]))
        s = sp.simplify(u * t + a * t**2 / 2)
        values = [s, u * t, a * t**2, s + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [s, s + 1, s - 1, s + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body starts with velocity $u={u}\\,\\text{{m/s}}$ and accelerates at "
                f"$a={a}\\,\\text{{m/s}}^2$ for $t={t}\\,\\text{{s}}$. Its displacement $s$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$s=ut+\\dfrac{1}{2}at^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply s = ut + at²/2",
                     "bodyLatex": f"$s = {u}\cdot{t} + \\frac{{a\cdot t^2}}{{2}} = {latex_expr(s)}\,\\text{{m}}$."},
                ],
                "verification_note": f"sympy: s = u*t + a*t^2/2 = {s}.",
            },
        }


class P02Acceleration(BaseGenerator):
    unit_id = "P02"; subject_id = "PHYS"; template = "kinematics_acceleration"
    difficulty = "easy"; tags = ["kinematics", "acceleration"]

    def make(self, rng: SeededRNG):
        v = sp.Integer(rng.choice([10, 12, 14, 16, 18, 20]))
        u = sp.Integer(rng.choice([2, 4, 6, 8, 10]))
        t = sp.Integer(rng.choice([2, 4, 5]))
        a = sp.simplify((v - u) / t)
        values = [a, (v + u) / t, v - u, a + 1]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [a, a + 1, a - 1, a + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body accelerates uniformly from $u={u}\\,\\text{{m/s}}$ to $v={v}\\,\\text{{m/s}}$ "
                f"in $t={t}\\,\\text{{s}}$. Its acceleration $a$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$a=\\dfrac{v-u}{t}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply a = (v-u)/t",
                     "bodyLatex": f"$a = \\frac{{{v}-{u}}}{{{t}}} = {latex_expr(a)}\\,\\text{{m/s}}^2$."},
                ],
                "verification_note": f"sympy: a = (v-u)/t = {a}.",
            },
        }


class P02AverageVelocity(BaseGenerator):
    unit_id = "P02"; subject_id = "PHYS"; template = "kinematics_avg_velocity"
    difficulty = "easy"; tags = ["kinematics", "velocity"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([2, 4, 6, 8]))
        v = sp.Integer(rng.choice([10, 12, 14, 16]))
        if v <= u:
            raise AssertionError("avg velocity: v <= u")
        avg = sp.simplify((u + v) / 2)
        values = [avg, v - u, u + v, avg + 1]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [avg, avg + 1, avg - 1, avg + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body moves with uniform acceleration from $u={u}\\,\\text{{m/s}}$ to "
                f"$v={v}\\,\\text{{m/s}}$. Its average velocity is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For uniform acceleration, $v_{avg}=\\dfrac{u+v}{2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Average of initial and final",
                     "bodyLatex": f"$v_{{avg}} = \\frac{{{u}+{v}}}{{2}} = {latex_expr(avg)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: v_avg = (u+v)/2 = {avg}.",
            },
        }
