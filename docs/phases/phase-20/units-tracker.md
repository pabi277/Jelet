# Phase 20 — Units Tracker

> **Owner amendment (2026-12-06) — EXACTLY FOUR:** every question type/template,
> **existing and new**, must emit **exactly 4 questions** when its unit is processed
> or normalized in Phase 20. This supersedes the older 3–4/new-only count rule and
> the freeze on legacy template counts. Normalize one unit at a time; do not bulk
> regenerate unrelated units. Retain the first four seeded draws of each legacy
> type, preserve retained question IDs, stems, options, keys and solutions, and never
> reuse removed IDs. Only `qNumber` and bank/manifest count metadata may change.
> Retain append-only registry/seed order. Pool exhaustion below four is a failure,
> not an exception. M02 is normalized here; M01 and other units are unchanged and
> need separate normalization work. Historical evidence remains historical; changed
> banks require fresh gates and reviewer approval before DONE.


> **Live progress for the one-unit-at-a-time template expansion.**
> A unit is **DONE** only when the full workflow in `unit-workflow.md` passes and the unit
> is committed. Update this file at the end of each unit (Step 9, after the Step 8 reviewer
> gate approves). Do not mark DONE on a
> unit whose gates are not green.
>
> **Locked Phase 20 rule:** every template in a processed unit contributes **exactly 4 questions**.
> Templates are sourced from the **tier model**: tier 1 PYQ-backed (JELET + WBJEE + JEE
> corpora), tier 2 canonical gap-fill, tier 3 excluded. Target per unit: all tier 1 + tier 2
> types (~15 PYQ types + ~4–5 canonical types ≈ 19–20 templates → 76–80 questions).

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
- Historical baseline targets were `DEFAULT_PER_TEMPLATE = 10` (E07 = 8).
  The owner amendment above replaces that count policy unit by unit.
- **All templates in a processed unit** get exactly 4 questions each.
- Table rows follow `bank_builder.UNITS_ORDER`; units may be *executed* in any order
  (`unit-workflow.md` pre-flight step 2). M01 was executed first.

## Progress table

