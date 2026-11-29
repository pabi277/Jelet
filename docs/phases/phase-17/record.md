# Phase 17 RECORD — Automated QA Harness for Generated Questions

> **Previous:** Phase 16 (∞ card, APPROVED) · **Next:** Phase 18 (calibration report).

## Goal
A repeatable harness that proves every Phase 15 item is safe to ship at scale —
built on the Phase 15/15C `verify_bank.py` invariant gate, extended with the
render, figure, de-dupe/variety, and strengthened schema checks the Phase 17
plan specifies.

## What was built

### 1. Extended `scripts/generators/verify_bank.py` (Phase 17 QA harness)
The Phase 15 verifier already performed independent SymPy answer re-derivation
and structural invariants. Phase 17 completes it into the full harness:

- **Solvable & unique (strengthened):** Cat-I requires exactly one correct
  letter; Cat-II requires 1..4 and **every option is now individually judged** —
  an option that cannot be evaluated fails loudly instead of being silently
  skipped (`_verify_answer` Cat-II path). Cat-I option values must be distinct
  finite reals **after `sp.simplify`**, and the re-derivation collects **all**
  matching options — a second algebraically-equal option is a uniqueness
  violation, not silently accepted (`_verify_answer` Cat-I path).
- **SymPy consistency (retained):** every answer re-derived from `stemLatex`
  (keyed by the template name in `key.sourceRef`), independent of
  `units/*.py` / `build_unit`.
- **Render safety (new Python-side checks):** figure references (`stemFigure`,
  `options[].figure`) must resolve to real, well-formed SVGs under
  `_data/figures/` (valid XML, `viewBox`, `alt`, no raw hex); bank figures
  **must not reference the official paper figure dirs** (2022–2025); **no
  orphan SVGs** on disk (every SVG referenced by a paper or a bank); **no raw
  `<img>` tags or `examgoal` links** in any stem/option/`conceptSummary` text.
  Full KaTeX parse is the companion Node gate `render_check.mjs`.
- **De-dupe & variety (new):** within a unit bank, no two questions share an
  identical **`(stemLatex, options)` pair after whitespace normalization and
  option sorting** (`_norm_key` — option order does not affect the key); the
  emitted **difficulty spread must match the difficulties the unit's generators
  declare** (`_check_variety`, loaded from the registry) — undeclared levels
  fail, every declared level must actually appear, and a bank must offer a
  **multi-level mix (≥ 2 distinct difficulties)**; single-level banks are
  rejected.
- **Schema lint (strengthened):** **exact key sets** on the set doc, every
  question, option, key, solution, step, and `verification` object (rejecting
  extra/missing fields); `qNumber` sequence 1..N in order; option ids exactly
  `A,B,C,D`; `subjectId`/`unitId` consistency with the set; `difficulty` enum
  (`easy`/`medium`/`hard`); `category` enum (`1`/`2`); `tags` non-empty list;
  `keyTier` / `sourceType` / twelfths (Cat-I 12/-3, Cat-II 24/0) unchanged.
- **Cross-bank checks (new):** **global question-id uniqueness** across all
  banks; **42-unit coverage** — every unlimited-unit bank on disk must be in
  the manifest and vice versa. `main()` scopes to `unlimited-unit` banks only.
- **Orphan-solution check (live):** solution ids present in the solutions file
  but absent from the bank are flagged (the check iterates all solution ids,
  not just those already matched to questions).

### 2. New `scripts/generators/render_check.mjs` (KaTeX render gate)
A Node gate that renders **every** LaTeX string emitted by the generators —
`stemLatex`, every `options[].latex`, solution `conceptSummary`, and every
`steps[].bodyLatex` — through the **vendored offline KaTeX bundle**
(`assets/vendor/katex/katex.mjs`) with `throwOnError: true`, exactly as the
browser parses it. Math segments are extracted with the same `$...$`/`$$...$$`
tokenizer the app uses (`assets/js/core/math.js`), including escaped `\$`
masking and `displayMode` (`$$...$$` → display, `$...$` → inline). Stray
unescaped `$` outside a matched token is flagged. Exits 0 on a full pass, 1 on
any failure, with per-file counts. Supports `RENDER_CHECK_SET_DIR` /
`RENDER_CHECK_SOL_DIR` env overrides for testability.

