"""P05 · Gravitation — SymPy-verified procedural generators.

Universal gravitation (F=GMm/r²), acceleration due to gravity (g=GM/r²),
escape speed (v=√(2GM/r)), and orbital period (T=2π√(r³/GM)).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr

G = sp.Integer(6.67)  # not used directly; use GM constants instead


class P05GravForce(BaseGenerator):
    unit_id = "P05"; subject_id = "PHYS"; template = "grav_force"
    difficulty = "medium"; tags = ["gravitation", "force"]

    def make(self, rng: SeededRNG):
        GM = sp.Integer(rng.choice([4, 6, 8, 10]))  # GM in SI-like units
        m = sp.Integer(rng.choice([2, 3, 4, 5]))
        r = sp.Integer(rng.choice([2, 3, 4]))
        F = sp.simplify(GM * m / r**2)
        values = [F, GM * m / r, F / 2, F + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [F, F + 1, F - 1, F + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two point masses attract each other with $GM={GM}$, the attracted mass "
                f"$m={m}$ and separation $r={r}$. The gravitational force $F$ is (all quantities in consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$F=\\dfrac{GMm}{r^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply F = GMm/r²",
                     "bodyLatex": f"$F = \\frac{{{GM}\\cdot{m}}}{{{r}^2}} = {latex_expr(F)}$."},
                ],
                "verification_note": f"sympy: F = GM*m/r^2 = {F}.",
            },
        }


class P05GravAccel(BaseGenerator):
    unit_id = "P05"; subject_id = "PHYS"; template = "grav_accel"
    difficulty = "medium"; tags = ["gravitation", "g"]

    def make(self, rng: SeededRNG):
        GM = sp.Integer(rng.choice([40, 60, 80, 100]))
        r = sp.Integer(rng.choice([2, 4, 5]))
        g = sp.simplify(GM / r**2)
        values = [g, GM / r, g / 2, g + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [g, g + 1, g - 1, g + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A planet has $GM={GM}$ and radius $r={r}$. The acceleration due to gravity "
                f"$g$ at its surface is (all quantities in consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$g=\\dfrac{GM}{r^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply g = GM/r²",
                     "bodyLatex": f"$g = \\frac{{{GM}}}{{{r}^2}} = {latex_expr(g)}$."},
                ],
                "verification_note": f"sympy: g = GM/r^2 = {g}.",
            },
        }


class P05EscapeSpeed(BaseGenerator):
    unit_id = "P05"; subject_id = "PHYS"; template = "grav_escape"
    difficulty = "hard"; tags = ["gravitation", "escape"]

    def make(self, rng: SeededRNG):
        GM = sp.Integer(rng.choice([2, 3, 4, 5, 6, 8]))
        r = sp.Integer(rng.choice([1, 2]))
        v = sp.simplify(sp.sqrt(2 * GM / r))
        values = [v, sp.sqrt(GM / r), v * 2, sp.sqrt(2 * GM)]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [v, v + 1, v - 1, v + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body is at distance $r={r}$ from the centre of a body with $GM={GM}$. "
                f"The escape speed $v$ is (all quantities in consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$v=\\sqrt{\\dfrac{2GM}{r}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply v = √(2GM/r)",
                     "bodyLatex": f"$v = \\sqrt{{\\frac{{2\\cdot{GM}}}{{{r}}}}} = {latex_expr(v)}$."},
                ],
                "verification_note": f"sympy: v = sqrt(2*GM/r) = {v}.",
            },
        }


class P05OrbitalPeriod(BaseGenerator):
    unit_id = "P05"; subject_id = "PHYS"; template = "grav_period"
    difficulty = "hard"; tags = ["gravitation", "orbit"]

    def make(self, rng: SeededRNG):
        GM = sp.Integer(rng.choice([2, 3, 4, 6, 8]))
        r = sp.Integer(rng.choice([1, 2, 3]))
        T = sp.simplify(2 * sp.pi * sp.sqrt(r**3 / GM))
        values = [T, 2 * sp.pi * sp.sqrt(r**3 / (2 * GM)), T / 2, T + 1]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [T, T + 1, T - 1, T + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A satellite orbits at radius $r={r}$ around a body with $GM={GM}$. "
                f"The orbital period $T$ is (all quantities in consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$T=2\\pi\\sqrt{\\dfrac{r^3}{GM}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply T = 2π√(r³/GM)",
                     "bodyLatex": f"$T = 2\\pi\\sqrt{{\\frac{{{r}^3}}{{{GM}}}}} = {latex_expr(T)}$."},
                ],
                "verification_note": f"sympy: T = 2*pi*sqrt(r^3/GM) = {T}.",
            },
        }
