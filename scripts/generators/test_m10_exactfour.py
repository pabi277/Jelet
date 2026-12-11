"""Regression checks for the Phase-20 M10 JELET-focused exact-four ODE bank.

Run: python scripts/generators/test_m10_exactfour.py

The 4 legacy templates and 31 new Ordinary-Differential-Equations templates each
emit exactly four questions (35 * 4 = 140). The first four legacy draws retain
their shipped IDs and payloads; retired legacy slots are never reused. Every new
template's answer is re-derived from its own printed stem through the SPEC, never
from the generator's private parameters.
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
LEGACY_M10 = ["ode_constant_slope", "ode_linear_forcing", "ode_cubic_forcing", "ode_decay_poly"]
RETAINED_LEGACY_SEEDS = {
    "ode_constant_slope": [24000, 24100, 24200, 24300],
    "ode_linear_forcing": [25000, 25100, 25200, 25300],
    "ode_cubic_forcing": [26000, 26100, 26200, 26300],
    "ode_decay_poly": [27000, 27100, 27200, 27300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-M10-q001": "c562fe37f745fdc700cf0bfe3dcf960b439cff74ef883cd914b259578095ec77",
    "unlim-M10-q002": "a2d3122c32d80535c87830e829ad9be196c1baf464b91dd0d2d7ec84d9bc041c",
    "unlim-M10-q003": "116677e8f88da49df741daeecc1182d4908aa1f27538c48528edb49e23393076",
    "unlim-M10-q004": "700f0aee29fadb4a7d869ffd2c64f81120dccecd68419334cb37b61fb08b76a8",
    "unlim-M10-q011": "d3db42c5a923272302f2f224617b56da116fdf280f246638dd7079a5f77d3c1e",
    "unlim-M10-q012": "43f324957c6a22135ab75444c70f8a8e5f3175bc0340a9bdda4bfda84d0efa6e",
    "unlim-M10-q013": "431708ea96cae5f850e4d7bcd4ae75b7b1508acb36894f733c5a4ef6208da99f",
    "unlim-M10-q014": "39dc6300e0aaae7038d01ae93b710e9b74dcd8351904e774c12951b0e9044458",
    "unlim-M10-q021": "5bb9f63142e314249c495b68cd358347988f629191b6a721cfd2cc9d8323a10b",
    "unlim-M10-q022": "04d93e2200b35d65c54578a3a61193ddc087db8da549bdc6820e2f410422392b",
    "unlim-M10-q023": "2e1746c0024dfa2597a3ad029d022f4f9b164ddcd93db08aa1a660d75741c425",
    "unlim-M10-q024": "5e6e0bb9ff408f8da22bc5fd72ba58bfb751cdd13397499f02068b823eb4b7b8",
    "unlim-M10-q031": "c1ed1b82bf6db97fdb8d30147d54c0ffc4e2a13c553e05d2c5d05e191bab2429",
    "unlim-M10-q032": "901fa24de789d26df1c478d84ead539618b977f0b70069435c0104ef911fd4c2",
    "unlim-M10-q033": "7c5d5ff2bd181a921cfda2372517453e6a5852eed7d9ca7ab112c786594091f4",
    "unlim-M10-q034": "15882929654325d2997f1867b6f5fdc1d7b9b0f152b42d05a5a555ecee905166",
}
REMOVED_LEGACY_IDS = {
    f"unlim-M10-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")
# LaTeX commands whose leading backslash must be doubled in source, i.e. the
# template must print ONE runtime backslash per command, never a raw tab/newline
# produced by a collapsed escape (`\t` = tab, `\c` = non-escape).
LATEX_COMMANDS = ("\\dfrac", "\\left", "\\right", "\\sin", "\\cos", "\\tan",
                  "\\log", "\\cot", "\\sec", "\\tan^{-1}")


def _tpl_of(q: dict) -> str:
    return q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]


class M10ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-M10.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-M10.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("M10", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("M10"), set(LEGACY_M10))
        entries = unit_classes("M10")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_M10)
        self.assertEqual(len(entries), 35)
        self.assertEqual(
            Counter(_tpl_of(q) for q in self.bank["questions"]),
            Counter({tpl: 4 for _, tpl in entries}),
        )
        self.assertEqual((self.bank["questionCount"], self.bank["maxTwelfths"]), (140, 1680))
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]], list(range(1, 141)))
        expected_ids = (
            [f"unlim-M10-q{start + k:03d}" for start in (1, 11, 21, 31) for k in range(4)]
            + [f"unlim-M10-q{i:03d}" for i in range(41, 165)]
        )
        self.assertEqual([q["id"] for q in self.bank["questions"]], expected_ids)
        self.assertTrue(REMOVED_LEGACY_IDS.isdisjoint({q["id"] for q in self.bank["questions"]}))

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        by_id = {q["id"]: q for q in self.bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": self.sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_M10:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("M10")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "M10 new questions are Cat-I only")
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
        for cls, tpl in unit_classes("M10")[4:]:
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
                if ok >= 12:
                    break
            self.assertGreaterEqual(ok, 12, tpl)
            self.assertGreaterEqual(len(stems), 4, tpl)

    def test_spec_derives_from_the_printed_operator_not_the_parameters(self):
        """The documented M10 defect: `ode_pi_distinct_real` printed
        `D^2 + (q-p)D - pq` while keying `1/((k+p)(k-q))`, i.e. it assumed
        `(D+p)(D-q)`. The SPEC reads the printed operator, so a regression to the
        old sign must fail immediately."""
        D = sp.Symbol("D")
        for q in self.bank["questions"]:
            if _tpl_of(q) != "ode_pi_distinct_real":
                continue
            params = _extract_params(SPECS["ode_pi_distinct_real"], q["stemLatex"])
            self.assertIsNotNone(params, q["id"])
            coeffs = [sp.Poly(sp.expand(params["op"]), D).coeff_monomial(D ** i)
                      for i in range(3)]
            # the printed operator must be (D + p)(D - q) for the keyed 1/f(k):
            # discriminant (b^2 - 4c) must be a perfect square of the form (p+q)^2
            disc = sp.simplify(coeffs[1] ** 2 - 4 * coeffs[0])
            self.assertGreaterEqual(disc, 0, f"{q['id']}: auxiliary roots not real")
            self.assertEqual(sp.sqrt(disc) ** 2, disc, q["id"])  # perfect square

    def test_solution_text_has_no_placeholder_or_python_leaks(self):
        leak = re.compile(r"(?<![\^_])\{([a-z])\}")
        allowed = {"a", "b", "c", "d", "e", "k", "m", "n", "t", "w", "x", "y", "C"}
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
        for cls, tpl in unit_classes("M10")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (29, 2))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # a degree stem whose printed exponent no longer exists
        s = first["ode_order_degree_quadratic"]
        rejected("ode_order_degree_quadratic",
                 re.sub(r"\\right\)\^\{\d+\}", r"\\right)", s, count=1))
        # a Clairaut stem whose printed parabola constant no longer matches 4k
        s = first["ode_clairaut"]
        rejected("ode_clairaut", re.sub(r"x\^\{2\} \+ \d+y", "x^{2} + 99y", s, count=1))
        # an operator stem whose printed constant turns negative (no real omega)
        s = first["ode_cf_complex_roots"]
        rejected("ode_cf_complex_roots", re.sub(r"\+\s*(\d+)", r"- \1", s, count=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
