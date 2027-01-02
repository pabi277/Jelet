"""Regression checks for the Phase-20 E07 exact-four Analog Circuits bank.

Run: python scripts/generators/test_e07_exactfour.py

The 5 legacy templates and 22 new OP-AMP templates each emit exactly four
questions (27 * 4 = 108). The first four legacy draws retain their shipped
IDs and payloads (legacy blocks are 8-wide: q001-008 etc. — offsets pinned
in bank_builder.PINNED_TEMPLATE_SLOTS); retired legacy slots are never reused.
Every new answer is re-derived from its own printed stem through the SPEC, and
a second code path re-derives every numeric key here from an explicit closed
form. That guard catches a slip made in one place; it cannot detect a wrong
law shared by all three, so the source-paper anchors and the reviewer's
physics check remain necessary.
"""
from collections import Counter
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generators.base import SeededRNG
from generators.bank_builder import (EXACT_FOUR_UNITS, LEGACY_ID_SLOTS,
                                     PER_TEMPLATE_TPL, PINNED_TEMPLATE_SLOTS,
                                     build_unit, unit_classes)
from generators.units import E07 as E07U
from generators.verify_bank import SPECS, _extract_params, _latex_num, _parse_value, _verify_answer

ROOT = Path(__file__).resolve().parents[2]
LEGACY_E07 = ["inverting_gain", "non_inverting_gain", "virtual_ground_vo", "cmrr_db", "opamp_facts"]
NEW_E07 = ["tx_comparator_angle", "tx_transimpedance", "tx_phase_config", "tx_summing_amp",
           "tx_subtractor", "tx_integrator_dc", "tx_differentiator", "tx_buffer",
           "tx_saturation_clip", "tx_slew_freq", "tx_gain_bandwidth", "tx_cmrr_ratio",
           "tx_input_resistance", "tx_noninverting_vo", "tx_feedback_fraction",
           "tx_schmitt_threshold", "tx_comparator_sign", "tx_feedback_current",
           "tx_ideal_specs", "tx_virtual_short", "tx_config_elements", "tx_741_specs"]
RETAINED_LEGACY_SEEDS = {
    "inverting_gain": [9000, 9100, 9202, 9303],
    "non_inverting_gain": [10000, 10100, 10201, 10302],
    "virtual_ground_vo": [11000, 11100, 11200, 11301],
    "cmrr_db": [12000, 12100, 12200, 12300],
    "opamp_facts": [13000, 13100, 13200, 13300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-E07-q001": "b57c0307b992589d641f2e1af8e1555de3ea42d34573b174088179725cd8c090",
    "unlim-E07-q002": "589ece94297b150798568249e72410af12ba4ac9dad612aae206b577805567ca",
    "unlim-E07-q003": "0cfd87df2254fdc27e6276bcc02f20b2138cb2e7bab5b0c794b056a7f6917fd2",
    "unlim-E07-q004": "c3129fb5353413bf134ef2f7c31180e2ae87eddf16d6a3ec0abe36e1beadb0a5",
    "unlim-E07-q009": "d4916fbceb83fdc203f2e350ad20df8f4fcddac20cc40ed2a16675408d23432a",
    "unlim-E07-q010": "09e8142ec26196ca5ea416ad457bf6ae4fc7259ece29b1325a4bbc43d0f34226",
    "unlim-E07-q011": "4560856a04ea989e3cb392f9e5eeb955f6b6aa9bbb01e5909563b6de80a9ba60",
    "unlim-E07-q012": "f28a4249e3d185e391de5dccf764f434b242759565579d1c5e3826d9e9009316",
    "unlim-E07-q017": "7c8efc6c216662ae48596b93da03a1d2b5abedfc1f6d90f5033ff098f0d5ce3d",
    "unlim-E07-q018": "de92cf4443ff1ceecb3b28e27e5b78790de0f52972a9314ecd040a5173c89c35",
    "unlim-E07-q019": "d3134c8613d1c2ea0d5b0447dce31337b59106173156ce755819c0e8b5da1ed5",
    "unlim-E07-q020": "a68a4f1fa81dad06d7dfb964f07521af27ea94439552c699f13ed66c9f7d557b",
    "unlim-E07-q025": "3058854cf6900949cf810fdec0fb9853f864cb16c3ffc450bb6348b827948c07",
    "unlim-E07-q026": "094dea72f8c9f996af95c22616e83bb2d7b45f8fa199c8fe472357bf4d791874",
    "unlim-E07-q027": "c5f98828cc642c098c50ad4e050f0632842b5b08d92ffb1f37ff3002b0d27f38",
    "unlim-E07-q028": "c4f5cc590b360d458ee15789d11cdfa2f91c3f874badd7b00b7907ccb812dcc9",
    "unlim-E07-q033": "eb52834b9dd8749cc339fc29ad4151a5ace641473de61ece3022e4cc2d679350",
    "unlim-E07-q034": "290b0519bcdc85c3b9956990b11a486b4d6fe5c9619d04bc94ad509d077fec36",
    "unlim-E07-q035": "3a21da53894b50445e1da1f8d167f520a1772fc8b6654746097ec12f6447daed",
    "unlim-E07-q036": "0a89462ea63962adf0b2e24ad096c965a3dc1f9f59c7e0d81acf8c64750d4790",
}
REMOVED_LEGACY_IDS = {f"unlim-E07-q{i:03d}" for start in (5, 13, 21, 29, 37) for i in range(start, start + 4)}
# SPEC params that are deliberate decoys (perturbing them must NOT change the key)
DECOY_PARAMS = {
    "tx_transimpedance": {"rg"},
    "tx_buffer": set(),
    "tx_input_resistance": {"rf"},
    "tx_feedback_current": {"rf"},
    # saturation clip: while the ideal value stays beyond the rails the key is the
    # rail itself, so r1/rf/vin are locally inert (judge asserts beyond-rail)
    "tx_saturation_clip": {"rf", "r1", "vin"},
}
STATEMENT_TEMPLATES = {"tx_phase_config", "tx_ideal_specs", "tx_virtual_short",
                       "tx_config_elements", "tx_741_specs"}


def _tpl_of(q):
    return q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]


