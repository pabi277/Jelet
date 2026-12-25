"""Regression checks for the Phase-20 P08 exact-four Fluid Mechanics bank.

Run: python scripts/generators/test_p08_exactfour.py

The 4 legacy templates and 77 new Fluid Mechanics templates each emit exactly
four questions (81 * 4 = 324). The first four legacy draws retain their shipped
IDs and payloads; retired legacy slots are never reused.
Every new answer is re-derived from its own printed stem through the SPEC
(which solves a force, energy or volume balance), and a second code path
re-derives every numeric key here from an explicit closed form. That guard
catches a slip made in one place; it cannot detect a wrong law shared by all
three, so the source-paper anchors and the reviewer's physics check remain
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
from generators.verify_bank import SPECS, _extract_params, _norm_txt, _parse_value, _p08_graph_judge

ROOT = Path(__file__).resolve().parents[2]
LEGACY_P08 = ["flu_upthrust", "flu_pressure", "flu_hydraulic", "flu_bernoulli_speed"]
RETAINED_LEGACY_SEEDS = {
    "flu_upthrust": [33000, 33100, 33200, 33300],
    "flu_pressure": [34000, 34100, 34200, 34300],
    "flu_hydraulic": [35000, 35100, 35200, 35300],
    "flu_bernoulli_speed": [36000, 36100, 36200, 36300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-P08-q001": "08351a2d3e89ae620a7e2c3c47421b8fdc542e378a3870057be55b4bec89799e",
    "unlim-P08-q002": "d0ea57bfb1a773d68f811b4f487b99f68c9884e8b4b0054e8bc29098fc5ff869",
    "unlim-P08-q003": "34161557cbbf3beecd45eac56be70c41d059bbcf4c3d381fe16fd34cca667962",
    "unlim-P08-q004": "5a1a88b571d75c3a0d8a20ad0b68edb5afade40d78826381d17634b96c662aa1",
    "unlim-P08-q011": "25e50302ce03d5e16c0f6aa3d75ca4ee06b13f121f670d7aba5cbfd55e4b9d11",
    "unlim-P08-q012": "ef24b62026be1a61a8b1800828aec754e585a1a555950d9159c5d5b51b195f85",
    "unlim-P08-q013": "9157b92e9978341d86e032841ee1acc4c649446fa2e4ff6a0939ff4aa9728bc5",
    "unlim-P08-q014": "c33a788390e8aceb84739342fef860b6243e8bdcf00a6f5ac5134a840027d91c",
    "unlim-P08-q021": "6dcffcb89ce9b8bf09c4a2e223b8514dec4831d05ae91f09d4fbc489426c65e3",
    "unlim-P08-q022": "6bc51c04c09e86861c3062a85d6c76163ea439bada7f4e980dd430eb76bf2a0f",
    "unlim-P08-q023": "ff3dab8d7682e601341cc60aa86057eff42c580f7b0666c2b9cd46288d0f8f26",
    "unlim-P08-q024": "79e2f40b559459a2b8ec41e8e2cf43969a2ae0848acecf8b1f49c49694d73c38",
    "unlim-P08-q031": "8dd2d2b257cea21f1a9f168d12eceb274655abd991e8ac88a69c13093b3451ae",
    "unlim-P08-q032": "961344a91d85321ea0c6284175674ecb4b58636380a5e74bdbffb1070d9e0106",
    "unlim-P08-q033": "c6bfdffaec508b34e8481d8fdefcb163ab888be153b80fc0b2b7f599f1a607ef",
    "unlim-P08-q034": "fbc1a7a9e0d4465b65d4a3769f82d23018824854d23c961f3d4d7a17d2a8fb15",
}
REMOVED_LEGACY_IDS = {
    f"unlim-P08-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")
# LaTeX commands whose leading backslash must be doubled in source, i.e. the
# template must print ONE runtime backslash per command, never a raw tab/newline
# produced by a collapsed escape (`\t` = tab, `\c` = non-escape).
LATEX_COMMANDS = ("\\dfrac", "\\frac", "\\left", "\\right", "\\sqrt", "\\text",
                  "\\times", "\\cdot", "\\theta", "\\alpha", "\\beta",
                  "\\tan", "\\Delta", "\\circ", "\\mu", "\\eta", "\\vec",
                  "\\ln", "\\rho", "\\sigma", "\\nu", "\\varepsilon", "\\pi")


TEXT_TEMPLATES = {"flu_ice_melts", "flu_bernoulli_form", "flu_reynolds_form", "flu_flow_nature",
                  "flu_graph_shape", "flu_statement_pair", "flu_statement_select", "flu_assertion_reason"}
_CM, _MM = sp.Rational(1, 100), sp.Rational(1, 1000)


def _read(lead: str, stem: str, back: bool = False):
    """The printed number that follows `lead` (or, with back, the last one before
    it): integer, decimal or \\dfrac{a}{b}, exactly. `^` means the start."""
    if back:
        return sp.Rational(re.findall(r"[\d.]+", stem[:stem.index(lead)])[-1])
    pat = r"^\$" if lead == "^" else re.escape(lead)
    m = re.search(pat + r"(?:\\dfrac\{(\d+)\}\{(\d+)\}|(\d+(?:\.\d+)?))", stem)
    assert m, f"no number after {lead!r} in {stem}"
    return sp.Rational(int(m.group(1)), int(m.group(2))) if m.group(1) else sp.Rational(m.group(3))


def _stokes(r_mm, excess, other, g):
    """2 r^2 (difference of densities) g / 9 divided by the viscosity (gives the
    terminal speed) or by the terminal speed (gives the viscosity), in SI."""
    return 2 * (r_mm * _MM)**2 * excess * g / (9 * other)


# Closed forms on the printed numbers (SI unless the units cancel), written out
# without looking at the emitter: v(lead) is the number printed after `lead`.
FORMULAS = {
    # hydrostatics
    "flu_depth_pressure_percent": lambda v, s: 100 * (v("goes to $") - 1) * (1 - v("atmospheric pressure is $") / v("lake is $")),
    "flu_depth_difference": lambda v, s: (v("P_2=") - v("P_1=")) * 10**5 / (v(r"\rho=") * v("g=")),
    "flu_base_force": lambda v, s: (10**5 + v("density $") * v("g=") * v("height of $") * _CM) * v("base of area $") * _CM**2,
    "flu_partition_force": lambda v, s: (v(r"\text{kg/m}^3$ and $") - v("densities $")) * v("g=") * v("depth of $") * v("window of area $") * _CM**2,
    "flu_lift_pressure": lambda v, s: v("up to $") * v("g=") / (v("area $") * _CM**2) / 1000,
    "flu_lift_work": lambda v, s: v("force of $") * v(r"\text{cm}^2$ and $") / v("areas $") * v("through $") * _CM,
    "flu_press_diameter": lambda v, s: v("load of $") * (v("made $") * v(r"reduced to $\dfrac{1}{"))**2,
    "flu_connected_vessels": lambda v, s: v("water is $") * v("g=") * v("base area $") * (v("heights of $") - v(r"\text{m}$ and $"))**2 / 4 / 1000,
    "flu_barometer_lift": lambda v, s: v("reads $") * v("g=") / (v("g=") + (1 if "upwards" in s else -1) * v("}$ at $")),
    "flu_utube_liquids": lambda v, s: sum(int(a) * int(b) for a, b in re.findall(r"density \$(\d+)[^$]*\$, height \$(\d+)", s)) / v("surface is $"),
    "flu_rotating_vessel": lambda v, s: (v("rotates about its vertical axis at $") * v("radius $") * _CM)**2 / (2 * v("g=")) / _CM,
    "flu_rotating_tube": lambda v, s: v("filled with $") / 1000 * v("ends at $")**2 * v("length $") * _CM / 2,
    "flu_bubble_rises": lambda v, s: v("volume of $") * (1 + v("water is $") * v("g=") * v("depth of $") / 10**5)
    * (273 + v("surface, where the temperature is $")) / (273 + v("lake, where the temperature is $")),
    # floating and weighing
    "flu_submerged_height": lambda v, s: v("side $") * v("$ and density $") / v("liquid of density $"),
    "flu_volume_outside": lambda v, s: v("edge $")**3 - v("mass $") / v("density $"),
    "flu_extra_load_depth": lambda v, s: v("edge $")**2 * v("further $") * v("density $"),
    "flu_max_load": lambda v, s: (v("side $") * _CM)**3 * v("density $") * (1 - v("with $") / 100),
    "flu_hollow_sphere": lambda v, s: sp.cbrt(v("outer radius $")**3 * (1 - 1 / v("material is $"))),
    "flu_variable_density": lambda v, s: 1 - 3 / ((v(r"\dfrac{r^{") + 3) * v("}}{")),
    "flu_two_liquid_cylinder": lambda v, s: v("densities $") + (v(r"\text{kg/m}^3$ and $") - v("densities $")) * v("vertical, $") / v("length $"),
    "flu_oil_layer": lambda v, s: v("density $") * (v("with $") - v("Now $")) / (100 - v("Now $")),
    "flu_interface_ratio": lambda v, s: (v(r"\text{kg/m}^3$ and $") - v("solid of density $")) / (v("solid of density $") - v("liquids of densities $")),
    "flu_boat_stone": lambda v, s: v("mass $") * (1 / v("water of density $") - 1 / v("$ and density $")) / v("surface area $") * 1000,
    "flu_equal_weights": lambda v, s: v("weigh $") * (1 / v("respectively", back=True) - 1 / v("relative densities are $")),
    "flu_sinking_acceleration": lambda v, s: v("g=") * (1 - 1 / v("relative density $")),
    "flu_float_oscillation": lambda v, s: sp.sqrt(v("liquid of density $") * v("g=") / (v("$ and density $") * v("height $") * _CM)),
    "flu_bubble_mass": lambda v, s: v("water of density $") * v("volume $") * v("g=") / (v("g=") + v("acceleration of $")),
    "flu_warm_water_float": lambda v, s: (v("length $") - v("upright in a liquid with $")) / (v("length $") - v("t_1$ and $")),
    "flu_rod_balance": lambda v, s: v("mass of $") * v("side at $") / v("from it at $") + v("horizontal when $") / 100 * v("edge $")**3 * v("density $"),
    "flu_liquid_by_weighing": lambda v, s: (v("weighs $") - v("water and $")) / (v("weighs $") - v("in air, $")),
    "flu_solid_by_weighing": lambda v, s: v("density $") * v("weighs $") / (v("weighs $") - v("air and $")),
    "flu_float_two_liquids": lambda v, s: v("density $") * v("$ with $") / v("floats with $"),
    # flow
    "flu_hose_holes": lambda v, s: v("moves at $") * _CM * v("area $") * _CM**2 / (v("nozzle with $") * v("each of area $") * _MM**2),
    "flu_pipe_speed_ratio": lambda v, s: (v("least value of $") / v("greatest value of $"))**2,
    "flu_tank_level_rate": lambda v, s: v("tap of cross-section $") * _MM**2 * v("tap at $") * _CM / (v("horizontal cross-section $") * _CM**2) / _MM,
    "flu_falling_stream": lambda v, s: v("stream of cross-section $") * v("downwards at $") / sp.sqrt(v("downwards at $")**2 + 2 * v("g=") * v("the stream $") * _CM),
    "flu_bernoulli_drop": lambda v, s: v("density $") * (v("speed is $") * _CM)**2 / 2 * ((v("cross-section is $") / v("section of $"))**2 - 1),
    "flu_flow_rate": lambda v, s: sp.sqrt(2 * v("falls by $") / (v("density $") * (1 / (v("to $") * _CM**2)**2 - 1 / (v("from $") * _CM**2)**2))) * 10**6,
    "flu_pressure_fraction": lambda v, s: sp.sqrt(v("the speed is $")**2 + 2 * v("the pressure is $") * 1000 * (1 - v("second point the pressure is $")) / v("density $")),
    "flu_valve_gauge": lambda v, s: sp.sqrt(2000 * (v("pipe reads $") - v("steady, it reads $")) / v("water is $")),
    "flu_wing_lift": lambda v, s: v("air is $") * (v("lower surface and at $")**2 - v("moves at $")**2) * v("wing area of $") / (2 * v("g=")),
    "flu_wing_percent": lambda v, s: 100 * v("mass $") * 1000 * v("g=") / (v("wing area $") * v("air is $") * v("surfaces is $")**2),
    "flu_loaded_tank": lambda v, s: sp.sqrt(2 * v("g=") * v("wall $") * _CM + 2 * v("load of $") * v("g=") / (v("cross-section $") * v("water is $"))),
    "flu_jet_range": lambda v, s: 2 * sp.sqrt(v("edge of the platform, $") * (v("platform $") + v("depth of $") - v("edge of the platform, $"))),
    "flu_max_range_depth": lambda v, s: (v("depth of $") + v("platform $")) / 2,
    "flu_two_holes": lambda v, s: sp.sqrt(v("has radius $")**2 * sp.sqrt(v("and lies $") / v("second lies $"))),
    "flu_steady_level": lambda v, s: (v("tank at $") / v("area $"))**2 / (2 * v("g=")),
    "flu_jet_force": lambda v, s: v("water is $") * v("cross-section $") * _CM**2 * v("speed $")**2,
    "flu_mesh_pressure": lambda v, s: (v("unchanged, $") + 2 * v("momentum and $")) / 100,
    "flu_venturi": lambda v, s: v("which is $") * v("wide part is $") * sp.sqrt(2 * v("g=") * v("differ by $") / (v("wide part is $")**2 - 1)),
    "flu_rising_pipe": lambda v, s: v("pressure of $") - v("water is $") * (v("g=") * v("upper end, $") + v("speed of $")**2 * (1 / v("cross-section is $")**2 - 1) / 2) / 1000,
    "flu_reynolds_flow": lambda v, s: 4 * v("liquid is $") * v("delivers $") * _CM**3 / (2 * v("radius $") * _CM * v("viscosity is $") * _MM),
    "flu_critical_speed": lambda v, s: v("Reynolds number of $") * v("viscosity $") * _MM / (v("density $") * v("diameter $") * _CM) / _CM,
    # viscosity
    "flu_terminal_speed": lambda v, s: _stokes(v("radius $"), v("$ and density $") - v("liquid of density $"), v("viscosity $"), v("g=")) / _CM,
    "flu_viscosity_from_ball": lambda v, s: _stokes(v("diameter $") / 2, v("$ and density $") - v("oil of density $"), v("speed of $") * _CM, v("g=")),
    "flu_bubble_viscosity": lambda v, s: 10 * _stokes(v("diameter $") / 2, v("density $"), v("steady $") * _CM, v("g=")),
    "flu_terminal_scaling": lambda v, s: v("speed of $") * (v("metal with radius $") / v("ball of radius $"))**2,
    "flu_drops_coalesce": lambda v, s: v("speed of $") * sp.cbrt(v("^"))**2,
    "flu_sphere_splits": lambda v, s: v("speed of $") / sp.cbrt(v("into $"))**2,
    "flu_same_mass": lambda v, s: v("speed of $") * v("ball of radius $") / v("a radius of $"),
    "flu_drag_from_mass": lambda v, s: v("mass $") * v("g=") * (1 - v("liquid of density $") / v("$ and density $")),
    "flu_drag_from_radius": lambda v, s: sp.Rational(4, 3) * v("radius $")**3 * (v("$ and density $") - v("liquid of density $")) * v("g=") / 1000,
    "flu_fall_height": lambda v, s: _stokes(v("radius $"), v("$ and density $") - v("liquid of density $"), v("viscosity $"), v("g="))**2 / (2 * v("g=")) / _MM,
    "flu_fall_height_scaling": lambda v, s: v("dropped from $") * (v("material with radius $") / v("ball of radius $"))**4,
    "flu_heat_rate": lambda v, s: v("rate of $") * (v("material with radius $") / v("sphere of radius $"))**5,
    "flu_river_shear": lambda v, s: v("moves at $") / v("layers is $"),
    "flu_plate_drag": lambda v, s: v("oil is $") * v("area $") * _CM**2 * v("moving at $") * _CM / (v("film $") * _MM) * 1000,
    "flu_series_tubes": lambda v, s: v("radius is $")**4 / v("Tube $B$ is $"),
    "flu_pipe_flow_scaling": lambda v, s: v("tube at $") * v("one with $")**4 / v("radius and $"),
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


class P08ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-P08.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-P08.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("P08", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("P08"), set(LEGACY_P08))
        entries = unit_classes("P08")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_P08)
        self.assertEqual(len(entries), 81)
        self.assertEqual(len({tpl for _, tpl in entries}), 81)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 81)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-P08-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-P08-q{i:03d}" for i in range(41, 349)]
        self.assertEqual(ids, expected_ids)
        self.assertEqual([q["qNumber"] for q in self.bank["questions"]],
                         list(range(1, 325)))
        self.assertFalse(set(ids) & REMOVED_LEGACY_IDS)
        self.assertEqual(self.bank["questionCount"], 324)
        self.assertEqual(self.bank["maxTwelfths"], 3888)
        self.assertEqual(set(self.sols), set(ids))

    def test_retained_legacy_draws_byte_identical_and_seed_traces(self):
        by_id = {q["id"]: q for q in self.bank["questions"]}
        for qid, expected_sha in RETAINED_LEGACY_SHA256.items():
            q_no_num = {k: v for k, v in by_id[qid].items() if k != "qNumber"}
            got = hashlib.sha256(
                json.dumps({"q": q_no_num, "sol": self.sols[qid]}, sort_keys=True).encode()
            ).hexdigest()
            self.assertEqual(got, expected_sha, f"Legacy draw mutated: {qid}")
        for tpl in LEGACY_P08:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("P08")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "P08 new questions are Cat-I only")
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
            expected = FORMULAS[tpl](lambda lead, back=False: _read(lead, stem, back), stem)
            keyed = [o for o in q["options"] if o["id"] in q["key"]["correct"]]
            self.assertEqual(len(keyed), 1, q["id"])
            self.assertEqual(sp.simplify(_parse_value(keyed[0]["latex"]) - expected), 0,
                             f"{q['id']}: key {keyed[0]['latex']} != {expected}")
        self.assertEqual(seen, set(FORMULAS))
        self.assertEqual({tpl for _, tpl in unit_classes("P08")[4:]} - seen, TEXT_TEMPLATES)

    def test_source_paper_anchors(self):
        """The SPEC computes reproduce hand-checked results of the cited papers."""
        F = sp.Rational
        g = 10
        cases = [
            ("flu_barometer_lift", {"h": 10, "way": "downwards", "acc": 5, "g": g}, 20),        # JELET 2026 Q52, hg/(g-f)
            ("flu_series_tubes", {"k": 2, "q": 2}, 8),                                          # JELET 2026 Q49
            ("flu_two_liquid_cylinder", {"r1": 1, "r2": 3, "L": 1, "y": F(1, 2)}, 2),           # JELET 2025 q056, {1+(n-1)p}rho
            ("flu_sinking_acceleration", {"s": 4, "g": g}, F(15, 2)),                           # JELET 2025 q048, g(1-1/rho)
            ("flu_float_oscillation", {"H": 100, "rb": 1, "rl": 4, "g": g}, 2 * sp.sqrt(10)),   # JELET 2024 q056
            ("flu_heat_rate", {"r1": 1, "r2": 2, "H": 1}, 32),                                  # JELET 2022 q052, R^5
            ("flu_hose_holes", {"v": 50, "S": 30, "n": 10, "s": 15}, 10),                       # JEE 2026
            ("flu_submerged_height", {"H": 8, "rb": 600, "rl": 900}, F(16, 3)),                 # JEE 2026
            ("flu_bernoulli_drop", {"rho": 600, "v": 10, "A1": 1, "A2": F(1, 5)}, 72),          # JEE 2026
            ("flu_bubble_viscosity", {"d": 2, "rho": 2000, "v": F(1, 2), "g": g}, F(80, 9)),    # JEE 2026, 8.8 poise
            ("flu_jet_range", {"S": 105, "H": 105, "y": 70}, 140 * sp.sqrt(2)),                 # JEE 2026
            ("flu_connected_vessels", {"S": 2, "h1": 10, "h2": 6, "rho": 1000, "g": g}, 80),    # JEE 2025
            ("flu_loaded_tank", {"S": F(1, 2), "M": 50, "h": 70, "rho": 1000, "g": g}, 4),      # JEE 2025
            ("flu_loaded_tank", {"S": F(1, 2), "M": 25, "h": 40, "rho": 1000, "g": g}, 3),      # JEE 2022
            ("flu_lift_work", {"s1": 6, "s2": 1500, "F": 100, "d": 20}, 5000),                  # JEE 2025
            ("flu_rod_balance", {"e": 10, "x": 2, "m": 200, "y": 25, "f": 50, "rho": 1}, 3000),  # JEE 2025
            ("flu_lift_pressure", {"M": 5000, "S": 250, "g": g}, 2000),                         # JEE 2023
            ("flu_tank_level_rate", {"S": 750, "s": 500, "v": 30}, 2),                          # JEE 2023
            ("flu_fall_height", {"r": F(1, 10), "rb": 10**4, "rl": 1000, "eta": F(1, 10**5), "g": g}, 20000),  # JEE 2022 (mm)
            ("flu_press_diameter", {"M": 100, "k": 4, "q": 4}, 25600),                          # JEE 2021
            ("flu_max_load", {"e": 50, "rho": 1000, "f": 30}, F(175, 2)),                       # JEE 2019
            ("flu_mesh_pressure", {"f1": 50, "f2": 25, "f3": 25}, F(3, 4)),                     # JEE 2019
            ("flu_steady_level", {"Q": 100, "s": 1, "g": 980}, F(250, 49)),                     # JEE 2019, 5.1 cm
            ("flu_reynolds_flow", {"r": 5, "Q": F(5000, 3), "rho": 1000, "eta": 1}, F(200000, 3)),  # JEE 2019, order 10^4
        ]
        cases = [(t, {k: x if isinstance(x, str) else sp.sympify(x) for k, x in p.items()}, e) for t, p, e in cases]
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
        for cls, tpl in unit_classes("P08")[4:]:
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
        for cls, tpl in unit_classes("P08")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (68, 9))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # each edit removes one fact that the SPEC must read from the stem
        rejected("flu_barometer_lift", re.sub(r"\\text\{\w+wards\}", "", first["flu_barometer_lift"]))
        rejected("flu_base_force", first["flu_base_force"].replace("open to the atmosphere", "closed at the top"))
        rejected("flu_terminal_speed", first["flu_terminal_speed"].replace("Stokes' law holds", ""))
        rejected("flu_statement_pair", first["flu_statement_pair"].replace("Statement II:", ""))

    def _still_verifies(self, q, stem):
        try:
            return _extract_params(SPECS[_tpl_of(q)], stem) is not None and \
                _derive(dict(q, stemLatex=stem), _tpl_of(q)) == q["key"]["correct"]
        except (AssertionError, KeyError, ZeroDivisionError):
            return False

    def test_specs_read_the_facts_that_select_the_law(self):
        """Changing a printed fact must break the key of EVERY shipped item of
        the template (rejected stem or other value)."""
        edits = [
            ("flu_viscosity_from_ball", "diameter", "radius"), ("flu_bubble_viscosity", "diameter", "radius"),
            ("flu_bubble_viscosity", "(in poise)", "(in Pa s)"), ("flu_terminal_speed", "radius", "diameter"),
            ("flu_reynolds_flow", "based on the diameter", "based on the radius"),
            ("flu_critical_speed", "diameter", "radius"), ("flu_press_diameter", "diameter", "area"),
            ("flu_two_holes", "radius", "area"), ("flu_series_tubes", "its radius", "its area"),
            ("flu_heat_rate", "same material", "same mass"), ("flu_same_mass", "same mass", "same density"),
            ("flu_terminal_scaling", "same metal", "same mass"),
            ("flu_same_mass", "of negligible density", "of the same density"),
            ("flu_jet_force", "does not rebound", "rebounds with the same speed"),
            ("flu_wing_percent", "mean of", "sum of"), ("flu_valve_gauge", "horizontal", "vertical"),
            ("flu_float_two_liquids", "In another liquid", "In water"),
            ("flu_max_load", "$ of its volume under water", "$ of its volume above water"),
            ("flu_oil_layer", "just covers the top", "covers half"),
            ("flu_pipe_flow_scaling", "is kept the same", "is doubled"),
            ("flu_hollow_sphere", "outer radius", "outer diameter"),
            ("flu_ice_melts", "melted", "frozen"),
        ]
        for tpl, old, new in edits:
            for q in self.bank["questions"]:
                if _tpl_of(q) != tpl:
                    continue
                stem = q["stemLatex"].replace(old, new)
                self.assertNotEqual(stem, q["stemLatex"], f"{q['id']}: {old!r} not printed")
                self.assertFalse(self._still_verifies(q, stem), f"{q['id']} still verifies with {old!r} -> {new!r}")

    def test_every_printed_number_matters(self):
        """Treble each printed number of a numeric item in turn: the key must
        change or the stem be rejected, so no printed datum is ignored."""
        number = re.compile(r"(?<![\d.^_{])\d+(?:\.\d+)?")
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

    def test_variable_density_exponents_must_match(self):
        """The r^n/R^n law: changing only the R exponent must reject."""
        for q in self.bank["questions"]:
            if _tpl_of(q) != "flu_variable_density":
                continue
            mutated = re.sub(r"R\^\{(\d+)\}", lambda m: "R^{%d}" % (int(m.group(1)) + 1), q["stemLatex"], count=1)
            self.assertNotEqual(mutated, q["stemLatex"], q["id"])
            self.assertFalse(self._still_verifies(q, mutated), q["id"])

    def test_graph_shape_only_one_true_description(self):
        """Step-8 MAJOR guard: v_t against eta is a rectangular hyperbola,
        which also falls ever more slowly towards zero; the judge rejects
        any draw offering both descriptions."""
        p = {"yy": "the terminal speed", "xx": "the coefficient of viscosity of the liquid"}
        both = [{"id": "A", "latex": r"\text{a rectangular hyperbola}"},
                {"id": "B", "latex": r"\text{a curve that falls ever more slowly towards zero}"}]
        with self.assertRaises(AssertionError):
            _p08_graph_judge(p, both)
        self.assertEqual(_p08_graph_judge(p, both[:1]), r"\text{a rectangular hyperbola}")

    def test_scope_and_study_pack_values(self):
        """No surface-tension item, and no worked example or study-pack MCQ
        value repeated."""
        pack = ("2 \\to 1", "$5\\,\\text{m}$ below the surface")
        for q in self.bank["questions"]:
            stem = q["stemLatex"]
            self.assertNotRegex(stem, r"(?i)capillar|contact angle|soap|surface energy")
            for text in pack:
                self.assertNotIn(text, stem, q["id"])
            if _tpl_of(q) == "flu_drops_coalesce":
                self.assertFalse(stem.startswith("$8$") and "$2\\," in stem, q["id"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
