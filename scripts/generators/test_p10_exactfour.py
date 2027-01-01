"""Regression checks for the Phase-20 P10 exact-four Transmission of Heat bank.

Run: python scripts/generators/test_p10_exactfour.py

The 4 legacy templates and 24 new Transmission of Heat templates each emit exactly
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
from generators.verify_bank import SPECS, _extract_params, _norm_txt, _parse_value, _p10_graph_judge

ROOT = Path(__file__).resolve().parents[2]
LEGACY_P10 = ["stefan_boltzmann", "newton_cooling", "conduction_rate", "compound_bar"]
RETAINED_LEGACY_SEEDS = {
    "stefan_boltzmann": [15000, 15100, 15200, 15300],
    "newton_cooling": [16000, 16100, 16200, 16301],
    "conduction_rate": [17000, 17100, 17200, 17300],
    "compound_bar": [18000, 18103, 18202, 18301],
}
RETAINED_LEGACY_SHA256 = {
    "unlim-P10-q001": "a076abe92fa66d2c87e8277ebc4c2581a793e6c174c3764ab563a8ed18dc8bfa",
    "unlim-P10-q002": "54b793b7ec2f059a48e27b28f04d74c9e4b46d3cd007c7e139a5c23ef1ee3d43",
    "unlim-P10-q003": "5e60c98b5d6e5f0142ea8c2fb3c6f18d55f6256bc97d83308ec29b6f944ebebb",
    "unlim-P10-q004": "8a69fa2f9ce0dc808c61770073f24d298c4dbfbf3e0227a2bce3998b0d546423",
    "unlim-P10-q011": "fe2e3e5de04e848a16bf64846d8d80607d89818c96f62317f381694ee43b746a",
    "unlim-P10-q012": "53057fbba5f4d742717e771ae1f0c87f06f68308a4af772f081d59a204438588",
    "unlim-P10-q013": "2b616f959dac85e9173c5b72bc2dade90ae4f277baa587926c4676b05fa40c8c",
    "unlim-P10-q014": "2c580287f1e0c78296b95186f874d20a93d3b0db7324063efd71cd2256d8bd0c",
    "unlim-P10-q021": "ac7430723695b77153ade9639453c63854e62b6ea7aae281e21d311f589e5ede",
    "unlim-P10-q022": "abe3bcc6101fc9736e26972d647b6da8c2acac64a32c7409a803f2cf1c9485b8",
    "unlim-P10-q023": "cc7f7a933f7df9d6d2e51b1f74951b9f10c10cd1cd80130f6052bbcad118f8e1",
    "unlim-P10-q024": "a0f73ab875ae7c650e7cfd9dbde65d7d9d3ffec204637da0c949b1c3322e77d3",
    "unlim-P10-q031": "f62fdcae9a1556489fdd5cc9612305115d1efc3ad782258be524cffeeae57e93",
    "unlim-P10-q032": "e4655783006ba9e9c37f421ba1cad7cf094efdc9626f116a0f2e2bda42a751aa",
    "unlim-P10-q033": "cd717ba80f6c743040ce29fd13d8bd41a419031ae2b5cafc6bceb1e4764a48f0",
    "unlim-P10-q034": "4ebe59b4384c83e15cd32753d4b05ac47fb04870c0568289147d6664f105d04f",
}
REMOVED_LEGACY_IDS = {
    f"unlim-P10-q{i:03d}" for start in (5, 15, 25, 35) for i in range(start, start + 6)
}
FLOAT_OPTION = re.compile(r"\d\.\d{3,}")
# LaTeX commands whose leading backslash must be doubled in source, i.e. the
# template must print ONE runtime backslash per command, never a raw tab/newline
# produced by a collapsed escape (`\t` = tab, `\c` = non-escape).
LATEX_COMMANDS = ("\\dfrac", "\\frac", "\\left", "\\right", "\\sqrt", "\\text",
                  "\\times", "\\cdot", "\\theta", "\\alpha", "\\beta", "\\lambda",
                  "\\mathrm", "\\tan", "\\Delta", "\\circ", "\\mu", "\\eta", "\\vec",
                  "\\ln", "\\rho", "\\sigma", "\\nu", "\\gamma", "\\varepsilon", "\\pi")


TEXT_TEMPLATES = {"tx_conductivity_concept", "tx_kirchhoff_concept", "tx_graph_shape",
                  "tx_statement_pair", "tx_assertion_reason"}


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


def _junction(s):
    la = re.findall(r"\$([\d.]+)\\,\\text\{m\}\$ long with cross-section \$([\d.]+)\\,\\text\{cm\}", s)
    ts = re.findall(r"far end is (?:held )?at \$([\d.]+)", s)
    assert len(la) == len(ts) == 3, (la, ts)
    w = [sp.Rational(a) / sp.Rational(l) for l, a in la]
    t = [sp.Rational(x) for x in ts]
    return sum(wi * ti for wi, ti in zip(w, t)) / sum(w)


def _parallel(s):
    dT = _read("temperature difference $", s)
    ks = [sp.Rational(x) for x in re.findall(r"conductivity \$([\d.]+)\\,\\text\{W", s)]
    a_s = [sp.Rational(x) for x in re.findall(r"area \$([\d.]+)\\,\\text\{m\}\^2\$ and length", s)]
    ls = [sp.Rational(x) for x in re.findall(r"length \$([\d.]+)\\,\\text\{m\}\$", s)]
    assert len(ks) == len(a_s) == len(ls) == 2, (ks, a_s, ls)
    return ks[0] * a_s[0] * dT / ls[0] + ks[1] * a_s[1] * dT / ls[1]


def _wien(s):
    bnm = sp.Rational(29, 10) * 10**6        # Wien constant in nm·K
    if "at wavelength" in s:
        return bnm / _read("at wavelength $", s)
    v = _read("is at $", s)
    return bnm / (v + 273) if r"^\circ\text{C}$" in s else bnm / v


# Closed forms on the printed numbers, written out without looking at the
# emitter: v(lead) is the number printed after `lead`.
FORMULAS = {
    "tx_var_k_current": lambda v, s: v("cross-section $") / v("bar is $")
        * (v("$K=") * (v("ends are held at $") - v(". Its thermal conductivity varies", True))
           + v("T$ (in", True) * (v("ends are held at $")**2 - v(". Its thermal conductivity varies", True)**2) / 2),
    "tx_series_unequal": lambda v, s: v("uniform cross-section $") * v("temperature difference of $")
        / (v("first piece is $") / v("thermal conductivity $") + v("second is $") / v("with conductivity $")),
    "tx_junction_temp": lambda v, s: _junction(s),
    "tx_rod_ratio": lambda v, s: v("radii $")**2 * v("and radii", True)
        / (v(". In the steady state", True)**2 * v("lengths $")),
    "tx_wien_peak": lambda v, s: _wien(s),
    "tx_stefan_ratio": lambda v, s: (v("changed to $") / v("black body at $"))**4,
    "tx_newton_time_ratio": lambda v, s: (v(". The time it then takes", True) - v("cool down to $"))
        / (((v("cool from $") - v(". The time it then takes", True))
            / (v("It takes $") * ((v("cool from $") + v(". The time it then takes", True)) / 2 - v("room at $"))))
           * ((v(". The time it then takes", True) + v("cool down to $")) / 2 - v("room at $"))),
    "tx_interface_temp": lambda v, s: (v("conductivity $") * v("slab 1 is held at $")
                                      + v("slab 2 has conductivity $") * v(". In the steady state", True))
        / (v("conductivity $") + v("slab 2 has conductivity $")),
    "tx_net_radiation": lambda v, s: v("emissivity $") * sp.Rational(567, 10**10) * v("area $")
        * (v("is at $")**4 - v("surroundings at $")**4),
    "tx_find_conductivity": lambda v, s: v("heat current of $") * v("thickness $")
        / (v("face area $") * v("differ in temperature by $")),
    "tx_heat_transferred": lambda v, s: v("has conductivity $") * v("face area $") * v("faces are held $")
        / v("thickness $") * v("through it in $") * 60,
    "tx_thermal_resistance": lambda v, s: v("slab is $") / (v("conductivity $") * v("face area $")),
    "tx_parallel_current": lambda v, s: _parallel(s),
    "tx_series_keq": lambda v, s: (2 * v("conductivities $") * v("and $")
                                  / (v("conductivities $") + v("and $")))
        if "in series. The equivalent" in s
        else (v("conductivities $") + v("and $")) / 2,
    "tx_newton_absolute": lambda v, s: v("surroundings at $")
        + (v("Starting at $") - v("surroundings at $")) / 2 ** (v("temperature after $") / v("halves every $")),
    "tx_newton_rate": lambda v, s: (v("It cools from $") - v("to $"))
        / (v(". Its instantaneous rate", True) * ((v("It cools from $") + v("to $")) / 2 - v("surroundings at $")))
        * (v("when it is at $") - v("surroundings at $")),
    "tx_stefan_inverse": lambda v, s: v("radiates $") / (sp.Rational(567, 10**10) * v("area $") * v("at $")**4),
    "tx_stefan_celsius": lambda v, s: v("emissivity $") * sp.Rational(567, 10**10) * v("area $")
        * (v("is at $") + 273)**4,
    "tx_conduction_scaling": lambda v, s: v("heat current of $") * v("area multiplied by $")
        * v("temperature difference multiplied by $") / v("and its end-to-end", True),
}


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


class P10ExactFourRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / "_data/practice-sets/unlimited-P10.json").read_text())
        cls.sols = json.loads(
            (ROOT / "_data/solutions/practice-unlimited-P10.solutions.json").read_text()
        )["solutions"]

    def test_exact_four_and_ids(self):
        self.assertIn("P10", EXACT_FOUR_UNITS)
        self.assertEqual(LEGACY_ID_SLOTS.get("P10"), set(LEGACY_P10))
        entries = unit_classes("P10")
        self.assertEqual([tpl for _, tpl in entries[:4]], LEGACY_P10)
        self.assertEqual(len(entries), 28)
        self.assertEqual(len({tpl for _, tpl in entries}), 28)
        counts = Counter(_tpl_of(q) for q in self.bank["questions"])
        self.assertEqual(len(counts), 28)
        self.assertEqual(set(counts.values()), {4}, dict(counts))
        self.assertEqual(dict(counts), {tpl: 4 for _, tpl in entries})
        ids = [q["id"] for q in self.bank["questions"]]
        retained = [f"unlim-P10-q{i:03d}"
                    for i in (1, 2, 3, 4, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 34)]
        expected_ids = retained + [f"unlim-P10-q{i:03d}" for i in range(41, 137)]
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
        for tpl in LEGACY_P10:
            qs = [q for q in self.bank["questions"] if _tpl_of(q) == tpl]
            seeds = [int(q["key"]["sourceRef"].split("seed=")[1].rstrip(")")) for q in qs]
            self.assertEqual(seeds, RETAINED_LEGACY_SEEDS[tpl], tpl)

    def test_deterministic_rebuild_matches_bank_and_solutions(self):
        rebuilt, solutions = build_unit("P10")
        self.assertEqual(rebuilt, self.bank)
        self.assertEqual(solutions, self.sols)
        self.assertEqual(set(self.sols), {q["id"] for q in self.bank["questions"]})

    def test_all_new_specs_derive_exact_answer(self):
        for q in self.bank["questions"][16:]:
            tpl = _tpl_of(q)
            self.assertEqual(q["category"], 1, "P10 new questions are Cat-I only")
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
        self.assertEqual({tpl for _, tpl in unit_classes("P10")[4:]} - seen, TEXT_TEMPLATES)

    def test_source_paper_anchors(self):
        """The SPEC computes reproduce hand-checked results (JELET item shapes
        with fresh numbers, plus the standard solar/Stefan textbook values)."""
        F = sp.Rational
        cases = [
            ("tx_var_k_current", {"L": 1, "A": F(1, 100), "b": 10, "g": F(1, 10), "T1": 400, "T2": 300}, 45),  # pool anchor row
            ("tx_series_unequal", {"l1": 1, "l2": 2, "k1": 100, "k2": 50, "A": F(1, 100), "dT": 80}, 16),
            ("tx_junction_temp", {"l1": 1, "a1": 10, "t1": 20, "l2": 1, "a2": 20, "t2": 80, "l3": 1, "a3": 10, "t3": 60}, 60),
            ("tx_rod_ratio", {"l1": 2, "l2": 1, "r1": 2, "r2": 1}, 2),
            ("tx_wien_peak", {"v": 5800, "nmform": 0, "Cform": 0}, 500),       # solar surface
            ("tx_wien_peak", {"v": 5527, "nmform": 0, "Cform": 1}, 500),       # 5527 C = 5800 K
            ("tx_wien_peak", {"v": 500, "nmform": 1, "Cform": 0}, 5800),
            ("tx_stefan_ratio", {"T1": 300, "T2": 600}, 16),
            ("tx_newton_time_ratio", {"T0": 20, "Ta": 70, "Tb": 50, "Tc": 30, "t1": 4}, 8),
            ("tx_interface_temp", {"k1": 400, "k2": 100, "t1": 100, "t2": 0}, 80),
            ("tx_net_radiation", {"e": 1, "A": 1, "T": 600, "T0": 300}, F(137781, 20)),   # 6889.05 W
            ("tx_find_conductivity", {"L": 1, "A": F(1, 100), "H": 40, "dT": 40}, 100),
            ("tx_heat_transferred", {"k": 100, "A": F(1, 100), "L": 1, "dT": 50, "tmin": 10}, 30000),
            ("tx_thermal_resistance", {"L": 1, "k": 100, "A": F(1, 100)}, 1),
            ("tx_parallel_current", {"dT": 60, "k1": 100, "A1": F(1, 100), "L1": 1, "k2": 50, "A2": F(1, 100), "L2": 1}, 90),
            ("tx_series_keq", {"k1": 50, "k2": 150, "series": 1}, 75),
            ("tx_series_keq", {"k1": 50, "k2": 150, "series": 0}, 100),
            ("tx_newton_absolute", {"T0": 20, "Ti": 70, "tau": 5, "tval": 10}, F(65, 2)),
            ("tx_newton_rate", {"T0": 20, "Ta": 80, "Tb": 60, "t1": 5, "Tstar": 50}, F(12, 5)),
            ("tx_stefan_inverse", {"A": F(1, 2), "T": 300, "P": F(5740875, 100000)}, F(1, 4)),
            ("tx_stefan_celsius", {"t": 27, "e": 1, "A": 1}, F(45927, 100)),      # 459.27 W at 300 K
            ("tx_conduction_scaling", {"H1": 50, "fA": 2, "fL": 2, "fdT": 2}, 100),
        ]
        cases = [(t, {k: x if isinstance(x, str) else sp.sympify(x) for k, x in p.items()}, e) for t, p, e in cases]
        for tpl, params, expected in cases:
            self.assertEqual(sp.simplify(SPECS[tpl]["compute"](params) - expected), 0, tpl)
        self.assertEqual(SPECS["tx_conductivity_concept"]["compute"](
            {"ask": "The SI unit of thermal conductivity is"}, []), r"\mathrm{W\,m^{-1}K^{-1}}")
        self.assertEqual(SPECS["tx_kirchhoff_concept"]["compute"](
            {"ask": "A perfect black body has emissivity exactly"}, []), r"100\%")
        self.assertEqual(SPECS["tx_graph_shape"]["compute"](
            {"yy": "the power radiated by a black body", "xx": "its absolute temperature"}, []),
            r"\text{a curve that rises ever more steeply}")
        self.assertEqual(SPECS["tx_statement_pair"]["compute"](
            {"s1": "Radiated power is proportional to the fourth power of absolute temperature",
             "s2": "The peak wavelength is proportional to absolute temperature"}, []),
            r"\text{I is true but II is false}")
        self.assertEqual(SPECS["tx_assertion_reason"]["compute"](
            {"A": "A body cools faster the larger its excess temperature above the surroundings",
             "R": "Newton's law makes the cooling rate proportional to the excess temperature"}, []),
            r"\text{A and R are true; R explains A}")
        self.assertEqual(SPECS["tx_assertion_reason"]["compute"](
            {"A": "Doubling the absolute temperature of a black body doubles its radiated power",
             "R": "Radiated power varies as the fourth power of absolute temperature"}, []),
            r"\text{A is false but R is true}")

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
        (Step-8 MAJOR 2: the old ok>=12-of-200 tolerance hid templates that
        threw on 15-38% of seeds)."""
        for cls, tpl in unit_classes("P10")[4:]:
            failures, stems = [], set()
            for seed in range(97000, 97200):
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
        SPEC-derivable item for some shuffle seed (Step-8 MAJOR 2: whole rows
        were unreachable under the <=2-decimals option filter)."""
        import generators.units.P10 as P10
        for cls, tpl in unit_classes("P10")[4:]:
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
        among the options (Step-8 delta MINOR: q073's fraction key between
        three integers; Step-8 delta-2 MINOR: q119's integer key 1 between
        three fractions, hidden because this guard skipped TEXT_TEMPLATES —
        the text branch below now covers those templates too)."""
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
        (Step-8 delta-2 MAJOR: with the <=2-decimal filter dropped, exact
        stacked fractions with denominators >10^4 and magnitudes orders of
        magnitude away from the key shipped in q089-q092 and q113-q116;
        _p10_options now prunes such candidates scale-relatively)."""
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
        for cls, tpl in unit_classes("P10")[4:]:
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
        rejected("tx_statement_pair", first["tx_statement_pair"].replace("Statement II:", ""))
        rejected("tx_assertion_reason", first["tx_assertion_reason"].replace("Reason (R):", ""))
        rejected("tx_interface_temp", first["tx_interface_temp"].replace("conductivity", "resistance"))
        rejected("tx_var_k_current", first["tx_var_k_current"].replace("$K=", "$k="))
        rejected("tx_newton_absolute", first["tx_newton_absolute"].replace("halves every", "doubles every"))

    def _still_verifies(self, q, stem):
        try:
            return _extract_params(SPECS[_tpl_of(q)], stem) is not None and \
                _derive(dict(q, stemLatex=stem), _tpl_of(q)) == q["key"]["correct"]
        except (AssertionError, KeyError, ZeroDivisionError):
            return False

    def test_spec_fact_swaps_break_every_shipped_item(self):
        """Swapping the printed fact that selects the law must break the key
        of every shipped item of the template."""
        for q in self.bank["questions"]:
            tpl = _tpl_of(q)
            if tpl == "tx_series_keq":
                stem = q["stemLatex"]
                if "in series. The equivalent" in stem:
                    stem = stem.replace("in series. The equivalent", "between the same two faces. The equivalent")
                else:
                    stem = stem.replace("between the same two faces. The equivalent", "in series. The equivalent")
                self.assertNotEqual(stem, q["stemLatex"], q["id"])
                self.assertFalse(self._still_verifies(q, stem), q["id"])
            elif tpl == "tx_wien_peak":
                stem = q["stemLatex"]
                if "emits most strongly at wavelength" in stem:
                    stem = stem.replace("emits most strongly at wavelength", "emits most strongly")
                elif r"^\circ\text{C}$" in stem:
                    stem = stem.replace(r"^\circ\text{C}$", r"\,\text{K}$")
                else:
                    stem = stem.replace(r"\,\text{K}$. Using Wien's law", r"^\circ\text{C}$. Using Wien's law")
                self.assertNotEqual(stem, q["stemLatex"], q["id"])
                self.assertFalse(self._still_verifies(q, stem), q["id"])

    def test_every_printed_number_matters(self):
        """Treble each printed number of a numeric item in turn: the key must
        change or the stem be rejected, so no printed datum is ignored.
        Digits inside exponents (10^{-6}, K^{-1}), the printed physical
        constants (sigma, Wien's b) and the definitional 0 K surroundings are
        fixed print, not data; a printed 0 datum is perturbed to 7 instead,
        since tripling is the identity there."""
        number = re.compile(r"(?<![\d.^_{])(?<!\{-)\d+(?:\.\d+)?(?!\d)(?!\^\{)")
        fixed_print = [re.compile(p) for p in (r"5\.67\\times10\^\{-8\}", r"2\.9\\times10\^\{-3\}",
                                                r"surroundings at \$0\\,\\text\{K\}\$")]
        for q in self.bank["questions"][16:]:
            if _tpl_of(q) in TEXT_TEMPLATES:
                continue
            stem = q["stemLatex"]
            fixed = [spn for rx in fixed_print for spn in rx.finditer(stem)]
            spots = [m for m in number.finditer(stem)
                     if not any(m.start() < f.end() and f.start() < m.end() for f in fixed)]
            self.assertTrue(spots, q["id"])
            for m in spots:
                other = "7" if float(m.group()) == 0 else f"{float(m.group()) * 3:g}"
                mutated = stem[:m.start()] + other + stem[m.end():]
                self.assertFalse(self._still_verifies(q, mutated), f"{q['id']}: {m.group()} ignored in {mutated}")

    def test_graph_shape_shapes_are_unambiguous(self):
        """Radiated power vs T is quartic (ever steeper); vs T^4 it is linear
        through the origin; excess temperature decays ever more slowly."""
        self.assertEqual(_p10_graph_judge({"yy": "the power radiated by a black body", "xx": "its absolute temperature"}, []),
                         r"\text{a curve that rises ever more steeply}")
        self.assertEqual(_p10_graph_judge({"yy": "the power radiated by a black body", "xx": "the fourth power of its absolute temperature"}, []),
                         r"\text{a straight line through the origin}")
        self.assertEqual(_p10_graph_judge({"yy": "the excess temperature of a cooling body", "xx": "the time"}, []),
                         r"\text{a curve that falls ever more slowly towards zero}")
        self.assertEqual(_p10_graph_judge({"yy": "the wavelength of maximum emission", "xx": "the absolute temperature"}, []),
                         r"\text{a curve that falls ever more slowly towards zero}")

    def test_no_official_pyq_rows_or_stems(self):
        """Guardrails: the JELET-anchored templates must neither reproduce the
        official parameter row, and no worked-example (study-pack) value set
        may recur (study-pack rule 5.2)."""
        import generators.units.P10 as P10
        # official rows excluded from the pools
        self.assertFalse(any((r[0], r[1], r[2], r[3]) == (1, 2, 1, 2) for r in P10.P10SeriesUnequal.POOL))  # jelet-2024-q049 (l1,l2,k1,k2)
        self.assertNotIn((1, 10, 1, 10, 2, 20, 0, 100, 100), P10.P10JunctionTemp.POOL)                      # jelet-2024-q068
        self.assertNotIn((1, 2, 2, 3), P10.P10RodRatio.POOL)                                                # jelet-2025-q063
        self.assertFalse(any(r[0] == "The thermal conductivity of a rod depends on" for r in P10.P10ConductivityConcept.POOL))  # jelet-2024-q051 verbatim stem
        # study-pack worked-example values excluded
        self.assertNotIn((300, 100, 100, 0), P10.P10InterfaceTemp.POOL)                                     # EX01
        self.assertNotIn((30, 80, 70, 60, 5), P10.P10NewtonTimeRatio.POOL)                                     # EX02

    def test_scope_and_study_pack_values(self):
        """No calorimetry/melting/spherical-shell item, and no worked-example
        value set in any shipped stem."""
        for q in self.bank["questions"]:
            stem = q["stemLatex"]
            self.assertNotRegex(stem, r"(?i)\b(melt|boil|latent|steam|spherical shell)\b")
            tpl = _tpl_of(q)
            if tpl == "tx_interface_temp":
                p = _extract_params(SPECS[tpl], stem)
                self.assertFalse((p["k1"], p["k2"], p["t1"], p["t2"]) == (300, 100, 100, 0), q["id"])
            if tpl == "tx_newton_time_ratio":
                p = _extract_params(SPECS[tpl], stem)
                self.assertFalse((p["T0"], p["Ta"], p["Tb"], p["Tc"], p["t1"]) == (30, 80, 70, 60, 5), q["id"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
