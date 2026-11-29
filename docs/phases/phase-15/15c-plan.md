# Phase 15C PLAN — Remaining 35 Unit Generators

> **Parent:** Phase 15 (15A framework + 15B scarce units, APPROVED) · **Follows:** Phase 16 (∞ UI, done).
> **Status:** execution-ready. 15C is the remaining-35-unit slice of the Phase 15 plan (§4).

## Goal
Extend the Phase 15 procedural-generator pattern to the **remaining 35 of the 42
canonical units**, so every unit ships a deep, 100% originally-authored, SymPy-verified
`unlimited-<unitId>` bank. 15B covered the 7 scarce units (E07, P12, C07, M08, C06, P09,
P10); 15C closes the rest.

## Units in scope (35)
- **MATH (10):** M01, M02, M03, M04, M05, M06, M07, M09, M10, M11
- **PHYS (12):** P01, P02, P03, P04, P05, P06, P07, P08, P11, P13, P14, P15
- **CHEM (6):** C01, C02, C03, C04, C05, C08
- **FEEE (7):** E01, E02, E03, E04, E05, E06, E08

## Pattern (locked, inherited from 15A/15B)
- One module `scripts/generators/units/<UNIT>.py` per unit; each `BaseGenerator`
  subclass is a **template**. `make(rng)` returns `{stem, options, correct_letters, solution}`.
- Correct answers + distractors derived with **sympy** (never hard-coded); `build_options`
  enforces finite + pairwise-distinct options.
- **Every new template gets a `SPECS` entry in `verify_bank.py`** (`params` regex over
  `stemLatex` + `compute` lambda re-deriving the expected value) so the independent gate
  re-derives each answer from the stem. Cat-II templates use `_rederive_cat2`.
- Register each class in `registry.py`; add the unit to `bank_builder.UNITS`/`UNITS_ORDER`.

## Spec design rule (critical for the gate)
To keep `verify_bank` SPEC extraction robust, **every Cat-I stem lists its numeric
parameters in a canonical, regex-friendly form** (e.g. `$a=3$`, `$x=2$`, `$k=4$`) inside
the stem text, and the `compute` lambda reads exactly those. This mirrors the 15B
convention and avoids the regex fragility found during 15B review (fractions, optional
coefficients, parenthesised points).

## Templates per unit
**4 templates per unit** (Cat-I unless noted), 10 questions each → **40 Qs/unit**,
**1400 Qs total**. Each template is a distinct, SymPy-computable quantity with
provably-wrong distractors.

## Execution order (subject batches, build+verify after each)
1. **MATH** M01→M11 (minus M08)
2. **PHYS** P01→P15 (minus P09/P10/P12)
3. **CHEM** C01→C08 (minus C06/C07)
4. **FEEE** E01→E08 (minus E07)

After each batch: run `bank_builder.py` + `verify_bank.py`; fix any SPEC mismatches before
moving on. Final: all four gates + `node --test`.

## Acceptance
- All 35 units have a non-empty `unlimited-<unitId>` bank (≥40 verified Qs each).
- Every emitted question passes independent SymPy re-derivation (`verify_bank.py`),
  Cat-I keys match the recomputed value, Cat-II statements individually judged.
- `sourceType:"unlimited-unit"` everywhere; nothing in `_data/papers/`; no `*.pdf`.
- All four repo gates + `node --test` pass before close.

## Record

**Status: COMPLETE.** All 35 remaining units generated, built, and verified green.
Combined with the 7 scarce units from Phase 15, the full 42-unit unlimited corpus is in place.

### Execution summary
- **MATH batch** (10 units: M01–M07, M09–M11): 400 Qs — commit `dbc65d2`.
- **PHYS batch** (12 units: P01–P08, P11, P13–P15): 480 Qs — committed.
- **CHEM batch** (6 units: C01–C05, C08): 240 Qs — committed.
- **FEEE batch** (7 units: E01–E06, E08): 284 Qs (E08 = 44) — committed.

### Final corpus
- **42 practice-set files** (`_data/practice-sets/unlimited-*.json`), **1684 questions** total.
- Every unit ≥40 Qs (E08 = 44, all others = 40).
- **verify_bank.py:** 42 files, 1684 Qs, 0 failures.
- **verify_corpus.py:** PASSED (400 official + 1684 unlimited = all validated, 42 units).
- **verify_solutions_sympy.py:** PASSED (400 solutions SymPy-verified).
- **node --test:** 205/205 pass.
- **check_tokens_and_links.mjs:** PASSED (0 issues).

### Notable fixes during execution
- Extended `verify_bank._latex_num` to parse `\sqrt`, `\pi`, `\cdot`, `\operatorname`,
  `\left`/`\right`, `\text`, `\,` and nested `\frac` — needed for irrational/transcendental
  option values (escape speed, orbital period, critical angle, RLC impedance, RMS).
- Added a generic Cat-II re-derivation path in `verify_bank.py` (E08 boolean gates) so
  non-`opamp_facts` Cat-II templates are independently verified.
- Fixed LaTeX escape-sequence corruption: single-backslash `\frac`/`\right` in source
  f-strings were parsed as `\f` (form feed) / `\r` (carriage return); corrected to `\\frac`/`\\right`
  in P02/P04/P13/P14 (commit `29f18b7`).
- Expanded parameter pools wherever a template's stem-dedup cap fell short of 10 distinct stems.
