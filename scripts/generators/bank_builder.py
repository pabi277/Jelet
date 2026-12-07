"""Phase 15 bank builder: emits _data/practice-sets/*.json for scarce units.

For each scarce unit (E07, P12, C07, M08, C06, P09, P10) it runs every matching
generator over seeded RNGs and writes one practice-set JSON file per unit,
following the docs/03 §2.5 schema with sourceType "unlimited-unit". Companion
worked solutions are written to _data/solutions/practice-<setId>.solutions.json
(schema §2.3).

Invariants enforced here:
- Question IDs are globally unique (sequential ``unlim-<UNIT>-qNNN``) and never collide
  across templates within a set or across sets.
- maxTwelfths = sum of per-question fullTwelfths.
- Disjoint seed windows per (template, index) so retries cannot clone a neighbour.
- Stem-level deduplication so no two emitted questions share a stem.
"""
from __future__ import annotations
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from generators.base import SeededRNG
from generators.registry import REGISTRY

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
OUT_DIR = os.path.join(ROOT, "_data", "practice-sets")
SOL_DIR = os.path.join(ROOT, "_data", "solutions")

UNITS = {
    "E07": ("FEEE", "Analog Circuits (OP-AMP)"),
    "P12": ("PHYS", "Reflection of Light"),
    "C07": ("CHEM", "Water"),
    "M08": ("MATH", "Partial Differentiation"),
    "C06": ("CHEM", "Metallurgy"),
    "P09": ("PHYS", "Thermal Expansion of Solids"),
    "P10": ("PHYS", "Transmission of Heat"),
    "M01": ("MATH", "Matrices up to Order 3"),
    "M02": ("MATH", "Determinants up to Order 3"),
    "M03": ("MATH", "Complex Numbers"),
    "M04": ("MATH", "Co-ordinate Geometry (2D)"),
    "M05": ("MATH", "Vector Algebra"),
    "M06": ("MATH", "Differential Calculus"),
    "M07": ("MATH", "Application of Derivative"),
    "M09": ("MATH", "Integral Calculus"),
    "M10": ("MATH", "Ordinary Differential Equations"),
    "M11": ("MATH", "Probability"),
    "P01": ("PHYS", "Units, Dimensions & Measurement"),
    "P02": ("PHYS", "Kinematics"),
    "P03": ("PHYS", "Laws of Motion"),
    "P04": ("PHYS", "Work, Power & Energy"),
    "P05": ("PHYS", "Gravitation"),
    "P06": ("PHYS", "Elasticity"),
    "P07": ("PHYS", "Surface Tension"),
    "P08": ("PHYS", "Fluid Mechanics / Hydrostatics"),
    "P11": ("PHYS", "Thermodynamics"),
    "P13": ("PHYS", "Refraction of Light"),
    "P14": ("PHYS", "Lens"),
    "P15": ("PHYS", "Photoelectricity"),
    "C01": ("CHEM", "Atomic Structure"),
    "C02": ("CHEM", "Chemical Bonding"),
    "C03": ("CHEM", "Acids, Bases & Salts"),
    "C04": ("CHEM", "Oxidation, Reduction & Electrochemistry"),
    "C05": ("CHEM", "Chemical Equilibrium"),
    "C08": ("CHEM", "Organic Chemistry"),
    "E01": ("FEEE", "Electrical Components & Measuring Instruments"),
    "E02": ("FEEE", "Transformers"),
    "E03": ("FEEE", "Electrical Machines"),
    "E04": ("FEEE", "DC Sources & Circuits"),
    "E05": ("FEEE", "AC Sources & Circuits"),
    "E06": ("FEEE", "Basic Semiconductor Devices"),
    "E08": ("FEEE", "Digital Electronics"),
}

