"""Regression checks for the Phase-20 P05 exact-four Work/Power/Energy bank.

Run: python scripts/generators/test_p04_exactfour.py

The 4 legacy templates and 35 new Gravitation templates each emit
exactly four questions (39 * 4 = 156). The first four legacy draws retain
their shipped IDs and payloads; retired legacy slots are never reused.
Every new template's answer is re-derived from its own printed stem
through the SPEC, never from the generator's private parameters. All 35
new P05 templates are numeric-keyed (Category-I); no text-keyed SPECs are
used in this unit.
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
LEGACY_P05 = ["grav_force", "grav_accel", "grav_escape", "grav_period"]
RETAINED_LEGACY_SEEDS = {
    "grav_force": [30000, 30100, 30200, 30300],
    "grav_accel": [31000, 31100, 31202, 31300],
    "grav_escape": [32000, 32100, 32200, 32300],
    "grav_period": [33000, 33100, 33200, 33300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-P05-q001": "e9b3c6e3ccfdef44e42323eae79393edd4d1fef4807d6a51adc7fbd1dafe0f1d",
    "unlim-P05-q002": "0a04bb317314f722ab9fece29946ee3c336e7bdd1542243715baa6451264573e",
    "unlim-P05-q003": "5dd8e387a551b4577e3cc39e72d2ba563c414cee6a3b1b6d707fa4ca4b289118",
    "unlim-P05-q004": "8baf7e3994d33835fca693b93258b99e13873e96e4a701db6c9eaa7c4bdb4f20",
    "unlim-P05-q011": "764067c81d583ce73b49c572bb4a9889954bb1ba4e18da13fecf7ece732688b3",
    "unlim-P05-q012": "bace7f029c1ca5b89c85aa2d35c88748c317a26fd0cd78f77f250337f8d3df90",
    "unlim-P05-q013": "37a037349548b0bfe06c10c0196a1d0781086013df8f607f4cb70ce317f2cbff",
    "unlim-P05-q014": "439641c5fd424be6f9752c374c590425cb7be44be9f2d129575f113420671b0a",
    "unlim-P05-q021": "56f301ab6c317378d0c0caed8c9f711a0c060219734d5fec1f15fafd9d04d209",
    "unlim-P05-q022": "5f5eeed7c7d4937176ee084a7562004ad28b6c15fd300316134157e11c50aa39",
    "unlim-P05-q023": "34e2b0368fb565ba8414691724d007a1966c9df3114955c8db1befc765b3e171",
    "unlim-P05-q024": "5caef3a9b88069d117067bfdbf3e4ed890a58114c9c3c060ba24b310b02f164b",
    "unlim-P05-q031": "f46ccb9724fc4933f14ffa6912586069e89b10148c07fadccdc22f26b72c0c8d",
    "unlim-P05-q032": "59f0d38b669704a5dccee0dbbc1fb4ed88bb52eb3628ae55b084851b7844f48c",
    "unlim-P05-q033": "20dc5d5fff7330b0d6e501817ec75fb4e3bfe257d629a05853bf6378c4777292",
    "unlim-P05-q034": "d54f589d1472f8238d31d0ed7f7d87d443f990d0079d7004dc5f3608c7efcb92",
}
REMOVED_LEGACY_IDS = {
    f"unlim-P05-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")
# LaTeX commands whose leading backslash must be doubled in source, i.e. the
# template must print ONE runtime backslash per command, never a raw tab/newline
# produced by a collapsed escape (`\t` = tab, `\c` = non-escape).
LATEX_COMMANDS = ("\\dfrac", "\\frac", "\\left", "\\right", "\\sqrt", "\\text",
                  "\\times", "\\cdot", "\\theta", "\\omega", "\\alpha", "\\beta",
                  "\\tan", "\\Delta", "\\circ", "\\mu", "\\eta", "\\vec")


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


class P05ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-P05.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-P05.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("P05", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("P05"), set(LEGACY_P05))
        entries = unit_classes("P05")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_P05)
        self.assertEqual(len(entries), 39)
        self.assertEqual(len({tpl for _, tpl in entries}), 39)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 39)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-P05-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-P05-q{i:03d}" for i in range(41, 181)]
        self.assertEqual(ids, expected_ids)
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]],
                         list(range(1, 157)))
        self.assertFalse(set(ids) & REMOVED_LEGACY_IDS)
        self.assertEqual(self.bank["questionCount"], 156)
        self.assertEqual(self.bank["maxTwelfths"], 1872)
        self.assertEqual(set(self.sols), set(ids))

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        by_id = {q["id"]: q for q in self.bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": self.sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_P05:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("P05")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "P05 new questions are Cat-I only")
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
        for cls, tpl in unit_classes("P05")[4:]:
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
        # Single-letter braces that legitimately occur in P05 solution text:
        # unit symbols inside \text{...} (m, s), the planet subscript label
        # W_{\text{p}}, a generic divisor k in prose, and single-letter
        # numerators/denominators in \dfrac (a, d, g, h, r); any other letter
        # must be an f-string leak (earlier units' Round-1 rule).
        allowed = {"a", "d", "g", "h", "k", "m", "p", "r", "s"}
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
        for cls, tpl in unit_classes("P05")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (31, 4))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # a binding-energy stem whose printed GM is deleted (required param)
        s = first["binding_energy_satellite"]
        rejected("binding_energy_satellite",
                 re.sub(r"\$GM=\d+", "", s, count=1))
        # a depth-gravity stem whose printed d is deleted (required param)
        s = first["g_depth_value"]
        rejected("g_depth_value",
                 re.sub(r"\$d=\d+", "", s, count=1))
        # an orbital-speed stem whose printed r is deleted (required param)
        s = first["orbital_speed_at_height"]
        rejected("orbital_speed_at_height",
                 re.sub(r"\$r=\d+", "", s, count=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
