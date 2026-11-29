/**
 * ai-twist.js — Phase 16 · BYOK "AI Twist" stem rephrase (display-only)
 * -------------------------------------------------------------------
 * Rephrases a question's stem via the governed BYOK AI request while injecting
 * the SymPy-verified question + solution as IMMUTABLE ground truth, so the model
 * can never contradict the key (AGENTS §4.3 Ground-Truth Lock).
 *
 * The rephrase is a DISPLAY-ONLY transform: it never writes back to the bank,
 * never changes `options`, `key.correct`, or `sourceType`, and never affects
 * scoring. On any failure (no key, rate-limit, abort, network) it returns null
 * and the caller falls back to the original stem.
 */

import {
  readAiVault,
  buildGroundTruthSystemPrompt,
  buildAiRequestPayload,
  withAiRequestKey,
  WELCOME_VERSION,
} from "./ai-vault.js";
import { sendGovernedAiRequest } from "./ai-governor-runtime.js";
import katex from "../../vendor/katex/katex.mjs";

/**
 * True when a BYOK vault with an unlocked API key is configured AND the user has
 * accepted the current "Before you ask" welcome version (AGENTS §4.3).
 */
export function isAiTwistAvailable() {
  try {
    const vault = readAiVault();
    if (!vault || !vault.apiKey || !String(vault.apiKey).trim()) return false;
    if (vault.keyLocked) return false;
    if (Number(vault.acceptedWelcomeVersion || 0) < WELCOME_VERSION) return false;
    return true;
  } catch {
    return false;
  }
}

/**
 * True when AI Twist may auto-send a background rephrase. Requires an unlocked
 * key + accepted welcome (isAiTwistAvailable) AND the user has NOT enabled
 * mandatory prompt-preview-before-send (vault.previewPrompt). When preview is
 * required, the caller must not transmit silently — it shows the original stem
 * and a notice instead (AGENTS.md §4.3).
 */
export function isAiTwistAutoSend() {
  try {
    const vault = readAiVault();
    if (!isAiTwistAvailable()) return false;
    if (vault && vault.previewPrompt) return false;
    return true;
  } catch {
    return false;
  }
}

/** Sentinel text some providers return when the completion is empty. */
const EMPTY_SENTINELS = new Set([
  "no response text returned.",
  "no response.",
  "(no response)",
  "error: no response",
]);

/**
 * Rephrase a question's stem for exam-variety, ground-locked to the verified
 * answer. Returns the rephrased stem LaTeX string, or null on any failure.
 *
 * @param {object} question  the verified question (stemLatex, options, key, …)
 * @param {object|null} solution  the companion worked solution (or null)
 * @param {object} [opts]  { signal }
 * @returns {Promise<string|null>}
 */
export async function rephraseStem(question, solution, { signal } = {}) {
  if (!question) return null;
  let vault;
  try {
    vault = readAiVault();
  } catch {
    return null;
  }
  // Governance gate (AGENTS §4.3): unlocked BYOK key + accepted welcome version.
  if (!vault || !vault.apiKey || !String(vault.apiKey).trim()) return null;
  if (vault.keyLocked) return null;
  if (Number(vault.acceptedWelcomeVersion || 0) < WELCOME_VERSION) return null;
  // Honor mandatory prompt-preview-before-send: never transmit silently when the
  // user has enabled preview — the caller must present the prompt first.
  if (vault.previewPrompt) return null;

  const sysPrompt = buildGroundTruthSystemPrompt({
    question,
    solution,
    origin: "Unlimited Unit Practice (AI Twist)",
    languageMode: "English",
  });

  const userMessage = [
    "Rewrite ONLY the wording of the question stem above for exam-variety practice.",
    "Keep every number, symbol, unit, option letter, and math expression byte-identical.",
    "Do NOT change the options or the correct answer in any way.",
    "Return the rewritten stem as normal mixed English prose with inline $...$ math",
    "expressions exactly as the original — do NOT wrap the whole sentence in a single",
    "$...$ math span, do NOT add commentary, and keep all original math delimiters.",
  ].join("\n");

  // Try the active key first, then any other stored key for the same provider.
  const candidates = (vault.vaultKeys || []).filter(
    (k) => k.provider === vault.provider && k.secret
  );
  const activeKey =
    candidates.find((k) => k.secret === vault.apiKey) || candidates[0];
  const tried = new Set(activeKey ? [activeKey.id] : []);

  const makeReq = (keySecret) =>
    buildAiRequestPayload({
      vault: { ...vault, apiKey: keySecret || vault.apiKey },
      systemPrompt: sysPrompt,
      history: [],
      userMessage,
      stream: true,
    });

  try {
    const result = await sendGovernedAiRequest({
      request: makeReq(activeKey?.secret || vault.apiKey),
      signal,
      onKeyFailure: (failedRequest) => {
        if (vault.keyModes?.[vault.provider] === "manual") return null;
        const next = candidates.find((k) => !tried.has(k.id));
        if (!next) return null;
        tried.add(next.id);
        return { request: withAiRequestKey(failedRequest, next.secret), label: next.label };
      },
    });
    const text = (result && result.text) ? String(result.text) : "";
    const cleaned = cleanRephrase(text, question.stemLatex);
    return cleaned || null;
  } catch {
    // Any failure → graceful fallback to the original stem.
    return null;
  }
}

