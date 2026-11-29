"""E05 · AC Sources & Circuits — SymPy-verified procedural generators.

RMS value (Vrms=Vpeak/√2), inductive reactance (XL=2πfL), capacitive
reactance (XC=1/(2πfC)), and impedance of RL series (Z=√(R²+XL²)).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class E05RmsValue(BaseGenerator):
    unit_id = "E05"; subject_id = "FEEE"; template = "ac_rms"
    difficulty = "easy"; tags = ["ac-circuits", "rms"]

    def make(self, rng: SeededRNG):
        Vp = sp.Integer(rng.choice([10, 20, 30, 40, 50, 60, 70, 80, 90, 100]))
        Vrms = sp.simplify(Vp / sp.sqrt(2))
        values = [Vrms, Vp, Vrms / 2, Vrms + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Vrms, Vrms + 1, Vrms - 1, Vrms + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An AC voltage has peak value $V_{{p}}={Vp}\\,\\text{{V}}$. "
                f"The RMS value $V_{{rms}}=V_{{p}}/\\sqrt{{2}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$V_{rms}=\\dfrac{V_p}{\\sqrt{2}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Vrms = Vp/√2",
                     "bodyLatex": f"$V_{{rms}} = \\frac{{{Vp}}}{{\\sqrt{{2}}}} = {latex_expr(Vrms)}\\,\\text{{V}}$."},
                ],
                "verification_note": f"sympy: Vrms = Vp/sqrt(2) = {Vrms}.",
            },
        }


class E05InductiveReactance(BaseGenerator):
    unit_id = "E05"; subject_id = "FEEE"; template = "ac_xl"
    difficulty = "medium"; tags = ["ac-circuits", "reactance"]

    def make(self, rng: SeededRNG):
        f = sp.Integer(rng.choice([50, 100, 200, 300]))
        L = sp.Integer(rng.choice([1, 2, 4, 5]))
        XL = sp.simplify(2 * sp.pi * f * L)
        values = [XL, 2 * f * L, XL / 2, XL + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [XL, XL + 1, XL - 1, XL + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An inductor $L={L}\\,\\text{{H}}$ is connected to an AC source of frequency "
                f"$f={f}\\,\\text{{Hz}}$. The inductive reactance $X_L=2\\pi fL$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$X_L=2\\pi fL$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply XL = 2πfL",
                     "bodyLatex": f"$X_L = 2\\pi\\cdot{f}\\cdot{L} = {latex_expr(XL)}\\,\\Omega$."},
                ],
                "verification_note": f"sympy: XL = 2*pi*f*L = {XL}.",
            },
        }


class E05CapacitiveReactance(BaseGenerator):
    unit_id = "E05"; subject_id = "FEEE"; template = "ac_xc"
    difficulty = "medium"; tags = ["ac-circuits", "reactance"]

    def make(self, rng: SeededRNG):
        f = sp.Integer(rng.choice([50, 100, 200]))
        C = sp.Rational(rng.choice([1, 2, 4]), rng.choice([1000, 2000]))
        XC = sp.simplify(1 / (2 * sp.pi * f * C))
        values = [XC, 2 * sp.pi * f * C, XC / 2, XC + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [XC, XC + 1, XC - 1, XC + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A capacitor $C={latex_expr(C)}\\,\\text{{F}}$ is connected to an AC source of "
                f"frequency $f={f}\\,\\text{{Hz}}$. The capacitive reactance $X_C=1/(2\\pi fC)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$X_C=\\dfrac{1}{2\\pi fC}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply XC = 1/(2πfC)",
                     "bodyLatex": f"$X_C = \\frac{{1}}{{2\\pi\\cdot{f}\\cdot{latex_expr(C)}}} = {latex_expr(XC)}\\,\\Omega$."},
                ],
                "verification_note": f"sympy: XC = 1/(2*pi*f*C) = {XC}.",
            },
        }


class E05RLImpedance(BaseGenerator):
    unit_id = "E05"; subject_id = "FEEE"; template = "ac_rl_impedance"
    difficulty = "hard"; tags = ["ac-circuits", "impedance"]

    def make(self, rng: SeededRNG):
        R = sp.Integer(rng.choice([3, 4, 5, 6, 7]))
        XL = sp.Integer(rng.choice([4, 5, 6, 7, 8]))
        Z = sp.simplify(sp.sqrt(R**2 + XL**2))
        values = [Z, R + XL, Z / 2, Z + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Z, Z + 1, Z - 1, Z + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A series RL circuit has resistance $R={R}\\,\\Omega$ and inductive reactance "
                f"$X_L={XL}\\,\\Omega$. The impedance $Z=\\sqrt{{R^2+X_L^2}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$Z=\\sqrt{R^2+X_L^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Z = √(R²+XL²)",
                     "bodyLatex": f"$Z = \\sqrt{{{R}^2+{XL}^2}} = {latex_expr(Z)}\\,\\Omega$."},
                ],
                "verification_note": f"sympy: Z = sqrt(R^2+XL^2) = {Z}.",
            },
        }
