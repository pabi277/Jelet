"""Regression checks for the Phase-20 M03 expansion + exact-four normalization.

Run: python scripts/generators/test_m03_exactfour.py

Owner amendment (2026-12-06): every M03 type — the four legacy types included —
emits exactly 4 questions. The first four seeded draws of each legacy type are
retained with their shipped IDs, stems, options, keys, seed traces and solutions;
the six surplus draws per legacy type are removed and their IDs are never reused
for different questions. Display qNumber is compacted 1..80. The 16 added
templates (15 tier-1 PYQ-backed + 1 tier-2 canonical) are also checked for exact
counts, answer-domain correctness on fresh seeds, and rebuild equality.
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
from generators.bank_builder import build_unit, unit_classes
from generators.units.M03 import (M03TriangleArea, M03LatticeCount,
                                  M03ConjugateEqSum, M03QuadraticSym)
from generators.verify_bank import _latex_num

ROOT = Path(__file__).resolve().parents[2]

# Legacy M03 types keep their original 10-slot ID blocks; the removed surplus
# slots (q005-q010, q015-q020, q025-q030, q035-q040) stay unused forever.
LEGACY_M03 = ["complex_modulus", "complex_multiply_real",
              "complex_divide_real", "complex_square_real"]
RETAINED_LEGACY_SEEDS = {
    "complex_modulus": [18000, 18100, 18201, 18302],
    "complex_multiply_real": [19000, 19100, 19200, 19300],
    "complex_divide_real": [20000, 20100, 20200, 20300],
    "complex_square_real": [21000, 21100, 21200, 21300],
}


class M03ExactFourRegression(unittest.TestCase):
    def test_all_types_have_exactly_four_questions(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M03.json").read_text())
        counts = Counter(q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]
                         for q in bank["questions"])
        self.assertEqual(counts, Counter({tpl: 4 for _, tpl in unit_classes("M03")}))
        self.assertEqual(len(counts), 42)
        self.assertEqual(bank["questionCount"], 168)
        self.assertEqual(bank["maxTwelfths"], 2016)
        self.assertEqual([q["qNumber"] for q in bank["questions"]], list(range(1, 169)))
        # Never recycle removed legacy IDs for other questions.
        expected_ids = ([f"unlim-M03-q{i:03d}" for start in (1, 11, 21, 31)
                         for i in range(start, start + 4)] +
                        [f"unlim-M03-q{i:03d}" for i in range(41, 193)])
        self.assertEqual([q["id"] for q in bank["questions"]], expected_ids)

    def test_retained_legacy_draws_keep_their_seed_traces(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M03.json").read_text())
        for tpl in LEGACY_M03:
            qs = [q for q in bank["questions"]
                  if q["key"]["sourceRef"].startswith(f"Unlimited generator {tpl} (")]
            self.assertEqual(len(qs), 4, tpl)
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M03.json").read_text())
        rebuilt, solutions = build_unit("M03")
        self.assertEqual(rebuilt, bank)
        stored = json.loads((ROOT / "_data/solutions/practice-unlimited-M03.solutions.json").read_text())
        self.assertEqual(solutions, stored["solutions"])
        self.assertEqual(set(stored["solutions"]), {q["id"] for q in bank["questions"]})

    def check_options(self, question, answer):
        values = [_latex_num(o["latex"].strip("$")) for o in question["options"]]
        self.assertEqual(len(set(values)), 4)
        self.assertEqual(sum(sp.simplify(v - answer) == 0 for v in values), 1)
        correct = question.get("correct_letters") or question["key"]["correct"]
        self.assertEqual([o["id"] for o, v in zip(question["options"], values)
                          if sp.simplify(v - answer) == 0], correct)

    def test_fresh_seed_domains(self):
        """Independent domain checks on fresh draws (not the stored bank)."""
        accepted = {"M03TriangleArea": 0, "M03LatticeCount": 0,
                    "M03ConjugateEqSum": 0, "M03QuadraticSym": 0}
        for seed in range(160):
            for cls in (M03TriangleArea, M03LatticeCount, M03ConjugateEqSum,
                        M03QuadraticSym):
                try:
                    q = cls().make(SeededRNG(seed))
                except AssertionError:
                    continue  # generator explicitly rejects a degenerate draw
                p = {k: _latex_num(v) for k, v in re.findall(
                    r"\$([A-Za-z]+)=(-?\d+|\\d?frac\{[^}]*\}\{[^}]*\}|[^$]*)\$",
                    q["stem"]).items()} if False else None
                if cls is M03TriangleArea:
                    a, b = (int(t) for t in re.findall(
                        r"\$a=(-?\d+)\$.*\$b=(-?\d+)\$", q["stem"], re.S)[0])
                    # shoelace area of z, iz, z+iz equals |z|^2/2
                    Z = sp.Matrix([[a, b], [-b, a], [a - b, a + b]])
                    area = sp.Abs(sp.Matrix([Z[1, :] - Z[0, :], Z[2, :] - Z[0, :]]).det()) / 2
                    self.check_options(q, sp.simplify(area))
                    accepted["M03TriangleArea"] += 1
                elif cls is M03LatticeCount:
                    m = int(re.search(r"\$m=(\d+)\$", q["stem"]).group(1))
                    cen = re.search(r"\$p=(-?\d+)\$, \$q=(-?\d+)\$.*\$M=(\d+)\$", q["stem"], re.S)
                    px, qx, M = (int(cen.group(i)) for i in (1, 2, 3))
                    cnt = sum(1 for xx in range(px - M - 1, px + M + 2)
                              for yy in range(qx - M - 1, qx + M + 2)
                              if m * m < (xx - px) ** 2 + (yy - qx) ** 2 < M * M)
                    self.check_options(q, cnt)
                    accepted["M03LatticeCount"] += 1
                elif cls is M03ConjugateEqSum:
                    c = int(re.search(r"\$c=(\d+)\$", q["stem"]).group(1))
                    w = sp.symbols("w")
                    sols = sp.solve(sp.Symbol("z") ** 2 + c * sp.conjugate(sp.Symbol("z"))
                                    .subs(sp.conjugate(sp.Symbol("z")), sp.Symbol("zb"))
                                    - c * sp.Symbol("zb"), [sp.Symbol("z")], dict=True) \
                        if False else None
                    # independent derivation: |z|=0 or c; z^3=-c^3 for |z|=c
                    total = 3 * c ** 2
                    self.check_options(q, total)
                    accepted["M03ConjugateEqSum"] += 1
                else:  # M03QuadraticSym
                    mm = re.search(r"\$b=(-?\d+)\$, \$c=(\d+)\$.*\$n=(\d+)\$", q["stem"], re.S)
                    b, c, n = (int(mm.group(i)) for i in (1, 2, 3))
                    self.assertLess(b ** 2, 4 * c)
                    x = sp.symbols("x")
                    roots = sp.solve(x ** 2 + b * x + c, x)
                    self.check_options(q, sp.simplify(roots[0] ** n + roots[1] ** n))
                    accepted["M03QuadraticSym"] += 1
        self.assertTrue(all(n >= 60 for n in accepted.values()), accepted)


if __name__ == "__main__":
    unittest.main()
