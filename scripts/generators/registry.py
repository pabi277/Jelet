"""Phase 15 generator registry: every generator class tagged with unit/template.

Each entry is a 2-tuple ``(generator_class, template_name)``. The bank_builder
iterates this registry, generating N questions per generator from a seeded RNG and
writing the practice-set JSON.
"""
from __future__ import annotations
from .units.E07 import (
    E07InvertingGain, E07NonInvertingGain, E07VirtualGroundVo,
    E07CMRRdB, E07OpAmpFacts,
)
from .units.P12 import (
    P12PlaneMirrorDistance, P12InclinedMirrors, P12SphericalMirrorV,
    P12SphericalMirrorMag,
)
from .units.C07 import (
    C07HardnessCaCO3, C07TemporaryHardness, C07ChlorinationDose,
    C07EDTAHardness,
)
from .units.M08 import (
    M08Euler, M08FirstPartial, M08Implicit, M08TotalDifferential,
)
from .units.M01 import (
    M01Determinant, M01ProductEntry, M01InverseElement, M01AdjugateElement,
    M01AdjugateDet, M01DoubleAdjugateDet, M01Rank, M01EquationSolve,
    M01CayleyHamiltonK, M01ProductIdentityT, M01TransposeEntry, M01Trace,
    M01Det3x3, M01Product3x3Entry, M01Adjugate3x3Entry, M01Inverse3x3Entry,
    M01TransposeProductEntry, M01SquareEntry,
    M01SymSkewEntry, M01OrthogonalParams, M01PowerPolynomial, M01InverseLinear,
    M01Eigen2x2, M01TriDetParam, M01AdjParam, M01MulOps, M01DetScalar,
    M01TracePower, M01SymCount, M01SkewCount, M01SimultaneousSolve,
    M01CountTrAta,
    M01SingularParam, M01RotationPower, M01UnipotentPower3, M01AdjScalarDet,
    M01InvolutoryIdempotent,
)
from .units.M02 import (
    M02Det3x3, M02CofactorMinor, M02CramersX, M02DetScale,
    M02InfiniteParams,
    M02InconsistentParam,
    M02UniqueCount,
    M02HomogeneousRoot,
    M02NullRatio,
    M02IntegerSolutions,
    M02Vandermonde,
    M02RankOne,
    M02Circulant,
    M02PolynomialCoeff,
    M02LinearitySum,
    M02RowTransform,
    M02CofactorSum,
    M02AdjugateProduct,
    M02PowerPolynomial,
    M02Gram,
    M02TrigRange,
    M02TrigRoots,
    M02Logarithms,
    M02RankParameter,
    M02SymmetricCofactor,
    M02BorderedFactor,
    M02FloorInterval,
    M02FactorMultiplicity,
    M02SkewShift,
    M02LinearMaps,
    M02Hermitian,
    M02DependencyParam,
    M02RectProduct,
    M02NonsingularProbability,
    M02Order2,
    M02SignedCofactor,
    M02Cramer3,
    M02TriangleArea,
    M02RankConsistency, M02RowSumMax, M02PositiveMin,
)
from .units.M03 import (
    M03Modulus, M03MultiplyReal, M03DivideReal, M03SquareReal,
    M03ConjugateLinear, M03AbsLinearDecomp, M03ModulusSumEq, M03RootModulusSum,
    M03DeMoivrePower, M03OmegaPowerExpr, M03CommonRootsCount, M03LatticeCount,
    M03CircleDistance, M03Apollonius, M03PureImagLocus, M03TriangleArea,
    M03ConjugateEqSum, M03QuadraticSym, M03SecModulus, M03SqrtPart,
    M03DistanceBetween, M03PrincipalArg, M03ArgQuotient, M03ModulusSumLaw,
    M03UnitCircleCount, M03OmegaProduct, M03QuotientModulus, M03MultiplyImag,
    M03SquareImag, M03LinearZConj, M03LineDistance, M03RootsPolygonArea,
    M03SolutionCount, M03EulerCosSum, M03PowerModulus, M03PureRealParam,
    M03RotationImage, M03ISeries, M03CircleDistanceMax, M03TriangleAreaGeneral,
    M03CollinearParam, M03AmpPowerRatio,
)
from .units.M04 import (
    M04Distance, M04Slope, M04YIntercept, M04LineAtX,
    M04PolarToCartesianSum, M04CartesianToPolarAngle, M04PolarDistancePoints,
    M04PolarLineAxesArea, M04PolarCirclePoleRadius, M04PolarConicEccentricity,
    M04PolarConicMinRadius, M04PolarFocalChordsPerp,
    M04LineSectionFormula, M04LineCollinearParam, M04LineTriangleAreaVertex,
    M04CoordParallelogramVertex, M04LineAcuteAngleTan,
    M04LinePerpBisectorIntercept, M04LineRotationSlope, M04LinePointDistance,
    M04LineParallelDistance, M04LineMirrorImagePoint,
    M04LineRayReflectionAbscissa, M04LineConcurrentParam,
    M04LineFamilyMaxDistance, M04LineAxesMinArea,
    M04LineAngleBisectorIntercept, M04TriangleOrthocentreSum,
    M04TriangleCircumcentreSum, M04TriangleIncentreSum,
    M04EquilateralTriangleLineArea, M04PairLinesHomogeneousAngle,
    M04PairLinesGeneralParam,
    M04CircleGeneralRadius, M04CircleAxesInterceptSum,
    M04CircleTouchAxisIntercept, M04CircleDiameterQuadratic,
    M04CircleConcyclicParam, M04CircleSecantProductPower,
    M04CircleConcentricTangentLen, M04CircleLineChordLength,
    M04CircleChordMidpointIntercept, M04CircleSubtendedChordMidpointRadius,
    M04CircleChordOfContactArea, M04CircleDirectorTangentLocus,
    M04CircleOrthogonalParam, M04CircleCommonTangentsCount,
    M04CircleCommonChordLength, M04CircleDiameterAsChord,
    M04CircleMirrorImageLine, M04CirclePointMinDistance, M04CirclePoleOfLine,
    M04LocusSectionPointCircle,
    M04ParabolaShiftedFocusSum, M04ParabolaObliqueLatusRectum,
    M04ParabolaFocalChordSegment, M04ParabolaLineChordLength,
    M04ParabolaFocalTriangleArea, M04ParabolaVertexRightAngleChord,
    M04ParabolaSlopeTangentContact, M04ParabolaCommonTangentIntercept,
    M04ParabolaTwoTangentsAngleTan, M04ParabolaNormalReintersect,
    M04ParabolaShortestDistLine,
    M04EllipseEccentricityMajorY, M04EllipseLatusFociParams,
    M04EllipseFocalRadiiProduct, M04EllipseMinorEndFociCos,
    M04EllipseSlopeTangentC, M04EllipseLatusTangentsArea,
    M04EllipseNormalIntercept, M04EllipseChordMidpointIntercept,
    M04EllipseDirectorCircleRadius, M04EllipseChordRightAngleOrigin,
    M04EllipsePerpCentralRadii, M04LocusSlidingRodLatus,
    M04HyperbolaFocalDiffEccentricity, M04HyperbolaParametricFocusX,
    M04HyperbolaConfocalEllipseLatus, M04HyperbolaConjugateEccentricity,
    M04HyperbolaSlopeTangentC, M04HyperbolaAsymptotesAngleTan,
    M04HyperbolaNormalIntercept, M04RectHyperbolaChordMidpointArea,
    M04RectHyperbolaNormalReintersect, M04ConicGeneralCentreSum,
)
from .units.M05 import (
    M05DotProduct, M05CrossMagnitude, M05VectorMagnitude, M05ScalarProjection,
)
from .units.M06 import (
    M06DerivativeValue, M06SecondDerivative, M06TangentSlope, M06LimitValue,
)
from .units.M07 import (
    M07MaxValue, M07RateOfChange, M07MinimizerX, M07NormalSlope,
)
from .units.M09 import (
    M09DefiniteLinear, M09DefiniteConstant, M09DefiniteQuadratic, M09DefiniteBetween,
)
from .units.M10 import (
    M10ConstantSlope, M10LinearForcing, M10CubicForcing, M10DecayPoly,
)
from .units.M11 import (
    M11Complement, M11Combination, M11IndependentAnd, M11InclusionExclusion,
)
from .units.P01 import (
    P01KmToM, P01GToKg, P01SpeedMs, P01Density,
)
from .units.P02 import (
    P02FinalVelocity, P02Displacement, P02Acceleration, P02AverageVelocity,
)
from .units.P03 import (
    P03NetForce, P03Acceleration, P03Weight, P03Friction,
)
from .units.P04 import (
    P04Work, P04KineticEnergy, P04Power, P04PotentialEnergy,
)
from .units.P05 import (
    P05GravForce, P05GravAccel, P05EscapeSpeed, P05OrbitalPeriod,
)
from .units.P06 import (
    P06HookeForce, P06YoungModulus, P06Stress, P06Strain,
)
from .units.P07 import (
    P07BubblePressure, P07DropletPressure, P07CapillaryRise, P07SurfaceEnergy,
)
from .units.P08 import (
    P08Upthrust, P08Pressure, P08Hydraulic, P08BernoulliSpeed,
)
from .units.P11 import (
    P11Heat, P11InternalEnergy, P11WorkIsothermal, P11MayerRelation,
)
from .units.P13 import (
    P13SnellIndex, P13RefractiveSpeed, P13CriticalAngle, P13RefractiveIndex,
)
from .units.P14 import (
    P14ImageDistance, P14LensPower, P14LensMaker, P14Magnification,
)
from .units.P15 import (
    P15PhotonEnergy, P15KineticEnergy, P15StoppingPotential, P15ThresholdFrequency,
)
from .units.C01 import (
    C01DeBroglie, C01BohrRadius, C01OrbitalEnergy, C01ShellElectrons,
)
from .units.C02 import (
    C02BondOrder, C02FormalCharge, C02BondElectrons, C02OctetElectrons,
)
from .units.C03 import (
    C03Molarity, C03Normality, C03MolesFromMass, C03PhValue,
)
from .units.C04 import (
    C04OxidationNumber, C04FaradaysLaw, C04EquivalentWeight, C04ChargePassed,
)
from .units.C05 import (
    C05EquilibriumConstant, C05DegreeDissociation, C05ReactionQuotient, C05KpKcRelation,
)
from .units.C08 import (
    C08DegreeUnsaturation, C08AlkaneHydrogens, C08CombustionCO2, C08MolecularMass,
)
from .units.E01 import (
    E01OhmsLaw, E01SeriesResistance, E01ParallelResistance, E01WheatstoneBalance,
)
from .units.E02 import (
    E02TransformationRatio, E02SecondaryVoltage, E02TurnsFromCurrent, E02CopperLoss,
)
from .units.E03 import (
    E03SyncSpeed, E03BackEMF, E03Torque, E03ArmatureCurrent,
)
from .units.E04 import (
    E04RCTimeConstant, E04RLTimeConstant, E04TheveninResistance, E04CurrentDivider,
)
from .units.E05 import (
    E05RmsValue, E05InductiveReactance, E05CapacitiveReactance, E05RLImpedance,
)
from .units.E06 import (
    E06CollectorCurrent, E06AlphaBeta, E06EmitterCurrent, E06BiasCurrent,
)
from .units.E08 import (
    E08DeMorgan, E08AndGate, E08OrGate, E08TruthTableRows, E08Minterms,
)
from .units.C06 import (
    C06Ellingham, C06Calcination, C06BlisterCopper, C06Cyanidation,
)
from .units.P09 import (
    P09Linear, P09Area, P09Volume, P09PendulumError,
)
from .units.P10 import (
    P10StefanBoltzmann, P10NewtonCooling, P10ConductionRate, P10CompoundBar,
)

