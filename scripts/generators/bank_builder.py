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
PER_TEMPLATE = {"E07": 8, "M01": 4, "M02": 4, "M03": 4, "M04": 4, "M05": 4, "M06": 4, "M07": 4,
                "M08": 4, "M09": 4, "M10": 4, "M11": 4}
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
    # Phase 20 P01 — exact-four for the four legacy conversion types and
    # all 23 new Units/Dimensions & Measurement templates (27 x 4 = 108).
    "unit_km_to_m": 4, "unit_g_to_kg": 4,
    "unit_speed_ms": 4, "unit_density": 4,
    "dim_params_equation": 4, "dim_match": 4, "dim_direct": 4,
    "dim_same_as": 4, "dim_alt_base": 4, "dim_exponent_combo": 4,
    "unit_of_expression": 4, "sigfig_sum": 4, "sigfig_count": 4,
    "sigfig_product": 4, "error_pct": 4, "error_abs_lc": 4,
    "error_relative_readings": 4, "vernier_lc": 4, "vernier_reading": 4,
    "vernier_zero_error": 4, "screw_reading": 4, "screw_lc": 4,
    "lc_inference": 4, "unit_convert_systems": 4, "dim_consistency": 4,
    "base_vs_derived": 4, "accuracy_precision_scenario": 4,
    # Phase 20 P02 — exact-four for the four legacy kinematics types and
    # all 32 new Kinematics templates (36 x 4 = 144).
    "kinematics_final_velocity": 4, "kinematics_displacement": 4,
    "kinematics_acceleration": 4, "kinematics_avg_velocity": 4,
    "nth_second_displacement": 4, "x_of_t_analysis": 4,
    "turning_point_time": 4, "stopping_distance": 4,
    "vertical_throw_height": 4, "free_fall_speed_height": 4,
    "free_fall_from_carrier": 4, "relative_velocity_pursuit": 4,
    "two_phase_motion": 4, "drop_chain_heights": 4,
    "river_boat_crossing": 4, "projectile_height_at_time": 4,
    "projectile_direction_angle": 4, "projectile_range_ratio": 4,
    "projectile_height_ratio": 4, "projectile_same_range_times": 4,
    "projectile_max_range": 4, "projectile_ke_apex": 4,
    "projectile_incline_range": 4, "projectile_angular_momentum": 4,
    "angular_kinematics": 4, "vertical_circle_energy": 4,
    "banked_road_friction": 4, "drum_wall_friction": 4,
    "turn_pendulum_angle": 4, "velocity_composition_absolute": 4,
    "v_t_graph_validity": 4, "uniform_motion_concept": 4,
    "projectile_time_of_flight": 4, "vertical_circle_min_velocity": 4,
    "graph_reading_xt_vt": 4, "horizontal_projectile": 4,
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
    # Phase 20 M04 — all 46 JELET-focused types (4 legacy + 42 new) emit exactly four.
    "polar_to_cartesian_sum": 4, "cartesian_to_polar_angle": 4,
    "polar_distance_points": 4, "polar_circle_pole_radius": 4,
    "polar_conic_eccentricity": 4, "polar_conic_min_radius": 4,
    "line_section_formula": 4, "line_collinear_param": 4,
    "line_triangle_area_vertex": 4, "line_acute_angle_tan": 4,
    "line_perp_bisector_intercept": 4, "line_rotation_slope": 4,
    "line_point_distance": 4, "line_parallel_distance": 4,
    "circle_general_radius": 4, "circle_axes_intercept_sum": 4,
    "circle_touch_axis_intercept": 4, "circle_diameter_quadratic": 4,
    "circle_secant_product_power": 4, "circle_concentric_tangent_len": 4,
    "circle_line_chord_length": 4, "circle_orthogonal_param": 4,
    "circle_common_tangents_count": 4, "circle_point_min_distance": 4,
    "parabola_shifted_focus_sum": 4, "parabola_focal_chord_segment": 4,
    "parabola_line_chord_length": 4, "parabola_focal_triangle_area": 4,
    "parabola_slope_tangent_contact": 4, "parabola_common_tangent_intercept": 4,
    "parabola_two_tangents_angle_tan": 4, "parabola_normal_reintersect": 4,
    "ellipse_eccentricity_major_y": 4, "ellipse_latus_foci_params": 4,
    "ellipse_focal_radii_product": 4, "ellipse_slope_tangent_c": 4,
    "ellipse_normal_intercept": 4, "hyperbola_focal_diff_eccentricity": 4,
    "hyperbola_parametric_focus_x": 4, "hyperbola_slope_tangent_c": 4,
    "hyperbola_normal_intercept": 4, "conic_general_centre_sum": 4,
    # Phase 20 — 24 JELET-focused M05 (Vector Algebra) templates
    "vec_section_internal_sum": 4, "vec_section_external_mag_sq": 4,
    "vec_collinear_points_param": 4, "vec_direction_cosines_comp": 4,
    "vec_unit_xy_perp_weighted": 4, "vec_decomp_perp_mag_sq": 4,
    "vec_zero_sum_pairwise_dot": 4, "vec_zero_sum_angle_cos": 4,
    "vec_linear_comb_modulus_sq": 4, "vec_angle_cos_3d": 4,
    "vec_orthogonal_param": 4, "vec_work_done_resultant": 4,
    "vec_projection_3d_on_sum": 4, "vec_perp_both_scaled": 4,
    "vec_lagrange_identity": 4, "vec_triangle_area_3d": 4,
    "vec_parallelogram_diag_area": 4, "vec_moment_of_force_dir": 4,
    "vec_parallelepiped_volume": 4, "vec_tetrahedron_fourth_vertex": 4,
    "vec_coplanar_param": 4, "vec_stp_linear_cycle": 4,
    "vec_vtp_baccab_dot": 4, "vec_linear_comb_3d_coeffs": 4,
    # Phase 20 M06 — all 56 types (4 legacy + 52 new) emit exactly 4 questions.
    "func_domain_sqrt_interval": 4, "func_domain_arcsin_log": 4,
    "func_range_trig_linear": 4, "func_range_quad_rational": 4,
    "func_period_trig_sum": 4, "func_composition_eval": 4,
    "func_even_odd_decomp": 4, "func_exp_sym_sum": 4,
    "lim_inf_radical_diff": 4, "lim_alg_radical_zero": 4,
    "lim_power_formula": 4, "lim_trig_standard": 4,
    "lim_trig_sin_pi_cos2": 4, "lim_exp_log_standard": 4,
    "lim_one_inf_rational": 4, "lim_one_inf_exp_trig": 4,
    "lim_lhospital_log_cos": 4, "lim_lhospital_two_param": 4,
    "lim_lhospital_sqrt_ratio": 4, "lim_composite_piecewise": 4,
    "lim_pointwise_power_n": 4, "lim_pointwise_cos_power": 4,
    "lim_floor_squeeze": 4, "lim_double_root_residue": 4,
    "cont_removable_rational": 4, "cont_trig_one_minus_cos": 4,
    "cont_piecewise_two_join": 4, "cont_jump_magnitude": 4,
    "diff_piecewise_smooth": 4, "diff_abs_trig_exp_zero": 4,
    "diff_mod_sum_slope": 4, "diff_oscillatory_xp_sin": 4,
    "diff_difference_quotient": 4, "diff_func_eq_first_prin": 4,
    "diff_quotient_rule_val": 4, "diff_exp_trig_second": 4,
    "diff_implicit_curve_slope": 4, "diff_implicit_mod_slope": 4,
    "diff_parametric_first": 4, "diff_parametric_second": 4,
    "diff_logarithmic_power": 4, "diff_log_trig_ratio": 4,
    "diff_arctan_telescope": 4, "diff_harmonic_linear_h": 4,
    "diff_inv_trig_rational": 4, "diff_leibniz_nth_zero": 4,
    "diff_nth_trig_zero": 4,
    "mvt_rolle_power": 4, "mvt_rolle_poly_exp": 4,
    "mvt_lagrange_cubic": 4, "mvt_lagrange_sqrt": 4,
    "mvt_ineq_sqrt_bound": 4,
    # Phase 20 M07 — all 40 types (4 legacy + 36 new) emit exactly 4 questions.
    "tangent_slope_parametric": 4, "tangent_slope_trig_param": 4,
    "shadow_related_rate": 4, "cone_wetted_rate": 4,
    "cylinder_min_surface": 4, "cone_cylinder_volume_ratio": 4,
    "max_product_linear_constraint": 4, "min_max_quadratic_relation": 4,
    "normal_hyperbola_chord": 4, "increasing_interval_log_quad": 4,
    "cubic_derivative_min": 4, "monotonicity_inverse_trig_log": 4,
    "piecewise_max_value": 4, "rectangle_triangle_max_area": 4,
    "interp_error_bound": 4, "normal_hyperbola_slope": 4,
    "parabola_min_value": 4, "ladder_sliding_rate": 4,
    "sphere_volume_rate": 4, "approx_delta_y": 4,
    "tangent_intercept_x": 4, "normal_intercept_x": 4,
    "tangent_parallel_line": 4, "subtangent_length": 4,
    "subnormal_length": 4, "increasing_interval_cubic": 4,
    "local_max_min_values_cubic": 4, "global_max_endpoint": 4,
    "inflection_point_x": 4, "open_box_max_volume": 4,
    "fence_max_area": 4, "min_distance_point_curve": 4,
    "open_cylinder_min_surface": 4, "normal_line_y_intercept": 4,
    "tangent_line_y_intercept": 4, "cubic_extrema_count": 4,
    # Phase 20 M10 — all 35 ODE types, the four legacy ones included, emit four.
    "ode_constant_slope": 4, "ode_linear_forcing": 4,
    "ode_cubic_forcing": 4, "ode_decay_poly": 4,
    "ode_order_degree_linear": 4, "ode_order_degree_quadratic": 4,
    "ode_order_degree_radical": 4, "ode_separable_exponential": 4,
    "ode_separable_arctan": 4, "ode_separable_logistic": 4,
    "ode_homogeneous_classic": 4, "ode_homogeneous_parameter": 4,
    "ode_homogeneous_tan_substitution": 4, "ode_exact_polynomial": 4,
    "ode_exact_grouped": 4, "ode_exact_integrating_factor": 4,
    "ode_exact_solution_curve": 4, "ode_integrating_factor_power": 4,
    "ode_linear_sin_coefficient": 4, "ode_linear_sec_tan": 4,
    "ode_linear_reciprocal": 4, "ode_linear_initial_value": 4,
    "ode_linear_substitution_trig": 4, "ode_linear_multiply_arctan": 4,
    "ode_higher_degree_solvable_p": 4, "ode_clairaut": 4,
    "ode_higher_degree_quadratic_p": 4, "ode_orthogonal_family": 4,
    "ode_cf_repeated_root": 4, "ode_cf_complex_roots": 4,
    "ode_pi_distinct_real": 4, "ode_pi_polynomial": 4,
    "ode_pi_sine_cosine": 4, "ode_pi_eax_vx": 4, "ode_pi_resonance": 4,
    # Phase 20 M11 — all 55 probability types, the four legacy ones
    # included, emit four.
    "prob_complement": 4, "prob_combination": 4, "prob_and": 4, "prob_or": 4,
    "prob_die_sum_count": 4, "prob_favorable_over_total": 4, "prob_ordered_pair_min": 4,
    "prob_dice_pair_inequality": 4, "prob_multiples_range": 4, "prob_product_divisible": 4,
    "prob_cards_subset": 4, "prob_subset_special": 4, "prob_quadratic_condition_count": 4,
    "prob_ap_triple": 4, "prob_min_tosses_atleast": 4, "prob_at_least_one_n": 4,
    "prob_exactly_one_of_two": 4, "prob_complement_sum": 4,
    "prob_demorgan_union_complement": 4, "prob_independent_from_conditionals": 4,
    "prob_multiplication_conditional": 4, "prob_conditional_draw": 4,
    "prob_conditional_sum_event": 4, "prob_independent_pair_solve": 4,
    "prob_independent_solve_ordered": 4, "prob_bayes_two_urn": 4,
    "prob_bayes_three_urn": 4, "prob_bayes_defective_pct": 4,
    "prob_total_probability_two": 4, "prob_transfer_draw": 4,
    "prob_unknown_config_draw": 4, "prob_missing_card_bayes": 4, "prob_binomial_exact": 4,
    "prob_binomial_atleast": 4, "prob_binomial_mean_from_variance": 4,
    "prob_qualify_atleast_two": 4, "prob_alternating_win_k": 4,
    "prob_alternating_win_two": 4, "prob_geometric_even_success": 4,
    "prob_geometric_memoryless": 4, "prob_year_53_weekdays": 4,
    "prob_det_binary_invertible": 4, "prob_set_neither_count": 4,
    "prob_injective_mappings": 4, "prob_matching_fixed_point": 4, "prob_minmax_subset": 4,
    "prob_disjoint_subsets": 4, "prob_pandigital_div": 4, "prob_unit_digit_product": 4,
    "prob_none_independent": 4, "prob_system_unique_count": 4, "prob_urn_recolor_draw": 4,
    "prob_union_general": 4, "prob_conditional_value": 4,
    "prob_binomial_n_from_moments": 4,
    # Phase-20 P03 · Laws of Motion — exactly four questions per template
    "lnm_net_force": 4, "lnm_acceleration": 4, "lnm_weight": 4,
    "lnm_friction": 4, "angular_momentum_magnitude": 4, "cm_rod_distribution": 4,
    "cm_velocity_two_particles": 4, "collision_1d_elastic": 4, "collision_oblique_2d": 4,
    "constraint_movable_pulley": 4, "explosion_momentum": 4, "force_time_integration": 4,
    "friction_angle_plane": 4, "friction_pole_slide": 4, "friction_vertical_plate": 4,
    "impulse_momentum_change": 4, "incline_friction_acceleration": 4, "inelastic_embedded": 4,
    "moment_of_inertia": 4, "net_force_from_motion": 4, "pendulum_energy_max": 4,
    "pendulum_period_ratio": 4, "pseudo_force_utube": 4, "pulley_atwood": 4,
    "resultant_two_forces": 4, "rolling_energy": 4, "shm_energy_fraction": 4,
    "shm_phase_velocity": 4, "shm_superposition": 4, "spring_force_amplitude": 4,
    "table_friction_pulley": 4, "table_pulley_hanging_mass": 4, "tension_string_limit": 4,
    "torque_angular_acceleration": 4,
    # Phase-20 P04 · Work, Power & Energy — exactly four questions per template
    "wpe_work": 4, "wpe_kinetic": 4, "wpe_power": 4, "wpe_potential": 4,
    "angled_force_work": 4, "bounce_height_after_n": 4, "bounce_total_distance": 4, "bullet_penetration_extra": 4,
    "chain_table_work": 4, "constant_power_speed": 4, "conservative_work_potential_diff": 4, "drag_work_drop": 4,
    "drilling_power_heating": 4, "equal_momentum_ke_ratio": 4, "fall_speed_height": 4, "friction_work_distance": 4,
    "groove_restitution_interval": 4, "incline_friction_work": 4, "inverse_force_work": 4, "ke_gain_percent": 4, "ke_pe_ratio_height": 4,
    "linear_force_rest_distance": 4, "momentum_ke_value": 4, "pendulum_max_ke": 4, "poly_force_work": 4,
    "potential_gradient_force": 4, "sand_penetration_force": 4, "spring_constant_force_max": 4, "spring_potential_energy": 4,
    "spring_release_speed": 4, "time_force_power": 4, "v_of_x_work": 4, "vector_force_work": 4,
    "vertical_loop_bottom_speed": 4, "work_energy_x_of_t": 4, "zero_work_coefficient": 4,
    # Phase-20 P05 · Gravitation — exactly four questions per template
    "grav_force": 4, "grav_accel": 4, "grav_escape": 4, "grav_period": 4,
    "escape_velocity_planet_scale": 4, "escape_velocity_density_scale": 4,
    "delta_u_height": 4, "g_percent_depth_height": 4, "orbit_transfer_energy": 4,
    "kepler_period_ratio_stars": 4, "height_for_g_fraction": 4,
    "kepler_period_scale": 4, "period_percent_increase": 4,
    "escape_energy_infinity": 4, "orbital_angular_momentum": 4,
    "g_scale_mass_radius": 4, "satellite_ke_gR": 4, "collapse_time_scale": 4,
    "escape_speed_at_height": 4, "orbital_angular_momentum_ratio": 4,
    "modified_force_period_exponent": 4, "seconds_pendulum_height": 4,
    "g_at_height_fraction": 4, "weight_on_planet": 4,
    "orbital_speed_surface": 4, "near_surface_period": 4,
    "density_period_ratio": 4, "satellite_energy_relation": 4,
    "perihelion_speed_ratio": 4, "two_mass_potential": 4,
    "rotation_weightlessness_omega": 4, "g_depth_value": 4,
    "relative_angular_velocity": 4, "height_for_g_percent_change": 4,
    "binding_energy_satellite": 4, "orbital_speed_at_height": 4,
    "work_infinity_centre": 4, "escape_velocity_density_ordering": 4,
    "triangle_rearrangement_work": 4,
    # Phase-20 P06 · Elasticity — exactly four questions per template
    "elas_hooke_force": 4, "elas_young": 4, "elas_stress": 4, "elas_strain": 4,
    "poisson_volume_strain": 4, "poisson_diameter_strain": 4, "elastic_moduli_relation": 4,
    "elastic_stress_from_strain": 4, "wire_breaking_min_length": 4, "thermal_tension_ratio": 4,
    "bulk_pressure_for_percent": 4, "bulk_percent_decrease": 4, "young_intrinsic_dimensions": 4,
    "series_equal_elongation": 4, "elastic_energy_stretched": 4, "gas_compression_work": 4,
    "same_extension_young_ratio": 4, "stacked_strings_ratio": 4, "series_strings_extension": 4,
    "lift_max_acceleration": 4, "shear_cube_displacement": 4, "sea_depth_compression": 4,
    "equal_force_elongation_ratio": 4, "young_modulus_experiment": 4, "elastic_energy_density": 4,
    "bulk_initial_volume": 4, "shear_angle_rod": 4, "shear_slab_moduli": 4,
    "hooke_natural_length": 4, "wire_stress_height_fraction": 4, "bulk_volume_contraction": 4,
    # Phase-20 P07 · Surface Tension — exactly four questions per template
    "sft_bubble_pressure": 4, "sft_droplet_pressure": 4, "sft_capillary_rise": 4,
    "sft_surface_energy": 4, "sft_coalesce_energy_ratio": 4, "sft_split_energy_gain": 4,
    "sft_split_work_symbolic": 4, "sft_split_work_two_ways": 4, "sft_coalesce_released_numeric": 4,
    "sft_coalesce_released_symbolic": 4, "sft_coalesce_released_radical": 4, "sft_bubble_expansion_work": 4,
    "sft_bubble_new_radius": 4, "sft_submerged_bubble_pressure": 4, "sft_submerged_bubble_tension": 4,
    "sft_common_surface_radius": 4, "sft_excess_pressure_volume_ratio": 4, "sft_absolute_pressure_volume_ratio": 4,
    "sft_vacuum_bubbles_merge": 4, "sft_concentric_bubble_radius": 4, "sft_column_balances_bubble": 4,
    "sft_drop_tension_from_excess": 4, "sft_half_immersed_drop": 4, "sft_coalesce_energy_per_volume": 4,
    "sft_capillary_percent_change": 4, "sft_capillary_liquid_b": 4, "sft_capillary_inclined": 4,
    "sft_tension_from_capillary": 4, "sft_capillary_tangent_angle": 4, "sft_depression_rise_radius_ratio": 4,
    "sft_capillary_mass_scaling": 4, "sft_utube_level_difference": 4, "sft_contact_cosine_ratio": 4,
    "sft_capillary_relation_set": 4, "sft_statement_pair": 4, "sft_statement_select": 4,
    "sft_assertion_reason": 4, "sft_unit_forms": 4, "sft_same_dimensions": 4,
    "sft_proportionality": 4, "sft_capillary_height_radius": 4,
    "sft_short_tube_meniscus": 4, "sft_film_slider_force": 4, "sft_ring_pull_force": 4,
    "sft_floating_needle": 4, "sft_film_area_work": 4, "sft_plates_film_force": 4,
    "sft_capillary_in_lift": 4, "sft_dropper_mass": 4,
    # Phase-20 P08 · Fluid Mechanics — exactly four questions per template
    "flu_upthrust": 4, "flu_pressure": 4, "flu_hydraulic": 4, "flu_bernoulli_speed": 4,
    "flu_depth_pressure_percent": 4, "flu_depth_difference": 4, "flu_base_force": 4, "flu_partition_force": 4,
    "flu_lift_pressure": 4, "flu_lift_work": 4, "flu_press_diameter": 4, "flu_connected_vessels": 4,
    "flu_barometer_lift": 4, "flu_utube_liquids": 4, "flu_rotating_vessel": 4, "flu_rotating_tube": 4,
    "flu_bubble_rises": 4, "flu_submerged_height": 4, "flu_volume_outside": 4, "flu_extra_load_depth": 4,
    "flu_max_load": 4, "flu_hollow_sphere": 4, "flu_variable_density": 4, "flu_two_liquid_cylinder": 4,
    "flu_oil_layer": 4, "flu_interface_ratio": 4, "flu_ice_melts": 4, "flu_boat_stone": 4,
    "flu_equal_weights": 4, "flu_sinking_acceleration": 4, "flu_float_oscillation": 4, "flu_bubble_mass": 4,
    "flu_warm_water_float": 4, "flu_rod_balance": 4, "flu_liquid_by_weighing": 4, "flu_solid_by_weighing": 4,
    "flu_float_two_liquids": 4, "flu_hose_holes": 4, "flu_pipe_speed_ratio": 4, "flu_tank_level_rate": 4,
    "flu_falling_stream": 4, "flu_bernoulli_drop": 4, "flu_flow_rate": 4, "flu_pressure_fraction": 4,
    "flu_valve_gauge": 4, "flu_wing_lift": 4, "flu_wing_percent": 4, "flu_bernoulli_form": 4,
    "flu_loaded_tank": 4, "flu_jet_range": 4, "flu_max_range_depth": 4, "flu_two_holes": 4,
    "flu_steady_level": 4, "flu_jet_force": 4, "flu_mesh_pressure": 4, "flu_venturi": 4,
    "flu_rising_pipe": 4, "flu_reynolds_form": 4, "flu_reynolds_flow": 4, "flu_flow_nature": 4,
    "flu_critical_speed": 4, "flu_terminal_speed": 4, "flu_viscosity_from_ball": 4, "flu_bubble_viscosity": 4,
    "flu_terminal_scaling": 4, "flu_drops_coalesce": 4, "flu_sphere_splits": 4, "flu_same_mass": 4,
    "flu_drag_from_mass": 4, "flu_drag_from_radius": 4, "flu_fall_height": 4, "flu_fall_height_scaling": 4,
    "flu_heat_rate": 4, "flu_river_shear": 4, "flu_plate_drag": 4, "flu_series_tubes": 4,
    "flu_pipe_flow_scaling": 4, "flu_graph_shape": 4, "flu_statement_pair": 4, "flu_statement_select": 4,
    "flu_assertion_reason": 4,
    # Phase-20 P09 · Thermal Expansion of Solids — exactly four questions per template
    "linear_expansion": 4, "area_expansion": 4, "volume_expansion": 4, "pendulum_error": 4,
    "thm_flask_mercury": 4, "thm_wall_stress": 4, "thm_apparent_coeff": 4, "thm_apparent_vessel_alpha": 4,
    "thm_overflow_volume": 4, "thm_composite_rod": 4, "thm_hole_diameter": 4, "thm_cube_volume": 4,
    "thm_ring_fit": 4, "thm_sheet_area_heat": 4, "thm_final_length": 4, "thm_clock_drift": 4,
    "thm_areal_cubical_from_alpha": 4, "thm_density_heated": 4, "thm_constant_difference": 4,
    "thm_alpha_from_data": 4, "thm_apparent_compare": 4, "thm_two_step_relation": 4,
    "thm_bimetal_side": 4, "thm_density_max_temp": 4, "thm_water_brim": 4, "thm_graph_shape": 4,
    "thm_statement_pair": 4, "thm_assertion_reason": 4,
    # Phase-20 P10 · Transmission of Heat — exactly four questions per template
    "stefan_boltzmann": 4, "newton_cooling": 4, "conduction_rate": 4, "compound_bar": 4,
    "tx_var_k_current": 4, "tx_series_unequal": 4, "tx_conductivity_concept": 4, "tx_junction_temp": 4,
    "tx_rod_ratio": 4, "tx_wien_peak": 4, "tx_stefan_ratio": 4, "tx_newton_time_ratio": 4,
    "tx_interface_temp": 4, "tx_net_radiation": 4, "tx_find_conductivity": 4, "tx_heat_transferred": 4,
    "tx_thermal_resistance": 4, "tx_parallel_current": 4, "tx_series_keq": 4, "tx_newton_absolute": 4,
    "tx_newton_rate": 4, "tx_stefan_inverse": 4, "tx_stefan_celsius": 4, "tx_kirchhoff_concept": 4,
    "tx_graph_shape": 4, "tx_conduction_scaling": 4, "tx_statement_pair": 4, "tx_assertion_reason": 4,
    # Phase-20 P11 · Thermodynamics — exactly four questions per template
    "thermo_heat": 4, "thermo_internal": 4, "thermo_work_isobaric": 4, "thermo_mayer": 4,
    "tx_first_law_path": 4, "tx_isobaric_work_fraction": 4, "tx_mixture_gamma": 4, "tx_vrms_scaling": 4,
    "tx_adiabatic_gamma": 4, "tx_first_law_statement": 4, "tx_adiabat_steepness": 4, "tx_mixing_temperature": 4,
    "tx_heating_curve": 4, "tx_phase_mixing": 4, "tx_first_law_numeric": 4, "tx_gamma_from_f": 4,
    "tx_isothermal_work": 4, "tx_isochoric_heat": 4, "tx_adiabatic_work": 4, "tx_carnot_efficiency": 4,
    "tx_carnot_work": 4, "tx_refrigerator_cop": 4, "tx_cyclic_area": 4, "tx_second_law": 4,
    "tx_free_expansion": 4, "tx_adiabatic_temperature": 4, "tx_bulk_modulus": 4, "tx_isothermal_split": 4,
    # Phase-20 E07 · Analog Circuits (OP-AMP) — exactly four questions per template
    "inverting_gain": 4, "non_inverting_gain": 4, "virtual_ground_vo": 4, "cmrr_db": 4, "opamp_facts": 4,
    "tx_comparator_angle": 4, "tx_transimpedance": 4, "tx_phase_config": 4, "tx_summing_amp": 4,
    "tx_subtractor": 4, "tx_integrator_dc": 4, "tx_differentiator": 4, "tx_buffer": 4,
    "tx_saturation_clip": 4, "tx_slew_freq": 4, "tx_gain_bandwidth": 4, "tx_cmrr_ratio": 4,
    "tx_input_resistance": 4, "tx_noninverting_vo": 4, "tx_feedback_fraction": 4,
    "tx_schmitt_threshold": 4, "tx_comparator_sign": 4, "tx_feedback_current": 4,
    "tx_ideal_specs": 4, "tx_virtual_short": 4, "tx_config_elements": 4, "tx_741_specs": 4,
    "plane_mirror_distance": 4, "inclined_mirrors": 4, "spherical_mirror_v": 4, "spherical_mirror_mag": 4,
    "tx_plane_deviation": 4, "tx_grazing_reflection_angle": 4, "tx_mirror_rotation": 4,
    "tx_image_approach_speed": 4, "tx_moving_mirror_image_speed": 4, "tx_min_mirror_height": 4,
    "tx_two_mirror_deviation": 4, "tx_parallel_mirror_images": 4, "tx_lateral_inversion": 4,
    "tx_inclined_images_odd": 4, "tx_inclined_images_noninteger": 4, "tx_mirror_angle_from_images": 4,
    "tx_focal_from_radius": 4, "tx_convex_image_distance": 4, "tx_convex_magnification": 4,
    "tx_concave_signed_image_distance": 4, "tx_concave_signed_magnification": 4,
    "tx_concave_inside_focus_distance": 4, "tx_concave_between_magnification": 4,
    "tx_concave_at_centre_distance": 4, "tx_image_height": 4, "tx_object_distance_from_image": 4,
    "tx_mirror_in_water": 4, "tx_convex_image_nature": 4,
}
SEED_BASE = 9000
SEED_STRIDE_TEMPLATE = 1000   # separate seed windows per template
SEED_STRIDE_INDEX = 100       # separate seed windows per question index (> max retries)
MAX_RETRIES = 60

