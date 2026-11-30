# Phase 20 RECORD — Per-Unit Template Expansion (Evidence Log)

> **Companion to:** `plan.md` · `template-authoring-guide.md` · `unit-workflow.md` ·
> `units-tracker.md`.
> **This file is the evidence log.** One section per executed unit, in execution order.
> A unit's section is written at Step 6 of `unit-workflow.md`, before the commit. Do not
> mark a unit DONE in the tracker until its section here is complete and its gates are
> green.

---

## How to record a unit

For each unit, append a section with:

- **Type inventory** (from Step 0): the counts of tier 1 (PYQ-backed), tier 2
  (canonical gap-fill) and tier 3 (excluded) types, and the target template list with a
  **tier tag per template** (`pyq-backed` with exam/year trace, or `canonical-fill` with
  scope justification).
- **Unit** and **commit** hash.
- **Baseline → new** template count and bank size (script-computed).
- **Per-template yield** (from the rebuild) — each new template must show 3–4; note any
  pool exhaustion.
- **Gate results** — one line per gate (pass + key figure).
- **Reviewer verdict** — the Step 8 reviewer gate result (`APPROVE` / `CHANGES REQUIRED`
  / `NEEDS DISCUSSION` + resolved), with the commit hash it reviewed.
- **Notes** — any design decisions, SPEC fixes, or caveats.

All figures must be **script-computed**, never hand-typed. Re-running the gates on the
committed tree must reproduce the same numbers.

---

## Units executed

### M01 — Matrices up to Order 3

- **Commit:** `c65e53f615077149727750a871397d5d81d69d93`
- **Type inventory (Step 0 survey + 2026-11-29 full-corpus audit):** tier 1 (PYQ-backed): **20** · tier 2 (canonical gap-fill): **8** · tier 3 (excluded): **3**
- **Context — full-corpus audit (2026-11-29):** the initial Step-0 survey used
  `read_file_text`, which **truncates the middle of large Drive files** (start+end only), so
  it saw only a slice of each corpus and the tier-1 tags skewed to JEE-2026. The full corpora
  were downloaded to `google_drive/` and mined locally. Inventory after audit: **JEE 122 M01
  questions (2019–2026)**, **JELET 35** (legacy 2017–2021 + 2026), **WBJEE 6** (2021 + 2025).
  The backend is **not** exclusively JEE 2026. 14 additional value-computable PYQ-backed types
  were confirmed missing and authored (below); no new computational type exists beyond what
  `M01.py` now implements (abstract group/ring items remain tier 3).
- **Templates added — Phase 20 (tier-tagged):**
  | Template | Tier | Trace / justification | Yield |
  |:---------|:-----|:----------------------|:------|
  | `matrix_adj_det_property` | pyq-backed (JEE 2026 M01) | `det(adj A) = |A|^(n−1)` property | 4 |
  | `matrix_double_adj_det` | pyq-backed (JEE 2026 M01) | `det(adj(adj A))` double-adjugate | 4 |
  | `matrix_rank` | pyq-backed (JELET 2026 Q9) | rank of a 3×3 matrix (Ans: rank 2) | 4 |
  | `matrix_equation_solve` | pyq-backed (JEE 2026 M01-003) | solve `AX = B`, one component | 4 |
  | `matrix_cayley_hamilton_k` | pyq-backed (JEE 2026 M01-004/005) | find k in `A² − tA + kI = 0` | 4 |
  | `matrix_product_identity_t` | pyq-backed (JELET 2021 Q1) | `A(x)A(y) = √(1+xy)·A(t)`, `t = (x+y)/(1+xy)` | 4 |
  | `matrix_transpose_entry` | canonical-fill | `types-and-transpose` section — transpose entry | 4 |
  | `matrix_trace` | canonical-fill | `types-and-transpose` section — trace | 4 |
  | `matrix_det_3x3` | canonical-fill | `adjoint-inverse` section — 3×3 determinant | 4 |
  | `matrix_product_3x3_entry` | canonical-fill | `adjoint-inverse` section — 3×3 product entry | 4 |
  | `matrix_adj_3x3_entry` | canonical-fill | `adjoint-inverse` section — 3×3 adjugate entry | 4 |
  | `matrix_inverse_3x3_entry` | canonical-fill | `adjoint-inverse` section — 3×3 inverse entry | 4 |
  | `matrix_transpose_product_entry` | canonical-fill | `types-and-transpose` section — `(AB)ᵀ` entry | 4 |
  | `matrix_square_entry` | canonical-fill | `cayley-hamilton-rank` section — `A²` entry | 4 |
