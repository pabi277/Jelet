"""Regression checks for the Phase-20 M07 JELET-focused exact-four bank.

Run: python scripts/generators/test_m07_exactfour.py

The 4 legacy templates and 36 new Application-of-Derivative templates each
emit exactly four questions (40 * 4 = 160). The first four legacy draws retain
their shipped IDs and payloads; retired legacy slots are never reused.
"""
from collections import Counter
import hashlib
import inspect
import json
from pathlib import Path
import re
import sys
import unittest

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generators.base import SeededRNG
from generators.bank_builder import EXACT_FOUR_UNITS, LEGACY_ID_SLOTS, build_unit, unit_classes
from generators.verify_bank import SPECS, _extract_params, _parse_value

ROOT = Path(__file__).resolve().parents[2]
LEGACY_M07 = ["max_value", "rate_of_change", "minimizer_x", "normal_slope"]
RETAINED_LEGACY_SEEDS = {
    "max_value": [22000, 22100, 22200, 22301],
    "rate_of_change": [23000, 23100, 23200, 23300],
    "minimizer_x": [24000, 24100, 24201, 24300],
    "normal_slope": [25000, 25100, 25200, 25300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-M07-q001": "a03e08674ff946e4f7ce2a88508cdfc96b69f23bd1cc1fc78f48f62dbfbe98a8",
    "unlim-M07-q002": "e9f77c5dc70009804056cf6055f2bd108ceb8cfd2241d2f3b6fa3efaf85aab47",
    "unlim-M07-q003": "995dc524566f005a2e3bb0c414d59c637511e32844cd85d41e6eedc52681ebad",
    "unlim-M07-q004": "5f0fdcd811f2d02de7bdbe7fef5125954abe900f08050393a75fe17808b3c192",
    "unlim-M07-q011": "cfa2d0b15b6e0785994af8bd3bf33a24f464e3cac72d32a6cda1275e99c2e567",
    "unlim-M07-q012": "602463c218ca0685074257d7cdb4dadb2bd3d8caf1983c47afc01f378d5c4d66",
    "unlim-M07-q013": "1d0e3d1bd1557c1694e4ae9f12e3391e8b139b8cefc2da0a7cd7f9b8156563aa",
    "unlim-M07-q014": "9b62862eb05b99fef71a8d881db422af0703fb3c0b51b5262b5d044088502d8b",
    "unlim-M07-q021": "ee10e92dde87a98fc087634547552a643d6330d723cfc5bd58fb221548020e38",
    "unlim-M07-q022": "373a2f51eea1b2ffbc44df565d11c35be968b0975c2c595e60d14d7526f231b8",
    "unlim-M07-q023": "752b93a73acf526ec25b6beadb4ac1bc750edeeb27272539df38f00c9f90cb6a",
    "unlim-M07-q024": "931645a63167006085a126b7bf673f0290a697205ec39038ee4263fbdb315fa2",
    "unlim-M07-q031": "bf8996abcb56d25f90d040955a17dcb47e5daa7394809cd0bfaeaf8b3ceb7529",
    "unlim-M07-q032": "f8e3105117d59397cfc6b716d5bc1cc7725fc2b3d4854f5368ad6f1c2271d943",
    "unlim-M07-q033": "fe0d051db17776719fe77be14b304cdf638da642d58d220f8ee346efcec62938",
    "unlim-M07-q034": "3e063bf86ae7fd56549e6f6909e632c717217a6f5f3cacca41876674880df920",
}
REMOVED_LEGACY_IDS = {
    f"unlim-M07-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}


def _tpl_of(q: dict) -> str:
    return q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]


class M07ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-M07.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-M07.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("M07", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("M07"), set(LEGACY_M07))
        entries = unit_classes("M07")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_M07)
        self.assertEqual(len(entries), 40)
        self.assertEqual(
            Counter(_tpl_of(q) for q in self.bank["questions"]),
            Counter({tpl: 4 for _, tpl in entries}),
        )
        self.assertEqual((self.bank["questionCount"], self.bank["maxTwelfths"]), (160, 1920))
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]], list(range(1, 161)))
        expected_ids = (
            [f"unlim-M07-q{start + k:03d}" for start in (1, 11, 21, 31) for k in range(4)]
            + [f"unlim-M07-q{i:03d}" for i in range(41, 185)]
        )
        actual_ids = [q["id"] for q in self.bank["questions"]]
        self.assertEqual(actual_ids, expected_ids)
        self.assertTrue(REMOVED_LEGACY_IDS.isdisjoint(actual_ids))

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        by_id = {q["id"]: q for q in self.bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": self.sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_M07:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("M07")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_active_parameters_and_exact_derivation(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertIn(tpl, SPECS)
            spec = SPECS[tpl]
            params = _extract_params(spec, q["stemLatex"])
            self.assertIsNotNone(params, f"Regex failed for {tpl}: {q['stemLatex']}")
            base = sp.simplify(spec["compute"](params))
            keyed = [o for o in q["options"] if o["id"] in q["key"]["correct"]]
            self.assertEqual(len(keyed), 1, q["id"])
            self.assertEqual(sp.simplify(_parse_value(keyed[0]["latex"]) - base), 0, q["id"])
            for name, value in params.items():
                changed = False
                for delta in (1, 2, 3, -1, -2, -3, 4, -4, 5, -5):
                    trial = dict(params)
                    candidate = value + delta
                    if value > 0 and candidate <= 0:
                        continue
                    trial[name] = candidate
                    try:
                        new = sp.simplify(spec["compute"](trial))
                        if new.is_finite and sp.simplify(new - base) != 0:
                            changed = True
                            break
                    except Exception:
                        continue
                self.assertTrue(changed, f"Inactive parameter {name!r} in {tpl}: {params}")

    def test_multiseed_stress_and_latex_hygiene(self):
        for cls, tpl in unit_classes("M07")[4:]:
            spec = SPECS[tpl]
            ok = 0
            stems = set()
            for seed in range(90000, 90200):
                try:
                    q = cls().generate(SeededRNG(seed))
                except AssertionError:
                    continue
                ok += 1
                stems.add(q["stem"])
                params = _extract_params(spec, q["stem"])
                self.assertIsNotNone(params, f"{tpl} seed={seed}: {q['stem']}")
                expected = sp.simplify(spec["compute"](params))
                values = [_parse_value(o["latex"]) for o in q["options"]]
                self.assertTrue(all(v is not None for v in values), f"{tpl} seed={seed}")
                for i in range(4):
                    for j in range(i + 1, 4):
                        self.assertNotEqual(sp.simplify(values[i] - values[j]), 0)
                matched = [o["id"] for o, v in zip(q["options"], values)
                           if sp.simplify(v - expected) == 0]
                self.assertEqual(matched, q["correct_letters"], f"{tpl} seed={seed}")
                texts = ([q["stem"], q["solution"]["conceptSummary"]]
                         + [s["title"] for s in q["solution"]["steps"]]
                         + [s["bodyLatex"] for s in q["solution"]["steps"]])
                for text in texts:
                    for bad in ("+ -", "- -", "+-", "--", "\\\\\\\\"):
                        self.assertNotIn(bad, text, f"{tpl} seed={seed}: {text}")
                if ok >= 12:
                    break
            self.assertGreaterEqual(ok, 12, tpl)
            self.assertGreaterEqual(len(stems), 4, tpl)

    def test_cubic_extrema_count_has_no_inactive_constant_term(self):
        questions = [q for q in self.bank["questions"] if _tpl_of(q) == "cubic_extrema_count"]
        self.assertEqual(len(questions), 4)
        for q in questions:
            # A vertical translation cannot affect f', so this family must not
            # draw or display a cosmetic constant term.
            self.assertRegex(
                q["stemLatex"],
                r"f\(x\) = x\^\{3\} \+ \d+x\^\{2\} \+ \d+x\$ is$",
            )

    def test_no_verbatim_official_pyq_parameter_tuples(self):
        for q in self.bank["questions"][16:]:
            tpl, stem = _tpl_of(q), q["stemLatex"]
            if tpl == "max_product_linear_constraint":
                self.assertNotIn("$3x + 4y = 5$", stem)
            elif tpl == "rectangle_triangle_max_area":
                self.assertNotIn("legs $12$ and $16$", stem)
            elif tpl == "cone_cylinder_volume_ratio":
                self.assertNotIn("semi-vertical angle $30", stem)
            elif tpl == "interp_error_bound":
                self.assertNotIn(r"h = \dfrac{1}{100}", stem)
            elif tpl == "normal_hyperbola_chord":
                self.assertNotIn("$xy = e^{2}$", stem)

    def test_docstring_tier_tags_and_exam_years(self):
        t1 = t2 = 0
        for cls, tpl in unit_classes("M07")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (17, 19))

    def test_verify_bank_rejects_tampered_constraints(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        s = first["cone_wetted_rate"]
        rejected("cone_wetted_rate", re.sub(r"\$(\d+)\$ cm in radius", "$99$ cm in radius", s, count=1))
        s = first["cubic_derivative_min"]
        rejected("cubic_derivative_min", re.sub(r"x\^\{3\} \+ \d+x", "x^{3} + 99x", s, count=1))
        s = first["piecewise_max_value"]
        p = _extract_params(SPECS["piecewise_max_value"], s)
        rejected("piecewise_max_value", s.replace(f"+ {p['b']}x", "+ 0x", 1))
        s = first["global_max_endpoint"]
        rejected("global_max_endpoint", re.sub(r"interval \$\[\d+", "interval $[0", s, count=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