def _num_after(pat, s):
    m = re.search(pat, s)
    assert m, f"reader pattern {pat!r} not in stem {s[:120]!r}"
    return _latex_num(m.group(1))


def _r_comparator(s):
    vm = _num_after(r"\$v_\+ = ([\d.]+)\\sin", s)
    vref = _latex_num(re.search(r"\$v_- = ([^$]+)\$", s).group(1).strip())
    high = 180 - 2 * sp.deg(sp.asin(vref / vm))
    return sp.simplify(360 - high) if "output is low" in s else sp.simplify(high)


def _r_saturation(s):
    vin = _num_after(r"v_\{in\} = (-?[\d.]+)", s)
    r1 = _num_after(r"\$R_1 = ([\d.]+)", s)
    rf = _num_after(r"\$R_f = ([\d.]+)", s)
    vsat = _num_after(r"\$\\pm([\d.]+)\$", s)
    ideal = (1 + rf / r1) * vin if "non-inverting" in s else -(rf / r1) * vin
    return vsat if ideal > 0 else -vsat


def _r_gainbw(s):
    ft = _num_after(r"unity-gain bandwidth \$([\d.]+)", s) * 1000
    if "closed-loop bandwidth is" in s:
        return ft / _num_after(r"closed-loop gain of \$([\d.]+)", s)
    return ft / _num_after(r"closed-loop bandwidth of \$([\d.]+)", s)