| Unit | Subject | Title | Baseline tpl | PYQ types (T1) | Gap types (T2) | New tpls | Total tpls | Bank Qs | Status | Commit |
|:-----|:--------|:------|:------------:|:--------------:|:--------------:|:--------:|:----------:|:-------:|:-------|:-------|
| E07 | FEEE | Analog Circuits (OP-AMP) | 5 | 3 | 19 | 22 | 27 | 108 | DONE (exact-four) | 22 new templates (`3` Tier-1 + `19` Tier-2) on `arena/66b577ec-jelet` (base `541f7e1`, unit `411ceb8`); first FEEE unit normalized — legacy blocks are 8-wide so ID offsets pinned 0/8/16/24/32 (new items from q041), first-four draws byte-identical (SHA-256/seed-pinned in `test_e07_exactfour.py`); independent Step 8 **APPROVE** (2026-12-20; judge-regime guards M1/M2, doubled-LaTeX M6 and positive-option filters M4 fixed at Step 9, M3/M5 accepted and recorded) — closed **DONE** at Step 9 |
| P12 | PHYS | Reflection of Light | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| C07 | CHEM | Water | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| M08 | MATH | Partial Differentiation | 4 | 12 | 6 | 18 | 22 | 88 | DONE | Exact-four expansion from base `c65b3ef` (2026-12-08); independent Step 8 Round-3 review returned **APPROVE** on 2026-12-08 (Round-2 blocker remediated in `071e474`) — closed **DONE** |
| C06 | CHEM | Metallurgy | 4 | — | — | — | 4 | 40 | NOT STARTED | — |
| P09 | PHYS | Thermal Expansion of Solids | 4 | 12 | 12 | 24 | 28 | 112 | DONE (exact-four) | Exact-four build at `afa7d5c` (28 templates ×4, legacy first-four byte-identical); Step-8 **CHANGES REQUIRED** (2 MAJOR + 9 MINOR) at `2f4bf1b` remediated `f4db5c8`; delta re-review 1 MAJOR (two-step cooling sign) + 3 MINOR at `7088e19` remediated `7d09490`; second delta re-review **APPROVE** at `559403a` (2026-12-20) — closed DONE (two cosmetic variety MINORs accepted/deferred, see record) |
| P10 | PHYS | Transmission of Heat | 4 | 10 | 14 | 24 | 28 | 112 | DONE (exact-four) | Exact-four build at `51fb97a` (28 templates ×4, legacy first-four byte-identical); Step-8 **CHANGES REQUIRED** (3 MAJOR + 4 MINOR + 1 info) at `dca745e` remediated `56a77de`; delta re-review 1 MAJOR (degenerate options) + 3 MINOR at `628bebc` remediated `62d1683`; second delta re-review **APPROVE** at `3a366de` (2027-01-01) — closed DONE (one informational variety note deferred, see record) |
| M01 | MATH | Matrices up to Order 3 | 4 | 25 | 8 | 33 | 37 | 148 | DONE (exact-four) | Combined single-reply independent review APPROVE (2026-12-06); supersedes prior DONE at `059d1dd` |
| M02 | MATH | Determinants up to Order 3 | 4 | 32 | 5 | 37 | 41 | 164 | DONE (exact-four) | Exact-four normalization at `b620f0d` (merged `639ce9a`); prior independent `APPROVE` at `b249b2c` + C9/C10 `PASS` at `c8ee12a`; closed DONE per explicit owner sign-off (2026-12-06) |
| M03 | MATH | Complex Numbers | 4 | 33 | 5 | 38 | 42 | 168 | DONE (exact-four) | Combined single-reply independent review APPROVE (2026-12-06); owner no-cap directive: 2 waves, 38 new templates (33 tier-1, 5 tier-2) |
| M04 | MATH | Co-ordinate Geometry (2D) | 4 | 37 | 5 | 42 | 46 | 184 | DONE (exact-four) | Pruned JELET-focused bank at `b13e8d7` (`86→46` tpls, `344→184` Qs from `7982ecf`; surviving IDs/seeds pinned); independent Step 8 `APPROVE` (2026-12-06) |
| M05 | MATH | Vector Algebra | 4 | 23 | 1 | 24 | 28 | 112 | DONE (exact-four) | JELET-focused exact-four normalization + 24 new 3D templates at `2592322` (`23` Tier-1 + `1` Tier-2); independent Step 8 `APPROVE` (2026-12-06) |
| M06 | MATH | Differential Calculus | 4 | 38 | 14 | 52 | 56 | 224 | DONE (exact-four) | JELET-focused exact-four normalization + 52 new templates at `d86201e` (`293ae71..d86201e`; `38` Tier-1 + `14` Tier-2); independent Step 8 Round-2 `APPROVE` (2026-12-07) |
| M07 | MATH | Application of Derivative | 4 | 17 | 19 | 36 | 40 | 160 | DONE (exact-four) | `cbe0586` (remediating `2c644cb`); independent Step 8 Round-2 `APPROVE` with no findings (2026-12-07) |
| M09 | MATH | Integral Calculus | 4 | 24 | 11 | 35 | 39 | 156 | DONE (exact-four) | `134e73e` on `arena/7495261f-jelet` (unit `e872afe`); 35 new templates (`24` Tier-1 + `11` Tier-2); generator fixes: quotient-rule `1/m`, `f'/f` numerator, int/int Float leak. Step 8 Round-1 `CHANGES REQUIRED` (blocker: `quotient_rule_reverse` solution text taught a wrong antiderivative while its key was right) — fixed plus 4 further solution-text defects in the same sweep, 2 new regression tests (suite 11/11). Round-2 `APPROVE` (2026-12-08) |
| M10 | MATH | Ordinary Differential Equations | 4 | 28 | 3 | 31 | 35 | 140 | DONE (exact-four) | 31 new templates (`28` Tier-1 + `3` Tier-2) on `arena/b93466b8-jelet`; review fixes pushed in `a56bdde`; gates green (`verify_bank` 2,828 / `render_check` 2,828 / M10 regression 11/11 / corpus and solutions 400/400 / calibration / token-link / version); independent Step 8 review **APPROVE** (2026-12-11) |
| M11 | MATH | Probability | 4 | 48 | 3 | 51 | 55 | 220 | DONE (exact-four) | 51 new templates (`48` Tier-1 + `3` Tier-2) on `arena/ad6d271b-jelet` (`dd906bf` unit + `9ebbdc8` Round-1 remediation); gates green (`verify_bank`/`render_check` 3,008 / 0; corpus + solutions 400/400; M11 regression 10/10; calibration `--check` in sync; node suite 271/271; tokens/version green); Round-1 **CHANGES REQUIRED** (1 blocker, 2 majors, 3 minors) remediated in `9ebbdc8`; independent Step 8 Round-2 `APPROVE` (2026-12-18); non-blocking MINOR (q187 single-year draw) recorded in record.md | |
| P01 | PHYS | Units, Dimensions & Measurement | 4 | 18 | 5 | 23 | 27 | 108 | DONE (exact-four) | 23 new templates (`18` Tier-1 + `5` Tier-2) on `arena/ad6d271b-jelet` (`e84d68f` unit + `269e6d6` Round-1 remediation); gates green (`verify_bank`/`render_check` 3,076 / 0; corpus + solutions 400/400; P01 regression 10/10; calibration `--check` in sync; node suite 271/271; tokens/version green); Round-1 **CHANGES REQUIRED** (1 blocker, 2 minors, 3 nits) remediated in `269e6d6`; independent Step 8 Round-2 `APPROVE` (2026-12-18); non-blocking MINOR (tracker row status during review gap) recorded in record.md and resolved by this update |
| P02 | PHYS | Kinematics | 4 | 28 | 4 | 32 | 36 | 144 | DONE (exact-four) | 32 new templates (`28` Tier-1 + `4` Tier-2) on `arena/ad6d271b-jelet` (`25a7811` unit + `bba22e7` docs; Round-1 remediation `3cbd630` + `9068e42`); gates green (`verify_bank`/`render_check` 3,180 / 0 at unit time, 3,276 / 0 re-verified at remediation; corpus + solutions 400/400; P02 regression 10/10; calibration `--check` in sync; node suite 271/271; tokens 628/0 + version green; matrix skipped — no puppeteer, acknowledged); Round-1 **CHANGES REQUIRED** (1 blocker, 1 major, 3 minors) remediated in `3cbd630`; independent Step 8 Round-2 `APPROVE` (2026-12-18); PR #35 stands as merged on owner sign-off (`0d76b66`); owner merge sign-off RECEIVED 2026-12-18 ('Merge this branch with main push all contents'); merged to main via PR #36 |
| P03 | PHYS | Laws of Motion | 4 | 26 | 4 | 30 | 34 | 136 | DONE (exact-four) | 30 new templates (`26` Tier-1 + `4` Tier-2) on `arena/ad6d271b-jelet` (`8d346b9` unit + `ea51a47` docs + `1e90d3e`/`6efaa9f` Round-1 remediation); gates green (`verify_bank`/`render_check` 3,276 / 0; corpus + solutions 400/400; P03 regression 10/10; calibration `--check` in sync; node suite 271/271; tokens 628/0 + version green; matrix skipped — no puppeteer, acknowledged); Round-1 **CHANGES REQUIRED** (2 blockers, 4 minors, 2 nits) remediated in `1e90d3e`; independent Step 8 Round-2 `APPROVE` (2026-12-18); owner merge sign-off RECEIVED 2026-12-18 (same instruction as P02); merged to main via PR #36 |
| P04 | PHYS | Work, Power & Energy | 4 | 28 | 4 | 32 | 36 | 144 | DONE (exact-four) | 32 new templates (`28` Tier-1 + `4` Tier-2) on `arena/66b577ec-jelet` (base `49c43b0`, unit `e48c6f6`); Round-1 NEEDS DISCUSSION (branch availability, resolved) + Round-2 NEEDS DISCUSSION (reviewer-env interpreter; resolved — reviewer-confirmed full suite 271/271 in Round 3); Round-3 **CHANGES REQUIRED** (1 MAJOR `jelet-2022-q047` unaccounted + 5 MINOR) remediated in `cc3e07c` (`inverse_force_work` authored, bank 140→144, unlimited 3,380); delta re-review **APPROVE** (2026-12-20) — closed **DONE** at Step 9 |
| P05 | PHYS | Gravitation | 4 | 35 | 0 | 35 | 39 | 156 | DONE (exact-four) | 35 new templates (`35` Tier-1 + `0` Tier-2) on `arena/66b577ec-jelet` (base `49c43b0`, unit `614bdbe`); Round-1 CHANGES REQUIRED (1 MAJOR `g_percent_depth_height` stem math-mode defect + 2 MINOR) remediated in `948b566`; delta re-review **APPROVE** (2026-12-20) — closed **DONE** at Step 9; PR opened at owner request, merge awaits owner decision |
| P06 | PHYS | Elasticity | 4 | 27 | 0 | 27 | 31 | 124 | DONE (exact-four) | 27 new templates (`27` Tier-1 + `0` Tier-2) on `arena/66b577ec-jelet` (base `49c43b0`, unit `8cd3d97`); Round-1 **CHANGES REQUIRED** (1 BLOCKER `elastic_moduli_relation` wrong physics — ν=(n−2)/(2n) corrected to ν=n/2−1, physical pool n∈(2,3], q049–q052 regenerated, first-principles guard added — remediated in `404f044`; + 1 MINOR tokens file-count variance, corpora presence only); delta re-review **APPROVE** (2026-12-21) — closed **DONE** at Step 9 |
| P07 | PHYS | Surface Tension | 4 | 37 | 8 | 45 | 49 | 196 | DONE (exact-four) | 45 new templates (`37` Tier-1 + `8` Tier-2) on `arena/774f6077-jelet` (base `26a4ea1`, unit `b4b3576`); Round-1 **CHANGES REQUIRED** at `222d419` (2 MAJOR: two P08-scope templates removed, h·r = constant family added; 8 MINOR), remediated in `3b22ea6`; delta re-review **APPROVE** (2026-12-23; 4 non-blocking minors listed in `record.md`) — closed **DONE** at Step 9 |
| P08 | PHYS | Fluid Mechanics / Hydrostatics | 4 | 68 | 9 | 77 | 81 | 324 | DONE (exact-four) | 77 new templates (`68` Tier-1 + `9` Tier-2) on `arena/774f6077-jelet` (unit base `8741b8b`, unit `5f6c2a9`); Round-1 **CHANGES REQUIRED** (1 MAJOR `flu_graph_shape` double-true item + 7 MINOR), remediated in `f276ecf` on `arena/66b577ec-jelet`; delta re-review **APPROVE** (2026-12-23; 4 non-blocking minors listed in `record.md`) — closed **DONE** at Step 9 |
| P11 | PHYS | Thermodynamics | 4 | 10 | 14 | 24 | 28 | 112 | DONE (exact-four) | 24 new templates (`10` Tier-1 + `14` Tier-2) on `arena/66b577ec-jelet` (base `49bc71b`, unit `edab7ef`); Round-1 **CHANGES REQUIRED** (1 BLOCKER `tx_phase_mixing` heat law dropped condensate cooling — corrected to the 640 law, pool re-tuned, hand-derived test anchors; remediated in `4ff9c41`); delta re-review **APPROVE** (2026-12-20, mail `1a2d1dd4b7c5d6c6`; delta minor A first-law step relations fixed at Step 9, minor B/cosmetics accepted and recorded) — closed **DONE** at Step 9 |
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

