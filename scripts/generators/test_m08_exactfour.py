"""Regression checks for the Phase-20 M08 JELET-focused exact-four bank.

Run: python scripts/generators/test_m08_exactfour.py

The 4 legacy templates and 18 new Partial-Differentiation templates each emit
exactly four questions (22 * 4 = 88). The first four legacy draws retain their
shipped IDs and payloads; retired legacy slots are never reused.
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
LEGACY_M08 = ["euler_homogeneous", "first_partial", "implicit_diff", "total_differential"]
RETAINED_LEGACY_SEEDS = {
    "euler_homogeneous": [12000, 12100, 12200, 12301],
    "first_partial": [13000, 13100, 13200, 13300],
    "implicit_diff": [14000, 14100, 14200, 14300],
    "total_differential": [15001, 15100, 15201, 15300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-M08-q001": "9dc12e627fd560da09ab1fe258a78750dd83eeed1895babdeaa8b521b318d644",
    "unlim-M08-q002": "a14cf85c82caf0cffcd7181d86d4e48f171a87f96c16672774d2c2fc9b9489f8",
    "unlim-M08-q003": "bdf212fb54c75889c94a0b6f6f68fd88496eccd0b0252149ead485d484d6a995",
    "unlim-M08-q004": "66a3b07fc7059a7226be3563debb7536accdb848e0cab9ee8e34933184b53954",
    "unlim-M08-q011": "826943ef1e8975865de93e7e85c1d85d2878e6b018627c4a20784d4f8d8ac0d5",
    "unlim-M08-q012": "d8298ca02b1c24ee5f03404e66eb19b37047d2dcbb7eaa31bbd990ddbcc36ae4",
    "unlim-M08-q013": "20953b013a223537aa1ac97c0a58b8727972b6397d205c554be27f3626c7d4bb",
    "unlim-M08-q014": "4708920c3466f5a4e16cce1611a389aa6ff4ab1834c99e642d4fb57f0d32002f",
    "unlim-M08-q021": "b6c162876ba69d29c15cca7c1abd2b10e13b40a808a314e4505ba7bae0407969",
    "unlim-M08-q022": "30fcacffa1f4792815c1d6405dc55edc2f3f33a532a26ed1091f145d1fd6ab12",
    "unlim-M08-q023": "c863a72c45c5feda2a8a32cc31070b71dbe5628672b54c0ad5fa311e2a483e80",
    "unlim-M08-q024": "c379e29d5f95c1b6557b6a4c7d67ebeffc5fc2b1699b08959684972ff8637c76",
    "unlim-M08-q031": "1fbf5674e042e239f93b1e6ae46acb3736f7f0c16e127ae06fbcce91dbaf2b2f",
    "unlim-M08-q032": "a952cde570333889560a0f88e706689e9d2046438bf57815f441548bdf003fae",
    "unlim-M08-q033": "f44ee16f176229e0daeb3264739c49cb880b039faa7b6e84dfd57771721bf250",
    "unlim-M08-q034": "6cd6dd6a152a76df074ce1ad1058fef44647580b15e6bd2a4ef0a473e5f0c339",
}
REMOVED_LEGACY_IDS = {
    f"unlim-M08-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}


def _tpl_of(q: dict) -> str:
    return q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]


class M08ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-M08.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-M08.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("M08", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("M08"), set(LEGACY_M08))
        entries = unit_classes("M08")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_M08)
        self.assertEqual(len(entries), 22)
        self.assertEqual(
            Counter(_tpl_of(q) for q in self.bank["questions"]),
            Counter({tpl: 4 for _, tpl in entries}),
        )
        self.assertEqual((self.bank["questionCount"], self.bank["maxTwelfths"]), (88, 1056))
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]], list(range(1, 89)))
        expected_ids = (
            [f"unlim-M08-q{start + k:03d}" for start in (1, 11, 21, 31) for k in range(4)]
            + [f"unlim-M08-q{i:03d}" for i in range(41, 113)]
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
        for tpl in LEGACY_M08:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("M08")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_active_parameters_and_exact_derivation(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "M08 new questions are Cat-I only")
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

    def test_equality_of_partials_direct_differentiation(self):
        """Round-2 blocker: the keyed a/b must come from differentiating the
        stem's own f = a x^2/y + b y^2/x, never from a closed form shared
        with the SPEC (pre-fix key at (3,4) was 448/297; truth is 640/297)."""
        a_, b_, xs, ys = sp.symbols("a b x y", positive=True)
        f_ = a_ * xs ** 2 / ys + b_ * ys ** 2 / xs
        b_of_a = sp.solve(sp.diff(f_, xs) - sp.diff(f_, ys), b_)[0]
        ratio = sp.simplify(a_ / b_of_a)
        self.assertEqual(sp.simplify(ratio.subs({xs: 3, ys: 4})),
                         sp.Rational(640, 297))
        qs = [q for q in self.bank["questions"]
              if _tpl_of(q) == "equality_of_partials"]
        self.assertEqual(len(qs), 4)
        for q in qs:
            params = _extract_params(SPECS["equality_of_partials"], q["stemLatex"])
            self.assertIsNotNone(params, q["id"])
            expected = sp.simplify(ratio.subs({xs: params["x0"], ys: params["y0"]}))
            keyed = [o for o in q["options"] if o["id"] in q["key"]["correct"]]
            self.assertEqual(len(keyed), 1, q["id"])
            self.assertEqual(
                sp.simplify(_parse_value(keyed[0]["latex"]) - expected), 0, q["id"])

    def test_multiseed_stress_and_latex_hygiene(self):
        for cls, tpl in unit_classes("M08")[4:]:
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

    def test_no_verbatim_official_pyq_stems(self):
        guards = {
            "wrapped_euler_log": ("x^{3} + x^{2}y - y^{3}",),
            "wrapped_euler_arctan_point": ("x^{3} + y^{3}}{x - y}",),
            "wrapped_euler_arcsin_point": (r"\sqrt{x^{2} + y^{2}}",),
            "second_order_euler_wrap": (r"(x\partial",),
            "pde_exponent_match": ("4kt",),
            "directional_cancellation": (r"u = \dfrac{x}{a}",),
            "equality_of_partials": ("(ax^{2} + by^{2})",),
            "three_var_log_partial_sum": ("x^{3} + y^{3}",),
            "piecewise_partial_origin": ("xy^{2} + x^{2}y",),
            "log_weighted_partial_value": (r"\sqrt{x^{2} + y^{2}}",),
            "log_power_implicit_partial": ("y^{y}",),
        }
        for q in self.bank["questions"][16:]:
            tpl, stem = _tpl_of(q), q["stemLatex"]
            for banned in guards.get(tpl, ()):
                self.assertNotIn(banned, stem, f"{tpl}: {stem}")
        # the trig-weighted log family must stay clear of the legacy 2021 k = 1 form
        for q in self.bank["questions"][16:]:
            if _tpl_of(q) == "weighted_trig_log_sum":
                self.assertNotIn(r"\tan x + \tan y", q["stemLatex"])
                self.assertIn(r"\tan^{k} x", q["stemLatex"])
                k = int(re.search(r"\$k = (\d+)\$", q["stemLatex"]).group(1))
                self.assertGreaterEqual(k, 2)
        # the second-order wrap must display the explicit operator (no (x∂+y∂)² shorthand)
        for q in self.bank["questions"][16:]:
            if _tpl_of(q) == "second_order_euler_wrap":
                self.assertIn(r"x^{2}\dfrac{\partial^{2}u}{\partial x^{2}}", q["stemLatex"])

    def test_docstring_tier_tags_and_exam_years(self):
        t1 = t2 = 0
        for cls, tpl in unit_classes("M08")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (12, 6))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        s = first["wrapped_euler_log_degree"]
        rejected("wrapped_euler_log_degree", re.sub(r"\$a = (\d+)\$, \$b = (\d+)\$",
                                                    r"$a = 2$, $b = 4$", s, count=1))
        s = first["piecewise_partial_origin"]
        rejected("piecewise_partial_origin",
                 re.sub(r"\$a = (\d+)\$", "$a = 0$", s, count=1))
        s = first["pde_exponent_match"]
        p = _extract_params(SPECS["pde_exponent_match"], s)
        rejected("pde_exponent_match",
                 s.replace("r^{%d}" % int(p["p"]), "r^{9}", 1))
        s = first["log_power_implicit_partial"]
        rejected("log_power_implicit_partial",
                 re.sub(r"where \$x = (\d+)\$", "where $x = 2$", s, count=1))
        s = first["implicit_surface_partial"]
        rejected("implicit_surface_partial",
                 re.sub(r"\(x, y, z\) = \((\d+), (\d+), (\d+)\)",
                        r"(x, y, z) = (3, 2, 5)", s, count=1))
        s = first["weighted_trig_log_sum"]
        rejected("weighted_trig_log_sum", re.sub(r"\$k = (\d+)\$", "$k = 1$", s, count=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
