# Phase 15 — implementation record

## Status
**15A framework + 15B scarce-unit banks COMPLETE and verified.** 7 practice-set packs
(174 questions) generated, SymPy-verified, wired into `manifest.practiceSets[]` and
surfaced in `#/practice` via the existing "Extra Practice Question Sets" card.
15C (remaining 35 units) and 15D are Phase 16–19 scope.

## Slice 15A — framework
- `scripts/generators/` created:
  - `base.py` — `SeededRNG` (deterministic RNG), `BaseGenerator` (`make`/`generate`),
    LaTeX helpers (`latex_expr`, `tex`), `build_options` (shuffle + keyed letters),
    `assert_distinct`, `verification`.
  - `registry.py` — `REGISTRY` of `(generator_class, template_name)` for all 7 units.
  - `bank_builder.py` — `build_unit(unit_id)` emits one set JSON (schema §2.5) + one
    companion solutions file (schema §2.3); `main()` writes files and updates the
    manifest idempotently (deduped by `setId`).
  - `verify_bank.py` — independent gate: re-runs every generator from its seeded RNG
    and requires the stored questions + solutions to match a fresh SymPy re-derivation
    exactly; also validates keyTier/verification-method/steps schema.
- Decision: generators are pure functions of a seed; correct answers and distractors are
  derived with `sympy` (never hard-coded). Reproducible via `SeededRNG(seed)`.

## Slice 15B — scarce units (7 units, 15B priority: thinnest mapped pools)
Implemented generators (templates per unit):
- `E07` Analog Circuits (OP-AMP): inverting gain, non-inverting gain, virtual-ground
  output voltage, CMRR/dB, Category-II op-amp facts (5 templates → 30 Qs).
- `P12` Reflection of Light: plane-mirror image distance, inclined-mirror image count,
  spherical-mirror image distance, spherical-mirror magnification (4 → 24 Qs).
- `C07` Water: hardness as CaCO3, temporary vs permanent, chlorination dose, EDTA
  titration hardness (4 → 24 Qs).
- `M08` Partial Differentiation: Euler homogeneous, first partial at a point, implicit
  differentiation, total differential (4 → 24 Qs).
- `C06` Metallurgy: Ellingham ΔG° stability, calcination CaCO3→CaO, blister-copper
  self-reduction, cyanidation leaching (4 → 24 Qs).
- `P09` Thermal Expansion: linear, area, volume expansion, pendulum clock error (4 → 24 Qs).
- `P10` Transmission of Heat: Stefan-Boltzmann, Newton's cooling, conduction rate,
  compound-bar series conduction (4 → 24 Qs).

Each template asserts its SymPy-derived answer against the keyed option before emission.
Distractors are algebraic variants (sign/reciprocal/scale) so they are plausible but
provably wrong; `assert_distinct` guarantees four distinct options.

## Slice 15C — remaining 35 units
Pending (mechanical extension of 15B pattern). Tracked in `UNIT_STATUS` below.

## Slice 15D — manifest + gates
Manifest wired: 7 `unlimited-unit` entries in `_data/manifest.json`
(`practiceSets[]`) with `dataFile` + `solutionsFile`. `loadPracticeSet` patched
(`assets/js/core/data-loader.js`) to preserve the declared `sourceType`
(was hard-coding `"curated-practice"`, which clobbered `"unlimited-unit"`).

## UNIT_STATUS (bank question counts; ✅ verified)
| Unit | Templates | Bank Qs | Registered | Verified |
| :-- | --: | --: | :--: | :--: |
| E07 | 5 | 30 | ✅ | ✅ |
| P12 | 4 | 24 | ✅ | ✅ |
| C07 | 4 | 24 | ✅ | ✅ |
| M08 | 4 | 24 | ✅ | ✅ |
| C06 | 4 | 24 | ✅ | ✅ |
| P09 | 4 | 24 | ✅ | ✅ |
| P10 | 4 | 24 | ✅ | ✅ |
| (remaining 35) | — | — | ☐ | ☐ |

**Total Phase 15 15B bank: 174 questions.**

## Gates run
- `python3 scripts/generators/verify_bank.py` — ✅ 7 files, 174 Qs, 0 failures.
- `python3 scripts/verify_solutions_sympy.py` — ✅ PASSED: 400 solutions validated,
  400 SymPy-verified (official corpus unaffected by practice-set additions).
- `python3 scripts/verify_corpus.py` — run in Phase 16 rollout (corpus scope unchanged).
- `node scripts/check_tokens_and_links.mjs` — run in Phase 16 UI rollout.

## Artifacts
- `_data/practice-sets/unlimited-{e07,p12,c07,m08,c06,p09,p10}.json`
- `_data/solutions/practice-unlimited-<unit>.solutions.json`
- `_data/manifest.json` — `practiceSets[]` (7 entries)
- `assets/js/core/data-loader.js` — `loadPracticeSet` sourceType preservation

## Handoff to Phase 16
- Build the dedicated **"Unlimited Unit Practice (∞)"** card with Batch 10/20/30/50 and
  modes Standard / WBJEE-JEE Twist / Mixed (+ optional BYOK AI Twist), drawing from
  these `sourceType:"unlimited-unit"` packs.
- Extend the remaining 35 units (15C) following the same `BaseGenerator` pattern.