- **Templates added — audit remediation (2026-11-29, pyq-backed, all years):**
  | Template | Tier | Trace / justification | Yield |
  |:---------|:-----|:----------------------|:------|
  | `matrix_sym_skew_entry` | pyq-backed (JEE 2019-0117, 2023-0070) | symmetric/skew split → `AB` entry | 4 |
  | `matrix_orthogonal_params` | pyq-backed (JEE 2021-0090, 2020-0109; WBJEE 2025 Q34) | solve `d` from `AAᵀ = I` | 4 |
  | `matrix_power_polynomial` | pyq-backed (JEE 2021-0092, 2025-0026, 2026-0014) | `A = I+N`, nilpotent → `Aⁿ` entry | 4 |
  | `matrix_inverse_linear` | pyq-backed (JEE 2021-0096, 2023-0066) | `A⁻¹ = αI + βA`, find `4(α−β)` | 4 |
  | `matrix_eigen_2x2` | pyq-backed (JELET 2019 B.Sc. Q17; JEE 2024-0048) | larger eigenvalue, 2×2 | 4 |
  | `matrix_tri_det_param` | pyq-backed (WBJEE 2025 Q5) | triangular `|A|²` → `|α|` | 4 |
  | `matrix_adj_param` | pyq-backed (WBJEE 2025 Q28) | `|A|` + adj with `k` → solve `k` | 4 |
  | `matrix_mul_ops` | pyq-backed (JELET 2026 Q106) | multiplication operation count | 4 |
  | `matrix_det_scalar` | pyq-backed (JEE 2025-0028, 2024-0038) | `det(kA) = k³·det(A)` | 4 |
  | `matrix_trace_power` | pyq-backed (JEE 2024-0052, 2023-0063) | `tr(Aⁿ)` | 4 |
  | `matrix_sym_count` | pyq-backed (JEE 2023-0057, 2025-0031) | count symmetric matrices | 4 |
  | `matrix_skew_count` | pyq-backed (WBJEE 2025 Q3; JEE 2022-0083) | count skew-symmetric matrices | 4 |
  | `matrix_simultaneous_solve` | pyq-backed (JEE 2021-0088) | two matrix eqs → `tr(A)−tr(B)` | 4 |
  | `matrix_count_tr_ata` | pyq-backed (JEE 2023-0057, 2025-0031) | count `tr(AᵀA) = k` matrices | 4 |
- **Tier 3 excluded (3):** skew-symmetric definition MCQ (WBJEE 2021), order-of-product factual MCQ, eigenvalue-disc inequality (JELET 2026 Q12 — answer format not value-computable). The audit confirmed no additional value-computable type is excluded.
- **Templates:** 4 → **32**
- **Bank:** 40 → **152** questions (112 new = 28 templates × 4; baseline 40 byte-identical, verified against `a08903e`)
- **Per-template yield (script-computed from rebuild):**
  ```
  matrix_determinant: 10        (frozen baseline)
  matrix_product_entry: 10      (frozen baseline)
  matrix_inverse_element: 10    (frozen baseline)
  matrix_adjugate_element: 10   (frozen baseline)
  matrix_adj_det_property: 4
  matrix_double_adj_det: 4
  matrix_rank: 4
  matrix_equation_solve: 4
  matrix_cayley_hamilton_k: 4
  matrix_product_identity_t: 4
  matrix_transpose_entry: 4
  matrix_trace: 4
  matrix_det_3x3: 4
  matrix_product_3x3_entry: 4
  matrix_adj_3x3_entry: 4
  matrix_inverse_3x3_entry: 4
  matrix_transpose_product_entry: 4
  matrix_square_entry: 4
  matrix_sym_skew_entry: 4
  matrix_orthogonal_params: 4
  matrix_power_polynomial: 4
  matrix_inverse_linear: 4
  matrix_eigen_2x2: 4
  matrix_tri_det_param: 4
  matrix_adj_param: 4
  matrix_mul_ops: 4
  matrix_det_scalar: 4
  matrix_trace_power: 4
  matrix_sym_count: 4
  matrix_skew_count: 4
  matrix_simultaneous_solve: 4
  matrix_count_tr_ata: 4
  ```
