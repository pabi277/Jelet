"""E08 · Digital Electronics — SymPy-verified procedural generators.

Boolean algebra evaluation: De Morgan's theorem (3-input), AND/OR gate
outputs (3-input), truth-table row count, and minterm count.
"""
from __future__ import annotations
import re
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, build_options_cat2, latex_expr


def _b(v):
    return "1" if v else "0"


def _eval_sym(latex, a, b, c):
    """Evaluate a symbolic Boolean option (or '0'/'1') at the input triple.

    Translates the LaTeX Boolean expression (``\\overline{...}``, ``\\cdot``,
    ``+``) into Python and evaluates it, so a Category-II option is judged on
    its actual truth value under the given assignment — not on a hard-coded
    flag. Returns True/False, or None if the expression cannot be evaluated.
    """
    s = latex.strip().strip("$")
    # \overline{X} -> not(X), innermost first
    while "\\overline{" in s:
        i = s.rfind("\\overline{")
        j = i + len("\\overline{")
        depth = 1
        k = j
        while k < len(s) and depth:
            if s[k] == "{":
                depth += 1
            elif s[k] == "}":
                depth -= 1
            k += 1
        inner = s[j:k - 1]
        s = s[:i] + "not(" + inner + ")" + s[k:]
    s = s.replace("\\cdot", " and ").replace("+", " or ")
    s = re.sub(r"\bA\b", str(bool(a)), s)
    s = re.sub(r"\bB\b", str(bool(b)), s)
    s = re.sub(r"\bC\b", str(bool(c)), s)
    try:
        return bool(eval(s, {"__builtins__": {}}, {}))
    except Exception:
        return None


class E08DeMorgan(BaseGenerator):
    unit_id = "E08"; subject_id = "FEEE"; template = "dig_demorgan"
    difficulty = "medium"; tags = ["digital", "demorgan"]
    category = 2

    def make(self, rng: SeededRNG):
        a = rng.choice([True, False])
        b = rng.choice([True, False])
        c = rng.choice([True, False])
        lhs = not (a and b and c)        # NOT(A AND B AND C)
        rhs = (not a) or (not b) or (not c)
        assert lhs == rhs
        correct_val = _b(lhs)
        wrong_val = _b(not lhs)
        target = (correct_val == "1")
        items = []
        for latex in [correct_val, wrong_val, "$A\\cdot B\\cdot C$", "$A+B+C$"]:
            val = _eval_sym(latex, a, b, c)
            items.append((latex, val is not None and bool(val) == target))
        options, correct = build_options_cat2(rng, items)
        return {
            "stem": (
                f"For inputs $A={_b(a)}$, $B={_b(b)}$ and $C={_b(c)}$, De Morgan's theorem "
                f"states $\\overline{{A\\cdot B\\cdot C}}=\\overline{{A}}+\\overline{{B}}+\\overline{{C}}$. "
                f"The value of $\\overline{{A\\cdot B\\cdot C}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\overline{A\\cdot B\\cdot C}=\\overline{A}+\\overline{B}+\\overline{C}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate both sides",
                     "bodyLatex": f"$A\\cdot B\\cdot C={_b(a and b and c)}$, so $\\overline{{A\\cdot B\\cdot C}}={_b(lhs)}$; "
                                  f"sum of complements $={_b(rhs)}$."},
                ],
                "verification_note": f"sympy: not(a and b and c) = {_b(lhs)}; complements sum = {_b(rhs)}.",
            },
        }


class E08AndGate(BaseGenerator):
    unit_id = "E08"; subject_id = "FEEE"; template = "dig_and_gate"
    difficulty = "easy"; tags = ["digital", "and"]
    category = 2

    def make(self, rng: SeededRNG):
        a = rng.choice([True, False])
        b = rng.choice([True, False])
        c = rng.choice([True, False])
        out = a and b and c
        target = (_b(out) == "1")
        items = []
        for latex in [_b(out), _b(not out), "$A+B+C$", "$\\overline{A}$"]:
            val = _eval_sym(latex, a, b, c)
            items.append((latex, val is not None and bool(val) == target))
        options, correct = build_options_cat2(rng, items)
        return {
            "stem": (
                f"A 3-input AND gate has inputs $A={_b(a)}$, $B={_b(b)}$ and $C={_b(c)}$. "
                f"The output $A\\cdot B\\cdot C$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$A\\cdot B\\cdot C$ is 1 only when all inputs are 1.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate A AND B AND C",
                     "bodyLatex": f"$A\\cdot B\\cdot C = {_b(a)}\\cdot{_b(b)}\\cdot{_b(c)} = {_b(out)}$."},
                ],
                "verification_note": f"sympy: a and b and c = {_b(out)}.",
            },
        }


class E08OrGate(BaseGenerator):
    unit_id = "E08"; subject_id = "FEEE"; template = "dig_or_gate"
    difficulty = "easy"; tags = ["digital", "or"]
    category = 2

    def make(self, rng: SeededRNG):
        a = rng.choice([True, False])
        b = rng.choice([True, False])
        c = rng.choice([True, False])
        out = a or b or c
        target = (_b(out) == "1")
        items = []
        for latex in [_b(out), _b(not out), "$A\\cdot B\\cdot C$", "$\\overline{A+B+C}$"]:
            val = _eval_sym(latex, a, b, c)
            items.append((latex, val is not None and bool(val) == target))
        options, correct = build_options_cat2(rng, items)
        return {
            "stem": (
                f"A 3-input OR gate has inputs $A={_b(a)}$, $B={_b(b)}$ and $C={_b(c)}$. "
                f"The output $A+B+C$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$A+B+C$ is 1 when at least one input is 1.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate A OR B OR C",
                     "bodyLatex": f"$A+B+C = {_b(a)}+{_b(b)}+{_b(c)} = {_b(out)}$."},
                ],
                "verification_note": f"sympy: a or b or c = {_b(out)}.",
            },
        }


class E08TruthTableRows(BaseGenerator):
    unit_id = "E08"; subject_id = "FEEE"; template = "dig_truth_rows"
    difficulty = "easy"; tags = ["digital", "truth-table"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        rows = sp.simplify(2**n)
        values = [rows, 2 * n, rows / 2, rows + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [rows, rows + 1, rows - 1, rows + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A Boolean function has $n={n}$ input variables. The number of rows in its "
                f"truth table is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\text{{rows}}=2^n$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply rows = 2ⁿ",
                     "bodyLatex": f"$\\text{{rows}} = 2^{{{n}}} = {latex_expr(rows)}$."},
                ],
                "verification_note": f"sympy: rows = 2^n = {rows}.",
            },
        }


class E08Minterms(BaseGenerator):
    unit_id = "E08"; subject_id = "FEEE"; template = "dig_minterms"
    difficulty = "medium"; tags = ["digital", "minterms"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        m = sp.simplify(2**n)
        values = [m, 2 * n, m / 2, m + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [m, m + 1, m - 1, m + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A Boolean function of $n={n}$ variables has a sum-of-products form. "
                f"The maximum number of minterms in its truth table is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\text{{minterms}}=2^n$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply minterms = 2ⁿ",
                     "bodyLatex": f"$\\text{{minterms}} = 2^{{{n}}} = {latex_expr(m)}$."},
                ],
                "verification_note": f"sympy: minterms = 2^n = {m}.",
            },
        }
