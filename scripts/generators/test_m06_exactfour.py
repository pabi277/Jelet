"""Regression checks for the Phase-20 M06 JELET-focused bank + exact-four normalization.

Run: python scripts/generators/test_m06_exactfour.py

Every M06 template — the 4 legacy templates and all 52 JELET-focused
Differential Calculus templates (38 Tier-1 PYQ-backed + 14 Tier-2 canonical
syllabus/workbook gaps) — emits exactly 4 questions (56 * 4 = 224 questions,
maxTwelfths = 2688).
The first four seeded draws of each legacy template retain their shipped IDs,
stems, options, keys, seed traces and solutions byte-identically; the six
surplus draws per legacy template (q005-q010, q015-q020, q025-q030, q035-q040)
are permanently retired and never reused; new templates start at
unlim-M06-q041..q248. Display qNumber is compacted 1..224.
"""
from collections import Counter
import hashlib
import inspect
import json
import math
from pathlib import Path
import re
import sys
import unittest

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generators.base import SeededRNG
from generators.bank_builder import (
    EXACT_FOUR_UNITS,
    LEGACY_ID_SLOTS,
    build_unit,
    unit_classes,
)
from generators.verify_bank import SPECS, _extract_params, _parse_value

ROOT = Path(__file__).resolve().parents[2]