- Units: **42** · Current authored totals: **868 templates / 4,020 questions**
  (`18` DONE units: `M01–M11`, `P01–P07`; `P08` gates green with Step 8
  review pending; `23` units `NOT STARTED`).
  Owner amendment (2026-12-06): every type/template — existing and new — emits
  exactly 4 questions when its unit is processed or normalized; the legacy-count
  freeze is superseded.
- **Owner 100% coverage rule (2026-12-06, AGENTS §5.7 — MUST):** no template count
  cap; every unit reaches 100% coverage of its in-scope type inventory before DONE —
  every tier-1 and tier-2 family authored, any remaining exclusion carrying a recorded
  valid reason in `record.md` (checked by review). Completeness of the inventory, not
  a number.
- **Owner review-prompt delivery rule (2026-12-06, AGENTS §5.8 — MUST):** the full
  review prompt (with the working branch name, base commit, review range and expected
  end state) is written out in the chat after the unit's gates are green, for the
  owner to paste into a fresh independent reviewer session; repo copies alone do not
  satisfy the rule.
- M02 normalization removes 24 legacy draws: 1,964 → 1,940; no types removed.
- M01 normalization (2026-12-06) removes its 24 surplus legacy draws:
  1,940 → **1,916** questions; no types removed; 37 templates × 4 = 148.
