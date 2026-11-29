#!/usr/bin/env node
/**
 * render_check.mjs — Phase 17 QA harness · KaTeX render gate for unlimited banks.
 * -----------------------------------------------------------------------------
 * Renders every LaTeX string emitted by the Phase 15 generators through the
 * vendored offline KaTeX bundle (`assets/vendor/katex/katex.mjs`) with
 * `throwOnError: true`, exactly as the browser would parse it:
 *
 *   - `stemLatex` of every question
 *   - `options[i].latex` of every option
 *   - solution `conceptSummary` and every `steps[i].bodyLatex`
 *
 * Math segments are extracted with the same `$...$` / `$$...$$` tokenizer the
 * app uses (`assets/js/core/math.js`); only math segments are handed to KaTeX,
 * so prose is never mis-parsed. A string with no math passes trivially.
 *
 * Exit code 0 when every string parses; 1 on any failure (with per-file counts).
 */

import { readFile, readdir } from "node:fs/promises";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(__dirname, "..", "..");

const katex = (await import(join(ROOT, "assets/vendor/katex/katex.mjs"))).default;

// Same tokenizer as assets/js/core/math.js renderLatex():
//   $$...$$ -> display block (displayMode: true)
//   $...$   -> inline span  (displayMode: false)
const MATH_RE = /\$\$([\s\S]+?)\$\$|\$((?:\\.|[^$\\])+)\$/g;

/**
 * Tokenize a mixed prose+math string exactly like math.js renderLatex.
 * Returns { segments: [{expr, display}], strayDollar: bool }.
 *
 * Escaped `\$` is masked (length-preserving) so it is never treated as a
 * delimiter. strayDollar is true when any unescaped `$` remains outside a
 * matched math token — the visible raw-$ text the browser would render.
 */
function tokenizeMath(str) {
  // Mask escaped dollars (2 code units -> 2 private-use code units) so their
  // `$` is never matched as a delimiter; length is preserved for index math.
  const masked = str.replace(/\\\$/g, "");
  const segments = [];
  const re = new RegExp(MATH_RE.source, "g");
  let m;
  let prev = 0;
  let stray = false;
  while ((m = re.exec(masked)) !== null) {
    const gap = masked.slice(prev, m.index);
    if (gap.includes("$")) stray = true;
    // restore escaped dollars in the matched content for rendering
    const expr = (m[1] !== undefined ? m[1] : m[2]).replace(//g, "\\$");
    segments.push({ expr, display: m[1] !== undefined });
    prev = re.lastIndex;
  }
  const tail = masked.slice(prev);
  if (tail.includes("$")) stray = true;
  return { segments, strayDollar: stray };
}

/** Render one latex string; return an error message or null. */
function renderError(latex) {
  const { segments, strayDollar } = tokenizeMath(latex);
  if (strayDollar) {
    return `stray unescaped '$' outside math delimiters in ${JSON.stringify(latex)}`;
  }
  for (const seg of segments) {
    try {
      katex.renderToString(seg.expr, {
        displayMode: seg.display,
        throwOnError: true,
        strict: false,
        trust: false,
      });
    } catch (e) {
      return `KaTeX parse error in ${JSON.stringify(latex)}: ${e.message}`;
    }
  }
  return null;
}

// Allow tests to point the gate at a temp dir (env override); defaults to the
// real bank directories.
const SET_DIR = process.env.RENDER_CHECK_SET_DIR
  ? resolve(process.env.RENDER_CHECK_SET_DIR)
  : join(ROOT, "_data", "practice-sets");
const SOL_DIR = process.env.RENDER_CHECK_SOL_DIR
  ? resolve(process.env.RENDER_CHECK_SOL_DIR)
  : join(ROOT, "_data", "solutions");

async function main() {
  const files = (await readdir(SET_DIR))
    .filter((f) => f.endsWith(".json"))
    .sort();

  let totalStrings = 0;
  let totalFailures = 0;
  const failedFiles = [];

  for (const fn of files) {
    const setDoc = JSON.parse(await readFile(join(SET_DIR, fn), "utf8"));
    const sid = setDoc.setId;
    const solPath = join(SOL_DIR, `practice-${sid}.solutions.json`);
    const solDoc = JSON.parse(await readFile(solPath, "utf8"));
    const solutions = solDoc.solutions || {};

    const fails = [];
    let n = 0;

    for (const q of setDoc.questions || []) {
      const where = `${sid} · ${q.id}`;
      n += 1;
      let err = renderError(q.stemLatex || "");
      if (err) fails.push(`${where} stem: ${err}`);
      for (const o of q.options || []) {
        err = renderError(o.latex || "");
        if (err) fails.push(`${where} option ${o.id}: ${err}`);
      }
      const sol = solutions[q.id];
      if (sol) {
        err = renderError(sol.conceptSummary || "");
        if (err) fails.push(`${where} conceptSummary: ${err}`);
        for (const st of sol.steps || []) {
          err = renderError(st.bodyLatex || "");
          if (err) fails.push(`${where} step ${st.stepNumber}: ${err}`);
        }
      }
    }

    totalStrings += n;
    if (fails.length) {
      totalFailures += fails.length;
      failedFiles.push(sid);
      console.log(`[FAIL] ${fn}  (${n} questions, ${fails.length} render failures)`);
      for (const f of fails) console.log("      ", f);
    } else {
      console.log(`[ok]   ${fn}  (${n} questions)`);
    }
  }

  console.log(
    `\nRender-checked ${files.length} practice-set files, ${totalStrings} questions, ${totalFailures} failures.`
  );
  return totalFailures === 0 ? 0 : 1;
}

main().then((code) => process.exit(code)).catch((e) => {
  console.error("render_check.mjs crashed:", e);
  process.exit(1);
});
