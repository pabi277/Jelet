"""P12 · Reflection of Light — SymPy-verified procedural generators.

Plane-mirror image geometry, inclined-mirror image count (object on the angle
bisector so the image count is unambiguous), and spherical-mirror image distance
& magnification (magnitude-based, sign-convention-free).
"""
from __future__ import annotations
import re
from types import SimpleNamespace
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, build_options_text, latex_expr


class P12PlaneMirrorDistance(BaseGenerator):
    unit_id = "P12"; subject_id = "PHYS"; template = "plane_mirror_distance"
    difficulty = "easy"; tags = ["plane-mirror", "image-distance"]

    def make(self, rng: SeededRNG):
        d = sp.Integer(rng.choice([8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 75, 80]))
        ans = 2 * d
        values = [ans, d, d / 2, 3 * d]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A point object is placed ${d}\\,\\text{{cm}}$ in front of a plane mirror. "
                f"The distance between the object and its image is (in cm)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "A plane mirror forms a virtual image as far behind the mirror as the object is in front, so object–image separation = $2d$.",
                "steps": [
                    {"stepNumber": 1, "title": "Image position", "bodyLatex": f"Image is ${d}\\,\\text{{cm}}$ behind the mirror; object is ${d}\\,\\text{{cm}}$ in front."},
                    {"stepNumber": 2, "title": "Separation", "bodyLatex": f"Distance $= d + d = 2d = {latex_expr(ans)}\\,\\text{{cm}}$."},
                ],
                "verification_note": f"sympy: 2*d = {ans} cm.",
            },
        }


class P12InclinedMirrors(BaseGenerator):
    unit_id = "P12"; subject_id = "PHYS"; template = "inclined_mirrors"
    difficulty = "medium"; tags = ["inclined-mirrors", "number-of-images"]

    def make(self, rng: SeededRNG):
        # theta divides 360 and is < 180 (two mirrors at 180 deg are coplanar, not inclined);
        # object specified on the angle bisector so the count is n = m - 1
        theta = sp.Integer(rng.choice([10, 12, 15, 18, 20, 24, 30, 36, 40, 45, 60, 72, 90, 120]))
        m = 360 // theta
        n = m - 1
        values = [n, n + 1, n - 1, n + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two plane mirrors are inclined at an angle $\\theta = {theta}^\\circ$. An object is placed "
                f"on the angle bisector of the two mirrors. The number of images formed is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "With the object on the angle bisector and $\\theta$ dividing $360^\\circ$, the number of images is $n = 360/\\theta - 1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the formula", "bodyLatex": f"$m = \dfrac{{360}}{{{theta}}} = {m}$, so $n = m - 1 = {latex_expr(n)}$."},
                ],
                "verification_note": f"sympy: 360//theta - 1 = {n}.",
            },
        }


class P12SphericalMirrorV(BaseGenerator):
    unit_id = "P12"; subject_id = "PHYS"; template = "spherical_mirror_v"
    difficulty = "medium"; tags = ["concave-mirror", "mirror-formula", "image-distance"]

    def make(self, rng: SeededRNG):
        f = sp.Integer(rng.choice([10, 12, 15, 20]))
        u = sp.Integer(rng.choice([25, 30, 40, 50, 60]))
        while u <= 2 * f:
            u = sp.Integer(rng.choice([25, 30, 40, 50, 60]))
        v = u * f / (u - f)
        values = [v, v / 2, 2 * v, u * f / (u + f)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A concave mirror of focal length $f={f}\\,\\text{{cm}}$ forms an image of an "
                f"object placed $u={u}\\,\\text{{cm}}$ in front of it. Using $\\dfrac{{1}}{{f}} = \\dfrac{{1}}{{u}} + \\dfrac{{1}}{{v}}$, "
                f"the magnitude of the image distance $|v|$ (in cm) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Mirror formula $\\dfrac{1}{f}=\\dfrac{1}{u}+\\dfrac{1}{v}$ gives $|v| = \\dfrac{uf}{u-f}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Solve for |v|", "bodyLatex": f"$\dfrac{{1}}{{v}} = \dfrac{{1}}{{f}} - \dfrac{{1}}{{u}} = \dfrac{{u-f}}{{uf}}$, so $|v| = \dfrac{{uf}}{{u-f}} = \dfrac{{{u}\\cdot{f}}}{{{u}-{f}}} = {latex_expr(v)}\\,\\text{{cm}}$."},
                ],
                "verification_note": f"sympy: |v| = u*f/(u-f) = {v} cm.",
            },
        }


class P12SphericalMirrorMag(BaseGenerator):
    unit_id = "P12"; subject_id = "PHYS"; template = "spherical_mirror_mag"
    difficulty = "hard"; tags = ["concave-mirror", "magnification"]

    def make(self, rng: SeededRNG):
        f = sp.Integer(rng.choice([10, 12, 15, 20]))
        u = sp.Integer(rng.choice([25, 30, 40, 50, 60]))
        while u <= 2 * f:
            u = sp.Integer(rng.choice([25, 30, 40, 50, 60]))
        v = u * f / (u - f)
        m = v / u  # = f/(u-f)  (magnitude, < 1 for u > 2f)
        values = [m, -m, 2 * m, 1 / m]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For a concave mirror of focal length $f={f}\\,\\text{{cm}}$ with an object placed $u={u}\\,\\text{{cm}}$ "
                f"in front of it, the magnitude of the linear magnification $|m| = |v/u|$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Magnitude $|m| = v/u = f/(u-f)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Use v from the mirror formula", "bodyLatex": f"$v = {latex_expr(v)}\\,\\text{{cm}}$, so $|m| = \dfrac{{v}}{{u}} = \dfrac{{{latex_expr(v)}}}{{{u}}} = {latex_expr(m)}$."},
                ],
                "verification_note": f"sympy: m = v/u = {m}.",
            },
        }


