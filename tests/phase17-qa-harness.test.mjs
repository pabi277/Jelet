/**
 * phase17-qa-harness.test.mjs — Phase 17 Automated QA Harness for Generated Questions
 * -----------------------------------------------------------------------------
 * Verifies the Phase 17 QA harness that proves every Phase 15 unlimited-unit
 * bank is safe to ship at scale:
 *
 *   1. `scripts/generators/verify_bank.py --all` exits 0 with per-unit pass
 *      counts (SymPy re-derivation, schema lint, de-dupe, variety, figures).
 *   2. `scripts/generators/render_check.mjs` exits 0 — every stem/option/
 *      solution LaTeX parses through the vendored KaTeX with throwOnError.
 *   3. BEHAVIORAL negative tests: the harness actually catches mutated banks
 *      (wrong key, duplicate stem/pair, bad schema, undeclared difficulty,
 *      raw <img>/examgoal links incl. case variants and solution text,
 *      missing solution, orphan solution, bad figure ref incl. path
 *      traversal, orphan SVG, single-level variety, global duplicate id,
 *      boolean category, invalid key.status, empty steps/strings,
 *      out-of-sequence stepNumber) and that the render gate catches a
 *      broken bank when run directly.
 *
 * The Python gates need `sympy`. The test locates a sympy-capable interpreter
 * (system `python3`, then common venv paths) and gracefully skips the Python
 * assertions when none is available — the Node render gate always runs.
 */

import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { spawnSync } from "node:child_process";

const ROOT = process.cwd();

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
 * 1 + 2. Gate tests
 * ------------------------------------------------------------------ */
test("render_check.mjs parses every bank LaTeX through KaTeX (0 failures)", () => {
  const r = spawnSync("node", ["scripts/generators/render_check.mjs"], {
    cwd: ROOT,
    encoding: "utf8",
  });
  assert.equal(r.status, 0, `render_check failed:\n${r.stdout}\n${r.stderr}`);
  assert.match(r.stdout, /Render-checked 42 practice-set files, 4236 questions, 0 failures/);
  assert.match(r.stdout, /\[ok\]   unlimited-M01\.json/);
  assert.match(r.stdout, /\[ok\]   unlimited-M04\.json/);
  assert.match(r.stdout, /\[ok\]   unlimited-M05\.json/);
  assert.match(r.stdout, /\[ok\]   unlimited-M06\.json/);
});

test("verify_bank.py --all exits 0 with per-unit pass counts", { skip: !HAS_PY }, () => {
  const r = spawnSync(PY, ["scripts/generators/verify_bank.py", "--all"], {
    cwd: ROOT,
    encoding: "utf8",
  });
  assert.equal(r.status, 0, `verify_bank failed:\n${r.stdout}\n${r.stderr}`);
  assert.match(r.stdout, /Verified 42 practice-set files, 4236 questions, 0 failures/);
  assert.match(r.stdout, /Per-unit pass counts:/);
  assert.match(r.stdout, /unlimited-E08\s+44 questions\s+ok/);
  assert.match(r.stdout, /unlimited-M01\s+148 questions\s+ok/);
  assert.match(r.stdout, /unlimited-M04\s+184 questions\s+ok/);
  assert.match(r.stdout, /unlimited-M05\s+112 questions\s+ok/);
  assert.match(r.stdout, /unlimited-M06\s+224 questions\s+ok/);
  assert.match(r.stdout, /unlimited-M09\s+156 questions\s+ok/);
  assert.match(r.stdout, /unlimited-M10\s+140 questions\s+ok/);
  assert.match(r.stdout, /unlimited-M11\s+220 questions\s+ok/);
  assert.match(r.stdout, /unlimited-P09\s+112 questions\s+ok/);
  assert.match(r.stdout, /\[ok\]   orphan SVGs: 0/);
  assert.match(r.stdout, /\[ok\]   unit coverage: 42\/42 banks in manifest/);
});

/* ------------------------------------------------------------------ *
 * 3. Behavioral negative tests (mutation → must be caught)
 * ------------------------------------------------------------------ */
