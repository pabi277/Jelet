"""Regression checks for the Phase-20 M04 expansion + exact-four normalization.

Run: python scripts/generators/test_m04_exactfour.py

Every M04 template — the 4 legacy templates and all 82 added templates (77
Tier-1 PYQ-backed + 5 Tier-2 canonical syllabus gaps) — emits exactly 4
questions (86 * 4 = 344 questions, maxTwelfths = 4128). The first four seeded
draws of each legacy template retain their shipped IDs, stems, options, keys,
seed traces and solutions; the six surplus draws per legacy template
(q005-q010, q015-q020, q025-q030, q035-q040) are removed and never reused.
Display qNumber is compacted 1..344; new questions take unlim-M04-q041..q368.
"""
from collections import Counter
import json
from pathlib import Path
import re
import sys
import unittest

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generators.base import SeededRNG
from generators.bank_builder import build_unit, unit_classes
from generators.units.M04 import (
    M04PolarDistancePoints,
    M04TriangleOrthocentreSum,
    M04CircleCommonTangentsCount,
    M04ParabolaCommonTangentIntercept,
    M04EllipseChordMidpointIntercept,
    M04ConicGeneralCentreSum,
)
from generators.verify_bank import SPECS, _extract_params, _latex_num

ROOT = Path(__file__).resolve().parents[2]

