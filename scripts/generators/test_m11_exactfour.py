"""Regression checks for the Phase-20 M11 JELET-focused exact-four Probability bank.

Run: python scripts/generators/test_m11_exactfour.py

The 4 legacy templates and 51 new Probability templates each emit exactly four
questions (55 * 4 = 220). The first four legacy draws retain their shipped IDs
and payloads; retired legacy slots are never reused. Every new template's
answer is re-derived from its own printed stem through the SPEC, never from the
generator's private parameters.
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
LEGACY_M11 = ["prob_complement", "prob_combination", "prob_and", "prob_or"]
RETAINED_LEGACY_SEEDS = {
    "prob_complement": [25000, 25101, 25200, 25300],
    "prob_combination": [26000, 26100, 26200, 26300],
    "prob_and": [27000, 27100, 27200, 27300],
    "prob_or": [28000, 28100, 28200, 28300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-M11-q001": "2789962d711877a6776fed6063e6bc005ea55aad9a67e3bc86c3efc2d97edfcf",
    "unlim-M11-q002": "0ce1a9a14185ba4e8a5c02d50442f1070beaa9943cc573390c4d28b88e356b71",
    "unlim-M11-q003": "089407e71378f0729a85c694cb47f674ec4f9ace9e397000686e3af8b15bc608",
    "unlim-M11-q004": "11d269f1c4c4507e06354cc4ddac355dbc17918698831b0877bb606e1b3c64d5",
    "unlim-M11-q011": "c128aeaaedee0fd9cbbb5fa9430ec5a47c72c93485d4632ebf800d88bdaac2d0",
    "unlim-M11-q012": "d9b8ee7c6ed7a847469b97b5efd6ea14aa0e53fb22b0d1d5b954cb5dc1756af4",
    "unlim-M11-q013": "57e30fb2da09a2b5fd71217c539be6062089796198e3d6b61a12f4ed735acc93",
    "unlim-M11-q014": "296347b7e24f3378bd19277cc1bba3f552dbec294894c0b3dc6d9e4572e02d0f",
    "unlim-M11-q021": "86effdbf2ad7768a2123e52fac93814cfd51a13cd90e8816eaf3e08abbf597f2",
    "unlim-M11-q022": "ef2bc8b4ab036a194d3f679abf54f0f468ac0adadb9f71f7f598c7d1d9636ad9",
    "unlim-M11-q023": "36db98dc31e307e27d32df89489f3e08cfb55db049a752426db7a080d6f2b8f0",
    "unlim-M11-q024": "67ce8f101225af5712e6c1e138a3c18c5f41f93a2103f1240393e7337e7fa07b",
    "unlim-M11-q031": "e361d5bc521d8778b06f946cbffcbb2cd07af6d4a5955eea6b3d3911ca851a86",
    "unlim-M11-q032": "a19cd7e9cd39d95cd84450c28284cc52fee67ff9138af2a6f06e6a766b10f5de",
    "unlim-M11-q033": "8b23d272a258d0aa050f5c61ad71babba231c372882ee5232fb9d4f1892d4861",
    "unlim-M11-q034": "bac01f6968938181df47b4ebed9b921ad8cac137c794fbd96fb9766abd58514c",
}
REMOVED_LEGACY_IDS = {
    f"unlim-M11-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")
# LaTeX commands whose leading backslash must be doubled in source, i.e. the
# template must print ONE runtime backslash per command, never a raw tab/newline
# produced by a collapsed escape (`\t` = tab, `\c` = non-escape).
LATEX_COMMANDS = ("\\dfrac", "\\left", "\\right", "\\sin", "\\cos", "\\tan",
                  "\\log", "\\cot", "\\sec", "\\ldots")


def _tpl_of(q: dict) -> str:
    return q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]


class M11ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-M11.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-M11.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("M11", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("M11"), set(LEGACY_M11))
        entries = unit_classes("M11")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_M11)
        self.assertEqual(len(entries), 55)
        self.assertEqual(len({tpl for _, tpl in entries}), 55)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 55)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-M11-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-M11-q{i:03d}" for i in range(41, 245)]
        self.assertEqual(ids, expected_ids)
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]],
                         list(range(1, 221)))
        self.assertFalse(set(ids) & REMOVED_LEGACY_IDS)
        self.assertEqual(self.bank["questionCount"], 220)
        self.assertEqual(self.bank["maxTwelfths"], 2640)
        self.assertEqual(set(self.sols), set(ids))

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        by_id = {q["id"]: q for q in self.bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": self.sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_M11:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("M11")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "M11 new questions are Cat-I only")
            self.assertIn(tpl, SPECS, tpl)
            params = _extract_params(SPECS[tpl], q["stemLatex"])
            self.assertIsNotNone(params, f"Regex failed for {tpl}: {q['stemLatex']}")
            base = sp.simplify(SPECS[tpl]["compute"](params))
            keyed = [o for o in q["options"] if o["id"] in q["key"]["correct"]]
            self.assertEqual(len(keyed), 1, q["id"])
            self.assertEqual(sp.simplify(_parse_value(keyed[0]["latex"]) - base), 0, q["id"])

    def test_every_option_parses_exactly_and_is_unique(self):
        """No decimal-leaking options and no algebraically duplicated distractors."""
        for q in self.bank["questions"]:
            values = []
            for o in q["options"]:
                self.assertIsNone(FLOAT_OPTION.search(o["latex"]),
                                  f"{q['id']}: float option {o['latex']}")
                v = _parse_value(o["latex"])
                self.assertIsNotNone(v, f"{q['id']}: unparsable option {o['latex']!r}")
                values.append(v)
            self.assertEqual(len(values), 4, q["id"])
            for i in range(4):
                for j in range(i + 1, 4):
                    self.assertNotEqual(sp.simplify(values[i] - values[j]), 0,
                                        f"{q['id']}: duplicate options {i}/{j}")

    def test_stems_print_real_latex_commands(self):
        """A collapsed escape (`\\t` for `\\tan`) would ship a tab or a backslash
        with the wrong command name; assert every expected command still appears
        with exactly one runtime backslash and that no tab character leaked."""
        for q in self.bank["questions"]:
            stem = q["stemLatex"]
            self.assertNotIn("\t", stem, f"{q['id']}: tab character in stem")
            for cmd in LATEX_COMMANDS:
                self.assertNotIn("\\\\" + cmd, stem, f"{q['id']}: doubled {cmd}")
            for bad in ("+ -", "- -", "+-", "--"):
                self.assertNotIn(bad, stem, f"{q['id']}: signs {bad}")

    def test_multiseed_stress(self):
        for cls, tpl in unit_classes("M11")[4:]:
            spec = SPECS[tpl]
            ok, stems = 0, set()
            for seed in range(91000, 91200):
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
                    self.assertIsNone(FLOAT_OPTION.search(q["options"][i]["latex"]),
                                      f"{tpl} seed={seed}")
                    for j in range(i + 1, 4):
                        self.assertNotEqual(sp.simplify(values[i] - values[j]), 0, tpl)
                matched = [o["id"] for o, v in zip(q["options"], values)
                           if sp.simplify(v - expected) == 0]
                self.assertEqual(matched, q["correct_letters"], f"{tpl} seed={seed}")
                texts = ([q["stem"], q["solution"]["conceptSummary"]]
                         + [s["title"] for s in q["solution"]["steps"]]
                         + [s["bodyLatex"] for s in q["solution"]["steps"]])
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
        # M10's set plus M11's legitimate math variables: r (binomials),
        # i (summation index), p/q (series ratios), j (derangement sum).
        allowed = {"a", "b", "c", "d", "e", "k", "m", "n", "t", "w", "x", "y", "C",
                   "r", "i", "p", "q", "j"}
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
        for cls, tpl in unit_classes("M11")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (48, 3))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # a system stem whose printed (N-5) row no longer matches the SPEC guard
        s = first["prob_system_unique_count"]
        rejected("prob_system_unique_count",
                 re.sub(r"\(N-5\)", "(N-6)", s, count=1))
        # a dice stem whose printed threshold parameter is deleted
        s = first["prob_die_sum_count"]
        rejected("prob_die_sum_count",
                 re.sub(r"\$s=\d+", "", s, count=1))
        # a min-tosses stem whose printed target c is deleted (required param)
        s = first["prob_min_tosses_atleast"]
        rejected("prob_min_tosses_atleast",
                 re.sub(r"\$c=\d+", "", s, count=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