# ─────────────────────────────────────────────────────────────────────────────
# Phase 20 — exact-four Reflection of Light templates.
# A template is a parameter table (NAMES / POOL), a stem and solution text with
# <name> slots, and solve(p), which returns (key, wrong answers, extra slots).
# Pool entries are ints, short-decimal strings (printed raw), or words.
# ─────────────────────────────────────────────────────────────────────────────
_SLOT = re.compile(r"<(\w+)>")


def _p12_num(x):
    """Printed table entry -> exact number; words stay words."""
    try:
        return sp.Rational(x)
    except (TypeError, ValueError):
        return x


def _p12_fill(text, slots):
    def put(m):
        v = slots[m.group(1)]
        return latex_expr(v) if isinstance(v, sp.Basic) else str(v)
    return _SLOT.sub(put, text)


def _p12_clean(x):
    """Exact rationals pass through untouched (nsimplify would rewrite a
    rational like 4568543/1250 as an unreadable radical product)."""
    return x if x.is_Rational else sp.nsimplify(x)


def _p12_options(rng, gold, wrong, hi=None, signed=False):
    """Key plus three wrong values, with the key's size rank uninformative.
    Positive physical quantities (distances, heights, speeds, counts, angles)
    never offer zero/negative distractors; signed Cartesian templates opt in
    via signed=True, where the sign itself is the tested content and every
    distractor keeps clear of zero. With hi set, candidates above hi are
    pruned (e.g. turns beyond 180 degrees)."""
    gold = _p12_clean(gold)
    pads = [gold * sp.Rational(n, d) for n, d in ((1, 2), (2, 1), (3, 2), (2, 3), (3, 4), (4, 3), (3, 1), (1, 3), (1, 4), (4, 1), (5, 4), (4, 5), (5, 2), (2, 5))]
    if gold.is_Integer:
        pads = [x for x in pads if x.is_Integer] + [gold + k for k in (1, 2, 3)] + [gold - k for k in (1, 2, 3) if abs(gold) > k] + pads
    pads = pads + [gold + 1, gold + 2, gold - 1, gold - 2]
    seen, low, high = [gold], [], []
    for x in list(wrong) + pads:
        x = _p12_clean(x)
        if x == 0 or x in seen or (hi is not None and abs(x) > hi) or (gold.is_Rational and not x.is_Rational):
            continue
        if not signed and x <= 0:
            continue
        if gold.is_Rational and x.is_Rational:
            if x.q > max(10**4, 100 * gold.q):
                continue
            if gold != 0 and not (abs(gold) / 1000 <= abs(x) <= 1000 * abs(gold)):
                continue
        seen.append(x)
        (low if x < gold else high).append(x)
    k = rng.choice([0, 1, 1, 2, 2, 3])
    chosen = low[:k] + high[:3 - k]
    if len(chosen) < 3:
        rest = [x for x in high[3 - k:] + low[k:] if x not in chosen]
        chosen += rest[:3 - len(chosen)]
    if len(chosen) != 3:
        raise AssertionError("_p12_options: fewer than three distractors")
    if chosen and not any(c.is_Integer == gold.is_Integer for c in chosen):
        same_shape = [x for x in seen[1:] if x not in chosen and x.is_Integer == gold.is_Integer]
        if same_shape:
            chosen[-1] = same_shape[0]
    return build_options(rng, [gold] + chosen, [0])


class _P12Table(BaseGenerator):
    """Common make() of the table-driven templates."""

    unit_id = "P12"; subject_id = "PHYS"
    NAMES = ""; POOL = (); STEM = ""; CONCEPT = ""; STEPS = ()
    OPTION_HI = None   # optional upper bound pruning impossible distractors
    SIGNED = False     # signed Cartesian templates keep negative options
    DEDUP_BY = None    # pool slot whose value alone defines problem identity, if set

    def stem_text(self, p):
        return self.STEM

    def solve(self, p):
        raise NotImplementedError

    def options(self, rng, p, gold, wrong):
        return _p12_options(rng, gold, wrong, hi=self.OPTION_HI, signed=self.SIGNED)

    def make(self, rng: SeededRNG):
        row = rng.choice(self.POOL)
        shown = dict(zip(self.NAMES.split(), row))
        p = SimpleNamespace(**{k: _p12_num(v) for k, v in shown.items()})
        gold, wrong, extra = self.solve(p)
        options, correct = self.options(rng, p, gold, wrong)
        slots = {**shown, "ans": gold, **extra}
        return {
            "stem": _p12_fill(self.stem_text(p), slots),
            "options": options, "correct_letters": correct,
            "solution": {
                "conceptSummary": _p12_fill(self.CONCEPT, slots),
                "steps": [{"stepNumber": i, "title": t, "bodyLatex": _p12_fill(b, slots)}
                          for i, (t, b) in enumerate(self.STEPS, start=1)],
                "verification_note": _p12_fill("sympy: <ans>.", {"ans": str(gold)}),
            },
            "dedup_key": shown[self.DEDUP_BY] if self.DEDUP_BY else row,
        }


