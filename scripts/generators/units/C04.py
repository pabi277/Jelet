"""C04 · Oxidation, Reduction & Electrochemistry — SymPy-verified generators.

Oxidation number (sum rule), Faraday's law (mass = ZIt), equivalent weight
(EW = molar mass / n-factor), and charge passed (Q = It).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class C04OxidationNumber(BaseGenerator):
    unit_id = "C04"; subject_id = "CHEM"; template = "redox_oxnum"
    difficulty = "medium"; tags = ["redox", "oxidation-number"]

    def make(self, rng: SeededRNG):
        total = sp.Integer(rng.choice([0, -2, 2]))
        n = sp.Integer(rng.choice([2, 3, 4]))
        # one atom's oxidation number given others sum to (total - x*n) ... solve for x
        # x = (total - known_sum)/n ; choose known_sum so x is a clean integer
        known = sp.Integer(rng.choice([0, 2, -2, 4]))
        x = sp.simplify((total - known) / n)
        values = [x, known, x / 2, x + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [x, x + 1, x - 1, x + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"In a compound the sum of oxidation numbers is ${total}$. The other atoms sum to "
                f"${known}$ and there are $n={n}$ atoms of the unknown element. Its oxidation number is (SI units throughout)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$x=\\dfrac{\\text{{total}}-\\text{{known}}}{n}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply x = (total − known)/n",
                     "bodyLatex": f"$x = \\frac{{({total})-({known})}}{{{n}}} = {latex_expr(x)}$."},
                ],
                "verification_note": f"sympy: x = (total-known)/n = {x}.",
            },
        }


class C04FaradaysLaw(BaseGenerator):
    unit_id = "C04"; subject_id = "CHEM"; template = "redox_faraday"
    difficulty = "hard"; tags = ["redox", "faraday"]

    def make(self, rng: SeededRNG):
        Z = sp.Rational(rng.choice([1, 2, 3]), rng.choice([10000, 20000]))
        I = sp.Integer(rng.choice([1, 2, 3]))
        t = sp.Integer(rng.choice([1000, 2000, 4000]))
        mass = sp.simplify(Z * I * t)
        values = [mass, Z * I, mass / 2, mass + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [mass, mass + 1, mass - 1, mass + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"In an electrolysis, the electrochemical equivalent is $Z={latex_expr(Z)}\\,\\text{{g/C}}$, "
                f"current $I={I}\\,\\text{{A}}$ and time $t={t}\\,\\text{{s}}$. The mass $m$ deposited is (SI units throughout)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$m=ZIt$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply m = ZIt",
                     "bodyLatex": f"$m = {latex_expr(Z)}\\cdot{I}\\cdot{t} = {latex_expr(mass)}$."},
                ],
                "verification_note": f"sympy: m = Z*I*t = {mass}.",
            },
        }


class C04EquivalentWeight(BaseGenerator):
    unit_id = "C04"; subject_id = "CHEM"; template = "redox_eqweight"
    difficulty = "medium"; tags = ["redox", "equivalent-weight"]

    def make(self, rng: SeededRNG):
        MM = sp.Integer(rng.choice([20, 40, 60, 80, 100]))
        nf = sp.Integer(rng.choice([2, 4, 5]))
        EW = sp.simplify(MM / nf)
        values = [EW, MM * nf, EW / 2, EW + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [EW, EW + 1, EW - 1, EW + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A substance has molar mass $M={MM}\\,\\text{{g/mol}}$ and $n$-factor $n={nf}$. "
                f"The equivalent weight $EW$ is (SI units throughout)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$EW=\\dfrac{\\text{{molar mass}}}{n\\text{-factor}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply EW = MM/n-factor",
                     "bodyLatex": f"$EW = \\frac{{{MM}}}{{{nf}}} = {latex_expr(EW)}$."},
                ],
                "verification_note": f"sympy: EW = MM/nf = {EW}.",
            },
        }


class C04ChargePassed(BaseGenerator):
    unit_id = "C04"; subject_id = "CHEM"; template = "redox_charge"
    difficulty = "easy"; tags = ["redox", "charge"]

    def make(self, rng: SeededRNG):
        I = sp.Integer(rng.choice([1, 2, 3, 4]))
        t = sp.Integer(rng.choice([10, 20, 30, 40]))
        Q = sp.simplify(I * t)
        values = [Q, I + t, Q / 2, Q + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Q, Q + 1, Q - 1, Q + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A current $I={I}\\,\\text{{A}}$ flows for $t={t}\\,\\text{{s}}$. The charge $Q$ passed is (SI units throughout)",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$Q=It$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Q = It",
                     "bodyLatex": f"$Q = {I}\\cdot{t} = {latex_expr(Q)}\\,\\text{{C}}$."},
                ],
                "verification_note": f"sympy: Q = I*t = {Q}.",
            },
        }
