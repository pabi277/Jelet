/**
 * phase18-calibration.test.mjs — Phase 18 Calibration Report freshness gate
 * ---------------------------------------------------------------------------
 * Verifies the Phase 18 calibration report is in sync with its generator:
 *
 *   1. `scripts/generators/calibration_report.py --check` exits 0 — the
 *      committed `docs/phases/phase-18/CALIBRATION_REPORT.md` matches the
 *      regenerated output (automated freshness gate, not just a manual command).
 *   2. BEHAVIORAL negative test: a tampered report makes `--check` exit 1.
 *      The tamper runs against an ISOLATED temp fixture (via `--report PATH`);
 *      the working report is never written or restored.
 *
 * The Python gate needs `sympy`. Unlike a silent skip, this test FAILS (exit
 * 1) when no sympy-capable interpreter is found — the freshness gate cannot
 * silently pass. The interpreter is discovered from system `python3` or
 * `JELET_PYTHON` / common venv paths.
 */

import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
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

/* ------------------------------------------------------------------ *
 * 1. Freshness gate (must pass on the committed report)
 * ------------------------------------------------------------------ */
test("calibration_report.py --check passes on the committed report", () => {
  assert.ok(PY, "sympy-capable interpreter required for the calibration freshness gate; " +
    "install sympy or set JELET_PYTHON (e.g. /tmp/pyq_work/venv/bin/python)");
  const r = spawnSync(PY, ["scripts/generators/calibration_report.py", "--check"], {
    cwd: ROOT,
    encoding: "utf8",
  });
  assert.equal(r.status, 0, `calibration --check failed:\n${r.stdout}\n${r.stderr}`);
  assert.match(r.stdout, /\[ok\] .*CALIBRATION_REPORT\.md is in sync with calibration_report\.py output/);
});

/* ------------------------------------------------------------------ *
 * 2. Behavioral negative test: tampered fixture must fail --check
 *    Runs against an isolated temp copy — the working report is untouched.
 * ------------------------------------------------------------------ */
test("calibration_report.py --check catches a tampered report (isolated fixture)", () => {
  assert.ok(PY, "sympy-capable interpreter required for the calibration freshness gate; " +
    "install sympy or set JELET_PYTHON (e.g. /tmp/pyq_work/venv/bin/python)");
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "jelet-cal-"));
  const fixture = path.join(tmp, "CALIBRATION_REPORT.md");
  try {
    // Start from the committed report so the only difference is the tamper.
    fs.copyFileSync(REPORT, fixture);
    // Tamper: append a marker the generator never produces.
    fs.writeFileSync(fixture, fs.readFileSync(fixture, "utf8") +
      "\n<!-- tampered by phase18 test -->\n");
    const r = spawnSync(PY, [
      "scripts/generators/calibration_report.py", "--check", "--report", fixture,
    ], { cwd: ROOT, encoding: "utf8" });
    assert.equal(r.status, 1, `expected --check to fail on tampered fixture:\n${r.stdout}\n${r.stderr}`);
    assert.match(r.stdout, /\[FAIL\] .* is stale — regenerate it/);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true }); // isolated fixture only
  }
});