FORMULAS = {
    "tx_comparator_angle": _r_comparator,
    "tx_transimpedance": lambda s: -_num_after(r"pushes \$([\d.]+)", s) * _num_after(r"\$([\d.]+)\\,\\Omega\$ feedback", s) / 1000,
    "tx_summing_amp": lambda s: -_num_after(r"\$R_f = ([\d.]+)", s) * (
        _num_after(r"\$v_1 = ([\d.]+)", s) / _num_after(r"\$R_1 = ([\d.]+)", s)
        + _num_after(r"\$v_2 = ([\d.]+)", s) / _num_after(r"\$R_2 = ([\d.]+)", s)),
    "tx_subtractor": lambda s: _num_after(r"differential gain of \$([\d.]+)", s) * (
        _num_after(r"\$v_2 = ([\d.]+)", s) - _num_after(r"\$v_1 = ([\d.]+)", s)),
    "tx_integrator_dc": lambda s: -_num_after(r"\$v_\{in\} = ([\d.]+)", s) * _num_after(r"after \$([\d.]+)\$", s) / (
        _num_after(r"\$R = ([\d.]+)", s) * _num_after(r"\$C = ([\d.]+)", s) / 1000),
    "tx_differentiator": lambda s: -(_num_after(r"\$R = ([\d.]+)", s) * _num_after(r"\$C = ([\d.]+)", s) / 1000) * _num_after(r"increasing at \$([\d.]+)", s),
    "tx_buffer": lambda s: _num_after(r"A source of \$([\d.]+)", s),
    "tx_saturation_clip": _r_saturation,
    "tx_slew_freq": lambda s: _num_after(r"slew rate \$([\d.]+)", s) * 1000 / (
        2 * sp.pi * _num_after(r"peak voltage \$([\d.]+)", s)),
    "tx_gain_bandwidth": _r_gainbw,
    "tx_cmrr_ratio": lambda s: (10 ** _num_after(r"A_d = 10\^\{([\d.]+)\}", s)) / _num_after(r"\$A_\{cm\} = ([\d.]+)", s),
    "tx_input_resistance": lambda s: _num_after(r"\$R_1 = ([\d.]+)", s),
    "tx_noninverting_vo": lambda s: (1 + _num_after(r"\$R_f = ([\d.]+)", s) / _num_after(r"\$R_1 = ([\d.]+)", s)) * _num_after(r"\$v_\{in\} = ([\d.]+)", s),
    "tx_feedback_fraction": lambda s: _num_after(r"\$R_1 = ([\d.]+)", s) / (
        _num_after(r"\$R_1 = ([\d.]+)", s) + _num_after(r"\$R_f = ([\d.]+)", s)),
    "tx_schmitt_threshold": lambda s: _num_after(r"saturates at \$\\pm([\d.]+)", s) * _num_after(r"\$R_1 = ([\d.]+)", s) / (
        _num_after(r"\$R_1 = ([\d.]+)", s) + _num_after(r"\$R_f = ([\d.]+)", s)),
    "tx_comparator_sign": lambda s: (lambda vs: vs if _num_after(r"\$v_\+ = ([\d.]+)", s) > _num_after(r"\$v_- = ([\d.]+)", s) else -vs)(_num_after(r"\$\\pm([\d.]+)\$", s)),
    "tx_feedback_current": lambda s: _num_after(r"\$v_\{in\} = ([\d.]+)", s) / _num_after(r"\$R_1 = ([\d.]+)", s),
}


