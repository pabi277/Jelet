"""P07 · Surface Tension — SymPy-verified procedural generators.

Excess pressure inside a soap bubble (ΔP=4T/r), inside a droplet (ΔP=2T/r),
capillary rise (h=2Tcosθ/(ρgr)), and surface energy (E=T×area).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, build_options_text, latex_expr

G = sp.Integer(10)


class P07BubblePressure(BaseGenerator):
    unit_id = "P07"; subject_id = "PHYS"; template = "sft_bubble_pressure"
    difficulty = "medium"; tags = ["surface-tension", "bubble"]

    def make(self, rng: SeededRNG):
        T = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        r = sp.Integer(rng.choice([1, 2, 3]))
        dP = sp.simplify(4 * T / r)
        values = [dP, 2 * T / r, dP / 2, dP + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [dP, dP + 1, dP - 1, dP + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A soap bubble of radius $r={r}\\,\\text{{m}}$ has surface tension $T={T}\\,\\text{{N/m}}$. "
                f"The excess pressure $\\Delta P$ inside it is (in pascals)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\Delta P=\\dfrac{4T}{r}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply ΔP = 4T/r",
                     "bodyLatex": f"$\\Delta P = \\frac{{4\\cdot{T}}}{{{r}}} = {latex_expr(dP)}$."},
                ],
                "verification_note": f"sympy: dP = 4T/r = {dP}.",
            },
        }


class P07DropletPressure(BaseGenerator):
    unit_id = "P07"; subject_id = "PHYS"; template = "sft_droplet_pressure"
    difficulty = "medium"; tags = ["surface-tension", "droplet"]

    def make(self, rng: SeededRNG):
        T = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        r = sp.Integer(rng.choice([1, 2, 3]))
        dP = sp.simplify(2 * T / r)
        values = [dP, 4 * T / r, dP / 2, dP + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [dP, dP + 1, dP - 1, dP + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A liquid drop of radius $r={r}\\,\\text{{m}}$ has surface tension $T={T}\\,\\text{{N/m}}$. "
                f"The excess pressure $\\Delta P$ inside it is (in pascals)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\Delta P=\\dfrac{2T}{r}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply ΔP = 2T/r",
                     "bodyLatex": f"$\\Delta P = \\frac{{2\\cdot{T}}}{{{r}}} = {latex_expr(dP)}$."},
                ],
                "verification_note": f"sympy: dP = 2T/r = {dP}.",
            },
        }


class P07CapillaryRise(BaseGenerator):
    unit_id = "P07"; subject_id = "PHYS"; template = "sft_capillary_rise"
    difficulty = "hard"; tags = ["surface-tension", "capillary"]

    def make(self, rng: SeededRNG):
        T = sp.Integer(rng.choice([2, 3, 4]))
        r = sp.Integer(rng.choice([1, 2]))
        rho = sp.Integer(rng.choice([1, 2]))
        h = sp.simplify(2 * T / (rho * G * r))
        values = [h, 2 * T / r, T / (rho * G * r), h / 2]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [h, h + 1, h - 1, h + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A capillary tube of radius $r={r}\\,\\text{{m}}$ is dipped in a liquid of density "
                f"$\\rho={rho}\\,\\text{{kg/m}}^3$ and surface tension $T={T}\\,\\text{{N/m}}$, with $g=10\\,\\text{{m/s}}^2$ and complete wetting (contact angle $\\theta=0^\\circ$). The capillary rise $h$ is (in metres)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$h=\\dfrac{2T}{\\rho g r}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply h = 2T/(ρgr)",
                     "bodyLatex": f"$h = \\frac{{2\\cdot{T}}}{{{rho}\\cdot 10\\cdot{r}}} = {latex_expr(h)}$."},
                ],
                "verification_note": f"sympy: h = 2T/(rho*g*r) = {h}.",
            },
        }


class P07SurfaceEnergy(BaseGenerator):
    unit_id = "P07"; subject_id = "PHYS"; template = "sft_surface_energy"
    difficulty = "easy"; tags = ["surface-tension", "energy"]

    def make(self, rng: SeededRNG):
        T = sp.Integer(rng.choice([2, 3, 4, 5]))
        A = sp.Integer(rng.choice([2, 3, 4, 5]))
        E = sp.simplify(T * A)
        values = [E, T + A, T * A + 1, E + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [E, E + 1, E - 1, E + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A liquid surface of area $A={A}\\,\\text{{m}}^2$ has surface tension "
                f"$T={T}\\,\\text{{N/m}}$. The surface energy $E$ is (in joules)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$E=T\\times A$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply E = T×A",
                     "bodyLatex": f"$E = {T}\\cdot{A} = {latex_expr(E)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: E = T*A = {E}.",
            },
        }


# --------------------------------------------------------------------------- #
# Phase 20 — exact-four expansion (37 Tier-1 PYQ-backed + 8 Tier-2 canonical)
# --------------------------------------------------------------------------- #
R = sp.Rational


def _p07_distinct(values):
    """First four pairwise-distinct positive-or-signed exact values (gold first),
    padded with simple multiples / shifts of the gold on collisions."""
    out = []
    gold = sp.simplify(values[0])
    pads = [2 * gold, gold / 2, 3 * gold, gold + 1, gold + 2, gold + 3]
    for v in list(values) + pads:
        s = sp.simplify(v)
        if all(sp.simplify(s - o) != 0 for o in out):
            out.append(s)
        if len(out) == 4:
            break
    return out


def _p07_out(stem, built, concept, steps, note):
    options, correct = built
    return {
        "stem": stem,
        "options": options,
        "correct_letters": correct,
        "solution": {
            "conceptSummary": concept,
            "steps": [{"stepNumber": i, "title": t, "bodyLatex": b}
                      for i, (t, b) in enumerate(steps, start=1)],
            "verification_note": note,
        },
    }


def _p07_num(rng, values):
    return build_options(rng, _p07_distinct(values), [0])


class P07CoalesceEnergyRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2024 q069: 8 drops coalesce, final:initial
    surface energy 1:2; JEE Main 2024 JEE-P07-0019/0027/0029, 2023 0037 and
    2021 0045: energy ratio on coalescing / splitting)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_coalesce_energy_ratio"
    difficulty = "easy"; tags = ["surface-tension", "surface-energy", "coalescence"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 10]))
        n = m**3
        mode = rng.choice(["fi", "if", "split"])
        assert (mode, m) not in {("fi", 2), ("fi", 10), ("if", 10), ("split", 10)}  # source-paper data
        if mode == "fi":
            ans = 1 / m
            stem = (rf"$n={n}$ identical drops of a liquid coalesce isothermally to form one big drop. "
                    r"The ratio (final surface energy of the big drop) : (initial total surface energy of the small drops), expressed as a fraction, is")
            values = [ans, m, 1 / m**2, 1 / n]
        elif mode == "if":
            ans = m
            stem = (rf"$n={n}$ identical drops of a liquid coalesce isothermally to form one big drop. "
                    r"The ratio (initial total surface energy of the small drops) : (final surface energy of the big drop), expressed as a fraction, is")
            values = [ans, 1 / m, m**2, n]
        else:
            ans = m
            stem = (rf"One spherical liquid drop splits isothermally into $n={n}$ identical droplets. "
                    r"The ratio (total surface energy of the droplets) : (surface energy of the original drop), expressed as a fraction, is")
            values = [ans, 1 / m, m**2, n]
        return _p07_out(
            stem, _p07_num(rng, values),
            r"Volume is conserved, so $R=n^{1/3}r$; surface energy is proportional to total area.",
            [("Relate the radii", rf"$R^3={n}\,r^3$ gives $R={m}\,r$."),
             ("Compare the areas",
              rf"Small drops: ${n}\cdot 4\pi r^2$. Big drop: $4\pi ({m}r)^2={m**2}\cdot 4\pi r^2$."),
             ("Form the required ratio", rf"The required ratio is ${latex_expr(ans)}$.")],
            f"sympy: area ratio with R=n^(1/3) r gives {ans}.")


class P07SplitEnergyGain(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P07-0004: 512 droplets;
    2023 0031: 125; 2022 0038/0039/0042: 729/64/8 droplets)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_split_energy_gain"
    difficulty = "medium"; tags = ["surface-tension", "surface-energy", "droplet"]

    def make(self, rng: SeededRNG):
        rad = sp.Integer(rng.choice([5, 10, 15, 20]))
        Ts = rng.choice(["0.02", "0.03", "0.04", "0.05", "0.07"])
        m = sp.Integer(rng.choice([2, 3, 4, 5, 9]))
        T = R(Ts); base = 4 * rad**2 * T; ans = base * (m - 1)
        return _p07_out(
            rf"A liquid drop of radius $R={rad}\,\text{{mm}}$ breaks into $n={m**3}$ equal droplets. The surface tension is "
            rf"$T={Ts}\,\text{{N/m}}$. If the gain in surface energy is $\alpha\pi\times10^{{-6}}\,\text{{J}}$, then $\alpha$ is",
            _p07_num(rng, [ans, base * m, base * (m**2 - 1), 2 * ans]),
            r"$\Delta U=T\,\Delta A=4\pi R^2T\,(n^{1/3}-1)$.",
            [("Droplet radius", rf"$r=R/n^{{1/3}}=R/{m}$, so the total area becomes ${m}\cdot4\pi R^2$."),
             ("Gain in energy",
              rf"$\Delta U=4\pi({rad}\times10^{{-3}})^2({Ts})({m}-1)={latex_expr(ans)}\pi\times10^{{-6}}\,\text{{J}}$.")],
            f"sympy: alpha = 4*R_mm^2*T*(m-1) = {ans}.")


class P07SplitWorkSymbolic(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2024 JEE-P07-0021: work to divide a drop
    into 27 drops is 8 pi R^2 T; study-pack example P07-EX01)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_split_work_symbolic"
    difficulty = "easy"; tags = ["surface-tension", "surface-energy", "work"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4, 5, 6, 8, 10]))
        dia = rng.choice([False, True])
        sym = "D" if dia else "R"; word = "diameter" if dia else "radius"
        assert dia or m not in (3, 4)  # numbers of the source paper / study pack
        full = sp.Integer(1 if dia else 4); ans = full * (m - 1)
        return _p07_out(
            rf"A liquid drop of {word} ${sym}$ and surface tension $T$ is divided into $n={m**3}$ identical drops. "
            rf"The work done is $k\pi {sym}^2T$. The value of $k$ is",
            _p07_num(rng, [ans] + rng.sample([full * m, full * (m**2 - 1), 2 * ans, ans / 2, ans / m, ans / m**2], 3)),
            r"$W=T(A_f-A_i)$ with volume conserved, so the total area is multiplied by $n^{1/3}$.",
            [("Initial area", rf"$A_i={'' if dia else 4}\pi {sym}^2$."),
             ("Final area", rf"Each new radius is $1/{m}$ of the old one, so $A_f={m**3}\cdot A_i/{m**2}={m}A_i$."),
             ("Work", rf"$W=T({m}-1)A_i={latex_expr(ans)}\pi {sym}^2T$, so $k={latex_expr(ans)}$.")],
            f"sympy: k = {full}*(m-1) = {ans}.")


class P07SplitWorkTwoWays(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P08-0012, a surface-energy item
    filed under P08: 27 drops need 10 J, 64 drops need 15 J)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_split_work_two_ways"
    difficulty = "medium"; tags = ["surface-tension", "surface-energy", "work"]

    def make(self, rng: SeededRNG):
        a, b = (sp.Integer(x) for x in rng.sample([2, 3, 4, 5, 6], 2))
        W1 = (a - 1) * rng.choice([4, 6, 10, 15])
        ans = W1 * (b - 1) / (a - 1)
        return _p07_out(
            rf"A large liquid drop is sprayed into $n_1={a**3}$ identical droplets, and this costs $W_1={W1}\,\text{{J}}$ of work against surface tension. "
            rf"Spraying another drop of the same liquid and size into $n_2={b**3}$ identical droplets costs (in joules)",
            _p07_num(rng, [ans, W1 * b / a, W1, W1 * (a - 1) / (b - 1), W1 * b**2 / a**2]),
            r"$W=4\pi R^2T\,(n^{1/3}-1)$, so $W\propto n^{1/3}-1$ for the same drop.",
            [("First case", rf"${W1}=C({a}-1)$, so $C={latex_expr(W1 / (a - 1))}\,\text{{J}}$."),
             ("Second case", rf"$W_2=C({b}-1)={latex_expr(ans)}\,\text{{J}}$.")],
            f"sympy: W2 = W1*(b-1)/(a-1) = {ans}.")


class P07CoalesceReleasedNumeric(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2023 JEE-P07-0034: energy released when
    1000 droplets of radius 1 mm combine, T = 0.07 N/m)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_coalesce_released_numeric"
    difficulty = "medium"; tags = ["surface-tension", "surface-energy", "coalescence"]

    def make(self, rng: SeededRNG):
        rad = sp.Integer(rng.choice([5, 10]))
        Ts = rng.choice(["0.02", "0.03", "0.04", "0.05", "0.07"])
        m = sp.Integer(rng.choice([2, 3, 4, 5]))
        n = m**3; base = 4 * rad**2 * R(Ts); ans = base * (n - m**2)
        return _p07_out(
            rf"$n={n}$ liquid drops, each of radius $r={rad}\,\text{{mm}}$ and surface tension $T={Ts}\,\text{{N/m}}$, "
            r"combine to form a single drop. If the surface energy released is $\alpha\pi\times10^{-6}\,\text{J}$, then $\alpha$ is",
            _p07_num(rng, [ans, base * n, base * m**2, base * (n - 1), base * (n - m)]),
            r"Energy released $=T\,(n\cdot4\pi r^2-4\pi R^2)$ with $R=n^{1/3}r$.",
            [("Big-drop radius", rf"$R={n}^{{1/3}}r={m}\cdot{rad}={m * rad}\,\text{{mm}}$."),
             ("Loss of area", rf"$\Delta A=4\pi({n}\cdot{rad}^2-{m * rad}^2)\times10^{{-6}}={4 * rad**2 * (n - m**2)}\pi\times10^{{-6}}\,\text{{m}}^2$."),
             ("Energy", rf"$E=T\Delta A={Ts}\cdot{4 * rad**2 * (n - m**2)}\pi\times10^{{-6}}={latex_expr(ans)}\pi\times10^{{-6}}\,\text{{J}}$.")],
            f"sympy: alpha = 4 r^2 T (n - n^(2/3)) = {ans}.")


class P07CoalesceReleasedSymbolic(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P07-0005: eight mercury drops
    coalesce, energy released 16 pi r^2 S)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_coalesce_released_symbolic"
    difficulty = "easy"; tags = ["surface-tension", "surface-energy", "coalescence"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([3, 4, 5, 6, 7, 10]))
        liq = rng.choice(["mercury", "water", "oil"])
        n = m**3; ans = 4 * (n - m**2)
        return _p07_out(
            rf"Each of $n={n}$ identical {liq} drops has radius $r$ and surface tension $T$. They run together into one drop, and their "
            r"surface energy falls by $k\pi r^2T$. The value of $k$ is",
            _p07_num(rng, [ans, 4 * n, 4 * m**2, 4 * (n - 1), 4 * (m - 1)]),
            r"Energy released $=4\pi r^2T\,(n-n^{2/3})$.",
            [("Radius of the big drop", rf"$R={m}r$ since $R^3={n}r^3$."),
             ("Change of area", rf"${n}\cdot4\pi r^2-4\pi({m}r)^2={latex_expr(ans)}\pi r^2$."),
             ("Result", rf"Energy released $={latex_expr(ans)}\pi r^2T$, so $k={latex_expr(ans)}$.")],
            f"sympy: k = 4(n - n^(2/3)) = {ans}.")


class P07CoalesceReleasedRadical(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P07-0013: two drops coalesce,
    energy released 4 pi r^2 T [2 - 2^(2/3)])."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_coalesce_released_radical"
    difficulty = "medium"; tags = ["surface-tension", "surface-energy", "coalescence"]

    def make(self, rng: SeededRNG):
        n = rng.choice([3, 4, 5, 6, 7, 9, 10, 12])
        opt = lambda body: rf"4\pi r^2T\left({body}\right)"
        gold = opt(rf"{n}-{n}^{{2/3}}")
        built = build_options_text(rng, [gold, opt(rf"{n}-{n}^{{1/3}}"), opt(rf"{n}+{n}^{{2/3}}"),
                                         opt(rf"{n}^{{2/3}}-1")], [0])
        return _p07_out(
            rf"In a cloud, $n={n}$ equal droplets of radius $r$ merge into a single raindrop with no loss of water. With $T$ as the surface tension of water, "
            r"the fall in surface energy is",
            built, r"The big drop has $R=n^{1/3}r$ and area $4\pi n^{2/3}r^2$.",
            [("Radius after coalescence", rf"$R^3={n}r^3$, so $R^2={n}^{{2/3}}r^2$."),
             ("Energy released", rf"$T({n}\cdot4\pi r^2-4\pi\cdot{n}^{{2/3}}r^2)={gold}$.")],
            f"sympy: area loss / (4 pi r^2) = {n} - {n}^(2/3).")


class P07BubbleExpansionWork(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P07-0003/0006/0007, 2023
    0032/0035: work done in enlarging a soap bubble, two free surfaces)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_bubble_expansion_work"
    difficulty = "medium"; tags = ["surface-tension", "bubble", "work"]

    def make(self, rng: SeededRNG):
        dia = rng.choice([False, True])
        a, b = sorted(rng.sample([1, 2, 3, 4, 5, 6], 2))
        a, b = sp.Integer(a), sp.Integer(b)
        Ts = rng.choice(["0.02", "0.03", "0.04", "0.05"])
        k = 200 if dia else 800
        ans = k * R(Ts) * (b**2 - a**2)
        word = "diameter" if dia else "radius"
        sub = (rf"$r_1={latex_expr(a / 2)}\,\text{{cm}}$ and $r_2={latex_expr(b / 2)}\,\text{{cm}}$." if dia
               else rf"$r_1={a}\,\text{{cm}}$ and $r_2={b}\,\text{{cm}}$.")
        return _p07_out(
            rf"A soap bubble is blown from a solution of surface tension $T={Ts}\,\text{{N/m}}$. More air is slowly blown in until its {word} "
            rf"has grown from ${a}\,\text{{cm}}$ to ${b}\,\text{{cm}}$. The work done against surface tension is $\alpha\pi\times10^{{-6}}\,\text{{J}}$, where $\alpha$ equals",
            _p07_num(rng, [ans, ans / 2, k * R(Ts) * (b - a)**2, 4 * ans if dia else ans / 4]),
            r"A soap bubble has two free surfaces: $W=T\cdot2\cdot4\pi(r_2^2-r_1^2)$.",
            [("Radii", sub),
             ("Work", rf"$W=8\pi({Ts})(r_2^2-r_1^2)\times10^{{-4}}={latex_expr(ans)}\pi\times10^{{-6}}\,\text{{J}}$ "
                      rf"with $r_2^2-r_1^2={latex_expr((b**2 - a**2) / (4 if dia else 1))}\,\text{{cm}}^2$.")],
            f"sympy: W = 8 pi T (r2^2-r1^2) = {ans} pi uJ.")


class P07BubbleNewRadius(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2024 JEE-P07-0028: 36960 erg of work done
    on a 7 cm bubble, find the new radius)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_bubble_new_radius"
    difficulty = "hard"; tags = ["surface-tension", "bubble", "work"]

    def make(self, rng: SeededRNG):
        a, b = sorted(rng.sample([1, 2, 3, 4, 5, 6, 7], 2))
        a, b = sp.Integer(a), sp.Integer(b)
        Ts = rng.choice(["0.02", "0.03", "0.04", "0.05"])
        w = 800 * R(Ts) * (b**2 - a**2)
        return _p07_out(
            rf"A soap bubble of radius $r_1={a}\,\text{{cm}}$ is blown further by doing work $W={w}\pi\times10^{{-6}}\,\text{{J}}$. "
            rf"The surface tension of the soap solution is $T={Ts}\,\text{{N/m}}$. The new radius is (in cm)",
            _p07_num(rng, [b, a + b, b + 1, 2 * b, b - a]),
            r"$W=8\pi T(r_2^2-r_1^2)$, because both surfaces of the film grow.",
            [("Increase of the squared radius",
              rf"$r_2^2-r_1^2=\dfrac{{W}}{{8\pi T}}=\dfrac{{{w}\pi\times10^{{-6}}}}{{8\pi\cdot{Ts}}}\,\text{{m}}^2"
              rf"={latex_expr(b**2 - a**2)}\times10^{{-4}}\,\text{{m}}^2={latex_expr(b**2 - a**2)}\,\text{{cm}}^2$."),
             ("New radius", rf"$r_2^2={a**2}+{b**2 - a**2}={b**2}$, so $r_2={b}\,\text{{cm}}$.")],
            f"sympy: r2 = sqrt(r1^2 + W/(8 pi T)) = {b}.")


class P07SubmergedBubblePressure(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P07-0016 and 2023 0036: air bubble
    at a depth, pressure inside minus atmospheric pressure)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_submerged_bubble_pressure"
    difficulty = "medium"; tags = ["surface-tension", "bubble", "pressure"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([5, 10, 15, 20, 25]))
        rho = sp.Integer(rng.choice([800, 1000, 1200]))
        rad = sp.Integer(rng.choice([1, 2]))
        Ts = rng.choice(["0.04", "0.05", "0.06", "0.07", "0.08"])
        hyd = rho * h / 10; ex = 2000 * R(Ts) / rad
        return _p07_out(
            rf"An air bubble of radius $r={rad}\,\text{{mm}}$ is at a depth $h={h}\,\text{{cm}}$ below the free surface of a liquid of "
            rf"density $\rho={rho}\,\text{{kg/m}}^3$ and surface tension $T={Ts}\,\text{{N/m}}$. Taking $g=10\,\text{{m/s}}^2$, the "
            r"pressure inside the bubble exceeds the atmospheric pressure by (in pascals)",
            _p07_num(rng, [hyd + ex, hyd + 2 * ex, hyd, hyd - ex]),
            r"An air bubble in a liquid has one free surface: $P-P_0=\rho gh+\dfrac{2T}{r}$.",
            [("Hydrostatic part", rf"$\rho gh={rho}\cdot10\cdot{h}\times10^{{-2}}={latex_expr(hyd)}\,\text{{Pa}}$."),
             ("Surface-tension part", rf"$\dfrac{{2T}}{{r}}=\dfrac{{2\cdot{Ts}}}{{{rad}\times10^{{-3}}}}={latex_expr(ex)}\,\text{{Pa}}$."),
             ("Total", rf"$P-P_0={latex_expr(hyd + ex)}\,\text{{Pa}}$.")],
            f"sympy: rho g h + 2T/r = {hyd + ex}.")


class P07SubmergedBubbleTension(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P07-0011: bubble at 20 cm depth
    with 2100 Pa above atmosphere, find the surface tension)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_submerged_bubble_tension"
    difficulty = "hard"; tags = ["surface-tension", "bubble", "pressure"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([5, 10, 15, 20, 25]))
        rho = sp.Integer(rng.choice([800, 1000, 1200]))
        rad = sp.Integer(rng.choice([1, 2]))
        Tm = sp.Integer(rng.choice([30, 40, 50, 60, 70, 80]))
        hyd = rho * h / 10; dP = hyd + 2 * Tm / rad
        return _p07_out(
            rf"A small air bubble of radius $r={rad}\,\text{{mm}}$ is held $h={h}\,\text{{cm}}$ below the open surface of a liquid of density "
            rf"$\rho={rho}\,\text{{kg/m}}^3$. The gauge pressure of the air in the bubble is ${dP}\,\text{{Pa}}$. "
            r"Taking $g=10\,\text{m/s}^2$, the surface tension of the liquid is (in $10^{-3}\,\text{N/m}$)",
            _p07_num(rng, [Tm, Tm / 2, 2 * Tm, dP * rad / 2]),
            r"$P-P_0=\rho gh+\dfrac{2T}{r}$, so $T=\dfrac r2\,[(P-P_0)-\rho gh]$.",
            [("Excess pressure across the bubble surface",
              rf"$\rho gh={hyd}\,\text{{Pa}}$, so $\dfrac{{2T}}{{r}}={dP}-{hyd}={dP - hyd}\,\text{{Pa}}$."),
             ("Surface tension", rf"$T=\dfrac{{{rad}\times10^{{-3}}\cdot{dP - hyd}}}{{2}}={Tm}\times10^{{-3}}\,\text{{N/m}}$.")],
            f"sympy: T = r(dP - rho g h)/2 = {Tm} mN/m.")


class P07CommonSurfaceRadius(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P07-0015: bubbles of 2 cm and
    4 cm in contact; 2021 0049: common surface radius ab/(b-a))."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_common_surface_radius"
    difficulty = "medium"; tags = ["surface-tension", "bubble"]

    def make(self, rng: SeededRNG):
        a, b = (sp.Integer(x) for x in rng.choice(
            [(2, 3), (3, 4), (3, 6), (4, 6), (4, 12), (5, 10), (6, 10), (3, 12), (2, 6), (4, 5), (6, 9)]))
        ans = a * b / (b - a)
        return _p07_out(
            rf"Two bubbles blown from one soap solution have radii $a={a}\,\text{{cm}}$ and $b={b}\,\text{{cm}}$. They stick together, "
            r"so that a single curved film separates the air in them. The radius of curvature of this film is (in cm)",
            _p07_num(rng, [ans, a * b / (a + b), (a + b) / 2, a + b]),
            r"Across the common film $\dfrac{4T}{R}=\dfrac{4T}a-\dfrac{4T}b$.",
            [("Pressure balance", rf"$\dfrac1R=\dfrac1{{{a}}}-\dfrac1{{{b}}}={latex_expr(1 / a - 1 / b)}$."),
             ("Radius", rf"$R={latex_expr(ans)}\,\text{{cm}}$.")],
            f"sympy: R = ab/(b-a) = {ans}.")


class P07ExcessPressureVolumeRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P07-0017: excess pressure half,
    volume ratio 8; 2024 0026: excess pressure thrice, ratio 1:27)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_excess_pressure_volume_ratio"
    difficulty = "easy"; tags = ["surface-tension", "bubble", "ratio"]

    def make(self, rng: SeededRNG):
        k = R(*rng.choice([(2, 1), (4, 1), (5, 1), (1, 3), (1, 4), (1, 5), (2, 3), (3, 2)]))
        ans = 1 / k**3
        return _p07_out(
            rf"The excess pressure inside a soap bubble $A$ is $k={latex_expr(k)}$ times that inside a soap bubble $B$ of the same "
            r"solution. The ratio (volume of $A$) : (volume of $B$), expressed as a fraction, is",
            _p07_num(rng, [ans, k**3, 1 / k, 1 / k**2]),
            r"$\Delta P=\dfrac{4T}{r}$ gives $r\propto\dfrac1{\Delta P}$, and $V\propto r^3$.",
            [("Radius ratio", rf"$\dfrac{{r_A}}{{r_B}}=\dfrac{{\Delta P_B}}{{\Delta P_A}}={latex_expr(1 / k)}$."),
             ("Volume ratio", rf"$\dfrac{{V_A}}{{V_B}}=\left({latex_expr(1 / k)}\right)^3={latex_expr(ans)}$.")],
            f"sympy: (1/k)^3 = {ans}.")


class P07AbsolutePressureVolumeRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2020 JEE-P07-0051: pressures 1.01 and 1.02
    atm inside two soap bubbles, volume ratio 8:1)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_absolute_pressure_volume_ratio"
    difficulty = "medium"; tags = ["surface-tension", "bubble", "ratio"]

    def make(self, rng: SeededRNG):
        p1, p2 = rng.choice([("1.02", "1.01"), ("1.01", "1.03"), ("1.03", "1.01"),
                             ("1.02", "1.03"), ("1.03", "1.02"), ("1.01", "1.04"), ("1.04", "1.02"),
                             ("1.02", "1.06"), ("1.02", "1.05"), ("1.04", "1.03")])
        e1, e2 = R(p1) - 1, R(p2) - 1
        q = e2 / e1; ans = q**3
        return _p07_out(
            rf"The pressures inside two soap bubbles of the same solution are $P_1={p1}\,\text{{atm}}$ and $P_2={p2}\,\text{{atm}}$. The "
            r"pressure outside is $1\,\text{atm}$. The ratio of their volumes $V_1:V_2$, expressed as a fraction, is",
            _p07_num(rng, [ans, 1 / ans, q, q**2]),
            r"Only the excess over the outside pressure equals $\dfrac{4T}{r}$.",
            [("Excess pressures", rf"$\Delta P_1:\Delta P_2={latex_expr(e1 * 100)}:{latex_expr(e2 * 100)}$ (in units of $10^{{-2}}\,\text{{atm}}$)."),
             ("Radius ratio", rf"$\dfrac{{r_1}}{{r_2}}=\dfrac{{\Delta P_2}}{{\Delta P_1}}={latex_expr(q)}$."),
             ("Volume ratio", rf"$\dfrac{{V_1}}{{V_2}}={latex_expr(ans)}$.")],
            f"sympy: (dP2/dP1)^3 = {ans}.")


class P07VacuumBubblesMerge(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2021 JEE-P07-0050: two soap bubbles in
    vacuum combine isothermally, radius sqrt(r1^2 + r2^2))."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_vacuum_bubbles_merge"
    difficulty = "hard"; tags = ["surface-tension", "bubble", "isothermal"]

    def make(self, rng: SeededRNG):
        a, b, c = (sp.Integer(x) for x in rng.choice(
            [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25), (12, 16, 20), (10, 24, 26)]))
        unit = rng.choice(["mm", "cm"])
        return _p07_out(
            rf"Inside an evacuated chamber (vacuum), soap bubbles of radii $r_1={a}\,\text{{{unit}}}$ and $r_2={b}\,\text{{{unit}}}$ from one solution "
            rf"join without losing any gas. The change is isothermal. The new bubble has a radius of (in {unit})",
            _p07_num(rng, [c, a + b, (a + b) / 2, a * b / (a + b)]),
            r"In vacuum the inside pressure is $P=\dfrac{4T}{r}$, and $PV$ is conserved isothermally.",
            [("Conserve the gas", r"$\dfrac{4T}{r_1}\cdot\dfrac43\pi r_1^3+\dfrac{4T}{r_2}\cdot\dfrac43\pi r_2^3=\dfrac{4T}{r}\cdot\dfrac43\pi r^3$, so $r^2=r_1^2+r_2^2$."),
             ("Evaluate", rf"$r=\sqrt{{{a**2}+{b**2}}}={c}\,\text{{{unit}}}$.")],
            f"sympy: sqrt({a}^2+{b}^2) = {c}.")


class P07ConcentricBubbleRadius(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2022 JEE-P07-0041 and 2021 0048: a 3 cm
    bubble inside a 6 cm bubble, equivalent single-bubble radius 2 cm)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_concentric_bubble_radius"
    difficulty = "medium"; tags = ["surface-tension", "bubble"]

    def make(self, rng: SeededRNG):
        a, b = (sp.Integer(x) for x in rng.choice(
            [(4, 12), (6, 12), (5, 20), (10, 15), (8, 24), (9, 18), (12, 24), (6, 30), (2, 6), (4, 6)]))
        ans = a * b / (a + b)
        return _p07_out(
            rf"A soap bubble of radius $a={a}\,\text{{cm}}$ is formed inside another soap bubble of radius $b={b}\,\text{{cm}}$. The pressure "
            r"inside the inner bubble equals the pressure inside a single soap bubble of radius $r$ of the same solution in the same "
            r"atmosphere. The value of $r$ is (in cm)",
            _p07_num(rng, [ans, a * b / (b - a), (a + b) / 2, b - a]),
            r"The excess pressures add: $\dfrac{4T}{r}=\dfrac{4T}a+\dfrac{4T}b$.",
            [("Cross both films", rf"$\dfrac1r=\dfrac1{{{a}}}+\dfrac1{{{b}}}={latex_expr(1 / a + 1 / b)}$."),
             ("Equivalent radius", rf"$r={latex_expr(ans)}\,\text{{cm}}$.")],
            f"sympy: r = ab/(a+b) = {ans}.")


class P07ColumnBalancesBubble(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2024 JEE-P07-0030: a 0.04 cm liquid column
    balances the excess pressure of a soap bubble, find its diameter)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_column_balances_bubble"
    difficulty = "medium"; tags = ["surface-tension", "bubble", "pressure"]
    POOL = [(Ts, rho, h) for Ts in ("0.02", "0.03", "0.04", "0.05") for rho in (800, 1000, 1200, 1600)
            for h in (1, 2, 4) if (R(Ts) * 4000000 / (rho * 10 * h)).is_integer]

    def make(self, rng: SeededRNG):
        Ts, rho, h = rng.choice(self.POOL)
        rad = 4 * R(Ts) * 1000000 / (sp.Integer(rho) * 10 * h)
        return _p07_out(
            rf"A liquid column of height $h={h}\,\text{{mm}}$ and density $\rho={rho}\,\text{{kg/m}}^3$ balances the excess pressure inside a "
            rf"soap bubble. The surface tension of the soap solution is $T={Ts}\,\text{{N/m}}$ and $g=10\,\text{{m/s}}^2$. The diameter of "
            r"the bubble is (in mm)",
            _p07_num(rng, [2 * rad, rad, rad / 2, 4 * rad]),
            r"$\rho gh=\dfrac{4T}{r}$ for a soap bubble.",
            [("Excess pressure", rf"$\rho gh={rho}\cdot10\cdot{h}\times10^{{-3}}={latex_expr(sp.Integer(rho) * h / 100)}\,\text{{Pa}}$."),
             ("Radius", rf"$r=\dfrac{{4T}}{{\rho gh}}={latex_expr(rad)}\,\text{{mm}}$."),
             ("Diameter", rf"$2r={latex_expr(2 * rad)}\,\text{{mm}}$.")],
            f"sympy: 2*4T/(rho g h) = {2 * rad} mm.")


class P07DropTensionFromExcess(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2022 JEE-P07-0043: excess pressure 500 Pa
    in a 2 mm drop, find the surface tension)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_drop_tension_from_excess"
    difficulty = "easy"; tags = ["surface-tension", "droplet", "pressure"]

    def make(self, rng: SeededRNG):
        dP = sp.Integer(rng.choice([40, 60, 80, 100, 120, 140, 200]))
        rad = sp.Integer(rng.choice([1, 2, 3]))
        ans = dP * rad / 2
        return _p07_out(
            rf"The excess pressure inside a liquid drop of radius $r={rad}\,\text{{mm}}$ is $\Delta P={dP}\,\text{{Pa}}$. The surface tension "
            r"of the liquid is (in $10^{-3}\,\text{N/m}$)",
            _p07_num(rng, [ans, ans / 2, 2 * ans, 4 * ans]),
            r"A liquid drop has one free surface: $\Delta P=\dfrac{2T}{r}$.",
            [("Rearrange", r"$T=\dfrac{r\,\Delta P}{2}$."),
             ("Substitute", rf"$T=\dfrac{{{rad}\times10^{{-3}}\cdot{dP}}}{{2}}={latex_expr(ans)}\times10^{{-3}}\,\text{{N/m}}$.")],
            f"sympy: r dP/2 = {ans} mN/m.")


class P07HalfImmersedDrop(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2022 JEE-P07-0044 and 2020 0054: a drop
    floating half immersed, r = sqrt(3T/((2d - rho) g)))."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_half_immersed_drop"
    difficulty = "hard"; tags = ["surface-tension", "droplet", "floatation"]
    POOL = [(Ts, (x + rho) // 2, rho) for Ts, x in (("0.06", 2000), ("0.06", 500), ("0.075", 900), ("0.075", 2500),
                                                    ("0.03", 1000), ("0.03", 250), ("0.048", 900), ("0.048", 400), ("0.048", 1600))
            for rho in (800, 1000, 1200) if (x + rho) % 2 == 0]

    def make(self, rng: SeededRNG):
        Ts, d, rho = rng.choice(self.POOL)
        x = sp.Integer(2 * d - rho)
        rad = sp.sqrt(3 * R(Ts) / (x * 10)) * 1000
        assert rad.is_integer
        return _p07_out(
            rf"A small spherical drop of density $d={d}\,\text{{kg/m}}^3$ floats exactly half immersed in a liquid of density "
            rf"$\rho={rho}\,\text{{kg/m}}^3$ and surface tension $T={Ts}\,\text{{N/m}}$. The surface tension acts vertically upward around the "
            r"waterline. Taking $g=10\,\text{m/s}^2$, the radius of the drop is (in mm)",
            _p07_num(rng, [rad, 2 * rad, rad / 2, 3 * rad]),
            r"Weight $=$ buoyant force $+$ surface-tension force $2\pi rT$.",
            [("Force balance", r"$\dfrac43\pi r^3dg=\dfrac23\pi r^3\rho g+2\pi rT$, so $r^2=\dfrac{3T}{(2d-\rho)g}$."),
             ("Substitute", rf"$r^2=\dfrac{{3\cdot{Ts}}}{{{x}\cdot10}}={latex_expr(rad**2)}\times10^{{-6}}\,\text{{m}}^2$, so $r={latex_expr(rad)}\,\text{{mm}}$.")],
            f"sympy: r = sqrt(3T/((2d-rho)g)) = {rad} mm.")


class P07CoalesceEnergyPerVolume(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2021 JEE-P07-0047: many drops combine,
    energy per unit volume 3T(1/r - 1/R), divided by J for heat units)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_coalesce_energy_per_volume"
    difficulty = "hard"; tags = ["surface-tension", "surface-energy", "coalescence"]

    def make(self, rng: SeededRNG):
        a, b = (sp.Integer(x) for x in rng.choice([(1, 5), (1, 6), (1, 8), (1, 10), (1, 12), (2, 10), (2, 12), (2, 16)]))
        Ts = rng.choice(["0.04", "0.05", "0.06", "0.07"])
        k = 3000 * R(Ts); ans = k * (1 / a - 1 / b)
        return _p07_out(
            rf"A large number of liquid drops, each of radius $r={a}\,\text{{mm}}$, combine to form a drop of radius $R={b}\,\text{{mm}}$. The "
            rf"surface tension is $T={Ts}\,\text{{N/m}}$. The energy released per unit volume of the liquid is (in $\text{{J/m}}^3$)",
            _p07_num(rng, [ans, ans * R(2, 3), k / a, k * (1 / a + 1 / b)]),
            r"$\dfrac{E}{V}=3T\left(\dfrac1r-\dfrac1R\right)$.",
            [("Area per unit volume", r"A sphere has $\dfrac{4\pi r^2}{\frac43\pi r^3}=\dfrac3r$, and the total volume does not change."),
             ("Energy released", rf"$3\cdot{Ts}\cdot10^3\left(\dfrac1{{{a}}}-\dfrac1{{{b}}}\right)={latex_expr(ans)}\,\text{{J/m}}^3$.")],
            f"sympy: 3T(1/r-1/R) = {ans} J/m^3.")


class P07CapillaryPercentChange(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P07-0002: radius, density and
    surface tension each fall by 1%, the capillary rise changes by +1%)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_capillary_percent_change"
    difficulty = "medium"; tags = ["surface-tension", "capillary", "percentage"]

    def make(self, rng: SeededRNG):
        t, r, d = (sp.Integer(rng.choice([-2, -1, 1, 2])) for _ in range(3))
        ans = t - r - d
        assert ans != 0 and (t, r, d) != (-1, -1, -1)  # not the source-paper data
        w = lambda v: f"{'increases' if v > 0 else 'decreases'} by ${abs(v)}\\%$"
        s = lambda v: f"({v})"
        return _p07_out(
            rf"A liquid rises to a height $h$ in a vertical capillary tube. The surface tension {w(t)}, the inner radius of the tube "
            rf"{w(r)} and the density of the liquid {w(d)}. For these small changes, the approximate percentage change in $h$ "
            r"(positive for an increase, negative for a decrease) is",
            _p07_num(rng, [ans, -ans, t + r + d, t + r - d, t - r + d]),
            r"$h=\dfrac{2T\cos\theta}{\rho gr}$ gives $\dfrac{\Delta h}h\approx\dfrac{\Delta T}T-\dfrac{\Delta r}r-\dfrac{\Delta\rho}\rho$.",
            [("Combine the percentages", rf"$\dfrac{{\Delta h}}h\times100\approx{s(t)}-{s(r)}-{s(d)}$."),
             ("Result", rf"The height changes by ${latex_expr(ans)}\%$.")],
            f"sympy: dT - dr - drho = {ans} percent.")


class P07CapillaryLiquidB(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2023 JEE-P07-0033: liquid B has double the
    surface tension and double the density of A, same height 5 cm)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_capillary_liquid_b"
    difficulty = "easy"; tags = ["surface-tension", "capillary", "ratio"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([4, 6, 8, 12]))
        p, q = (sp.Integer(x) for x in rng.sample([2, 3, 4, 5], 2))
        ans = h * p / q
        return _p07_out(
            rf"A liquid $A$ rises to a height $h_A={h}\,\text{{cm}}$ in a vertical capillary tube. Another liquid $B$ has the same angle of "
            rf"contact, a surface tension ${p}$ times that of $A$ and a density ${q}$ times that of $A$. In the same tube, $B$ "
            r"rises to a height (in cm)",
            _p07_num(rng, [ans, h * q / p, h * p * q, h * p, h / q]),
            r"In the same tube with the same angle of contact, $h\propto\dfrac T\rho$.",
            [("Ratio of heights", rf"$\dfrac{{h_B}}{{h_A}}=\dfrac{{T_B}}{{T_A}}\cdot\dfrac{{\rho_A}}{{\rho_B}}=\dfrac{{{p}}}{{{q}}}$."),
             ("Height of B", rf"$h_B={h}\cdot\dfrac{{{p}}}{{{q}}}={latex_expr(ans)}\,\text{{cm}}$.")],
            f"sympy: h*p/q = {ans}.")


class P07CapillaryInclined(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P07-0018: length of water in a
    capillary inclined at 30 degrees with the vertical)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_capillary_inclined"
    difficulty = "medium"; tags = ["surface-tension", "capillary"]

    def make(self, rng: SeededRNG):
        Ts, rs = rng.choice([("0.06", "0.1"), ("0.06", "0.2"), ("0.07", "0.1"), ("0.07", "0.2"), ("0.05", "0.1"), ("0.03", "0.1")])
        c = R(*rng.choice([(1, 2), (3, 5), (4, 5)]))
        h = 20 * R(Ts) / R(rs); ans = h / c
        return _p07_out(
            rf"A capillary tube of radius $r={rs}\,\text{{mm}}$ dips in water of surface tension $T={Ts}\,\text{{N/m}}$ and density "
            rf"$1000\,\text{{kg/m}}^3$. The angle of contact is $0^\circ$ and $g=10\,\text{{m/s}}^2$. The tube is inclined to the vertical at an "
            rf"angle $\alpha$ with $\cos\alpha={latex_expr(c)}$. The length of the water column in the tube is (in cm)",
            _p07_num(rng, [ans, h, h * c, 2 * ans]),
            r"The vertical height is unchanged by tilting: $\ell\cos\alpha=h=\dfrac{2T}{\rho gr}$.",
            [("Vertical height", rf"$h=\dfrac{{2\cdot{Ts}}}{{1000\cdot10\cdot{rs}\times10^{{-3}}}}\,\text{{m}}={latex_expr(h)}\,\text{{cm}}$."),
             ("Length along the tube", rf"$\ell=\dfrac{{h}}{{\cos\alpha}}={latex_expr(ans)}\,\text{{cm}}$.")],
            f"sympy: h/cos(alpha) = {ans}.")


class P07TensionFromCapillary(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2020 JEE-P07-0052: rise of 15 cm in a tube
    of radius 0.015 cm, find the surface tension)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_tension_from_capillary"
    difficulty = "medium"; tags = ["surface-tension", "capillary"]
    POOL = [(h, rs, rho) for h in (3, 4, 5, 6, 8, 10, 12, 14) for rs in ("0.1", "0.2", "0.5") for rho in (800, 900, 1000)
            if (h * R(rs) * rho / 20).is_integer and 20 <= h * R(rs) * rho / 20 <= 90]

    def make(self, rng: SeededRNG):
        h, rs, rho = rng.choice(self.POOL)
        ans = h * R(rs) * rho / 20
        return _p07_out(
            rf"A liquid of density $\rho={rho}\,\text{{kg/m}}^3$ rises to a height $h={h}\,\text{{cm}}$ in a glass capillary tube of radius "
            rf"$r={rs}\,\text{{mm}}$. The angle of contact is close to $0^\circ$ and $g=10\,\text{{m/s}}^2$. The surface tension of the liquid is "
            r"(in $10^{-3}\,\text{N/m}$)",
            _p07_num(rng, [ans, 2 * ans, ans / 2, 4 * ans]),
            r"$h=\dfrac{2T}{\rho gr}$, so $T=\dfrac{h\rho gr}{2}$.",
            [("Substitute in SI units",
              rf"$T=\dfrac12\,({h}\times10^{{-2}})({rho})(10)({rs}\times10^{{-3}})\,\text{{N/m}}$."),
             ("Evaluate", rf"$T={latex_expr(ans)}\times10^{{-3}}\,\text{{N/m}}$.")],
            f"sympy: h rho g r/2 = {ans} mN/m.")


class P07CapillaryTangentAngle(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2020 JEE-P07-0053: tangents at opposite
    ends of the meniscus make 60 degrees, so the contact angle is 30 degrees)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_capillary_tangent_angle"
    difficulty = "hard"; tags = ["surface-tension", "capillary", "contact-angle"]

    def make(self, rng: SeededRNG):
        phi = rng.choice([60, 90, 120])
        Ts, rs = rng.choice([("0.04", "0.1"), ("0.05", "0.1"), ("0.06", "0.1"), ("0.06", "0.2"), ("0.04", "0.2"), ("0.03", "0.1")])
        th = sp.pi * phi / 360
        h0 = 20 * R(Ts) / R(rs); ans = h0 * sp.cos(th)
        return _p07_out(
            rf"A vertical glass capillary tube of radius $r={rs}\,\text{{mm}}$ dips in a liquid of surface tension $T={Ts}\,\text{{N/m}}$ and "
            r"density $1000\,\text{kg/m}^3$, and the liquid rises in it. The two tangents to the meniscus, drawn at the liquid-glass "
            rf"contact points on opposite sides, make an angle of $\varphi={phi}^\circ$ with each other. Taking $g=10\,\text{{m/s}}^2$, the "
            r"height of the liquid column is (in cm)",
            _p07_num(rng, [ans, h0, h0 * sp.sin(th), 2 * ans]),
            r"Each tangent makes the contact angle $\theta$ with the vertical wall, so $\varphi=2\theta$.",
            [("Contact angle", rf"$\theta=\dfrac{{{phi}^\circ}}2={phi // 2}^\circ$."),
             ("Height", rf"$h=\dfrac{{2T\cos\theta}}{{\rho gr}}={latex_expr(h0)}\cos{phi // 2}^\circ={latex_expr(ans)}\,\text{{cm}}$.")],
            f"sympy: h0*cos(phi/2) = {ans}.")


class P07DepressionRiseRadiusRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2019 JEE-P07-0055: mercury is depressed by
    the same height by which water rises, find r1/r2)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_depression_rise_radius_ratio"
    difficulty = "hard"; tags = ["surface-tension", "capillary", "contact-angle"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 6, 8, 9])); b = sp.Integer(rng.choice([4, 5, 10, 12]))
        # (120, 60) is left out: the two cosines would cancel and hide the contact angles
        t1, t2 = rng.choice([(120, 0), (135, 0), (135, 60)])
        c1 = -sp.cos(sp.pi * t1 / 180); c2 = sp.cos(sp.pi * t2 / 180)
        ans = a * c1 / (b * c2)
        return _p07_out(
            rf"The surface tension of a liquid $P$ is $a={a}$ times that of a liquid $Q$, and its density is $b={b}$ times that of $Q$. Their "
            rf"angles of contact with a tube material are $\theta_P={t1}^\circ$ and $\theta_Q={t2}^\circ$. $P$ is depressed by $h$ in a tube "
            r"of radius $r_1$, while $Q$ rises by the same height $h$ in a tube of radius $r_2$ of that material. The ratio "
            r"$\dfrac{r_1}{r_2}$ is",
            _p07_num(rng, [ans, 1 / ans, a / b, a * b, b / a]),
            r"$h=\dfrac{2T|\cos\theta|}{\rho gr}$ for both the depression and the rise.",
            [("Equate the two heights", r"$\dfrac{T_P|\cos\theta_P|}{\rho_Pr_1}=\dfrac{T_Q\cos\theta_Q}{\rho_Qr_2}$."),
             ("Ratio", rf"$\dfrac{{r_1}}{{r_2}}=\dfrac{{{a}}}{{{b}}}\cdot\dfrac{{{latex_expr(c1)}}}{{{latex_expr(c2)}}}={latex_expr(ans)}$.")],
            f"sympy: a|cosP|/(b cosQ) = {ans}.")


class P07CapillaryMassScaling(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2019 JEE-P07-0056: mass M rises in a tube
    of radius r, mass 2M rises in a tube of radius 2r)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_capillary_mass_scaling"
    difficulty = "easy"; tags = ["surface-tension", "capillary", "ratio"]

    def make(self, rng: SeededRNG):
        k = R(*rng.choice([(2, 1), (3, 1), (4, 1), (1, 2), (3, 2), (5, 2)]))
        M = sp.Integer(rng.choice([4, 6, 8, 12, 20]))
        ans = M * k
        return _p07_out(
            rf"The mass of water that rises in a vertical capillary tube of radius $r$ is $M={M}\,\text{{mg}}$. The mass of water that rises "
            rf"in a tube of the same material of radius $kr$ with $k={latex_expr(k)}$ is (in mg)",
            _p07_num(rng, [ans, M * k**2, M / k, M]),
            r"$m=\pi r^2h\rho$ with $h\propto\dfrac1r$, so $m\propto r$.",
            [("Support by surface tension", r"$mg=2\pi rT\cos\theta$, so $m\propto r$."),
             ("Scale", rf"$m={latex_expr(k)}\cdot{M}={latex_expr(ans)}\,\text{{mg}}$.")],
            f"sympy: M*k = {ans}.")


class P07UTubeLevelDifference(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2021 JEE-P07-0046: U-tube with bores of
    5 mm and 8 mm, difference of the water levels)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_utube_level_difference"
    difficulty = "hard"; tags = ["surface-tension", "capillary"]
    POOL = [(Ts, a, b) for Ts in ("0.05", "0.06", "0.07", "0.075") for a, b in ((1, 2), (1, 4), (2, 4), (2, 5), (3, 6), (4, 8), (2, 3), (5, 10))
            if (400 * R(Ts) * (R(1, a) - R(1, b))).is_integer]

    def make(self, rng: SeededRNG):
        Ts, a, b = rng.choice(self.POOL)
        k = 400 * R(Ts); ans = k * (R(1, a) - R(1, b))
        return _p07_out(
            rf"Two narrow bores of diameters $d_1={a}\,\text{{mm}}$ and $d_2={b}\,\text{{mm}}$ are joined to form a U-tube open at both ends. It "
            rf"contains a liquid of surface tension $T={Ts}\,\text{{N/m}}$, density $1000\,\text{{kg/m}}^3$ and angle of contact $0^\circ$. Taking "
            r"$g=10\,\text{m/s}^2$, the difference of the liquid levels in the two limbs is (in mm)",
            _p07_num(rng, [ans, ans / 2, k * (R(1, a) + R(1, b)), k / a]),
            r"$\Delta h=\dfrac{2T}{\rho g}\left(\dfrac1{r_1}-\dfrac1{r_2}\right)$, with radii equal to half the diameters.",
            [("Pressure at the common lower level", r"$P_0-\dfrac{2T}{r_1}+\rho gh_1=P_0-\dfrac{2T}{r_2}+\rho gh_2$."),
             ("Level difference",
              rf"$h_1-h_2=\dfrac{{4\cdot{Ts}}}{{1000\cdot10}}\left(\dfrac1{{{a}}}-\dfrac1{{{b}}}\right)\times10^3\,\text{{m}}={latex_expr(ans)}\,\text{{mm}}$.")],
            f"sympy: 4T/(rho g)(1/d1-1/d2) = {ans} mm.")


class P07ContactCosineRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P07-0014: sign of
    K = cos(theta_A)/cos(theta_B) decides the shape of the two menisci)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_contact_cosine_ratio"
    difficulty = "medium"; tags = ["surface-tension", "contact-angle", "meniscus"]
    RISE = r"\text{rises with a concave meniscus}"
    FALL = r"\text{is depressed with a convex meniscus}"
    FLAT = r"\text{shows a flat meniscus and no rise}"
    WRONG = r"\text{rises with a convex meniscus}"

    def make(self, rng: SeededRNG):
        K = R(*rng.choice([(-1, 2), (-2, 3), (-3, 4), (1, 2), (2, 3), (3, 4), (0, 1)]))
        up = rng.choice([True, False])
        cosA = K if up else -K
        gold = self.FLAT if K == 0 else (self.RISE if cosA > 0 else self.FALL)
        rest = [x for x in (self.RISE, self.FALL, self.FLAT, self.WRONG) if x != gold]
        sign = "zero" if cosA == 0 else ("positive" if cosA > 0 else "negative")
        return _p07_out(
            r"Two liquids $A$ and $B$ have contact angles $\theta_A$ and $\theta_B$ in the same capillary tube, and "
            rf"$K=\dfrac{{\cos\theta_A}}{{\cos\theta_B}}$ with $K={latex_expr(K)}$. Liquid $B$ {'rises' if up else 'is depressed'} in the "
            r"tube. In the same tube, liquid $A$",
            build_options_text(rng, [gold] + rest, [0]),
            r"$\cos\theta>0$: concave meniscus and rise. $\cos\theta<0$: convex meniscus and depression. $\cos\theta=0$: flat.",
            [("Sign for B", rf"$B$ {'rises' if up else 'is depressed'}, so $\cos\theta_B$ is {'positive' if up else 'negative'}."),
             ("Sign for A", rf"$\cos\theta_A=K\cos\theta_B$ is {sign}."),
             ("Conclusion", rf"Liquid $A$ ${gold}$.")],
            f"sympy: sign(K*cosB) = {sp.sign(cosA)}.")


class P07CapillaryRelationSet(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P07-0001: two liquids of equal
    density in tubes with r1 > r2, consistent relation of heights and
    surface tensions)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_capillary_relation_set"
    difficulty = "medium"; tags = ["surface-tension", "capillary", "comparison"]
    REL = {1: ">", 0: "=", -1: "<"}

    def make(self, rng: SeededRNG):
        given, unknown, same = rng.choice([("r", "T", "densities"), (r"\rho", "T", "tube radii"), ("r", r"\rho", "surface tensions")])
        k = rng.choice([2, 3, 4]); s = rng.choice([1, -1])
        # h * r * rho / T is constant: sh + s = st (unknown T) or sh + s + su = 0 (unknown rho)
        flip = 1 if unknown == "T" else -1
        good, bad = [], []
        for sh in (1, 0, -1):
            for su in (1, 0, -1):
                need = flip * su           # sign of h1*x1/(h2*x2)
                ok = (sh == -s) or (need == s)
                (good if ok else bad).append((sh, su))
        pick = rng.choice(good)
        opts = [pick] + rng.sample(bad, 3)
        lab = lambda t: rf"h_1{self.REL[t[0]]}h_2\text{{ and }}{unknown}_1{self.REL[t[1]]}{unknown}_2"
        rel = rf"{given}_1={k}{given}_2" if s == 1 else rf"{given}_2={k}{given}_1"
        prod = rf"\dfrac{{h_1{given}_1}}{{h_2{given}_2}}=" + (r"\dfrac{T_1}{T_2}" if unknown == "T" else r"\dfrac{\rho_2}{\rho_1}")
        side = {1: "greater than $1$", 0: "equal to $1$", -1: "less than $1$"}
        # for every wrong pair the left side is fixed on side s of 1 and the right side is not
        reject = [rf"For ${lab(t)}$ the left side is {side[s]} but the right side is {side[flip * t[1]]}, so it is impossible."
                  for t in opts[1:]]
        factor = str(k) if s == 1 else rf"\dfrac1{k}"
        if pick[0] == -s:
            accept = (rf"For ${lab(pick)}$ the left side is ${factor}$ times a number {side[-s]}. "
                      rf"It can therefore be {side[flip * pick[1]]}, as the right side is, so this pair is possible.")
        else:
            accept = rf"For ${lab(pick)}$ both sides are {side[s]}, so this pair is possible."
        return _p07_out(
            rf"Two liquids rise to heights $h_1$ and $h_2$ in two capillary tubes with zero angle of contact. The {same} are equal in the "
            rf"two cases and ${rel}$. Which one of the following pairs of relations is possible?",
            build_options_text(rng, [lab(t) for t in opts], [0]),
            r"$h=\dfrac{2T}{\rho gr}$, so $\dfrac{h\rho r}{T}$ has the same value in both cases.",
            [("Relation between the two cases", rf"With equal {same}, ${prod}$, and ${rel}$."),
             ("Rule out three pairs", " ".join(reject)),
             ("Correct pair", accept)],
            "sympy: sign analysis of h*rho*r/T = const.")


_P07_TRUE = [
    "The surface tension of water decreases when its temperature rises",
    "Molecules at a liquid surface have more potential energy than those in the interior",
    "Adding a detergent to water lowers its surface tension",
    "Dissolving common salt in water raises its surface tension",
    "The angle of contact depends on both the solid and the liquid",
    "Water rises less in a given capillary tube when the water is hot than when it is cold",
    "A small free liquid drop is spherical because a sphere has the least area for a given volume",
    "The surface tension of a liquid vanishes at its critical temperature",
    "Water wets clean glass because water-glass adhesion is stronger than water-water cohesion",
    "Among bubbles of the same soap solution, the smaller one has the greater excess pressure",
]
_P07_FALSE = [
    "Soap solution has a higher surface tension than pure water",
    "Water rises to the same height in a wide and in a narrow capillary tube of the same glass",
    "A liquid that neither rises nor falls in a capillary tube has a contact angle of zero degrees",
    "Molecules in the interior of a liquid have more potential energy than those at its surface",
    "Mercury rises in a glass capillary tube because its contact angle with glass is acute",
    "Water overflows from a capillary tube that is shorter than the calculated rise",
    "Air flows from the larger to the smaller of two connected bubbles of the same soap solution",
    "The surface tension of a liquid increases when its surface area is increased",
    "Cohesion is the attraction between molecules of two different substances",
    "A soap bubble and a drop of equal radius and equal surface tension have equal excess pressures",
]
_P07_WHY = {**{t: "true" for t in _P07_TRUE}, **{f: "false" for f in _P07_FALSE}}


class P07StatementPair(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P07-0008, 2025 0010, 2024
    0020/0022/0023/0024: two-statement questions on surface-molecule energy,
    soap, impurities, temperature, contact angle and capillary rise)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_statement_pair"
    difficulty = "easy"; tags = ["surface-tension", "statements", "concept"]
    OPTS = {(True, True): r"\text{Both I and II are true}", (True, False): r"\text{I is true but II is false}",
            (False, True): r"\text{I is false but II is true}", (False, False): r"\text{Both I and II are false}"}

    def make(self, rng: SeededRNG):
        t1, t2 = rng.choice([True, False]), rng.choice([True, False])
        s1 = rng.choice(_P07_TRUE if t1 else _P07_FALSE)
        s2 = rng.choice(_P07_TRUE if t2 else _P07_FALSE)
        assert s1 != s2
        gold = self.OPTS[(t1, t2)]
        return _p07_out(
            f"Two statements are given. Statement I: {s1}. Statement II: {s2}. Choose the correct option.",
            build_options_text(rng, [gold] + [v for v in self.OPTS.values() if v != gold], [0]),
            r"Judge each statement separately using $\Delta P=\dfrac{4T}r$ (bubble), $\Delta P=\dfrac{2T}r$ (drop), $h=\dfrac{2T\cos\theta}{\rho gr}$ and the molecular picture of a surface.",
            [("Statement I", f"{_P07_REASON[s1]} So Statement I is {_P07_WHY[s1]}."),
             ("Statement II", f"{_P07_REASON[s2]} So Statement II is {_P07_WHY[s2]}."),
             ("Choose", f"The correct option is ${gold}$.")],
            f"truth table: I={t1}, II={t2}.")


_P07_REASON = {
    _P07_TRUE[0]: "Heating weakens the cohesive attraction between the molecules, so the surface tension of water falls.",
    _P07_TRUE[1]: "Work must be done against cohesion to bring a molecule to the surface, so surface molecules have extra energy.",
    _P07_TRUE[2]: "Detergent molecules collect at the surface and weaken the attraction there.",
    _P07_TRUE[3]: "A highly soluble salt strengthens the attraction in the liquid, so the surface tension rises slightly.",
    _P07_TRUE[4]: "The angle is set by the balance of adhesion with the solid and cohesion in the liquid.",
    _P07_TRUE[5]: "The rise is proportional to the surface tension, which is smaller for hot water, and this effect dominates.",
    _P07_TRUE[6]: "Surface energy is proportional to area, and it is least for a sphere.",
    _P07_TRUE[7]: "At the critical temperature the liquid and its vapour become indistinguishable and no surface remains.",
    _P07_TRUE[8]: "Stronger adhesion makes the contact angle acute, so water spreads on clean glass.",
    _P07_TRUE[9]: r"The excess pressure $\dfrac{4T}r$ is inversely proportional to the radius.",
    _P07_FALSE[0]: "Soap lowers the surface tension of water.",
    _P07_FALSE[1]: r"The rise $h=\dfrac{2T\cos\theta}{\rho gr}$ is inversely proportional to the radius, so it is greater in the narrow tube.",
    _P07_FALSE[2]: r"No rise or fall needs $\cos\theta=0$, which means a contact angle of $90^\circ$.",
    _P07_FALSE[3]: "It is the surface molecules that have the extra potential energy.",
    _P07_FALSE[4]: "Mercury has an obtuse contact angle with glass and is depressed.",
    _P07_FALSE[5]: "At the top the meniscus becomes flatter until the pressures balance, and the water does not overflow.",
    _P07_FALSE[6]: "The smaller bubble has the greater pressure, so air flows from the smaller to the larger one.",
    _P07_FALSE[7]: "Surface tension depends on the liquid and its temperature, not on the area.",
    _P07_FALSE[8]: "That attraction is adhesion. Cohesion acts between molecules of the same substance.",
    _P07_FALSE[9]: r"The bubble has two surfaces and excess pressure $\dfrac{4T}r$, twice the $\dfrac{2T}r$ of the drop.",
}


class P07StatementSelect(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P07-0012: select the correct
    statements from a lettered list; the viscosity and flow statements of the
    source belong to P08 and are replaced by surface-tension facts)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_statement_select"
    difficulty = "medium"; tags = ["surface-tension", "statements", "concept"]

    def make(self, rng: SeededRNG):
        i, j = sorted(rng.sample(range(4), 2))
        trues = iter(rng.sample(_P07_TRUE, 2)); falses = iter(rng.sample(_P07_FALSE, 2))
        items = [next(trues) if n in (i, j) else next(falses) for n in range(4)]
        # the two "molecule energy" facts would answer each other in one list
        assert not (_P07_TRUE[1] in items and _P07_FALSE[3] in items)
        L = "PQRS"
        pairs = [(a, b) for a in range(4) for b in range(a + 1, 4) if (a, b) != (i, j)]
        lab = lambda t: rf"\text{{{L[t[0]]} and {L[t[1]]} only}}"
        gold = lab((i, j))
        return _p07_out(
            "Consider the following statements. " + " ".join(f"({L[n]}) {s}." for n, s in enumerate(items))
            + " The correct statements are",
            build_options_text(rng, [gold] + [lab(t) for t in rng.sample(pairs, 3)], [0]),
            "Judge every statement separately, then collect the true ones.",
            [(f"Statement {L[n]}", f"{_P07_REASON[s]} So ({L[n]}) is {_P07_WHY[s]}.") for n, s in enumerate(items)],
            f"truth table: {L[i]} and {L[j]} true.")


class P07AssertionReason(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2022 JEE-P07-0040: grease stains are not
    removed by water because the angle of contact is obtuse; the assertion
    and reason pairs here are written afresh)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_assertion_reason"
    difficulty = "medium"; tags = ["surface-tension", "assertion-reason", "concept"]
    OPTS = {"E": r"\text{A and R are true; R explains A}", "N": r"\text{A and R are true; R does not explain A}",
            "TF": r"\text{A is true but R is false}", "FT": r"\text{A is false but R is true}"}
    PAIRS = [
        ("Rainwater stands in rounded beads on a freshly waxed car", "Water makes an obtuse angle of contact with wax", "E",
         "An obtuse contact angle means that water does not wet or spread on the wax, so it gathers into beads. The reason is the cause of the assertion."),
        ("Very small raindrops are almost spherical", "For a given volume a sphere has the least surface area", "E",
         "Surface energy is proportional to area, so a tiny drop takes the shape of least area. The reason is the cause of the assertion."),
        ("The excess pressure in a soap bubble is twice that in a liquid drop of equal radius and equal surface tension",
         "A soap bubble has two free surfaces while a liquid drop has one", "E",
         r"Each free surface adds $\dfrac{2T}r$, so the bubble has $\dfrac{4T}r$. The reason is the cause of the assertion."),
        ("Hot water rises less than cold water in the same capillary tube", "The surface tension of water decreases as its temperature rises", "E",
         r"The rise $\dfrac{2T\cos\theta}{\rho gr}$ falls with $T$. The reason is the cause of the assertion."),
        ("The mercury level in a glass capillary tube is depressed", "The angle of contact of mercury with glass is acute", "TF",
         "Mercury is depressed because its angle of contact with glass is obtuse, so the reason is false."),
        ("A greased steel needle can rest on the surface of water", "The surface tension of water becomes zero at its critical temperature", "N",
         "Both statements are true, but the needle is held up by the surface tension at room temperature. The reason is unrelated."),
        ("Water overflows from the top of a capillary tube of insufficient length", "The radius of curvature of a meniscus can change to balance the pressure", "FT",
         "The meniscus only becomes flatter at the top, so the water does not overflow. The assertion is false and the reason is true."),
        ("Adding a detergent increases the surface tension of water", "The surface tension equals the surface energy per unit area", "FT",
         "Detergents lower the surface tension, so the assertion is false. The reason is a correct definition."),
        ("A small soap bubble has a larger excess pressure than a big one of the same solution",
         "Soap solution has a smaller surface tension than pure water", "N",
         r"Both statements are true, but the assertion follows from $\Delta P=\dfrac{4T}r$ and not from the value for pure water."),
    ]

    def make(self, rng: SeededRNG):
        a, r, code, why = rng.choice(self.PAIRS)
        gold = self.OPTS[code]
        return _p07_out(
            f"An assertion and a reason are given. Assertion (A): {a}. Reason (R): {r}. Choose the correct option.",
            build_options_text(rng, [gold] + [v for v in self.OPTS.values() if v != gold], [0]),
            "First decide whether A and R are true. Only when both are true, ask whether R is the cause of A.",
            [("Judge A and R", why), ("Choose", f"The correct option is ${gold}$.")],
            f"assertion-reason table: {code}.")


class P07UnitForms(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2015 WBJEE-SOLVED-130: unit of surface
    tension; JEE Main 2023 JEE-P01-0117 lists it as kg s^-2)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_unit_forms"
    difficulty = "easy"; tags = ["surface-tension", "units"]
    FORMS = {
        "surface tension": [r"\text{N m}^{-1}", r"\text{J m}^{-2}", r"\text{kg s}^{-2}"],
        "surface energy": [r"\text{N m}", r"\text{J}", r"\text{kg m}^{2}\text{ s}^{-2}"],
        "excess pressure in a drop": [r"\text{N m}^{-2}", r"\text{J m}^{-3}", r"\text{kg m}^{-1}\text{ s}^{-2}"],
        "surface energy per unit area": [r"\text{N m}^{-1}", r"\text{kg s}^{-2}"],
        "force due to surface tension": [r"\text{N}", r"\text{J m}^{-1}", r"\text{kg m s}^{-2}"],
    }
    BASIC = {
        "surface tension": "force per unit length", "surface energy": "work done in creating a surface",
        "excess pressure in a drop": "force per unit area", "surface energy per unit area": "work per unit area",
        "force due to surface tension": "surface tension multiplied by length",
    }
    WORKING = {
        ("g", r"\text{N m}^{-1}"): r"\dfrac{\text{N}}{\text{m}}=\text{N m}^{-1}",
        ("g", r"\text{J m}^{-2}"): r"\dfrac{\text{N}}{\text{m}}=\dfrac{\text{N m}}{\text{m}^2}=\text{J m}^{-2}",
        ("g", r"\text{kg s}^{-2}"): r"\dfrac{\text{N}}{\text{m}}=\dfrac{\text{kg m s}^{-2}}{\text{m}}=\text{kg s}^{-2}",
        ("e", r"\text{N m}"): r"\text{N}\times\text{m}=\text{N m}",
        ("e", r"\text{J}"): r"\text{N}\times\text{m}=\text{N m}=\text{J}",
        ("e", r"\text{kg m}^{2}\text{ s}^{-2}"): r"\text{N}\times\text{m}=\text{kg m s}^{-2}\times\text{m}=\text{kg m}^{2}\text{ s}^{-2}",
        ("p", r"\text{N m}^{-2}"): r"\dfrac{\text{N}}{\text{m}^2}=\text{N m}^{-2}",
        ("p", r"\text{J m}^{-3}"): r"\dfrac{\text{N}}{\text{m}^2}=\dfrac{\text{N m}}{\text{m}^3}=\text{J m}^{-3}",
        ("p", r"\text{kg m}^{-1}\text{ s}^{-2}"): r"\dfrac{\text{N}}{\text{m}^2}=\dfrac{\text{kg m s}^{-2}}{\text{m}^2}=\text{kg m}^{-1}\text{ s}^{-2}",
        ("f", r"\text{N}"): r"\dfrac{\text{N}}{\text{m}}\times\text{m}=\text{N}",
        ("f", r"\text{J m}^{-1}"): r"\dfrac{\text{N}}{\text{m}}\times\text{m}=\text{N}=\dfrac{\text{N m}}{\text{m}}=\text{J m}^{-1}",
        ("f", r"\text{kg m s}^{-2}"): r"\dfrac{\text{N}}{\text{m}}\times\text{m}=\text{N}=\text{kg m s}^{-2}",
    }
    CLASS = {"surface tension": "g", "surface energy per unit area": "g", "surface energy": "e",
             "excess pressure in a drop": "p", "force due to surface tension": "f"}

    def make(self, rng: SeededRNG):
        name = rng.choice(list(self.FORMS))
        gold = rng.choice(self.FORMS[name])
        others = [n for n in ("surface tension", "surface energy", "excess pressure in a drop", "force due to surface tension")
                  if self.CLASS[n] != self.CLASS[name]]
        names = rng.sample(others, 3)
        wrong = [rng.choice(self.FORMS[n]) for n in names]
        return _p07_out(
            rf"Which of the following is a correct SI unit of $\text{{{name}}}$?",
            build_options_text(rng, [gold] + wrong, [0]),
            r"$1\,\text{N}=1\,\text{kg m s}^{-2}$ and $1\,\text{J}=1\,\text{N m}$.",
            [("Meaning of the quantity", f"The {name} is {self.BASIC[name]}."),
             ("Convert the unit", rf"${self.WORKING[self.CLASS[name], gold]}$."),
             ("Other options", " ".join(rf"${w}$ is a unit of {n}." for w, n in zip(wrong, names)))],
            f"dimension class of {name}.")


class P07SameDimensions(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2026 Q69, mapped to P07: dimension of
    pressure compared with stress, strain, Young's modulus and surface
    tension; authored as a single-correct item)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_same_dimensions"
    difficulty = "easy"; tags = ["surface-tension", "dimensions"]
    # every item asks about a quantity of this unit
    TARGETS = ["surface tension", "surface energy per unit area", "excess pressure", "surface energy", "angle of contact"]
    DIMS = {
        r"[MT^{-2}]": ["surface tension", "surface energy per unit area", "force constant of a spring"],
        r"[ML^{-1}T^{-2}]": ["excess pressure", "stress", "Young's modulus", "energy per unit volume"],
        r"[ML^{2}T^{-2}]": ["surface energy", "work", "torque"],
        r"[M^{0}L^{0}T^{0}]": ["strain", "angle of contact", "relative density"],
        r"[MLT^{-2}]": ["force", "weight"],
        r"[ML^{-1}T^{-1}]": ["coefficient of viscosity"],
        r"[MLT^{-1}]": ["momentum", "impulse"],
    }

    def make(self, rng: SeededRNG):
        target = rng.choice(self.TARGETS)
        dim = next(d for d, names in self.DIMS.items() if target in names)
        gold = rng.choice([x for x in self.DIMS[dim] if x != target])
        others = rng.sample([d for d in self.DIMS if d != dim], 3)
        wrong = [rng.choice(self.DIMS[d]) for d in others]
        return _p07_out(
            rf"The dimensions of $\text{{{target}}}$ are the same as those of",
            build_options_text(rng, [rf"\text{{{x}}}" for x in [gold] + wrong], [0]),
            "Reduce each quantity to its base dimensions and compare.",
            [("Dimensions of the given quantity", rf"$\text{{{target}}}$ has dimensions ${dim}$."),
             ("Match", rf"$\text{{{gold}}}$ also has dimensions ${dim}$."),
             ("Other options", " ".join(rf"$\text{{{w}}}$ has dimensions ${d}$." for w, d in zip(wrong, others)))],
            f"dimension table: {dim}.") | {"dedup_key": tuple(sorted((target, gold)))}


class P07Proportionality(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2026 Q70: capillary height inversely
    proportional to which quantities). "Angle of contact" is never offered as
    an option: the height varies with its cosine, not with the angle."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_proportionality"
    difficulty = "easy"; tags = ["surface-tension", "capillary", "proportionality"]
    CASES = {
        "height of a liquid column raised in a capillary tube": (
            r"h=\dfrac{2T\cos\theta}{\rho gr}",
            {"d": ["surface tension", "cosine of the angle of contact"],
             "i": ["radius of the tube", "density of the liquid", "acceleration due to gravity"]}, []),
        "mass of the liquid raised in a capillary tube": (
            r"m=\dfrac{2\pi rT\cos\theta}{g}",
            {"d": ["surface tension", "cosine of the angle of contact", "radius of the tube"], "i": ["acceleration due to gravity"]},
            ["density of the liquid"]),
        "excess pressure inside a soap bubble": (
            r"\Delta P=\dfrac{4T}{r}",
            {"d": ["surface tension"], "i": ["radius of the bubble"]},
            ["density of the solution", "acceleration due to gravity", "atmospheric pressure"]),
    }

    def make(self, rng: SeededRNG):
        # the capillary height is the cited family, so it is drawn most often
        name = rng.choice(list(self.CASES)[:1] * 3 + list(self.CASES)[1:]); way = rng.choice(["d", "i"])
        formula, table, neither = self.CASES[name]
        gold = rng.choice(table[way])
        pool = table["i" if way == "d" else "d"] + neither
        if len(pool) < 3:
            pool = pool + ["atmospheric pressure"]
        wrong = rng.sample(pool, 3)
        word = "directly" if way == "d" else "inversely"
        return _p07_out(
            rf"With all other quantities kept constant, the $\text{{{name}}}$ is {word} proportional to the",
            build_options_text(rng, [rf"\text{{{x}}}" for x in [gold] + wrong], [0]),
            r"A quantity $y$ is directly proportional to $x$ if $y\propto x$, and inversely proportional if $y\propto x^{-1}$.",
            [("Use the formula", rf"${formula}$."),
             ("Read the power", f"The {gold} appears to the power ${'1' if way == 'd' else '-1'}$, "
                                f"so the dependence is {word} proportional. None of the other options has this power.")],
            f"exponent of {gold} in the formula.")


class P07ShortTubeMeniscus(BaseGenerator):
    """Tier 2 — canonical in-scope gap (study pack section 3: capillary tube of
    insufficient length, meniscus radius R' = R h / l)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_short_tube_meniscus"
    difficulty = "hard"; tags = ["surface-tension", "capillary", "meniscus"]
    # r in micrometres, h in cm: 1200 <= r h <= 1500 means T = rho g r h/2 is 0.060 to 0.075 N/m, as for water
    POOL = [(r, h, l) for r in (100, 120, 125, 140, 150, 160, 200, 240, 250, 300) for h in range(4, 16) for l in range(3, 13)
            if l < h and (r * h) % l == 0 and 1200 <= r * h <= 1500]

    def make(self, rng: SeededRNG):
        r, h, l = (sp.Integer(x) for x in rng.choice(self.POOL))
        ans = r * h / l
        return _p07_out(
            rf"Water with zero angle of contact would rise to $h={h}\,\text{{cm}}$ in a long capillary tube of radius $r={r}\,\mu\text{{m}}$. "
            rf"The tube is lowered until only $\ell={l}\,\text{{cm}}$ of it is above the water surface. The radius of curvature of the "
            r"meniscus at the top of the tube is (in $\mu\text{m}$)",
            _p07_num(rng, [ans, r, r * l / h, 2 * ans]),
            r"The water does not overflow. The meniscus flattens until $\ell R'=hr$.",
            [("Pressure balance", r"$\dfrac{2T}{R'}=\rho g\ell$ and $\dfrac{2T}{r}=\rho gh$, so $R'\ell=rh$."),
             ("Substitute", rf"$R'=\dfrac{{{r}\cdot{h}}}{{{l}}}={latex_expr(ans)}\,\mu\text{{m}}$.")],
            f"sympy: r h/l = {ans}.")


class P07FilmSliderForce(BaseGenerator):
    """Tier 2 — canonical in-scope gap (definition of surface tension: soap
    film on a frame pulls a sliding wire with force 2Tl)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_film_slider_force"
    difficulty = "easy"; tags = ["surface-tension", "film", "force"]

    def make(self, rng: SeededRNG):
        Ts = rng.choice(["0.02", "0.03", "0.04", "0.05"]); L = sp.Integer(rng.choice([5, 10, 15, 20, 25]))
        ans = 20 * R(Ts) * L
        return _p07_out(
            rf"A soap film of surface tension $T={Ts}\,\text{{N/m}}$ is formed on a rectangular wire frame. One side of the frame is a light "
            rf"wire of length $L={L}\,\text{{cm}}$ that slides without friction. The force needed to hold this wire at rest is (in "
            r"$10^{-3}\,\text{N}$)",
            _p07_num(rng, [ans, ans / 2, 2 * ans, 3 * ans]),
            r"A soap film has two surfaces, so it pulls the wire with $F=2TL$.",
            [("Force from both surfaces", rf"$F=2\cdot{Ts}\cdot{L}\times10^{{-2}}\,\text{{N}}$."),
             ("Evaluate", rf"$F={latex_expr(ans)}\times10^{{-3}}\,\text{{N}}$.")],
            f"sympy: 2TL = {ans} mN.")


class P07RingPullForce(BaseGenerator):
    """Tier 2 — canonical in-scope gap (force due to surface tension on a thin
    ring lifted from a liquid surface, F = 4 pi r T)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_ring_pull_force"
    difficulty = "medium"; tags = ["surface-tension", "force"]

    def make(self, rng: SeededRNG):
        Ts = rng.choice(["0.02", "0.03", "0.05", "0.07"]); r = sp.Integer(rng.choice([2, 3, 4, 5, 10]))
        ans = 40 * R(Ts) * r
        return _p07_out(
            rf"A thin horizontal wire ring of radius $r={r}\,\text{{cm}}$ is lifted gently from the surface of a liquid of surface tension "
            rf"$T={Ts}\,\text{{N/m}}$. The angle of contact is $0^\circ$. The extra upward force, besides the weight of the ring, needed to "
            r"pull it off is $\alpha\pi\times10^{-3}\,\text{N}$. The value of $\alpha$ is",
            _p07_num(rng, [ans, ans / 2, 2 * ans, ans / 4]),
            r"The liquid film pulls on the inner and the outer circumference: $F=2\cdot2\pi rT$.",
            [("Length of contact", rf"$2\cdot2\pi r=4\pi\cdot{r}\times10^{{-2}}\,\text{{m}}$."),
             ("Force", rf"$F=4\pi\cdot{r}\times10^{{-2}}\cdot{Ts}={latex_expr(ans)}\pi\times10^{{-3}}\,\text{{N}}$.")],
            f"sympy: 4 pi r T = {ans} pi mN.")


class P07FloatingNeedle(BaseGenerator):
    """Tier 2 — canonical in-scope gap (needle resting on water, largest mass
    from 2TL = mg)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_floating_needle"
    difficulty = "medium"; tags = ["surface-tension", "force", "floatation"]

    def make(self, rng: SeededRNG):
        Ts = rng.choice(["0.05", "0.06", "0.07"]); L = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        ans = 2000 * R(Ts) * L
        return _p07_out(
            rf"A greased needle of length $L={L}\,\text{{cm}}$ rests on the surface of water of surface tension $T={Ts}\,\text{{N/m}}$. Neglect "
            r"buoyancy and the ends of the needle, and take $g=10\,\text{m/s}^2$. The largest mass that the surface tension can support is "
            r"(in mg)",
            _p07_num(rng, [ans, ans / 2, 2 * ans, ans / 4]),
            r"The surface pulls along both sides of the needle, at most vertically: $mg=2TL$.",
            [("Largest upward force", rf"$F=2\cdot{Ts}\cdot{L}\times10^{{-2}}\,\text{{N}}$."),
             ("Mass", rf"$m=\dfrac{{F}}{{g}}={latex_expr(ans)}\times10^{{-6}}\,\text{{kg}}={latex_expr(ans)}\,\text{{mg}}$.")],
            f"sympy: 2TL/g = {ans} mg.")


class P07FilmAreaWork(BaseGenerator):
    """Tier 2 — canonical in-scope gap (work done in enlarging a plane soap
    film, W = 2T times the change of area)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_film_area_work"
    difficulty = "easy"; tags = ["surface-tension", "film", "work"]

    def make(self, rng: SeededRNG):
        Ts = rng.choice(["0.02", "0.03", "0.04", "0.05"])
        a, b = (sp.Integer(x) for x in rng.choice([(4, 5), (5, 6), (6, 8), (10, 6), (5, 10)]))
        c, d = (sp.Integer(x) for x in rng.choice([(8, 10), (10, 11), (10, 12), (15, 8)]))
        A1, A2 = a * b, c * d; ans = 200 * R(Ts) * (A2 - A1)
        return _p07_out(
            rf"A plane soap film of surface tension $T={Ts}\,\text{{N/m}}$ is stretched from ${a}\,\text{{cm}}\times{b}\,\text{{cm}}$ to "
            rf"${c}\,\text{{cm}}\times{d}\,\text{{cm}}$. The work done is (in $10^{{-6}}\,\text{{J}}$)",
            _p07_num(rng, [ans, ans / 2, 200 * R(Ts) * A2, 200 * R(Ts) * (A2 + A1)]),
            r"A soap film has two surfaces: $W=2T\,(A_2-A_1)$.",
            [("Change of area of one face", rf"$A_2-A_1={A2}-{A1}={A2 - A1}\,\text{{cm}}^2$."),
             ("Work", rf"$W=2\cdot{Ts}\cdot{A2 - A1}\times10^{{-4}}={latex_expr(ans)}\times10^{{-6}}\,\text{{J}}$.")],
            f"sympy: 2T dA = {ans} uJ.")


class P07PlatesFilmForce(BaseGenerator):
    """Tier 2 — canonical in-scope gap (two wetted plates held together by a
    thin water film, F = 2AT/d)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_plates_film_force"
    difficulty = "hard"; tags = ["surface-tension", "film", "force"]
    POOL = [(Ts, A, ds) for Ts in ("0.05", "0.06", "0.07") for A in (10, 20, 25, 50, 80, 100) for ds in ("0.05", "0.1", "0.2")
            if (R(Ts) * A / (5 * R(ds))).is_integer]

    def make(self, rng: SeededRNG):
        Ts, A, ds = rng.choice(self.POOL)
        ans = R(Ts) * A / (5 * R(ds))
        return _p07_out(
            rf"A drop of water of surface tension $T={Ts}\,\text{{N/m}}$ is pressed between two glass plates into a thin film of area "
            rf"$A={A}\,\text{{cm}}^2$ and thickness $d={ds}\,\text{{mm}}$. The water wets the glass completely (contact angle $0^\circ$). The "
            r"normal force needed to pull the plates apart is (in newtons)",
            _p07_num(rng, [ans, ans / 2, 2 * ans, 3 * ans]),
            r"The curved edge has radius $\dfrac d2$, so the pressure in the film is lower by $\dfrac T{d/2}=\dfrac{2T}d$.",
            [("Pressure deficit", rf"$\Delta P=\dfrac{{2T}}{{d}}=\dfrac{{2\cdot{Ts}}}{{{ds}\times10^{{-3}}}}={latex_expr(2000 * R(Ts) / R(ds))}\,\text{{Pa}}$."),
             ("Force", rf"$F=A\,\Delta P={A}\times10^{{-4}}\cdot{latex_expr(2000 * R(Ts) / R(ds))}={latex_expr(ans)}\,\text{{N}}$.")],
            f"sympy: 2AT/d = {ans} N.")


class P07CapillaryInLift(BaseGenerator):
    """Tier 2 — canonical in-scope gap (capillary rise with effective gravity in
    an accelerating lift, h' = hg/(g + a) or hg/(g - a))."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_capillary_in_lift"
    difficulty = "medium"; tags = ["surface-tension", "capillary", "effective-gravity"]
    POOL = [(h, a, up) for h in (6, 8, 9, 12, 14, 18, 24, 30) for a in (2, 4, 5) for up in (True, False)
            if (h * 10) % (10 + a if up else 10 - a) == 0]

    def make(self, rng: SeededRNG):
        h, a, up = rng.choice(self.POOL)
        h, a = sp.Integer(h), sp.Integer(a)
        ge = 10 + a if up else 10 - a
        ans = h * 10 / ge
        return _p07_out(
            rf"Water rises to a height $h={h}\,\text{{cm}}$ in a vertical capillary tube in a lift at rest. The lift then accelerates "
            rf"{'upward' if up else 'downward'} at $a={a}\,\text{{m/s}}^2$. Taking $g=10\,\text{{m/s}}^2$, the new height of the water column is "
            r"(in cm)",
            _p07_num(rng, [ans, h * ge / 10, h * 10 / (20 - ge), h]),
            r"$h\propto\dfrac1{g_{\text{eff}}}$, with $g_{\text{eff}}=g+a$ for upward and $g-a$ for downward acceleration.",
            [("Effective gravity", rf"$g_{{\text{{eff}}}}=10{'+' if up else '-'}{a}={ge}\,\text{{m/s}}^2$."),
             ("New height", rf"$h'=\dfrac{{{h}\cdot10}}{{{ge}}}={latex_expr(ans)}\,\text{{cm}}$.")],
            f"sympy: h g/g_eff = {ans}.")


class P07DropperMass(BaseGenerator):
    """Tier 2 — canonical in-scope gap (drop hanging from a tube, weight equal
    to the surface-tension force 2 pi r T at detachment)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_dropper_mass"
    difficulty = "medium"; tags = ["surface-tension", "droplet", "force"]

    def make(self, rng: SeededRNG):
        Ts = rng.choice(["0.03", "0.05", "0.06", "0.07"]); r = sp.Integer(rng.choice([1, 2, 3, 4]))
        ans = 200 * R(Ts) * r
        return _p07_out(
            rf"A liquid of surface tension $T={Ts}\,\text{{N/m}}$ drips slowly from a vertical tube whose opening has radius "
            rf"$r={r}\,\text{{mm}}$. Assume that a drop detaches when its weight equals the surface-tension force around the opening, and take "
            r"$g=10\,\text{m/s}^2$. The mass of the drop is $\alpha\pi\,\text{mg}$. The value of $\alpha$ is",
            _p07_num(rng, [ans, 2 * ans, ans / 2, 4 * ans]),
            r"At detachment $mg=2\pi rT$.",
            [("Surface-tension force", rf"$F=2\pi\cdot{r}\times10^{{-3}}\cdot{Ts}\,\text{{N}}$."),
             ("Mass", rf"$m=\dfrac Fg={latex_expr(ans)}\pi\times10^{{-6}}\,\text{{kg}}={latex_expr(ans)}\pi\,\text{{mg}}$.")],
            f"sympy: 2 pi r T/g = {ans} pi mg.")


class P07CapillaryHeightRadius(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2026 Q70: the capillary height is inversely
    proportional to the tube radius; study-pack P07-F03 and example P07-EX02:
    h r is constant for one liquid and one tube material)."""

    unit_id = "P07"; subject_id = "PHYS"; template = "sft_capillary_height_radius"
    difficulty = "easy"; tags = ["surface-tension", "capillary", "ratio"]
    # radii in micrometres, heights in cm; r h <= 1500 keeps T = rho g r h/2 at or below
    # 0.075 N/m for a liquid as dense as water. The study-pack case (6 cm, half radius) is left out.
    POOL = [(r1, C // r1, r2, C // r2) for C in (600, 800, 900, 1000, 1200, 1500)
            for r1 in (100, 150, 200, 250, 300, 400, 500) for r2 in (100, 150, 200, 250, 300, 400, 500)
            if r1 != r2 and C % r1 == 0 and C % r2 == 0 and (C // r1, 2 * r2) != (6, r1)]

    def make(self, rng: SeededRNG):
        r1, h1, r2, h2 = (sp.Integer(x) for x in rng.choice(self.POOL))
        first = (rf"A liquid climbs to $h_1={h1}\,\text{{cm}}$ in a long glass capillary tube of bore radius $r_1={r1}\,\mu\text{{m}}$. ")
        pair = tuple(sorted([(int(r1), int(h1)), (int(r2), int(h2))]))  # one tube pair is used only once
        concept = r"For one liquid and one tube material $h=\dfrac{2T\cos\theta}{\rho gr}$, so $h_1r_1=h_2r_2$."
        if rng.choice([True, False]):
            return _p07_out(
                first + rf"In a second tube of the same glass, of bore radius $r_2={r2}\,\mu\text{{m}}$, the same liquid climbs to (in cm)",
                _p07_num(rng, [h2, h1 * r2 / r1, h1 * r1**2 / r2**2, h1]), concept,
                [("Solve for the new height", r"$h_2=\dfrac{h_1r_1}{r_2}$."),
                 ("Substitute", rf"$h_2=\dfrac{{{h1}\cdot{r1}}}{{{r2}}}={h2}\,\text{{cm}}$.")],
                f"sympy: h1 r1/r2 = {h2} cm.") | {"dedup_key": pair}
        return _p07_out(
            first + rf"The same liquid climbs to $h_2={h2}\,\text{{cm}}$ in a second tube of the same glass. The bore radius of the "
            r"second tube is (in $\mu\text{m}$)",
            _p07_num(rng, [r2, r1 * h2 / h1, r1 * h1**2 / h2**2, r1]), concept,
            [("Solve for the new radius", r"$r_2=\dfrac{h_1r_1}{h_2}$."),
             ("Substitute", rf"$r_2=\dfrac{{{h1}\cdot{r1}}}{{{h2}}}={r2}\,\mu\text{{m}}$.")],
            f"sympy: h1 r1/h2 = {r2} um.") | {"dedup_key": pair}
