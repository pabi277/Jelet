# Phase 19 RECORD — Publish Generators & Companion Corpus to Drive

> **Branch:** `arena/826472a9-jelet` · **Base:** `e05c876` · **Terminal phase.**
> **Status:** Repo gates **ALL GREEN**; Drive publish **COMPLETE** (94/94 files, hierarchical).
> **Review remediation (commit `9c1ac6c` CHANGES REQUIRED):** all 3 findings resolved —
> see §5. No PR/merge to `main` without owner sign-off (AGENTS §5.5).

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

**Published (94 files, confirmed via `list_files` on every folder level):**
- `README.md`, `CALIBRATION_REPORT.md` — 2 (at the `07E` root)
- `generators/` top-level (`__init__.py`, `bank_builder.py`, `base.py`,
  `calibration_report.py`, `registry.py`, `verify_bank.py`, `render_check.mjs`) — 7
- `generators/units/*.py` — 43 (42 unit modules C01–C08, E01–E08, M01–M11, P01–P15,
  plus `units/__init__.py`)
- `banks/unlimited-*.json` — 42 (C01–C08, E01–E08, M01–M11, P01–P15)

**Publish note:** the upload hit a hard cumulative Drive upload quota mid-way (63/94), which
did not reset on short waits (60 s / 150 s cooldowns were rejected). After the Google Drive
app was reconnected, the quota reset and the remaining 31 files were uploaded successfully.
The published banks and report match the repo byte-for-byte (sourced from the staging copies).

## 2. Repo gates (ALL GREEN, re-run at remediation HEAD)

| Gate | Command | Result |
|:-----|:--------|:-------|
| verify_bank | `python scripts/generators/verify_bank.py --all` (sympy venv) | ✅ 42 files, 1,684 questions, 0 failures |
| render_check | `node scripts/generators/render_check.mjs` | ✅ 42 files, 1,684 questions, 0 failures |
| calibration_report --check | `python scripts/generators/calibration_report.py --check` (sympy venv) | ✅ report in sync with regenerated output |
| verify_corpus | `python scripts/verify_corpus.py` (sympy venv) | ✅ PASSED: 400 questions, 109 figures, 42 units, solutions complete |
| verify_solutions_sympy | `python scripts/verify_solutions_sympy.py` (sympy venv) | ✅ PASSED: 400/400 SymPy-verified |
| check_tokens_and_links | `node scripts/check_tokens_and_links.mjs` | ✅ PASSED: 0 raw hex, 0 absolute root paths, 0 broken links, 0 copyrighted files |
| node tests | `node --test tests/*.test.mjs` | ✅ 271 pass / 0 fail |
| bump_version | `node scripts/bump_version.mjs --check` | ✅ PASSED: build `2026-11-29-9ba4e95`, SW `jelet-v3-sw-34` in sync |
| **practice matrix** | `node scripts/generators/check_practice_matrix.mjs` | ✅ **12/12** mode×condition cells (see §5.2) |

Note: SymPy was provided via the venv (`/tmp/pyq_work/venv`, sympy 1.14.0) — system
`python3` has no sympy.

## 3. Commit discipline
- Only allowed paths are touched by this phase's record: `scripts/generators/`
  (the two `__init__.py` docstring fixes + the new matrix gate script) and
  `docs/phases/phase-1[5-9]/*` (this record). No `_data/` schema edits.
- **No PR/merge to `main`** — Phase 19 is terminal and awaits owner sign-off (AGENTS §5.5).

## 4. Acceptance status
- ✅ Drive folder created and listed — **all 94/94 files present** in a usable hierarchy.
- ✅ Banks + report match the repo on Drive (42 banks + Phase 18 report).
- ✅ All repo gates green, including the Phase 19 headless-browser matrix.
- ✅ `git status` shows only allowed paths.
- ✅ Branch ready for owner review (no merge to `main` without owner sign-off, AGENTS §5.5).

## 5. Review remediation — CHANGES REQUIRED on `9c1ac6c` (all 3 findings resolved)

### 5.1 Finding 1 (MAJOR) — Drive `07E` was a flat file dump, not a usable hierarchy

**Fix:** restructured the published `07E_Unlimited_Unit_Practice_Generators` folder into a
real directory hierarchy. Two subfolders were created inside `07E`
(`1FyahrDs19pDrUPXm4JVFyBnHfkuzamQ1`) and all 92 code/data files were relocated with clean
names (the flat `banks/` name prefix was stripped from the 42 bank files):

| Level | Folder ID | Contents | Count |
|:------|:----------|:---------|:------:|
| `07E` root | `1FyahrDs19pDrUPXm4JVFyBnHfkuzamQ1` | `README.md`, `CALIBRATION_REPORT.md`, `banks/`, `generators/` | 4 items |
| `banks/` | `1oVQZRMPdoxg4_L6gxDC2KKdhOTWNmrGq` | `unlimited-C01..C08`, `E01..E08`, `M01..M11`, `P01..P15` `.json` | 42 files |
| `generators/` | `1fdKTsZrBPMgB2WHkHQPZh5z4E3WCCiPA` | `__init__.py`, `bank_builder.py`, `base.py`, `calibration_report.py`, `registry.py`, `verify_bank.py`, `render_check.mjs`, `units/` | 8 items |
| `generators/units/` | `1Lb7W5fkgA0RNDtz09A7XV7OjlIJGBJ2z` | `__init__.py`, `C01..C08`, `E01..E08`, `M01..M11`, `P01..P15` `.py` | 43 files |

