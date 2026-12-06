"""Regression checks for Phase-20 M02 review: answer-domain and active variety.

Run: python scripts/generators/test_m02_domains.py
The checks cover emitted artifacts and fresh seeded draws, not just one bank.
"""
from pathlib import Path
import json
from collections import Counter
import re
import sys
import unittest

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generators.base import SeededRNG
from generators.units.M02 import M02Gram, M02UniqueCount
from generators.verify_bank import _latex_num

ROOT = Path(__file__).resolve().parents[2]


class M02DomainRegression(unittest.TestCase):
    def test_all_types_have_exactly_four_questions(self):
        from generators.bank_builder import unit_classes, build_unit
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M02.json").read_text())
        counts = Counter(q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]
                         for q in bank["questions"])
        self.assertEqual(counts, Counter({tpl: 4 for _, tpl in unit_classes("M02")}))
        self.assertEqual(len(counts), 41)
        self.assertEqual(bank["questionCount"], 164)
        self.assertEqual(bank["maxTwelfths"], 1968)
        self.assertEqual([q["qNumber"] for q in bank["questions"]], list(range(1, 165)))
        # Never recycle removed legacy IDs for other questions.
        expected_ids = ([f"unlim-M02-q{i:03d}" for start in (1, 11, 21, 31)
                         for i in range(start, start + 4)] +
                        [f"unlim-M02-q{i:03d}" for i in range(41, 189)])
        self.assertEqual([q["id"] for q in bank["questions"]], expected_ids)
        rebuilt, solutions = build_unit("M02")
        self.assertEqual(rebuilt, bank)
        stored = json.loads((ROOT / "_data/solutions/practice-unlimited-M02.solutions.json").read_text())
        self.assertEqual(solutions, stored["solutions"])

    def check_options(self, question, answer, upper=None):
        values = [_latex_num(o["latex"].strip("$")) for o in question["options"]]
        self.assertEqual(len(set(values)), 4)
        self.assertTrue(all(v.is_integer and v >= 0 for v in values))
        if upper is not None:
            self.assertTrue(all(v <= upper for v in values))
        self.assertEqual(sum(v == answer for v in values), 1)
        correct = question.get("correct_letters") or question["key"]["correct"]
        self.assertEqual([o["id"] for o, v in zip(question["options"], values)
                          if v == answer], correct)

    def test_fresh_seed_domains(self):
        accepted = {M02Gram: 0, M02UniqueCount: 0}
        for cls in accepted:
            for seed in range(128):
                try:
                    q = cls().make(SeededRNG(seed))
                except AssertionError:
                    continue  # Generator explicitly rejects a degenerate draw.
                p = {k: int(v) for k, v in re.findall(
                    r"\$([a-z]+)=(-?\d+)\$", q["stem"])}
                if cls is M02Gram:
                    V = sp.Matrix([[1, p["a"], 0], [0, 1, p["b"]],
                                   [p["c"], 0, 1]])
                    self.check_options(q, (V*V.T).det())
                    self.assertTrue(all(sp.sqrt(_latex_num(o["latex"].strip("$"))).is_integer
                                        for o in q["options"]))
                else:
                    n = p["n"]
                    answer = sum(t != p["a"] and t != p["b"]
                                 for t in range(1, n+1))
                    self.check_options(q, answer, upper=n)
                accepted[cls] += 1
        self.assertTrue(all(n >= 64 for n in accepted.values()), accepted)

    def test_emitted_domains_and_active_variety(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M02.json").read_text())
        multiplicities = []
        counts = {"det_gram": 0, "det_unique_count": 0}
        for q in bank["questions"]:
            template = q["key"]["sourceRef"].split("generator ")[1].split("(")[0].strip()
            p = {k: int(v) for k, v in re.findall(
                r"\$([a-z]+)=(-?\d+)\$", q["stemLatex"])}
            if template == "det_gram":
                V = sp.Matrix([[1, p["a"], 0], [0, 1, p["b"]], [p["c"], 0, 1]])
                self.check_options(q, (V*V.T).det())
                self.assertTrue(all(sp.sqrt(_latex_num(o["latex"].strip("$"))).is_integer
                                    for o in q["options"]))
                counts[template] += 1
            elif template == "det_unique_count":
                n = p["n"]
                answer = sum(t != p["a"] and t != p["b"] for t in range(1, n+1))
                self.check_options(q, answer, upper=n)
                counts[template] += 1
            elif template == "det_factor_multiplicity":
                multiplicities.append(p["m"])
        self.assertEqual(counts, {"det_gram": 4, "det_unique_count": 4})
        self.assertEqual(len(multiplicities), 4)
        self.assertEqual(len(set(multiplicities)), 4)


if __name__ == "__main__":
    unittest.main()