const MUTATIONS = [
  ["wrong Cat-I key", (d) => {
    const q = d.questions[0];
    q.key.correct = [q.options[1].id];
  }],
  ["duplicate stem", (d) => {
    d.questions[1].stemLatex = d.questions[0].stemLatex;
  }],
  ["unbalanced $", (d) => {
    d.questions[0].stemLatex += "$";
  }],
  ["missing tags field", (d) => {
    delete d.questions[0].tags;
  }],
  ["extra question field", (d) => {
    d.questions[0].bogus = 1;
  }],
  ["undeclared difficulty", (d) => {
    // M01's generators declare easy/medium/hard (Phase 20 added hard), so
    // use a value outside the declared enum entirely.
    d.questions[0].difficulty = "expert";
  }],
  ["bad qNumber sequence", (d) => {
    d.questions[2].qNumber = 99;
  }],
  ["wrong option id", (d) => {
    d.questions[0].options[0].id = "Z";
  }],
  ["normalized duplicate pair", (d) => {
    const q0 = d.questions[0];
    const q1 = d.questions[1];
    q1.stemLatex = q0.stemLatex.replace(/ /g, "  ");
    q1.options = q0.options.map((o) => ({ ...o }));
  }],
  ["option-reordered duplicate pair", (d) => {
    const q0 = d.questions[0];
    const q1 = d.questions[1];
    q1.stemLatex = q0.stemLatex.replace(/ /g, "  ");
    q1.options = q0.options.map((o) => ({ ...o })).reverse();
  }],
  ["raw <img> link", (d) => {
    d.questions[0].stemLatex += " see <img src=x>";
  }],
  ["examgoal link", (d) => {
    d.questions[0].stemLatex += " (examgoal.in)";
  }],
  ["solution conceptSummary examgoal link", (d, s) => {
    const k = Object.keys(s.solutions)[0];
    s.solutions[k].conceptSummary = "see examgoal.in";
  }],
  ["solution step <img> tag", (d, s) => {
    const k = Object.keys(s.solutions)[0];
    s.solutions[k].steps[0].bodyLatex = "Step <img src=x> here";
  }],
  ["case-sensitive <IMG>/ExamGoal", (d) => {
    d.questions[0].stemLatex += " <IMG src=x> ExamGoal.in";
  }],
  ["figure src path traversal ..", (d) => {
    d.questions[0].stemFigure = { src: "_data/figures/../figures/2022/fig-x.svg", alt: "a" };
  }],
  ["figure src official year 2026", (d) => {
    d.questions[0].stemFigure = { src: "_data/figures/2026/fig-x.svg", alt: "a" };
  }],
  ["boolean category true", (d) => {
    d.questions[0].category = true;
  }],
  ["invalid key.status voided", (d) => {
    d.questions[0].key.status = "voided";
  }],
  ["empty steps list", (d, s) => {
    const k = Object.keys(s.solutions)[0];
    s.solutions[k].steps = [];
  }],
  ["out-of-sequence stepNumber", (d, s) => {
    const k = Object.keys(s.solutions)[0];
    s.solutions[k].steps[0].stepNumber = 99;
  }],
  ["empty stemLatex", (d) => {
    d.questions[0].stemLatex = "";
  }],
  ["empty conceptSummary", (d, s) => {
    const k = Object.keys(s.solutions)[0];
    s.solutions[k].conceptSummary = "   ";
  }],
  ["empty step title", (d, s) => {
    const k = Object.keys(s.solutions)[0];
    s.solutions[k].steps[0].title = "";
  }],
  ["empty verification.note", (d, s) => {
    const k = Object.keys(s.solutions)[0];
    s.solutions[k].verification.note = "";
  }],
  ["wrong fullTwelfths", (d) => {
    d.questions[0].fullTwelfths = 10;
  }],
  ["missing solution", (d, s) => {
    delete s.solutions[Object.keys(s.solutions)[0]];
  }],
  ["orphan solution id", (d, s) => {
    s.solutions["unlim-M01-ORPHAN"] = {
      conceptSummary: "c",
      steps: [],
      verification: { method: "sympy", verifiedAt: "2026-11-28", note: "n" },
    };
  }],
  ["wrong keyTier", (d) => {
    d.questions[0].key.keyTier = "human-verified";
  }],
  ["bad category value", (d) => {
    d.questions[0].category = 3;
  }],
  ["verification missing key", (d, s) => {
    const k = Object.keys(s.solutions)[0];
    s.solutions[k].verification = { method: "sympy" };
  }],
  ["figure src outside _data/figures", (d) => {
    d.questions[0].stemFigure = { src: "assets/img/x.svg", alt: "a" };
  }],
  ["figure src in official paper dir", (d) => {
    d.questions[0].stemFigure = { src: "_data/figures/2022/fig-x.svg", alt: "a" };
  }],
  ["single-level difficulty bank", (d) => {
    // M01 declares easy/medium; force the whole bank to one level.
    for (const q of d.questions) q.difficulty = "medium";
  }],
];