- M03 normalization + expansion (2026-12-06) removes its 24 surplus legacy
  draws and adds 16 templates × 4: 1,916 → **1,956** questions;
  20 templates × 4 = 80 (15 tier-1 PYQ-backed, 1 tier-2 canonical gap).
- M03 second wave (2026-12-06, owner no-cap directive) adds 22 templates × 4:
  1,956 → **2,044** questions; 42 templates × 4 = 168 (17 further tier-1,
  4 tier-2, plus the 4 legacy types); several earlier tier-3 exclusions were
  redesigned into Cat-I value/count questions and included.
- M04 normalization + JELET-focused expansion (2026-12-06): initial no-cap
  build at `7982ecf` (`86` templates / `344` Qs, `APPROVE` recorded at
  `f825bd4`) was pruned per explicit owner directive (`trim_m04_with_jelet_pyqs`)
  to **46 templates × 4 = 184 questions** (`4` legacy + `37` Tier-1 PYQ-backed
  + `5` Tier-2 canonical syllabus gaps; `2,348 → 2,188` repo questions),
  reclassifying `40` JEE-Main / WBJEE-UG advanced geometry templates (`160` Qs)
  to Tier 3 (out of JELET `Math-D` scope) and retiring their IDs via
  `PINNED_TEMPLATE_SLOTS["M04"]` so every surviving `unlim-M04-qNNN` retains its
  exact seed, stem, options, key, and solution. Independent Step 8 review on
  `b13e8d7` returned **APPROVE** on 2026-12-06 — closed **DONE**.
