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
    const cleaned = cleanRephrase(text);
    return cleaned || null;
  } catch {
    // Any failure → graceful fallback to the original stem.
    return null;
  }
}

/**
 * Validate and clean a model-returned rephrased stem.
 *
 * The repository stem format is mixed English prose with inline `$...$` math
 * spans. We must NOT extract only the first `$...$` span (that would drop all
 * surrounding prose and every later math expression, making the question
 * unsolvable), and we must NOT wrap a bare English sentence in a single `$...$`
 * math span (that feeds prose into KaTeX math mode, stripping spaces).
 *
 * Returns the cleaned stem string, or null on empty / sentinel / unbalanced
 * delimiters so the caller falls back to the original stem.
 */
export function cleanRephrase(text) {
  if (!text) return null;
  const trimmed = String(text).trim();
  if (!trimmed) return null;
  // Provider sentinel for an empty completion — fall back, never overwrite.
  if (EMPTY_SENTINELS.has(trimmed.toLowerCase())) return null;

  // Reject outputs that are nothing but a single $...$ wrapper around prose:
  // a stem must contain prose outside math, so the count of $ must be even and
  // >= 2, and there must be non-math text. A lone $...$ span with no other
  // delimiters is treated as a malformed wrap.
  const dollarCount = (trimmed.match(/\$/g) || []).length;
  if (dollarCount === 0) {
    // Bare prose with no math: keep it only if it is short and stem-like.
    if (trimmed.length > 0 && trimmed.length < 4000) return trimmed;
    return null;
  }
  if (dollarCount % 2 !== 0) {
    // Unbalanced math delimiters — unsafe to render.
    return null;
  }
  // A lone single $...$ wrapper around the whole output is the model wrapping a
  // bare sentence in math mode — reject it rather than feeding prose to KaTeX.
  if (dollarCount === 2 && /^\$[^$]+\$$/.test(trimmed)) {
    return null;
  }
  // Otherwise preserve the FULL mixed text (prose + all inline math spans).
  if (trimmed.length > 8000) return null;
  return trimmed;
}
