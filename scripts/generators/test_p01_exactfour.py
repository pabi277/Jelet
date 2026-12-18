"""Regression checks for the Phase-20 P01 exact-four Units/Dimensions bank.

Run: python scripts/generators/test_p01_exactfour.py

The 4 legacy templates and 23 new measurement templates each emit exactly four
questions (27 * 4 = 108). The first four legacy draws retain their shipped IDs
and payloads; retired legacy slots are never reused. Every new template's
answer is re-derived from its own printed stem through the SPEC, never from the
generator's private parameters. Nine P01 templates are text-keyed (SPEC
`"text": True`): their computes receive the option dicts and return either the
canonical option text or the set of correct option ids.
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
from generators.verify_bank import SPECS, _extract_params, _norm_txt, _parse_value

ROOT = Path(__file__).resolve().parents[2]
LEGACY_P01 = ["unit_km_to_m", "unit_g_to_kg", "unit_speed_ms", "unit_density"]
RETAINED_LEGACY_SEEDS = {
    "unit_km_to_m": [26000, 26100, 26200, 26301],
    "unit_g_to_kg": [27000, 27100, 27200, 27300],
    "unit_speed_ms": [28000, 28100, 28201, 28300],
    "unit_density": [29000, 29100, 29200, 29300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-P01-q001": "090ab9cab15ab8c30e1398df055d790d868c13f4e5fc0aeb48cf13b899e706d8",
    "unlim-P01-q002": "040534ad57bfcce445e279533d43f637c1c07448546745ac2a9d0e9382586343",
    "unlim-P01-q003": "1d96cf28fabba22f4162a18b0547b8257dd10881f1ac492ef3400d0c490a5098",
    "unlim-P01-q004": "d992bfedd02b9cc1144c578bfdaefaaa554ce1761142fe7626a04254b89ee5cd",
    "unlim-P01-q011": "f8b32560cab8ae9dcfce66a02ea61250af9c0268282eb05433e8b8a3d81da901",
    "unlim-P01-q012": "e176bcee67ff6c8d1d02840fc0e549809405cb1e5f2bafd7954ba600c8a7892d",
    "unlim-P01-q013": "4208b834b3796abd8597eb389a9cf9d960a85efba282252326cbd644c3e8c617",
    "unlim-P01-q014": "d4989984db813ca43e91a39218721d41d9f74a2087c9fe96b41567f063ab8445",
    "unlim-P01-q021": "ea57d4b3ccef347726ee2991158c2f45857af2802090b1f4a826a09c6981c37c",
    "unlim-P01-q022": "8a1c6e4eac23065092c45db766e5dbb0ed714125f3a65a2e23a116dc83aaa6ee",
    "unlim-P01-q023": "76f00e4f3a46140663766cf5a41d42c4b8c2cb0d44dcdc17b3a1aa71469318d6",
    "unlim-P01-q024": "309ef8ecab11f61e84f4e92913928fb7ce7f7f73c1e6529d2ea20be548062abf",
    "unlim-P01-q031": "07d23cdc317f1cfe804b5ebfd40c610eab7dc917be3a3d045e7ed76f900878e2",
    "unlim-P01-q032": "e8c95dfa7f14cbbddf222a400ff66b2b5382c08217ae5eb011cd42a82e05ed20",
    "unlim-P01-q033": "4c2440e27f40e39bd75fde24593396428635656323a9808f9705351ff208f471",
    "unlim-P01-q034": "ce9c6434b2903ea3ef8cf5f1b87308ca76e1dece633cce44a54c106d4eee40e8",
}
REMOVED_LEGACY_IDS = {
    f"unlim-P01-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")
# LaTeX commands whose leading backslash must be doubled in source, i.e. the
# template must print ONE runtime backslash per command, never a raw tab/newline
# produced by a collapsed escape (`\t` = tab, `\c` = non-escape).
LATEX_COMMANDS = ("\\dfrac", "\\left", "\\right", "\\sqrt", "\\text", "\\times",
                  "\\cdot", "\\rho", "\\mu", "\\ldots")


def _tpl_of(q: dict) -> str:
    return q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]


def _derive(q: dict, tpl: str):
    """Re-derive the expected keyed answer from the stem through the SPEC.

    Returns the list of option ids the SPEC says are correct.
    """
    spec = SPECS[tpl]
    params = _extract_params(spec, q["stemLatex"])
    assert params is not None, f"Regex failed for {tpl}: {q['stemLatex']}"
    options = q["options"]
    if spec.get("text"):
        expected = spec["compute"](params, options)
        if isinstance(expected, str):
            want = _norm_txt(expected)
            return [o["id"] for o in options if _norm_txt(o["latex"]) == want]
        exp_ids = set(expected)
        assert exp_ids <= {o["id"] for o in options}, f"{tpl}: unknown ids {exp_ids}"
        return [o["id"] for o in options if o["id"] in exp_ids]
    expected = sp.simplify(spec["compute"](params))
    matched = []
    for o in options:
        v = _parse_value(o["latex"])
        assert v is not None, f"{q['id']}: unparsable option {o['latex']!r}"
        if sp.simplify(expected - v) == 0:
            matched.append(o["id"])
    return matched


class P01ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-P01.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-P01.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("P01", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("P01"), set(LEGACY_P01))
        entries = unit_classes("P01")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_P01)
        self.assertEqual(len(entries), 27)
        self.assertEqual(len({tpl for _, tpl in entries}), 27)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 27)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-P01-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-P01-q{i:03d}" for i in range(41, 133)]
        self.assertEqual(ids, expected_ids)
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]],
                         list(range(1, 109)))
        self.assertFalse(set(ids) & REMOVED_LEGACY_IDS)
        self.assertEqual(self.bank["questionCount"], 108)
        self.assertEqual(self.bank["maxTwelfths"], 1296)
        self.assertEqual(set(self.sols), set(ids))

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        by_id = {q["id"]: q for q in self.bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": self.sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_P01:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("P01")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "P01 new questions are Cat-I only")
            self.assertIn(tpl, SPECS, tpl)
            self.assertEqual(_derive(q, tpl), q["key"]["correct"], q["id"])

    def test_every_option_parses_exactly_and_is_unique(self):
        """No decimal-leaking options and no duplicated distractors
        (algebraically for numeric templates, normalized-text for text ones)."""
        for q in self.bank["questions"]:
            text_keyed = SPECS[_tpl_of(q)].get("text", False)
            values = []
            texts = []
            for o in q["options"]:
                self.assertIsNone(FLOAT_OPTION.search(o["latex"]),
                                  f"{q['id']}: float option {o['latex']}")
                if text_keyed:
                    texts.append(_norm_txt(o["latex"]))
                else:
                    v = _parse_value(o["latex"])
                    self.assertIsNotNone(v, f"{q['id']}: unparsable option {o['latex']!r}")
                    values.append(v)
            self.assertEqual(len(q["options"]), 4, q["id"])
            if text_keyed:
                self.assertEqual(len(set(texts)), 4,
                                 f"{q['id']}: duplicate text options {texts}")
            else:
                for i in range(4):
                    for j in range(i + 1, 4):
                        self.assertNotEqual(sp.simplify(values[i] - values[j]), 0,
                                            f"{q['id']}: duplicate options {i}/{j}")

    def test_stems_print_real_latex_commands(self):
        """A collapsed escape (`\\t` for `\\text`) would ship a tab or a
        backslash with the wrong command name; assert every expected command
        still appears with exactly one runtime backslash and that no tab
        character leaked."""
        for q in self.bank["questions"]:
            stem = q["stemLatex"]
            self.assertNotIn("\t", stem, f"{q['id']}: tab character in stem")
            for cmd in LATEX_COMMANDS:
                self.assertNotIn("\\\\" + cmd, stem, f"{q['id']}: doubled {cmd}")
            for bad in ("+ -", "- -", "+-", "--"):
                self.assertNotIn(bad, stem, f"{q['id']}: signs {bad}")

    def test_multiseed_stress(self):
        for cls, tpl in unit_classes("P01")[4:]:
            spec = SPECS[tpl]
            ok, stems = 0, set()
            for seed in range(81000, 81200):
                try:
                    q = cls().generate(SeededRNG(seed))
                except AssertionError:
                    continue
                ok += 1
                stems.add(q["stem"])
                q_view = dict(q, stemLatex=q["stem"])
                matched = _derive(q_view, tpl)
                self.assertEqual(matched, q["correct_letters"],
                                 f"{tpl} seed={seed}: {q['stem']}")
                texts = ([q["stem"], q["solution"]["conceptSummary"]]
                         + [s["title"] for s in q["solution"]["steps"]]
                         + [s["bodyLatex"] for s in q["solution"]["steps"]])
                for o in q["options"]:
                    self.assertIsNone(FLOAT_OPTION.search(o["latex"]),
                                      f"{tpl} seed={seed}: {o['latex']}")
                for text in texts:
                    self.assertNotIn("\t", text, f"{tpl} seed={seed}")
                    for bad in ("+ -", "- -", "+-", "--", "\\\\\\\\"):
                        self.assertNotIn(bad, text, f"{tpl} seed={seed}: {text}")
                    self.assertNotIn("cdots", text, f"{tpl} seed={seed}: {text}")
                if ok >= 12:
                    break
            self.assertGreaterEqual(ok, 12, tpl)
            self.assertGreaterEqual(len(stems), 4, tpl)

    def test_solution_text_has_no_placeholder_or_python_leaks(self):
        leak = re.compile(r"(?<![\^_])\{([a-z])\}")
        # Single-letter braces that legitimately occur in P01 solution text:
        # unit symbols inside \text{...} (g, m, s, n) and a monomial letter in
        # a fraction denominator (t). Anything else is an f-string leak —
        # the set is deliberately NOT the full alphabet (review finding 6).
        allowed = {"m", "g", "n", "t", "s"}
        # a sympy repr leaks a bare call; "\log(" is legitimate LaTeX
        py_internal = re.compile(r"(?<!\\)(?:exp|sqrt|log|ln|Rational|Integer|Symbol)\(")
        py_bare = ("**",)
        for q in self.bank["questions"]:
            sol = self.sols[q["id"]]
            parts = [("stem", q["stemLatex"]), ("concept", sol["conceptSummary"])] + [
                (f"step{st['stepNumber']}", st["bodyLatex"]) for st in sol["steps"]]
            parts += [(f"opt{o['id']}", o["latex"]) for o in q["options"]]
            for where, text in parts:
                self.assertIsNone(py_internal.search(text),
                                  f"{q['id']} {where}: python repr in {text}")
                for token in py_bare:
                    self.assertNotIn(token, text, f"{q['id']} {where}: {token} in {text}")
                if where == "stem":
                    continue
                for m in leak.finditer(text):
                    self.assertIn(m.group(1), allowed,
                                  f"{q['id']} {where}: placeholder leak {m.group(0)} in {text}")

    def test_docstring_tier_tags_and_exam_years(self):
        t1 = t2 = 0
        for cls, tpl in unit_classes("P01")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (18, 5))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # a dimensional-analysis stem whose printed target quantity is deleted
        s = first["dim_params_equation"]
        rejected("dim_params_equation",
                 re.sub(r"The dimensions of \$P\$", "The dimensions of the quantity", s, count=1))
        # a vernier stem whose printed zero error is deleted (required param)
        s = first["vernier_reading"]
        rejected("vernier_reading",
                 re.sub(r"The zero error is \$[^$]+\$ mm\.", "", s, count=1))
        # a screw-gauge stem whose printed main-scale reading is deleted
        s = first["screw_reading"]
        rejected("screw_reading",
                 re.sub(r"main scale reads \$\d+\$ mm", "main scale reads nothing", s, count=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