/**
 * Strip markdown code fences (```lang ... ```) that LLMs often wrap around
 * math responses — they are not part of the stem and would break rendering.
 */
function _stripFences(s) {
  return s
    .replace(/```[a-zA-Z0-9_+-]*\r?\n?/g, "")
    .replace(/```/g, "")
    .trim();
}

/** True when `inner` (a math span's content, no $ delimiters) renders in KaTeX. */
function _validMath(inner) {
  try {
    katex.renderToString(inner, { throwOnError: true, displayMode: false });
    return true;
  } catch {
    return false;
  }
}

/**
 * Validate and clean a model-returned rephrased stem.
 *
 * The repository stem format is mixed English prose with inline `$...$` math
 * spans (and occasionally display `$$...$$`). We must NOT extract only the
 * first `$...$` span, and we must NOT wrap a bare English sentence in math mode.
 *
 * This function:
 *   - strips markdown code fences,
 *   - parses `$...$` / `$$...$$` delimiter pairs properly (rejecting mismatched
 *     or unbalanced pairs),
 *   - validates EVERY extracted math span with KaTeX (throwOnError) so broken
 *     LaTeX never reaches the runner,
 *   - rejects a whole-stem `$...$` / `$$...$$` prose wrap,
 *   - returns the full mixed-prose string, or null on empty / sentinel / invalid.
 */
/**
 * Extract maximal digit sequences from a stem (e.g. "10", "8", "3" from
 * "$10^8$" or "1","2" from "\\frac{1}{2}"). Used for the ground-truth
 * numeric-lock: a rephrase must preserve every original number.
 */
function _numericTokens(s) {
  const tokens = new Set();
  const re = /\d+/g;
  let m;
  while ((m = re.exec(s)) !== null) tokens.add(m[0]);
  return tokens;
}

/**
 * Validate and clean a model-returned rephrased stem.
 *
 * The repository stem format is mixed English prose with inline `$...$` math
 * spans (and occasionally display `$$...$$`). We must NOT extract only the
 * first `$...$` span, and we must NOT wrap a bare English sentence in math mode.
 *
 * When `originalStem` is supplied (AGENTS.md §4.3 ground-truth lock), every
 * numeric token in the original must survive verbatim in the output, and the
 * output must retain real alphabetic prose outside the math spans.
 *
 * Returns the cleaned stem string, or null on empty / sentinel / invalid /
 * numeric-lock violation so the caller falls back to the original stem.
 */
export function cleanRephrase(text, originalStem) {
  if (!text) return null;
  let s = String(text).trim();
  if (!s) return null;
  if (EMPTY_SENTINELS.has(s.toLowerCase())) return null;
  s = _stripFences(s);
  if (!s) return null;
  if (EMPTY_SENTINELS.has(s.toLowerCase())) return null;

  // Tokenize into prose / math segments, validating each math span as we go.
  const segments = [];
  let prose = "";
  let i = 0;
  while (i < s.length) {
    if (s[i] === "$") {
      if (s[i + 1] === "$") {
        // display math $$...$$
        const end = s.indexOf("$$", i + 2);
        if (end === -1) return null; // unmatched $$
        const inner = s.slice(i + 2, end);
        if (!_validMath(inner)) return null;
        if (prose) {
          segments.push({ type: "prose", text: prose });
          prose = "";
        }
        segments.push({ type: "math", text: inner, display: true });
        i = end + 2;
      } else {
        // inline math $...$
        const end = s.indexOf("$", i + 1);
        if (end === -1) return null; // unmatched $
        const inner = s.slice(i + 1, end);
        if (!_validMath(inner)) return null;
        if (prose) {
          segments.push({ type: "prose", text: prose });
          prose = "";
        }
        segments.push({ type: "math", text: inner, display: false });
        i = end + 1;
      }
    } else {
      prose += s[i];
      i += 1;
    }
  }
  if (prose) segments.push({ type: "prose", text: prose });

  // Ground-truth numeric lock: every number in the original stem must survive.
  // This runs BEFORE any early return so it guards the bare-prose (no-math)
  // branch too — a math-free rephrase that drops or alters original numbers
  // must be rejected (AGENTS.md §4.3 Ground-Truth Lock).
  if (originalStem) {
    const tokens = _numericTokens(String(originalStem));
    for (const tok of tokens) {
      if (!s.includes(tok)) return null;
    }
  }

  const mathSegs = segments.filter((seg) => seg.type === "math");
  if (mathSegs.length === 0) {
    // Bare prose with no math: keep it only if it is short and stem-like.
    if (s.length > 0 && s.length < 4000) return s;
    return null;
  }
  // Reject a single math span that wraps essentially the whole output: the
  // prose outside it must contain real alphabetic text (guards against a
  // whole-stem $$...$$ wrap with only trailing punctuation, e.g. "$$What is x?$$.").
  const proseAlpha = segments
    .filter((seg) => seg.type === "prose")
    .map((seg) => seg.text.replace(/[^A-Za-z]/g, ""))
    .join("");
  if (mathSegs.length === 1 && proseAlpha.length < 3) return null;

  // Reconstruct the full mixed text (prose + all validated math spans).
  const out = segments
    .map((seg) =>
      seg.type === "math"
        ? seg.display
          ? `$$${seg.text}$$`
          : `$${seg.text}$`
        : seg.text
    )
    .join("");
  if (out.length > 8000) return null;
  return out;
}