for (const [label, mutate] of MUTATIONS) {
  test(`verify_bank catches: ${label}`, { skip: !HAS_PY }, () => {
    // load a real bank as the mutation base
    const setDoc = JSON.parse(
      fs.readFileSync(path.join(ROOT, "_data/practice-sets/unlimited-M01.json"), "utf8")
    );
    const solDoc = JSON.parse(
      fs.readFileSync(
        path.join(ROOT, "_data/solutions/practice-unlimited-M01.solutions.json"),
        "utf8"
      )
    );
    mutate(setDoc, solDoc);

    // write mutated copies to a temp dir and point verify_file at them
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "phase17-"));
    const setPath = path.join(tmp, "unlimited-M01.json");
    const solPath = path.join(tmp, "practice-unlimited-M01.solutions.json");
    fs.writeFileSync(setPath, JSON.stringify(setDoc));
    fs.writeFileSync(solPath, JSON.stringify(solDoc));

    // run verify_file in-process via a small python driver
    const driver = `
import sys, json
sys.path.insert(0, "scripts")
import generators.verify_bank as vb
vb.OUT_DIR = sys.argv[1]
vb.SOL_DIR = sys.argv[1]
fails = vb.verify_file(sys.argv[2])
print(json.dumps(fails))
`;
    const r = spawnSync(PY, ["-c", driver, tmp, setPath], { cwd: ROOT, encoding: "utf8" });
    assert.equal(r.status, 0, `driver crashed:\n${r.stdout}\n${r.stderr}`);
    const fails = JSON.parse(r.stdout.trim());
    assert.ok(fails.length > 0, `expected the harness to catch "${label}" but it passed`);
    fs.rmSync(tmp, { recursive: true, force: true });
  });
}

test("render_check.mjs (run directly) catches a broken bank", () => {
  // Run the actual gate binary against a temp dir holding one bank with a
  // malformed LaTeX stem. It must exit non-zero and report the failure —
  // proving the gate catches bad renders end-to-end (not just KaTeX throwing).
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "phase17-render-"));
  const setDir = path.join(tmp, "sets");
  const solDir = path.join(tmp, "sols");
  fs.mkdirSync(setDir, { recursive: true });
  fs.mkdirSync(solDir, { recursive: true });

  const setDoc = JSON.parse(
    fs.readFileSync(path.join(ROOT, "_data/practice-sets/unlimited-M01.json"), "utf8")
  );
  const solDoc = JSON.parse(
    fs.readFileSync(
      path.join(ROOT, "_data/solutions/practice-unlimited-M01.solutions.json"),
      "utf8"
    )
  );
  // break the first question's stem with an unbalanced $
  setDoc.questions[0].stemLatex = "Find $\\frac{1}{2";
  fs.writeFileSync(path.join(setDir, "unlimited-M01.json"), JSON.stringify(setDoc));
  fs.writeFileSync(
    path.join(solDir, "practice-unlimited-M01.solutions.json"),
    JSON.stringify(solDoc)
  );

  const r = spawnSync("node", ["scripts/generators/render_check.mjs"], {
    cwd: ROOT,
    encoding: "utf8",
    env: {
      ...process.env,
      RENDER_CHECK_SET_DIR: setDir,
      RENDER_CHECK_SOL_DIR: solDir,
    },
  });
  fs.rmSync(tmp, { recursive: true, force: true });

  assert.equal(r.status, 1, `expected render_check to fail on broken bank:\n${r.stdout}\n${r.stderr}`);
  assert.match(r.stdout, /1 failures|render failures|FAIL/);
});

test("render_check.mjs (run directly) passes a clean bank", () => {
  // Sanity: the same direct-run path must exit 0 on an unbroken bank.
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "phase17-render-ok-"));
  const setDir = path.join(tmp, "sets");
  const solDir = path.join(tmp, "sols");
  fs.mkdirSync(setDir, { recursive: true });
  fs.mkdirSync(solDir, { recursive: true });
  fs.copyFileSync(
    path.join(ROOT, "_data/practice-sets/unlimited-M01.json"),
    path.join(setDir, "unlimited-M01.json")
  );
  fs.copyFileSync(
    path.join(ROOT, "_data/solutions/practice-unlimited-M01.solutions.json"),
    path.join(solDir, "practice-unlimited-M01.solutions.json")
  );

  const r = spawnSync("node", ["scripts/generators/render_check.mjs"], {
    cwd: ROOT,
    encoding: "utf8",
    env: {
      ...process.env,
      RENDER_CHECK_SET_DIR: setDir,
      RENDER_CHECK_SOL_DIR: solDir,
    },
  });
  fs.rmSync(tmp, { recursive: true, force: true });

  assert.equal(r.status, 0, `expected render_check to pass clean bank:\n${r.stdout}\n${r.stderr}`);
  assert.match(r.stdout, /0 failures/);
});

