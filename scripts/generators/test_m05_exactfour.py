"""Regression checks for the Phase-20 M05 JELET-focused bank + exact-four normalization.

Run: python scripts/generators/test_m05_exactfour.py

Every M05 template — the 4 legacy 2D templates and all 24 JELET-focused 3D
Vector Algebra templates (23 Tier-1 PYQ-backed + 1 Tier-2 canonical syllabus
gap) — emits exactly 4 questions (28 * 4 = 112 questions, maxTwelfths = 1344).
The first four seeded draws of each legacy template retain their shipped IDs,
stems, options, keys, seed traces and solutions; the six surplus draws per
legacy template (q005-q010, q015-q020, q025-q030, q035-q040) are permanently
retired and never reused; new templates start at unlim-M05-q041..q136.
Display qNumber is compacted 1..112.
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
from generators.units.M05 import (
    M05SectionExternalMagSq,
    M05DecompPerpMagSq,
    M05ZeroSumAngleCos,
    M05WorkDoneResultant,
    M05MomentOfForceDir,
    M05TetrahedronFourthVertex,
    M05VTPBacCabDot,
    M05LinearComb3DCoeffs,
)
from generators.verify_bank import SPECS, _extract_params, _latex_num

ROOT = Path(__file__).resolve().parents[2]

LEGACY_M05 = ["vector_dot", "vector_cross_mag", "vector_magnitude", "vector_projection"]
RETAINED_LEGACY_SEEDS = {
    "vector_dot": [20000, 20100, 20200, 20300],
    "vector_cross_mag": [21000, 21100, 21200, 21300],
    "vector_magnitude": [22000, 22100, 22202, 22300],
    "vector_projection": [23000, 23100, 23200, 23300],
}
REMOVED_LEGACY_IDS = {
    f"unlim-M05-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}


class M05ExactFourRegression(unittest.TestCase):
    def test_all_types_have_exactly_four_questions(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M05.json").read_text())
        counts = Counter(q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]
                         for q in bank["questions"])
        self.assertEqual(counts, Counter({tpl: 4 for _, tpl in unit_classes("M05")}))
        self.assertEqual(len(counts), 28)
        self.assertEqual(bank["questionCount"], 112)
        self.assertEqual(bank["maxTwelfths"], 1344)
        self.assertEqual([q["qNumber"] for q in bank["questions"]], list(range(1, 113)))
        expected_ids = (
            [f"unlim-M05-q{start + k:03d}" for start in (1, 11, 21, 31) for k in range(4)]
            + [f"unlim-M05-q{i:03d}" for i in range(41, 137)]
        )
        actual_ids = [q["id"] for q in bank["questions"]]
        self.assertEqual(actual_ids, expected_ids)
        self.assertTrue(REMOVED_LEGACY_IDS.isdisjoint(actual_ids))

    def test_retained_legacy_draws_keep_their_seed_traces(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M05.json").read_text())
        for tpl in LEGACY_M05:
            qs = [q for q in bank["questions"]
                  if q["key"]["sourceRef"].startswith(f"Unlimited generator {tpl} (")]
            self.assertEqual(len(qs), 4, tpl)
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M05.json").read_text())
        rebuilt, solutions = build_unit("M05")
        self.assertEqual(rebuilt, bank)
        stored = json.loads((ROOT / "_data/solutions/practice-unlimited-M05.solutions.json").read_text())
        self.assertEqual(solutions, stored["solutions"])
        self.assertEqual(set(stored["solutions"]), {q["id"] for q in bank["questions"]})

    def check_options(self, question, answer):
        values = [_latex_num(o["latex"].strip("$")) for o in question["options"]]
        self.assertEqual(len(set(values)), 4)
        self.assertEqual(sum(sp.simplify(v - answer) == 0 for v in values), 1)
        correct = question.get("correct_letters") or question["key"]["correct"]
        self.assertEqual([o["id"] for o, v in zip(question["options"], values)
                          if sp.simplify(v - answer) == 0], correct)

    def test_fresh_seed_domains_across_all_seven_blocks(self):
        """Independent vector/geometric checks on fresh draws across all 7 M05 blocks."""
        classes = (
            M05SectionExternalMagSq,
            M05DecompPerpMagSq,
            M05ZeroSumAngleCos,
            M05WorkDoneResultant,
            M05MomentOfForceDir,
            M05TetrahedronFourthVertex,
            M05VTPBacCabDot,
            M05LinearComb3DCoeffs,
        )
        accepted = {cls.__name__: 0 for cls in classes}
        for seed in range(900, 1080):
            for cls in classes:
                try:
                    q = cls().make(SeededRNG(seed))
                except AssertionError:
                    continue
                spec = SPECS[cls.template]
                p = _extract_params(spec, q["stem"])
                self.assertIsNotNone(p, cls.template)
                if cls is M05DecompPerpMagSq:
                    a = sp.Matrix([p["a1"], p["a2"], p["a3"]])
                    b = sp.Matrix([p["b1"], p["b2"], p["b3"]])
                    a_par = (a.dot(b) / b.dot(b)) * b
                    a_perp = a - a_par
                    self.assertEqual(sp.simplify(a_perp.dot(b)), 0)
                    ans = sp.simplify(a_perp.dot(a_perp))
                elif cls is M05VTPBacCabDot:
                    a = sp.Matrix([p["a1"], p["a2"], p["a3"]])
                    b = sp.Matrix([p["b1"], p["b2"], p["b3"]])
                    c = sp.Matrix([p["c1"], p["c2"], p["c3"]])
                    w_cross = a.cross(b.cross(c))
                    w_baccab = a.dot(c) * b - a.dot(b) * c
                    self.assertEqual(w_cross, w_baccab)
                    ans = sp.simplify(w_cross.dot(sp.Matrix([1, 2, 3])))
                elif cls is M05TetrahedronFourthVertex:
                    ans = spec["compute"](p)
                    vol6 = sp.Matrix([
                        [p["b1"] - p["a1"], p["b2"] - p["a2"], p["b3"] - p["a3"]],
                        [p["c1"] - p["a1"], p["c2"] - p["a2"], p["c3"] - p["a3"]],
                        [p["x0"] - p["a1"], p["y0"] - p["a2"], ans - p["a3"]],
                    ]).det()
                    self.assertEqual(sp.simplify(vol6 - 6 * p["V"]), 0)
                else:
                    ans = spec["compute"](p)
                self.check_options(q, ans)
                accepted[cls.__name__] += 1
        self.assertTrue(all(n >= 35 for n in accepted.values()), accepted)

    def test_every_extracted_parameter_is_active_and_no_near_duplicates(self):
        """Every parameter extracted by SPECS[tpl] must strictly affect compute(p), and no near-duplicates exist."""
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M05.json").read_text())
        by_tpl = {}
        seen_near = {}
        for q in bank["questions"]:
            tpl = q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]
            by_tpl.setdefault(tpl, []).append(q["stemLatex"])
            if tpl not in LEGACY_M05:
                nums = tuple(sorted(re.findall(r"-?\d+", q["stemLatex"])))
                skel = re.sub(r"-?\d+", "N", q["stemLatex"])
                correct_opt = next(o["latex"] for o in q["options"] if o["id"] == q["key"]["correct"][0])
                sig = (skel, nums, correct_opt)
                self.assertNotIn(sig, seen_near, f"Near-duplicate between {seen_near.get(sig)} and {q['id']}")
                seen_near[sig] = q["id"]

        deltas = (
            sp.Integer(1), sp.Integer(2), sp.Integer(5),
            sp.Rational(1, 3), sp.Rational(3, 7),
            sp.Integer(-1), sp.Integer(-5),
        )
        for _, tpl in unit_classes("M05"):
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
