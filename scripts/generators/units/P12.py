"""P12 · Reflection of Light — SymPy-verified procedural generators.

Plane-mirror image geometry, inclined-mirror image count (object on the angle
bisector so the image count is unambiguous), and spherical-mirror image distance
& magnification (magnitude-based, sign-convention-free).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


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
                    {"stepNumber": 1, "title": "Apply the formula", "bodyLatex": f"$m = \\dfrac{{360}}{{{theta}}} = {m}$, so $n = m - 1 = {latex_expr(n)}$."},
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
                    {"stepNumber": 1, "title": "Solve for |v|", "bodyLatex": f"$\\dfrac{{1}}{{v}} = \\dfrac{{1}}{{f}} - \\dfrac{{1}}{{u}} = \\dfrac{{u-f}}{{uf}}$, so $|v| = \\dfrac{{uf}}{{u-f}} = \\dfrac{{{u}\\cdot{f}}}{{{u}-{f}}} = {latex_expr(v)}\\,\\text{{cm}}$."},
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
                    {"stepNumber": 1, "title": "Use v from the mirror formula", "bodyLatex": f"$v = {latex_expr(v)}\\,\\text{{cm}}$, so $|m| = \\dfrac{{v}}{{u}} = \\dfrac{{{latex_expr(v)}}}{{{u}}} = {latex_expr(m)}$."},
                ],
                "verification_note": f"sympy: m = v/u = {m}.",
            },
        }