test("verify_bank catches a global duplicate question id across banks", { skip: !HAS_PY }, () => {
  // Two banks sharing one question id must be flagged by the global check.
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "phase17-global-"));
  const ps = path.join(tmp, "_data", "practice-sets");
  const ss = path.join(tmp, "_data", "solutions");
  fs.mkdirSync(ps, { recursive: true });
  fs.mkdirSync(ss, { recursive: true });

  const m1 = JSON.parse(
    fs.readFileSync(path.join(ROOT, "_data/practice-sets/unlimited-M01.json"), "utf8")
  );
  const m2 = JSON.parse(
    fs.readFileSync(path.join(ROOT, "_data/practice-sets/unlimited-M02.json"), "utf8")
  );
  const s1 = JSON.parse(
    fs.readFileSync(
      path.join(ROOT, "_data/solutions/practice-unlimited-M01.solutions.json"),
      "utf8"
    )
  );
  const s2 = JSON.parse(
    fs.readFileSync(
      path.join(ROOT, "_data/solutions/practice-unlimited-M02.solutions.json"),
      "utf8"
    )
  );

  const dupId = m1.questions[0].id;
  const oldId = m2.questions[0].id;
  m2.questions[0].id = dupId;
  s2.solutions[dupId] = s2.solutions[oldId];
  delete s2.solutions[oldId];

  fs.writeFileSync(path.join(ps, "unlimited-M01.json"), JSON.stringify(m1));
  fs.writeFileSync(path.join(ps, "unlimited-M02.json"), JSON.stringify(m2));
  fs.writeFileSync(path.join(ss, "practice-unlimited-M01.solutions.json"), JSON.stringify(s1));
  fs.writeFileSync(path.join(ss, "practice-unlimited-M02.solutions.json"), JSON.stringify(s2));

  // minimal manifest with just these two entries
  const manifest = {
    practiceSets: [
      { setId: "unlimited-M01", sourceType: "unlimited-unit", questionCount: m1.questionCount, maxTwelfths: m1.maxTwelfths },
      { setId: "unlimited-M02", sourceType: "unlimited-unit", questionCount: m2.questionCount, maxTwelfths: m2.maxTwelfths },
    ],
  };
  fs.writeFileSync(path.join(tmp, "_data", "manifest.json"), JSON.stringify(manifest));

  const r = spawnSync(PY, ["scripts/generators/verify_bank.py", "--all"], {
    cwd: ROOT,
    encoding: "utf8",
    env: { ...process.env, JELET_VERIFY_ROOT: tmp, JELET_VERIFY_FIXTURE: "1" },
  });
  fs.rmSync(tmp, { recursive: true, force: true });

  assert.equal(r.status, 1, `expected global dup to fail:\n${r.stdout}\n${r.stderr}`);
  assert.match(r.stdout, /GLOBAL: duplicate question id/);
});

test("verify_bank catches orphan SVGs at any depth (os.walk)", { skip: !HAS_PY }, () => {
  // A stray SVG at depth 0 or >= 2 under _data/figures/ must be flagged.
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "phase17-orphan-"));
  const figsDir = path.join(tmp, "_data", "figures");
  // depth 0
  fs.mkdirSync(figsDir, { recursive: true });
  fs.writeFileSync(path.join(figsDir, "stray_root.svg"), "<svg/>");
  // depth >= 2
  const nested = path.join(figsDir, "unlimited", "M01");
  fs.mkdirSync(nested, { recursive: true });
  fs.writeFileSync(path.join(nested, "stray_nested.svg"), "<svg/>");

  // run _check_orphan_svgs via a python driver pointing ROOT at the temp dir
  const driver = `
import sys, json
sys.path.insert(0, "scripts")
import generators.verify_bank as vb
vb.ROOT = sys.argv[1]
fails = []
vb._check_orphan_svgs([], fails)
print(json.dumps(fails))
`;
  const r = spawnSync(PY, ["-c", driver, tmp], { cwd: ROOT, encoding: "utf8" });
  fs.rmSync(tmp, { recursive: true, force: true });
  assert.equal(r.status, 0, `driver crashed:\n${r.stdout}\n${r.stderr}`);
  const fails = JSON.parse(r.stdout.trim());
  assert.ok(fails.length > 0, "expected orphan SVGs to be caught");
  const all = fails.join("\n");
  assert.match(all, /stray_root\.svg/, "depth-0 orphan not caught");
  assert.match(all, /stray_nested\.svg/, "depth-2 orphan not caught");
});