### 3. New `tests/phase17-qa-harness.test.mjs` (40 assertions)
- Both gates exit 0 with expected per-unit/count output.
- **35 behavioral negative tests**: the harness actually catches mutated banks
  (wrong Cat-I key, duplicate stem, unbalanced `$`, missing/extra fields,
  undeclared difficulty, bad qNumber, wrong option id, normalized duplicate
  pair, option-reordered duplicate pair, raw `<img>`, examgoal link,
  **solution conceptSummary examgoal link**, **solution step `<img>`**,
  **case-sensitive `<IMG>`/`ExamGoal`**, wrong twelfths, missing solution,
  orphan solution id, wrong keyTier, bad category value, **boolean `category`**,
  **invalid `key.status`**, **empty `steps`**, **out-of-sequence `stepNumber`**,
  **empty `stemLatex`/`conceptSummary`/step title/`verification.note`**,
  verification missing key, figure src outside `_data/figures/`, figure src in
  official paper dir, **figure src path traversal `..`**, **figure src official
  year 2026**, single-level difficulty bank).
- **Orphan-SVG test**: stray SVGs at depth 0 and depth ≥ 2 are caught by the
  `os.walk`-based orphan check (both `verify_bank.py` and `verify_corpus.py`).
- **`render_check.mjs` run directly** against a broken bank (unbalanced `$`) —
  exits 1 with a failure; the same direct-run path exits 0 on a clean bank.
  (The earlier `node -e` KaTeX-throw test is replaced by the real gate binary.)
- **42-unit completeness** and **global ID uniqueness vs official PYQs** are
  enforced by `--all` and tested.
- **Global duplicate question id** across two banks — caught by `--all`.
- Gracefully skips the Python assertions when no sympy-capable interpreter is
  available (the Node render gate always runs).

### 4. Gate-list integration
`DEPLOY.md` CI gate block runs `node scripts/generators/render_check.mjs`
and `python3 scripts/generators/verify_bank.py --all` alongside
`verify_corpus.py` / `verify_solutions_sympy.py`, and the Phase 17 test is
added to the test list. `docs/phases/README.md` and `AGENTS.md` §5.4 gate
lists are updated to include the two Phase 17 harness gates.

## Acceptance (verified)
- [x] `python3 scripts/generators/verify_bank.py --all` exits 0 with per-unit
      pass counts — **42 files, 1684 questions, 0 failures**.
- [x] `node scripts/generators/render_check.mjs` exits 0 — **42 files, 1684
      questions, 0 failures** (all stems/options/solutions parse through KaTeX).
- [x] Integrated into the pre-phase-close gate list (`DEPLOY.md`,
      `docs/phases/README.md`, `AGENTS.md` §5.4) alongside
      `verify_corpus.py` and `verify_solutions_sympy.py`.

## Gates run (all PASS)
- `node --test tests/*.test.mjs` — ✅ **269 pass**, 0 fail (incl. 40 new
  `phase17-qa-harness.test.mjs`).
- `python3 scripts/generators/verify_bank.py --all` — ✅ 42 files, 1684 Qs,
  0 failures, per-unit counts, 42/42 unit coverage.
- `node scripts/generators/render_check.mjs` — ✅ 42 files, 1684 Qs, 0
  render failures.
- `python3 scripts/verify_corpus.py` — ✅ 400 official PYQs, 109 figures,
  42 units, solutions complete.
- `python3 scripts/verify_solutions_sympy.py` — ✅ 400/400 SymPy-verified.
- `node scripts/check_tokens_and_links.mjs` — ✅ 0 raw hex, 0 broken links.
- `node scripts/bump_version.mjs --check` — ✅ build + SW version in sync.

## Negative-test evidence (harness catches what it claims)
35/35 mutated-bank tests caught by `verify_file`, plus:
- `render_check.mjs` run directly on a broken bank → exits 1, reports failure;
  clean bank → exits 0.
- global duplicate question id across two banks → caught by `--all`.
- orphan solution id → caught.
- figure `src` outside `_data/figures/` / in an official paper dir → caught.
- single-level difficulty bank → caught.
- option-reordered duplicate pair → caught (order-insensitive `_norm_key`).

## Audit corrections (Phase 17 harness — 2nd review, CHANGES REQUIRED → resolved)
An adversarial re-review found 2 MAJOR + 2 MINOR remaining gaps. All resolved:

