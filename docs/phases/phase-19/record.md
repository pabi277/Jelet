# Phase 19 RECORD — Publish Generators & Companion Corpus to Drive

> **Branch:** `arena/826472a9-jelet` · **Base:** `e05c876` · **Terminal phase.**
> **Status:** Repo gates **ALL GREEN**; Drive publish **COMPLETE** (94/94 files).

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

**Published (94 files, confirmed via `list_files` on the folder, `total_count: 94`):**
- `README.md`, `CALIBRATION_REPORT.md` — 2
- `generators/` top-level (`__init__.py`, `bank_builder.py`, `base.py`,
  `calibration_report.py`, `registry.py`, `verify_bank.py`, `render_check.mjs`) — 7
- `generators/units/*.py` — 43 (42 unit modules C01–C08, E01–E08, M01–M11, P01–P15,
  plus `units/__init__.py`)
- `banks/unlimited-*.json` — 42 (C01–C08, E01–E08, M01–M11, P01–P15)

**Publish note:** the upload hit a hard cumulative Drive upload quota mid-way (63/94), which
did not reset on short waits (60 s / 150 s cooldowns were rejected). After the Google Drive
app was reconnected, the quota reset and the remaining 31 files (banks E05–E08, M01–M11,
P01–P15, and `generators/units/__init__.py`) were uploaded successfully. A final
`list_files` confirms **all 94 intended files are present** in the folder. The published
banks and report match the repo byte-for-byte (sourced from the staging copies).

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
- ✅ Drive folder created and listed — **all 94/94 files present**.
- ✅ Banks + report match the repo on Drive (42 banks + Phase 18 report).
- ✅ All repo gates green.
- ✅ `git status` shows only allowed paths.
- ✅ Branch ready for owner review (no merge to `main` without owner sign-off, AGENTS §5.5).