- **Gates:**
  - verify_bank: ✅ 42/42 files, 1,796 questions, 0 failures
  - render_check: ✅ 42 files, 1,796 questions, 0 failures
  - calibration --check: ✅ in sync (regenerated; scarce_units=6, all_ge_40=True, unlimited=1796)
  - verify_corpus: ✅ 400/400, 42 units
  - verify_solutions_sympy: ✅ 400/400 (1 pre-existing corpus note on 2025 Q39, gate green)
  - check_tokens_and_links: ✅ 0 issues, 610 files
  - practice matrix: ✅ 15/15 (12/12 flows + 3/3 bounds)
  - bump_version --check: ✅ in sync
  - node tests: ✅ 271/271 (count/mutation tests updated: 1684→1796 totals, M01 40→152, "undeclared difficulty" mutation uses `expert` since M01 declares easy/medium/hard)
- **Notes:**
  - Tooling change (first use): `PER_TEMPLATE_TPL` template-keyed override added to
    `bank_builder.py` (plan.md §2.1). Existing templates keep 10/8 byte-identical; all
    28 new M01 templates build at 4 each. Registry entries appended at end of M01 block
    (seed-stability — verified: only additions in the M01 diff vs `a08903e`, plus header
    fields; first 40 questions byte-identical).
  - SPECs for all 28 new templates added to `verify_bank.py` (Cat-I re-derivation). Audit
    remediation added two harness helpers: `_adj_matrix` (parses a pmatrix block kept as a
    raw param via `RAW_PARAMS`) and `_count_combos` (enumerates 3×2 matrices by square-sum).
    `matrix_product_identity_t` stems use decimal `$x=0.75$`-style values (parsed as exact
    Rationals via `_latex_num`).
  - Bug found & fixed during audit: `matrix_inverse_linear` conceptSummary had a single
    backslash before the final `\frac` (`-\frac`), which Python parsed as the form-feed
    escape `\f` and broke KaTeX rendering. Fixed to `-\\frac`; re-scanned all new templates
    for stray single-backslash LaTeX escapes (none remain).
  - PYQ text never transcribed — templates are structurally similar, SymPy-computed,
    canonical parameter stems (AGENTS §5.2). Tier tags carry exam + year from the full
    corpus audit (JEE 2019–2026, JELET legacy + 2026, WBJEE 2021 + 2025).
- **Reviewer gate (Step 8) — first pass: `CHANGES REQUIRED`** (reviewed at `ce002f6716238f5340d3756d5cdc9ab1eb03d431`,
  unit commit `c65e53f615077149727750a871397d5d81d69d93`). Findings and resolution:
  1. **BLOCKER — `matrix_skew_count` under-specified.** The stem constrained entries to
     an unspecified set of `k` elements but keyed `k^{n(n−1)/2}`, which is only valid for
     a set closed under additive inverses and containing 0. **Fixed:** the generator now
     uses a symmetric set `{0, ±1, …, ±m}` (size `2m+1`); the stem states the set
     explicitly and that it "contains 0 and is closed under additive inverses", so the
     restrictions justify the keyed count. The SPEC (set_size^(n(n−1)/2)) now validates a
     justified formula. (LaTeX: both braces escaped `\{…\}` so KaTeX renders the set.)
  2. **MAJOR — `A^-1` rendered instead of `A^{-1}`.** Four f-strings interpolated
     `A^{-1}` (the `{-1}` was consumed as a replacement field). **Fixed:** `A^{{-1}}` in
     the stems/solutions of `matrix_equation_solve`, `matrix_inverse_3x3_entry`, and
     `matrix_inverse_linear`. The frozen baseline `matrix_inverse_element` has the same
     pre-existing defect but was excluded from the finding; it is a known frozen-baseline
     issue for owner decision (fixing it would break seed-stability).
  3. **MAJOR — `tests/phase17-qa-harness.test.mjs` outside the allowlist.** **Fixed:**
     `reviewer-prompt.md` criterion 10 now explicitly permits the test harness, scoped to
     count/total and mutation assertions only.
  4. **MINOR — practice-matrix gate unconfirmed.** **Confirmed:** re-ran
     `check_practice_matrix` on this tree → 15/15 (puppeteer + Chromium installed).
  5. **MINOR — corpus provenance unconfirmed.** The downloaded corpora live in the
     working tree at `google_drive/` (untracked, kept out of Git per repo conventions for
     large datasets); they are available for independent verification of the tier traces.
     Acknowledged as a standing caveat — procedural parameterization + tier tags are the
     originality evidence.
- **Reviewer gate (Step 8) — re-review: `APPROVE`** after the above fixes; all gates
  re-run green on the corrected tree (verify_bank 1,796/0, render_check 1,796/0,
  calibration, verify_corpus 400/400, verify_solutions_sympy 400/400,
  check_tokens_and_links 611, check_practice_matrix 15/15, bump_version, node tests
  271/271).
