"""Regression checks for the Phase-20 P02 exact-four Kinematics bank.

Run: python scripts/generators/test_p02_exactfour.py

The 4 legacy templates and 32 new kinematics templates each emit exactly four
questions (36 * 4 = 144). The first four legacy draws retain their shipped IDs
and payloads; retired legacy slots are never reused. Every new template's
answer is re-derived from its own printed stem through the SPEC, never from the
generator's private parameters. Two P02 templates are text-keyed (SPEC
`"text": True`): `uniform_motion_concept` and `v_t_graph_validity` — their
computes receive the option dicts and return the set of correct option ids.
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
LEGACY_P02 = ["kinematics_final_velocity", "kinematics_displacement",
              "kinematics_acceleration", "kinematics_avg_velocity"]
RETAINED_LEGACY_SEEDS = {
    "kinematics_final_velocity": [27000, 27100, 27200, 27300],
    "kinematics_displacement": [28000, 28100, 28200, 28300],
    "kinematics_acceleration": [29000, 29100, 29200, 29300],
    "kinematics_avg_velocity": [30000, 30100, 30200, 30300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-P02-q001": "2bbbd451ff7a5c23845272af157ed70ba5b1b4258433b69b39a832b4fbebb103",
    "unlim-P02-q002": "41e54fe62a25b099d22e93f68eb130be6fa683e26c724ab84dc801d45201ef5f",
    "unlim-P02-q003": "4b05494c078eeb5af44036ad4d97bcd908e0e0c53e3899fc3d12da8335f6a48f",
    "unlim-P02-q004": "1f0ad7f71442f3ad3e8c07d71d6c24a13b92417fe4236c9dec5e9a4b9bdadf3f",
    "unlim-P02-q011": "9fedeba008d55125fb07eac395284d1da42f5ee4aee2255f8ac31b696202894a",
    "unlim-P02-q012": "730a83077409fa9030c48b4a05d325c9c43b2ec0726cf5794bd521b5a429f190",
    "unlim-P02-q013": "275a5ba1698508f95262da037cac22ac06974d8488abefd20d95bfb5529375ed",
    "unlim-P02-q014": "e4af16a2102fa3fe2570a9e976c590eedc41afe7332d9eeaa195cb09a1cc1024",
    "unlim-P02-q021": "79b6646d093b0d4633d63ff7c8e2569dbcaa7c8b159f6d6cdabc773f3afd4b41",
    "unlim-P02-q022": "d1e44632a07baf9b77d113c7a41269aaeedefe5e238129ab51fa99fc55efe014",
    "unlim-P02-q023": "38c5aeee60de1c07d5dbebbcdfec73c165f66317eda6b646165045e20216d62c",
    "unlim-P02-q024": "999d1ce51f91543d4742afca4eb0b38b128f3f0bb572f68db38113a63832b6ac",
    "unlim-P02-q031": "6a1b2e2ebb1e1d1f8ff3676f614ad6119f2e41e2477e62a6d1a6fbdfdfe2f720",
    "unlim-P02-q032": "f325605a191d47e0a27fb45af14b385e61139c0d36c17a24c695c8dabc1f8ccb",
    "unlim-P02-q033": "ff98bd517b57f6a69d7729cc52eb0550c39388ea140e939f0cae813e8c593a56",
    "unlim-P02-q034": "7149cd6ad374070b4d63c34c9835431064cf109c50d594b54f715c4b94928479",
}
REMOVED_LEGACY_IDS = {
    f"unlim-P02-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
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


class P02ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-P02.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-P02.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("P02", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("P02"), set(LEGACY_P02))
        entries = unit_classes("P02")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_P02)
        self.assertEqual(len(entries), 36)
        self.assertEqual(len({tpl for _, tpl in entries}), 36)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 36)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-P02-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-P02-q{i:03d}" for i in range(41, 169)]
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
        for tpl in LEGACY_P02:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("P02")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "P02 new questions are Cat-I only")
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
        for cls, tpl in unit_classes("P02")[4:]:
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
        # Single-letter braces that legitimately occur in P02 solution text:
        # unit/quantity symbols inside \text{...} (g, m, s, t) and monomial
        # letters in fraction braces (a in {a}{2}, b in {b}{2a}, w in {w}{v_b}).
        # Anything else is an f-string leak (reviewer Round-1 finding 6 rule).
        allowed = {"a", "b", "g", "m", "s", "t", "w"}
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
        for cls, tpl in unit_classes("P02")[4:]:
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

        # an nth-second stem whose printed n is deleted (required param)
        s = first["nth_second_displacement"]
        rejected("nth_second_displacement",
                 re.sub(r"\(\$n=\d+\$\)", "", s, count=1))
        # a two-phase stem whose printed t1 is deleted (required param)
        s = first["two_phase_motion"]
        rejected("two_phase_motion",
                 re.sub(r"\$t_1=\d+\\,\\text\{s\}\$", "", s, count=1))
        # a river-boat stem whose printed width is deleted (required param)
        s = first["river_boat_crossing"]
        rejected("river_boat_crossing",
                 re.sub(r"\$w=\d+\\,\\text\{m\}\$", "", s, count=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