- M05 normalization + JELET-focused expansion (2026-12-06, owner `jelet_focused_22_28`
  bar, `2592322`): removes its 24 surplus legacy draws and adds 24 3D templates × 4:
  2,188 → **2,260** questions; **28 templates × 4 = 112 questions** (`4` legacy
  2D + `23` Tier-1 PYQ-backed + `1` Tier-2 canonical syllabus gap). Independent
  Step 8 review on `2592322` returned **APPROVE** on 2026-12-06 — closed **DONE**.
- M06 normalization + JELET-focused expansion (2026-12-07, `d86201e` on branch
  `arena/9fcfe827-jelet` off `293ae71`): removes its 24 surplus legacy draws and
  adds 52 Differential Calculus templates × 4 (`+184` net questions:
  2,260 → **2,444** questions; **56 templates × 4 = 224 questions**, `4` legacy +
  `38` Tier-1 PYQ-backed + `14` Tier-2 canonical syllabus/workbook gaps,
  `maxTwelfths = 2,688`). Independent Step 8 Round-2 review on `d86201e` returned
  **APPROVE** on 2026-12-07 (`0` blockers, `0` majors; 6 minor notes documented
  in `record.md`) — closed **DONE** and merged to `main` on explicit owner
  authorization.
- M07 normalization + JELET-focused expansion (2026-12-07, `cbe0586` on
  `arena/1f13e7ca-jelet`, remediating `2c644cb`): removes its 24 surplus legacy
  draws and adds 36 Application-of-Derivative templates × 4 (`+120` net questions:
  2,444 → **2,564** questions; **40 templates × 4 = 160 questions**, `4` legacy +
  `17` Tier-1 PYQ-backed + `19` Tier-2 canonical syllabus/study-pack gaps,
  `maxTwelfths = 1,920`). Independent Step 8 Round-2 review returned **APPROVE**
  with no findings on 2026-12-07 — closed **DONE**.
