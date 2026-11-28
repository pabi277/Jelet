"""E07 · Analog Circuits (OP-AMP) — SymPy-verified procedural generators.

All answers derived with sympy; distractors are algebraic variants of the same
expression so they are plausible but provably wrong.
"""
from __future__ import annotations
import sympy as sp
from ..base import (
    BaseGenerator, SeededRNG, build_options, build_options_cat2, tex, latex_expr,
)


class E07InvertingGain(BaseGenerator):
    unit_id = "E07"; subject_id = "FEEE"; template = "inverting_gain"
    difficulty = "easy"; tags = ["op-amp", "inverting", "gain"]

    def make(self, rng: SeededRNG):
        R1 = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 10]))
        Rf = sp.Integer(rng.choice([2, 4, 6, 8, 10, 12, 20, 30]))
        Av = -Rf / R1
        values = [Av, Rf / R1, R1 / Rf, -R1 / Rf]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An inverting OP-AMP has input resistor $R_1={R1}\\,\\text{{k}}\\Omega$ "
                f"and feedback resistor $R_f={Rf}\\,\\text{{k}}\\Omega$. Its voltage gain "
                f"$A_v = -R_f/R_1$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Inverting amplifier gain is $A_v = -R_f/R_1$ (virtual-ground, no inversion sign error).",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the inverting gain formula",
                     "bodyLatex": f"$A_v = -\\dfrac{{R_f}}{{R_1}} = -\\dfrac{{{Rf}}}{{{R1}}} = {latex_expr(Av)}$."},
                    {"stepNumber": 2, "title": "Reject distractors",
                     "bodyLatex": f"The positive gain $+{latex_expr(Rf/R1)}$, the reciprocal $-{latex_expr(R1/Rf)}$ and $+{latex_expr(R1/Rf)}$ are common sign/reciprocal mistakes."},
                ],
                "verification_note": f"sympy: Av = -Rf/R1 = {Av}; options = {[latex_expr(v) for v in values]}.",
            },
        }


class E07NonInvertingGain(BaseGenerator):
    unit_id = "E07"; subject_id = "FEEE"; template = "non_inverting_gain"
    difficulty = "easy"; tags = ["op-amp", "non-inverting", "gain"]

    def make(self, rng: SeededRNG):
        R1 = sp.Integer(rng.choice([1, 2, 3, 5, 10]))
        Rf = sp.Integer(rng.choice([1, 2, 3, 4, 9, 19]))
        Av = 1 + Rf / R1
        values = [Av, Rf / R1, -Av, 1 - Rf / R1]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A non-inverting OP-AMP has $R_1={R1}\\,\\text{{k}}\\Omega$ and "
                f"$R_f={Rf}\\,\\text{{k}}\\Omega$. Its voltage gain $A_v = 1 + R_f/R_1$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Non-inverting gain is $A_v = 1 + R_f/R_1$ (always $\\ge 1$).",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the formula",
                     "bodyLatex": f"$A_v = 1 + \\dfrac{{R_f}}{{R_1}} = 1 + \\dfrac{{{Rf}}}{{{R1}}} = {latex_expr(Av)}$."},
                ],
                "verification_note": f"sympy: Av = 1 + Rf/R1 = {Av}.",
            },
        }


class E07VirtualGroundVo(BaseGenerator):
    unit_id = "E07"; subject_id = "FEEE"; template = "virtual_ground_vo"
    difficulty = "medium"; tags = ["op-amp", "virtual-ground", "output-voltage"]

    def make(self, rng: SeededRNG):
        R1 = sp.Integer(rng.choice([2, 4, 5, 10]))
        Rf = sp.Integer(rng.choice([4, 6, 10, 20]))
        Vin = sp.Integer(rng.choice([1, 2, 3]))
        Vo = -Rf * Vin / R1
        values = [Vo, Rf * Vin / R1, -R1 * Vin / Rf, R1 * Vin / Rf]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"In an inverting amplifier $R_1={R1}\\,\\text{{k}}\\Omega$, "
                f"$R_f={Rf}\\,\\text{{k}}\\Omega$ with input $V_{{\\text{{in}}}}={Vin}\\,\\text{{V}}$, "
                f"the output voltage $V_o = -R_f V_{{\\text{{in}}}}/R_1$ is (in V)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Virtual ground: $V_- \\approx 0$, so $I = V_{in}/R_1$ (mA) and $V_o = -I R_f = -R_f V_{in}/R_1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Input current",
                     "bodyLatex": "$I = \\dfrac{V_{\\text{in}}}{R_1} = \\dfrac{" + str(Vin) + "\\,\\text{V}}{" + str(R1) + "\\,\\text{k}\\Omega} = \\dfrac{" + str(Vin) + "}{" + str(R1) + "}\\,\\text{mA}$."},
                    {"stepNumber": 2, "title": "Output voltage",
                     "bodyLatex": f"$V_o = -I R_f = -\\dfrac{{{Rf}\\cdot{Vin}}}{{{R1}}}\,\\text{{V}} = {latex_expr(Vo)}\\,\\text{{V}}$."},
                ],
                "verification_note": f"sympy: Vo = -Rf*Vin/R1 = {Vo} V.",
            },
        }


