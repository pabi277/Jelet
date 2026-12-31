"""Regression checks for the Phase-20 P09 exact-four Thermal Expansion bank.

Run: python scripts/generators/test_p09_exactfour.py

The 4 legacy templates and 24 new Thermal Expansion templates each emit exactly
four questions (28 * 4 = 112). The first four legacy draws retain their shipped
IDs and payloads; retired legacy slots are never reused.
Every new answer is re-derived from its own printed stem through the SPEC, and a
second code path re-derives every numeric key here from an explicit closed form.
That guard catches a slip made in one place; it cannot detect a wrong law shared
by all three, so the source-paper anchors and the reviewer's physics check remain
necessary.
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
from generators.verify_bank import SPECS, _extract_params, _norm_txt, _parse_value, _p09_graph_judge

ROOT = Path(__file__).resolve().parents[2]
LEGACY_P09 = ["linear_expansion", "area_expansion", "volume_expansion", "pendulum_error"]
RETAINED_LEGACY_SEEDS = {
    "linear_expansion": [14000, 14100, 14200, 14300],
    "area_expansion": [15000, 15100, 15200, 15300],
    "volume_expansion": [16000, 16100, 16201, 16300],
    "pendulum_error": [17000, 17100, 17200, 17300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-P09-q001": "4f9227bd2742bc637614123e5e224f2a93955ad230f12364b7311a95ad6615d9",
    "unlim-P09-q002": "af1cd2627d9886275798ff67cdb56e2007afbd14ba534cdd77d1605b8a07dbf6",
    "unlim-P09-q003": "4f31325f27bc081c6257b67436ea3aa8e96c6a4ab5f60749a1308a1d526c16e9",
    "unlim-P09-q004": "3493301df33fbd7440d8d5b9f11981a619fb34e161c9dfd19b3f09666978f537",
    "unlim-P09-q011": "b8435b9f70da7fd6fd20ad458df002704bd6885dc7063818a9b6a82fefa0c161",
    "unlim-P09-q012": "88bd763ebad301f9c2f2481d42096b2cd70c1af0e0d10c321f1ec9df89c1d2a7",
    "unlim-P09-q013": "ab7158595390fddc1d6729dd67310aca41a19c7b0ac7f5f5cdb13be57c0dadfa",
    "unlim-P09-q014": "54110241defd0a8ea9a63276e04b17933dbb5c8d7316b63e4b7e93a20a676a2d",
    "unlim-P09-q021": "c95bd8b11d346b41468191f08fc79023a5db07765f852b45f5e1f35757f3d8c8",
    "unlim-P09-q022": "5c9969f0acc34a791d104656647ee0eda72387369cf5973eab113db85d515f3b",
    "unlim-P09-q023": "57919adc39dd9e51b5bd0df95288d27fcc6b1d3623d8a64fd39aa43569a55ff9",
    "unlim-P09-q024": "8b9e05c3ba5aafa8cb265035838d46173e16cc57bcf7d10c5fb27964138afc75",
    "unlim-P09-q031": "9e66739c159fa1f5493d308efce140c55dc5b29182265c1f2be9a65c885fe241",
    "unlim-P09-q032": "3d89372281e9983d860ae2d69f1e15bae37c4203df16cfbd655188cc0c496715",
    "unlim-P09-q033": "c3d83e644996c8f69a41aa0278cd82e42c999a16686933eeb6df6a655f4de544",
    "unlim-P09-q034": "4b7ac212cafcf881b508d5c968900eb8fae29bb8d2a9011d3cf47a3bca1a3cd1",
}
REMOVED_LEGACY_IDS = {
    f"unlim-P09-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")
# LaTeX commands whose leading backslash must be doubled in source, i.e. the
# template must print ONE runtime backslash per command, never a raw tab/newline
# produced by a collapsed escape (`\t` = tab, `\c` = non-escape).
LATEX_COMMANDS = ("\\dfrac", "\\frac", "\\left", "\\right", "\\sqrt", "\\text",
                  "\\times", "\\cdot", "\\theta", "\\alpha", "\\beta",
                  "\\tan", "\\Delta", "\\circ", "\\mu", "\\eta", "\\vec",
                  "\\ln", "\\rho", "\\sigma", "\\nu", "\\gamma", "\\varepsilon", "\\pi")


TEXT_TEMPLATES = {"thm_apparent_compare", "thm_two_step_relation", "thm_bimetal_side",
                  "thm_density_max_temp", "thm_water_brim", "thm_graph_shape",
                  "thm_statement_pair", "thm_assertion_reason"}


def _read(lead: str, stem: str, back: bool = False):
    """The printed number that follows `lead` (or, with back, the last one before
    it): integer, decimal or \\dfrac{a}{b}, exactly. `^` means the start."""
    if back:
        return sp.Rational(re.findall(r"[\d.]+", stem[:stem.index(lead)])[-1])
    pat = r"^\$" if lead == "^" else re.escape(lead)
    m = re.search(pat + r"(?:\\dfrac\{(\d+)\}\{(\d+)\}|(\d+(?:\.\d+)?))", stem)
    assert m, f"no number after {lead!r} in {stem}"
    return sp.Rational(int(m.group(1)), int(m.group(2))) if m.group(1) else sp.Rational(m.group(3))


# Closed forms on the printed numbers (coefficients in units of 10^-6 K^-1),
# written out without looking at the emitter: v(lead) is the number printed
# after `lead`.
FORMULAS = {
    "thm_flask_mercury": lambda v, s: 3 * v("linear expansion of the glass is $") * v("capacity $") / v("real expansion of mercury is $"),
    "thm_wall_stress": lambda v, s: v("Young's modulus $") * 10**11
        * (v(r"$\alpha=") * v("raised by $") - (v("walls stand $") - v("natural length $")) * 10**6 / v("natural length $")) / 10**6,
    "thm_apparent_coeff": lambda v, s: v("real expansion $") - 3 * v("coefficient of linear expansion $"),
    "thm_apparent_vessel_alpha": lambda v, s: (v("apparent expansion $") + 3 * v("whose coefficient of linear expansion is $")
        - v("apparent coefficient is $")) / 3,
    "thm_overflow_volume": lambda v, s: v("capacity $") * (v("real expansion $") - 3 * v("coefficient of linear expansion $")) * v("On heating by $") / 10**6,
    "thm_composite_rod": lambda v, s: v("first rod has length $") + v("second rod has length $")
        + (v("first rod has length $") * v("expansion $") + v("second rod has length $") * v("coefficient $"))
        * (v("heated to $") - v("composite rod is at $")) / 10**6,
    "thm_hole_diameter": lambda v, s: v("diameter is $") * v("linear expansion of the metal is $") * (v("heated to $") - v("At $")) / 1000,
    "thm_cube_volume": lambda v, s: 3 * v(r"$\alpha=") * sp.sqrt(v("surface area $") / 6)**3 * v("temperature rises by $"),
    "thm_ring_fit": lambda v, s: v("At $") + (v("bangle's diameter is $") - v("inner diameter is $")) * 10**6
        / (v("inner diameter is $") * v(r"$\alpha=")),
    "thm_sheet_area_heat": lambda v, s: 2 * v(r"$\alpha=") * v("length $") * v("width $")
        * (v("heat $") / (v("Its mass is $") * v("specific heat capacity is $"))) / 10**6,
    "thm_final_length": lambda v, s: v("length $") * (1 + v(r"$\alpha=") * (v("to $") - v("from $")) / 10**6),
    "thm_clock_drift": lambda v, s: 86400 * v(r"$\alpha=") * v("by $") / (2 * 10**6),
    "thm_areal_cubical_from_alpha": lambda v, s: (2 if "superficial" in s else 3) * v(r"$\alpha="),
    "thm_density_heated": lambda v, s: v("density $") / (1 + 3 * v(r"$\alpha=") * v("temperature rises by $") / 10**6),
    "thm_constant_difference": lambda v, s: v("length $") * v("linear expansion $") / v("with coefficient $"),
    "thm_alpha_from_data": lambda v, s: v("increases by $") * 10**6 / (v("length $") * v("heated by $")),
}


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


class P09ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-P09.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-P09.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("P09", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("P09"), set(LEGACY_P09))
        entries = unit_classes("P09")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_P09)
        self.assertEqual(len(entries), 28)
        self.assertEqual(len({tpl for _, tpl in entries}), 28)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 28)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-P09-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-P09-q{i:03d}" for i in range(41, 137)]
        self.assertEqual(ids, expected_ids)
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]],
                         list(range(1, 113)))
        self.assertFalse(set(ids) & REMOVED_LEGACY_IDS)
        self.assertEqual(self.bank["questionCount"], 112)
        self.assertEqual(self.bank["maxTwelfths"], 1344)
        self.assertEqual(set(self.sols), set(ids))

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        by_id = {q["id"]: q for q in self.bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": self.sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_P09:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("P09")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "P09 new questions are Cat-I only")
            self.assertIn(tpl, SPECS, tpl)
            self.assertEqual(_derive(q, tpl), q["key"]["correct"], q["id"])

    def test_numeric_keys_match_explicit_formulas(self):
        """Second code path: expected values come from the closed forms written
        out in FORMULAS on the printed numbers. It catches an algebra slip in
        the emitter or the SPEC, not a wrong law shared by all three."""
        seen = set()
        for q in self.bank["questions"][16:]:
            tpl, stem = _tpl_of(q), q["stemLatex"]
            if tpl not in FORMULAS:
                self.assertTrue(SPECS[tpl].get("text"), f"{tpl}: numeric template without a guard")
                continue
            seen.add(tpl)
            expected = FORMULAS[tpl](lambda lead, back=False: _read(lead, stem, back), stem)
            keyed = [o for o in q["options"] if o["id"] in q["key"]["correct"]]
            self.assertEqual(len(keyed), 1, q["id"])
            self.assertEqual(sp.simplify(_parse_value(keyed[0]["latex"]) - expected), 0,
                             f"{q['id']}: key {keyed[0]['latex']} != {expected}")
        self.assertEqual(seen, set(FORMULAS))
        self.assertEqual({tpl for _, tpl in unit_classes("P09")[4:]} - seen, TEXT_TEMPLATES)

    def test_source_paper_anchors(self):
        """The SPEC computes reproduce hand-checked results of the cited papers."""
        F = sp.Rational
        cases = [
            ("thm_flask_mercury", {"V": 1000, "pg": 9, "pr": 180}, 150),                 # JELET 2022 q054
            ("thm_wall_stress", {"L0": 1000, "sep": 1001, "p": 100, "e": 1, "dT": 30}, 2 * 10**8),  # JELET 2022 q065
            ("thm_apparent_coeff", {"pr": 180, "pv": 9}, 153),                           # JELET 2024 q048 (glass 9e-6)
            ("thm_clock_drift", {"p": 20, "dT": 20, "dir": "rises", "verb": "loses"}, F(432, 25)),  # unit-pack MCQ03, ~17.28 s/day
            ("thm_density_heated", {"rho": 1006, "p": 16, "dT": 125}, 1000),             # pool anchor row
            ("thm_final_length", {"L0": 200, "p": 12, "T1": 20, "T2": 70, "dir": "heated"}, F(5003, 25)),  # WBJEE 2018, 2.0012 m
            ("thm_alpha_from_data", {"L0": 200, "dT": 50, "dL": F(6, 25)}, 24),
            ("thm_overflow_volume", {"V": 1000, "pr": 180, "pv": 25, "dT": 50}, F(21, 4)),
            ("thm_areal_cubical_from_alpha", {"p": 12, "kind": "cubical"}, 36),
            ("thm_constant_difference", {"L1": 100, "p1": 24, "p2": 12}, 200),
        ]
        cases = [(t, {k: x if isinstance(x, str) else sp.sympify(x) for k, x in p.items()}, e) for t, p, e in cases]
        for tpl, params, expected in cases:
            self.assertEqual(sp.simplify(SPECS[tpl]["compute"](params) - expected), 0, tpl)
        # JELET 2024 q048: the larger vessel coefficient leaves the smaller
        # apparent coefficient, so the liquid shows more expansion in the
        # vessel whose material expands less.
        self.assertEqual(SPECS["thm_apparent_compare"]["compute"]({"pa": 18, "pb": 9}, []),
                         r"\text{in vessel B}")
        self.assertEqual(SPECS["thm_apparent_compare"]["compute"]({"pa": 9, "pb": 18}, []),
                         r"\text{in vessel A}")
        # Two-step: Delta T is the positive step amount, so heating keys the
        # plus form and cooling the minus form (delta-review MAJOR).
        self.assertEqual(SPECS["thm_two_step_relation"]["compute"](
            {"metal": "copper", "dv": "increased", "dv2": "increased", "sv": "raises"}, []),
            r"$\Delta L_1[1+\alpha\Delta T]$")
        self.assertEqual(SPECS["thm_two_step_relation"]["compute"](
            {"metal": "iron", "dv": "decreased", "dv2": "decreased", "sv": "lowers"}, []),
            r"$\Delta L_1[1-\alpha\Delta T]$")

    def test_every_option_parses_exactly_and_is_unique(self):
        """No decimal-leaking options and no duplicated distractors."""
        for q in self.bank["questions"]:
            self.assertEqual(len(q["options"]), 4, q["id"])
            if SPECS[_tpl_of(q)].get("text"):
                self.assertEqual(len({_norm_txt(o["latex"]) for o in q["options"]}), 4, q["id"])
                continue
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
        for cls, tpl in unit_classes("P09")[4:]:
            spec = SPECS[tpl]
            ok, stems = 0, set()
            for seed in range(94000, 94200):
                try:
                    q = cls().generate(SeededRNG(seed))
                except AssertionError:
                    continue
                ok += 1
                stems.add(q["stem"])
                self.assertEqual(len(q["options"]), 4, f"{tpl} seed={seed}: {len(q['options'])} options")
                self.assertEqual(len(q["correct_letters"]), 1, f"{tpl} seed={seed}: key count")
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
        # unit symbols inside \\text{...} and plain numerators / denominators; any
        # other single letter in braces would be an f-string leak
        allowed = {"d", "g", "h", "m", "r", "s"}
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
        for cls, tpl in unit_classes("P09")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (12, 12))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # each edit removes one fact that the SPEC must read from the stem
        rejected("thm_statement_pair", first["thm_statement_pair"].replace("Statement II:", ""))
        rejected("thm_assertion_reason", first["thm_assertion_reason"].replace("Reason (R):", ""))
        rejected("thm_apparent_coeff", first["thm_apparent_coeff"].replace("real expansion", "apparent expansion"))
        rejected("thm_flask_mercury", first["thm_flask_mercury"].replace("the air space always keeps the same volume", "changes"))
        rejected("thm_wall_stress", first["thm_wall_stress"].replace("Young's modulus", "modulus"))
        rejected("thm_ring_fit", first["thm_ring_fit"].replace("must be heated so that", "must be cooled so that"))

    def _still_verifies(self, q, stem):
        try:
            return _extract_params(SPECS[_tpl_of(q)], stem) is not None and \
                _derive(dict(q, stemLatex=stem), _tpl_of(q)) == q["key"]["correct"]
        except (AssertionError, KeyError, ZeroDivisionError):
            return False

    def test_spec_fact_swaps_break_every_shipped_item(self):
        """Swapping the printed fact that selects the law must break the key
        of every shipped item of the template."""
        swap_kind = {"superficial": "cubical", "cubical": "superficial"}
        for q in self.bank["questions"]:
            tpl = _tpl_of(q)
            if tpl == "thm_areal_cubical_from_alpha":
                stem = q["stemLatex"]
                stem = stem.replace("superficial", "\0").replace("cubical", "superficial").replace("\0", "cubical")
                self.assertFalse(self._still_verifies(q, stem), q["id"])
            elif tpl == "thm_bimetal_side":
                stem = q["stemLatex"]
                stem = stem.replace("heated uniformly", "cooled uniformly") \
                    if "heated uniformly" in stem else stem.replace("cooled uniformly", "heated uniformly")
                self.assertNotEqual(stem, q["stemLatex"], q["id"])
                self.assertFalse(self._still_verifies(q, stem), q["id"])
            elif tpl == "thm_two_step_relation":
                stem = q["stemLatex"]
                if "increased" in stem:
                    stem = stem.replace("increased", "decreased").replace("raises", "lowers")
                else:
                    stem = stem.replace("decreased", "increased").replace("lowers", "raises")
                self.assertNotEqual(stem, q["stemLatex"], q["id"])
                self.assertFalse(self._still_verifies(q, stem), q["id"])
            elif tpl == "thm_water_brim":
                stem = q["stemLatex"]
                if "kept at exactly 4 degrees Celsius" in stem:
                    stem = stem.replace("kept at exactly 4 degrees Celsius", "heated gently")
                    self.assertFalse(self._still_verifies(q, stem), q["id"])
            elif tpl == "thm_apparent_compare":
                m = re.search(r"\\alpha_A=(\d+).*?\\alpha_B=(\d+)", q["stemLatex"])
                self.assertIsNotNone(m, q["id"])
                stem = q["stemLatex"].replace(f"\\alpha_A={m.group(1)}", f"\\alpha_A={m.group(2)}") \
                    .replace(f"\\alpha_B={m.group(2)}", f"\\alpha_B={m.group(1)}", 1) \
                    if m.group(1) != m.group(2) else q["stemLatex"]
                # the replace above is order-sensitive when values overlap;
                # rebuild explicitly to be safe
                stem = (q["stemLatex"][:m.start(1)] + m.group(2) + q["stemLatex"][m.end(1):m.start(2)]
                        + m.group(1) + q["stemLatex"][m.end(2):])
                self.assertFalse(self._still_verifies(q, stem), q["id"])

    def test_every_printed_number_matters(self):
        """Treble each printed number of a numeric item in turn: the key must
        change or the stem be rejected, so no printed datum is ignored.
        Digits inside exponents (10^{-6}, K^{-1}) are fixed print, not data."""
        number = re.compile(r"(?<![\d.^_{])(?<!\{-)\d+(?:\.\d+)?(?!\d)(?!\^\{)")
        for q in self.bank["questions"][16:]:
            if _tpl_of(q) in TEXT_TEMPLATES:
                continue
            stem = q["stemLatex"]
            spots = list(number.finditer(stem))
            self.assertTrue(spots, q["id"])
            for m in spots:
                other = f"{float(m.group()) * 3:g}"
                mutated = stem[:m.start()] + other + stem[m.end():]
                self.assertFalse(self._still_verifies(q, mutated), f"{q['id']}: {m.group()} ignored in {mutated}")

    def test_graph_shape_shapes_are_unambiguous(self):
        """Length/volume/mass vs temperature are affine (offset line), increases
        vs temperature rise go through the origin. (Step-8 MINOR 6: the density
        row was dropped — rho(T) is only approximately linear, so the
        linearisation distractor was arguable; the mass row is exact.)"""
        self.assertEqual(_p09_graph_judge({"yy": "the mass of the rod", "xx": "the temperature"}, []),
                         r"\text{a straight line that does not pass through the origin}")
        self.assertEqual(_p09_graph_judge({"yy": "the increase in length", "xx": "the rise in temperature"}, []),
                         r"\text{a straight line through the origin}")
        self.assertEqual(_p09_graph_judge({"yy": "the length of the rod", "xx": "the temperature"}, []),
                         r"\text{a straight line that does not pass through the origin}")

    def test_no_official_pyq_rows_or_stems(self):
        """Step-8 MAJOR 1 guardrails: the three JELET-anchored templates must
        neither reproduce the official parameter row nor carry the official
        stem phrasing (PYQ = design reference only, study-pack rule 5.2)."""
        import generators.units.P09 as P9
        # official rows excluded from the pools
        self.assertNotIn((1000, 9, 180), P9.P09FlaskMercury.POOL)                       # jelet-2022-q054
        self.assertFalse(any(r[2] > 30 for r in P9.P09WallStress.POOL))                 # jelet-2022-q065 alpha=100
        self.assertNotIn((1000, 1001, 100, 1, 30), P9.P09WallStress.POOL)
        # official stem phrasings absent; the reworded anchors present
        self.assertNotIn("empty space", P9.P09FlaskMercury.STEM)
        self.assertIn("air space always keeps the same volume", P9.P09FlaskMercury.STEM)
        self.assertNotIn("placed symmetrically", P9.P09WallStress.STEM)
        self.assertIn("fits exactly between the walls", P9.P09WallStress.STEM)
        self.assertNotIn("coefficients of apparent expansion of the liquid in the two vessels satisfy",
                         P9.P09ApparentCompare.STEM)
        self.assertIn("In which vessel does the liquid appear to expand more?",
                      P9.P09ApparentCompare.STEM)
        # compare keys balanced: 15 draws key vessel A, 15 key vessel B
        keys = Counter("A" if pa < pb else "B" for pa, pb in P9.P09ApparentCompare.POOL)
        self.assertEqual((keys["A"], keys["B"]), (15, 15))
        # unrealistic extremes removed (MINOR 8)
        self.assertLessEqual(max(S for S, _, _ in P9.P09CubeVolume.POOL), 54)

    def test_density_max_bank_keys_are_not_degenerate(self):
        """Step-8 delta MINOR 4: the four shipped density items must not all
        key 4 degrees — the 100-degree 'least dense' rows are drawn in."""
        golds = set()
        for q in self.bank["questions"]:
            if _tpl_of(q) != "thm_density_max_temp":
                continue
            golds.update(o["latex"] for o in q["options"] if o["id"] in q["key"]["correct"])
        self.assertEqual(golds, {r"$4^\circ\text{C}$", r"$100^\circ\text{C}$"})

    def test_scope_and_study_pack_values(self):
        """No calorimetry/P10 item, and no worked-example or study-pack value
        repeated (clock drift excludes alpha=20e-6 with a 20 K rise)."""
        for q in self.bank["questions"]:
            stem = q["stemLatex"]
            self.assertNotRegex(stem, r"(?i)\b(melt|boil|latent|steam)\b")
            if _tpl_of(q) == "thm_clock_drift":
                p = _extract_params(SPECS["thm_clock_drift"], stem)
                self.assertFalse(p["p"] == 20 and p["dT"] == 20, q["id"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
