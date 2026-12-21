"""Regression checks for the Phase-20 P06 exact-four Elasticity bank.

Run: python scripts/generators/test_p06_exactfour.py

The 4 legacy templates and 27 new Elasticity templates each emit
exactly four questions (31 * 4 = 124). The first four legacy draws retain
their shipped IDs and payloads; retired legacy slots are never reused.
Every new template's answer is re-derived from its own printed stem
through the SPEC, never from the generator's private parameters. All 27
new P06 templates are numeric-keyed (Category-I); no text-keyed SPECs are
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
LEGACY_P06 = ["elas_hooke_force", "elas_young", "elas_stress", "elas_strain"]
RETAINED_LEGACY_SEEDS = {
    "elas_hooke_force": [31000, 31100, 31200, 31300],
    "elas_young": [32000, 32100, 32200, 32300],
    "elas_stress": [33000, 33100, 33200, 33300],
    "elas_strain": [34000, 34100, 34200, 34300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-P06-q001": "98050d654bdce3c2e54ac9281b9a6878c7a4e7bc21014ef1cbc3d3540043a6b3",
    "unlim-P06-q002": "2d3289e9300cd40adeb7d56e9ee766b9669c4046800a27e7a8e18f54f73349c4",
    "unlim-P06-q003": "4b1078994643c04ac3dd12055052c634133cde5b3d47592f0d36d06fa88a5857",
    "unlim-P06-q004": "43af54e51fc5d986cf1bd2b569d0606a2e775a6bf099ec58049e68236895fbc4",
    "unlim-P06-q011": "b8537bdb6b2888c4521b860c38d648333d7dc019fe95cd806212a5571a13748e",
    "unlim-P06-q012": "7206bd20e6e24613a029fa4de4f873c2cabe89c9f5beb6dde404d65301553d59",
    "unlim-P06-q013": "dd8d4be5c800ccf4f2aec4c6d13ece1bb96d9b02a38f28c43dd852f68656e513",
    "unlim-P06-q014": "474ded6577d812679ecf602f3b17c252b24093d30dc5f25f355fcbda0de2b342",
    "unlim-P06-q021": "d5be95fc11d7956182b511f0136e9ac8af622028002e494df1fe6183ed5ee4a3",
    "unlim-P06-q022": "9b1e2cf667f6a44ec5787b35f282b72198fb609c33cdc55a582862bc3659ef8d",
    "unlim-P06-q023": "4b47130183ad6636371a0ef7e9f294c688e537650de20ff837ba0fe6089d42b0",
    "unlim-P06-q024": "6e2364b662829d2ac0391cd3c343a4bb741ec203ed73212cd42e137a5121d6a2",
    "unlim-P06-q031": "3d5caf2189bcbfd42ca4eace383898812240b3082c634e48b24a9cf4c1423fe0",
    "unlim-P06-q032": "1565ae7deeb4b97d2e27c9c80d9ffaf7bd208297fd0a7b705290f413bd3fec53",
    "unlim-P06-q033": "c79a48eed33901e1ce975b65db43a2016ac5819126d3a0bb6bcb02e4c9529262",
    "unlim-P06-q034": "ec7d294f02d495ac4cd713e88a089ec0d412b08f13ed05fe08a909caca39222e",
}
REMOVED_LEGACY_IDS = {
    f"unlim-P06-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")
# LaTeX commands whose leading backslash must be doubled in source, i.e. the
# template must print ONE runtime backslash per command, never a raw tab/newline
# produced by a collapsed escape (`\t` = tab, `\c` = non-escape).
LATEX_COMMANDS = ("\\dfrac", "\\frac", "\\left", "\\right", "\\sqrt", "\\text",
                  "\\times", "\\cdot", "\\theta", "\\alpha", "\\beta",
                  "\\tan", "\\Delta", "\\circ", "\\mu", "\\eta", "\\vec",
                  "\\ln", "\\rho", "\\sigma", "\\nu", "\\varepsilon", "\\pi")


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


class P06ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-P06.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-P06.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("P06", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("P06"), set(LEGACY_P06))
        entries = unit_classes("P06")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_P06)
        self.assertEqual(len(entries), 31)
        self.assertEqual(len({tpl for _, tpl in entries}), 31)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 31)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-P06-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-P06-q{i:03d}" for i in range(41, 149)]
        self.assertEqual(ids, expected_ids)
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]],
                         list(range(1, 125)))
        self.assertFalse(set(ids) & REMOVED_LEGACY_IDS)
        self.assertEqual(self.bank["questionCount"], 124)
        self.assertEqual(self.bank["maxTwelfths"], 1488)
        self.assertEqual(set(self.sols), set(ids))

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        by_id = {q["id"]: q for q in self.bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": self.sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_P06:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("P06")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "P06 new questions are Cat-I only")
            self.assertIn(tpl, SPECS, tpl)
            self.assertEqual(_derive(q, tpl), q["key"]["correct"], q["id"])

    def test_elastic_moduli_relation_first_principles(self):
        """Step-8 Round-1 blocker guard: Y = 2G(1+nu) implies
        nu = Y/(2G) - 1 = n/2 - 1 for Y/G = n (JELET 2021 Q90 anchor:
        n = 2.5 -> nu = 1/4). The expected values below are derived from
        that identity here, not from the emitter or the SPEC, so a shared
        emitter/SPEC algebra error cannot pass by self-consistency."""
        spec_compute = SPECS["elastic_moduli_relation"]["compute"]
        for n in (sp.Rational(21, 10), sp.Rational(5, 2), sp.Rational(3, 1)):
            expected = n / 2 - 1
            self.assertEqual(sp.simplify(spec_compute({"n": n}) - expected), 0, f"SPEC n={n}")
        for q in self.bank["questions"]:
            if _tpl_of(q) != "elastic_moduli_relation":
                continue
            m = re.search(r"is \$([\d.]+)\$ times", q["stemLatex"])
            self.assertIsNotNone(m, q["id"])
            n = sp.Rational(m.group(1))
            expected = n / 2 - 1
            self.assertTrue(0 < expected <= sp.Rational(1, 2),
                            f"{q['id']}: unphysical nu={expected} for n={n}")
            keyed = [o for o in q["options"] if o["id"] in q["key"]["correct"]]
            self.assertEqual(len(keyed), 1, q["id"])
            self.assertEqual(sp.simplify(_parse_value(keyed[0]["latex"]) - expected), 0,
                             f"{q['id']}: keyed option != first-principles nu")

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
        for cls, tpl in unit_classes("P06")[4:]:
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
        # Single-letter braces that legitimately occur in P06 solution text:
        # unit symbols inside \text{...} (m, s), generic symbols in prose
        # (k, r), and single-letter numerators in \dfrac (a, d, g, h); any
        # other letter must be an f-string leak (earlier units' Round-1 rule).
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
        for cls, tpl in unit_classes("P06")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (27, 0))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # a lift-acceleration stem whose printed radius is deleted (required param)
        s = first["lift_max_acceleration"]
        rejected("lift_max_acceleration",
                 re.sub(r"\$r=\d+\$ mm", "", s, count=1))
        # a bulk-initial-volume stem whose printed initial pressure is deleted
        s = first["bulk_initial_volume"]
        rejected("bulk_initial_volume",
                 re.sub(r"kept at \$\d+\$ atm", "", s, count=1))
        # a Young-experiment stem whose printed radius is deleted (required param)
        s = first["young_modulus_experiment"]
        rejected("young_modulus_experiment",
                 re.sub(r"radius \$\d+\$ mm", "", s, count=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
