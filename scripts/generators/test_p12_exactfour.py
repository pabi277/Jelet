"""Regression checks for the Phase-20 P12 exact-four Reflection of Light bank.

Run: python scripts/generators/test_p12_exactfour.py

The 4 legacy templates and 24 new Reflection templates each emit exactly
four questions (28 * 4 = 112). The first four legacy draws retain their shipped
IDs and payloads; retired legacy slots are never reused.
Every new answer is re-derived from its own printed stem through the SPEC, and a
second code path re-derives every numeric key here from an explicit closed form.
That guard catches a slip made in one place; it cannot detect a wrong law shared
by all three, so the source anchors (study-pack worked values, since no JELET
paper in the repo tags P12) and the reviewer's physics check remain necessary.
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
                                    _p12_convex_nature_judge, _p12_lateral_judge,
                                    _p12_parallel_judge, _p12_water_judge)

ROOT = Path(__file__).resolve().parents[2]
LEGACY_P12 = ["plane_mirror_distance", "inclined_mirrors", "spherical_mirror_v", "spherical_mirror_mag"]
RETAINED_LEGACY_SEEDS = {
    "plane_mirror_distance": [10000, 10100, 10200, 10301],
    "inclined_mirrors": [11000, 11100, 11200, 11301],
    "spherical_mirror_v": [12001, 12100, 12200, 12301],
    "spherical_mirror_mag": [13000, 13100, 13201, 13300],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-P12-q001": "3084a239e7d6cb5f693bd62a2f702b10714b41b66674fd79a184300a27570a05",
    "unlim-P12-q002": "8809a5bca3938f477bab70111d54a772618a7d7a4bd5cea557e8f48835218437",
    "unlim-P12-q003": "01c1bb93f23f267289cdfb9eb062cffbe86b5aa2ecad3659677a46e882fa6801",
    "unlim-P12-q004": "00753e891fa5528d97b5de40774826a87a7c63f68ccb470460aa9df45b41aeaa",
    "unlim-P12-q011": "f5f4fcbdbc6e96c15ea357e3d7bfa6c66cea8665e1c894138aa87ab797c721cb",
    "unlim-P12-q012": "02f8b6032e838dd37e7dd49aed3caa0914b0e9b00bfb717f5914451b582ab5bd",
    "unlim-P12-q013": "7f9166393eff7438d2079563d30cb641a3b2cdf2e5aad233413ba683708f490d",
    "unlim-P12-q014": "5ecc5e48356cf3adc981c8d57573cc2d093015a122c3594f35260b2a7f49e67a",
    "unlim-P12-q021": "209aafcd377d8174147eb50b11c6ef1f1becd5e7b7aff8b1401dd8b36f3bc8a2",
    "unlim-P12-q022": "276fdc7818983974f7b35628faaf7efa0c74d592f97f5ee29a6030a64895b04d",
    "unlim-P12-q023": "3adf8cb35bc4abfe4256f6dc84644137d0e55b8f8bd7a99c0fa71e0e529d9c36",
    "unlim-P12-q024": "b5e090403a4d3ee9d3bea0e6759e69b2caac20a37ea68b61a55b1d86a9f18c34",
    "unlim-P12-q031": "1aac627ccfd890dd7a5d127eb7c24138581e213081e56c490e199d81017001ac",
    "unlim-P12-q032": "df696a89c3dd45c81e344e2455a9b23a15965b181ecfbc4318c8b2c80e19060f",
    "unlim-P12-q033": "d6556c937911dc13f48068f3421aabd00d9330964b58d5715456486d1fe11d46",
    "unlim-P12-q034": "6bd373d79801bb4b57ec9f60e1806ddf75db628cfc3d62617d6246cc43854500",
}
REMOVED_LEGACY_IDS = {
    f"unlim-P12-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")
# LaTeX commands whose leading backslash must be doubled in source, i.e. the
# template must print ONE runtime backslash per command, never a raw tab/newline
# produced by a collapsed escape (`\t` = tab, `\c` = non-escape).
BS = chr(92)
LATEX_COMMANDS = (BS + "dfrac", BS + "frac", BS + "left", BS + "right", BS + "sqrt", BS + "text",
                  BS + "times", BS + "cdot", BS + "theta", BS + "alpha", BS + "beta", BS + "lambda",
                  BS + "mathrm", BS + "tan", BS + "Delta", BS + "circ", BS + "mu", BS + "eta", BS + "vec",
                  BS + "ln", BS + "rho", BS + "sigma", BS + "nu", BS + "gamma", BS + "varepsilon", BS + "pi",
                  BS + "lfloor", BS + "rfloor")

TEXT_TEMPLATES = {"tx_parallel_mirror_images", "tx_lateral_inversion",
                  "tx_mirror_in_water", "tx_convex_image_nature"}


def _read(lead: str, stem: str, back: bool = False):
    """The printed number that follows `lead` (or, with back, the last one before
    it): integer, decimal or \dfrac{a}{b}, exactly. `^` means the start."""
    if back:
        toks = [t for t in re.findall(r"[\d.]+", stem[:stem.index(lead)]) if any(c.isdigit() for c in t)]
        return sp.Rational(toks[-1])
    pat = r"^\$" if lead == "^" else re.escape(lead)
    m = re.search(pat + r"(?:\\dfrac\{(\d+)\}\{(\d+)\}|(\d+(?:\.\d+)?))", stem)
    assert m, f"no number after {lead!r} in {stem}"
    return sp.Rational(int(m.group(1)), int(m.group(2))) if m.group(1) else sp.Rational(m.group(3))


# Closed forms on the printed numbers, written out without looking at the
# emitter: v(lead) is the number printed after `lead`.
FORMULAS = {
    "tx_plane_deviation": lambda v, s: 180 - 2 * v("angle of incidence $i = "),
    "tx_grazing_reflection_angle": lambda v, s: 90 - v("making an angle of $"),
    "tx_mirror_rotation": lambda v, s: 2 * v("turned through $"),
    "tx_image_approach_speed": lambda v, s: 2 * v("steady $"),
    "tx_moving_mirror_image_speed": lambda v, s: v("object itself moves toward the mirror at $")
                                                + 2 * v("advances toward an approaching object at $"),
    "tx_min_mirror_height": lambda v, s: v("by a $") / 2,
    "tx_two_mirror_deviation": lambda v, s: 360 - 2 * v(BS + "theta = "),
    "tx_inclined_images_odd": lambda v, s: sp.Integer(360) // v(BS + "theta = "),
    "tx_inclined_images_noninteger": lambda v, s: sp.Integer(int(sp.floor(360 / v(BS + "theta = ")))),
    "tx_mirror_angle_from_images": lambda v, s: sp.Rational(360, 1) / (v("exactly $") + 1),
    "tx_focal_from_radius": lambda v, s: v("spherical mirror is $R = ") / 2,
    "tx_convex_image_distance": lambda v, s: v("focal length $") * v("placed $") / (v("focal length $") + v("placed $")),
    "tx_convex_magnification": lambda v, s: v("focal length $") / (v("focal length $") + v("placed $")),
    "tx_concave_signed_image_distance": lambda v, s: -(v("focal length $f = -") * v("placed at $u = -")
                                                         / (v("placed at $u = -") - v("focal length $f = -"))),
    "tx_concave_signed_magnification": lambda v, s: -v("magnitude $|f| = ") / (v("distance magnitude $|u| = ") - v("magnitude $|f| = ")),
    "tx_concave_inside_focus_distance": lambda v, s: v("focal length $") * v("placed $") / (v("focal length $") - v("placed $")),
    "tx_concave_between_magnification": lambda v, s: v("focal length $") / (v("placed $") - v("focal length $")),
    "tx_concave_at_centre_distance": lambda v, s: 2 * v("focal length $"),
    "tx_image_height": lambda v, s: v("object $") * v("focal length $") / (v("stands $") - v("focal length $")),
    "tx_object_distance_from_image": lambda v, s: v("focal length $") * v("real image $")
                                                  / (v("real image $") - v("focal length $")),
}


def _tpl_of(q: dict) -> str:
    return q["key"]["sourceRef"].split("generator ")[1].split(" (")[0]


def _text_shape(latex: str) -> str:
    """Coarse visual shape of a text-template option: percent, fraction,
    integer, decimal or free text."""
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


class P12ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-P12.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-P12.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("P12", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("P12"), set(LEGACY_P12))
        entries = unit_classes("P12")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_P12)
        self.assertEqual(len(entries), 28)
        self.assertEqual(len({tpl for _, tpl in entries}), 28)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 28)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-P12-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-P12-q{i:03d}" for i in range(41, 137)]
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
        for tpl in LEGACY_P12:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("P12")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "P12 new questions are Cat-I only")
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
        self.assertEqual({tpl for _, tpl in unit_classes("P12")[4:]} - seen, TEXT_TEMPLATES)

    def test_source_anchors(self):
        """The SPEC computes reproduce hand-checked results: study-pack worked
        values (PRD01 micro-check i=40 -> 100 deg, PRD06 mirror rotation
        5 -> 10 deg, PRD04 concave f=-20/u=-30 -> v=-60, m=-2, EX01 moving
        mirror a=4/b=1 -> image speed 6 m/s) and textbook position-table
        values. Anchors may use pack numbers; the shipped pools may not
        (see test_no_pack_rows_or_stems)."""
        F = sp.Rational
        cases = [
            ("tx_plane_deviation", {"i": 40}, 100),                 # PRD01 micro-check
            ("tx_plane_deviation", {"i": 0 + 30}, 120),
            ("tx_grazing_reflection_angle", {"ts": 30}, 60),
            ("tx_mirror_rotation", {"th": 5}, 10),                  # PRD06 micro-check
            ("tx_image_approach_speed", {"v": F(3, 2)}, 3),          # pack MCQ01 numbers
            ("tx_moving_mirror_image_speed", {"a": 4, "b": 1}, 6),   # EX01 (ground speed)
            ("tx_min_mirror_height", {"H": 180, "d": 300}, 90),      # pack MCQ10 numbers
            ("tx_two_mirror_deviation", {"th": 120}, 120),   # two-mirror turn 240 deg
            ("tx_two_mirror_deviation", {"th": 150}, 60),
            ("tx_two_mirror_deviation", {"th": 100}, 160),
            ("tx_inclined_images_odd", {"th": 72}, 5),
            ("tx_inclined_images_odd", {"th": 120}, 3),
            ("tx_inclined_images_noninteger", {"th": 50}, 7),        # pack MCQ03 numbers
            ("tx_mirror_angle_from_images", {"n": 5, "int360": 1}, 60),
            ("tx_mirror_angle_from_images", {"n": 3, "int360": 1}, 90),
            ("tx_focal_from_radius", {"R": 40}, 20),                 # pack MCQ07 numbers
            ("tx_convex_image_distance", {"f": 20, "u": 20}, 10),    # PRD05 micro-check
            ("tx_convex_magnification", {"f": 20, "u": 20}, F(1, 2)),
            ("tx_concave_signed_image_distance", {"f": -20, "u": -30}, -60),  # PRD04 micro-check
            ("tx_concave_signed_magnification", {"f": 20, "u": 30}, -2),
            ("tx_concave_signed_magnification", {"f": 20, "u": 50}, F(-2, 3)),
            ("tx_concave_inside_focus_distance", {"f": 20, "u": 10}, 20),
            ("tx_concave_between_magnification", {"f": 20, "u": 30}, 2),
            ("tx_concave_at_centre_distance", {"f": 20}, 40),
            ("tx_image_height", {"h": 6, "f": 20, "u": 50}, 4),
            ("tx_object_distance_from_image", {"f": 20, "v": 60}, 30),
        ]
        cases = [(t, {k: x if isinstance(x, str) else sp.sympify(x) for k, x in p.items()}, e)
                 for t, p, e in cases if e is not None]
        for tpl, params, expected in cases:
            self.assertEqual(sp.simplify(SPECS[tpl]["compute"](params) - sp.sympify(expected)), 0, tpl)
        # text judges on pack-shaped asks (SF12 immersion, PRD05 convex nature)
        self.assertEqual(_p12_water_judge(
            {"ask": "When a concave mirror is placed wholly beneath the surface of water, its focal length there, as compared with in air, is"}, []),
            BS + "text{unchanged}")                                  # pack MCQ08 fact
        self.assertEqual(_p12_convex_nature_judge(
            {"ask": "For any real object position, the image given by a convex mirror is"}, []),
            BS + "text{virtual, upright and diminished}")
        self.assertEqual(_p12_parallel_judge(
            {"ask": "Two plane mirrors face each other in parallel, and a point object is placed between them. The number of images formed altogether is"}, []),
            BS + "text{infinitely many}")
        self.assertEqual(_p12_lateral_judge(
            {"ask": "An arrow pointing toward the right is placed before a vertical plane mirror. Its image arrow points"}, []),
            BS + "text{to the left}")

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
        """A collapsed escape would ship a tab or a doubled backslash; assert
        every expected command still appears with exactly one runtime
        backslash and that no tab character leaked."""
        for q in self.bank["questions"]:
            stem = q["stemLatex"]
            self.assertNotIn("\t", stem, f"{q['id']}: tab character in stem")
            for cmd in LATEX_COMMANDS:
                self.assertNotIn(BS + cmd, stem, f"{q['id']}: doubled {cmd}")
            for bad in ("+ -", "- -", "+-", "--"):
                self.assertNotIn(bad, stem, f"{q['id']}: signs {bad}")

    def test_multiseed_stress(self):
        """200/200 seeds must generate and SPEC-derive for every new template
        (Step-8 MAJOR 2 in P10: tolerant counts hid templates that threw on
        15-38% of seeds)."""
        for cls, tpl in unit_classes("P12")[4:]:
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
                    for bad in ("+ -", "- -", "+-", "--", BS + BS):
                        self.assertNotIn(bad, text, f"{tpl} seed={seed}: {text}")
            self.assertEqual(failures, [], f"{tpl}: {len(failures)}/200 seeds failed, first: {failures[:3]}")
            self.assertGreaterEqual(len(stems), 4, tpl)

    def test_every_pool_row_is_reachable(self):
        """Every pool row of every table-driven new template must generate a
        SPEC-derivable item for some shuffle seed."""
        import generators.units.P12 as P12
        for cls, tpl in unit_classes("P12")[4:]:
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
        _p12_options prunes such candidates scale-relatively, candidates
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

    def test_positive_quantities_have_positive_options(self):
        """Distances, heights, speeds, counts and angles are positive; only
        the two Cartesian-signed templates may offer negative options."""
        signed = {"tx_concave_signed_image_distance", "tx_concave_signed_magnification"}
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            if tpl in TEXT_TEMPLATES or tpl in signed:
                continue
            for o in q["options"]:
                v = _parse_value(o["latex"])
                self.assertGreater(v, 0, f"{q['id']} ({tpl}): non-positive option {o['latex']}")

    def test_solution_text_has_no_placeholder_or_python_leaks(self):
        leak = re.compile(r"(?<![\^_])\{([a-z])\}")
        # unit symbols inside \text{...} and plain numerators / denominators; any
        # other single letter in braces would be an f-string leak.
        allowed = {"d", "f", "g", "h", "m", "r", "s", "u", "v"}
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
        """P12 has no Tier-1 type in the in-repo corpus (zero JELET papers tag
        P12); every new template must therefore be Tier-2 tagged, and no
        docstring may claim a JELET year."""
        t1 = t2 = 0
        for cls, tpl in unit_classes("P12")[4:]:
            doc = inspect.getdoc(cls) or ""
            if doc.startswith("Tier 1 — "):
                if "JELET" in doc:
                    self.assertRegex(doc, r"\b20\d{2}\b", f"{tpl}: {doc}")
                t1 += 1
            elif doc.startswith("Tier 2 — "):
                t2 += 1
            else:
                self.fail(f"{tpl} missing tier tag")
        self.assertEqual((t1, t2), (0, 24))

    def test_verify_bank_rejects_tampered_stems(self):
        first = {}
        for q in self.bank["questions"][16:]:
            first.setdefault(_tpl_of(q), q["stemLatex"])

        def rejected(tpl, mutated):
            self.assertNotEqual(mutated, first[tpl])
            self.assertIsNone(_extract_params(SPECS[tpl], mutated), mutated)

        # each edit removes one printed fact that the SPEC must read
        rejected("tx_plane_deviation", first["tx_plane_deviation"].replace("$i = ", "$j = "))
        rejected("tx_grazing_reflection_angle", first["tx_grazing_reflection_angle"].replace("with the mirror surface", "with the mirror line"))
        rejected("tx_mirror_rotation", first["tx_mirror_rotation"].replace("turned through $", "turned through "))
        rejected("tx_image_approach_speed", first["tx_image_approach_speed"].replace("steady $", "steady "))
        rejected("tx_moving_mirror_image_speed", first["tx_moving_mirror_image_speed"].replace("advances toward an approaching object", "retreats from an approaching object"))
        rejected("tx_min_mirror_height", first["tx_min_mirror_height"].replace("standing $", "standing "))
        rejected("tx_two_mirror_deviation", first["tx_two_mirror_deviation"].replace(BS + "theta = ", BS + "Theta = "))
        rejected("tx_inclined_images_odd", first["tx_inclined_images_odd"].replace(BS + "theta = ", BS + "Theta = "))
        rejected("tx_inclined_images_noninteger", first["tx_inclined_images_noninteger"].replace(BS + "theta = ", BS + "Theta = "))
        rejected("tx_mirror_angle_from_images", first["tx_mirror_angle_from_images"].replace("exactly $", "exactly "))
        rejected("tx_focal_from_radius", first["tx_focal_from_radius"].replace("spherical mirror is $R = ", "spherical mirror is $Rr = "))
        rejected("tx_convex_image_distance", first["tx_convex_image_distance"].replace("convex mirror", "concave mirror"))
        rejected("tx_convex_magnification", first["tx_convex_magnification"].replace("convex mirror", "concave mirror"))
        rejected("tx_concave_signed_image_distance", first["tx_concave_signed_image_distance"].replace("$f = -", "$f = "))
        rejected("tx_concave_signed_magnification", first["tx_concave_signed_magnification"].replace("magnitude $", "magnitude "))
        rejected("tx_concave_inside_focus_distance", first["tx_concave_inside_focus_distance"].replace("between the pole and the focus", "between the pole and the centre"))
        rejected("tx_concave_between_magnification", first["tx_concave_between_magnification"].replace("centre of curvature", "center of curvature"))
        rejected("tx_concave_at_centre_distance", first["tx_concave_at_centre_distance"].replace("centre of curvature", "center of curvature"))
        rejected("tx_image_height", first["tx_image_height"].replace(" tall", " high"))
        rejected("tx_object_distance_from_image", first["tx_object_distance_from_image"].replace("forms a real image", "forms a virtual image"))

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
        text_classes = {tpl: cls for cls, tpl in unit_classes("P12") if tpl in TEXT_TEMPLATES}
        exercised = set()
        for q in self.bank["questions"][16:]:
            tpl, stem = _tpl_of(q), q["stemLatex"]
            swapped = None
            if tpl in TEXT_TEMPLATES:
                asks = [r[0] for r in text_classes[tpl].POOL]
                if stem in asks:
                    nxt = asks[(asks.index(stem) + 1) % len(asks)]
                    # a swap only breaks the key if the gold fact changes; the
                    # parallel-mirror rows share one gold, so corrupt the stem
                    # fact itself there (judge must reject unknown asks)
                    judge = SPECS[tpl]["compute"]
                    if judge({"ask": stem}, []) == judge({"ask": nxt}, []):
                        if "parallel" in stem:
                            swapped = stem.replace("parallel", "perpendicular", 1)
                        elif "convex" in stem:
                            swapped = stem.replace("convex", "concave", 1)
                        else:
                            swapped = nxt
                    else:
                        swapped = nxt
            elif tpl == "tx_concave_signed_image_distance":
                swapped = stem.replace("$f = -", "$f = ").replace("$u = -", "$u = ")
            elif tpl in ("tx_convex_image_distance", "tx_convex_magnification"):
                swapped = stem.replace("convex mirror", "concave mirror")
            elif tpl == "tx_object_distance_from_image":
                swapped = stem.replace("forms a real image", "forms a virtual image")
            if swapped is None or swapped == stem:
                continue
            exercised.add(tpl)
            self.assertFalse(self._still_verifies(q, swapped), f"{q['id']} ({tpl}) survived fact swap: {swapped}")
        self.assertEqual(exercised, TEXT_TEMPLATES | {
            "tx_concave_signed_image_distance", "tx_convex_image_distance",
            "tx_convex_magnification", "tx_object_distance_from_image"})

    def test_every_printed_number_matters(self):
        """Treble each printed number of a numeric item in turn: the key must
        change or the stem be rejected, so no printed datum is ignored.
        Sole exception: the standing distance in tx_min_mirror_height is a
        deliberate decoy (the H/2 result is distance-independent) — trebling
        it must leave the item verifying, and that inertness is asserted."""
        number = re.compile(r"(?<![\d.^_{])(?<!\{-)\d+(?:\.\d+)?(?!\d)(?!\^\{)")
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            if tpl in TEXT_TEMPLATES:
                continue
            stem = q["stemLatex"]
            spots = list(number.finditer(stem))
            self.assertTrue(spots, q["id"])
            if tpl == "tx_min_mirror_height":
                self.assertEqual(len(spots), 2, q["id"])  # H data, d decoy
                decoy = spots[1]
            else:
                decoy = None
            for m in spots:
                if decoy is not None and m is decoy:
                    mutated = stem[:m.start()] + "999" + stem[m.end():]
                    self.assertTrue(self._still_verifies(q, mutated),
                                    f"{q['id']}: distance decoy stopped verifying: {mutated}")
                    continue
                other = "7" if float(m.group()) == 0 else f"{float(m.group()) * 3:g}"
                mutated = stem[:m.start()] + other + stem[m.end():]
                self.assertFalse(self._still_verifies(q, mutated), f"{q['id']}: {m.group()} ignored in {mutated}")

    def test_no_pack_rows_or_stems(self):
        """Guardrails: the pools must not reproduce the study-pack self-test
        rows (MCQ01-MCQ10) or worked examples (EX01/EX02), and no pack stem
        text may recur as a shipped stem."""
        import generators.units.P12 as P12
        dev = {r[0] for r in P12.P12PlaneDeviation.POOL}
        self.assertNotIn(40, dev)                                            # pack MCQ04 (i=40)
        rot = {r[0] for r in P12.P12MirrorRotation.POOL}
        self.assertNotIn(5, rot)                                             # pack MCQ09 (5 deg)
        app = {r[0] for r in P12.P12ImageApproachSpeed.POOL}
        self.assertNotIn("1.5", app)                                         # pack MCQ01 (1.5 m/s)
        mov = {r for r in P12.P12MovingMirrorImageSpeed.POOL}
        self.assertNotIn((4, 1), mov)                                        # pack EX01 (a=4, b=1)
        heights = {r[0] for r in P12.P12MinMirrorHeight.POOL}
        self.assertNotIn(180, heights)                                       # pack MCQ10 (180 cm)
        radii = {r[0] for r in P12.P12FocalFromRadius.POOL}
        self.assertNotIn(40, radii)                                          # pack MCQ07 (R=40)
        self.assertNotIn((20, 20), set(P12.P12ConvexImageDistance.POOL))     # pack MCQ06/PRD05
        self.assertNotIn((20, 20), set(P12.P12ConvexMagnification.POOL))
        nonint = {r[0] for r in P12.P12InclinedImagesNoninteger.POOL}
        self.assertNotIn(50, nonint)                                         # pack MCQ03 (theta=50)
        self.assertNotIn((20, 60), set(P12.P12ObjectDistanceFromImage.POOL))  # pack MCQ05 triple (f,u,v)=(20,30,60)
        for row in P12.P12MirrorInWater.POOL:
            self.assertNotIn("40 cm", row[0])                                # pack MCQ07 radius inside statement row
        odd_thetas = [re.search(BS + BS + "theta = (" + BS + "d+)", q["stemLatex"]).group(1)
                      for q in self.bank["questions"] if _tpl_of(q) == "tx_inclined_images_odd"]
        self.assertEqual(len(set(odd_thetas)), 4, odd_thetas)                # Step-8 M7: no theta shipped twice
        pack = json.loads((ROOT / "_data/units/P12.json").read_text())
        pack_stems = {m["stemLatex"] for m in pack["studyPack"]["mcqSelfTest"]}
        pack_stems |= {e["problemLatex"] for e in pack["workedExamples"]}
        for q in self.bank["questions"]:
            self.assertNotIn(q["stemLatex"], pack_stems, q["id"])
            self.assertNotIn("walks toward a stationary plane mirror at $1.5", q["stemLatex"], q["id"])
            self.assertFalse("$4" + BS + ",\\text{m/s}$ while the mirror itself" in q["stemLatex"] and "toward the object at $1" + BS + ",\\text{m/s}$" in q["stemLatex"], q["id"] + " EX01 row reproduced")


if __name__ == "__main__":
    unittest.main(verbosity=2)