class P12PlaneDeviation(_P12Table):
    """Tier 2 — canonical gap-fill (single plane-mirror deviation
    delta = 180 degrees - 2i; pack SF02/PRD01)."""

    template = "tx_plane_deviation"; difficulty = "easy"; tags = ["reflection", "deviation", "plane-mirror"]
    OPTION_HI = 180
    NAMES = "i"
    POOL = [(10,), (15,), (20,), (25,), (30,), (35,), (50,), (55,), (60,), (70,)]
    STEM = (r"A ray of light strikes a plane mirror at an angle of incidence $i = <i>^\circ$. "
            r"The angle between the incident ray's original direction and the reflected ray "
            r"(its deviation) is")
    CONCEPT = (r"A single plane mirror turns a ray through $\delta = \pi - 2i$: rays near normal "
               r"incidence are sent almost straight back, grazing rays barely turn.")
    STEPS = [
        ("Deviation formula", r"$\delta = 180^\circ - 2i = 180^\circ - 2 \times <i>^\circ$."),
        ("Result", r"$\delta = <ans>^\circ$."),
    ]

    def solve(self, p):
        gold = 180 - 2 * p.i
        return gold, [p.i, 2 * p.i, 90 - p.i], {}


class P12GrazingReflectionAngle(_P12Table):
    """Tier 2 — canonical gap-fill (reflection angle measured from the normal
    when the angle with the surface is given; pack SF01)."""

    template = "tx_grazing_reflection_angle"; difficulty = "easy"; tags = ["reflection", "angle-of-incidence", "plane-mirror"]
    OPTION_HI = 90
    NAMES = "ts"
    POOL = [(15,), (20,), (25,), (30,), (35,), (40,), (50,), (60,)]
    STEM = (r"A light ray strikes a plane mirror, making an angle of $<ts>^\circ$ with the mirror "
            r"surface at the point of incidence. The angle of reflection, measured from the normal, is")
    CONCEPT = (r"Angles of incidence and reflection are measured from the normal, while the angle "
               r"with the surface is its complement: $i + \theta_s = 90^\circ$ and $r = i$.")
    STEPS = [
        ("Complement", r"$i = 90^\circ - \theta_s = 90^\circ - <ts>^\circ$, and by the reflection law $r = i$."),
        ("Result", r"$r = <ans>^\circ$."),
    ]

    def solve(self, p):
        gold = 90 - p.ts
        return gold, [p.ts, p.ts / 2, 90 + p.ts], {}


class P12MirrorRotation(_P12Table):
    """Tier 2 — canonical gap-fill (rotating a mirror by theta turns the
    reflected ray by 2*theta for fixed incidence; pack SF11/PRD06)."""

    template = "tx_mirror_rotation"; difficulty = "easy"; tags = ["reflection", "mirror-rotation", "plane-mirror"]
    OPTION_HI = 180
    NAMES = "th"
    POOL = [(3,), (6,), (8,), (10,), (12,), (15,), (18,), (20,)]
    STEM = (r"While the incoming ray stays put, a plane mirror is turned through $<th>^\circ$ "
            r"about an axis perpendicular to the plane of incidence and lying in its surface. "
            r"Through what angle does the reflected ray swing?")
    CONCEPT = (r"Rotating the mirror by $\theta$ rotates the normal by $\theta$ as well, so the "
               r"reflected ray swings by $2\theta$ — mirrors double angles.")
    STEPS = [
        ("Doubling", r"The normal turns with the mirror, changing $i$ and $r$ together: the reflected ray turns $2 \times <th>^\circ$."),
        ("Result", r"Turn of the reflected ray $= <ans>^\circ$."),
    ]

    def solve(self, p):
        gold = 2 * p.th
        return gold, [p.th, p.th / 2, 4 * p.th], {}


class P12ImageApproachSpeed(_P12Table):
    """Tier 2 — canonical gap-fill (image closes on a person approaching a
    stationary plane mirror at 2v; pack SF04/PRD02)."""

    template = "tx_image_approach_speed"; difficulty = "medium"; tags = ["plane-mirror", "image-speed", "relative-motion"]
    NAMES = "v"
    POOL = [("0.5",), ("2",), ("2.5",), ("3",), ("4",), ("5",)]
    STEM = (r"A walker moves directly toward a fixed plane mirror at a steady $<v>\,\text{m/s}$. "
            r"How fast does the walker's image approach the walker?")
    CONCEPT = (r"The image is always as far behind the mirror as the person is in front, so the "
               r"image walks toward the mirror at the same speed $v$ — the gap closes at $2v$.")
    STEPS = [
        ("Image motion", r"The image approaches the mirror at $<v>\,\text{m/s}$ while the walker approaches it at $<v>\,\text{m/s}$ from the other side."),
        ("Closing speed", r"Relative speed $= 2 \times <v> = <ans>\,\text{m/s}$."),
    ]

    def solve(self, p):
        gold = 2 * p.v
        return gold, [p.v, p.v / 2, 4 * p.v], {}


class P12MovingMirrorImageSpeed(_P12Table):
    """Tier 2 — canonical gap-fill (both object and mirror move head-on; the
    image's ground speed is a + 2b; pack EX01/PRD02)."""

    template = "tx_moving_mirror_image_speed"; difficulty = "hard"; tags = ["plane-mirror", "image-speed", "relative-motion"]
    NAMES = "a b"
    POOL = [(3, 1), (5, 2), (2, 1), (6, 1), (4, 2), (3, 2), (5, 1), (6, 2)]
    STEM = (r"A plane mirror advances toward an approaching object at $<b>\,\text{m/s}$, while "
            r"the object itself moves toward the mirror at $<a>\,\text{m/s}$. What is the speed "
            r"of the object's image relative to the ground?")
    CONCEPT = (r"With the object's direction of motion taken as positive, $v_O = a$ and $v_M = -b$; "
               r"the mirror rule $v_I - v_M = -(v_O - v_M)$ gives $v_I = 2v_M - v_O = -(a + 2b)$, "
               r"so the image's ground speed is $a + 2b$.")
    STEPS = [
        ("Signed velocities", r"$v_O = <a>\,\text{m/s}$ and $v_M = -<b>\,\text{m/s}$ in the object's direction; hence $v_I = 2v_M - v_O = <vi>\,\text{m/s}$."),
        ("Ground speed", r"Speed relative to the ground $= |v_I| = <a> + 2 \times <b> = <ans>\,\text{m/s}$."),
    ]

    def solve(self, p):
        gold = p.a + 2 * p.b
        return gold, [p.a + p.b, 2 * p.a + p.b, p.b], {"vi": -(p.a + 2 * p.b)}