# Units normalized to the owner's exact-four amendment: every type in these units
# must emit exactly 4 questions and pool exhaustion below four is a hard failure.
EXACT_FOUR_UNITS = {"M01", "M02", "M03", "M04", "M05", "M06", "M07", "M08", "M09", "M10", "M11", "P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09", "P10", "P11", "E07", "P12"}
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
    "M05": {"vector_dot", "vector_cross_mag",
            "vector_magnitude", "vector_projection"},
    "M06": {"derivative_value", "second_derivative",
            "tangent_slope", "limit_value"},
    "M07": {"max_value", "rate_of_change",
            "minimizer_x", "normal_slope"},
    "M08": {"euler_homogeneous", "first_partial",
            "implicit_diff", "total_differential"},
    "M09": {"integral_linear", "integral_constant",
            "integral_quadratic", "integral_between"},
    "M10": {"ode_constant_slope", "ode_linear_forcing",
            "ode_cubic_forcing", "ode_decay_poly"},
    "M11": {"prob_complement", "prob_combination",
            "prob_and", "prob_or"},
    "P01": {"unit_km_to_m", "unit_g_to_kg",
            "unit_speed_ms", "unit_density"},
    "P02": {"kinematics_final_velocity", "kinematics_displacement",
            "kinematics_acceleration", "kinematics_avg_velocity"},
    "P03": {"lnm_net_force", "lnm_acceleration", "lnm_weight", "lnm_friction"},
    "P04": {"wpe_work", "wpe_kinetic", "wpe_power", "wpe_potential"},
    "P05": {"grav_force", "grav_accel", "grav_escape", "grav_period"},
    "P06": {"elas_hooke_force", "elas_young", "elas_stress", "elas_strain"},
    "P07": {"sft_bubble_pressure", "sft_droplet_pressure",
            "sft_capillary_rise", "sft_surface_energy"},
    "P08": {"flu_upthrust", "flu_pressure", "flu_hydraulic", "flu_bernoulli_speed"},
    "P09": {"linear_expansion", "area_expansion", "volume_expansion", "pendulum_error"},
    "P10": {"stefan_boltzmann", "newton_cooling", "conduction_rate", "compound_bar"},
    "P11": {"thermo_heat", "thermo_internal", "thermo_work_isobaric", "thermo_mayer"},
    "P12": {"plane_mirror_distance", "inclined_mirrors", "spherical_mirror_v", "spherical_mirror_mag"},
    "E07": {"inverting_gain", "non_inverting_gain", "virtual_ground_vo", "cmrr_db", "opamp_facts"},
}
LEGACY_SLOT_WIDTH = 10
# Templates in M04 whose original (ci, id_offset) slots from 7982ecf are pinned
# after the owner-directed scope prune (40 JEE-Main/WBJEE-UG overkill templates
# retired), so every surviving unlim-M04-qNNN keeps its exact seed, stem,
# options, key and solution and no retired ID is ever reassigned.
PINNED_TEMPLATE_SLOTS = {
    # E07 legacy blocks are 8-wide (not the global LEGACY_SLOT_WIDTH=10): pin the true
    # offsets so retained first-four draws keep their shipped IDs/seeds, and pin the
    # first Phase-20 template at offset 40 so new items start at q041 with no hole.
    "E07": {
        "inverting_gain": (0, 0),
        "non_inverting_gain": (1, 8),
        "virtual_ground_vo": (2, 16),
        "cmrr_db": (3, 24),
        "opamp_facts": (4, 32),
        "tx_comparator_angle": (5, 40),
    },
    # Step-8 Round 1 removed two P08-scope templates (series capillary flow, q181-q184,
    # and terminal velocity, q189-q192). Their slots stay empty and the later
    # templates keep their seeds and IDs.
    "P07": {
        "sft_proportionality": (40, 184),
        "sft_short_tube_meniscus": (42, 192),
        "sft_film_slider_force": (43, 196),
        "sft_ring_pull_force": (44, 200),
        "sft_floating_needle": (45, 204),
        "sft_film_area_work": (46, 208),
        "sft_plates_film_force": (47, 212),
        "sft_capillary_in_lift": (48, 216),
        "sft_dropper_mass": (49, 220),
        "sft_capillary_height_radius": (50, 224),
    },
    "M04": {
        "coord_distance": (0, 0),
        "coord_slope": (1, 10),
        "coord_y_intercept": (2, 20),
        "coord_line_at_x": (3, 30),
        "polar_to_cartesian_sum": (4, 40),
        "cartesian_to_polar_angle": (5, 44),
        "polar_distance_points": (6, 48),
        "polar_circle_pole_radius": (8, 56),
        "polar_conic_eccentricity": (9, 60),
        "polar_conic_min_radius": (10, 64),
        "line_section_formula": (12, 72),
        "line_collinear_param": (13, 76),
        "line_triangle_area_vertex": (14, 80),
        "line_acute_angle_tan": (16, 88),
        "line_perp_bisector_intercept": (17, 92),
        "line_rotation_slope": (18, 96),
        "line_point_distance": (19, 100),
        "line_parallel_distance": (20, 104),
        "circle_general_radius": (33, 156),
        "circle_axes_intercept_sum": (34, 160),
        "circle_touch_axis_intercept": (35, 164),
        "circle_diameter_quadratic": (36, 168),
        "circle_secant_product_power": (38, 176),
        "circle_concentric_tangent_len": (39, 180),
        "circle_line_chord_length": (40, 184),
        "circle_orthogonal_param": (45, 204),
        "circle_common_tangents_count": (46, 208),
        "circle_point_min_distance": (50, 224),
        "parabola_shifted_focus_sum": (53, 236),
        "parabola_focal_chord_segment": (55, 244),
        "parabola_line_chord_length": (56, 248),
        "parabola_focal_triangle_area": (57, 252),
        "parabola_slope_tangent_contact": (59, 260),
        "parabola_common_tangent_intercept": (60, 264),
        "parabola_two_tangents_angle_tan": (61, 268),
        "parabola_normal_reintersect": (62, 272),
        "ellipse_eccentricity_major_y": (64, 280),
        "ellipse_latus_foci_params": (65, 284),
        "ellipse_focal_radii_product": (66, 288),
        "ellipse_slope_tangent_c": (68, 296),
        "ellipse_normal_intercept": (70, 304),
        "hyperbola_focal_diff_eccentricity": (76, 328),
        "hyperbola_parametric_focus_x": (77, 332),
        "hyperbola_slope_tangent_c": (80, 344),
        "hyperbola_normal_intercept": (82, 352),
        "conic_general_centre_sum": (85, 364),
    },
}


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
    pinned_slots = PINNED_TEMPLATE_SLOTS.get(unit_id, {})
    preserve_ids = unit_id in LEGACY_ID_SLOTS
    id_offset = 0
    for ci, (cls, tpl) in enumerate(entries):
        per_tpl = PER_TEMPLATE_TPL.get(tpl, PER_TEMPLATE.get(unit_id, DEFAULT_PER_TEMPLATE))
        if unit_id in EXACT_FOUR_UNITS and per_tpl != 4:
            raise ValueError(f"{unit_id} {tpl}: exactly four questions required")
        slot_ci, slot_id_offset = pinned_slots.get(tpl, (ci, id_offset))
        base = seed_offset + slot_ci * SEED_STRIDE_TEMPLATE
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
            id_number = (slot_id_offset + k + 1) if preserve_ids else seq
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
            id_offset = slot_id_offset + (LEGACY_SLOT_WIDTH if tpl in legacy_slots else per_tpl)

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