1. **Forbidden-link/figure.src/orphan (MAJOR):** `_check_figures` now receives
   `solutions` and scans `solutions[qid].conceptSummary` + `steps[].bodyLatex`
   (was reading a non-existent `question.conceptSummary`); `<img`/`examgoal`
   matching is case-insensitive (`text.lower()`); `figure.src` is canonicalized
   with `os.path.normpath` before containment/official-dir checks (traversal
   `..` rejected, `2026` added to the official year set); orphan-SVG check
   uses `os.walk` (depth 0 and ≥ 2) in both `verify_bank.py` and
   `verify_corpus.py`.
2. **Schema lint (MAJOR):** `category` uses `type() is int` (rejects JSON
   `true`); `key.status == "active"` enforced; `steps` must be a non-empty
   list; `stepNumber` must be sequential `1..len(steps)`; all text/LaTeX/
   verification metadata fields must be non-empty stripped strings.
3. **Scope/coverage/uniqueness (MINOR):** `CODE_ROOT` derived from `__file__`
   so `REGISTRY` imports cleanly under `JELET_VERIFY_ROOT`; `--all` enforces
   42-unit completeness against the registry; `global_ids` is seeded with all
   official PYQ + non-unlimited practice-set ids.
4. **Version bump (MINOR):** `bump_version.mjs --bump` run for the regenerated
   `unlimited-M06.json` so the PWA cache refreshes.

## First audit corrections (Phase 17 harness, CHANGES REQUIRED → resolved)
An adversarial audit found 5 MAJOR + 2 MINOR harness-correctness gaps. All
resolved in this commit:
1. **Delimiter/displayMode:** `render_check.mjs` tokenizer now mirrors
   `math.js` exactly (escaped `\$` masking, `displayMode`, stray-`$`
   detection); `verify_bank.py` `_check_dollar_pairing` validates matched
   `$...$`/`$$...$$` pairing (replacing the naive count-parity check).
2. **Option uniqueness:** Cat-I re-derivation uses `sp.simplify` and collects
   **all** matching options; a second algebraically-equal option is a
   uniqueness violation.
3. **Figure/hex/link/orphan:** hex regex `\\b` → `\b` (word boundary); bank
   figures rejected from official paper dirs; `conceptSummary` link scan is
   live (was a dead `None` tuple); `verify_corpus.py` orphan check now counts
   practice-set figure references.
4. **Schema lint:** `category` enum (`1`/`2`); `verification` exact key set;
   orphan-solution check iterates all solution ids (was dead).
5. **Scope/coverage/uniqueness:** `main()` scoped to unlimited-unit banks;
   42-unit coverage (manifest ↔ files); global question-id uniqueness.
6. **`_norm_key`/variety:** option keys sorted (order-insensitive);
   multi-level difficulty mix required (M06 generators diversified to
   easy/medium/hard and its bank regenerated).
7. **Tests/docs:** `render_check.mjs` tested directly (not `node -e`);
   figure/link/orphan/global-dup negative tests added; `record.md`,
   `docs/phases/README.md`, and `AGENTS.md` §5.4 gate lists corrected.

## Artifacts
- `scripts/generators/verify_bank.py` — Phase 17 QA harness (extended).
- `scripts/generators/render_check.mjs` — KaTeX render gate (new).
- `tests/phase17-qa-harness.test.mjs` — gate + behavioral negative tests (new).
- `scripts/generators/units/M06.py` — M06 generator difficulty diversification.
- `_data/practice-sets/unlimited-M06.json` +
  `_data/solutions/practice-unlimited-M06.solutions.json` — regenerated M06
  bank (easy 10 / medium 20 / hard 10).
- `scripts/verify_corpus.py` — orphan check aligned with bank figure ownership
  and switched to recursive `os.walk`.
- `version.json` / `sw.js` / `assets/js/core/update-manager.js` — version bump
  for the regenerated M06 bank.
- `DEPLOY.md`, `docs/phases/README.md`, `AGENTS.md` — gate-list integration.

## Handoff to Phase 18
The harness is green and negative-tested. Phase 18 can compute the
calibration report from the actual emitted banks (script-computed, not
hand-typed), using the per-unit counts and difficulty/category distributions
this harness now validates.