**Verified** with `list_files` on each folder (`total_count` 4 / 42 / 8 / 43; the `07E` root
now holds only the 2 docs + 2 folders — no stray files). The layout above is the actual
published layout; the Drive `README.md` documents the same structure.

### 5.2 Finding 2 (MAJOR) — headless-browser matrix was absent

**Fix:** added `scripts/generators/check_practice_matrix.mjs` and ran the AGENTS §5.4
matrix: **all three practice modes (standard / twist / mixed) × 360×800 + 1440×900 +
200% text zoom + offline mode = 12 cells**. Each cell performs the real user flow
(`#/practice` → open the ∞ card → pick the mode radio → `#launchUnlimitedBtn` →
`#/practice-run/<sessionId>`) and asserts: question rendered (`#pracStemSlot` +
`1 / N` progress pill), the launched session's IndexedDB title carries the chosen mode
label, zero horizontal overflow (≤1 px tolerance), zero console/pageerror/HTTP≥400
failures (offline cells tolerate only the browser's own `net::ERR_FAILED` line for the
deliberately network-only `version.json` update check).

**Evidence (script-computed, reproducible — re-run → identical 12/12):**

```
✓ Serving repo at http://127.0.0.1:<port>/
✓ Browser: @sparticuz/chromium (bundled)
✓ [360×800 × standard] progress="1 / 10" title="Unlimited All Units · Standard (10 Qs)" overflow=0px
✓ [360×800 × twist] progress="1 / 10" title="Unlimited All Units · WBJEE-JEE Twist (10 Qs)" overflow=0px
✓ [360×800 × mixed] progress="1 / 10" title="Unlimited All Units · Mixed (10 Qs)" overflow=0px
✓ [1440×900 × standard] progress="1 / 10" title="Unlimited All Units · Standard (10 Qs)" overflow=0px
✓ [1440×900 × twist] progress="1 / 10" title="Unlimited All Units · WBJEE-JEE Twist (10 Qs)" overflow=0px
✓ [1440×900 × mixed] progress="1 / 10" title="Unlimited All Units · Mixed (10 Qs)" overflow=0px
✓ [200% zoom × standard] progress="1 / 10" title="Unlimited All Units · Standard (10 Qs)" overflow=0px
✓ [200% zoom × twist] progress="1 / 10" title="Unlimited All Units · WBJEE-JEE Twist (10 Qs)" overflow=0px
✓ [200% zoom × mixed] progress="1 / 10" title="Unlimited All Units · Mixed (10 Qs)" overflow=0px
✓ [offline × standard] progress="1 / 10" title="Unlimited All Units · Standard (10 Qs)" overflow=0px
✓ [offline × twist] progress="1 / 10" title="Unlimited All Units · WBJEE-JEE Twist (10 Qs)" overflow=0px
✓ [offline × mixed] progress="1 / 10" title="Unlimited All Units · Mixed (10 Qs)" overflow=0px

Practice matrix — 12/12 mode×condition cells passed
✓ check_practice_matrix PASSED — 3 modes × (360×800, 1440×900, 200% zoom, offline) all green
```

(The `<port>` is the ephemeral local server port; every result line is deterministic.)
The offline cells ran with the service worker warmed online first (shell + banks
precached), then `setOfflineMode(true)` — the launch flow works fully from cache.

### 5.3 Finding 3 (MINOR) — `__init__.py` divergence between repo and Drive

**Root cause:** the repo `scripts/generators/__init__.py` and
`scripts/generators/units/__init__.py` have been **empty (0 bytes) since Phase 15**
(`8bfc54b`), while the staging copies published to Drive carried package docstrings
(76 B / 67 B). Drive rejects empty files, so the repo versions could not be published
back as-is.

**Fix:** published the docstring versions **into the repo** (an allowed path), making repo
and Drive byte-identical:

| File | Repo (before) | Drive (published) | Repo (after) | md5 (now identical) |
|:-----|:--------------|:------------------|:-------------|:--------------------|
| `scripts/generators/__init__.py` | 0 B (empty) | 76 B — `"""Phase 15C generator package: unlimited-unit practice bank generators."""` | 76 B | `129ffd87f024abbba734217d2c25ef5f` |
| `scripts/generators/units/__init__.py` | 0 B (empty) | 67 B — `"""Per-unit generator modules for the Phase 15C practice banks."""` | 67 B | `6ccde69f160598a4250c7d2123bb6587` |

Both md5s match the Drive `md5_checksum` values exactly (verified via `get_file`), so the
divergence is fully resolved — no documented divergence remains.
