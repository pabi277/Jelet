"""E03 · Electrical Machines — SynPy-verified procedural generators.

Synchronous speed (Ns=120f/P), back-EMF (Eb=V−IaRa), torque (T=P/ω),
and motor current (Ia=(V−Eb)/Ra).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class E03SyncSpeed(BaseGenerator):
    unit_id = "E03"; subject_id = "FEEE"; template = "mach_sync_speed"
    difficulty = "medium"; tags = ["machines", "speed"]

    def make(self, rng: SeededRNG):
        f = sp.Integer(rng.choice([50, 60, 70, 80]))
        P = sp.Integer(rng.choice([2, 4, 6, 8, 10, 12]))
        Ns = sp.simplify(120 * f / P)
        values = [Ns, 120 * f, Ns / 2, Ns + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Ns, Ns + 1, Ns - 1, Ns + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A 3-phase induction motor runs on a supply of frequency $f={f}\\,\\text{{Hz}}$ "
                f"with $P={P}$ poles. The synchronous speed $N_s=\\dfrac{{120f}}{{P}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$N_s=\\dfrac{120f}{P}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Ns = 120f/P",
                     "bodyLatex": f"$N_s = \\frac{{120\\cdot{f}}}{{{P}}} = {latex_expr(Ns)}\\,\\text{{rpm}}$."},
                ],
                "verification_note": f"sympy: Ns = 120*f/P = {Ns}.",
            },
        }


class E03BackEMF(BaseGenerator):
    unit_id = "E03"; subject_id = "FEEE"; template = "mach_back_emf"
    difficulty = "medium"; tags = ["machines", "emf"]

    def make(self, rng: SeededRNG):
        V = sp.Integer(rng.choice([100, 200, 220]))
        Ia = sp.Integer(rng.choice([2, 4, 5]))
        Ra = sp.Integer(rng.choice([2, 4, 5]))
        Eb = sp.simplify(V - Ia * Ra)
        values = [Eb, V + Ia * Ra, Eb / 2, Eb + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Eb, Eb + 1, Eb - 1, Eb + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A DC motor has supply voltage $V={V}\\,\\text{{V}}$, armature current "
                f"$I_a={Ia}\\,\\text{{A}}$ and armature resistance $R_a={Ra}\\,\\Omega$. "
                f"The back-EMF $E_b=V-I_aR_a$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$E_b=V-I_aR_a$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Eb = V − IaRa",
                     "bodyLatex": f"$E_b = {V} - {Ia}\\cdot{Ra} = {latex_expr(Eb)}\\,\\text{{V}}$."},
                ],
                "verification_note": f"sympy: Eb = V - Ia*Ra = {Eb}.",
            },
        }


class E03Torque(BaseGenerator):
    unit_id = "E03"; subject_id = "FEEE"; template = "mach_torque"
    difficulty = "hard"; tags = ["machines", "torque"]

    def make(self, rng: SeededRNG):
        P = sp.Integer(rng.choice([100, 200, 300, 400]))
        w = sp.Integer(rng.choice([10, 20, 25, 40]))
        T = sp.simplify(P / w)
        values = [T, P * w, T / 2, T + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [T, T + 1, T - 1, T + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A motor develops mechanical power $P={P}\\,\\text{{W}}$ at angular speed "
                f"$\\omega={w}\\,\\text{{rad/s}}$. The torque $T=P/\\omega$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$T=\\dfrac{P}{\\omega}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply T = P/ω",
                     "bodyLatex": f"$T = \\frac{{{P}}}{{{w}}} = {latex_expr(T)}\\,\\text{{N·m}}$."},
                ],
                "verification_note": f"sympy: T = P/omega = {T}.",
            },
        }


class E03ArmatureCurrent(BaseGenerator):
    unit_id = "E03"; subject_id = "FEEE"; template = "mach_armature_current"
    difficulty = "medium"; tags = ["machines", "current"]

    def make(self, rng: SeededRNG):
        V = sp.Integer(rng.choice([100, 200, 220]))
        # back-EMF must be strictly less than the supply for a motor to draw
        # positive armature current; choose Eb from values below V
        eb_choices = {100: [20, 40, 60, 80], 200: [80, 120, 150, 180],
                      220: [80, 150, 180, 200]}
        Eb = sp.Integer(rng.choice(eb_choices[int(V)]))
        Ra = sp.Integer(rng.choice([2, 4, 5, 10]))
        Ia = sp.simplify((V - Eb) / Ra)
        values = [Ia, (V - Eb) * Ra, Ia / 2, Ia + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Ia, Ia + 1, Ia - 1, Ia + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A DC motor has supply $V={V}\\,\\text{{V}}$, back-EMF $E_b={Eb}\\,\\text{{V}}$ and "
                f"armature resistance $R_a={Ra}\\,\\Omega$. The armature current $I_a=(V-E_b)/R_a$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$I_a=\\dfrac{V-E_b}{R_a}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Ia = (V−Eb)/Ra",
                     "bodyLatex": f"$I_a = \\frac{{{V}-{Eb}}}{{{Ra}}} = {latex_expr(Ia)}\\,\\text{{A}}$."},
                ],
                "verification_note": f"sympy: Ia = (V-Eb)/Ra = {Ia}.",
            },
        }