class E07ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.load(open(ROOT / "_data/practice-sets/unlimited-E07.json"))
        cls.sols = json.load(open(ROOT / "_data/solutions/practice-unlimited-E07.solutions.json"))["solutions"]
        cls.by_tpl = {}
        for q in cls.bank["questions"]:
            cls.by_tpl.setdefault(_tpl_of(q), []).append(q)

    def test_exact_four_and_ids(self):
        self.assertEqual(len(self.bank["questions"]), 108)
        self.assertEqual(set(self.by_tpl), set(LEGACY_E07) | set(NEW_E07))
        for tpl, qs in self.by_tpl.items():
            self.assertEqual(len(qs), 4, tpl)
        ids = [q["id"] for q in self.bank["questions"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertFalse(REMOVED_LEGACY_IDS & set(ids))
        for qid in RETAINED_LEGACY_SHA256:
            self.assertIn(qid, ids)
        new_ids = [i for i in ids if i not in RETAINED_LEGACY_SHA256]
        self.assertEqual(min(new_ids), "unlim-E07-q041")

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        by_id = {q["id"]: q for q in self.bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": self.sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_E07:
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in self.by_tpl[tpl]]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("E07")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)

    def test_all_new_specs_derive_exact_answer(self):
        fails = []
        for q in self.bank["questions"]:
            if _tpl_of(q) in NEW_E07:
                _verify_answer(dict(q, _sid="E07test"), fails)
        self.assertEqual(fails, [])

    def test_numeric_keys_match_explicit_formulas(self):
        for tpl, fn in FORMULAS.items():
            for q in self.by_tpl[tpl]:
                want = fn(q["stemLatex"])
                got = _parse_value(q["options"]["ABCD".index(q["key"]["correct"][0])]["latex"])
                self.assertIsNotNone(got, q["id"])
                self.assertEqual(sp.simplify(got - want), 0, f"{q['id']} {tpl}")

    def test_source_paper_anchors(self):
        F = sp.Rational
        # jelet-2022-q097 (comparator): 6 sin(theta) vs +3 V reference -> high 120 deg
        comp = SPECS["tx_comparator_angle"]["compute"]
        self.assertEqual(sp.simplify(comp({"vm": sp.Integer(6), "vrefp": sp.Integer(3), "lo": 0, "hi": 1}) - 120), 0)
        # jelet-2024-q097 (transimpedance): 100 mA, 100 ohm feedback -> -10 V (1k decoy inert)
        trans = SPECS["tx_transimpedance"]["compute"]
        self.assertEqual(sp.simplify(trans({"cur": sp.Integer(100), "rf": sp.Integer(100), "rg": sp.Integer(1000)}) + 10), 0)
        self.assertEqual(sp.simplify(trans({"cur": sp.Integer(100), "rf": sp.Integer(100), "rg": sp.Integer(470)}) + 10), 0)
        # jelet-2025-q098 (phase): non-inverting is the 0-degree configuration (fact table)
        from generators.verify_bank import _E07_PHASE_GOLDS
        self.assertEqual(_E07_PHASE_GOLDS[[k for k in _E07_PHASE_GOLDS if "exactly in phase" in k][0]],
                         r"\text{non-inverting amplifier}")
        # saturation clip (study-pack MCQ02 shape): gain 10, vin 2, rails 12 -> +12 not +20
        sat = SPECS["tx_saturation_clip"]["compute"]
        self.assertEqual(sp.simplify(sat({"cfg0": 1, "vin": sp.Integer(2), "r1": sp.Integer(2),
                                          "rf": sp.Integer(18), "vsat": sp.Integer(12)}) - 12), 0)
        # slew limit (study-pack MCQ06 shape): SR 0.5 V/us, Vm 5 V -> 50000/pi Hz = 50/pi kHz
        slew = SPECS["tx_slew_freq"]["compute"]
        self.assertEqual(sp.simplify(slew({"sr": F(1, 2), "vm": sp.Integer(5)}) - 50 / sp.pi), 0)
        # CMRR worked example (E07-EX01): Ad 1e5, Acm 0.1 -> legacy dB template gives 120 dB
        cmrr = SPECS["cmrr_db"]["compute"]
        self.assertEqual(sp.simplify(cmrr({"Ad": sp.Integer(10**5), "Ac": F(1, 10)}) - 120), 0)
        # non-inverting worked example (E07-EX02 shape): (2,8) divider, vin 2 -> +10 V
        niv = SPECS["tx_noninverting_vo"]["compute"]
        self.assertEqual(sp.simplify(niv({"vin": sp.Integer(2), "r1": sp.Integer(2), "rf": sp.Integer(8)}) - 10), 0)
        # summing hand balance: -10*(1/10 + 2/10) = -3
        self.assertEqual(sp.simplify(SPECS["tx_summing_amp"]["compute"](
            {"v1": sp.Integer(1), "v2": sp.Integer(2), "r1": sp.Integer(10), "r2": sp.Integer(10), "rf": sp.Integer(10)}) + 3), 0)
        # integrator hand balance: -2 V into RC = 0.1 s for 0.5 s -> -10 V
        self.assertEqual(sp.simplify(SPECS["tx_integrator_dc"]["compute"](
            {"vin": sp.Integer(2), "r": sp.Integer(10), "c": sp.Integer(10), "t": F(1, 2)}) + 10), 0)
        # Schmitt hand balance: beta = 2/10, Vsat 12 -> VUT 12/5
        self.assertEqual(sp.simplify(SPECS["tx_schmitt_threshold"]["compute"](
            {"vsat": sp.Integer(12), "r1": sp.Integer(2), "rf": sp.Integer(8)}) - F(12, 5)), 0)

    def test_every_option_parses_exactly_and_is_unique(self):
        for q in self.bank["questions"]:
            tpl = _tpl_of(q)
            lats = [o["latex"] for o in q["options"]]
            self.assertEqual(len(lats), 4, q["id"])
            self.assertEqual(len(set(lats)), 4, q["id"])
            if tpl not in STATEMENT_TEMPLATES and tpl != "opamp_facts":
                for lat in lats:
                    self.assertIsNotNone(_parse_value(lat), f"{q['id']} {lat!r}")

    def test_multiseed_stress(self):
        by_tpl_cls = {tpl: cls for cls, tpl in unit_classes("E07")}
        for tpl in NEW_E07:
            cls = by_tpl_cls[tpl]
            stems = set()
            for seed in range(31000, 31200):
                q = cls().generate(SeededRNG(seed))
                lats = [o["latex"] for o in q["options"]]
                self.assertEqual(len(set(lats)), 4, (tpl, seed))
                self.assertTrue(q["correct_letters"], (tpl, seed))
                stems.add(q["stem"])
            self.assertGreaterEqual(len(stems), 4, tpl)

    def test_every_pool_row_is_reachable(self):
        by_tpl_cls = {tpl: cls for cls, tpl in unit_classes("E07")}
        for tpl in NEW_E07:
            cls = by_tpl_cls[tpl]
            seen = set()
            for seed in range(31000, 31600):
                q = cls().generate(SeededRNG(seed))
                seen.add(str(q.get("dedup_key")))
                if len(seen) == len(cls.POOL):
                    break
            self.assertEqual(len(seen), len(cls.POOL), tpl)

    def test_no_key_by_shape_leak(self):
        for q in self.bank["questions"]:
            tpl = _tpl_of(q)
            if tpl in STATEMENT_TEMPLATES or tpl == "opamp_facts":
                continue
            vals = [_parse_value(o["latex"]) for o in q["options"]]
            ki = "ABCD".index(q["key"]["correct"][0])
            gold = vals[ki]
            others = [v for j, v in enumerate(vals) if j != ki]
            self.assertTrue(any(o.is_Integer == gold.is_Integer for o in others), q["id"])

    def test_no_unreadable_distractors(self):
        for q in self.bank["questions"]:
            tpl = _tpl_of(q)
            if tpl in STATEMENT_TEMPLATES or tpl == "opamp_facts":
                continue
            vals = [_parse_value(o["latex"]) for o in q["options"]]
            for v in vals:
                if v is not None and v.is_Rational:
                    self.assertLessEqual(v.q, 10**4, f"{q['id']} denominator {v.q}")

    def test_solution_text_has_no_placeholder_or_python_leaks(self):
        bad = re.compile(r"<\w+>|None|sqrt\(|sympify|AssertionError")
        for q in self.bank["questions"]:
            sol = self.sols[q["id"]]
            texts = [sol["conceptSummary"]] + [s["bodyLatex"] for s in sol["steps"]]
            for t in texts:
                self.assertIsNone(bad.search(t), f"{q['id']}: {t[:120]}")

    def test_spec_tamper_breaks_items(self):
        # Perturbing any active SPEC parameter of a shipped item must break its
        # re-derivation; decoy params (rg/rs/rf where inert) are exempt.
        for tpl in FORMULAS:
            spec = SPECS[tpl]
            decoys = DECOY_PARAMS.get(tpl, set())
            for q in self.by_tpl[tpl]:
                p = _extract_params(spec, q["stemLatex"])
                self.assertIsNotNone(p, q["id"])
                key_lat = q["options"]["ABCD".index(q["key"]["correct"][0])]["latex"]
                want = _parse_value(key_lat)
                for name in list(p):
                    if name in decoys or name in ("lo", "cfg0", "kbw", "kgain"):
                        continue
                    # gain-bandwidth: the inactive ask's parameter is an optional
                    # default (0) and must not be tampered
                    if tpl == "tx_gain_bandwidth" and ((name == "gain" and p["kgain"]) or (name == "bw" and p["kbw"])):
                        continue
                    if not isinstance(p[name], sp.Basic) or p[name].is_Float:
                        continue
                    p2 = dict(p)
                    if tpl == "tx_comparator_sign" and name == "vp":
                        p2[name] = p["vm"] + 1 if p["vp"] < p["vm"] else p["vm"] - 1
                    elif tpl == "tx_comparator_sign" and name == "vm":
                        p2[name] = p["vp"] - 1 if p["vp"] < p["vm"] else p["vp"] + 1
                    else:
                        p2[name] = p[name] + 1
                    try:
                        got = spec["compute"](p2)
                    except Exception:
                        continue
                    self.assertNotEqual(sp.simplify(sp.sympify(got) - want), 0, f"{q['id']} param {name}")

    def test_no_official_pyq_rows_or_stems(self):
        self.assertNotIn((6, 3, 0, 0), E07U.E07ComparatorAngle.POOL)
        self.assertFalse(any(r[0] == 6 and r[2] == 0 and r[1] == 3 for r in E07U.E07ComparatorAngle.POOL))
        self.assertNotIn((100, 100, 1000), E07U.E07Transimpedance.POOL)
        official_stems = [
            "period (in degrees) for which the output will be high",
            "Which of the OPAMP based configurations provides no phase difference",
        ]
        for q in self.bank["questions"]:
            for frag in official_stems:
                self.assertNotIn(frag, q["stemLatex"], q["id"])
        # official transimpedance values never all co-occur in one shipped stem
        for q in self.by_tpl["tx_transimpedance"]:
            self.assertNotIn("$100\\,\\text{mA}$", q["stemLatex"])

    def test_judge_regime_guards(self):
        # Step-8 M1: comparator-sign judge must reject equal inputs (no defined sign)
        cs = SPECS["tx_comparator_sign"]["compute"]
        with self.assertRaises(AssertionError):
            cs({"vp": sp.Integer(8), "vm": sp.Integer(8), "vsat": sp.Integer(10)})
        self.assertEqual(cs({"vp": sp.Integer(9), "vm": sp.Integer(8), "vsat": sp.Integer(10)}), 10)
        # Step-8 M2: comparator-angle judge requires exactly one of high/low in the stem
        ca = SPECS["tx_comparator_angle"]["compute"]
        base = {"vm": sp.Integer(6), "vrefp": sp.Integer(3)}
        with self.assertRaises(AssertionError):
            ca(dict(base, lo=0, hi=0))
        with self.assertRaises(AssertionError):
            ca(dict(base, lo=1, hi=1))
        self.assertEqual(sp.simplify(ca(dict(base, lo=0, hi=1)) - 120), 0)

    def test_positive_quantity_options_stay_positive(self):
        # Step-8 M4: inherently-positive quantities offer no zero/negative options;
        # conduction angles stay below one full cycle
        by_tpl_cls = {tpl: cls for cls, tpl in unit_classes("E07")}
        for tpl in ("tx_slew_freq", "tx_gain_bandwidth", "tx_cmrr_ratio",
                    "tx_input_resistance", "tx_feedback_fraction", "tx_feedback_current"):
            cls = by_tpl_cls[tpl]
            for seed in range(33000, 33100):
                q = cls().generate(SeededRNG(seed))
                for o in q["options"]:
                    v = _parse_value(o["latex"])
                    self.assertIsNotNone(v, (tpl, seed))
                    self.assertGreater(v, 0, (tpl, seed, o["latex"]))
        cls = by_tpl_cls["tx_comparator_angle"]
        for seed in range(33000, 33100):
            q = cls().generate(SeededRNG(seed))
            for o in q["options"]:
                v = _parse_value(o["latex"])
                self.assertTrue(0 < v <= 359, (seed, o["latex"]))

    def test_builder_wiring(self):
        self.assertIn("E07", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS["E07"], set(LEGACY_E07))
        for tpl in LEGACY_E07 + NEW_E07:
            self.assertEqual(PER_TEMPLATE_TPL.get(tpl), 4, tpl)
        pinned = PINNED_TEMPLATE_SLOTS["E07"]
        self.assertEqual(pinned["inverting_gain"], (0, 0))
        self.assertEqual(pinned["non_inverting_gain"], (1, 8))
        self.assertEqual(pinned["virtual_ground_vo"], (2, 16))
        self.assertEqual(pinned["cmrr_db"], (3, 24))
        self.assertEqual(pinned["opamp_facts"], (4, 32))
        self.assertEqual(pinned["tx_comparator_angle"], (5, 40))
        reg = [t for _, t in unit_classes("E07")]
        self.assertEqual(reg[:5], LEGACY_E07)
        self.assertEqual(set(reg[5:]), set(NEW_E07))


if __name__ == "__main__":
    unittest.main(verbosity=2)
