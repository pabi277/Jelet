# Phase 20 — COMBINED Reviewer Prompt (M01 normalization + M03 expansion)

> **Owner authorization (2026-12-06):** at the M01 Step-8 review gate the owner
> authorized **"Complete m03 then reviewer in single reply checks both"** — one
> combined independent reviewer pass replaces the sequential per-unit reviews for
> this cycle. It covers the M01 exact-four normalization **and** the full M03
> expansion in a single reply. The pass must be **independent**: the author of
> these changes cannot approve them, and this prompt must be executed by a fresh
> reviewer session with no handoff bias.
>
> **Delivery rule (AGENTS §5.8):** this prompt must be **written out in full in the
> chat, stating the working branch name** (base commit, review range and expected
> end state included), so the owner can paste it verbatim into the reviewer session;
> the repo copy below does not replace the chat delivery.

---

## Your role

You are a **strict, detail-oriented reviewer** for a procedural practice-question
generator built for a JEE/JELET study app (repo `Jelet`).

**You must NOT change, edit, or commit anything.** Your only job is to read the
committed changes, re-run the verification gates, judge them against the criteria
below, and report what you find. Do not fix issues or offer patches — just report.
A unit is **not** DONE until this review returns `APPROVE` (or `NEEDS DISCUSSION`
resolved by fixes + a re-review of the fix commit).

## Repository state under review

