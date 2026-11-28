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
