"""C06 · Metallurgy — SymPy-verified procedural generators.

Ellingham ΔG° stability, calcination (CaCO3→CaO), blister-copper self-reduction
stoichiometry, and cyanidation (Au + NaCN) leaching ratios.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class C06Ellingham(BaseGenerator):
    unit_id = "C06"; subject_id = "CHEM"; template = "ellingham_stability"
    difficulty = "medium"; tags = ["metallurgy", "ellingham", "reduction"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([200, 300, 400, 500]))
        b = sp.Integer(rng.choice([100, 150, 200]))
        while b >= a:
            b = sp.Integer(rng.choice([100, 150, 200]))
        dG_A = -a   # more negative -> more stable oxide -> stronger reducing agent
        dG_B = -b
        values = [dG_A, dG_B, sp.Integer(0), -(a + b) / 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For oxides of metals A and B, $\\Delta G^\\circ$ for the A-oxide is ${latex_expr(dG_A)}\\,\\text{{kJ/mol}}$ "
                f"and for the B-oxide is ${latex_expr(dG_B)}\\,\\text{{kJ/mol}}$. The thermodynamically more stable oxide "
                f"corresponds to $\\Delta G^\\circ$ (in kJ/mol) of"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "A more negative $\\Delta G^\\circ$ means a more stable oxide (the metal is the stronger reducing agent).",
                "steps": [
                    {"stepNumber": 1, "title": "Compare", "bodyLatex": f"${latex_expr(dG_A)} < {latex_expr(dG_B)}$, so the A-oxide is more stable."},
                ],
                "verification_note": f"sympy: more negative ΔG = {dG_A} kJ/mol.",
            },
        }


class C06Calcination(BaseGenerator):
    unit_id = "C06"; subject_id = "CHEM"; template = "calcination_cao"
    difficulty = "easy"; tags = ["metallurgy", "calcination", "cao"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550]))   # g CaCO3
        cao = m * 56 / 100
        values = [cao, m * 44 / 100, m * 56 / 44, m]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"On calcination, $\\text{{CaCO}}_3 \\rightarrow \\text{{CaO}} + \\text{{CO}}_2$. From ${m}\\,\\text{{g}}$ of "
                f"$\\text{{CaCO}}_3$ (molar mass $100$), the mass of $\\text{{CaO}}$ (molar mass $56$) obtained is (in g)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "1 mol CaCO3 (100 g) → 1 mol CaO (56 g), so mass CaO = $m \\times 56/100$.",
                "steps": [
                    {"stepNumber": 1, "title": "Stoichiometric mass", "bodyLatex": f"$\\text{{CaO}} = {m} \\times \\dfrac{{56}}{{100}} = {latex_expr(cao)}\\,\\text{{g}}$."},
                ],
                "verification_note": f"sympy: m*56/100 = {cao} g.",
            },
        }


class C06BlisterCopper(BaseGenerator):
    unit_id = "C06"; subject_id = "CHEM"; template = "blister_copper"
    difficulty = "hard"; tags = ["metallurgy", "self-reduction", "copper"]

    def make(self, rng: SeededRNG):
        x = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]))   # mol Cu2S
        # overall balanced roasting/reduction: Cu2S + O2 -> 2 Cu + SO2 (1 mol Cu2S -> 2 mol Cu)
        cu = 2 * x
        values = [cu, x, 3 * x, 6 * x]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"In blister-copper extraction the overall roasting-and-reduction is balanced as "
                f"$\\text{{Cu}}_2\\text{{S}} + \\text{{O}}_2 \\rightarrow 2\\,\\text{{Cu}} + \\text{{SO}}_2$. From ${x}\\,\\text{{mol}}$ of "
                f"$\\text{{Cu}}_2\\text{{S}}$, the moles of Cu produced are"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The balanced equation gives 2 mol Cu from 1 mol Cu2S.",
                "steps": [
                    {"stepNumber": 1, "title": "Stoichiometric ratio", "bodyLatex": f"$\\dfrac{{2\\,\\text{{mol Cu}}}}{{1\\,\\text{{mol Cu}}_2\\text{{S}}}} \\times {x} = {latex_expr(cu)}\\,\\text{{mol Cu}}$."},
                ],
                "verification_note": f"sympy: 2*x = {cu} mol Cu.",
            },
        }


class C06Cyanidation(BaseGenerator):
    unit_id = "C06"; subject_id = "CHEM"; template = "cyanidation"
    difficulty = "medium"; tags = ["metallurgy", "leaching", "cyanidation"]

    def make(self, rng: SeededRNG):
        x = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]))   # mol Au
        # 4 Au + 8 NaCN + O2 + 2 H2O -> 4 Na[Au(CN)2] + 4 NaOH : 1 mol Au needs 2 mol NaCN
        nacn = 2 * x
        values = [nacn, x, 4 * x, x / 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Gold is leached by cyanide: $4\\text{{Au}} + 8\\text{{NaCN}} + \\text{{O}}_2 + 2\\text{{H}}_2\\text{{O}} "
                f"\\rightarrow 4\\text{{Na}}[\\text{{Au}}(\\text{{CN}})_2] + 4\\text{{NaOH}}$. The moles of NaCN required to "
                f"leach ${x}\\,\\text{{mol}}$ of Au are"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "8 mol NaCN per 4 mol Au ⇒ 2 mol NaCN per mol Au.",
                "steps": [
                    {"stepNumber": 1, "title": "Stoichiometric ratio", "bodyLatex": f"$\\dfrac{{8}}{{4}} \\times {x} = {latex_expr(nacn)}\\,\\text{{mol NaCN}}$."},
                ],
                "verification_note": f"sympy: 2*x = {nacn} mol NaCN.",
            },
        }