class P12MinMirrorHeight(_P12Table):
    """Tier 2 — canonical gap-fill (minimum mirror height for a full-body
    view is H/2, independent of the standing distance; pack SF13)."""

    template = "tx_min_mirror_height"; difficulty = "medium"; tags = ["plane-mirror", "minimum-mirror", "image"]
    NAMES = "H d"
    POOL = [(170, 300), (160, 150), (150, 250), (200, 400), (140, 180), (190, 220)]
    STEM = (r"A vertical plane mirror is used by a $<H>\,\text{cm}$ tall person standing "
            r"$<d>\,\text{cm}$ away. For the person to see their complete image, the mirror's "
            r"height must be at least")
    CONCEPT = (r"By similar triangles the top and bottom edges of the smallest usable mirror sit at "
               r"the midpoints of the eye-to-head and eye-to-foot lines, so the mirror needs only "
               r"half the person's height — the standing distance $<d>\,\text{cm}$ never enters.")
    STEPS = [
        ("Half-height rule", r"Required height $= H/2 = <ans>\,\text{cm}$, whatever the $<d>\,\text{cm}$ separation."),
        ("Result", r"Minimum mirror height $= <ans>\,\text{cm}$."),
    ]

    def solve(self, p):
        gold = p.H / 2
        return gold, [p.H, p.H / 4, p.H - 20], {}


class P12TwoMirrorDeviation(_P12Table):
    """Tier 2 — canonical gap-fill (successive same-sense reflections from two
    mirrors inclined at theta: the emergent ray is turned by 2*theta, so for
    obtuse theta the angle between incident and emergent rays is
    360 degrees - 2*theta; pack SF14 corrected — successive turns add only
    when same-sense, unlike parallel periscope mirrors where turns cancel)."""

    template = "tx_two_mirror_deviation"; difficulty = "medium"; tags = ["reflection", "deviation", "two-mirrors"]
    OPTION_HI = 180
    NAMES = "th"
    POOL = [(100,), (110,), (120,), (135,), (150,), (160,)]
    STEM = (r"A ray of light reflects successively from two plane mirrors inclined at an angle of "
            r"$\theta = <th>^\circ$ to each other. The angle between the incident ray and the "
            r"emergent ray is")
    CONCEPT = (r"Each reflection turns the ray the same way when it strikes the two mirrors in "
               r"succession; composing the two reflections turns the ray by twice the angle "
               r"between the mirrors, $2\theta$. For obtuse $\theta$ the (smaller) angle between "
               r"the incident and emergent rays is therefore $360^\circ - 2\theta$.")
    STEPS = [
        ("Two reflections", r"The composed turn is twice the mirror angle: $2 \times <th>^\circ = <turn>^\circ$."),
        ("Angle between rays", r"$\theta$ is obtuse, so the angle between incident and emergent rays is $360^\circ - <turn>^\circ = <ans>^\circ$."),
    ]

    def solve(self, p):
        gold = 360 - 2 * p.th
        return gold, [2 * p.th - 180, p.th, gold / 2], {"turn": 2 * p.th}