UNITS_ORDER = ["E07", "P12", "C07", "M08", "C06", "P09", "P10", "M01", "M02", "M03", "M04", "M05", "M06", "M07", "M09", "M10", "M11", "P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P11", "P13", "P14", "P15", "C01", "C02", "C03", "C04", "C05", "C08", "E01", "E02", "E03", "E04", "E05", "E06", "E08"]
# questions per template so each unit reaches >= 40 distinct items
# (E07 has 5 templates -> 8 each = 40; the rest have 4 templates -> 10 each = 40)
PER_TEMPLATE = {"E07": 8, "M01": 4, "M02": 4, "M03": 4, "M04": 4}
DEFAULT_PER_TEMPLATE = 10
# Phase 20 owner amendment (2026-12-06): every type/template — existing and new —
# emits exactly 4 questions when its unit is processed or normalized. The old
# new-only 3–4 rule and the legacy-count freeze are superseded. M01, M02 and M03
# are normalized here; other units are unchanged and still carry their Phase 15
# counts until their own normalization pass. Template-keyed overrides are
# consulted after the unit-level value.
PER_TEMPLATE_TPL = {
    "matrix_adj_det_property": 4, "matrix_double_adj_det": 4,
    "matrix_rank": 4, "matrix_equation_solve": 4,
    "matrix_cayley_hamilton_k": 4, "matrix_product_identity_t": 4,
    "matrix_transpose_entry": 4, "matrix_trace": 4,
    "matrix_det_3x3": 4, "matrix_product_3x3_entry": 4,
    "matrix_adj_3x3_entry": 4, "matrix_inverse_3x3_entry": 4,
    "matrix_transpose_product_entry": 4, "matrix_square_entry": 4,
    # Phase 20 audit remediation — 14 additional PYQ-backed M01 types
    # (JEE 2019-2026, JELET legacy 2017-2021 + 2026, WBJEE 2021 + 2025)
    "matrix_sym_skew_entry": 4, "matrix_orthogonal_params": 4,
    "matrix_power_polynomial": 4, "matrix_inverse_linear": 4,
    "matrix_eigen_2x2": 4, "matrix_tri_det_param": 4, "matrix_adj_param": 4,
    "matrix_mul_ops": 4, "matrix_det_scalar": 4, "matrix_trace_power": 4,
    "matrix_sym_count": 4, "matrix_skew_count": 4,
    "matrix_simultaneous_solve": 4, "matrix_count_tr_ata": 4,
    "matrix_singular_param": 4, "matrix_rotation_power": 4,
    "matrix_unipotent_power_3x3": 4, "matrix_adj_scalar_det": 4,
    "matrix_involutory_idempotent": 4,
    # Phase 20 M02 — all 41 types, including the four legacy types, emit four.
    "det_infinite_params": 4,
    "det_inconsistent_param": 4,
    "det_unique_count": 4,
    "det_homogeneous_root": 4,
    "det_null_ratio": 4,
    "det_integer_solutions": 4,
    "det_vandermonde": 4,
    "det_rank_one": 4,
    "det_circulant": 4,
    "det_polynomial_coeff": 4,
    "det_linearity_sum": 4,
    "det_row_transform": 4,
    "det_cofactor_sum": 4,
    "det_adjugate_product": 4,
    "det_power_polynomial": 4,
    "det_gram": 4,
    "det_trig_range": 4,
    "det_trig_roots": 4,
    "det_logarithms": 4,
    "det_rank_parameter": 4,
    "det_symmetric_cofactor": 4,
    "det_bordered_factor": 4,
    "det_floor_interval": 4,
    "det_factor_multiplicity": 4,
    "det_skew_shift": 4,
    "det_linear_maps": 4,
    "det_hermitian": 4,
    "det_dependency_param": 4,
    "det_rect_product": 4,
    "det_nonsingular_probability": 4,
    "det_order2": 4,
    "det_signed_cofactor": 4,
    "det_cramer3": 4,
    "det_triangle_area": 4,
    "det_rank_consistency": 4,
    "det_row_sum_max": 4, "det_positive_min": 4,
    # Phase 20 M03 — all 20 types, including the four legacy types, emit four.
    "complex_conjugate_linear": 4, "complex_abs_linear_decomp": 4,
    "complex_modulus_sum_eq": 4, "complex_root_modulus_sum": 4,
    "complex_de_moivre_power": 4, "complex_omega_power_expr": 4,
    "complex_common_roots_count": 4, "complex_lattice_count": 4,
    "complex_circle_distance": 4, "complex_apollonius": 4,
    "complex_pure_imag_locus": 4, "complex_triangle_area": 4,
    "complex_conjugate_eq_sum": 4, "complex_quadratic_sym": 4,
    "complex_sec_modulus": 4, "complex_sqrt_part": 4,
    # Phase 20 M03 second wave (owner directive: no cap)
    "complex_distance_between": 4, "complex_principal_arg": 4,
    "complex_arg_quotient": 4, "complex_modulus_sum_law": 4,
    "complex_unit_circle_count": 4, "complex_omega_product": 4,
    "complex_quotient_modulus": 4, "complex_multiply_imag": 4,
    "complex_square_imag": 4, "complex_linear_z_conj": 4,
    "complex_line_distance": 4, "complex_roots_polygon_area": 4,
    "complex_solution_count": 4, "complex_euler_cos_sum": 4,
    "complex_power_modulus": 4, "complex_pure_real_param": 4,
    "complex_rotation_image": 4, "complex_i_series": 4,
    "complex_circle_distance_max": 4, "complex_triangle_area_general": 4,
    "complex_collinear_param": 4, "complex_amp_power_ratio": 4,
    # Phase 20 M04 — all 86 types (4 legacy + 82 new) emit exactly four.
    "polar_to_cartesian_sum": 4, "cartesian_to_polar_angle": 4,
    "polar_distance_points": 4, "polar_line_axes_area": 4,
    "polar_circle_pole_radius": 4, "polar_conic_eccentricity": 4,
    "polar_conic_min_radius": 4, "polar_focal_chords_perp": 4,
    "line_section_formula": 4, "line_collinear_param": 4,
    "line_triangle_area_vertex": 4, "coord_parallelogram_vertex": 4,
    "line_acute_angle_tan": 4, "line_perp_bisector_intercept": 4,
    "line_rotation_slope": 4, "line_point_distance": 4,
    "line_parallel_distance": 4, "line_mirror_image_point": 4,
    "line_ray_reflection_abscissa": 4, "line_concurrent_param": 4,
    "line_family_max_distance": 4, "line_axes_min_area": 4,
    "line_angle_bisector_intercept": 4, "triangle_orthocentre_sum": 4,
    "triangle_circumcentre_sum": 4, "triangle_incentre_sum": 4,
    "equilateral_triangle_line_area": 4, "pair_lines_homogeneous_angle": 4,
    "pair_lines_general_param": 4,
    "circle_general_radius": 4, "circle_axes_intercept_sum": 4,
    "circle_touch_axis_intercept": 4, "circle_diameter_quadratic": 4,
    "circle_concyclic_param": 4, "circle_secant_product_power": 4,
    "circle_concentric_tangent_len": 4, "circle_line_chord_length": 4,
    "circle_chord_midpoint_intercept": 4,
    "circle_subtended_chord_midpoint_radius": 4,
    "circle_chord_of_contact_area": 4, "circle_director_tangent_locus": 4,
    "circle_orthogonal_param": 4, "circle_common_tangents_count": 4,
    "circle_common_chord_length": 4, "circle_diameter_as_chord": 4,
    "circle_mirror_image_line": 4, "circle_point_min_distance": 4,
    "circle_pole_of_line": 4, "locus_section_point_circle": 4,
    "parabola_shifted_focus_sum": 4, "parabola_oblique_latus_rectum": 4,
    "parabola_focal_chord_segment": 4, "parabola_line_chord_length": 4,
    "parabola_focal_triangle_area": 4, "parabola_vertex_right_angle_chord": 4,
    "parabola_slope_tangent_contact": 4, "parabola_common_tangent_intercept": 4,
    "parabola_two_tangents_angle_tan": 4, "parabola_normal_reintersect": 4,
    "parabola_shortest_dist_line": 4,
    "ellipse_eccentricity_major_y": 4, "ellipse_latus_foci_params": 4,
    "ellipse_focal_radii_product": 4, "ellipse_minor_end_foci_cos": 4,
    "ellipse_slope_tangent_c": 4, "ellipse_latus_tangents_area": 4,
    "ellipse_normal_intercept": 4, "ellipse_chord_midpoint_intercept": 4,
    "ellipse_director_circle_radius": 4, "ellipse_chord_right_angle_origin": 4,
    "ellipse_perp_central_radii": 4, "locus_sliding_rod_latus": 4,
    "hyperbola_focal_diff_eccentricity": 4, "hyperbola_parametric_focus_x": 4,
    "hyperbola_confocal_ellipse_latus": 4, "hyperbola_conjugate_eccentricity": 4,
    "hyperbola_slope_tangent_c": 4, "hyperbola_asymptotes_angle_tan": 4,
    "hyperbola_normal_intercept": 4, "rect_hyperbola_chord_midpoint_area": 4,
    "rect_hyperbola_normal_reintersect": 4, "conic_general_centre_sum": 4,
}
SEED_BASE = 9000
SEED_STRIDE_TEMPLATE = 1000   # separate seed windows per template
SEED_STRIDE_INDEX = 100       # separate seed windows per question index (> max retries)
MAX_RETRIES = 60