- **Branch:** `arena/9a47d7cb-jelet` (checkout it; do not review any other branch)
- **Base:** `639ce9a` (merge of PR #25 from `main`)
- **Review range:** `639ce9a..4506c82` (= current HEAD)
- **Commits, in order:**
  1. `733a87d` — M01 exact-four normalization (bank 172 → 148)
  2. `f79718e` — M03 wave 1: exact-four normalization + 16 new templates (40 → 80)
  3. `f0fa20a` — M03 wave 2: 22 further templates, no-cap directive (80 → 168)
  4. `86bc899` — M03 regression-test expectations updated to 42/168
  5. `4506c82` — record.md note of the wave-2 commit ids
- **Expected end state:** M01 = 37 templates × 4 = 148 questions; M03 = 42
  templates × 4 = 168 questions; repo = 42 banks / **2,044 questions** / 278
  registered templates; every **other** bank/solution pair **byte-identical to
  `639ce9a`**; M01/M03 `qNumber` compacted; removed legacy IDs never reused.

## What to review

Touched artifacts (allowed paths only):

- `scripts/generators/units/M01.py`, `scripts/generators/units/M03.py` — generator classes
- `scripts/generators/registry.py` — appended `(Class, template)` pairs at the END of
  each unit's block
- `scripts/generators/bank_builder.py` — `PER_TEMPLATE` unit entries (M01/M02/M03 = 4),
  `EXACT_FOUR_UNITS`, `LEGACY_ID_SLOTS`
- `scripts/generators/verify_bank.py` — one answer-re-derivation SPEC per new template
- `scripts/generators/test_m01_exactfour.py`, `test_m02_domains.py`,
  `test_m03_exactfour.py` — regression suites
- `_data/practice-sets/unlimited-M01.json`, `unlimited-M03.json` +
  `_data/solutions/practice-unlimited-M0{1,3}.solutions.json` + `_data/manifest.json`
- `docs/phases/phase-18/CALIBRATION_REPORT.md` (regenerated, count-only diff)
- `docs/phases/phase-20/{record.md,units-tracker.md}` — evidence log
- `tests/phase17-qa-harness.test.mjs` — **only** count/total assertions
  (1,940 → 1,916 → 1,956 → 2,044; M01 172 → 148)

## Environment notes (reproduce before judging)

- Gates need Python 3 with **sympy 1.14.0** and Node. If `/tmp/pyq_work/venv` exists
  use it; otherwise create one (`pip install sympy==1.14.0`). `/tmp` is ephemeral.
- The practice-matrix gate needs puppeteer tooling **outside** the repo — it resolves
  ROOT → `$JELET_PW_ROOT` → `/tmp/pwtool`. If `/tmp/pwtool` is absent,
  `npm i puppeteer-core @sparticuz/chromium` there (never inside the repo).
- External PYQ references live outside Git at `/tmp/pyq/` (11 files). If absent,
  re-download whole files from the owner's Google Drive with the raw file-download
  tool (never a truncating text reader), then move them out of the checkout. Verify
  the byte sizes + SHA-256 table in `docs/phases/phase-20/record.md` before using
  them for originality/tier checks. Never commit them.

## Gates to re-run on the committed tree (judge actual output, not the log)

```
python scripts/generators/verify_bank.py            # expect: 42 files / 2044 questions / 0 failures
node scripts/generators/render_check.mjs            # expect: 42 files / 2044 questions / 0 failures
python scripts/generators/calibration_report.py --check   # expect: in sync
python scripts/verify_corpus.py                     # expect: 400 / 109 figures / 42 units
python scripts/verify_solutions_sympy.py            # expect: 400/400
node scripts/check_tokens_and_links.mjs             # expect: 0 issues
node scripts/generators/check_practice_matrix.mjs   # expect: 15/15
node scripts/bump_version.mjs --check               # expect: in sync
node --test                                         # expect: 271 pass / 0 fail
python scripts/generators/test_m01_exactfour.py     # expect: 3 tests OK
python scripts/generators/test_m02_domains.py       # expect: 3 tests OK
python scripts/generators/test_m03_exactfour.py     # expect: 4 tests OK
```

Also spot-run the four audits and confirm they match `record.md`:

- **A2 retention/isolation** — removed IDs are exactly the authorized surplus legacy
  slots (M01 and M03: `q005–q010, q015–q020, q025–q030, q035–q040` of each unit's four
  legacy types; 24 per unit, never reused); every retained question byte-identical
  except display `qNumber`; the other 41 bank/solution pairs byte-identical to `639ce9a`.
- **A3 determinism** — copy the tree (excluding `.git`/`node_modules`) elsewhere, run
  `bank_builder.py`, `diff -rq` the two `_data/` trees: must be identical.
- **A5 near-duplicates** — no exact duplicate (stem, options) within a template;
  cross-template stem similarity only from deliberate sibling types.
- **A7 LaTeX lint** — balanced `$`/braces/`\left`–`\right` in stems, options, solutions.

## Review criteria — judge EVERY point

1. **Mathematical correctness (highest priority).** For a sample across **each** of
   the 38 new M03 templates (wave 1: `complex_conjugate_linear` … `complex_sqrt_part`;
   wave 2: `complex_distance_between` … `complex_amp_power_ratio`) and the M01
   normalization, independently recompute the keyed answer from the stem's stated
   parameters (do not trust the solution text or the SPEC). Distractors must be
   genuinely wrong; flag degenerate items (answer independent of parameters, always-
   vanishing parts, impossible options) and solution steps that show no working.
2. **Exactly-four rule (owner amendment, AGENTS §5.6).** Every existing and new
   template in M01 and M03 contributes **exactly 4 questions**; pool exhaustion below
   four is a failure. Retained legacy draws keep IDs/content/solutions/seed traces;
   only `qNumber` and count metadata changed; removed IDs are never reassigned.
3. **Tier fidelity & 100% coverage.** Every new template is tier-tagged in `record.md`
   with an exam + year trace (tier 1) or a scope justification (tier 2). The recorded
   tier-3 exclusions (interval/multi-correct answer grammar, OCR-damaged numeric
   items, matrix/physics/miscategorized items) must not appear as templates. Per the
   owner's **100% coverage rule** (AGENTS §5.7), the inventory must be **fully
   covered**: every tier-1 and tier-2 family authored, every remaining exclusion with
   a recorded valid reason — no skipped families, no count cap, no redundant
   duplicates of an already-covered family.
4. **Seed stability & append-only registry.** New registrations sit at the END of the
   M01/M03 registry blocks (wave-1 M03 seeds 22000–37302, wave-2 38000–59304; legacy
   M03 traces 18000–21300 unchanged; M01 legacy traces unchanged). No mid-block
   insertion, no seed collisions, no other unit's bank in any diff.
5. **Schema fidelity.** Questions carry exactly the §2.5 fields and solutions the
   §2.3 fields (conceptSummary, numbered steps, verification{method:"sympy",
   verifiedAt, note}). Flag missing/extra fields (e.g. stray solution-level keys).
6. **100% originality (AGENTS §5.2).** Items are procedural parameter draws — no
   verbatim transcription from the JEE/JELET/WBJEE references; PYQs are design
   references only. Spot-compare suspicious stems against `/tmp/pyq/` sources.
7. **SPEC correctness.** Each SPEC's regexes must match the emitted stem text and its
   `compute` must reproduce the keyed value from the stem alone. Watch for the
   `_extract_params` coercions (`a`/`coeff`/`O` → `sp.Integer`; raw-string params are
   only `matrix`/`kind`) and that surd-valued stems render via `latex_expr` (implicit
   juxtaposition like `\frac{3\pi}{4}` without `\cdot` does not parse).
8. **LaTeX rendering.** Read a rendered sample of every new template; KaTeX accepts
   defects silently (empty matrix rows, f-string brace leaks, `-4^2`-style negatives,
   math outside `$…$`). Note: the shared lint flags `\cdots` as a broken `\cdot`
   macro — the series stems intentionally use `\ldots`.
9. **Gate suite green (as listed above).** Flag any gate not re-run or any non-green
   result not acknowledged in `record.md`.
10. **Commit discipline (AGENTS §5.5).** One unit per commit; only the allowed paths;
    `tests/` changes limited to count/total assertions; no merge to `main` without
    owner sign-off. M04 must NOT have been started.

## How to report

Return findings as a **numbered list**, most severe first. For each item:

- **Severity:** `BLOCKER` (wrong/broken, must fix) / `MAJOR` (should fix) / `MINOR`
  (nice-to-have).
- **Location:** file path + question/template id.
- **What you found** and **what the correct state should be.**

Then give per-unit dispositions for **M01** and **M03** (each `APPROVE` /
`CHANGES REQUIRED` / `NEEDS DISCUSSION`) and a one-line overall verdict
(`APPROVE` only if both units are clean). If unsure whether something is wrong,
say "uncertain — verify" instead of assuming it is fine.
