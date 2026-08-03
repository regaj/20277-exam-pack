# 20277 Exam Pack — MkDocs Material docs site

**Date:** 2026-08-03
**Status:** Approved design, pending implementation plan

## Goal

Turn the 8 standalone Hebrew RTL study pages in
`~/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/`
into a hosted documentation site with intuitive navigation between pages:
persistent sidebar, prev/next buttons, Hebrew full-text search, mobile nav,
light/dark mode.

The source pages (read-only inputs; never modified):

| File | Content |
|---|---|
| `1_relational_algebra.html` | אלגברה רלציונית |
| `2_sql.html` | SQL |
| `3_erd.html` | ERD |
| `4_normalization.html` | נרמול |
| `5_indexes.html` | אינדקסים |
| `closure_example.html` | סגור של קבוצת תכונות — דוגמה 7.5 |
| `closure_algorithm_practice.html` | האלגוריתם לחישוב סגור — דוגמה 7.7 + תרגול |
| `canonical_cover_study.html` | כיסוי קנוני |

## Decisions made during brainstorming

- **Approach:** static-site generator (user's explicit choice over a hand-rolled
  shared-nav layer). Generator: **MkDocs Material** — built-in RTL via
  `language: he`, Hebrew-capable client-side search, sidebar/prev-next/mobile
  nav out of the box, same GitHub Pages hosting flow as nivutia.
- **Port style:** native Material look (approved) — content converted to
  Markdown with Material components, not preserved pixel-for-pixel.
- **Structure:** 5 chapters top-level, 3 supplements nested under נרמול (approved).
- **Hosting:** public repo is fine (approved).

## Repo & hosting

- New public repo `regaj/20277-exam-pack`, working copy `~/Projects/20277-exam-pack`.
- Deployed to `https://regaj.github.io/20277-exam-pack/` with the standard
  Material GitHub Actions workflow (build on push to `main`, publish to Pages).
- iCloud originals stay untouched as backup/reference.

## Site structure

Sidebar order (drives prev/next):

1. **בית** — `index.md`: course dashboard with chapter cards
2. **1 · אלגברה רלציונית** — `01-relational-algebra.md`
3. **2 · SQL** — `02-sql.md`
4. **3 · ERD** — `03-erd.md`
5. **4 · נרמול** — section:
   - `04-normalization.md` (section index page)
   - `04a-closure-example.md` — סגור, דוגמה 7.5
   - `04b-closure-algorithm.md` — אלגוריתם הסגור, 7.7 + תרגול
   - `04c-canonical-cover.md` — כיסוי קנוני
6. **5 · אינדקסים** — `05-indexes.md`
7. **דף מרוכז** — `cheatsheet.md` (extra, see below)
8. **כל התרגילים** — `exercises.md` (extra, see below)

## Content port rules

Applied uniformly to all 8 pages:

- HTML body → Markdown. Headings map 1:1 (`h2` → `##`, `h3` → `###`).
- Colored boxes → admonitions: `.box.blue` → `note`, `.box.green` → `success`,
  `.box.warn` → `warning`, `.box.purple` → `abstract`. Box `h3` becomes the
  admonition title.
- Collapsible `details` blocks (רמז / פתרון / חשיבה) → `???` collapsible
  admonitions: hint → `??? tip`, solution → `??? success`, think → `??? question`.
- Exercise cards (`.ex`) → `### תרגיל N` headings with the difficulty label,
  each with a stable anchor (used by the exercises index).
- Tables stay tables (Markdown where trivial, raw HTML where colspan/layout needs it).
- LTR expression chips (`.expr`) → inline code / fenced blocks, plus one CSS rule
  in `extra.css`: `code { direction: ltr; unicode-bidi: isolate; }` (and a
  block-level variant) so formulas like `π_{name}(σ_{age>30}(Emp))` never
  scramble inside RTL text. Symbols are Unicode (σ, π, ⋈, ÷) — no MathJax needed.
- Each page's hand-made in-page TOC (`.nav` block) is **dropped** — Material's
  automatic per-page TOC replaces it.
- `mkdocs.yml`: `theme: material`, `language: he`, light/dark palette toggle,
  `navigation.instant`, `navigation.top`, `navigation.indexes` (makes the נרמול
  section header itself open `04-normalization.md`), `search.highlight`,
  `content.code.copy`.

## Extras (user: "if there's more stuff that can be added go for it")

- **`cheatsheet.md` — דף מרוכז:** condensed one-page reference of all operators,
  normal-form rules, and algorithms across the 5 chapters, each item linking to
  its full section.
- **`exercises.md` — כל התרגילים:** index of every exercise on the site, grouped
  by chapter with difficulty labels, each linking to the exercise's anchor.
- Built-in Material hotkeys documented on the index page (`/` focuses search).

Explicitly deferred (flagged to user): PDF/print export (RTL PDF pain),
progress-tracking checkboxes (fragile theme hack).

## Error handling / edge cases

- RTL/LTR mixing is the main hazard — every formula, SQL snippet, and file name
  must sit in a `code`/`pre` context covered by the LTR isolation CSS.
- `mkdocs build --strict` gates the build: any broken internal link fails CI.
- Search: verify Hebrew queries return results (Material's default tokenizer
  handles Hebrew; if quality is poor, configure `search` plugin `separator`).

## Verification (self-verify rule: never ship on faith)

1. `mkdocs build --strict` passes.
2. **Content-completeness diff:** script extracts visible text from each original
   HTML and from each built page; normalized diff must show no lost content
   (exercises, solutions, hints included — collapsed blocks count).
3. Local serve → rendered PNG screenshots of every page at desktop + mobile
   widths, light + dark, reviewed by me (Claude) before deploy.
4. After deploy: fetch live URL, screenshot again, run a Hebrew search query
   and confirm results, click prev/next across the whole chapter sequence.
