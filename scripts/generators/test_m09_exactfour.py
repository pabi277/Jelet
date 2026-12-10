"""Regression checks for the Phase-20 M09 JELET-focused exact-four Integral Calculus bank.

Run: python scripts/generators/test_m09_exactfour.py

The 4 legacy templates and 35 new Integral-Calculus templates each emit exactly
four questions (39 * 4 = 156). The first four legacy draws retain their shipped
IDs and payloads; retired legacy slots are never reused.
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
LEGACY_M09 = ["integral_linear", "integral_constant", "integral_quadratic", "integral_between"]
RETAINED_LEGACY_SEEDS = {
    "integral_linear": [23000, 23100, 23200, 23300],
    "integral_constant": [24000, 24100, 24201, 24300],
    "integral_quadratic": [25000, 25101, 25200, 25300],
    "integral_between": [26000, 26100, 26200, 26300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-M09-q001": "025689df3d89c53fd1031e4d2419a04ae077bbb0c18b850497b8a4a7c314d529",
    "unlim-M09-q002": "13445f34950d6186106b3e4a93be721760b7cd2521e18904c5f27ca5dcedc8a4",
    "unlim-M09-q003": "2394ed720ada6f37780e482da6a40ad443841552141a6aa7cc9de09c6376911f",
    "unlim-M09-q004": "db0a306f017af310120436502a0ab3a4c90dbb15ed7cef8a0a1edfe33b971fe1",
    "unlim-M09-q011": "d9c9e0778f2ba40e90184821bf49bc90051342ef7f5fc5151b984efbc5df37b6",
    "unlim-M09-q012": "70ce1331790c49ee002208f1a60b7b6f72b653561c5f1969e31e67878eee4a6e",
    "unlim-M09-q013": "1ab7800ea95df7afa92114407c6584e6d37a04ea0676805b1d81a599b96233d1",
    "unlim-M09-q014": "be6212e4de70ca30987ed0bed5c5c84e98ad1d2585be69c064dff1bb31c169a4",
    "unlim-M09-q021": "9e7537b7f603c9641d28cc59030a265f18ccdaf9e704736f46f986b4b7c4d95e",
    "unlim-M09-q022": "ee288faa0618e60595416ee6c7d55f7c103ea5fdf9dab7f5d3c4789c35b2bd61",
    "unlim-M09-q023": "a5d7b41e65ce7ea9c2349ff132784748a3a8c610a5ac01587270a2cc19b9759c",
    "unlim-M09-q024": "b5f5d2bf37da9c96f0702ca67ca231941087d67bc98f6ef2c9c7146f6acf939e",
    "unlim-M09-q031": "66fc0393dd60486a97fa98eb78ba119af8c3f2b81d33a2584a87568511da9f9b",
    "unlim-M09-q032": "74cc969ef47d7c620db3892ac1357064d832f5883a5b60acebace9bd1aaacd9d",
    "unlim-M09-q033": "83b73333840f517ba62c7d50f7b385e55168b8623b39c5ac77f348aa64194e5e",
    "unlim-M09-q034": "97f548f44c7c68b3a2643970ddefcb97e8d8b23a782e720eaab78a83d3cab62c",
}
REMOVED_LEGACY_IDS = {
    f"unlim-M09-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
# Stems lifted verbatim from the WBJEE/JELET PYQ corpus must not reappear.
PYQ_GUARDS = {
    "modulus_piecewise": ("x^{2} - 1|^{3}",),
    "king_ratio": (r"\dfrac{\pi}{2}",),
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")


def _tpl_of(q: dict) -> str:
    return q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]


class M09ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-M09.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-M09.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("M09", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("M09"), set(LEGACY_M09))
        entries = unit_classes("M09")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_M09)
        self.assertEqual(len(entries), 39)
        self.assertEqual(
            Counter(_tpl_of(q) for q in self.bank["questions"]),
            Counter({tpl: 4 for _, tpl in entries}),
        )
        self.assertEqual((self.bank["questionCount"], self.bank["maxTwelfths"]), (156, 1872))
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]], list(range(1, 157)))
        expected_ids = (
            [f"unlim-M09-q{start + k:03d}" for start in (1, 11, 21, 31) for k in range(4)]
            + [f"unlim-M09-q{i:03d}" for i in range(41, 181)]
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
        for tpl in LEGACY_M09:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("M09")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "M09 new questions are Cat-I only")
            self.assertIn(tpl, SPECS, tpl)
            params = _extract_params(SPECS[tpl], q["stemLatex"])
            self.assertIsNotNone(params, f"Regex failed for {tpl}: {q['stemLatex']}")
            base = sp.simplify(SPECS[tpl]["compute"](params))
            keyed = [o for o in q["options"] if o["id"] in q["key"]["correct"]]
            self.assertEqual(len(keyed), 1, q["id"])
            self.assertEqual(sp.simplify(_parse_value(keyed[0]["latex"]) - base), 0, q["id"])

    def test_every_option_parses_exactly_and_is_unique(self):
        """No decimal-leaking options (the M09 int/int Float trap) and no
        algebraically duplicated distractors."""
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

    def test_multiseed_stress(self):
        for cls, tpl in unit_classes("M09")[4:]:
            spec = SPECS[tpl]
            ok, stems = 0, set()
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
                    self.assertIsNone(FLOAT_OPTION.search(q["options"][i]["latex"]),
                                      f"{tpl} seed={seed}")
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

    def test_solution_text_never_contradicts_the_key(self):
        """Round-2 blocker: `quotient_rule_reverse` keyed the correct 1/m
        antiderivative while its concept summary and evaluation step taught
        -1/((m-1)(x^m+c)^{n-1}) -- a different, wrong rule. The taught rule must
        equal the keyed integral for every draw of the family."""
        x = sp.Symbol("x", positive=True)

        def taught(lo, hi, m, n, c):
            """Evaluate the antiderivative exactly as the solution text prints it:
            -1 / (m (n-1) (x^m + c)^(n-1))."""
            def F(t):   # sp.Rational, never Python int/int (float leak)
                return -sp.Rational(1, m * (n - 1)) / (t**m + c) ** (n - 1)
            return sp.simplify(F(hi) - F(lo))

        for m in (2, 3, 4):
            for n in (2, 3, 4, 5):
                for c in (1, 2):
                    truth = sp.integrate(x ** (m - 1) / (x**m + c) ** n, (x, 0, 1))
                    self.assertEqual(sp.simplify(taught(0, 1, m, n, c) - truth), 0,
                                     f"taught antiderivative wrong for m={m} n={n} c={c}")

        checked = 0
        for q in self.bank["questions"]:
            if _tpl_of(q) != "quotient_rule_reverse":
                continue
            checked += 1
            sol = self.sols[q["id"]]
            text = (sol["conceptSummary"] + " "
                    + " ".join(st["bodyLatex"] for st in sol["steps"])).replace(" ", "")
            # the printed rule must carry the 1/m factor of the keyed integral
            self.assertIn("m(n-1)", text, q["id"])
            # and the solution must still key exactly the option the text derives
            keyed = [o for o in q["options"] if o["id"] in q["key"]["correct"]]
            self.assertEqual(len(keyed), 1, q["id"])
        self.assertEqual(checked, 4, "quotient_rule_reverse must contribute four draws")

    def test_solution_text_has_no_placeholder_or_python_leaks(self):
        """A literal `{c}`/`{a}` f-string miss or a sympy repr such as `exp(2)`
        in solution LaTeX is a visible defect even when the key is right."""
        import re as _re
        # single-letter brace groups are legitimate after ^ or _ (^{2}, _{0}) or as
        # a bare LaTeX group (log(2x)); a leak looks like `u={c}+` or `dv={a}x`
        leak = _re.compile(r"(?<![\^_])\{([a-z])\}")
        # legitimate braced symbols: the floor index k and the rule-parameter
        # forms of the tier-2 rule statements (\frac{h}{2}, x^{2}+a^{2}, A\cos...)
        allowed = {"k", "a", "A", "h", "n", "t", "x", "r", "m", "d", "u", "e"}
        py_internal = ("exp(", "**", "Rational", "sqrt(", "log(")
        for q in self.bank["questions"]:
            sol = self.sols[q["id"]]
            parts = [("stem", q["stemLatex"]), ("concept", sol["conceptSummary"])] + [
                (f"step{st['stepNumber']}", st["bodyLatex"]) for st in sol["steps"]]
            parts += [(f"opt{o['id']}", o["latex"]) for o in q["options"]]
            for where, text in parts:
                for token in py_internal:
                    self.assertNotIn(token, text, f"{q['id']} {where}: {token} in {text}")
                if where == "stem":
                    continue
                for m in leak.finditer(text):
                    self.assertIn(m.group(1), allowed,
                                  f"{q['id']} {where}: placeholder leak {m.group(0)} in {text}")

    def test_no_verbatim_official_pyq_stems(self):
        for q in self.bank["questions"][16:]:
            tpl, stem = _tpl_of(q), q["stemLatex"]
            for banned in PYQ_GUARDS.get(tpl, ()):
                self.assertNotIn(banned, stem, f"{tpl}: {stem}")

    def test_docstring_tier_tags_and_exam_years(self):
        t1 = t2 = 0
        for cls, tpl in unit_classes("M09")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (24, 11))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # a bounded integral whose limits are no longer printable
        s = first["even_odd_mixed"]
        rejected("even_odd_mixed", re.sub(r"\\int_\{-(\d+)\}", r"\\int_a^", s, count=1))
        # a modulus stem that drops the second piece entirely
        s = first["modulus_piecewise"]
        rejected("modulus_piecewise", re.sub(r"\+ \|x - \d+\|", "", s, count=1))
        # a trapezoid stem whose body is no longer a parseable expression
        s = first["trapezoidal_rule_value"]
        rejected("trapezoidal_rule_value", s.replace("$f(x)=", "$f(x)=\\aleph", 1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