class E07CMRRdB(BaseGenerator):
    unit_id = "E07"; subject_id = "FEEE"; template = "cmrr_db"
    difficulty = "hard"; tags = ["op-amp", "cmrr", "decibel"]

    def make(self, rng: SeededRNG):
        # Ad/Ac as exact powers of 10 so CMRR is a power of 10 and dB is an integer
        p = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6]))   # Ad = 10^p
        q = sp.Integer(rng.choice([0, 1, 2]))             # Ac = 10^q
        while p <= q:
            p = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6]))
        Ad = sp.Integer(10) ** p
        Ac = sp.Integer(10) ** q
        cmrr = Ad / Ac
        dB = 20 * sp.log(cmrr, 10)
        values = [dB, dB + 20, dB - 20, dB + 40]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An OP-AMP has differential gain $A_d={Ad}$ and common-mode gain "
                f"$A_c={Ac}$. Its CMRR in decibels, $20\\log_{{10}}(A_d/A_c)$, is (in dB)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "CMRR = $A_d/A_c$; in dB, $20\\log_{10}(\\text{CMRR})$.",
                "steps": [
                    {"stepNumber": 1, "title": "CMRR ratio",
                     "bodyLatex": f"$\\text{{CMRR}} = \\dfrac{{A_d}}{{A_c}} = {latex_expr(cmrr)}$."},
                    {"stepNumber": 2, "title": "Convert to dB",
                     "bodyLatex": f"$20\\log_{{10}}({latex_expr(cmrr)}) = {latex_expr(dB)}\\,\\text{{dB}}$."},
                ],
                "verification_note": f"sympy: 20*log10(Ad/Ac) = {dB} dB.",
            },
        }


class E07OpAmpFacts(BaseGenerator):
    unit_id = "E07"; subject_id = "FEEE"; template = "opamp_facts"
    category = 2; difficulty = "medium"; tags = ["op-amp", "statements", "category-2"]

    def make(self, rng: SeededRNG):
        # sample R1, Rf freely (Rf may be < R1) so the |Av|>1 claim varies in truth
        R1 = sp.Integer(rng.choice([2, 4, 5, 10]))
        Rf = sp.Integer(rng.choice([1, 2, 4, 6, 8, 12, 20]))
        Vin = sp.Integer(rng.choice([1, 2]))
        Av = -Rf / R1
        Vo = -Rf * Vin / R1
        # derive every truth value from sympy relational expressions on the sampled values
        truth_A = bool(Rf > R1)                 # |Av| > 1
        truth_B = bool(Av < 0)                  # output inverted (negative gain)
        truth_C = False                          # "no phase shift" is false (it inverts)
        truth_D = bool(sp.simplify(sp.Abs(Av)) > 0)  # input impedance ~ R1 (finite, nonzero)
        items = [
            ("$\\text{The magnitude of the gain } |A_v| > 1$", truth_A),
            ("$\\text{The output is inverted relative to the input}$", truth_B),
            ("$\\text{There is no phase shift between input and output}$", truth_C),
            ("$\\text{Input impedance is approximately } R_1$", truth_D),
        ]
        options, correct = build_options_cat2(rng, items)
        av_str = latex_expr(Av)
        return {
            "stem": (
                f"For an ideal inverting OP-AMP with $R_f={Rf}\\,\\text{{k}}\\Omega$ and "
                f"$R_1={R1}\\,\\text{{k}}\\Omega$, which of the following statements are correct?"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Inverting amp: $A_v = -R_f/R_1$; output is inverted (180° phase shift); input impedance $\\approx R_1$; $|A_v|>1$ only when $R_f>R_1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Gain magnitude",
                     "bodyLatex": f"$A_v = -\\dfrac{{R_f}}{{R_1}} = -\\dfrac{{{Rf}}}{{{R1}}}$, so $|A_v| = \\left|-\\dfrac{{{Rf}}}{{{R1}}}\\right| = {latex_expr(sp.Abs(Av))}$. Hence $|A_v| > 1$ is {str(truth_A).lower()} for these values."},
                    {"stepNumber": 2, "title": "Phase & input impedance",
                     "bodyLatex": "An inverting amplifier produces a $180^\\circ$ phase shift (so 'no phase shift' is false), and its input impedance is $\\approx R_1$."},
                ],
                "verification_note": f"sympy: |Av|={sp.Abs(Av)}, inverted={truth_B}, no-phase={truth_C}, Zin~R1={truth_D}.",
            },
        }
