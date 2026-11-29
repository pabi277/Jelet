/**
 * phase18-calibration.test.mjs — Phase 18 Calibration Report freshness gate
 * ---------------------------------------------------------------------------
 * Verifies the Phase 18 calibration report is in sync with its generator:
 *
 *   1. `scripts/generators/calibration_report.py --check` exits 0 — the
 *      committed `docs/phases/phase-18/CALIBRATION_REPORT.md` matches the
 *      regenerated output (automated freshness gate, not just a manual command).
 *   2. BEHAVIORAL negative test: a tampered report makes `--check` exit 1.
 *
 * The Python gate needs `sympy`. The test locates a sympy-capable interpreter
 * (system `python3`, then common venv paths) and skips when none is available.
 */

import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";

const ROOT = process.cwd();
const REPORT = path.join(ROOT, "docs", "phases", "phase-18", "CALIBRATION_REPORT.md");

/* ------------------------------------------------------------------ *
 * Interpreter discovery
 * ------------------------------------------------------------------ */
function findSympyPython() {
  const candidates = [
    process.env.JELET_PYTHON,
    "python3",
    "/tmp/pyq_work/venv/bin/python",
  ].filter(Boolean);
  for (const cmd of candidates) {
    const r = spawnSync(cmd, ["-c", "import sympy"], { encoding: "utf8" });
    if (r.status === 0) return cmd;
  }
  return null;
}

const PY = findSympyPython();
const HAS_PY = PY !== null;

/* ------------------------------------------------------------------ *
 * 1. Freshness gate (must pass on the committed report)
 * ------------------------------------------------------------------ */
test("calibration_report.py --check passes on the committed report", { skip: !HAS_PY }, () => {
  const r = spawnSync(PY, ["scripts/generators/calibration_report.py", "--check"], {
    cwd: ROOT,
    encoding: "utf8",
  });
  assert.equal(r.status, 0, `calibration --check failed:\n${r.stdout}\n${r.stderr}`);
  assert.match(r.stdout, /\[ok\] .*CALIBRATION_REPORT\.md is in sync with calibration_report\.py output/);
});

/* ------------------------------------------------------------------ *
 * 2. Behavioral negative test: tampered report must fail --check
 * ------------------------------------------------------------------ */
test("calibration_report.py --check catches a tampered report", { skip: !HAS_PY }, () => {
  const original = fs.readFileSync(REPORT, "utf8");
  try {
    // Tamper: insert a stray marker line that the generator never produces.
    fs.writeFileSync(REPORT, original + "\n<!-- tampered by phase18 test -->\n");
    const r = spawnSync(PY, ["scripts/generators/calibration_report.py", "--check"], {
      cwd: ROOT,
      encoding: "utf8",
    });
    assert.equal(r.status, 1, `expected --check to fail on tampered report:\n${r.stdout}\n${r.stderr}`);
    assert.match(r.stdout, /\[FAIL\] .* is stale — regenerate it/);
  } finally {
    fs.writeFileSync(REPORT, original); // always restore
  }
});
