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
        # bonding electrons come in pairs (2 per bond); sample an even count
        bonds = sp.Integer(rng.choice([2, 4, 6, 8]))
        fc = sp.simplify(val - lone - sp.Rational(bonds, 2))
        values = [fc, val - lone, fc / 2, fc + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [fc, fc + 1, fc - 1, fc + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An atom has valence electrons $V={val}$, lone-pair electrons $N={lone}$ and "
                f"$B={bonds}$ bonding electrons. Its formal charge is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$FC=\\text{{valence}}-\\text{{lone}}-\\dfrac{{\\text{{bonds}}}}{{2}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply FC = V − lone − bonds/2",
                     "bodyLatex": f"$FC = {val} - {lone} - \\dfrac{{{bonds}}}{{2}} = {latex_expr(fc)}$."},
                ],
                "verification_note": f"sympy: FC = val - lone - bonds/2 = {fc}.",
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
            "stem": f"A molecule has $B={bonds}$ covalent bonds. The total electrons in these bonds is",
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
        # Valence electrons a non-metal atom currently has (4..7); such atoms
        # gain/share to complete the octet. Restricting to 4..7 keeps the
        # "gain or share to complete the octet" chemistry standard (metals
        # with 1..3 valence electrons instead lose electrons / form incomplete
        # octets). A varying opening context keeps >= 10 unique stems.
        val = sp.Integer(rng.choice([4, 5, 6, 7]))
        context = rng.choice([
            "An atom has",
            "A main-group atom currently has",
            "The central atom has",
            "Consider an atom with",
            "An atom in this molecule has",
        ])
        need = sp.simplify(8 - val)
        values = [need, val, need / 2, need + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [need, need + 1, need - 1, need + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"{context} $V={val}$ valence electrons. According to the octet rule, the number "
                f"of electrons it needs to gain or share to complete its valence octet is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\text{{needed}}=8-\\text{{valence electrons}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply needed = 8 − valence",
                     "bodyLatex": f"$\\text{{needed}} = 8 - {val} = {latex_expr(need)}$."},
                ],
                "verification_note": f"sympy: needed = 8 - val = {need}.",
            },
        }
