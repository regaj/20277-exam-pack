# LaTeX math rendering + source typo fix

**Date:** 2026-08-04
**Status:** Approved design, pending implementation plan

## Goal

Render the site's algebra-like notation as real math (KaTeX) instead of code
chips, per the user's "convert relational algebra to LaTeX where possible" —
scoped by the user to **all algebra-like notation** with **maximal conversion**
(identifiers and Hebrew literals included). Plus one ride-along: fix the
`עכשiו` typo (Latin i) in the iCloud source and re-port it.

## Decisions made during brainstorming

- **Engine:** KaTeX via `pymdownx.arithmatex` (generic mode). Chosen over
  MathJax for speed (125+ formulas on chapter 1 alone) and over build-time
  rendering for simplicity. Engine swap later is config-only.
- **Scope (user choice "all algebra-like notation"):** full conversion on
  chapter 1, chapter 4, supplements 04a/04b/04c, and the cheat sheet;
  chapter 3 selectively (attribute sets, keys, schema signatures where
  formula-like). Chapter 2 (SQL code) and chapter 5 (B⁺-tree ASCII diagrams,
  storage params) are NOT algebra — untouched.
- **Policy (user choice "convert everything"):** bare identifiers and
  Hebrew-literal expressions convert too (`\text{emp}`, `\text{עץ פרי}`).
- KaTeX **vendored** (pinned release under `content/assets/katex/`) — the site
  keeps zero external dependencies.

## Typo fix (independent task)

`~/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/canonical_cover_study.html`
contains `עכשiו` (Latin "i"). Fix to `עכשיו` in the SOURCE (explicit user
instruction — the read-only convention is lifted for this one edit), then
update the same word in `content/04c-canonical-cover.md` so the completeness
checker stays green. No other source edits.

## Math infrastructure

- `mkdocs.yml`: add `pymdownx.arithmatex` with `generic: true` to
  `markdown_extensions`; add KaTeX CSS to `extra_css`, KaTeX JS + auto-render
  + init script to `extra_javascript`.
- Vendor KaTeX (pinned version, e.g. 0.16.x): `katex.min.css`, `katex.min.js`,
  `auto-render.min.js`, `fonts/` → `content/assets/katex/`.
- Init script `content/assets/katex-init.js` (Material recipe): on
  `document$` subscription, `renderMathInElement(document.body, …)` with
  delimiters `\(`/`\)` and `\[`/`\]` (arithmatex generic output), and
  `strict: "ignore"` so Hebrew inside `\text{}` renders without warnings.
- RTL: KaTeX's own CSS renders output LTR-isolated; no extra handling
  expected. If baseline/direction issues appear in verification, add a scoped
  rule to `content/assets/extra.css`.

## Conversion rules (the LaTeX style guide)

- Inline expression (backtick code from the original `.expr` spans) → `$...$`.
- Pure-formula fenced blocks (from `.expr.big`) → `$$...$$` display math;
  multi-line derivations may use `\begin{aligned}`.
- Fenced blocks that are worked runs with Hebrew step-comments, ASCII
  layouts, or schema dumps used as layout stay fenced code — NOT converted.
- Symbol map: `σ_x(R)` → `\sigma_{x}(R)`; `π` → `\pi`; `⋈` → `\bowtie`
  (condition joins `\bowtie_{cond}`); `ρ_S(R)` → `\rho_S(R)`; `÷` → `\div`;
  `∪ ∩ − ×` → `\cup \cap - \times`; `∧ ∨ ¬` → `\land \lor \neg`;
  FD arrow `→` → `\to`; `⊆` → `\subseteq`; `∈` → `\in`; `X⁺`/`F⁺` → `X^+`/`F^+`;
  `A₁,…,Aₖ` → `A_1,\dots,A_k`; sets `{A,B}` → `\{A,B\}`.
- Multi-letter relation/attribute names → `\text{emp}`; single letters stay
  math italic (`R`, `S`, `X`).
- String literals keep quotes, content in `\text{}`: `'Sales'` →
  `\text{'Sales'}`; Hebrew literals `\text{עץ פרי}`.
- Text is otherwise VERBATIM — conversion changes markup only, never the
  Hebrew prose.

## Checker adaptation

`tools/check_content.py` gains a `--math` flag for converted pages:

- Original side: contents of `class="expr"`/`class="expr big"` (and
  `exprcell`) spans stripped to a space.
- Built side: `class="arithmatex"` spans and `code`/`pre` contents stripped
  to a space.
- Result: every Hebrew prose chunk around formulas is still verified
  end-to-end; expression internals are exempt (they no longer text-match by
  design).
- **Count parity:** in `--math` mode the checker also compares
  (original expr-span count) vs (built arithmatex + code-span count) and
  fails on mismatch — no expression can silently vanish.
- Unit tests: fixture pair exercising both stripping symmetry and a
  deliberately-dropped expression caught by parity.
- Untouched pages (02, 05) keep the original strict mode; every page with at
  least one converted expression (01, 03, 04, 04a, 04b, 04c) uses `--math`
  from now on.

## Verification

1. `mkdocs build --strict` clean; all unit tests pass.
2. Checker: `--math` green on every converted page; original mode green on
   untouched pages; parity counts reported per page.
3. Rendered screenshots (light+dark) of every converted page: no KaTeX red
   error boxes, Hebrew-in-math cases (`\text{עץ פרי}`) render correctly,
   inline math sits on the text baseline in RTL sentences, display math
   centers. Browser console shows no KaTeX errors.
4. Deploy via existing CI; live re-verification (spot screenshots + one
   converted page's math span count).
