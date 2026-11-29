# Phase 15 PLAN — Offline SymPy-Verified Procedural Generators (42 Units)

> **Status:** execution started. See `record.md` for implemented behavior and gate evidence.
> **Previous:** Phase 14 (AI Tutor governor/settings) · **Next:** Phase 16 (Practice UI integration).
> **Driven by:** the `07_PYQ_Problem_Bank_OCR_Vector` calibration matrix, which shows the
> combined mapped pool still has thin/zero units: `E07`=4, `P10`=21, `C06`=29, `P12`=30,
> `M08`=32, `P09`=49 (vs `C08`=651, `M06`=1157, `C03`=540). Phase 15 closes those gaps with
> **originally authored, SymPy-verified** questions so every unit has a deep practice pool.

---

## 0. Goal in plain words

The app ships with official WBJEEB PYQs (2022–2026) and curated practice sets, but several
JELET 2028 syllabus units have almost no practice material. Phase 15 builds a **procedural
question generator** for every one of the 42 canonical units (`M01–M11`, `P01–P15`,
`C01–C08`, `E01–E08`). Each generated question is **independently derived and checked by
SymPy** before it is allowed into the bank. The output is "Unlimited Unit Practice (∞)":
the generators are deterministic functions of a seed, so the bank can be regenerated to any
depth; the shipped slice is large and fully verified.

---

## 1. Architecture decision (locked)

- **Procedural generation in Python (`scripts/generators/`) using `sympy`.** Each unit owns a
  module of `Generator` subclasses ("templates"). A `Generator.generate(rng)` returns a
  `(question, solution)` pair where the **correct option(s) are computed by SymPy**, never
  hard-coded. Distractors are generated from the same symbolic expression so they are
  plausible but provably wrong.
- **Banks ship as practice sets** in `_data/practice-sets/unlimited-<unitId>.json` with
  companion solutions `_data/solutions/practice-unlimited-<unitId>.solutions.json`, indexed
  in `_data/manifest.json` under `practiceSets[]` with **`sourceType: "unlimited-unit"`**,
  `setKind: "unlimited-unit"`. This honors AGENTS §1.3 (practice lives in `_data/practice-sets/`,
  never in `_data/papers/`) and §2 (100% originally authored + SymPy-verified, zero copied text).
- **"Unlimited" semantics:** the generator functions are the source of truth and can emit an
  arbitrarily large, de-duplicated, verified bank on every `build_bank.py` run. The shipped
  slice (≈60–120 Qs/unit) plus the Phase 16 client-side **twist** layer (Standard JELET /
  WBJEE-JEE Twist / Mixed, optional BYOK AI Twist) delivers the ∞ feel without a hosted
  backend and without ever changing a SymPy-verified answer.
- **No backend, no PDFs in repo.** Matches AGENTS §4.1 (100% local-first, ₹0 hosting) and
  §5.2 (`*.pdf` blocked by `.gitignore`; all generated content is JSON + LaTeX text).

---

## 2. Data contract (exact, from `docs/03` §2.5)

Every emitted question matches the schema the loader (`assets/js/core/data-loader.js`
`loadPracticeSet`) and Practice view already consume:

```jsonc
{
  "setId": "unlimited-M01",
  "sourceType": "unlimited-unit",
  "setKind": "unlimited-unit",
  "title": "M01 · Matrices up to Order 3 — Unlimited Practice",
  "subjectIds": ["MATH"],
  "unitIds": ["M01"],
  "questionCount": 80,
  "maxTwelfths": 1200,
  "recommendedMinutes": 90,
  "authoringNote": "100% originally authored, SymPy-verified procedural generation.",
  "questions": [{
    "id": "unlim-M01-q001",
    "qNumber": 1,
    "sourceType": "unlimited-unit",
    "subjectId": "MATH",
    "unitId": "M01",
    "category": 1,                 // 1 = single-correct (+12/-3), 2 = multi-correct (+24*c/C, 0 neg)
    "fullTwelfths": 12,
    "negativeTwelfths": 3,
    "stemLatex": "…",
    "stemFigure": null,
    "options": [
      {"id":"A","latex":"…","figure":null},
      {"id":"B","latex":"…","figure":null},
      {"id":"C","latex":"…","figure":null},
      {"id":"D","latex":"…","figure":null}
    ],
    "key": {"status":"active","correct":["D"],"keyTier":"sympy-verified-original",
            "sourceRef":"Unlimited generator M01.tpl_matrix_det (seed=…)"},
    "difficulty": "medium",
    "tags": ["matrices","determinant"]
  }]
}
```

Solution companion keyed by question `id`, schema `docs/03` §2.3 (same as official papers):
`{ conceptSummary, steps:[{stepNumber,title,bodyLatex}], verification:{method:"sympy",verifiedAt,note} }`.

---

## 3. File layout

```
scripts/generators/
  __init__.py
  base.py          # BaseGenerator, SeededRNG, latex helpers, sympy option/distractor builders,
                   #   assertion helpers (assert_matches_key, assert_all_options_judged)
  registry.py      # UNIT_GENERATORS: unitId -> [GeneratorClass, ...]; subjectId map
  bank_builder.py  # build_bank(unitId, n, seed0) -> writes practice-set + solutions JSON
  verify_bank.py   # independent SymPy re-verification gate over emitted banks
  units/
    E07.py  P12.py  C07.py  M08.py  C06.py  P09.py  P10.py   # scarce units (priority)
    M01.py  … (remaining 35 units, filled progressively)
```

---

## 4. Slices

- **15A — Framework** `base.py`, `registry.py`, `bank_builder.py`, `verify_bank.py`.
  Shared utilities: seeded RNG (reproducible), integer/rational-safe option rendering,
  multi-correct support, LaTeX escaping, and the `VerificationBlock` builder.
- **15B — Scarce units first** `E07, P12, C07, M08, C06, P09, P10` (the matrix's thinnest
  pools). Each gets ≥3 templates. This directly closes the calibration gaps.
- **15C — Remaining 35 units** `M01–M11 (minus M08), P01–P15 (minus P09/P10/P12),
  C01–C08 (minus C06/C07), E01–E08 (minus E07)`. Same pattern; seeded templates per unit.
- **15D — Manifest + gates** Register every bank in `manifest.practiceSets[]` with
  `sourceType:"unlimited-unit"`; run `verify_bank.py`, `scripts/verify_solutions_sympy.py`,
  `scripts/verify_corpus.py`, `node scripts/check_tokens_and_links.mjs`; confirm Practice
  view lists the sets with zero UI edits (zero-code extensibility).

---

## 5. Acceptance criteria

1. All 42 units have a non-empty `unlimited-<unitId>` bank; scarce units `E07/P12/C07/M08/C06/P09/P10`
   each ship ≥40 verified Qs.
2. Every emitted question passes an independent SymPy re-derivation (`verify_bank.py`):
   the computed answer equals the keyed option(s), and for Cat-II **all four** options are
   individually judged.
3. `sourceType:"unlimited-unit"` on every item; nothing lands in `_data/papers/`; no `*.pdf`
   added to the repo; `git status` stays limited to `scripts/generators/`,
   `_data/practice-sets/`, `_data/solutions/`, `_data/manifest.json`, `docs/phases/phase-15/`.
4. All four repo gates pass before the phase is closed.
