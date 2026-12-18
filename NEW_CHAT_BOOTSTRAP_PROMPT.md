# Copy-Paste Bootstrap Prompt for Your New Coding Chat

Turn **Google Drive** ON in your new chat, then paste the block below as your **very first message**:

---

```markdown
Model request: I want a thinking (reasoning) model for this chat.
NOTICE (model): If this chat shows no thinking/reasoning model option, the
request above was placed in the prompt instead. Prompt requests are
best-effort, not guaranteed. If output seems shallow, stop, start a fresh
chat with the thinking option enabled, and re-paste — never continue a
weak chat and treat its output as final.

Time watchdog (AGENTS §6.2): note this chat's start time now; if it passes
45 minutes, compose and send ONE email via the connected Gmail to
chakraborttypabi2772006@gmail.com — subject "[Jelet] chat over 45 min —
<what this chat is>", body: what's done, what's in flight, what's next,
where to resume. Pre-authorized by AGENTS §6.2 — not a GATE; once per chat;
then continue.

Connect to my Google Drive and load our **JELET Study Hub (v3)** master vault inside folder **`JELET_2028_Master_Vault`** (Drive Folder ID: `1m-6gw0iBKw70uY6NayiBtl1Bld6lYFlt`).

### STEP 0 (MANDATORY FIRST WORK BEFORE WRITING ANY CODE)
1. **Materialize a 100% Complete Local Copy of All Docs & UI References First:**
   - Download/read EVERY Markdown specification file inside `00_v3_Blueprint_and_UI_Refs/` (`1U68IB2ZMpl_rWAqN37rXa2SChT1XZDLB`) into the repository (`README.md`, `AGENTS.md`, `prompt.md`, and `docs/01` through `07`).
   - Download EVERY file inside `00_v3_Blueprint_and_UI_Refs/ui-v3-references/` (`1ZCNPK3lhfb-HhpSytiaj2S_2n-hvl08-`) into `docs/references/` (`docs/references/UI-REFERENCE-PROMPTS.md`, `docs/references/ui-v3/README.md`, and all **13 UI PNGs `01`–`13`**).
2. **Create `.gitignore` & Enforce the Zero-Copyright GitHub Law:**
   - **NO COPYRIGHTED MATERIAL MAY EVER GO TO GITHUB.** Never copy, commit, or deploy ANY file from `05_Reference_Books_PRIVATE_NO_GITHUB/` (`1Jsb15vIqetNmWuoWf3lI2bZ07yraycb7` — `BS_Grewal`, `HC_Verma`, `Jain_and_Jain`, `VK_Mehta`, `Allen`, `NCERT` `.zip`s, or `05E` guidebooks), nor raw `.pdf`/`.epub` files from `01`–`04`, into the tracked repository.
   - Immediately create `.gitignore` blocking `*.pdf`, `*.epub`, `*.zip`, `*.7z`, `.cache/`, and `private_refs/`. Whenever you inspect official WBJEEB PDFs (`01`–`03`) or reference books (`05`), stage them strictly inside untracked `.cache/` and author 100% original prose, worked examples, and vector SVGs.

### STEP 1 — Non-Negotiable Architecture Rules (Read `AGENTS.md` in Full)
- **Phone-First Modern Web PWA (`360px–430px` primary, `min-width` progressive enhancement only):** Base CSS targets phones first (`100dvh`, `48px+` thumb targets, 5-tab bottom bar, `82dvh` slide-up OMR & CodeC AI bottom sheets, AMOLED Dark Mode `#070C0C` — Screens `01`–`07` & `11`–`13`), scaling up cleanly to Desktop (`08`–`10`).
- **100% Accuracy + Extensible Two-Tier Question Bank:** Strictly `2022–2026` Paper-I (`100/100` markable Qs per paper in `_data/papers/`, `0` missing SVG diagrams, `0` accuracy disclaimers, exact `1/12`-mark integer `twelfths` math, verbatim 42-unit syllabus `M01–E08`). Build first-class support for modular **Extra Practice Question Sets (`_data/practice-sets/*.json`, `sourceType: "curated-practice"`)** cleanly separated from Official PYQs so unlimited SymPy-verified Booster & Mock sets can be added progressively. Do NOT invent MCQ options for `2026` from the solutions-only sheet (`07-JELET-2026-FORENSIC-AUDIT.md`).
- **Curated YouTube Video Learning (`videoLectures[]`):** Every unit workbook supports curated Bengali/English YouTube lectures via a privacy-safe click-to-load `youtube-nocookie.com` facade + `Open in YouTube App` deep-link + local `Watched ✔` tracking + graceful offline fallback (`0` auto-loaded iframes).
- **CodeC-Style BYOK AI Tutor:** Isolated `jelet_ai_vault_v1` key store, one-time `"Before you ask"` consent, byte-exact `"Check prompt before sending"` preview, grounded official-key injection.

### STEP 2 — Execute Phase 01
First verify that all `11` Markdown specs + `13` UI PNGs + `.gitignore` are in place (`Step 0`), then execute **Phase 01: Phone-First Tokens, App Shell & IndexedDB Core** from `docs/05-PHASE-ROADMAP-AND-GATES.md` and pass all verification gates.
```