# Units normalized to the owner's exact-four amendment: every type in these units
# must emit exactly 4 questions and pool exhaustion below four is a hard failure.
EXACT_FOUR_UNITS = {"M01", "M02", "M03", "M04"}
# Legacy types whose original 10-draw ID blocks are preserved when their unit is
# normalized: only the first four draws keep their shipped IDs; the six surplus
# slots per block become holes that are NEVER reassigned to different questions
# (local study history must never point at a different question).
LEGACY_ID_SLOTS = {
    "M01": {"matrix_determinant", "matrix_product_entry",
            "matrix_inverse_element", "matrix_adjugate_element"},
    "M02": {"det_3x3", "cofactor_minor", "cramers_x", "det_scale"},
    "M03": {"complex_modulus", "complex_multiply_real",
            "complex_divide_real", "complex_square_real"},
    "M04": {"coord_distance", "coord_slope",
            "coord_y_intercept", "coord_line_at_x"},
}
LEGACY_SLOT_WIDTH = 10


def unit_classes(unit_id: str):
    return [(cls, tpl) for (cls, tpl) in REGISTRY
            if cls.unit_id == unit_id]


def _make_with_seed(cls, seed):
    """Generate one question from `cls` at `seed`, raising on duplicate/non-finite options."""
    rng = SeededRNG(seed)
    return cls().generate(rng)


