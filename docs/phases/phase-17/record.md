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
  finite reals; Cat-II option statements must be distinct.
- **SymPy consistency (retained):** every answer re-derived from `stemLatex`
  (keyed by the template name in `key.sourceRef`), independent of
  `units/*.py` / `build_unit`.
- **Render safety (new Python-side checks):** figure references (`stemFigure`,
  `options[].figure`) must resolve to real, well-formed SVGs under
  `_data/figures/` (valid XML, `viewBox`, `alt`, no raw hex); **no orphan
  SVGs** on disk (every SVG referenced by a paper or a bank); **no raw
  `<img>` tags or `examgoal` links** in any stem/option text. Full KaTeX parse
  is the companion Node gate `render_check.mjs`.
- **De-dupe & variety (new):** within a unit bank, no two questions share an
  identical **`(stemLatex, options)` pair after whitespace normalization**
  (`_norm_key`); the emitted **difficulty spread must match the difficulties
  the unit's generators declare** (`_check_variety`, loaded from the registry) —
  undeclared levels fail, and every declared level must actually appear.
- **Schema lint (strengthened):** **exact key sets** on the set doc, every
  question, option, key, solution, and step (rejecting extra/missing fields);
  `qNumber` sequence 1..N in order; option ids exactly `A,B,C,D`;
  `subjectId`/`unitId` consistency with the set; `difficulty` enum
  (`easy`/`medium`/`hard`); `tags` non-empty list; `keyTier` / `sourceType` /
  twelfths (Cat-I 12/-3, Cat-II 24/0) unchanged.

### 2. New `scripts/generators/render_check.mjs` (KaTeX render gate)
A Node gate that renders **every** LaTeX string emitted by the generators —
`stemLatex`, every `options[].latex`, solution `conceptSummary`, and every
`steps[].bodyLatex` — through the **vendored offline KaTeX bundle**
(`assets/vendor/katex/katex.mjs`) with `throwOnError: true`, exactly as the
browser parses it. Math segments are extracted with the same `$...$`/`$$...$$`
tokenizer the app uses (`assets/js/core/math.js`), so prose is never
mis-parsed. Exits 0 on a full pass, 1 on any failure, with per-file counts.

### 3. New `tests/phase17-qa-harness.test.mjs` (17 assertions)
- Both gates exit 0 with expected per-unit/count output.
- **14 behavioral negative tests**: the harness actually catches mutated banks
  (wrong Cat-I key, duplicate stem, unbalanced `$`, missing/extra fields,
  undeclared difficulty, bad qNumber, wrong option id, normalized duplicate
  pair, raw `<img>`, examgoal link, wrong twelfths, missing solution, wrong
  keyTier).
- A negative test proving the KaTeX primitive throws on malformed math.
- Gracefully skips the Python assertions when no sympy-capable interpreter is
  available (the Node render gate always runs).

### 4. Gate-list integration
`DEPLOY.md` CI gate block now runs `node scripts/generators/render_check.mjs`
and `python3 scripts/generators/verify_bank.py --all` alongside
`verify_corpus.py` / `verify_solutions_sympy.py`, and the Phase 17 test is
added to the test list. (`AGENTS.md` §4.4 is an owner-only spec file — left
for the owner to amend.)

## Acceptance (verified)
- [x] `python3 scripts/generators/verify_bank.py --all` exits 0 with per-unit
      pass counts — **42 files, 1684 questions, 0 failures**.
- [x] `node scripts/generators/render_check.mjs` exits 0 — **42 files, 1684
      questions, 0 failures** (all stems/options/solutions parse through KaTeX).
- [x] Integrated into the pre-phase-close gate list (`DEPLOY.md`) alongside
      `verify_corpus.py` and `verify_solutions_sympy.py`.

## Gates run (all PASS)
- `node --test tests/*.test.mjs` — ✅ **246 pass**, 0 fail (incl. 17 new
  `phase17-qa-harness.test.mjs`).
- `python3 scripts/generators/verify_bank.py --all` — ✅ 42 files, 1684 Qs,
  0 failures, per-unit counts.
- `node scripts/generators/render_check.mjs` — ✅ 42 files, 1684 Qs, 0
  render failures.
- `python3 scripts/verify_corpus.py` — ✅ 400 official + 1684 unlimited, 42
  units, 109 figures.
- `python3 scripts/verify_solutions_sympy.py` — ✅ 400/400 SymPy-verified.
- `node scripts/check_tokens_and_links.mjs` — ✅ 0 raw hex, 0 broken links
  (591 files).
- `node scripts/bump_version.mjs --check` — ✅ build + SW version in sync.

## Negative-test evidence (harness catches what it claims)
14/14 mutated-bank tests caught by `verify_file`, plus:
- genuine orphan SVG → caught;
- figure `src` outside `_data/figures/` / missing file / missing `alt` → caught;
- valid figure reference → correctly passes;
- KaTeX `throwOnError` on malformed math → throws.

## Artifacts
- `scripts/generators/verify_bank.py` — Phase 17 QA harness (extended).
- `scripts/generators/render_check.mjs` — KaTeX render gate (new).
- `tests/phase17-qa-harness.test.mjs` — gate + behavioral negative tests (new).
- `DEPLOY.md` — gate-list integration.

## Handoff to Phase 18
The harness is green and negative-tested. Phase 18 can compute the
calibration report from the actual emitted banks (script-computed, not
hand-typed), using the per-unit counts and difficulty/category distributions
this harness now validates.