LEGACY_M04 = ["coord_distance", "coord_slope", "coord_y_intercept", "coord_line_at_x"]
RETAINED_LEGACY_SEEDS = {
    "coord_distance": [19000, 19100, 19200, 19300],
    "coord_slope": [20000, 20100, 20200, 20300],
    "coord_y_intercept": [21000, 21100, 21200, 21300],
    "coord_line_at_x": [22000, 22100, 22200, 22300],
}
REMOVED_LEGACY_IDS = {
    f"unlim-M04-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}


class M04ExactFourRegression(unittest.TestCase):
    def test_all_types_have_exactly_four_questions(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M04.json").read_text())
        counts = Counter(q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]
                         for q in bank["questions"])
        self.assertEqual(counts, Counter({tpl: 4 for _, tpl in unit_classes("M04")}))
        self.assertEqual(len(counts), 86)
        self.assertEqual(bank["questionCount"], 344)
        self.assertEqual(bank["maxTwelfths"], 4128)
        self.assertEqual([q["qNumber"] for q in bank["questions"]], list(range(1, 345)))
        expected_ids = (
            [f"unlim-M04-q{i:03d}" for start in (1, 11, 21, 31) for i in range(start, start + 4)] +
            [f"unlim-M04-q{i:03d}" for i in range(41, 369)]
        )
        actual_ids = [q["id"] for q in bank["questions"]]
        self.assertEqual(actual_ids, expected_ids)
        self.assertTrue(REMOVED_LEGACY_IDS.isdisjoint(actual_ids))

    def test_retained_legacy_draws_keep_their_seed_traces(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M04.json").read_text())
        for tpl in LEGACY_M04:
            qs = [q for q in bank["questions"]
                  if q["key"]["sourceRef"].startswith(f"Unlimited generator {tpl} (")]
            self.assertEqual(len(qs), 4, tpl)
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M04.json").read_text())
        rebuilt, solutions = build_unit("M04")
        self.assertEqual(rebuilt, bank)
        stored = json.loads((ROOT / "_data/solutions/practice-unlimited-M04.solutions.json").read_text())
        self.assertEqual(solutions, stored["solutions"])
        self.assertEqual(set(stored["solutions"]), {q["id"] for q in bank["questions"]})

    def check_options(self, question, answer):
        values = [_latex_num(o["latex"].strip("$")) for o in question["options"]]
        self.assertEqual(len(set(values)), 4)
        self.assertEqual(sum(sp.simplify(v - answer) == 0 for v in values), 1)
        correct = question.get("correct_letters") or question["key"]["correct"]
        self.assertEqual([o["id"] for o, v in zip(question["options"], values)
                          if sp.simplify(v - answer) == 0], correct)

    def test_fresh_seed_domains_across_all_six_blocks(self):
        """Independent Cartesian/algebraic checks on fresh draws across all 6 M04 blocks."""
        classes = (
            M04PolarDistancePoints,
            M04TriangleOrthocentreSum,
            M04CircleCommonTangentsCount,
            M04ParabolaCommonTangentIntercept,
            M04EllipseChordMidpointIntercept,
            M04ConicGeneralCentreSum,
        )
        accepted = {cls.__name__: 0 for cls in classes}
        for seed in range(700, 820):
            for cls in classes:
                try:
                    q = cls().make(SeededRNG(seed))
                except AssertionError:
                    continue
                spec = SPECS[cls.template]
                p = _extract_params(spec, q["stem"])
                self.assertIsNotNone(p, cls.template)
                if cls is M04PolarDistancePoints:
                    # Convert polar points to Cartesian and compute Euclidean distance
                    x1 = p["r1"] * sp.cos(p["t1"])
                    y1 = p["r1"] * sp.sin(p["t1"])
                    x2 = p["r2"] * sp.cos(p["t2"])
                    y2 = p["r2"] * sp.sin(p["t2"])
                    ans = sp.simplify(sp.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2))
                elif cls is M04TriangleOrthocentreSum:
                    # Altitude dot-product system (H - A).(C - B) = 0, (H - B).(C - A) = 0
                    hx, hy = sp.symbols("hx hy")
                    sol = sp.solve([
                        (hx - p["x1"]) * (p["x3"] - p["x2"]) + (hy - p["y1"]) * (p["y3"] - p["y2"]),
                        (hx - p["x2"]) * (p["x3"] - p["x1"]) + (hy - p["y2"]) * (p["y3"] - p["y1"]),
                    ], [hx, hy])
                    ans = sp.simplify(sol[hx] + sol[hy])
                elif cls is M04CircleCommonTangentsCount:
                    ans = spec["compute"](p)
                    self.assertIn(int(ans), {0, 1, 2, 3, 4})
                elif cls is M04ParabolaCommonTangentIntercept:
                    # Common tangent y = m x + p1/m satisfies x^2 = 4*p2*(m*x + p1/m)
                    # Discriminant in x is 16*p2^2*m^2 + 16*p2*p1/m = 0 => m^3 = -p1/p2
                    m_val = -(p["p1"] / p["p2"]) ** sp.Rational(1, 3)
                    ans = sp.simplify(p["p1"] / m_val)
                elif cls is M04EllipseChordMidpointIntercept:
                    # T = S_1 on x^2/A^2 + y^2/B^2 = 1 at y = 0
                    ans = sp.simplify((p["x1"] ** 2 / p["A"] ** 2 + p["y1"] ** 2 / p["B"] ** 2) * p["A"] ** 2 / p["x1"])
                else:  # M04ConicGeneralCentreSum
                    cx, cy = sp.symbols("cx cy")
                    F = (p["p"] * cx ** 2 + 2 * p["h"] * cx * cy + p["q"] * cy ** 2 +
                         2 * p["g"] * cx + 2 * p["f"] * cy)
                    sol = sp.solve([sp.diff(F, cx), sp.diff(F, cy)], [cx, cy])
                    ans = sp.simplify(sol[cx] + sol[cy])
                self.check_options(q, ans)
                accepted[cls.__name__] += 1
        self.assertTrue(all(n >= 40 for n in accepted.values()), accepted)

    def test_every_extracted_parameter_is_active(self):
        """Every parameter extracted by SPECS[tpl] must strictly affect compute(p)."""
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M04.json").read_text())
        by_tpl = {}
        for q in bank["questions"]:
            tpl = q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]
            by_tpl.setdefault(tpl, []).append(q["stemLatex"])

        deltas = (
            sp.Integer(1), sp.Integer(2), sp.Integer(5), sp.Integer(15),
            sp.Rational(1, 3), sp.Rational(3, 7), sp.pi / 12,
            sp.Integer(-1), sp.Integer(-15),
        )
        for _, tpl in unit_classes("M04"):
            spec = SPECS[tpl]
            pdicts = [_extract_params(spec, st) for st in by_tpl[tpl]]
            for k in spec["params"]:
                changed = False
                for bp in pdicts:
                    v0 = sp.simplify(spec["compute"](bp))
                    for d in deltas:
                        pp = dict(bp)
                        pp[k] = bp[k] + d
                        try:
                            v1 = sp.simplify(spec["compute"](pp))
                            if v1.is_real is False or v1.has(sp.zoo, sp.oo, -sp.oo, sp.nan):
                                continue
                            if sp.simplify(v1 - v0) != 0:
                                changed = True
                                break
                        except Exception:
                            continue
                    if changed:
                        break
                self.assertTrue(changed, f"Dead/inactive parameter {k!r} in {tpl}")


if __name__ == "__main__":
    unittest.main()