def build_unit(unit_id: str):
    subject_id, title = UNITS[unit_id]
    entries = unit_classes(unit_id)
    questions, solutions = [], {}
    seen_stems = set()
    seen_keys = set()
    seed_offset = SEED_BASE + UNITS_ORDER.index(unit_id) * 1000
    seq = 0
    # Preserve shipped question IDs of normalized units despite removing the six
    # surplus draws of each legacy type. IDs must never be reassigned to different
    # questions in local study history.
    legacy_slots = LEGACY_ID_SLOTS.get(unit_id, set())
    preserve_ids = unit_id in LEGACY_ID_SLOTS
    id_offset = 0
    for ci, (cls, tpl) in enumerate(entries):
        per_tpl = PER_TEMPLATE_TPL.get(tpl, PER_TEMPLATE.get(unit_id, DEFAULT_PER_TEMPLATE))
        if unit_id in EXACT_FOUR_UNITS and per_tpl != 4:
            raise ValueError(f"{unit_id} {tpl}: exactly four questions required")
        base = seed_offset + ci * SEED_STRIDE_TEMPLATE
        for k in range(per_tpl):
            seed = base + k * SEED_STRIDE_INDEX
            q = None
            used_seed = None
            for attempt in range(MAX_RETRIES):
                try:
                    cand = _make_with_seed(cls, seed + attempt)
                    if cand["stem"] in seen_stems:
                        continue  # duplicate stem -> try next seed
                    # optional semantic key: a generator may declare two draws that differ
                    # only in inactive numbers to be the same problem (Phase 20, opt-in;
                    # templates without it dedup on the exact stem as before)
                    dkey = cand.get("dedup_key")
                    if dkey is not None and (tpl, dkey) in seen_keys:
                        continue
                    q = cand
                    used_seed = seed + attempt
                    break
                except AssertionError:
                    continue
            if q is None:
                if unit_id in EXACT_FOUR_UNITS:
                    raise ValueError(f"{unit_id} {tpl}: exhausted pool before four questions")
                # Legacy unprocessed units retain their original behavior.
                break
            seen_stems.add(q["stem"])
            if q.get("dedup_key") is not None:
                seen_keys.add((tpl, q["dedup_key"]))
            seq += 1
            id_number = id_offset + k + 1 if preserve_ids else seq
            qid = f"unlim-{unit_id}-q{id_number:03d}"
            question = {
                "id": qid,
                "qNumber": seq,
                "sourceType": "unlimited-unit",
                "subjectId": subject_id,
                "unitId": unit_id,
                "category": q["category"],
                "fullTwelfths": 12 if q["category"] == 1 else 24,
                "negativeTwelfths": 3 if q["category"] == 1 else 0,
                "stemLatex": q["stem"],
                "stemFigure": None,
                "options": q["options"],
                "key": {
                    "status": "active",
                    "correct": q["correct_letters"],
                    "keyTier": "sympy-verified-original",
                    "sourceRef": f"Unlimited generator {tpl} (seed={used_seed})",
                },
                "difficulty": q["difficulty"],
                "tags": q["tags"],
            }
            questions.append(question)
            solutions[qid] = q["solution"]
        if preserve_ids:
            id_offset += LEGACY_SLOT_WIDTH if tpl in legacy_slots else per_tpl

    max_twelfths = sum(q["fullTwelfths"] for q in questions)
    set_id = f"unlimited-{unit_id}"
    set_doc = {
        "setId": set_id,
        "sourceType": "unlimited-unit",
        "setKind": "unlimited-unit",
        "title": f"Unlimited Unit Practice · {title}",
        "subjectIds": [subject_id],
        "unitIds": [unit_id],
        "questionCount": len(questions),
        "maxTwelfths": max_twelfths,
        "recommendedMinutes": len(questions) * 2,
        "authoringNote": f"Procedurally generated, 100% originally authored, SymPy-verified ({len(questions)} questions).",
        "questions": questions,
    }
    return set_doc, solutions


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(SOL_DIR, exist_ok=True)
    manifest_add = []
    for unit_id in UNITS_ORDER:
        set_doc, solutions = build_unit(unit_id)
        sid = set_doc["setId"]
        # set JSON (schema §2.5, no embedded solutions)
        path = os.path.join(OUT_DIR, f"{sid}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(set_doc, fh, ensure_ascii=False, indent=2)
        # companion worked solutions (schema §2.3), as data-loader expects
        sol_path = os.path.join(SOL_DIR, f"practice-{sid}.solutions.json")
        with open(sol_path, "w", encoding="utf-8") as fh:
            json.dump({"setId": sid, "solutions": solutions}, fh, ensure_ascii=False, indent=2)
        print(f"[built] {path}  ({set_doc['questionCount']} questions, maxTwelfths={set_doc['maxTwelfths']}) "
              f"+ {os.path.basename(sol_path)}")
        manifest_add.append({
            "setId": sid,
            "sourceType": "unlimited-unit",
            "setKind": "unlimited-unit",
            "title": set_doc["title"],
            "subjectIds": set_doc["subjectIds"],
            "unitIds": set_doc["unitIds"],
            "questionCount": set_doc["questionCount"],
            "maxTwelfths": set_doc["maxTwelfths"],
            "dataFile": f"./_data/practice-sets/{sid}.json",
            "solutionsFile": f"./_data/solutions/practice-{sid}.solutions.json",
        })

    # update manifest entries: drop any prior unlimited-unit entry (regenerated fresh),
    # keep unrelated curated-practice entries, then append the new 7
    manifest_path = os.path.join(ROOT, "_data", "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    existing = [e for e in (manifest.get("practiceSets") or [])
                if e.get("sourceType") != "unlimited-unit"]
    manifest["practiceSets"] = existing + manifest_add
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    print(f"[manifest] updated _data/manifest.json with {len(manifest_add)} unlimited-unit sets")


if __name__ == "__main__":
    main()
