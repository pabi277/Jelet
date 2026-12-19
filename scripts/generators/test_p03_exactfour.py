"""Regression checks for the Phase-20 P03 exact-four Laws of Motion bank.

Run: python scripts/generators/test_p03_exactfour.py

The 4 legacy templates and 30 new Laws-of-Motion templates each emit exactly
four questions (34 * 4 = 136). The first four legacy draws retain their shipped
IDs and payloads; retired legacy slots are never reused. Every new template's
answer is re-derived from its own printed stem through the SPEC, never from the
generator's private parameters. All 30 new P03 templates are numeric-keyed
(Category-I); no text-keyed SPECs are used in this unit.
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
LEGACY_P03 = ["lnm_net_force", "lnm_acceleration", "lnm_weight", "lnm_friction"]
RETAINED_LEGACY_SEEDS = {
    "lnm_net_force": [28000, 28100, 28201, 28300],
    "lnm_acceleration": [29000, 29100, 29200, 29300],
    "lnm_weight": [30000, 30100, 30200, 30300],
    "lnm_friction": [31000, 31100, 31200, 31300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-P03-q001": "d06a8762ee5b1f1ddfc12700b08df0bc6692fff0457ffaf86d1fc79d6445b7cb",
    "unlim-P03-q002": "dac4f6a1592f2690bd2912ad1e0c49f67be218913ea91eaeddb1e312d4cecd3d",
    "unlim-P03-q003": "8c5671b27a995cf6e53f8c160d5c474382cac55ddcbef07949ab31a232c51bce",
    "unlim-P03-q004": "7636d4077de6e9123af6063ee937468181cb019e04cd2a03d5c28f6794f6aac7",
    "unlim-P03-q011": "c587a73d03ed4e00991d74f8d14ced9ad6c631855a4ecf9d83e689b1c0f8cb4f",
    "unlim-P03-q012": "f8cc1472783981eab6491eb28b9b15a8d96b0e6693fc60315923491025ac2b11",
    "unlim-P03-q013": "3d26b731208a7834707d423ae2c558d7c1b8821ac03aa205612cffcbf726287e",
    "unlim-P03-q014": "ba4a16a51ec14cbce585307cb3539531241ab267e5d50e33ae23f286b04581ea",
    "unlim-P03-q021": "85601ecd1b62f0e594e0f9018507d4e1b8e60b1bf89a924410a2831eb5bac875",
    "unlim-P03-q022": "117d5ef1c69b1351cb7940d31cdc6828cdf5f06f3410d2713e4dc7dc65d607c5",
    "unlim-P03-q023": "380b4482d87739d9a50eae413ca9f839b92d871e138f1040b4d38850177314bc",
    "unlim-P03-q024": "b6fe0856815fe80e63dbf6457373b4fe3e11bd0afcd77cf37533eb27f2591073",
    "unlim-P03-q031": "74947b6b3cdfd61f696b8df97bd7c7f47cc71aedd5ed3f25c09e112a1c41d532",
    "unlim-P03-q032": "8214e6c69a2f65d38b81ec08300d74d42025d302178ea905fcae22cb61a1d441",
    "unlim-P03-q033": "4972082e553e16090eac6b4190334ce7d5bb3bd153e19b7b8cc8423c8d868b14",
    "unlim-P03-q034": "2a75bf59669b6e5d2a6a9460f6f9efeee607c6d00e87eb2c4bbe1e04ce71223e",
}
REMOVED_LEGACY_IDS = {
    f"unlim-P03-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")
# LaTeX commands whose leading backslash must be doubled in source, i.e. the
# template must print ONE runtime backslash per command, never a raw tab/newline
# produced by a collapsed escape (`\t` = tab, `\c` = non-escape).
LATEX_COMMANDS = ("\\dfrac", "\\frac", "\\left", "\\right", "\\sqrt", "\\text",
                  "\\times", "\\cdot", "\\theta", "\\omega", "\\alpha", "\\beta",
                  "\\tan", "\\Delta", "\\circ")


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


class P03ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-P03.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-P03.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("P03", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("P03"), set(LEGACY_P03))
        entries = unit_classes("P03")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_P03)
        self.assertEqual(len(entries), 34)
        self.assertEqual(len({tpl for _, tpl in entries}), 34)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 34)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-P03-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-P03-q{i:03d}" for i in range(41, 161)]
        self.assertEqual(ids, expected_ids)
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]],
                         list(range(1, 137)))
        self.assertFalse(set(ids) & REMOVED_LEGACY_IDS)
        self.assertEqual(self.bank["questionCount"], 136)
        self.assertEqual(self.bank["maxTwelfths"], 1632)
        self.assertEqual(set(self.sols), set(ids))

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        by_id = {q["id"]: q for q in self.bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": self.sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_P03:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("P03")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "P03 new questions are Cat-I only")
            self.assertIn(tpl, SPECS, tpl)
            self.assertEqual(_derive(q, tpl), q["key"]["correct"], q["id"])

    def test_every_option_parses_exactly_and_is_unique(self):
        """No decimal-leaking options and no duplicated distractors."""
        for q in self.bank["questions"]:
            values = []
            for o in q["options"]:
                self.assertIsNone(FLOAT_OPTION.search(o["latex"]),
                                  f"{q['id']}: float option {o['latex']}")
                v = _parse_value(o["latex"])
                self.assertIsNotNone(v, f"{q['id']}: unparsable option {o['latex']!r}")
                values.append(v)
            self.assertEqual(len(q["options"]), 4, q["id"])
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
        for cls, tpl in unit_classes("P03")[4:]:
            spec = SPECS[tpl]
            ok, stems = 0, set()
            for seed in range(84000, 84200):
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
                    for bad in ("+ -", "- -", "+-", "--", "\\\\"):
                        self.assertNotIn(bad, text, f"{tpl} seed={seed}: {text}")
                if ok >= 12:
                    break
            self.assertGreaterEqual(ok, 12, tpl)
            self.assertGreaterEqual(len(stems), 4, tpl)

    def test_solution_text_has_no_placeholder_or_python_leaks(self):
        leak = re.compile(r"(?<![\^_])\{([a-z])\}")
        # Single-letter braces that legitimately occur in P03 solution text:
        # unit/quantity symbols inside \text{...} (g, m, n, s, t) and any
        # other letter must be an f-string leak (P01/P02 Round-1 rule).
        allowed = {"g", "m", "n", "s", "t"}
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
        for cls, tpl in unit_classes("P03")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (26, 4))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # a pole-friction stem whose printed mass is deleted (required param)
        s = first["friction_pole_slide"]
        rejected("friction_pole_slide",
                 re.sub(r"\$m=\d+", "", s, count=1))
        # a string-limit stem whose printed tension is deleted (required param)
        s = first["tension_string_limit"]
        rejected("tension_string_limit",
                 re.sub(r"T_\{max\}=\d+", "", s, count=1))
        # a spring stem whose printed stiffness is deleted (required param)
        s = first["spring_force_amplitude"]
        rejected("spring_force_amplitude",
                 re.sub(r"\$k=\d+", "", s, count=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
