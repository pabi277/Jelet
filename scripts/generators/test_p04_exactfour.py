"""Regression checks for the Phase-20 P04 exact-four Work/Power/Energy bank.

Run: python scripts/generators/test_p04_exactfour.py

The 4 legacy templates and 32 new Work/Power/Energy templates each emit
exactly four questions (36 * 4 = 144). The first four legacy draws retain
their shipped IDs and payloads; retired legacy slots are never reused.
Every new template's answer is re-derived from its own printed stem
through the SPEC, never from the generator's private parameters. All 31
new P04 templates are numeric-keyed (Category-I); no text-keyed SPECs are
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
LEGACY_P04 = ["wpe_work", "wpe_kinetic", "wpe_power", "wpe_potential"]
RETAINED_LEGACY_SEEDS = {
    "wpe_work": [29000, 29101, 29200, 29300],
    "wpe_kinetic": [30000, 30100, 30201, 30300],
    "wpe_power": [31000, 31100, 31200, 31300],
    "wpe_potential": [32000, 32100, 32200, 32300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-P04-q001": "f587042ac9081f773425df550f140d82317c5db8fc53f5d59906a7e88dfa1663",
    "unlim-P04-q002": "be16b2b4b467ee75c550261928a97c43f59514252d541fdca3c118f0c270223c",
    "unlim-P04-q003": "0b2308da137ac7f416627bb86ff3a1d6a347cbc87db7d39d665091dac68fd939",
    "unlim-P04-q004": "205d728d5421c8c91ce592c261ce1f13fdd5a1173cf4f89689de488218a164e7",
    "unlim-P04-q011": "f39653f4d903ff29fa2d7b6feaf1f2af1eaf627f7079577e6828056483a722e4",
    "unlim-P04-q012": "505641c7f66655919088c4edc2de1f37d262844ea1f1eb7e270c64d87b5bec32",
    "unlim-P04-q013": "bc758c7e374c24fea4833cca11ee5a639b06ebd5da8e796156d609ab4036ac2c",
    "unlim-P04-q014": "92d8224927b1d179e6cc67b102e5fd8140be93cf939066b01e59badcf2a64db3",
    "unlim-P04-q021": "9989697ccff1e3396af6ca5de89545071ea6418b12da9eacf20c6ead3129c79c",
    "unlim-P04-q022": "0b38d26d33a76ef9dee3a958673e9a9350c88848697d23bf8ca230dc4489f4d0",
    "unlim-P04-q023": "18c128524ae971fa3e184db8c5aad019fca259a8fb51d62cd56b918276085769",
    "unlim-P04-q024": "61ec5b39bb7b39a4aed42312230f5f504d9dccc889abd47184b693a3a977bf64",
    "unlim-P04-q031": "db452654c8af6b1ad009143535035a49f47c8920fd85301f54810affaa50fd5f",
    "unlim-P04-q032": "b31e5ff213295296b97a47d176056500bf1f1711cb135eb00aa97034930a9407",
    "unlim-P04-q033": "019f1d80194796181682d58c8dc7ff93bea19251bba7f251c7eef99cec89821c",
    "unlim-P04-q034": "11a6e258099351184cbf42ac8686d917a43fb1d1809cc976179210ed7ad30b81",
}
REMOVED_LEGACY_IDS = {
    f"unlim-P04-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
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


class P04ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-P04.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-P04.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("P04", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("P04"), set(LEGACY_P04))
        entries = unit_classes("P04")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_P04)
        self.assertEqual(len(entries), 36)
        self.assertEqual(len({tpl for _, tpl in entries}), 36)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 36)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-P04-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-P04-q{i:03d}" for i in range(41, 169)]
        self.assertEqual(ids, expected_ids)
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]],
                         list(range(1, 145)))
        self.assertFalse(set(ids) & REMOVED_LEGACY_IDS)
        self.assertEqual(self.bank["questionCount"], 144)
        self.assertEqual(self.bank["maxTwelfths"], 1728)
        self.assertEqual(set(self.sols), set(ids))

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        by_id = {q["id"]: q for q in self.bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": self.sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_P04:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("P04")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "P04 new questions are Cat-I only")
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
        for cls, tpl in unit_classes("P04")[4:]:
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
        # Single-letter braces that legitimately occur in P04 solution text:
        # unit/quantity symbols inside \text{...} (m, s), vector components
        # \vec{a}/\vec{v}/\vec{r}, and denominator letters in \dfrac{W}{t}
        # and \dfrac{...}{s}; any other letter must be an f-string leak
        # (P01/P02/P03 Round-1 rule).
        allowed = {"a", "m", "r", "s", "t", "v"}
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
        for cls, tpl in unit_classes("P04")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (28, 4))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # a vector-work stem whose printed Fx is deleted (required param)
        s = first["vector_force_work"]
        rejected("vector_force_work",
                 re.sub(r"F_x=-?\d+", "", s, count=1))
        # a potential-gradient stem whose printed a is deleted (required param)
        s = first["potential_gradient_force"]
        rejected("potential_gradient_force",
                 re.sub(r"\$a=-?\d+", "", s, count=1))
        # a spring stem whose printed stiffness is deleted (required param)
        s = first["spring_potential_energy"]
        rejected("spring_potential_energy",
                 re.sub(r"\$k=\d+", "", s, count=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
