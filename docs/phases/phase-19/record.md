# Phase 19 RECORD — Publish Generators & Companion Corpus to Drive

> **Branch:** `arena/826472a9-jelet` · **Base:** `e05c876` · **Terminal phase.**
> **Status:** Repo gates **ALL GREEN**; Drive publish **partially complete** (63/94 files)
> — see "Drive publish status" below for the blocker and remaining files.

## Goal (from `plan.md`)
Ship the Phase 15 artifacts as `07E_Unlimited_Unit_Practice_Generators/` under the Drive
folder `07_PYQ_Problem_Bank_OCR_Vector`, run all gates, record evidence, and leave the
branch in a clean, committable state. No PR/merge to `main` without owner sign-off
(AGENTS §5.5).

## 1. Drive publish

**Target parent:** `07_PYQ_Problem_Bank_OCR_Vector`
(folder ID `1WQwmvo8vAYPxTRm23mn9kNyWjcaIUW1z`).

**Created folder:** `07E_Unlimited_Unit_Practice_Generators`
(ID `1FyahrDs19pDrUPXm4JVFyBnHfkuzamQ1`,
link `https://drive.google.com/drive/folders/1FyahrDs19pDrUPXm4JVFyBnHfkuzamQ1`).

**Intended contents (94 files):**
- `README.md` — manifest / repro instructions.
- `CALIBRATION_REPORT.md` — Phase 18 report (copied from `docs/phases/phase-18/`).
- `generators/` — `scripts/generators/` source (8 top-level files + `units/` 43 files).
- `banks/` — 42 emitted `_data/practice-sets/unlimited-*.json` banks.

**Published so far (63 files, confirmed via `list_files` on the folder):**
- `README.md`, `CALIBRATION_REPORT.md` — 2
- `generators/` top-level (`__init__.py`, `bank_builder.py`, `base.py`,
  `calibration_report.py`, `registry.py`, `verify_bank.py`, `render_check.mjs`) — 7
- `generators/units/*.py` — 42 (C01–C08, E01–E08, M01–M11, P01–P15)
- `banks/unlimited-*.json` — 12 (C01–C08, E01–E04)

**NOT yet published (31 files) — blocked by a Drive upload quota:**
The Google Drive connector returned repeated `file_transfer_failed` errors:
`"Merge is rate-limiting file uploads ... try again in at least 15 seconds"`. This is a
**hard cumulative upload quota**, not a short rolling window — re-attempts after 60 s and
150 s cooldowns were still rejected. No uploads were force-retried to avoid extending the
block.

Remaining files:
- `banks/unlimited-E05.json`, `unlimited-E06.json`, `unlimited-E07.json`, `unlimited-E08.json` (4)
- `banks/unlimited-M01.json` … `unlimited-M11.json` (11)
- `banks/unlimited-P01.json` … `unlimited-P15.json` (15)
- `generators/units/__init__.py` (1) — staged with a docstring because Drive rejects empty files

**To complete the publish:** re-run the per-file `upload_file` calls for the 31 files above
once the Drive upload quota resets. The staged copies remain at
`/home/user/Jelet/.phase19-staging/` (a scratch dir, not a tracked path) and match the repo
byte-for-byte.

## 2. Repo gates (ALL GREEN, run at HEAD `a2196d5`)

| Gate | Command | Result |
|:-----|:--------|:-------|
| verify_bank | `python scripts/generators/verify_bank.py --all` (sympy venv) | ✅ 42 files, 1,684 questions, 0 failures |
| render_check | `node scripts/generators/render_check.mjs` | ✅ 42 files, 1,684 questions, 0 failures |
| verify_corpus | `python scripts/verify_corpus.py` (sympy venv) | ✅ PASSED: 400 questions, 109 figures, 42 units, solutions complete |
| verify_solutions_sympy | `python scripts/verify_solutions_sympy.py` (sympy venv) | ✅ PASSED: 400/400 SymPy-verified |
| check_tokens_and_links | `node scripts/check_tokens_and_links.mjs` | ✅ PASSED: 0 raw hex, 0 absolute root paths, 0 broken links, 0 copyrighted files |
| node tests | `node --test tests/*.test.mjs` | ✅ 271 pass / 0 fail |
| bump_version | `node scripts/bump_version.mjs --check` | ✅ PASSED: build `2026-11-29-9ba4e95`, SW `jelet-v3-sw-34` in sync |

Note: `calibration_report.py --check` also PASS (report matches regenerated output); the
report is the same file published to Drive. SymPy was provided via the venv
(`/tmp/pyq_work/venv`, sympy 1.14.0) — system `python3` has no sympy.

## 3. Commit discipline
- Only allowed paths are touched by this phase's record: `docs/phases/phase-1[5-9]/*`
  (this record). No `_data/` schema edits, no `scripts/generators/` changes.
- **No PR/merge to `main`** — Phase 19 is terminal and awaits owner sign-off (AGENTS §5.5).

## 4. Acceptance status
- ✅ Drive folder created and listed (63/94 files present).
- ⚠️ Banks + report do **not** yet fully match the repo on Drive — 31 files pending the
  upload-quota reset (see §1). The 12 published banks and the report match the repo.
- ✅ All repo gates green.
- ✅ `git status` shows only allowed paths.
- ⏳ Branch ready for owner review once the 31 remaining Drive files are uploaded.
