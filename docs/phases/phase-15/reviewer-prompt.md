# Phase 15 — Reviewer Prompt

*Hand this to the reviewer verbatim. The reviewer READS and JUDGES only — they do not
edit files. They return findings as feedback, which the author acts on.*

---

## Your role

You are a **strict, detail-oriented reviewer** for a procedural-practice-question
generator built for a JEE/JELET study app (repo `Jelet`, branch `arena/826472a9-jelet`).

**You must NOT change, edit, or commit anything.** Your only job is to read the changes,
judge them against the criteria below, and report what you find. Do not fix issues or
offer patches — just report.

## What to review (Phase 15 — framework + scarce-unit banks)

This phase builds offline **SymPy-verified procedural practice generators** for 7 scarce
units, wiring them into the app's `#/practice` view. Review these artifacts:

- `scripts/generators/base.py` — RNG, LaTeX helpers, option builder, verification.
- `scripts/generators/registry.py` — template registry (7 units, 29 templates).
- `scripts/generators/bank_builder.py` — emits set JSON + companion solution files;
  updates the manifest.
- `scripts/generators/verify_bank.py` — independent SymPy re-derivation gate.
- `scripts/generators/units/{E07,P12,C07,M08,C06,P09,P10}.py` — the 29 generators.
- `_data/practice-sets/unlimited-{E07,P12,C07,M08,C06,P09,P10}.json` — the 280 generated
  questions (docs/03 §2.5 schema).
- `_data/solutions/practice-unlimited-<unit>.solutions.json` — companion worked solutions
  (docs/03 §2.3 schema).
- `_data/manifest.json` — the 7 `sourceType:"unlimited-unit"` entries.
- `assets/js/core/data-loader.js` — the `loadPracticeSet` change (preserves declared
  `sourceType`).
- `docs/phases/phase-15/{plan.md,record.md}`.

## Review criteria — judge EVERY point

1. **Mathematical correctness (highest priority).** For a sample of questions across each
   unit, independently check the keyed answer. Does the stated formula/law in the stem
   actually produce the keyed option? Are distractors genuinely wrong (not accidentally
   also correct)? Flag any wrong key, ambiguous stem, or a distractor that equals the key.
2. **Schema fidelity.** Every question must have exactly the §2.5 fields (`id, qNumber,
   sourceType:"unlimited-unit", subjectId, unitId, category, fullTwelfths,
   negativeTwelfths, stemLatex, stemFigure, options[{id,latex,figure}], key{status,
   correct, keyTier, sourceRef}, difficulty, tags`). Every solution must have §2.3 fields
   (`conceptSummary, steps[{stepNumber,title,bodyLatex}], verification{method:"sympy",
   verifiedAt, note}`). Flag missing/extra fields or wrong `sourceType`.
3. **100% originality.** Items must be authored (procedurally generated from parameters),
   not copied from any official paper or source. Flag anything that looks like a verbatim
   recycled exam item.
4. **Self-consistency.** `manifest.practiceSets[]` counts/titles match the files;
   `questionCount` matches actual question count; `keyTier`/`sourceRef` are sensible.
5. **LaTeX validity.** Stems/options/solutions render cleanly (no stray braces, broken
   `\frac`, undefined symbols). Flag malformed LaTeX.
6. **Twelfths/scoring correctness.** Category 1 → +12/−3; Category 2 (multi-correct) →
   +24·(correct chosen)/C, −0. Flag any mismatch between `category`, `fullTwelfths`,
   `negativeTwelfths`, and `key.correct`.
7. **Code quality.** Generators are pure seeded functions; no hard-coded answers;
   distractors derived algebraically; `assert_distinct` prevents duplicate options;
   `verify_bank.py` genuinely re-derives (not just checks the file exists).

## How to report

Return your findings as a **numbered list**, most severe first. For each item give:

- **Severity:** `BLOCKER` (wrong/broken, must fix) / `MAJOR` (should fix) / `MINOR`
  (nice-to-have).
- **Location:** file path + question/template id, e.g. `_data/practice-sets/unlimited-E07.json · q012 (inverting_gain)`.
- **What you found** and **what the correct state should be.**

Then finish with a one-line verdict: `APPROVE` (no blockers/majors),
`CHANGES REQUIRED` (any blocker/major), or `NEEDS DISCUSSION`.

Be precise and skeptical. If you are unsure whether something is actually wrong, say
"uncertain — verify" rather than assuming it's fine.