class P12ParallelMirrorImages(_P12Table):
    """Tier 2 — canonical gap-fill (two facing parallel mirrors form
    infinitely many images in the ideal limit; pack PRD03). Statement type."""

    template = "tx_parallel_mirror_images"; difficulty = "easy"; tags = ["plane-mirror", "parallel-mirrors", "images", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        ("Two plane mirrors face each other in parallel, and a point object is placed between them. The number of images formed altogether is",
         r"\text{infinitely many}", r"\text{two}", r"\text{three}", r"\text{one only}",
         "Each image in one mirror acts as an object for the other, so the sequence of images never terminates (ideal mirrors)."),
        ("A small candle is placed between two large parallel plane mirrors facing each other. Ignoring absorption in the glass, the images formed are",
         r"\text{infinitely many}", r"\text{exactly two}", r"\text{exactly three}", r"\text{none, the mirrors cancel}",
         "Successive reflections between the facing mirrors keep generating new images without end; absorption only dims them in practice."),
        ("As the angle between two plane mirrors is made smaller and smaller, the count of images grows without bound. With the mirrors exactly parallel (angle zero) the number of images is",
         r"\text{infinitely many}", r"\text{zero}", r"\text{one}", r"\text{the same finite count as at 90 degrees}",
         "The count $360^\\circ/\\theta - 1$ diverges as $\\theta \\to 0$; parallel mirrors produce an endless row of images."),
        ("Two identical plane mirrors are mounted parallel and facing, with an object between them. In the ideal perfectly reflecting limit, the number of distinct images is",
         r"\text{infinitely many}", r"\text{two}", r"\text{four}", r"\text{one merged image}",
         "Every image is re-reflected by the opposite mirror, giving an unending sequence of images in the ideal limit."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"Facing parallel mirrors re-reflect each other's images endlessly, so the ideal count is unbounded."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class P12LateralInversion(_P12Table):
    """Tier 2 — canonical gap-fill (plane-mirror left-right reversal without
    top-bottom reversal; pack DEF04). Statement type."""

    template = "tx_lateral_inversion"; difficulty = "easy"; tags = ["plane-mirror", "lateral-inversion", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        ("The image of a printed page in a plane mirror has its left and right interchanged, while up and down are not. This left-right interchange is called",
         r"\text{lateral inversion}", r"\text{vertical inversion}", r"\text{magnification}", r"\text{real image formation}",
         "A plane mirror reverses front-to-back, which appears as a left-right swap; up-down orientation is preserved."),
        ("An arrow pointing toward the right is placed before a vertical plane mirror. Its image arrow points",
         r"\text{to the left}", r"\text{to the right}", r"\text{upward}", r"\text{downward}",
         "The mirror reverses the direction parallel to its surface, so a rightward arrow images leftward while an upward arrow stays upward."),
        ("Which property names the left-right reversal seen in every plane-mirror image?",
         r"\text{lateral inversion}", r"\text{chromatism}", r"\text{dispersion}", r"\text{total internal reflection}",
         "Left-right reversal with unchanged up-down order is lateral inversion, a signature of plane-mirror imaging."),
        ("A person raises their right hand before a plane mirror. In the image, the raised hand appears to be the person's",
         r"\text{left hand}", r"\text{right hand}", r"\text{a pair of hands}", r"\text{neither hand}",
         "The image person faces the observer, so the raised right hand appears as a left hand — the classic lateral-inversion effect."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"A plane mirror reverses front-to-back; seen by the observer this swaps left and right but not up and down."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class P12InclinedImagesOdd(_P12Table):
    """Tier 2 — canonical gap-fill (odd m = 360/theta with the object off the
    bisector gives N = m images; pack SF07/PRD03)."""

    template = "tx_inclined_images_odd"; difficulty = "medium"; tags = ["inclined-mirrors", "number-of-images"]
    DEDUP_BY = "th"
    NAMES = "th place"
    POOL = [
        (120, "not on the angle bisector"), (72, "closer to one mirror than to the other"),
        (40, "not on the angle bisector"), (24, "closer to one mirror than to the other"),
        (120, "closer to one mirror than to the other"), (24, "not on the angle bisector"),
    ]
    STEM = (r"Two plane mirrors are inclined at an angle $\theta = <th>^\circ$. An object is placed "
            r"between the mirrors, <place>. The number of images formed is")
    CONCEPT = (r"Here $m = 360^\circ/\theta$ is an odd integer; off the bisector the count is "
               r"$N = m$, one more than the on-bisector value.")
    STEPS = [
        ("Compute m", r"$m = 360^\circ / <th>^\circ = <mm>$, an odd integer."),
        ("Odd off-bisector rule", r"$N = m = <ans>$."),
    ]

    def solve(self, p):
        m = sp.Integer(360) // p.th
        return m, [m - 1, m + 1, m - 2], {"mm": m}


class P12InclinedImagesNoninteger(_P12Table):
    """Tier 2 — canonical gap-fill (360/theta non-integer: the image count is
    its integer part; pack SF05/CMP02)."""

    template = "tx_inclined_images_noninteger"; difficulty = "medium"; tags = ["inclined-mirrors", "number-of-images"]
    NAMES = "th"
    POOL = [(70,), (80,), (100,), (110,), (140,), (160,)]
    STEM = (r"Two plane mirrors are inclined at an angle $\theta = <th>^\circ$. An object is placed "
            r"between them, not on the angle bisector. The number of images formed is")
    CONCEPT = (r"When $m = 360^\circ/\theta$ is not an integer only the whole-number part can "
               r"correspond to distinct image positions: $N = \lfloor m \rfloor$.")
    STEPS = [
        ("Compute m", r"$m = 360^\circ / <th>^\circ = <mm>$, not an integer."),
        ("Integer part", r"Only $<ans>$ images fit, so $N = <ans>$."),
    ]

    def solve(self, p):
        m = int(360 // int(p.th))
        return sp.Integer(m), [sp.Integer(m + 1), sp.Integer(m - 1), sp.Integer(m + 2)], {"mm": sp.Rational(360, int(p.th))}


class P12MirrorAngleFromImages(_P12Table):
    """Tier 2 — canonical gap-fill (inverse inclined-mirror count on the
    bisector: N images means theta = 360/(N+1) in the even-m case)."""

    template = "tx_mirror_angle_from_images"; difficulty = "medium"; tags = ["inclined-mirrors", "number-of-images"]
    OPTION_HI = 180
    NAMES = "n"
    POOL = [(3,), (5,), (7,), (9,), (11,)]
    STEM = (r"An object is placed on the angle bisector of two inclined plane mirrors and forms "
            r"exactly $<n>$ images, with $360^\circ/\theta$ an integer. The angle between the "
            r"mirrors is")
    CONCEPT = (r"On the bisector the count is $N = m - 1$ with $m = 360^\circ/\theta$; hence "
               r"$m = N + 1$ and $\theta = 360^\circ/(N+1)$ (here $N + 1$ is even, as required).")
    STEPS = [
        ("Invert the count", r"$m = N + 1 = <mm>$, so $\theta = 360^\circ/<mm>$."),
        ("Result", r"$\theta = <ans>^\circ$."),
    ]

    def solve(self, p):
        gold = sp.Rational(360, int(p.n) + 1)
        return gold, [sp.Rational(360, int(p.n)), sp.Rational(360, int(p.n) + 2), gold / 2], {"mm": p.n + 1}


class P12FocalFromRadius(_P12Table):
    """Tier 2 — canonical gap-fill (focal-length magnitude is R/2 for any
    spherical mirror; pack SF08)."""

    template = "tx_focal_from_radius"; difficulty = "easy"; tags = ["spherical-mirror", "focal-length", "radius-of-curvature"]
    NAMES = "R shape"
    POOL = [(30, "concave"), (50, "convex"), (24, "concave"), (60, "convex"), (36, "concave"), (44, "convex")]
    STEM = (r"The radius of curvature of a <shape> spherical mirror is $R = <R>\,\text{cm}$. "
            r"Its focal length, in magnitude, is")
    CONCEPT = (r"The focus of a spherical mirror lies midway between the pole and the centre of "
               r"curvature, so $|f| = R/2$ whatever the mirror's shape.")
    STEPS = [
        ("Half the radius", r"$|f| = R/2 = <R>/2$."),
        ("Result", r"$|f| = <ans>\,\text{cm}$."),
    ]

    def solve(self, p):
        gold = p.R / 2
        return gold, [p.R, p.R / 4, 2 * p.R], {}


class P12ConvexImageDistance(_P12Table):
    """Tier 2 — canonical gap-fill (convex mirror image distance magnitude
    |v| = fu/(f+u), always between pole and focus; pack PRD05)."""

    template = "tx_convex_image_distance"; difficulty = "medium"; tags = ["convex-mirror", "mirror-formula", "image-distance"]
    NAMES = "f u"
    POOL = [(20, 30), (15, 30), (20, 60), (30, 30), (12, 36), (25, 25)]
    STEM = (r"An object is placed $<u>\,\text{cm}$ in front of a convex mirror of focal length "
            r"$<f>\,\text{cm}$ (distances are magnitudes). The virtual image lies behind the "
            r"mirror at a distance from the pole of")
    CONCEPT = (r"For a convex mirror the focal point is behind the surface, and the mirror formula "
               r"in magnitudes gives $|v| = fu/(f+u)$ — always less than $f$.")
    STEPS = [
        ("Mirror formula", r"$|v| = \dfrac{fu}{f+u} = \dfrac{<f> \times <u>}{<f> + <u>}$."),
        ("Result", r"$|v| = <ans>\,\text{cm}$ behind the mirror."),
    ]

    def solve(self, p):
        gold = p.f * p.u / (p.f + p.u)
        return gold, [p.f * p.u / abs(p.u - p.f), p.f, p.u / 2], {}


class P12ConvexMagnification(_P12Table):
    """Tier 2 — canonical gap-fill (convex mirror magnification magnitude
    f/(f+u), always below 1; pack PRD05)."""

    template = "tx_convex_magnification"; difficulty = "medium"; tags = ["convex-mirror", "magnification"]
    NAMES = "f u"
    POOL = [(20, 60), (30, 60), (15, 30), (12, 20), (40, 40), (30, 15)]
    STEM = (r"An object is placed $<u>\,\text{cm}$ in front of a convex mirror of focal length "
            r"$<f>\,\text{cm}$ (distances are magnitudes). The magnitude of the linear "
            r"magnification is")
    CONCEPT = (r"With $|v| = fu/(f+u)$ for a convex mirror, $|m| = |v|/u = f/(f+u) < 1$: a convex "
               r"mirror always shrinks a real object into a diminished virtual image.")
    STEPS = [
        ("Image distance", r"$|v| = \dfrac{<f> \times <u>}{<f> + <u>} = <vv>\,\text{cm}$."),
        ("Magnification", r"$|m| = |v|/u = <ans>$."),
    ]

    def solve(self, p):
        gold = p.f / (p.f + p.u)
        return gold, [p.f / abs(p.u - p.f), 1 - gold, (p.f + p.u) / p.f], {"vv": p.f * p.u / (p.f + p.u)}


class P12ConcaveSignedImageDistance(_P12Table):
    """Tier 2 — canonical gap-fill (Cartesian signed image distance for a
    concave mirror, f and u both negative, v negative for a real image;
    pack PRD04)."""

    template = "tx_concave_signed_image_distance"; difficulty = "hard"; tags = ["concave-mirror", "sign-convention", "mirror-formula"]
    SIGNED = True
    NAMES = "f u"
    POOL = [(20, 50), (15, 30), (10, 25), (12, 60), (20, 40), (15, 45)]
    STEM = (r"A concave mirror in the Cartesian sign convention has focal length "
            r"$f = <sf>\,\text{cm}$, and an object is placed at $u = <su>\,\text{cm}$. "
            r"The image distance $v$ is")
    CONCEPT = (r"Cartesian signs: concave $f < 0$, real-side object $u < 0$. The mirror equation "
               r"$1/v + 1/u = 1/f$ then gives a negative $v$ — the image is real, in front.")
    STEPS = [
        ("Mirror equation", r"$1/v = 1/f - 1/u = 1/(<sf>) - 1/(<su>)$, so $v = \dfrac{fu}{u-f}$."),
        ("Result", r"$v = <ans>\,\text{cm}$ (negative: in front of the mirror, real)."),
    ]

    def solve(self, p):
        f, u = -p.f, -p.u
        gold = f * u / (u - f)
        return gold, [-gold, gold / 2, 2 * gold], {"sf": f, "su": u}


class P12ConcaveSignedMagnification(_P12Table):
    """Tier 2 — canonical gap-fill (signed magnification m = -v/u; a real
    concave image is inverted, so m is negative; pack SF10/PRD04)."""

    template = "tx_concave_signed_magnification"; difficulty = "hard"; tags = ["concave-mirror", "magnification", "sign-convention"]
    SIGNED = True
    NAMES = "f u"
    POOL = [(20, 50), (10, 30), (12, 40), (20, 30), (15, 45), (10, 25)]
    STEM = (r"For a concave mirror of focal-length magnitude $|f| = <f>\,\text{cm}$ with an object "
            r"at distance magnitude $|u| = <u>\,\text{cm}$ in front, using the Cartesian "
            r"magnification $m = -v/u$, the magnification $m$ is")
    CONCEPT = (r"The image is real and inverted, so $m$ is negative; in magnitudes "
               r"$|m| = f/(u-f)$, hence $m = -f/(u-f)$.")
    STEPS = [
        ("Magnification magnitude", r"$|m| = f/(u-f) = <f>/(<u>-<f>) = <am>$."),
        ("Sign", r"Inverted real image, so $m = -|m| = <ans>$."),
    ]

    def solve(self, p):
        am = p.f / (p.u - p.f)
        return -am, [am, -(p.u - p.f) / p.f, (p.u - p.f) / p.f], {"am": am}


class P12ConcaveInsideFocusDistance(_P12Table):
    """Tier 2 — canonical gap-fill (object between pole and focus of a concave
    mirror: virtual image behind the mirror at fu/(f-u); pack PRD04/CMP01)."""

    template = "tx_concave_inside_focus_distance"; difficulty = "medium"; tags = ["concave-mirror", "mirror-formula", "virtual-image"]
    NAMES = "f u"
    POOL = [(20, 10), (20, 15), (30, 10), (30, 20), (15, 10), (25, 20)]
    STEM = (r"An object is placed $<u>\,\text{cm}$ from a concave mirror of focal length "
            r"$<f>\,\text{cm}$, between the pole and the focus. The virtual image is formed "
            r"behind the mirror at a distance from the pole of")
    CONCEPT = (r"Inside the focal length the reflected rays diverge as if from behind the mirror; "
               r"in magnitudes $|v| = fu/(f-u)$ with $u < f$.")
    STEPS = [
        ("Mirror formula", r"$|v| = \dfrac{fu}{f-u} = \dfrac{<f> \times <u>}{<f> - <u>}$."),
        ("Result", r"$|v| = <ans>\,\text{cm}$ behind the mirror (virtual, enlarged)."),
    ]

    def solve(self, p):
        gold = p.f * p.u / (p.f - p.u)
        return gold, [p.f * p.u / (p.f + p.u), p.f + p.u, 2 * p.f], {}


class P12ConcaveBetweenMagnification(_P12Table):
    """Tier 2 — canonical gap-fill (object between focus and centre of a
    concave mirror: inverted, enlarged, |m| = f/(u-f) > 1; pack PRD04)."""

    template = "tx_concave_between_magnification"; difficulty = "medium"; tags = ["concave-mirror", "magnification"]
    NAMES = "f u"
    POOL = [(20, 30), (20, 25), (15, 20), (10, 15), (12, 20), (30, 40)]
    STEM = (r"An object is placed $<u>\,\text{cm}$ in front of a concave mirror of focal length "
            r"$<f>\,\text{cm}$, between its focus and its centre of curvature. The magnitude "
            r"of the linear magnification is")
    CONCEPT = (r"In magnitudes $|m| = f/(u-f)$; with the object between $F$ and $C$ this exceeds "
               r"1 — the real image is inverted and enlarged.")
    STEPS = [
        ("Magnification", r"$|m| = f/(u-f) = <f>/(<u>-<f>)$."),
        ("Result", r"$|m| = <ans>$."),
    ]

    def solve(self, p):
        gold = p.f / (p.u - p.f)
        return gold, [(p.u - p.f) / p.f, p.f / p.u, sp.Integer(1)], {}


class P12ConcaveAtCentreDistance(_P12Table):
    """Tier 2 — canonical gap-fill (object at the centre of curvature images
    onto itself at 2f; pack PRD04 position table)."""

    template = "tx_concave_at_centre_distance"; difficulty = "easy"; tags = ["concave-mirror", "centre-of-curvature", "image-distance"]
    NAMES = "f"
    POOL = [(10,), (12,), (15,), (20,), (25,), (30,)]
    STEM = (r"An object is placed at the centre of curvature of a concave mirror of focal length "
            r"$<f>\,\text{cm}$. The image is formed at a distance from the mirror of")
    CONCEPT = (r"The centre of curvature sits at $R = 2f$; an object there images onto the centre "
               r"itself, with $|m| = 1$.")
    STEPS = [
        ("Centre position", r"$R = 2f = 2 \times <f> = <ans>\,\text{cm}$."),
        ("Result", r"Image distance $= <ans>\,\text{cm}$, at the centre of curvature."),
    ]

    def solve(self, p):
        gold = 2 * p.f
        return gold, [p.f, 4 * p.f, p.f / 2], {}


class P12ImageHeight(_P12Table):
    """Tier 2 — canonical gap-fill (image height = object height times the
    magnification magnitude for a real concave image, u > f)."""

    template = "tx_image_height"; difficulty = "medium"; tags = ["concave-mirror", "magnification", "image-size"]
    NAMES = "h f u"
    POOL = [(6, 20, 50), (8, 10, 30), (5, 20, 30), (9, 15, 45), (4, 12, 40), (10, 20, 60)]
    STEM = (r"An object $<h>\,\text{cm}$ tall stands $<u>\,\text{cm}$ in front of a concave mirror "
            r"of focal length $<f>\,\text{cm}$. The height of the real image formed is")
    CONCEPT = (r"The image is real, so its height is $h_i = |m| \times h_o$ with "
                r"$|m| = f/(u-f)$ for a concave mirror; $|m|$ above or below 1 sizes the "
                r"image up or down accordingly.")
    STEPS = [
        ("Magnification", r"$|m| = f/(u-f) = <f>/(<u>-<f>) = <mm>$."),
        ("Image height", r"$h_i = |m| \times <h> = <ans>\,\text{cm}$."),
    ]

    def solve(self, p):
        mm = p.f / (p.u - p.f)
        return p.h * mm, [p.h, p.h * p.f / (p.u + p.f), p.h / mm], {"mm": mm}


class P12ObjectDistanceFromImage(_P12Table):
    """Tier 2 — canonical gap-fill (inverse mirror equation: object distance
    from focal length and real-image distance, u = fv/(v-f))."""

    template = "tx_object_distance_from_image"; difficulty = "medium"; tags = ["concave-mirror", "mirror-formula", "inverse-problem"]
    NAMES = "f v"
    POOL = [(15, 60), (20, 40), (15, 45), (10, 30), (12, 48), (25, 75)]
    STEM = (r"A concave mirror of focal length $<f>\,\text{cm}$ forms a real image "
            r"$<v>\,\text{cm}$ in front of it. The object distance from the mirror is")
    CONCEPT = (r"In magnitudes $1/u = 1/f - 1/v$ for the real-image case, so "
               r"$u = fv/(v-f)$.")
    STEPS = [
        ("Inverse mirror formula", r"$u = \dfrac{fv}{v-f} = \dfrac{<f> \times <v>}{<v> - <f>}$."),
        ("Result", r"$u = <ans>\,\text{cm}$."),
    ]

    def solve(self, p):
        gold = p.f * p.v / (p.v - p.f)
        return gold, [p.v - p.f, p.f * p.v / (p.v + p.f), p.v], {}


class P12MirrorInWater(_P12Table):
    """Tier 2 — canonical gap-fill (a mirror's focal length is unchanged on
    submersion, unlike a lens; pack SF12/PRD06). Statement type."""

    template = "tx_mirror_in_water"; difficulty = "easy"; tags = ["spherical-mirror", "focal-length", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        ("When a concave mirror is placed wholly beneath the surface of water, its focal length there, as compared with in air, is",
         r"\text{unchanged}", r"\text{increased}", r"\text{decreased}", r"\text{doubled}",
         "Reflection happens at the surface, so $f = R/2$ stays purely geometric — the medium cannot change it."),
        ("A convex mirror works in air, and is then taken completely under oil. Its focal length",
         r"\text{remains unchanged}", r"\text{increases}", r"\text{decreases}", r"\text{becomes negative}",
         "A mirror's focal length $f = R/2$ is set by its shape alone; immersing it in oil changes nothing."),
        ("Unlike a lens, a spherical mirror's focal length when immersed in a liquid is",
         r"\text{unchanged}", r"\text{larger by the refractive index}", r"\text{smaller by the refractive index}", r"\text{zero}",
         "Lenses refract, so their power depends on the medium; mirrors only reflect, leaving $f = R/2$ untouched."),
        ("A spherical mirror whose radius of curvature measures 50 cm is lowered under water. The magnitude of its focal length there is",
         r"\text{still 25 cm}", r"\text{more than 25 cm}", r"\text{less than 25 cm}", r"\text{exactly 50 cm}",
         "$|f| = R/2 = 25\\ \\text{cm}$ in any medium; reflection ignores the surrounding liquid."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"Reflection occurs at the surface and $f = R/2$ is purely geometric, so immersion cannot change a mirror's focal length."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class P12ConvexImageNature(_P12Table):
    """Tier 2 — canonical gap-fill (a convex mirror forms only virtual,
    upright, diminished images of real objects; pack PRD05/CMP01).
    Statement type."""

    template = "tx_convex_image_nature"; difficulty = "easy"; tags = ["convex-mirror", "image-nature", "virtual-image", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        ("A real object is placed at an arbitrary distance in front of a convex mirror. The image formed is always",
         r"\text{virtual, upright and diminished}", r"\text{real, inverted and enlarged}", r"\text{real, inverted and diminished}", r"\text{virtual, inverted and enlarged}",
         "For a convex mirror $f > 0$ (Cartesian), so $v$ comes out positive — behind the mirror — with $0 < m < 1$ at every object distance."),
        ("An object beyond the focal point of a convex mirror forms an image that is",
         r"\text{virtual, upright and diminished}", r"\text{real and inverted}", r"\text{upright and enlarged}", r"\text{formed at infinity}",
         "The image lies between pole and focus behind the mirror: virtual, erect and smaller than the object."),
        ("A real object close to the pole of a convex mirror, well within its focal length, forms an image that is",
         r"\text{virtual, upright and diminished}", r"\text{real, inverted and enlarged}", r"\text{virtual, inverted and enlarged}", r"\text{real and upright}",
         "Every real-object position gives $0 < m < 1$, so the image stays virtual, upright and diminished."),
        ("For any real object position, the image given by a convex mirror is",
         r"\text{virtual, upright and diminished}", r"\text{real, inverted and magnified}", r"\text{virtual, inverted and diminished}", r"\text{real, upright and diminished}",
         "A convex mirror can never invert or enlarge a real object: its image is always virtual, upright and diminished."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"With $f > 0$ in the Cartesian convention, $v > 0$ and $0 < m < 1$ for every real object — virtual, upright, diminished."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])
