"""Regression checks for the Phase-20 P07 exact-four Surface Tension bank.

Run: python scripts/generators/test_p07_exactfour.py

The 4 legacy templates and 45 new Surface Tension templates each emit
exactly four questions (49 * 4 = 196). The first four legacy draws retain
their shipped IDs and payloads; retired legacy slots are never reused.
Every new answer is re-derived from its own printed stem through the SPEC,
and a second code path re-derives every numeric key here from explicit SI
formulas. That guard catches a slip made in one place; it cannot detect a
wrong law shared by all three, so the source-paper anchors and the reviewer's
physics check remain necessary.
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
LEGACY_P07 = ["sft_bubble_pressure", "sft_droplet_pressure",
              "sft_capillary_rise", "sft_surface_energy"]
RETAINED_LEGACY_SEEDS = {
    "sft_bubble_pressure": [32000, 32100, 32200, 32300],
    "sft_droplet_pressure": [33000, 33100, 33200, 33300],
    "sft_capillary_rise": [34000, 34100, 34202, 34300],
    "sft_surface_energy": [35000, 35100, 35200, 35300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-P07-q001": "1dfd90ef11939c6bb9c0376f3a527de62b9d970a7da14cbfa300b663590c109a",
    "unlim-P07-q002": "cb3b93c025649f75197f4ea72768264e47719b582d04696852b68f47c8a8b9d5",
    "unlim-P07-q003": "eee68dbda051ec1a542f29024f018cab403630f6d2472d056ebe90d03326ea6e",
    "unlim-P07-q004": "4e91aebfc4500523370039f594fec7ca905813ab87f7e46a4cae0277dfd62997",
    "unlim-P07-q011": "db6351029982f71b12e171f91b38846f4f0e82f600d7f1183e2dd46a40e9bd8d",
    "unlim-P07-q012": "5a90ac31198dbd4237c8f7a3a7c96994ae136314c4fc554829d6d3953fb6c9cd",
    "unlim-P07-q013": "a5c4b88029d345318d5fb53cb9b9ed33a84c273d14dbf4f95e226e5edcfcc91a",
    "unlim-P07-q014": "923ef0b04eca997160cf3eb4fbba241c8f2969a02fcd2510cef19583ba914dad",
    "unlim-P07-q021": "005ab427bfb8fcadfadfd65b6d683dec474699e095163974c945d6aa5f3234e3",
    "unlim-P07-q022": "428637468036d1e4e784097bbda2f5f4a9d75d29c6111bd06e435b05f24d96b5",
    "unlim-P07-q023": "4b00a1fc452cb5ce6b2e81339aacd094ca8dbd43503ebed3b0be3b8a76e778da",
    "unlim-P07-q024": "f51acc4e05afefd6739f52008d7c885107a10ec1e2417a963c7bd4697457272d",
    "unlim-P07-q031": "9a4ee091d48fb676b0116349f158895a2a9cb8d5f1d94e4511ce125db8e325c6",
    "unlim-P07-q032": "ce26f223ae868488da94231648f368a8c541e046fca44535aa88729c1f9e24ae",
    "unlim-P07-q033": "8ac4eb2ef56d7ea25c8cece5e3126a4e982c52c3a5c79c98573632d71b13a263",
    "unlim-P07-q034": "a1e9e0f9ee85299ef7d50ee5dbb496fe4a54f4b0165615a99e30d8f0ba2759bc",
}
REMOVED_LEGACY_IDS = {
    f"unlim-P07-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")
# LaTeX commands whose leading backslash must be doubled in source, i.e. the
# template must print ONE runtime backslash per command, never a raw tab/newline
# produced by a collapsed escape (`\t` = tab, `\c` = non-escape).
LATEX_COMMANDS = ("\\dfrac", "\\frac", "\\left", "\\right", "\\sqrt", "\\text",
                  "\\times", "\\cdot", "\\theta", "\\alpha", "\\beta",
                  "\\tan", "\\Delta", "\\circ", "\\mu", "\\eta", "\\vec",
                  "\\ln", "\\rho", "\\sigma", "\\nu", "\\varepsilon", "\\pi")


# q181-q184 and q189-q192 held two P08-scope templates removed after Step-8 Round 1.
RETIRED_SLOTS = {181, 182, 183, 184, 189, 190, 191, 192}


def _read(pat: str, stem: str):
    """One printed number of the stem, integer / decimal / \\frac, exactly."""
    m = re.search(pat + r"(\\frac\{(\d+)\}\{(\d+)\}|[\d.]+)", stem)
    return sp.Rational(int(m.group(2)), int(m.group(3))) if m.group(2) else sp.Rational(m.group(1).rstrip("."))


def _cosine(stem: str):
    """Cosine of the contact angle printed in degrees."""
    return sp.cos(_read(r"(?:angle of contact|contact angle)(?: is)?(?: close to)? \$", stem) * sp.pi / 180)


# Closed forms in SI units; v(prefix) reads the number printed after a prefix.
_N, _T, _G = r"\$n=", r"\$T=", r"\$g="
_R, _H, _RHO = r"\$r=", r"\$h=", r"\\rho="
_CM, _MM = sp.Rational(1, 100), sp.Rational(1, 1000)
_DEG = sp.pi / 180
FORMULAS = {
    "sft_coalesce_energy_ratio": lambda v, s: sp.cbrt(v(_N)) ** (-1 if "ratio (final" in s else 1),
    "sft_split_energy_gain": lambda v, s: 4 * (v(r"\$R=") * _MM)**2 * v(_T) * (sp.cbrt(v(_N)) - 1) * 10**6,
    "sft_split_work_symbolic": lambda v, s: (1 if "diameter" in s else 4) * (sp.cbrt(v(_N)) - 1),
    "sft_split_work_two_ways": lambda v, s: v(r"W_1=") * (sp.cbrt(v(r"n_2=")) - 1) / (sp.cbrt(v(r"n_1=")) - 1),
    "sft_coalesce_released_numeric": lambda v, s: 4 * (v(_R) * _MM)**2 * v(_T) * (v(_N) - sp.cbrt(v(_N))**2) * 10**6,
    "sft_coalesce_released_symbolic": lambda v, s: 4 * (v(_N) - sp.cbrt(v(_N))**2),
    "sft_bubble_expansion_work": lambda v, s: (2 if "diameter" in s else 8) * v(_T)
    * ((v(r" to \$") * _CM)**2 - (v(r" from \$") * _CM)**2) * 10**6,
    "sft_bubble_new_radius": lambda v, s: sp.sqrt((v(r"r_1=") * _CM)**2 + v(r"W=") / (8 * v(_T) * 10**6)) / _CM,
    "sft_submerged_bubble_pressure": lambda v, s: v(_RHO) * v(_G) * v(_H) * _CM + 2 * v(_T) / (v(_R) * _MM),
    "sft_submerged_bubble_tension": lambda v, s: (v(r"bubble is \$") - v(_RHO) * v(_G) * v(_H) * _CM) * v(_R) * _MM / 2 / _MM,
    "sft_common_surface_radius": lambda v, s: 1 / (1 / v(r"a=") - 1 / v(r"b=")),
    "sft_excess_pressure_volume_ratio": lambda v, s: v(r"k=") ** -3,
    "sft_absolute_pressure_volume_ratio": lambda v, s: ((v(r"P_2=") - 1) / (v(r"P_1=") - 1))**3,
    "sft_vacuum_bubbles_merge": lambda v, s: sp.sqrt(v(r"r_1=")**2 + v(r"r_2=")**2),
    "sft_concentric_bubble_radius": lambda v, s: 1 / (1 / v(r"a=") + 1 / v(r"b=")),
    "sft_column_balances_bubble": lambda v, s: 2 * 4 * v(_T) / (v(_RHO) * v(_G) * v(_H) * _MM) / _MM,
    "sft_drop_tension_from_excess": lambda v, s: v(r"Delta P=") * v(_R) * _MM / 2 / _MM,
    "sft_half_immersed_drop": lambda v, s: sp.sqrt(3 * v(_T) / ((2 * v(r"\$d=") - v(_RHO)) * v(_G))) / _MM,
    "sft_coalesce_energy_per_volume": lambda v, s: 3 * v(_T) * (1 / (v(_R) * _MM) - 1 / (v(r"\$R=") * _MM)),
    "sft_capillary_percent_change": lambda v, s: sum(
        w * (1 if d == "increases" else -1) * int(n)
        for w, (d, n) in zip((1, -1, -1), re.findall(r"(increases|decreases) by \$(\d)", s))),
    "sft_capillary_liquid_b": lambda v, s: v(r"h_A=") * v(r"tension \$") / v(r"density \$"),
    "sft_capillary_inclined": lambda v, s: 2 * v(_T) * _cosine(s) / (v(r"density \$") * v(_G) * v(_R) * _MM) / _CM / v(r"cos\\alpha="),
    "sft_tension_from_capillary": lambda v, s: v(_H) * _CM * v(_RHO) * v(_G) * v(_R) * _MM / 2 / _cosine(s) / _MM,
    "sft_capillary_tangent_angle": lambda v, s: 2 * v(_T) * sp.cos(v(r"varphi=") / 2 * _DEG) / (v(r"density \$") * v(_G) * v(_R) * _MM) / _CM,
    "sft_depression_rise_radius_ratio": lambda v, s: v(r"\$a=") / v(r"\$b=")
    * -sp.cos(v(r"theta_P=") * _DEG) / sp.cos(v(r"theta_Q=") * _DEG),
    "sft_capillary_mass_scaling": lambda v, s: v(r"M=") * v(r"with \$k="),
    "sft_utube_level_difference": lambda v, s: 4 * v(_T) * _cosine(s) / (v(r"density \$") * v(_G)) * (1 / (v(r"d_1=") * _MM) - 1 / (v(r"d_2=") * _MM)) / _MM,
    "sft_short_tube_meniscus": lambda v, s: v(_R) * v(_H) / v(r"ell="),
    "sft_film_slider_force": lambda v, s: 2 * v(_T) * v(r"L=") * _CM / _MM,
    "sft_ring_pull_force": lambda v, s: 4 * v(_R) * _CM * v(_T) / _MM,
    "sft_floating_needle": lambda v, s: 2 * v(_T) * v(r"L=") * _CM / v(_G) * 10**6,
    "sft_film_area_work": lambda v, s: 2 * v(_T) * (lambda a, b, c, d: c * d - a * b)(
        *(int(x) * _CM for x in re.findall(r"(\d+)\\,\\text\{cm\}", s))) * 10**6,
    "sft_plates_film_force": lambda v, s: 2 * v(r"A=") * _CM**2 * v(_T) * _cosine(s) / (v(r"\$d=") * _MM),
    "sft_capillary_in_lift": lambda v, s: v(_H) * v(_G) / (v(_G) + (1 if "upward" in s else -1) * v(r"a=")),
    "sft_capillary_height_radius": lambda v, s: v(r"h_1=") * v(r"r_1=") / v(r"\$[hr]_2="),
    "sft_dropper_mass": lambda v, s: 2 * v(_R) * _MM * v(_T) / v(_G) * 10**6,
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


class P07ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-P07.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-P07.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("P07", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("P07"), set(LEGACY_P07))
        entries = unit_classes("P07")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_P07)
        self.assertEqual(len(entries), 49)
        self.assertEqual(len({tpl for _, tpl in entries}), 49)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 49)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-P07-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-P07-q{i:03d}" for i in range(41, 229) if i not in RETIRED_SLOTS]
        self.assertEqual(ids, expected_ids)
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]],
                         list(range(1, 197)))
        self.assertFalse(set(ids) & REMOVED_LEGACY_IDS)
        self.assertEqual(self.bank["questionCount"], 196)
        self.assertEqual(self.bank["maxTwelfths"], 2352)
        self.assertEqual(set(self.sols), set(ids))

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        by_id = {q["id"]: q for q in self.bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": self.sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_P07:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("P07")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "P07 new questions are Cat-I only")
            self.assertIn(tpl, SPECS, tpl)
            self.assertEqual(_derive(q, tpl), q["key"]["correct"], q["id"])

    def test_numeric_keys_match_explicit_formulas(self):
        """Second code path: expected values come from the closed forms written
        out in FORMULAS on the printed numbers (SI units). It catches an algebra
        slip in the emitter or the SPEC, not a wrong law shared by all three."""
        seen = set()
        for q in self.bank["questions"][16:]:
            tpl, stem = _tpl_of(q), q["stemLatex"]
            if tpl not in FORMULAS:
                self.assertTrue(SPECS[tpl].get("text"), f"{tpl}: numeric template without a guard")
                continue
            seen.add(tpl)
            expected = FORMULAS[tpl](lambda pat: _read(pat, stem), stem)
            keyed = [o for o in q["options"] if o["id"] in q["key"]["correct"]]
            self.assertEqual(len(keyed), 1, q["id"])
            self.assertEqual(sp.simplify(_parse_value(keyed[0]["latex"]) - expected), 0,
                             f"{q['id']}: key {keyed[0]['latex']} != {expected}")
        self.assertEqual(seen, set(FORMULAS))

    def test_source_paper_anchors(self):
        """The SPEC computes reproduce hand-checked results of the cited papers."""
        I, F = sp.Integer, sp.Rational
        g = I(10)
        cases = [
            ("sft_coalesce_energy_ratio", {"n": I(8), "fi": 1}, F(1, 2)),                 # JELET 2024 q069
            ("sft_split_work_symbolic", {"n": I(27), "dia": 0}, I(8)),                    # JEE 2024
            ("sft_split_work_two_ways", {"n1": I(27), "W1": I(10), "n2": I(64)}, I(15)),  # JEE 2025
            ("sft_coalesce_released_symbolic", {"n": I(8)}, I(16)),                       # JEE 2026
            ("sft_common_surface_radius", {"a": I(2), "b": I(4)}, I(4)),                  # JEE 2025
            ("sft_concentric_bubble_radius", {"a": I(3), "b": I(6)}, I(2)),               # JEE 2022
            ("sft_excess_pressure_volume_ratio", {"k": F(1, 2)}, I(8)),                   # JEE 2025
            ("sft_absolute_pressure_volume_ratio",
             {"p1": F(101, 100), "p2": F(102, 100), "p0": I(1)}, I(8)),                   # JEE 2020
            ("sft_submerged_bubble_pressure",
             {"r": I(1), "h": I(20), "rho": I(1000), "T": F(95, 1000), "g": g}, I(2190)),  # JEE 2025
            ("sft_submerged_bubble_tension",
             {"r": I(1), "h": I(20), "rho": I(1000), "dP": I(2100), "g": g}, I(50)),      # JEE 2025
            ("sft_column_balances_bubble",
             {"h": F(4, 10), "rho": I(8000), "T": F(28, 100), "g": g}, I(70)),            # JEE 2024
            ("sft_drop_tension_from_excess", {"r": I(2), "dP": I(500)}, I(500)),          # JEE 2022
            ("sft_capillary_percent_change", {"t": I(-1), "r": I(-1), "d": I(-1)}, I(1)),  # JEE 2026
            ("sft_capillary_liquid_b", {"h": I(5), "p": I(2), "q": I(2)}, I(5)),          # JEE 2023
            ("sft_capillary_mass_scaling", {"M": I(1), "k": I(2)}, I(2)),                 # JEE 2019
            ("sft_capillary_height_radius", {"h": I(6), "r": I(2), "x": I(1)}, I(12)),    # P07-EX02
            ("sft_utube_level_difference",
             {"d1": I(5), "d2": I(8), "T": F(73, 1000), "rho": I(1000), "th": I(0), "g": g}, F(219, 100)),            # JEE 2021
        ]
        for tpl, params, expected in cases:
            self.assertEqual(sp.simplify(SPECS[tpl]["compute"](params) - expected), 0, tpl)

    def test_every_option_parses_exactly_and_is_unique(self):
        """No decimal-leaking options and no duplicated distractors."""
        for q in self.bank["questions"]:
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
        for cls, tpl in unit_classes("P07")[4:]:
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
        for cls, tpl in unit_classes("P07")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (37, 8))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # each edit removes one fact that the SPEC must read from the stem
        rejected("sft_half_immersed_drop",
                 re.sub(r"\$d=\d+", "$d", first["sft_half_immersed_drop"], count=1))
        rejected("sft_bubble_new_radius",
                 re.sub(r"\$W=\d+", "$W=", first["sft_bubble_new_radius"], count=1))
        rejected("sft_vacuum_bubbles_merge",
                 first["sft_vacuum_bubbles_merge"].replace("vacuum", "air"))
        rejected("sft_statement_pair",
                 first["sft_statement_pair"].replace("Statement II:", ""))


    def test_specs_read_the_facts_that_select_the_law(self):
        """Step-8 Round 1 finding: changing a printed fact must break the key
        of EVERY shipped item of the template (rejected stem or other value)."""
        soap = ("soap bubble", "liquid drop")
        angle0 = ("$0^\\circ$", "$60^\\circ$")
        density = ("density $1000", "density $500")
        edits = [
            ("sft_bubble_expansion_work", *soap), ("sft_bubble_new_radius", *soap),
            ("sft_common_surface_radius", "Two bubbles blown from one soap solution", "Two liquid drops"),
            ("sft_excess_pressure_volume_ratio", *soap), ("sft_absolute_pressure_volume_ratio", *soap),
            ("sft_vacuum_bubbles_merge", *soap), ("sft_concentric_bubble_radius", *soap),
            ("sft_column_balances_bubble", *soap), ("sft_column_balances_bubble", "diameter", "radius"),
            ("sft_submerged_bubble_pressure", "air bubble", "soap bubble"),
            ("sft_submerged_bubble_tension", "air bubble", "soap bubble"),
            ("sft_drop_tension_from_excess", "liquid drop", "soap bubble"),
            ("sft_half_immersed_drop", "half immersed", "fully immersed"),
            ("sft_utube_level_difference", "diameters", "radii"),
            ("sft_utube_level_difference", *angle0), ("sft_utube_level_difference", *density),
            ("sft_capillary_inclined", *angle0), ("sft_capillary_inclined", *density),
            ("sft_capillary_tangent_angle", *density),
            ("sft_tension_from_capillary", *angle0), ("sft_plates_film_force", *angle0),
            ("sft_ring_pull_force", *angle0),
            ("sft_short_tube_meniscus", "zero angle", "an acute angle"),
            ("sft_film_slider_force", "soap film", "liquid surface"),
            ("sft_film_area_work", "soap film", "liquid surface"),
            ("sft_capillary_height_radius", "$h_1=", "$h_1=1"),
        ]
        for tpl, old, new in edits:
            for q in self.bank["questions"]:
                if _tpl_of(q) != tpl:
                    continue
                stem = q["stemLatex"].replace(old, new)
                self.assertNotEqual(stem, q["stemLatex"], f"{q['id']}: {old!r} not printed")
                if _extract_params(SPECS[tpl], stem) is None:
                    continue
                self.assertNotEqual(_derive(dict(q, stemLatex=stem), tpl), q["key"]["correct"],
                                    f"{q['id']} still verifies with {old!r} -> {new!r}")

    def test_scope_and_cited_family(self):
        """No P08 flow item, a P07 quantity in every dimension item, and the
        cited height family (JELET 2026 Q70) among the shipped draws."""
        stems = {}
        for q in self.bank["questions"]:
            stems.setdefault(_tpl_of(q), []).append(q["stemLatex"])
            self.assertNotRegex(q["stemLatex"], r"(?i)terminal velocity|viscous|streamline|Stokes")
        self.assertTrue(any("height of a liquid column" in x for x in stems["sft_proportionality"]))
        for x in stems["sft_same_dimensions"]:
            self.assertRegex(x, r"surface|excess pressure|angle of contact")
        self.assertEqual({"climbs to (in cm)" in x for x in stems["sft_capillary_height_radius"]}, {True, False})


if __name__ == "__main__":
    unittest.main(verbosity=2)
