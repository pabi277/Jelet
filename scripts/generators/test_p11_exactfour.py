"""Regression checks for the Phase-20 P11 exact-four Thermodynamics bank.

Run: python scripts/generators/test_p11_exactfour.py

The 4 legacy templates and 24 new Thermodynamics templates each emit exactly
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
from generators.verify_bank import (SPECS, _extract_params, _norm_txt, _parse_value,
                                    _p11_adiabat_judge, _p11_first_law_statement_judge,
                                    _p11_free_expansion_judge, _p11_heating_curve_judge,
                                    _p11_second_law_judge)

ROOT = Path(__file__).resolve().parents[2]
LEGACY_P11 = ["thermo_heat", "thermo_internal", "thermo_work_isobaric", "thermo_mayer"]
RETAINED_LEGACY_SEEDS = {
    "thermo_heat": [34000, 34100, 34202, 34300],
    "thermo_internal": [35000, 35101, 35200, 35300],
    "thermo_work_isobaric": [36000, 36101, 36200, 36300],
    "thermo_mayer": [37000, 37100, 37200, 37300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-P11-q001": "19baf8271e2854adf9a62ecf8cbf903ec2257fd6fb004baf3a5e23bd83e0089c",
    "unlim-P11-q002": "51d9f5b548056f6ca24395971a977e11e600366e9e9e1e6e0ed9e886a5fa150a",
    "unlim-P11-q003": "f4ce70948faa2fdf16fbe1f1aa81c47b4bcf84ebb4211a71601da4408f857c70",
    "unlim-P11-q004": "db7a28cfa06dc92651fc26cb78daa0377d657976f2ebd486de9c9e5c3f0e03e4",
    "unlim-P11-q011": "55b7c88a6cd6b71886ebf93e4230774cde0a28eb04b683a9064468980256eb8d",
    "unlim-P11-q012": "1b8f570465d8c5622706416540603118b95e8d2cc4ea234d98ab3e45232ed895",
    "unlim-P11-q013": "9d31d9f95102a7e9526b40d26949b51d5cae9fc84b1b5f6e91cdde0b88181316",
    "unlim-P11-q014": "af7205f20c36059e327e0e6e7200b62ae4a57e6767f046a63823ea4d2229e959",
    "unlim-P11-q021": "3390163c12625df71a0154d6700bfa5b061556d74bef4ab4f87bd76506712222",
    "unlim-P11-q022": "02283a870bc6462135216f9db4f9e7e31b5b7487dc79a522b0f0f092c151a803",
    "unlim-P11-q023": "afc0c9fd683f035dd93a7acf07993339caa908f24c45aa50427e42aceb2cd754",
    "unlim-P11-q024": "c508930c753f21ec18948979b3a83d32c9e1d921e1c1623acc74751a7993c210",
    "unlim-P11-q031": "0401e44cc4d6f248ab34b4ac4a1e8e103735e3f6b8164f4d971ad1456e744ec1",
    "unlim-P11-q032": "396bb89caa05057750dfff1deaf428675d002c4170ce4a7cb5278186dba4c0ba",
    "unlim-P11-q033": "03f1e7c8ba34360fe56e4968a797c92f6a13a4159aa7b5adc4180b0cebabd93c",
    "unlim-P11-q034": "7f2b367091180b0d5ecaab7a9c51969547de272f56de93263a93e0554e6032ac",
}
REMOVED_LEGACY_IDS = {
    f"unlim-P11-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")
# LaTeX commands whose leading backslash must be doubled in source, i.e. the
# template must print ONE runtime backslash per command, never a raw tab/newline
# produced by a collapsed escape (`\t` = tab, `\c` = non-escape).
LATEX_COMMANDS = ("\\dfrac", "\\frac", "\\left", "\\right", "\\sqrt", "\\text",
                  "\\times", "\\cdot", "\\theta", "\\alpha", "\\beta", "\\lambda",
                  "\\mathrm", "\\tan", "\\Delta", "\\circ", "\\mu", "\\eta", "\\vec",
                  "\\ln", "\\rho", "\\sigma", "\\nu", "\\gamma", "\\varepsilon", "\\pi")

TEXT_TEMPLATES = {"tx_first_law_statement", "tx_adiabat_steepness", "tx_heating_curve",
                  "tx_second_law", "tx_free_expansion"}


def _read(lead: str, stem: str, back: bool = False):
    """The printed number that follows `lead` (or, with back, the last one before
    it): integer, decimal or \\dfrac{a}{b}, exactly. `^` means the start."""
    if back:
        toks = [t for t in re.findall(r"[\d.]+", stem[:stem.index(lead)]) if any(c.isdigit() for c in t)]
        return sp.Rational(toks[-1])
    pat = r"^\$" if lead == "^" else re.escape(lead)
    m = re.search(pat + r"(?:\\dfrac\{(\d+)\}\{(\d+)\}|(\d+(?:\.\d+)?))", stem)
    assert m, f"no number after {lead!r} in {stem}"
    return sp.Rational(int(m.group(1)), int(m.group(2))) if m.group(1) else sp.Rational(m.group(3))


def _vrms(s):
    base = _read("ideal gas is $", s)
    if "pressure is made" in s:
        return base
    if "made $4$" in s:
        return 2 * base
    if "made $9$" in s:
        return 3 * base
    if r"\dfrac{1}{4}" in s:
        return base / 2
    if r"\dfrac{1}{9}" in s:
        return base / 3
    raise AssertionError(f"vrms change phrase not recognised: {s}")


def _mix_temp(s):
    ta, tb, tc = _read("Liquid A is at $", s), _read("liquid B at $", s), _read("liquid C at $", s)
    tab, tbc = _read("settle at $", s), _read("B and C mixed together settle at $", s)
    sa = (tb - tab) / (tab - ta)
    sc = (tbc - tb) / (tc - tbc)
    return (sa * ta + sc * tc) / (sa + sc)


def _fln(s):
    if "system does $" in s:
        return _read(r"$\Delta U = ", s) + _read("does $", s)
    if "internal energy changes by" in s:
        return _read("absorbs $", s) - _read(r"$\Delta U = ", s)
    return _read("absorbs $", s) - _read("does $", s)


def _gff(s):
    fmap = {"monoatomic": 3, "rigid diatomic": 5, "polyatomic": 6}
    if "degrees of freedom per molecule" in s:
        f = int(_read("has $", s))
    else:
        f = next(v for k, v in fmap.items() if k in s)
    return 1 + sp.Rational(2, f)


def _iso_work(s):
    lnval = sp.Rational(re.search(r"\\ln \d+ = ([\d.]+)", s).group(1))
    x = _read("^", s) * sp.Rational(8314, 1000) * _read("gas at $", s) * lnval
    return sp.Integer(int(x + sp.Rational(1, 2)))   # key is rounded to the nearest joule


def _fridge(s):
    th, tc = _read("between $", s), _read("and $", s)
    if r"\,\text{K}$" in s:
        return tc / (th - tc)
    return (tc + 273) / (th - tc)


def _iso_split(s):
    return sp.Rational(re.search(r"(?:absorbs|does) \$([\d.]+)", s).group(1))


R_GAS = sp.Rational(8314, 1000)
# Closed forms on the printed numbers, written out without looking at the
# emitter: v(lead) is the number printed after `lead`.
FORMULAS = {
    "tx_first_law_path": lambda v, s: v("it absorbs $") - (v("absorbing $") - v("doing $")),
    "tx_isobaric_work_fraction": lambda v, s: (1 / v(r"$\gamma = ") if r"\Delta U" in s
                                               else 1 - 1 / v(r"$\gamma = ")),
    "tx_mixture_gamma": lambda v, s: _mixture_gamma(v, s),
    "tx_vrms_scaling": lambda v, s: _vrms(s),
    "tx_adiabatic_gamma": lambda v, s: 1 + sp.log(v("temperature ends at $") / v("gas at $"))
                                      / sp.log(1 / v("volume becomes $")),
    "tx_mixing_temperature": lambda v, s: _mix_temp(s),
    "tx_phase_mixing": lambda v, s: (640 * v("^") - 80 * v("mixed with $")) / (v("^") + v("mixed with $")),
    "tx_first_law_numeric": lambda v, s: _fln(s),
    "tx_gamma_from_f": lambda v, s: _gff(s),
    "tx_isothermal_work": lambda v, s: _iso_work(s),
    "tx_isochoric_heat": lambda v, s: v("^") * (v("($f = ") / 2 * R_GAS) * v(r"$\Delta T = "),
    "tx_adiabatic_work": lambda v, s: v("^") * (v("with $f = ") / 2 * R_GAS)
                                     * (v("falling from $") - v("to $")),
    "tx_carnot_efficiency": lambda v, s: 1 - (v("sink at $") + 273) / (v("source at $") + 273),
    "tx_carnot_work": lambda v, s: (1 - (v("and $") + 273) / (v("between $") + 273)) * v("absorbs $"),
    "tx_refrigerator_cop": lambda v, s: _fridge(s),
    "tx_cyclic_area": lambda v, s: (v("to $") - v("rises from $"))
                                   * (v(r"\text{m}^3$ to $") - v("volume from $")) * 100000,
    "tx_adiabatic_temperature": lambda v, s: v(") at $") * (1 / v("volume is $")) ** (v(r"$\gamma = ") - 1),
    "tx_bulk_modulus": lambda v, s: v(r"$\gamma = ") * v("pressure of $"),
    "tx_isothermal_split": lambda v, s: _iso_split(s),
}


def _mixture_gamma(v, s):
    n1, n2 = v("mixture of $"), v("and $")
    cv = (n1 * sp.Rational(3, 2) + n2 * sp.Rational(5, 2)) / (n1 + n2)
    return (cv + 1) / cv


def _tpl_of(q: dict) -> str:
    return q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]


def _text_shape(latex: str) -> str:
    """Coarse visual shape of a text-template option (Step-8 delta-2):
    percent, fraction, integer, decimal or free text."""
    if "%" in latex:
        return "pct"
    body = latex.strip().strip("$")
    if "/" in body:
        return "frac"
    if re.fullmatch(r"-?\d+", body):
        return "int"
    if re.fullmatch(r"-?\d+\.\d+", body):
        return "dec"
    return "text"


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


class P11ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-P11.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-P11.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("P11", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("P11"), set(LEGACY_P11))
        entries = unit_classes("P11")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_P11)
        self.assertEqual(len(entries), 28)
        self.assertEqual(len({tpl for _, tpl in entries}), 28)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 28)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-P11-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-P11-q{i:03d}" for i in range(41, 137)]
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
        for tpl in LEGACY_P11:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("P11")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "P11 new questions are Cat-I only")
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
        self.assertEqual({tpl for _, tpl in unit_classes("P11")[4:]} - seen, TEXT_TEMPLATES)

    def test_source_paper_anchors(self):
        """The SPEC computes reproduce hand-checked results: JELET official
        rows re-derived from _data/papers (2025-q057 path work 24 J,
        2022-q066 mixture gamma 3/2, 2022-q055 monoatomic W/Q 2/5,
        2023-q047 rms unchanged at constant T, 2025-q061 mixing 140/11),
        pool rows, and textbook values. Anchors may use official numbers;
        the shipped pools may not (see test_no_official_pyq_rows_or_stems)."""
        F = sp.Rational
        cases = [
            ("tx_first_law_path", {"q1": 200, "w1": 80, "q2": 144}, 24),          # JELET 2025 q057 (key D)
            ("tx_isobaric_work_fraction", {"gamma": r"\dfrac{5}{3}", "code": 0}, F(2, 5)),   # JELET 2022 q055 (key D)
            ("tx_isobaric_work_fraction", {"gamma": r"\dfrac{7}{5}", "code": 1}, F(5, 7)),   # diatomic twin, ΔU/Q
            ("tx_mixture_gamma", {"n1": 1, "n2": 1}, F(3, 2)),                    # JELET 2022 q066 (option A)
            ("tx_vrms_scaling", {"v": 200, "press": 1, "m4": 0, "m9": 0, "r4": 0, "r9": 0}, 200),  # JELET 2023 q047 (key B)
            ("tx_vrms_scaling", {"v": 200, "press": 0, "m4": 1, "m9": 0, "r4": 0, "r9": 0}, 400),
            ("tx_vrms_scaling", {"v": 300, "press": 0, "m4": 0, "m9": 0, "r4": 1, "r9": 0}, 150),
            ("tx_adiabatic_gamma", {"t1": 300, "t2": 1200, "vf": r"\dfrac{1}{8}"}, F(5, 3)),
            ("tx_adiabatic_gamma", {"t1": 1200, "t2": 300, "vf": "8"}, F(5, 3)),
            ("tx_mixing_temperature", {"ta": 10, "tb": 15, "tc": 20, "tab": 13, "tbc": 16}, F(140, 11)),  # JELET 2025 q061 (key A)
            # Hand-derived calorie balances (Step-8 round-1 BLOCKER: forgetting
            # condensate cooling 100->T shared by generator/SPEC/test hid the
            # wrong law; anchors now come from the arithmetic itself):
            # (1,4): 540 + (100-T) = 4*(80+T)  ->  320 = 5T  ->  T = 64
            ("tx_phase_mixing", {"ms": 1, "mi": 4}, 64),
            # (2,9): 2*540 + 2*(100-T) = 9*(80+T)  ->  560 = 11T  ->  T = 560/11
            ("tx_phase_mixing", {"ms": 2, "mi": 9}, F(560, 11)),
            ("tx_first_law_numeric", {"q": 250, "w": 90, "du": 0, "k1": 0, "k2": 0}, 160),
            ("tx_first_law_numeric", {"q": 300, "w": 0, "du": 190, "k1": 1, "k2": 0}, 110),
            ("tx_first_law_numeric", {"q": 0, "w": 140, "du": 230, "k1": 1, "k2": 1}, 370),
            ("tx_gamma_from_f", {"fshape": "3"}, F(5, 3)),
            ("tx_gamma_from_f", {"fshape": "monoatomic"}, F(5, 3)),
            ("tx_gamma_from_f", {"fshape": "rigid diatomic"}, F(7, 5)),
            ("tx_gamma_from_f", {"fshape": "polyatomic"}, F(4, 3)),
            ("tx_isothermal_work", {"n": 1, "T": 300, "lnv": 2, "lnval": "0.693"}, None),  # filled below (exact fraction)
            ("tx_isochoric_heat", {"n": 2, "f": 3, "dt": 50}, F(12471, 10)),
            ("tx_adiabatic_work", {"n": 1, "f": 3, "t1": 500, "t2": 300}, F(12471, 5)),
            ("tx_carnot_efficiency", {"th": 127, "tc": 27}, F(1, 4)),
            ("tx_carnot_work", {"th": 127, "tc": 27, "qh": 600}, 150),
            ("tx_refrigerator_cop", {"th": 127, "tc": 27, "mode1": 0}, 3),
            ("tx_refrigerator_cop", {"th": 400, "tc": 300, "mode1": 1}, 3),
            ("tx_cyclic_area", {"p1": 1, "p2": 2, "v1": 1, "v2": 4}, 300000),
            ("tx_adiabatic_temperature", {"t1": 300, "gamma": r"\dfrac{5}{3}", "vf": r"\dfrac{1}{8}"}, 1200),
            ("tx_adiabatic_temperature", {"t1": 1200, "gamma": r"\dfrac{5}{3}", "vf": "8"}, 300),
            ("tx_adiabatic_temperature", {"t1": 350, "gamma": r"\dfrac{4}{3}", "vf": r"\dfrac{1}{27}"}, 1050),
            ("tx_bulk_modulus", {"gamma": r"\dfrac{7}{5}", "pbar": 3}, F(21, 5)),
            ("tx_isothermal_split", {"qa": 450, "qw": 0}, 450),
            ("tx_isothermal_split", {"qa": 0, "qw": 320}, 320),
        ]
        cases = [(t, {k: x if isinstance(x, str) else sp.sympify(x) for k, x in p.items()}, e)
                 for t, p, e in cases if e is not None]
        for tpl, params, expected in cases:
            self.assertEqual(sp.simplify(SPECS[tpl]["compute"](params) - expected), 0, tpl)
        # isothermal work with the printed constants: 1 * 8.314 * 300 * 0.693
        # = 1728.4806, keyed rounded to the nearest joule
        iso = SPECS["tx_isothermal_work"]["compute"](
            {"n": sp.Integer(1), "T": sp.Integer(300), "lnv": sp.Integer(2), "lnarg": sp.Integer(2), "lnval": F(693, 1000)})
        self.assertEqual(sp.simplify(iso - 1728), 0)
        # text judges on JELET-shaped asks (2024-q053, 2024-q070)
        self.assertEqual(_p11_first_law_statement_judge(
            {"ask": "Which quantity does the first law of thermodynamics state is conserved in every process?"}, []),
            r"\text{energy}")                                       # JELET 2024 q053 (key D)
        self.assertEqual(_p11_adiabat_judge(
            {"ask": "On a P–V diagram, adiabats for helium and for nitrogen pass through a common point. The steeper adiabat is the one for"}, []),
            r"\text{helium}")                                       # JELET 2024 q070 (key A: He)
        self.assertEqual(_p11_heating_curve_judge(
            {"ask": "On a temperature versus heat-supplied graph, the slope of a sloping segment in a single phase is governed by"}, []),
            r"\text{the reciprocal of the heat capacity}")          # JELET 2025 q062 family
        self.assertEqual(_p11_second_law_judge(
            {"ask": "Which of the following is the Kelvin–Planck statement of the second law?"}, []),
            r"\text{no cyclic engine can convert heat entirely into work}")
        self.assertEqual(_p11_free_expansion_judge(
            {"ask": "For the free expansion of an ideal gas, the relation PV^γ = const"}, []),
            r"\text{does not apply, as the process is irreversible}")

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
        """200/200 seeds must generate and SPEC-derive for every new template
        (Step-8 MAJOR 2 in P10: tolerant counts hid templates that threw on
        15-38% of seeds)."""
        for cls, tpl in unit_classes("P11")[4:]:
            failures, stems = [], set()
            for seed in range(98000, 98200):
                try:
                    q = cls().generate(SeededRNG(seed))
                except AssertionError as e:
                    failures.append((seed, str(e)))
                    continue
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
            self.assertEqual(failures, [], f"{tpl}: {len(failures)}/200 seeds failed, first: {failures[:3]}")
            self.assertGreaterEqual(len(stems), 4, tpl)

    def test_every_pool_row_is_reachable(self):
        """Every pool row of every table-driven new template must generate a
        SPEC-derivable item for some shuffle seed."""
        import generators.units.P11 as P11
        for cls, tpl in unit_classes("P11")[4:]:
            pool = getattr(cls, "POOL", ()) or ()
            if not pool:
                continue
            for row in pool:
                gen = cls()
                gen.POOL = [row]
                ok = False
                for seed in range(60):
                    try:
                        q = gen.generate(SeededRNG(seed))
                    except AssertionError:
                        continue
                    self.assertEqual(_derive(dict(q, stemLatex=q["stem"]), tpl),
                                     q["correct_letters"], f"{tpl} row={row} seed={seed}")
                    ok = True
                    break
                self.assertTrue(ok, f"{tpl}: unreachable pool row {row}")

    def test_no_key_by_shape_leak(self):
        """The keyed option must not be the only integer (or only fraction)
        among the options (Step-8 delta MINORs in P10: fraction key between
        three integers; integer key 1 between three fractions — the text
        branch covers TEXT templates too)."""
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            if tpl in TEXT_TEMPLATES:
                shapes = [_text_shape(o["latex"]) for o in q["options"]]
                key_shapes = [s for s, o in zip(shapes, q["options"])
                              if o["id"] in q["key"]["correct"]]
                self.assertEqual(len(key_shapes), 1, q["id"])
                self.assertGreaterEqual(shapes.count(key_shapes[0]), 2,
                                        f"{q['id']} ({tpl}): key text-shape unique")
                continue
            vals = [_parse_value(o["latex"]) for o in q["options"]]
            keys = [v for v, o in zip(vals, q["options"]) if o["id"] in q["key"]["correct"]]
            self.assertEqual(len(keys), 1, q["id"])
            same_shape = sum(1 for v in vals if bool(v.is_Integer) == bool(keys[0].is_Integer))
            self.assertGreaterEqual(same_shape, 2, f"{q['id']} ({tpl}): key shape unique")

    def test_no_unreadable_distractors(self):
        """No shipped distractor may be degenerate at the key's scale
        (Step-8 delta-2 MAJOR in P10: exact stacked fractions with huge
        denominators and magnitudes orders of magnitude away from the key;
        _p11_options prunes such candidates scale-relatively, candidates
        only, never the key)."""
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            if tpl in TEXT_TEMPLATES:
                continue
            vals = [_parse_value(o["latex"]) for o in q["options"]]
            keys = [v for v, o in zip(vals, q["options"]) if o["id"] in q["key"]["correct"]]
            self.assertEqual(len(keys), 1, q["id"])
            gold = keys[0]
            for v, o in zip(vals, q["options"]):
                if o["id"] in q["key"]["correct"]:
                    continue
                self.assertLessEqual(v.q, max(10**4, 100 * gold.q),
                                     f"{q['id']} ({tpl}): denominator {v} in {o['latex']}")
                if gold > 0:
                    self.assertTrue(gold / 1000 <= v <= 1000 * gold,
                                    f"{q['id']} ({tpl}): magnitude {v} vs key {gold}")

    def test_solution_text_has_no_placeholder_or_python_leaks(self):
        leak = re.compile(r"(?<![\^_])\{([a-z])\}")
        # unit symbols inside \\text{...} and plain numerators / denominators; any
        # other single letter in braces would be an f-string leak. ("f" is the
        # degrees-of-freedom symbol in \tfrac{f}{2}R.)
        allowed = {"d", "f", "g", "h", "m", "r", "s"}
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
        for cls, tpl in unit_classes("P11")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                if "JELET" in doc:
                    self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (10, 14))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # each edit removes one fact that the SPEC must read from the stem
        rejected("tx_first_law_path", first["tx_first_law_path"].replace("Along path 2 it absorbs", "Along path 3 it absorbs"))
        rejected("tx_isobaric_work_fraction", first["tx_isobaric_work_fraction"].replace(r"\gamma", r"\Gamma"))
        rejected("tx_mixing_temperature", first["tx_mixing_temperature"].replace("settle at", "settle near", 1))
        rejected("tx_refrigerator_cop", first["tx_refrigerator_cop"].replace("coefficient of performance", "efficiency"))
        rejected("tx_phase_mixing", first["tx_phase_mixing"].replace("$L_V = 540", "$L_V = 541"))

    def _still_verifies(self, q, stem):
        try:
            return _extract_params(SPECS[_tpl_of(q)], stem) is not None and \
                _derive(dict(q, stemLatex=stem), _tpl_of(q)) == q["key"]["correct"]
        except (AssertionError, KeyError, ZeroDivisionError):
            return False

    def test_spec_fact_swaps_break_every_shipped_item(self):
        """Swapping the printed fact that selects the law must break the key
        (or be rejected) for every shipped item it applies to. Templates
        whose law-selection fact is a plain printed number are covered by
        test_every_printed_number_matters instead."""
        import generators.units.P11 as P11
        text_classes = {tpl: cls for cls, tpl in unit_classes("P11") if tpl in TEXT_TEMPLATES}

        def bump_gamma(stem):
            return re.sub(r"\\gamma = \\dfrac\{(\d+)\}",
                          lambda m: "\\gamma = \\dfrac{" + str(int(m.group(1)) + 1) + "}",
                          stem, count=1)

        vf_swaps = [(r"\dfrac{1}{8}", r"\dfrac{1}{27}"), (r"\dfrac{1}{32}", r"\dfrac{1}{8}"),
                    (r"\dfrac{1}{27}", r"\dfrac{1}{8}"), ("volume becomes $8$", "volume becomes $27$")]
        vrms_swaps = [("made $4$ times", "made $9$ times"), ("made $9$ times", "made $4$ times"),
                      (r"reduced to $\dfrac{1}{4}$", r"reduced to $\dfrac{1}{9}$"),
                      (r"reduced to $\dfrac{1}{9}$", r"reduced to $\dfrac{1}{4}$"),
                      ("pressure is made $3$ times", "temperature is made $9$ times"),
                      ("pressure is made $2$ times", "temperature is made $4$ times")]
        shape_swaps = [("monoatomic", "polyatomic"), ("polyatomic", "monoatomic"),
                       ("rigid diatomic", "monoatomic")]
        exercised = set()
        for q in self.bank["questions"][16:]:
            tpl, stem = _tpl_of(q), q["stemLatex"]
            swapped = None
            if tpl in TEXT_TEMPLATES:
                asks = [r[0] for r in text_classes[tpl].POOL]
                if stem in asks:
                    swapped = asks[(asks.index(stem) + 1) % len(asks)]
            elif tpl == "tx_isobaric_work_fraction":
                if r"\dfrac{\Delta W}{\Delta Q}" in stem:
                    swapped = stem.replace(r"\dfrac{\Delta W}{\Delta Q}", r"\dfrac{\Delta U}{\Delta Q}")
                elif r"\dfrac{\Delta U}{\Delta Q}" in stem:
                    swapped = stem.replace(r"\dfrac{\Delta U}{\Delta Q}", r"\dfrac{\Delta W}{\Delta Q}")
            elif tpl in ("tx_bulk_modulus", "tx_adiabatic_temperature"):
                swapped = bump_gamma(stem)
            elif tpl == "tx_adiabatic_gamma":
                for a, b in vf_swaps:
                    if a in stem:
                        swapped = stem.replace(a, b)
                        break
            elif tpl == "tx_vrms_scaling":
                for a, b in vrms_swaps:
                    if a in stem:
                        swapped = stem.replace(a, b)
                        break
            elif tpl == "tx_gamma_from_f" and "rigid molecules" in stem:
                for a, b in shape_swaps:
                    if a in stem:
                        swapped = stem.replace(a, b)
                        break
            elif tpl == "tx_refrigerator_cop":
                if r"^\circ\text{C}$" in stem:
                    swapped = stem.replace(r"^\circ\text{C}$", r"\,\text{K}$")
                elif r"\,\text{K}$" in stem:
                    swapped = stem.replace(r"\,\text{K}$", r"^\circ\text{C}$")
            elif tpl == "tx_first_law_numeric":
                if "system does $" in stem:
                    swapped = re.sub(r"An ideal-gas system does \$[\d.]+",
                                     "An ideal-gas system absorbs $10", stem, count=1)
                elif "internal energy changes by" in stem:
                    swapped = re.sub(r"An ideal-gas system absorbs \$[\d.]+",
                                     "An ideal-gas system does $10", stem, count=1)
                else:
                    swapped = stem.replace("Its change in internal energy",
                                           "Its internal energy changes by $\\Delta U = 50\\,\\text{J}$. Its change in internal energy", 1)
            if swapped is None or swapped == stem:
                continue
            exercised.add(tpl)
            self.assertFalse(self._still_verifies(q, swapped), f"{q['id']} ({tpl}) survived fact swap: {swapped}")
        self.assertEqual(exercised, TEXT_TEMPLATES | {
            "tx_isobaric_work_fraction", "tx_bulk_modulus", "tx_adiabatic_temperature",
            "tx_adiabatic_gamma", "tx_vrms_scaling", "tx_refrigerator_cop",
            "tx_first_law_numeric", "tx_gamma_from_f"})

    def test_every_printed_number_matters(self):
        """Treble each printed number of a numeric item in turn: the key must
        change or the stem be rejected, so no printed datum is ignored.
        Digits inside exponents (10^5, mol^{-1}) and the printed physical
        constants (R = 8.314, the steam/ice data block) are fixed print, not
        data; \dfrac{a}{b} digits are brace-bound and excluded by the spot
        regex, so templates whose data live only there (or only in a shape
        word) are exempted here and covered by the fact-swap test."""
        number = re.compile(r"(?<![\d.^_{])(?<!\{-)\d+(?:\.\d+)?(?!\d)(?!\^\{)")
        fixed_print = [re.compile(p) for p in (
            r"along path 1,",   # path labels are names, not data (path 2 is anchored by the SPEC)
            r"8\.314\\,\\text\{J mol\}\^\{-1\}\\text\{K\}\^\{-1\}",
            r"steam at \$100\^\\circ\\text\{C\}\$",
            r"\$0\^\\circ\\text\{C\}\$ in an insulated vessel",
            r"\$S_\{\\text\{water\}\} = 1\\,\\text\{cal/g\}\^\\circ\\text\{C\}\$",
            r"\$L_F = 80\\,\\text\{cal/g\}\$",
            r"\$L_V = 540\\,\\text\{cal/g\}\$",
        )]
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            if tpl in TEXT_TEMPLATES:
                continue
            stem = q["stemLatex"]
            fixed = [spn for rx in fixed_print for spn in rx.finditer(stem)]
            spots = [m for m in number.finditer(stem)
                     if not any(m.start() < f.end() and f.start() < m.end() for f in fixed)]
            if tpl == "tx_isobaric_work_fraction":
                self.assertEqual(spots, [], q["id"])   # data only inside \dfrac{..}{..}
                continue
            if tpl == "tx_gamma_from_f" and "rigid molecules" in stem:
                self.assertEqual(spots, [], q["id"])   # law selected by the shape word
                continue
            self.assertTrue(spots, q["id"])
            for m in spots:
                other = "7" if float(m.group()) == 0 else f"{float(m.group()) * 3:g}"
                mutated = stem[:m.start()] + other + stem[m.end():]
                self.assertFalse(self._still_verifies(q, mutated), f"{q['id']}: {m.group()} ignored in {mutated}")

    def test_no_official_pyq_rows_or_stems(self):
        """Guardrails: the JELET-anchored templates must neither reproduce the
        official parameter row, and no official stem text may recur (study-pack
        rule 5.2). The monoatomic ΔW row of tx_isobaric_work_fraction is kept:
        its stem prints gamma numerically (the official item reads it off a
        figure) and no stem/option text is reproduced."""
        import generators.units.P11 as P11
        # official rows excluded from the pools
        self.assertNotIn((200, 80, 144), P11.P11FirstLawPath.POOL)          # jelet-2025-q057 (q1,w1,q2)
        self.assertNotIn((10, 15, 20, 13, 16), P11.P11MixingTemperature.POOL)  # jelet-2025-q061
        self.assertNotIn((5, 10), P11.P11PhaseMixing.POOL)                  # jelet-2025-q069 (ms,mi)
        self.assertNotIn((1, 1), P11.P11MixtureGamma.POOL)                  # jelet-2022-q066 (1 mol + 1 mol)
        self.assertNotIn((2, 2), P11.P11MixtureGamma.POOL)                  # jelet-2022-q066 at 2x scale (Step-8 minor)
        # no official stem text in any shipped stem
        for q in self.bank["questions"]:
            stem = q["stemLatex"]
            self.assertNotIn("state '$a$'", stem, q["id"])                  # jelet-2025-q057
            self.assertNotIn("three different liquids", stem, q["id"])      # jelet-2025-q061
            self.assertNotIn("5kg of steam", stem, q["id"])                 # jelet-2025-q069
            self.assertNotIn("one mole of hydrogen", stem, q["id"])         # jelet-2022-q066

    def test_scope_and_study_pack_values(self):
        """No shipped item reproduces the official worked numbers of its
        JELET anchor (fresh numbers only)."""
        for q in self.bank["questions"]:
            tpl = _tpl_of(q)
            if tpl == "tx_first_law_path":
                p = _extract_params(SPECS[tpl], q["stemLatex"])
                self.assertFalse((p["q1"], p["w1"], p["q2"]) == (200, 80, 144), q["id"])
            if tpl == "tx_mixing_temperature":
                p = _extract_params(SPECS[tpl], q["stemLatex"])
                self.assertFalse((p["ta"], p["tb"], p["tc"], p["tab"], p["tbc"]) == (10, 15, 20, 13, 16), q["id"])
            if tpl == "tx_phase_mixing":
                p = _extract_params(SPECS[tpl], q["stemLatex"])
                self.assertFalse((p["ms"], p["mi"]) == (5, 10), q["id"])
            if tpl == "tx_mixture_gamma":
                p = _extract_params(SPECS[tpl], q["stemLatex"])
                self.assertFalse((p["n1"], p["n2"]) == (1, 1), q["id"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