# (generator_class, template_name)
REGISTRY = [
    # E07 · Analog Circuits
    (E07InvertingGain, "inverting_gain"),
    (E07NonInvertingGain, "non_inverting_gain"),
    (E07VirtualGroundVo, "virtual_ground_vo"),
    (E07CMRRdB, "cmrr_db"),
    (E07OpAmpFacts, "opamp_facts"),
    # P12 · Reflection of Light
    (P12PlaneMirrorDistance, "plane_mirror_distance"),
    (P12InclinedMirrors, "inclined_mirrors"),
    (P12SphericalMirrorV, "spherical_mirror_v"),
    (P12SphericalMirrorMag, "spherical_mirror_mag"),
    # C07 · Water
    (C07HardnessCaCO3, "hardness_caco3"),
    (C07TemporaryHardness, "temporary_hardness"),
    (C07ChlorinationDose, "chlorination_dose"),
    (C07EDTAHardness, "edta_hardness"),
    # M08 · Partial Differentiation
    (M08Euler, "euler_homogeneous"),
    (M08FirstPartial, "first_partial"),
    (M08Implicit, "implicit_diff"),
    (M08TotalDifferential, "total_differential"),
    # M01 · Matrices
    (M01Determinant, "matrix_determinant"),
    (M01ProductEntry, "matrix_product_entry"),
    (M01InverseElement, "matrix_inverse_element"),
    (M01AdjugateElement, "matrix_adjugate_element"),
    (M01AdjugateDet, "matrix_adj_det_property"),
    (M01DoubleAdjugateDet, "matrix_double_adj_det"),
    (M01Rank, "matrix_rank"),
    (M01EquationSolve, "matrix_equation_solve"),
    (M01CayleyHamiltonK, "matrix_cayley_hamilton_k"),
    (M01ProductIdentityT, "matrix_product_identity_t"),
    (M01TransposeEntry, "matrix_transpose_entry"),
    (M01Trace, "matrix_trace"),
    (M01Det3x3, "matrix_det_3x3"),
    (M01Product3x3Entry, "matrix_product_3x3_entry"),
    (M01Adjugate3x3Entry, "matrix_adj_3x3_entry"),
    (M01Inverse3x3Entry, "matrix_inverse_3x3_entry"),
    (M01TransposeProductEntry, "matrix_transpose_product_entry"),
    (M01SquareEntry, "matrix_square_entry"),
    (M01SymSkewEntry, "matrix_sym_skew_entry"),
    (M01OrthogonalParams, "matrix_orthogonal_params"),
    (M01PowerPolynomial, "matrix_power_polynomial"),
    (M01InverseLinear, "matrix_inverse_linear"),
    (M01Eigen2x2, "matrix_eigen_2x2"),
    (M01TriDetParam, "matrix_tri_det_param"),
    (M01AdjParam, "matrix_adj_param"),
    (M01MulOps, "matrix_mul_ops"),
    (M01DetScalar, "matrix_det_scalar"),
    (M01TracePower, "matrix_trace_power"),
    (M01SymCount, "matrix_sym_count"),
    (M01SkewCount, "matrix_skew_count"),
    (M01SimultaneousSolve, "matrix_simultaneous_solve"),
    (M01CountTrAta, "matrix_count_tr_ata"),
    (M01SingularParam, "matrix_singular_param"),
    (M01RotationPower, "matrix_rotation_power"),
    (M01UnipotentPower3, "matrix_unipotent_power_3x3"),
    (M01AdjScalarDet, "matrix_adj_scalar_det"),
    (M01InvolutoryIdempotent, "matrix_involutory_idempotent"),
    # M02 · Determinants
    (M02Det3x3, "det_3x3"),
    (M02CofactorMinor, "cofactor_minor"),
    (M02CramersX, "cramers_x"),
    (M02DetScale, "det_scale"),
    (M02InfiniteParams, "det_infinite_params"),
    (M02InconsistentParam, "det_inconsistent_param"),
    (M02UniqueCount, "det_unique_count"),
    (M02HomogeneousRoot, "det_homogeneous_root"),
    (M02NullRatio, "det_null_ratio"),
    (M02IntegerSolutions, "det_integer_solutions"),
    (M02Vandermonde, "det_vandermonde"),
    (M02RankOne, "det_rank_one"),
    (M02Circulant, "det_circulant"),
    (M02PolynomialCoeff, "det_polynomial_coeff"),
    (M02LinearitySum, "det_linearity_sum"),
    (M02RowTransform, "det_row_transform"),
    (M02CofactorSum, "det_cofactor_sum"),
    (M02AdjugateProduct, "det_adjugate_product"),
    (M02PowerPolynomial, "det_power_polynomial"),
    (M02Gram, "det_gram"),
    (M02TrigRange, "det_trig_range"),
    (M02TrigRoots, "det_trig_roots"),
    (M02Logarithms, "det_logarithms"),
    (M02RankParameter, "det_rank_parameter"),
    (M02SymmetricCofactor, "det_symmetric_cofactor"),
    (M02BorderedFactor, "det_bordered_factor"),
    (M02FloorInterval, "det_floor_interval"),
    (M02FactorMultiplicity, "det_factor_multiplicity"),
    (M02SkewShift, "det_skew_shift"),
    (M02LinearMaps, "det_linear_maps"),
    (M02Hermitian, "det_hermitian"),
    (M02DependencyParam, "det_dependency_param"),
    (M02RectProduct, "det_rect_product"),
    (M02NonsingularProbability, "det_nonsingular_probability"),
    (M02Order2, "det_order2"),
    (M02SignedCofactor, "det_signed_cofactor"),
    (M02Cramer3, "det_cramer3"),
    (M02TriangleArea, "det_triangle_area"),
    (M02RankConsistency, "det_rank_consistency"),
    (M02RowSumMax, "det_row_sum_max"),
    (M02PositiveMin, "det_positive_min"),
    # M03 · Complex Numbers
    (M03Modulus, "complex_modulus"),
    (M03MultiplyReal, "complex_multiply_real"),
    (M03DivideReal, "complex_divide_real"),
    (M03SquareReal, "complex_square_real"),
    # Phase 20 M03 additions (appended — never inserted mid-block; seed windows
    # of the four legacy templates above are unchanged)
    (M03ConjugateLinear, "complex_conjugate_linear"),
    (M03AbsLinearDecomp, "complex_abs_linear_decomp"),
    (M03ModulusSumEq, "complex_modulus_sum_eq"),
    (M03RootModulusSum, "complex_root_modulus_sum"),
    (M03DeMoivrePower, "complex_de_moivre_power"),
    (M03OmegaPowerExpr, "complex_omega_power_expr"),
    (M03CommonRootsCount, "complex_common_roots_count"),
    (M03LatticeCount, "complex_lattice_count"),
    (M03CircleDistance, "complex_circle_distance"),
    (M03Apollonius, "complex_apollonius"),
    (M03PureImagLocus, "complex_pure_imag_locus"),
    (M03TriangleArea, "complex_triangle_area"),
    (M03ConjugateEqSum, "complex_conjugate_eq_sum"),
    (M03QuadraticSym, "complex_quadratic_sym"),
    (M03SecModulus, "complex_sec_modulus"),
    (M03SqrtPart, "complex_sqrt_part"),
    # Phase 20 M03 second wave (owner directive: no cap) — appended at the END
    (M03DistanceBetween, "complex_distance_between"),
    (M03PrincipalArg, "complex_principal_arg"),
    (M03ArgQuotient, "complex_arg_quotient"),
    (M03ModulusSumLaw, "complex_modulus_sum_law"),
    (M03UnitCircleCount, "complex_unit_circle_count"),
    (M03OmegaProduct, "complex_omega_product"),
    (M03QuotientModulus, "complex_quotient_modulus"),
    (M03MultiplyImag, "complex_multiply_imag"),
    (M03SquareImag, "complex_square_imag"),
    (M03LinearZConj, "complex_linear_z_conj"),
    (M03LineDistance, "complex_line_distance"),
    (M03RootsPolygonArea, "complex_roots_polygon_area"),
    (M03SolutionCount, "complex_solution_count"),
    (M03EulerCosSum, "complex_euler_cos_sum"),
    (M03PowerModulus, "complex_power_modulus"),
    (M03PureRealParam, "complex_pure_real_param"),
    (M03RotationImage, "complex_rotation_image"),
    (M03ISeries, "complex_i_series"),
    (M03CircleDistanceMax, "complex_circle_distance_max"),
    (M03TriangleAreaGeneral, "complex_triangle_area_general"),
    (M03CollinearParam, "complex_collinear_param"),
    (M03AmpPowerRatio, "complex_amp_power_ratio"),
    # M04 · Co-ordinate Geometry
    (M04Distance, "coord_distance"),
    (M04Slope, "coord_slope"),
    (M04YIntercept, "coord_y_intercept"),
    (M04LineAtX, "coord_line_at_x"),
    (M04PolarToCartesianSum, "polar_to_cartesian_sum"),
    (M04CartesianToPolarAngle, "cartesian_to_polar_angle"),
    (M04PolarDistancePoints, "polar_distance_points"),
    (M04PolarLineAxesArea, "polar_line_axes_area"),
    (M04PolarCirclePoleRadius, "polar_circle_pole_radius"),
    (M04PolarConicEccentricity, "polar_conic_eccentricity"),
    (M04PolarConicMinRadius, "polar_conic_min_radius"),
    (M04PolarFocalChordsPerp, "polar_focal_chords_perp"),
    (M04LineSectionFormula, "line_section_formula"),
    (M04LineCollinearParam, "line_collinear_param"),
    (M04LineTriangleAreaVertex, "line_triangle_area_vertex"),
    (M04CoordParallelogramVertex, "coord_parallelogram_vertex"),
    (M04LineAcuteAngleTan, "line_acute_angle_tan"),
    (M04LinePerpBisectorIntercept, "line_perp_bisector_intercept"),
    (M04LineRotationSlope, "line_rotation_slope"),
    (M04LinePointDistance, "line_point_distance"),
    (M04LineParallelDistance, "line_parallel_distance"),
    (M04LineMirrorImagePoint, "line_mirror_image_point"),
    (M04LineRayReflectionAbscissa, "line_ray_reflection_abscissa"),
    (M04LineConcurrentParam, "line_concurrent_param"),
    (M04LineFamilyMaxDistance, "line_family_max_distance"),
    (M04LineAxesMinArea, "line_axes_min_area"),
    (M04LineAngleBisectorIntercept, "line_angle_bisector_intercept"),
    (M04TriangleOrthocentreSum, "triangle_orthocentre_sum"),
    (M04TriangleCircumcentreSum, "triangle_circumcentre_sum"),
    (M04TriangleIncentreSum, "triangle_incentre_sum"),
    (M04EquilateralTriangleLineArea, "equilateral_triangle_line_area"),
    (M04PairLinesHomogeneousAngle, "pair_lines_homogeneous_angle"),
    (M04PairLinesGeneralParam, "pair_lines_general_param"),
    (M04CircleGeneralRadius, "circle_general_radius"),
    (M04CircleAxesInterceptSum, "circle_axes_intercept_sum"),
    (M04CircleTouchAxisIntercept, "circle_touch_axis_intercept"),
    (M04CircleDiameterQuadratic, "circle_diameter_quadratic"),
    (M04CircleConcyclicParam, "circle_concyclic_param"),
    (M04CircleSecantProductPower, "circle_secant_product_power"),
    (M04CircleConcentricTangentLen, "circle_concentric_tangent_len"),
    (M04CircleLineChordLength, "circle_line_chord_length"),
    (M04CircleChordMidpointIntercept, "circle_chord_midpoint_intercept"),
    (M04CircleSubtendedChordMidpointRadius, "circle_subtended_chord_midpoint_radius"),
    (M04CircleChordOfContactArea, "circle_chord_of_contact_area"),
    (M04CircleDirectorTangentLocus, "circle_director_tangent_locus"),
    (M04CircleOrthogonalParam, "circle_orthogonal_param"),
    (M04CircleCommonTangentsCount, "circle_common_tangents_count"),
    (M04CircleCommonChordLength, "circle_common_chord_length"),
    (M04CircleDiameterAsChord, "circle_diameter_as_chord"),
    (M04CircleMirrorImageLine, "circle_mirror_image_line"),
    (M04CirclePointMinDistance, "circle_point_min_distance"),
    (M04CirclePoleOfLine, "circle_pole_of_line"),
    (M04LocusSectionPointCircle, "locus_section_point_circle"),
    (M04ParabolaShiftedFocusSum, "parabola_shifted_focus_sum"),
    (M04ParabolaObliqueLatusRectum, "parabola_oblique_latus_rectum"),
    (M04ParabolaFocalChordSegment, "parabola_focal_chord_segment"),
    (M04ParabolaLineChordLength, "parabola_line_chord_length"),
    (M04ParabolaFocalTriangleArea, "parabola_focal_triangle_area"),
    (M04ParabolaVertexRightAngleChord, "parabola_vertex_right_angle_chord"),
    (M04ParabolaSlopeTangentContact, "parabola_slope_tangent_contact"),
    (M04ParabolaCommonTangentIntercept, "parabola_common_tangent_intercept"),
    (M04ParabolaTwoTangentsAngleTan, "parabola_two_tangents_angle_tan"),
    (M04ParabolaNormalReintersect, "parabola_normal_reintersect"),
    (M04ParabolaShortestDistLine, "parabola_shortest_dist_line"),
    (M04EllipseEccentricityMajorY, "ellipse_eccentricity_major_y"),
    (M04EllipseLatusFociParams, "ellipse_latus_foci_params"),
    (M04EllipseFocalRadiiProduct, "ellipse_focal_radii_product"),
    (M04EllipseMinorEndFociCos, "ellipse_minor_end_foci_cos"),
    (M04EllipseSlopeTangentC, "ellipse_slope_tangent_c"),
    (M04EllipseLatusTangentsArea, "ellipse_latus_tangents_area"),
    (M04EllipseNormalIntercept, "ellipse_normal_intercept"),
    (M04EllipseChordMidpointIntercept, "ellipse_chord_midpoint_intercept"),
    (M04EllipseDirectorCircleRadius, "ellipse_director_circle_radius"),
    (M04EllipseChordRightAngleOrigin, "ellipse_chord_right_angle_origin"),
    (M04EllipsePerpCentralRadii, "ellipse_perp_central_radii"),
    (M04LocusSlidingRodLatus, "locus_sliding_rod_latus"),
    (M04HyperbolaFocalDiffEccentricity, "hyperbola_focal_diff_eccentricity"),
    (M04HyperbolaParametricFocusX, "hyperbola_parametric_focus_x"),
    (M04HyperbolaConfocalEllipseLatus, "hyperbola_confocal_ellipse_latus"),
    (M04HyperbolaConjugateEccentricity, "hyperbola_conjugate_eccentricity"),
    (M04HyperbolaSlopeTangentC, "hyperbola_slope_tangent_c"),
    (M04HyperbolaAsymptotesAngleTan, "hyperbola_asymptotes_angle_tan"),
    (M04HyperbolaNormalIntercept, "hyperbola_normal_intercept"),
    (M04RectHyperbolaChordMidpointArea, "rect_hyperbola_chord_midpoint_area"),
    (M04RectHyperbolaNormalReintersect, "rect_hyperbola_normal_reintersect"),
    (M04ConicGeneralCentreSum, "conic_general_centre_sum"),
    # M05 · Vector Algebra
    (M05DotProduct, "vector_dot"),
    (M05CrossMagnitude, "vector_cross_mag"),
    (M05VectorMagnitude, "vector_magnitude"),
    (M05ScalarProjection, "vector_projection"),
    # M06 · Differential Calculus
    (M06DerivativeValue, "derivative_value"),
    (M06SecondDerivative, "second_derivative"),
    (M06TangentSlope, "tangent_slope"),
    (M06LimitValue, "limit_value"),
    # M07 · Application of Derivative
    (M07MaxValue, "max_value"),
    (M07RateOfChange, "rate_of_change"),
    (M07MinimizerX, "minimizer_x"),
    (M07NormalSlope, "normal_slope"),
    # M09 · Integral Calculus
    (M09DefiniteLinear, "integral_linear"),
    (M09DefiniteConstant, "integral_constant"),
    (M09DefiniteQuadratic, "integral_quadratic"),
    (M09DefiniteBetween, "integral_between"),
    # M10 · Ordinary Differential Equations
    (M10ConstantSlope, "ode_constant_slope"),
    (M10LinearForcing, "ode_linear_forcing"),
    (M10CubicForcing, "ode_cubic_forcing"),
    (M10DecayPoly, "ode_decay_poly"),
    # M11 · Probability
    (M11Complement, "prob_complement"),
    (M11Combination, "prob_combination"),
    (M11IndependentAnd, "prob_and"),
    (M11InclusionExclusion, "prob_or"),
    # P01 · Units, Dimensions & Measurement
    (P01KmToM, "unit_km_to_m"),
    (P01GToKg, "unit_g_to_kg"),
    (P01SpeedMs, "unit_speed_ms"),
    (P01Density, "unit_density"),
    # P02 · Kinematics
    (P02FinalVelocity, "kinematics_final_velocity"),
    (P02Displacement, "kinematics_displacement"),
    (P02Acceleration, "kinematics_acceleration"),
    (P02AverageVelocity, "kinematics_avg_velocity"),
    # P03 · Laws of Motion
    (P03NetForce, "lnm_net_force"),
    (P03Acceleration, "lnm_acceleration"),
    (P03Weight, "lnm_weight"),
    (P03Friction, "lnm_friction"),
    # P04 · Work, Power & Energy
    (P04Work, "wpe_work"),
    (P04KineticEnergy, "wpe_kinetic"),
    (P04Power, "wpe_power"),
    (P04PotentialEnergy, "wpe_potential"),
    # P05 · Gravitation
    (P05GravForce, "grav_force"),
    (P05GravAccel, "grav_accel"),
    (P05EscapeSpeed, "grav_escape"),
    (P05OrbitalPeriod, "grav_period"),
    # P06 · Elasticity
    (P06HookeForce, "elas_hooke_force"),
    (P06YoungModulus, "elas_young"),
    (P06Stress, "elas_stress"),
    (P06Strain, "elas_strain"),
    # P07 · Surface Tension
    (P07BubblePressure, "sft_bubble_pressure"),
    (P07DropletPressure, "sft_droplet_pressure"),
    (P07CapillaryRise, "sft_capillary_rise"),
    (P07SurfaceEnergy, "sft_surface_energy"),
    # P08 · Fluid Mechanics
    (P08Upthrust, "flu_upthrust"),
    (P08Pressure, "flu_pressure"),
    (P08Hydraulic, "flu_hydraulic"),
    (P08BernoulliSpeed, "flu_bernoulli_speed"),
    # P11 · Thermodynamics
    (P11Heat, "thermo_heat"),
    (P11InternalEnergy, "thermo_internal"),
    (P11WorkIsothermal, "thermo_work_isobaric"),
    (P11MayerRelation, "thermo_mayer"),
    # P13 · Refraction of Light
    (P13SnellIndex, "refr_snell_index"),
    (P13RefractiveSpeed, "refr_speed"),
    (P13CriticalAngle, "refr_critical"),
    (P13RefractiveIndex, "refr_index_speed"),
    # P14 · Lens
    (P14ImageDistance, "lens_image_distance"),
    (P14LensPower, "lens_power"),
    (P14LensMaker, "lens_maker"),
    (P14Magnification, "lens_magnification"),
    # P15 · Photoelectricity
    (P15PhotonEnergy, "photo_photon_energy"),
    (P15KineticEnergy, "photo_kinetic"),
    (P15StoppingPotential, "photo_stopping"),
    (P15ThresholdFrequency, "photo_threshold"),
    # C01 · Atomic Structure
    (C01DeBroglie, "atom_debroglie"),
    (C01BohrRadius, "atom_bohr_radius"),
    (C01OrbitalEnergy, "atom_orbital_energy"),
    (C01ShellElectrons, "atom_shell_electrons"),
    # C02 · Chemical Bonding
    (C02BondOrder, "bond_bond_order"),
    (C02FormalCharge, "bond_formal_charge"),
    (C02BondElectrons, "bond_electrons"),
    (C02OctetElectrons, "bond_octet"),
    # C03 · Acids, Bases & Salts
    (C03Molarity, "acid_molarity"),
    (C03Normality, "acid_normality"),
    (C03MolesFromMass, "acid_moles_mass"),
    (C03PhValue, "acid_ph"),
    # C04 · Oxidation, Reduction & Electrochemistry
    (C04OxidationNumber, "redox_oxnum"),
    (C04FaradaysLaw, "redox_faraday"),
    (C04EquivalentWeight, "redox_eqweight"),
    (C04ChargePassed, "redox_charge"),
    # C05 · Chemical Equilibrium
    (C05EquilibriumConstant, "equil_kc"),
    (C05DegreeDissociation, "equil_alpha"),
    (C05ReactionQuotient, "equil_quotient"),
    (C05KpKcRelation, "equil_kp_kc"),
    # C08 · Organic Chemistry
    (C08DegreeUnsaturation, "org_dou"),
    (C08AlkaneHydrogens, "org_alkane_h"),
    (C08CombustionCO2, "org_combustion_co2"),
    (C08MolecularMass, "org_molar_mass"),
    # E01 · Electrical Components & Measuring Instruments
    (E01OhmsLaw, "elec_ohms_law"),
    (E01SeriesResistance, "elec_series_r"),
    (E01ParallelResistance, "elec_parallel_r"),
    (E01WheatstoneBalance, "elec_wheatstone"),
    # E02 · Transformers
    (E02TransformationRatio, "xfmr_ratio"),
    (E02SecondaryVoltage, "xfmr_v2"),
    (E02TurnsFromCurrent, "xfmr_current_ratio"),
    (E02CopperLoss, "xfmr_copper_loss"),
    # E03 · Electrical Machines
    (E03SyncSpeed, "mach_sync_speed"),
    (E03BackEMF, "mach_back_emf"),
    (E03Torque, "mach_torque"),
    (E03ArmatureCurrent, "mach_armature_current"),
    # E04 · DC Sources & Circuits
    (E04RCTimeConstant, "dc_rc_tau"),
    (E04RLTimeConstant, "dc_rl_tau"),
    (E04TheveninResistance, "dc_thevenin_r"),
    (E04CurrentDivider, "dc_current_divider"),
    # E05 · AC Sources & Circuits
    (E05RmsValue, "ac_rms"),
    (E05InductiveReactance, "ac_xl"),
    (E05CapacitiveReactance, "ac_xc"),
    (E05RLImpedance, "ac_rl_impedance"),
    # E06 · Basic Semiconductor Devices
    (E06CollectorCurrent, "semi_ic_beta"),
    (E06AlphaBeta, "semi_alpha_beta"),
    (E06EmitterCurrent, "semi_ie_ib"),
    (E06BiasCurrent, "semi_bias_current"),
    # E08 · Digital Electronics
    (E08DeMorgan, "dig_demorgan"),
    (E08AndGate, "dig_and_gate"),
    (E08OrGate, "dig_or_gate"),
    (E08TruthTableRows, "dig_truth_rows"),
    (E08Minterms, "dig_minterms"),
    # C06 · Metallurgy
    (C06Ellingham, "ellingham_stability"),
    (C06Calcination, "calcination_cao"),
    (C06BlisterCopper, "blister_copper"),
    (C06Cyanidation, "cyanidation"),
    # P09 · Thermal Expansion
    (P09Linear, "linear_expansion"),
    (P09Area, "area_expansion"),
    (P09Volume, "volume_expansion"),
    (P09PendulumError, "pendulum_error"),
    # P10 · Transmission of Heat
    (P10StefanBoltzmann, "stefan_boltzmann"),
    (P10NewtonCooling, "newton_cooling"),
    (P10ConductionRate, "conduction_rate"),
    (P10CompoundBar, "compound_bar"),
]
