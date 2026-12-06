"""Regression checks for the Phase-20 M01 exact-four normalization.

Run: python scripts/generators/test_m01_exactfour.py

Owner amendment (2026-12-06): every M01 type — the four legacy types included —
emits exactly 4 questions. The first four seeded draws of each legacy type are
retained with their shipped IDs, stems, options, keys, seed traces and solutions;
the six surplus draws per legacy type are removed and their IDs are never reused
for different questions. Display qNumber is compacted 1..148.
"""
from pathlib import Path
import json
from collections import Counter
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generators.bank_builder import build_unit, unit_classes

ROOT = Path(__file__).resolve().parents[2]

# Legacy M01 types keep their original 10-slot ID blocks; the removed surplus
# slots (q005-q010, q015-q020, q025-q030, q035-q040) stay unused forever.
LEGACY_M01 = ["matrix_determinant", "matrix_product_entry",
              "matrix_inverse_element", "matrix_adjugate_element"]
RETAINED_LEGACY_SEEDS = {
    "matrix_determinant": [16000, 16100, 16201, 16300],
    "matrix_product_entry": [17000, 17100, 17200, 17300],
    "matrix_inverse_element": [18000, 18100, 18200, 18300],
    "matrix_adjugate_element": [19000, 19100, 19200, 19300],
}


class M01ExactFourRegression(unittest.TestCase):
    def test_all_types_have_exactly_four_questions(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M01.json").read_text())
        counts = Counter(q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]
                         for q in bank["questions"])
        self.assertEqual(counts, Counter({tpl: 4 for _, tpl in unit_classes("M01")}))
        self.assertEqual(len(counts), 37)
        self.assertEqual(bank["questionCount"], 148)
        self.assertEqual(bank["maxTwelfths"], 1776)
        self.assertEqual([q["qNumber"] for q in bank["questions"]], list(range(1, 149)))
        # Never recycle removed legacy IDs for other questions.
        expected_ids = ([f"unlim-M01-q{i:03d}" for start in (1, 11, 21, 31)
                         for i in range(start, start + 4)] +
                        [f"unlim-M01-q{i:03d}" for i in range(41, 173)])
        self.assertEqual([q["id"] for q in bank["questions"]], expected_ids)

    def test_retained_legacy_draws_keep_their_seed_traces(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M01.json").read_text())
        for tpl in LEGACY_M01:
            qs = [q for q in bank["questions"]
                  if q["key"]["sourceRef"].startswith(f"Unlimited generator {tpl} (")]
            self.assertEqual(len(qs), 4, tpl)
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M01.json").read_text())
        rebuilt, solutions = build_unit("M01")
        self.assertEqual(rebuilt, bank)
        stored = json.loads((ROOT / "_data/solutions/practice-unlimited-M01.solutions.json").read_text())
        self.assertEqual(solutions, stored["solutions"])
        # One solution per emitted question id, no orphans.
        self.assertEqual(set(stored["solutions"]), {q["id"] for q in bank["questions"]})


if __name__ == "__main__":
    unittest.main()
