# Phase 20 — Units Tracker

> **Live progress for the one-unit-at-a-time template expansion.**
> A unit is **DONE** only when the full workflow in `unit-workflow.md` passes and the unit
> is committed. Update this file at the end of each unit (Step 9, after the Step 8 reviewer
> gate approves). Do not mark DONE on a
> unit whose gates are not green.
>
> **Locked Phase 20 rule:** every *new* template contributes **3–4 questions — maximum**.
> Templates are sourced from the **tier model**: tier 1 PYQ-backed (JELET + WBJEE + JEE
> corpora), tier 2 canonical gap-fill, tier 3 excluded. Target per unit: all tier 1 + tier 2
> types (~15 PYQ types + ~4–5 canonical types ≈ 19–20 templates → 57–80 questions).

## Status legend

| Status | Meaning |
|:-------|:--------|
| **NOT STARTED** | Baseline recorded; no Phase 20 work done yet. |
| **IN PROGRESS** | Survey done, templates authored/registered; gates being run. Not commit-ready. |
| **GATES GREEN — Step 8 re-review pending** | Committed; all gates green; waiting for the per-unit reviewer `APPROVE` (Step 8). Not counted as DONE. |
| **DONE** | Full workflow passed; committed; Step 8 reviewer `APPROVE` recorded; tracker updated. |
| **NO-OP** | Survey found zero new types (scope fully covered by existing templates); recorded and committed. |

## Baseline (verified at Phase 20 start)

- **42 units** · **170 templates** · **1,684 questions** (41 units × 40 + E08 × 44).
- Existing templates built at `DEFAULT_PER_TEMPLATE = 10` (E07 = 8) — **frozen** in
  Phase 20; their output stays byte-identical.
- **New templates** get 3–4 questions each via the builder's per-template override.
- Table rows follow `bank_builder.UNITS_ORDER`; units may be *executed* in any order
  (`unit-workflow.md` pre-flight step 2). M01 was executed first.

## Progress table

| Unit | Subject | Title | Baseline tpl | PYQ types (T1) | Gap types (T2) | New tpls | Total tpls | Bank Qs | Status | Commit |
|:-----|:--------|:------|:------------:|:--------------:|:--------------:|:--------:|:----------:|:-------:|:-------|:-------|
| E07 | FEEE | Analog Circuits (OP-AMP) | 5 | — | — | — | 5 | 40 | NOT STARTED | — |
| P12 | PHYS | Reflection of Light | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| C07 | CHEM | Water | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| M08 | MATH | Partial Differentiation | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| C06 | CHEM | Metallurgy | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P09 | PHYS | Thermal Expansion of Solids | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P10 | PHYS | Transmission of Heat | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| M01 | MATH | Matrices up to Order 3 | 4 | 25 | 8 | 33 | 37 | 172 | DONE | `c65e53f` + correction `18cef89` + remediation `ca9d5b5` + round 2 `059d1dd` |
| M02 | MATH | Determinants up to Order 3 | 4 | 32 | 5 | 37 | 41 | 188 | DONE | `4b474f3` + correction `b249b2c`; Step 8 APPROVE at `b249b2c`; branch C9/C10 pending |
| M03 | MATH | Complex Numbers | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| M04 | MATH | Co-ordinate Geometry (2D) | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| M05 | MATH | Vector Algebra | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| M06 | MATH | Differential Calculus | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| M07 | MATH | Application of Derivative | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| M09 | MATH | Integral Calculus | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| M10 | MATH | Ordinary Differential Equations | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| M11 | MATH | Probability | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P01 | PHYS | Units, Dimensions & Measurement | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P02 | PHYS | Kinematics | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P03 | PHYS | Laws of Motion | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P04 | PHYS | Work, Power & Energy | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P05 | PHYS | Gravitation | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P06 | PHYS | Elasticity | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P07 | PHYS | Surface Tension | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P08 | PHYS | Fluid Mechanics / Hydrostatics | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P11 | PHYS | Thermodynamics | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P13 | PHYS | Refraction of Light | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P14 | PHYS | Lens | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P15 | PHYS | Photoelectricity | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| C01 | CHEM | Atomic Structure | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| C02 | CHEM | Chemical Bonding | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| C03 | CHEM | Acids, Bases & Salts | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| C04 | CHEM | Oxidation, Reduction & Electrochemistry | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| C05 | CHEM | Chemical Equilibrium | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| C08 | CHEM | Organic Chemistry | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| E01 | FEEE | Electrical Components & Measuring Instruments | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| E02 | FEEE | Transformers | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| E03 | FEEE | Electrical Machines | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| E04 | FEEE | DC Sources & Circuits | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| E05 | FEEE | AC Sources & Circuits | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| E06 | FEEE | Basic Semiconductor Devices | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| E08 | FEEE | Digital Electronics | 5 | — | — | — | 5 | 44 | NOT STARTED | — |

## Summary

- Units: **42** · Current authored totals: **240 templates / 1,964 questions**
  (baseline 170 / 1,684; after approved M01 203 / 1,816; M02 adds 37 / 148).
- Approved/DONE expansion: **M01 and M02**. M01 has **37 templates / 172 questions**;
  M02 has **41 templates / 188 questions**, Step 8 `APPROVE` at `b249b2c`.
- Units DONE: **2 / 42** (M01 approved at `059d1dd`; M02 approved at `b249b2c`;
  both verdicts recorded in `record.md`).
- **Branch merge hold:** latest branch-wide verdict is `CHANGES REQUIRED`; full
  independent external-corpus checks **C9/C10 remain outstanding**. Per-unit DONE
  does not mean branch approval or owner merge authorization. Full-file acquisition
  sizes/checksums and a temporary-reference handoff are recorded in `record.md`.
- **M01 audit note (2026-11-29):** the initial survey was truncated by the Drive reader
  (middle of large files omitted), so tier-1 tags skewed to JEE-2026. A full-corpus audit
  (JEE 2019–2026 = 122 M01, JELET = 35, WBJEE = 6) found 14 additional value-computable
  PYQ-backed types; all were authored. M01 now covers the full computational type space.
- **M01 correction pass (2026-12-06, `18cef89`):** fixed empty matrix rows (88 Qs),
  degenerate items, and solution text; counts unchanged (32 templates, 152 Qs). The Step 8
  reviewer re-run on the correction commit is pending — see `record.md`.
- **M01 pre-merge remediation (2026-12-06):** resolved the pre-merge `CHANGES REQUIRED`
  report on `59e44ce`. Changes: 5 new PYQ-backed templates (singular parameter, rotation
  power, 3×3 unipotent power, \|k·adj(mA)\|, involutory/idempotent); canonical forms to
  stop duplicate draws; worked solutions; and the owner-approved `A^{-1}` text fix.
  M01 now has 37 templates and 172 questions. Step 8 `APPROVE` on `059d1dd` (2026-12-06), so M01 is now DONE.
- **Execution rule:** pick the next NOT STARTED unit, run the survey (Step 0) and then
  `unit-workflow.md` end-to-end, commit, then mark it DONE here. One unit at a time;
  fully covered before moving on. **No unit is skipped.**