LEGACY_M06 = ["derivative_value", "second_derivative", "tangent_slope", "limit_value"]
RETAINED_LEGACY_SEEDS = {
    "derivative_value": [21000, 21100, 21200, 21300],
    "second_derivative": [22000, 22100, 22200, 22301],
    "tangent_slope": [23000, 23100, 23200, 23300],
    "limit_value": [24000, 24100, 24200, 24300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-M06-q001": "c67439868888716b0944eb49a97a43c7f54b5c4f550e220fe7b68bec3e2786dd",
    "unlim-M06-q002": "ab521de649d05e1e34313fd45cfaffb3f829fb54b44b119053f8bee2772df4c6",
    "unlim-M06-q003": "c0f9e71aa03d1e5d739b2166430f15d0400417b76cd5db975d00c6f4418e99f5",
    "unlim-M06-q004": "d7cf920dc5db133062ba92c15386c1f13feeef23d2ff85859fdee538dcc7441a",
    "unlim-M06-q011": "3f057b0dc45a5600745e7de9c594c95b2eca28965c65821eb2dbdec01b68b4e5",
    "unlim-M06-q012": "925b084493feadad803cb83546b705ccd30d0d9fc1cbb900221e977dc0876c69",
    "unlim-M06-q013": "5471dd995a54c3a2dac42a1b72a2f2f3c6e3c043ffc1e9aeca34df4d52663817",
    "unlim-M06-q014": "08f1c3ea6e27e9d93fd6e0bfaa7e2fa024d7787b110e0764c083ed6b790e5a56",
    "unlim-M06-q021": "c85093a0b910052b9e65b5d93f4ee46947250315b0fc3eeb8300a339a5f8e54f",
    "unlim-M06-q022": "cbcf485de7e4b82b81c3e49aff76d4cd095a53c69bedc04254c409427d8d66b3",
    "unlim-M06-q023": "c5976c4c40f1131c7c9efd4d4f3a79fb09c49cbd2534d54453af1de9e044620a",
    "unlim-M06-q024": "176681e56c892993834c3358e8f16f5a03521ca0d2330d1d525231276c2cd4bb",
    "unlim-M06-q031": "b6b875ddbc848f80161f81f0385bb0de6f100c512fc4d5e6342fae64bde5f8b5",
    "unlim-M06-q032": "97b59d0af8b92282d44d086d04f6e3864a672a3ff1351e3bd0ef8050fadce37a",
    "unlim-M06-q033": "ff5860347a073482a88105e929cb03505f7570f2440e9f3b714c2dd74ef31128",
    "unlim-M06-q034": "f333faa4db68cd0c40dd6331abb052da85a39fe2e026b2e6444ddce052558d33",
}
REMOVED_LEGACY_IDS = {
    f"unlim-M06-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}


def _tpl_of(q: dict) -> str:
    return q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]


class M06ExactFourRegression(unittest.TestCase):
    def test_exact_four_and_ids(self):
        self.assertIn("M06", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("M06"), set(LEGACY_M06))
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M06.json").read_text())
        entries = unit_classes("M06")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_M06)
        self.assertEqual(len(entries), 56)
        counts = Counter(_tpl_of(q) for q in bank["questions"])
        self.assertEqual(counts, Counter({tpl: 4 for _, tpl in entries}))
        self.assertEqual(bank["questionCount"], 224)
        self.assertEqual(bank["maxTwelfths"], 2688)
        self.assertEqual([q["qNumber"] for q in bank["questions"]], list(range(1, 225)))
        expected_ids = (
            [f"unlim-M06-q{start + k:03d}" for start in (1, 11, 21, 31) for k in range(4)]
            + [f"unlim-M06-q{i:03d}" for i in range(41, 249)]
        )
        actual_ids = [q["id"] for q in bank["questions"]]
        self.assertEqual(actual_ids, expected_ids)
        self.assertTrue(REMOVED_LEGACY_IDS.isdisjoint(actual_ids))

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M06.json").read_text())
        sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-M06.solutions.json").read_text()
        )["solutions"]
        by_id = {q["id"]: q for q in bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_M06:
            qs = [q for q in bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M06.json").read_text())
        rebuilt, solutions = build_unit("M06")
        self.assertEqual(rebuilt, bank)
        stored = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-M06.solutions.json").read_text()
        )
        self.assertEqual(solutions, stored["solutions"])
        self.assertEqual(set(stored["solutions"]), {q["id"] for q in bank["questions"]})

    def test_all_new_specs_active_parameters_and_exact_derivation(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M06.json").read_text())
        # Verify every new M06 question re-derives cleanly and EVERY extracted
        # parameter in each new SPEC is strictly active (perturbing it changes
        # the computed answer for at least one delta).
        for q in bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertIn(tpl, SPECS, f"Missing SPEC for {tpl}")
            spec = SPECS[tpl]
            params = _extract_params(spec, q["stemLatex"])
            self.assertIsNotNone(params, f"Regex failed for {tpl}: {q['stemLatex']}")
            base_val = sp.simplify(spec["compute"](params))
            keyed = [o for o in q["options"] if o["id"] in q["key"]["correct"]]
            self.assertEqual(len(keyed), 1, f"{q['id']} not single-correct")
            self.assertEqual(
                sp.simplify(_parse_value(keyed[0]["latex"]) - base_val),
                0,
                f"Key mismatch for {q['id']} ({tpl})",
            )
            for pname, pval in params.items():
                changed = False
                for delta in (1, 2, 3, -1, -2, -3, 4, -4, 5, -5):
                    trial = dict(params)
                    cand_v = pval + delta
                    if tpl in ("diff_nth_trig_zero",) and pname == "n":
                        cand_v = pval + 2 * delta
                    if tpl in ("func_exp_sym_sum",) and pname == "big_a":
                        cand_v = (int(sp.sqrt(pval)) + delta) ** 2
                    if pval > 0 and cand_v <= 0 and pname in (
                        "b", "k", "p", "q", "r", "base", "big_a", "n", "m",
                        "fa", "pa", "step", "W", "y0", "n_m1",
                    ):
                        continue
                    trial[pname] = cand_v
                    try:
                        nv = sp.simplify(spec["compute"](trial))
                        if nv.is_finite and sp.simplify(nv - base_val) != 0:
                            changed = True
                            break
                    except Exception:
                        continue
                self.assertTrue(
                    changed,
                    f"Inactive parameter {pname!r} in {tpl} ({q['id']}): params={params}",
                )

    def test_implicit_curve_point_consistency(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M06.json").read_text())
        for q in bank["questions"]:
            if _tpl_of(q) != "diff_implicit_curve_slope":
                continue
            params = _extract_params(SPECS["diff_implicit_curve_slope"], q["stemLatex"])
            km = re.search(r"=\s*(-?\d+)\$,", q["stemLatex"])
            self.assertIsNotNone(km, q["stemLatex"])
            k_stem = int(km.group(1))
            lhs = (
                params["ca"] * params["x0"] ** 2
                + params["cb"] * params["x0"] * params["y0"]
                + params["cc"] * params["y0"] ** 2
            )
            self.assertEqual(lhs, k_stem, f"Point not on curve in {q['id']}")

    def test_multiseed_stress_and_latex_hygiene(self):
        entries = unit_classes("M06")[4:]  # all 52 new templates
        for cls, tpl in entries:
            spec = SPECS[tpl]
            ok = 0
            stems = set()
            for s in range(90000, 90200):
                try:
                    q = cls().generate(SeededRNG(s))
                except AssertionError:
                    continue
                ok += 1
                stems.add(q["stem"])
                params = _extract_params(spec, q["stem"])
                self.assertIsNotNone(params, f"{tpl} seed={s} unparseable: {q['stem']}")
                exp = sp.simplify(spec["compute"](params))
                vals = [_parse_value(o["latex"]) for o in q["options"]]
                self.assertEqual(len(vals), 4, f"{tpl} seed={s}")
                self.assertTrue(all(v is not None for v in vals), f"{tpl} seed={s}")
                for i in range(4):
                    for j in range(i + 1, 4):
                        self.assertNotEqual(
                            sp.simplify(vals[i] - vals[j]), 0,
                            f"{tpl} seed={s} duplicate options",
                        )
                matched = [o["id"] for o, v in zip(q["options"], vals)
                           if sp.simplify(v - exp) == 0]
                self.assertEqual(matched, q["correct_letters"], f"{tpl} seed={s}")
                # Check zero doubled signs or quad backslashes
                for txt in (
                    [q["stem"], q["solution"]["conceptSummary"]]
                    + [st["title"] for st in q["solution"]["steps"]]
                    + [st["bodyLatex"] for st in q["solution"]["steps"]]
                ):
                    for bad in ("+ -", "- -", "+-", "--", "\\\\\\\\"):
                        self.assertNotIn(bad, txt, f"{tpl} seed={s} has {bad!r} in {txt!r}")
                if ok >= 12:
                    break
            self.assertGreaterEqual(ok, 12, f"{tpl} yielded too few valid draws ({ok})")
            self.assertGreaterEqual(len(stems), 4, f"{tpl} pool too small ({len(stems)})")

    def test_no_verbatim_official_pyq_parameter_tuples(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M06.json").read_text())
        for q in bank["questions"][16:]:
            tpl = _tpl_of(q)
            s = q["stemLatex"]
            p = _extract_params(SPECS[tpl], s)
            self.assertIsNotNone(p, q["id"])
            if tpl == "func_domain_arcsin_log":
                self.assertNotIn(r"\log_{2}\!\left(\dfrac{x^{2}}{2}\right)", s)
            elif tpl == "func_exp_sym_sum":
                self.assertGreaterEqual(int(p["n"]), 6, q["id"])
            elif tpl == "lim_trig_sin_pi_cos2":
                self.assertFalse(
                    int(p["n"]) == 1 and int(p["b"]) == int(p["p"]) ** 2,
                    f"Rescaling of JELET 2023 Q14 / 2025 Q24: {q['id']} {p}",
                )
            elif tpl == "lim_lhospital_log_cos":
                self.assertNotEqual(
                    int(p["b"]), int(p["c"]),
                    f"Rescaling of JELET 2026 Q11 (b == c): {q['id']} {p}",
                )
            elif tpl == "diff_implicit_mod_slope":
                g = math.gcd(math.gcd(int(p["p"]), int(p["q"])), int(p["r"]))
                self.assertEqual(g, 1, f"Non-primitive implicit modulus: {q['id']} {p}")
                self.assertNotEqual((int(p["p"]), int(p["q"]), int(p["r"])), (1, 1, 2))
            elif tpl == "diff_log_trig_ratio":
                self.assertEqual(
                    math.gcd(int(p["p"]), int(p["b"])), 1,
                    f"Unreduced log-trig ratio: {q['id']} {p}",
                )
            elif tpl == "mvt_rolle_poly_exp":
                self.assertNotIn(r"x(x + 3)e^{-\frac{1}{2}x}", s)
            elif tpl == "cont_removable_rational":
                self.assertNotIn(r"x = 2", s)
                self.assertNotIn(r"x = 3", s)
            elif tpl == "mvt_ineq_sqrt_bound":
                self.assertNotIn(r"\mathbb{R}", s)
                self.assertIn(f"$f:[{int(p['x0'])},\\infty)\\to(0,\\infty)$", s)
                self.assertIn(f"for all $x \\ge {int(p['x0'])}$.", s)

    def test_docstring_tier_tags_and_exam_years(self):
        t1, t2 = 0, 0
        for cls, tpl in unit_classes("M06")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"Tier-1 class {tpl} lacks 4-digit year: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{cls.__name__} ({tpl}) missing 'Tier 1 — ' / 'Tier 2 — ' docstring tag")
        self.assertEqual((t1, t2), (38, 14))

    def test_verify_bank_rejects_tampered_repeated_tokens(self):
        bank = json.loads((ROOT / "_data/practice-sets/unlimited-M06.json").read_text())
        first_stem = {}
        for q in bank["questions"][16:]:
            first_stem.setdefault(_tpl_of(q), q["stemLatex"])

        def _check_rejected(tpl: str, bad_stem: str):
            self.assertNotEqual(bad_stem, first_stem[tpl], f"Mutation was no-op for {tpl}")
            self.assertIsNone(
                _extract_params(SPECS[tpl], bad_stem),
                f"verify_bank failed to reject tampered {tpl}: {bad_stem}",
            )

        # 1. func_exp_sym_sum: tamper denominator sqrt(A) and tail numerator
        s = first_stem["func_exp_sym_sum"]
        _check_rejected("func_exp_sym_sum", re.sub(r"(\^\{x\}\s*\+\s*)(\d+)", lambda m: m.group(1) + str(int(m.group(2)) + 1), s, count=1))
        _check_rejected("func_exp_sym_sum", s.replace("+ f(1)$", "+ f(2)$"))
        # 2. lim_lhospital_log_cos: tamper -sin(c*x) frequency leaving ln(1+c*x) intact
        s = first_stem["lim_lhospital_log_cos"]
        _check_rejected("lim_lhospital_log_cos", re.sub(r"e\^\{-\\sin\([^)]+\)\}", r"e^{-\\sin(9x)}", s, count=1))
        # 3. cont_removable_rational: tamper numerator constant r*A
        s = first_stem["cont_removable_rational"]
        _check_rejected("cont_removable_rational", re.sub(r"\+\s*\d+A", "+ 99A", s, count=1))
        # 4. diff_exp_trig_second: tamper sin(b*x) frequency leaving cos(b*x) intact
        s = first_stem["diff_exp_trig_second"]
        _check_rejected("diff_exp_trig_second", re.sub(r"\\sin\(\d+x\)", r"\\sin(9x)", s, count=1))
        # 5. diff_implicit_curve_slope: tamper literal RHS k so (x0, y0) leaves the curve
        s = first_stem["diff_implicit_curve_slope"]
        _check_rejected("diff_implicit_curve_slope", re.sub(r"=\s*(-?\d+)\$", lambda m: f"= {int(m.group(1)) + 1}$", s, count=1))
        # 6. diff_log_trig_ratio: tamper denominator a
        s = first_stem["diff_log_trig_ratio"]
        _check_rejected("diff_log_trig_ratio", re.sub(r"\}\{(\d+)\s*-", lambda m: f"}}{{{int(m.group(1)) + 2} -", s, count=1))
        # 7. diff_inv_trig_rational: tamper numerator 2*a*x
        s = first_stem["diff_inv_trig_rational"]
        _check_rejected("diff_inv_trig_rational", re.sub(r"\\dfrac\{\d+x\}", r"\\dfrac{99x}", s, count=1))
        # 8. mvt_rolle_power: tamper first factor root without changing interval [lo, hi]
        s = first_stem["mvt_rolle_power"]
        _check_rejected("mvt_rolle_power", re.sub(r"f\(x\) = \(x [+-] \d+\)", "f(x) = (x - 99)", s, count=1))
        # 9. mvt_ineq_sqrt_bound: reject vacuous global R domain
        s = first_stem["mvt_ineq_sqrt_bound"]
        _check_rejected("mvt_ineq_sqrt_bound", re.sub(r"\[(\d+),\\infty\)", r"\\mathbb{R}", s, count=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
