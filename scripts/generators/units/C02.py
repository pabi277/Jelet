"""C02 · Chemical Bonding — SymPy-verified procedural generators.

Bond order (from bonding/antibonding electrons), formal charge
(FC = valence − lone − bonds/2), number of bonds in a Lewis structure,
and electrons in a bond (2 per bond).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class C02BondOrder(BaseGenerator):
    unit_id = "C02"; subject_id = "CHEM"; template = "bond_bond_order"
    difficulty = "medium"; tags = ["bonding", "bond-order"]

    def make(self, rng: SeededRNG):
        bo = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        an = sp.Integer(rng.choice([0, 1, 2]))
        order = sp.simplify((bo - an) / 2)
        values = [order, bo - an, order / 2, order + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [order, order + 1, order - 1, order + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A molecule has ${bo}$ bonding electrons and ${an}$ antibonding electrons. "
                f"The bond order is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\text{{Bond order}}=\\dfrac{{\\text{{bonding}}-\\text{{antibonding}}}}{{2}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply bond order = (b − a)/2",
                     "bodyLatex": f"$\\text{{Bond order}} = \\frac{{{bo}-{an}}}{{2}} = {latex_expr(order)}$."},
                ],
                "verification_note": f"sympy: bond order = (b-a)/2 = {order}.",
            },
        }


class C02FormalCharge(BaseGenerator):
    unit_id = "C02"; subject_id = "CHEM"; template = "bond_formal_charge"
    difficulty = "medium"; tags = ["bonding", "formal-charge"]

    def make(self, rng: SeededRNG):
        val = sp.Integer(rng.choice([4, 5, 6]))
        lone = sp.Integer(rng.choice([0, 2, 4]))
        bonds = sp.Integer(rng.choice([1, 2, 3]))
        fc = sp.simplify(val - lone - bonds)
        values = [fc, val - lone, fc / 2, fc + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [fc, fc + 1, fc - 1, fc + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An atom has valence electrons $={val}$, lone-pair electrons $={lone}$ and "
                f"$={bonds}$ bonding electrons. Its formal charge is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$FC=\\text{{valence}}-\\text{{lone}}-\\text{{bonds}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply FC = valence − lone − bonds",
                     "bodyLatex": f"$FC = {val} - {lone} - {bonds} = {latex_expr(fc)}$."},
                ],
                "verification_note": f"sympy: FC = val - lone - bonds = {fc}.",
            },
        }


class C02BondElectrons(BaseGenerator):
    unit_id = "C02"; subject_id = "CHEM"; template = "bond_electrons"
    difficulty = "easy"; tags = ["bonding", "electrons"]

    def make(self, rng: SeededRNG):
        bonds = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        e = sp.simplify(2 * bonds)
        values = [e, bonds, e / 2, e + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [e, e + 1, e - 1, e + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A molecule has $={bonds}$ covalent bonds. The total electrons in these bonds is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\text{{electrons}}=2\\times\\text{{bonds}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply electrons = 2 × bonds",
                     "bodyLatex": f"$\\text{{electrons}} = 2\\cdot{bonds} = {latex_expr(e)}$."},
                ],
                "verification_note": f"sympy: electrons = 2*bonds = {e}.",
            },
        }


class C02OctetElectrons(BaseGenerator):
    unit_id = "C02"; subject_id = "CHEM"; template = "bond_octet"
    difficulty = "easy"; tags = ["bonding", "octet"]

    def make(self, rng: SeededRNG):
        shells = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        e = sp.simplify(2 * shells)
        values = [e, shells, e / 2, e + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [e, e + 1, e - 1, e + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An atom completes its octet across ${shells}$ electron shells (each holding 2 "
                f"electrons in this model). The total electrons needed is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\text{{total}}=2\\times\\text{{shells}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply total = 2 × shells",
                     "bodyLatex": f"$\\text{{total}} = 2\\cdot{shells} = {latex_expr(e)}$."},
                ],
                "verification_note": f"sympy: total = 2*shells = {e}.",
            },
        }
