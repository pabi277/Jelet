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
)
from .units.M02 import (
    M02Det3x3, M02CofactorMinor, M02CramersX, M02DetScale,
)
from .units.M03 import (
    M03Modulus, M03MultiplyReal, M03DivideReal, M03SquareReal,
)
from .units.M04 import (
    M04Distance, M04Slope, M04YIntercept, M04LineAtX,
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
    # M02 · Determinants
    (M02Det3x3, "det_3x3"),
    (M02CofactorMinor, "cofactor_minor"),
    (M02CramersX, "cramers_x"),
    (M02DetScale, "det_scale"),
    # M03 · Complex Numbers
    (M03Modulus, "complex_modulus"),
    (M03MultiplyReal, "complex_multiply_real"),
    (M03DivideReal, "complex_divide_real"),
    (M03SquareReal, "complex_square_real"),
    # M04 · Co-ordinate Geometry
    (M04Distance, "coord_distance"),
    (M04Slope, "coord_slope"),
    (M04YIntercept, "coord_y_intercept"),
    (M04LineAtX, "coord_line_at_x"),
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