- M08 normalization + JELET-focused expansion (2026-12-08, base `c65b3ef` on
  `arena/0aaa3a14-jelet`): removes its 24 surplus legacy draws and adds 18
  Partial-Differentiation templates × 4 (`+48` net questions: 2,564 →
  **2,612** questions; **22 templates × 4 = 88 questions**, `4` legacy + `12`
  Tier-1 PYQ-backed + `6` Tier-2 canonical study-pack gaps,
  `maxTwelfths = 1,056`). Round-1 (branch not fetched) and Round-2
  (`equality_of_partials` closed-form blocker — `y/x²` vs `y²/x²`, fixed by
  symbolic solve of the stem's partials; suite extended to 9 tests) returned
  **CHANGES REQUIRED**; remediation at `071e474` re-ran all gates green.
  Independent Step 8 Round-3 review (`c65b3ef..071e474`) returned **APPROVE**
  on 2026-12-08 (minor note: full-builder runs strip trailing newlines from
  manifest/M06/M07 in worktrees — restored post-build, data unaffected) —
  closed **DONE**.
- Units DONE: **8 / 42** under the exact-four rule:
  - **M01** (`37 templates × 4 = 148`) and **M03** (`42 templates × 4 = 168`):
    combined single-reply independent review (`639ce9a..9bf37ea`) returned
    **APPROVE** on 2026-12-06 (findings 1–4 MINOR, author actions in `record.md`).
  - **M02** (`41 templates × 4 = 164`): exact-four normalization at `b620f0d`
    (merged `639ce9a`, prior per-unit `APPROVE` at `b249b2c` and branch C9/C10
    `PASS` at `c8ee12a`), closed **DONE** on 2026-12-06 per explicit owner
    sign-off (`"Mark m02 done and start m04"`, recorded verbatim in `record.md`).
  - **M04** (`46 templates × 4 = 184`, `b13e8d7`) and **M05** (`28 templates × 4
    = 112`, `2592322`): combined independent Step 8 review returned **APPROVE**
    on 2026-12-06 (`0` blockers, `0` majors; minor notes documented in
    `record.md`).
  - **M06** (`56 templates × 4 = 224`, `d86201e`): independent Step 8 Round-2
    review (`293ae71..d86201e`, remediating `9fdb1fe`) returned **APPROVE** on
    2026-12-07 (`0` blockers, `0` majors; minor notes documented in
    `record.md`).
  - **M07** (`40 templates × 4 = 160`, `cbe0586`): independent Step 8 Round-2
    review (`6ae839c..cbe0586`, remediating `2c644cb`) returned **APPROVE** with
    no findings on 2026-12-07.
  - **M08** (`22 templates × 4 = 88`, `071e474`): independent Step 8 Round-3
    review (`c65b3ef..071e474`, remediating `18f00df`) returned **APPROVE** on
    2026-12-08 (Round-2 blocker fixed and re-verified; residual minor note on
    builder newline stripping documented in `record.md`).
- **Merged to `main` with explicit owner authorization (`AGENTS.md` §5.5):**
  - PR #26 (`27b4f8f`, 2026-12-06) shipped M01 + M03 DONE alongside M02's
    exact-four bank.
  - PR #27 (`293ae71`, `arena/41ff4166-jelet`, 2026-12-06, owner directive:
    *"No i want to close this branch with merge"*) shipped M02 DONE closure
    (`33cc968`) plus review-approved M04 (`46` templates / `184` Qs, `b13e8d7`)
    and M05 (`28` templates / `112` Qs, `2592322`) DONE — **`5 / 42` units DONE**,
    `344` templates / `2,260` questions.
  - Branch `arena/9fcfe827-jelet` (2026-12-07, owner directive: *"Merge and next
    new chat prompt"*) ships review-approved M06 (`56` templates / `224` Qs,
    `d86201e`) DONE — **`6 / 42` units DONE**, `396` templates / `2,444`
    questions; next NOT STARTED unit (`M07` or next in `UNITS_ORDER`) begins on
    a fresh branch.
  - PR #29 (`arena/1f13e7ca-jelet`, merged at `c65b3ef`, 2026-12-08) shipped
    review-approved M07 (`40` templates / `160` Qs, `cbe0586`) DONE —
    **`7 / 42` units DONE**, `432` templates / `2,564` questions.
  - PR #30 (`arena/0aaa3a14-jelet`, 2026-12-08, owner directive: *"Merge and
    next chat prompt"*) ships review-approved M08 (`22` templates / `88` Qs,
    `071e474`, closure `578a06d`) DONE — **`8 / 42` units DONE**, `450`
    templates / `2,612` questions; next NOT STARTED unit (`M09` or next in
    `UNITS_ORDER`) begins on a fresh branch.
  - Branch `arena/7495261f-jelet` (2026-12-08) ships review-approved M09
    (`39` templates / `156` Qs, `e872afe`, remediation `134e73e`) DONE —
    **`9 / 42` units DONE**, `485` templates / `2,728` questions; next NOT
    STARTED unit (`M10` or next in `UNITS_ORDER`) begins on a fresh branch.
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
  (Superseded 2026-12-06 by the owner exact-four normalization — M01 reopens at 148
  questions pending fresh review; see the M01 row and `record.md`.)
- **Execution rule:** pick the next NOT STARTED unit, run the survey (Step 0) and then
  `unit-workflow.md` end-to-end, commit, then mark it DONE here. One unit at a time;
  fully covered before moving on. **No unit is skipped.**
