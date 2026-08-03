# 20277 Exam Pack Docs Site Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Port 8 standalone Hebrew RTL HTML study pages (Open University course 20277, Databases) into an MkDocs Material site with sidebar/prev-next/search navigation, hosted at regaj.github.io/20277-exam-pack.

**Architecture:** Static MkDocs Material site. Source content dir is `content/` (NOT `docs/` — that holds superpowers specs/plans). Each source HTML page becomes one Markdown page using native Material components (admonitions, collapsible blocks). A Python checker script guarantees no content is lost in the port. GitHub Actions deploys to the `gh-pages` branch on push to `main`.

**Tech Stack:** MkDocs Material (Python, installed via `uv` venv), pymdown-extensions, GitHub Pages + Actions, `gh` CLI.

## Global Constraints

- Repo: `~/Projects/20277-exam-pack`, public GitHub repo `regaj/20277-exam-pack`.
- Source pages: `~/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/*.html` — **READ-ONLY. Never modify, move, or delete them.**
- All site UI and content is Hebrew RTL (`theme.language: he`). Formulas/SQL are LTR inside code spans.
- Python env: `.venv/` in repo root, created with `uv venv .venv --python 3.12`; run tools as `.venv/bin/mkdocs`, `.venv/bin/python`. `.venv/` and `site/` are git-ignored.
- Every build check is `.venv/bin/mkdocs build --strict` from the repo root — warnings (broken links/anchors) are errors.
- Commit after every task. Commit messages end with `Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>`.

### Conversion rules (used by Tasks 3–10)

1. **Text is ported VERBATIM.** Never rewrite, summarize, or "improve" the Hebrew. Keep emoji and symbols.
2. Headings: page `<h1>` → `# `, `<h2>` → `## `, `<h3>` (outside boxes) → `### `. The `<p class="sub">` subtitle right under h1 becomes a plain paragraph.
3. The old in-page TOC — `<div class="nav">…</div>` — is **dropped** (Material's auto-TOC replaces it).
4. Colored boxes → admonitions, body indented 4 spaces, box `<h3>` text becomes the quoted title (omit title if no h3):
   - `.box.blue` → `!!! note "<h3 text>"`
   - `.box.green` → `!!! success "<h3 text>"`
   - `.box.warn` → `!!! warning "<h3 text>"`
   - `.box.purple` → `!!! abstract "<h3 text>"`
5. Collapsibles → `???` admonitions, body indented 4 spaces:
   - `<details class="hint"><summary>רמז</summary>` → `??? tip "רמז"`
   - `<details><summary>פתרון</summary>` → `??? success "פתרון"`
   - `<details class="think"><summary>שאלה למחשבה: X</summary>` → `??? question "שאלה למחשבה: X"`
6. Exercise cards `.ex`: `<span class="num">N</span><span class="level">L</span>` →

   ```markdown
   ### תרגיל N { #exN }

   *L*
   ```

   (e.g. `### תרגיל 1 { #ex1 }` then `*קל · σ + π*`). Card contents follow rules 4–5, but **not nested** — exercises are page sections, their hint/solution `???` blocks are top-level.
7. Expressions: inline `.expr` → inline backtick code; `.expr.big` → fenced block (` ```text `, or ` ```sql ` when the content is SQL). `<sub>x</sub>` inside expressions → `_x` (so `π<sub>ename</sub>( σ<sub>dept='Sales'</sub>(emp) )` → `` `π_ename( σ_dept='Sales'(emp) )` ``).
8. Tables: Markdown tables when uniform grid; keep raw HTML `<table>` (allowed via `md_in_html`) when they use colspan/nested markup.
9. `<strong>`/`<b>` → `**bold**`, `<em>` → `*italic*`. `.res` (result emphasis) → just bold.
10. Worked example — this source:

    ```html
    <div class="ex">
      <p><span class="num">1</span><span class="level">קל · σ + π</span></p>
      <p>מצא את שמות העובדים במחלקה <span class="expr">'Sales'</span>.</p>
      <details class="hint"><summary>רמז</summary><p>קודם בחירת השורות (σ) על המחלקה, ואז הטלה (π) על השם.</p></details>
      <details><summary>פתרון</summary><p class="res"><span class="expr">π<sub>ename</sub>( σ<sub>dept='Sales'</sub>(emp) )</span></p></details>
    </div>
    ```

    becomes:

    ```markdown
    ### תרגיל 1 { #ex1 }

    *קל · σ + π*

    מצא את שמות העובדים במחלקה `'Sales'`.

    ??? tip "רמז"

        קודם בחירת השורות (σ) על המחלקה, ואז הטלה (π) על השם.

    ??? success "פתרון"

        **`π_ename( σ_dept='Sales'(emp) )`**
    ```

### File structure

```
~/Projects/20277-exam-pack/
├── mkdocs.yml                     # site config + nav (grows task by task)
├── requirements.txt
├── .gitignore
├── .github/workflows/deploy.yml   # Task 15
├── content/                       # MkDocs docs_dir
│   ├── index.md                   # stub in Task 1, dashboard in Task 11
│   ├── assets/extra.css           # LTR code isolation
│   ├── 01-relational-algebra.md   # Task 3
│   ├── 02-sql.md                  # Task 4
│   ├── 03-erd.md                  # Task 5
│   ├── 04-normalization.md        # Task 6 (section index)
│   ├── 04a-closure-example.md     # Task 7
│   ├── 04b-closure-algorithm.md   # Task 8
│   ├── 04c-canonical-cover.md     # Task 9
│   ├── 05-indexes.md              # Task 10
│   ├── cheatsheet.md              # Task 12
│   └── exercises.md               # Task 13
├── tools/
│   ├── check_content.py           # Task 2
│   └── test_check_content.py      # Task 2
└── docs/superpowers/              # specs & plans (NOT part of site)
```

---

### Task 1: Repo scaffold + MkDocs toolchain

**Files:**
- Create: `.gitignore`, `requirements.txt`, `mkdocs.yml`, `content/index.md` (stub), `content/assets/extra.css`

**Interfaces:**
- Produces: working `mkdocs build --strict`; `mkdocs.yml` whose `nav:` later tasks append to; `extra.css` LTR rules all ported pages rely on.

- [ ] **Step 1: Create env + files**

`.gitignore`:

```
.venv/
site/
.DS_Store
```

`requirements.txt`:

```
mkdocs-material>=9.5
```

`mkdocs.yml`:

```yaml
site_name: "20277 · מסדי נתונים — ערכת מבחן"
site_url: https://regaj.github.io/20277-exam-pack/
repo_url: https://github.com/regaj/20277-exam-pack
docs_dir: content

theme:
  name: material
  language: he
  font:
    text: Rubik
    code: JetBrains Mono
  features:
    - navigation.instant
    - navigation.top
    - navigation.indexes
    - search.highlight
    - content.code.copy
  palette:
    - media: "(prefers-color-scheme: light)"
      scheme: default
      primary: indigo
      toggle:
        icon: material/weather-night
        name: מצב לילה
    - media: "(prefers-color-scheme: dark)"
      scheme: slate
      primary: indigo
      toggle:
        icon: material/weather-sunny
        name: מצב יום

markdown_extensions:
  - admonition
  - attr_list
  - md_in_html
  - pymdownx.details
  - pymdownx.superfences
  - toc:
      permalink: true
      slugify: !!python/object/apply:pymdownx.slugs.slugify
        kwds:
          case: lower

plugins:
  - search

validation:
  omitted_files: warn
  absolute_links: warn
  unrecognized_links: warn
  links:
    anchors: warn

extra_css:
  - assets/extra.css

nav:
  - בית: index.md
```

`content/index.md`:

```markdown
# 20277 · מסדי נתונים — ערכת מבחן

(בבנייה — הפרקים נוספים בהדרגה.)
```

`content/assets/extra.css`:

```css
/* נוסחאות ו-SQL הם LTR בתוך טקסט RTL */
.md-typeset code,
.md-typeset pre {
  direction: ltr;
  unicode-bidi: isolate;
}
.md-typeset pre > code {
  display: block;
  text-align: left;
}
/* טבלאות במרכז, כמו בדפי המקור */
.md-typeset table:not([class]) {
  direction: rtl;
}
```

- [ ] **Step 2: Create venv and install**

Run: `cd ~/Projects/20277-exam-pack && uv venv .venv --python 3.12 && VIRTUAL_ENV=$PWD/.venv uv pip install -r requirements.txt`
Expected: mkdocs-material installed without errors.

- [ ] **Step 3: Verify build fails-safe then passes**

Run: `.venv/bin/mkdocs build --strict`
Expected: PASS (`site/` created, no warnings).

- [ ] **Step 4: Commit**

```bash
git add .gitignore requirements.txt mkdocs.yml content/
git commit -m "feat: scaffold MkDocs Material site (Hebrew RTL, strict validation)"
```

---

### Task 2: Content-completeness checker

**Files:**
- Create: `tools/check_content.py`, `tools/test_check_content.py`

**Interfaces:**
- Produces: CLI `\.venv/bin/python tools/check_content.py <original.html> <built.html>` — exit 0 when every visible text chunk (≥15 chars, old-TOC excluded) of the original appears in the built page; exit 1 and print missing chunks otherwise. Tasks 3–10 run it after each port.

- [ ] **Step 1: Write the failing test**

`tools/test_check_content.py`:

```python
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent / "check_content.py"

ORIGINAL = """<!DOCTYPE html><html lang="he" dir="rtl"><head>
<style>body{color:red}</style><title>דוגמה</title></head><body>
<div class="nav"><strong>תוכן העניינים</strong><a href="#a">קישור ישן שנזרק</a></div>
<h2>כותרת ראשית של הפרק</h2>
<p>משפט ראשון שחייב להופיע בעמוד הבנוי במלואו.</p>
<p>אופרטור הבחירה <span class="expr">σ<sub>dept='Sales'</sub>(emp)</span> בוחר שורות.</p>
</body></html>"""

BUILT_OK = """<html><body><main>
<h2>כותרת ראשית של הפרק</h2>
<p>משפט ראשון שחייב להופיע בעמוד הבנוי במלואו.</p>
<p>אופרטור הבחירה <code>σ_dept='Sales'(emp)</code> בוחר שורות.</p>
</main></body></html>"""

BUILT_MISSING = """<html><body><main>
<h2>כותרת ראשית של הפרק</h2>
<p>אופרטור הבחירה <code>σ_dept='Sales'(emp)</code> בוחר שורות.</p>
</main></body></html>"""


class CheckContentTest(unittest.TestCase):
    def run_check(self, original: str, built: str):
        with tempfile.TemporaryDirectory() as d:
            orig = Path(d) / "orig.html"
            page = Path(d) / "built.html"
            orig.write_text(original, encoding="utf-8")
            page.write_text(built, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(orig), str(page)],
                capture_output=True, text=True,
            )

    def test_complete_port_passes(self):
        result = self.run_check(ORIGINAL, BUILT_OK)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_sentence_fails_and_is_reported(self):
        result = self.run_check(ORIGINAL, BUILT_MISSING)
        self.assertEqual(result.returncode, 1)
        self.assertIn("משפט ראשון", result.stdout)

    def test_old_toc_is_not_required(self):
        # BUILT_OK does not contain the old nav TOC text — must still pass
        result = self.run_check(ORIGINAL, BUILT_OK)
        self.assertNotIn("קישור ישן", result.stdout)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m unittest tools/test_check_content.py -v`
Expected: FAIL/ERROR (check_content.py does not exist).

- [ ] **Step 3: Write the checker**

`tools/check_content.py`:

```python
#!/usr/bin/env python3
"""בודק שלמות תוכן: כל קטע טקסט נראה בדף המקור חייב להופיע בעמוד הבנוי.

שימוש: check_content.py <original.html> <built.html>
יוצא 0 אם הכול נמצא; 1 + הדפסת הקטעים החסרים אחרת.
"""
import html
import re
import sys
import unicodedata
from pathlib import Path

MIN_CHUNK = 15  # קטעים קצרים מזה הם רעש (מספרים, סימנים)


def strip_invisible(raw: str) -> str:
    raw = re.sub(r"<(style|script|title)\b.*?</\1>", " ", raw, flags=re.S | re.I)
    # התוכן־עניינים הישן בדפי המקור מושמט בכוונה בפורט
    raw = re.sub(r'<div class="nav">.*?</div>', " ", raw, flags=re.S)
    return raw


def sub_to_underscore(raw: str) -> str:
    # בפורט: X<sub>y</sub> הופך ל-X_y — מיישרים את המקור לאותה צורה
    return re.sub(r"<sub>(.*?)</sub>", r"_\1", raw, flags=re.S)


def visible_text(raw: str) -> str:
    raw = strip_invisible(raw)
    raw = sub_to_underscore(raw)
    raw = re.sub(r"<[^>]+>", " ", raw)
    return html.unescape(raw)


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def chunks(text: str):
    for line in text.splitlines():
        line = normalize(line)
        if len(line) >= MIN_CHUNK:
            yield line


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    original = Path(sys.argv[1]).read_text(encoding="utf-8")
    built = Path(sys.argv[2]).read_text(encoding="utf-8")
    haystack = normalize(visible_text(built))
    missing = [c for c in chunks(visible_text(original)) if c not in haystack]
    if missing:
        print(f"חסרים {len(missing)} קטעים:")
        for c in missing:
            print(f"  ✗ {c}")
        return 1
    print("✓ כל התוכן נמצא בעמוד הבנוי")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/python -m unittest tools/test_check_content.py -v`
Expected: 3 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add tools/
git commit -m "feat: content-completeness checker for HTML→Markdown ports"
```

---

### Task 3: Port page 1 — אלגברה רלציונית

**Files:**
- Create: `content/01-relational-algebra.md`
- Modify: `mkdocs.yml` (nav)
- Source (read-only): `~/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/1_relational_algebra.html`

**Interfaces:**
- Consumes: Conversion rules (Global Constraints), checker from Task 2.
- Produces: `content/01-relational-algebra.md` with exercise anchors `#ex1`–`#ex6` (Tasks 11–13 link to this file).

- [ ] **Step 1: Read the entire source page, then write the ported Markdown**

Apply the Conversion rules from Global Constraints. Expected element inventory for this page (verify your output matches): ~7 admonitions (from boxes), 6× `??? tip "רמז"`, 6× `??? success "פתרון"`, 4× `??? question`, 6 exercises (`#ex1`–`#ex6`), 3 tables, ~112 expressions.

- [ ] **Step 2: Add the nav entry**

In `mkdocs.yml`, append under `nav:` after the בית line:

```yaml
  - 1 · אלגברה רלציונית: 01-relational-algebra.md
```

- [ ] **Step 3: Build**

Run: `.venv/bin/mkdocs build --strict`
Expected: PASS.

- [ ] **Step 4: Run completeness check**

Run: `.venv/bin/python tools/check_content.py "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/1_relational_algebra.html" site/01-relational-algebra/index.html`
Expected: exit 0. If chunks are missing, they are real port omissions — fix the Markdown, rebuild, re-run until clean.

- [ ] **Step 5: Commit**

```bash
git add content/01-relational-algebra.md mkdocs.yml
git commit -m "feat: port chapter 1 — relational algebra"
```

---

### Task 4: Port page 2 — SQL

**Files:**
- Create: `content/02-sql.md`
- Modify: `mkdocs.yml` (nav)
- Source (read-only): `.../20277_exam_pack/2_sql.html`

**Interfaces:**
- Consumes: Conversion rules, checker.
- Produces: `content/02-sql.md` with anchors `#ex1`–`#ex6`.

- [ ] **Step 1: Read the source page, write `content/02-sql.md`**

Apply the Conversion rules. SQL snippets in `.expr.big` blocks use ` ```sql ` fences. Expected inventory: ~8 admonitions, 6× רמז, 6× פתרון, 4× שאלה למחשבה, 6 exercises, 0 tables, ~120 expressions.

- [ ] **Step 2: Add nav entry**

```yaml
  - 2 · SQL: 02-sql.md
```

- [ ] **Step 3: Build**

Run: `.venv/bin/mkdocs build --strict` — Expected: PASS.

- [ ] **Step 4: Completeness check**

Run: `.venv/bin/python tools/check_content.py "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/2_sql.html" site/02-sql/index.html`
Expected: exit 0 (fix and repeat otherwise).

- [ ] **Step 5: Commit**

```bash
git add content/02-sql.md mkdocs.yml
git commit -m "feat: port chapter 2 — SQL"
```

---

### Task 5: Port page 3 — ERD

**Files:**
- Create: `content/03-erd.md`
- Modify: `mkdocs.yml` (nav)
- Source (read-only): `.../20277_exam_pack/3_erd.html`

**Interfaces:**
- Consumes: Conversion rules, checker.
- Produces: `content/03-erd.md` with anchors `#ex1`–`#ex6`.

- [ ] **Step 1: Read the source page, write `content/03-erd.md`**

Apply the Conversion rules. Expected inventory: ~7 admonitions, 6× רמז, 6× פתרון, 4× שאלה למחשבה, 6 exercises, 2 tables, ~59 expressions.

- [ ] **Step 2: Add nav entry**

```yaml
  - 3 · ERD: 03-erd.md
```

- [ ] **Step 3: Build**

Run: `.venv/bin/mkdocs build --strict` — Expected: PASS.

- [ ] **Step 4: Completeness check**

Run: `.venv/bin/python tools/check_content.py "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/3_erd.html" site/03-erd/index.html`
Expected: exit 0.

- [ ] **Step 5: Commit**

```bash
git add content/03-erd.md mkdocs.yml
git commit -m "feat: port chapter 3 — ERD"
```

---

### Task 6: Port page 4 — נרמול (section index)

**Files:**
- Create: `content/04-normalization.md`
- Modify: `mkdocs.yml` (nav)
- Source (read-only): `.../20277_exam_pack/4_normalization.html`

**Interfaces:**
- Consumes: Conversion rules, checker.
- Produces: `content/04-normalization.md` with anchors `#ex1`–`#ex5`; the נרמול nav **section** that Tasks 7–9 append supplement entries to.

- [ ] **Step 1: Read the source page, write `content/04-normalization.md`**

Apply the Conversion rules. Expected inventory: ~10 admonitions, 5× רמז, 5× פתרון, 1× שאלה למחשבה, 5 exercises, 1 table, ~156 expressions. At the end of the page add a supplements lead (these links go strict-red until Tasks 7–9 land, which is why this step also creates stubs — see Step 2):

```markdown
## נספחים לפרק זה

- [סגור של קבוצת תכונות — דוגמה 7.5](04a-closure-example.md)
- [האלגוריתם לחישוב סגור — דוגמה 7.7 + תרגול](04b-closure-algorithm.md)
- [כיסוי קנוני](04c-canonical-cover.md)
```

- [ ] **Step 2: Create one-line stubs for the three supplements** (so `--strict` link validation passes; Tasks 7–9 replace them)

`content/04a-closure-example.md`: `# סגור של קבוצת תכונות — דוגמה 7.5` + line `(בבנייה)`
`content/04b-closure-algorithm.md`: `# האלגוריתם לחישוב סגור — דוגמה 7.7 + תרגול` + line `(בבנייה)`
`content/04c-canonical-cover.md`: `# כיסוי קנוני — מסמך לימוד ותרגול` + line `(בבנייה)`

- [ ] **Step 3: Add nav section** (bare first item = section index via `navigation.indexes`)

```yaml
  - 4 · נרמול:
      - 04-normalization.md
      - סגור של קבוצת תכונות — דוגמה 7.5: 04a-closure-example.md
      - האלגוריתם לחישוב סגור — 7.7 + תרגול: 04b-closure-algorithm.md
      - כיסוי קנוני: 04c-canonical-cover.md
```

- [ ] **Step 4: Build**

Run: `.venv/bin/mkdocs build --strict` — Expected: PASS.

- [ ] **Step 5: Completeness check**

Run: `.venv/bin/python tools/check_content.py "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/4_normalization.html" site/04-normalization/index.html`
Expected: exit 0.

- [ ] **Step 6: Commit**

```bash
git add content/04-normalization.md content/04a-closure-example.md content/04b-closure-algorithm.md content/04c-canonical-cover.md mkdocs.yml
git commit -m "feat: port chapter 4 — normalization (+ supplement stubs)"
```

---

### Task 7: Port supplement — סגור, דוגמה 7.5

**Files:**
- Replace stub: `content/04a-closure-example.md`
- Source (read-only): `.../20277_exam_pack/closure_example.html`

**Interfaces:**
- Consumes: Conversion rules, checker. Nav entry already exists (Task 6).
- Produces: full `content/04a-closure-example.md`.

- [ ] **Step 1: Read the source page, replace the stub with the full port**

Apply the Conversion rules. Expected inventory: 0 admonition boxes, 0 collapsibles, 0 exercises, 1 table, ~54 expressions — this is a short worked-example page.

- [ ] **Step 2: Build**

Run: `.venv/bin/mkdocs build --strict` — Expected: PASS.

- [ ] **Step 3: Completeness check**

Run: `.venv/bin/python tools/check_content.py "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/closure_example.html" site/04a-closure-example/index.html`
Expected: exit 0.

- [ ] **Step 4: Commit**

```bash
git add content/04a-closure-example.md
git commit -m "feat: port supplement — attribute-set closure example 7.5"
```

---

### Task 8: Port supplement — אלגוריתם הסגור, 7.7 + תרגול

**Files:**
- Replace stub: `content/04b-closure-algorithm.md`
- Source (read-only): `.../20277_exam_pack/closure_algorithm_practice.html`

**Interfaces:**
- Consumes: Conversion rules, checker. Nav entry already exists (Task 6).
- Produces: full `content/04b-closure-algorithm.md` with anchors `#ex1`–`#ex4`.

- [ ] **Step 1: Read the source page, replace the stub with the full port**

Apply the Conversion rules. Expected inventory: 0 boxes, 4 plain collapsibles (→ `??? success "פתרון"`), 4 exercises, 2 tables, ~143 expressions.

- [ ] **Step 2: Build**

Run: `.venv/bin/mkdocs build --strict` — Expected: PASS.

- [ ] **Step 3: Completeness check**

Run: `.venv/bin/python tools/check_content.py "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/closure_algorithm_practice.html" site/04b-closure-algorithm/index.html`
Expected: exit 0.

- [ ] **Step 4: Commit**

```bash
git add content/04b-closure-algorithm.md
git commit -m "feat: port supplement — closure algorithm 7.7 + practice"
```

---

### Task 9: Port supplement — כיסוי קנוני

**Files:**
- Replace stub: `content/04c-canonical-cover.md`
- Source (read-only): `.../20277_exam_pack/canonical_cover_study.html`

**Interfaces:**
- Consumes: Conversion rules, checker. Nav entry already exists (Task 6).
- Produces: full `content/04c-canonical-cover.md` with anchors `#ex1`–`#ex4`.

- [ ] **Step 1: Read the source page, replace the stub with the full port**

Apply the Conversion rules. Expected inventory: ~9 admonitions (6 blue, 1 warn, 1 purple, 1 green), 4 plain collapsibles (→ `??? success "פתרון"`), 4 exercises, 1 table, ~138 expressions.

- [ ] **Step 2: Build**

Run: `.venv/bin/mkdocs build --strict` — Expected: PASS.

- [ ] **Step 3: Completeness check**

Run: `.venv/bin/python tools/check_content.py "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/canonical_cover_study.html" site/04c-canonical-cover/index.html`
Expected: exit 0.

- [ ] **Step 4: Commit**

```bash
git add content/04c-canonical-cover.md
git commit -m "feat: port supplement — canonical cover"
```

---

### Task 10: Port page 5 — אינדקסים

**Files:**
- Create: `content/05-indexes.md`
- Modify: `mkdocs.yml` (nav)
- Source (read-only): `.../20277_exam_pack/5_indexes.html`

**Interfaces:**
- Consumes: Conversion rules, checker.
- Produces: `content/05-indexes.md` with anchors `#ex1`–`#ex5`.

- [ ] **Step 1: Read the source page, write `content/05-indexes.md`**

Apply the Conversion rules. Expected inventory: ~7 admonitions, 5× רמז, 5× פתרון, 3× שאלה למחשבה, 5 exercises, 3 tables, ~104 expressions.

- [ ] **Step 2: Add nav entry** (after the נרמול section)

```yaml
  - 5 · אינדקסים: 05-indexes.md
```

- [ ] **Step 3: Build**

Run: `.venv/bin/mkdocs build --strict` — Expected: PASS.

- [ ] **Step 4: Completeness check**

Run: `.venv/bin/python tools/check_content.py "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/5_indexes.html" site/05-indexes/index.html`
Expected: exit 0.

- [ ] **Step 5: Commit**

```bash
git add content/05-indexes.md mkdocs.yml
git commit -m "feat: port chapter 5 — indexes"
```

---

### Task 11: Home page dashboard

**Files:**
- Replace: `content/index.md`

**Interfaces:**
- Consumes: all 8 ported pages (links must resolve under `--strict`).
- Produces: final home page.

- [ ] **Step 1: Replace the stub with the dashboard**

`content/index.md`:

```markdown
# 20277 · מסדי נתונים — ערכת מבחן

חמישה פרקי לימוד ותרגול + שלושה נספחים, מסודרים לפי סדר הלימוד.
ניווט: סרגל צד (בכל עמוד), חיצי הקודם/הבא בתחתית כל פרק, וחיפוש — מקש ++slash++ או לחיצה על שדה החיפוש.

<div class="grid cards" markdown>

-   **1 · אלגברה רלציונית**

    ---

    σ, π, פעולות קבוצה, צירוף (⋈), מפתחות, חילוק ותבניות מתקדמות

    [להתחלת הפרק ←](01-relational-algebra.md)

-   **2 · SQL**

    ---

    שאילתות, צירופים, קיבוץ, תתי-שאילתות ותרגול כתיבה

    [להתחלת הפרק ←](02-sql.md)

-   **3 · ERD**

    ---

    ישויות, קשרים, עוצמות, מיפוי לסכמה רלציונית

    [להתחלת הפרק ←](03-erd.md)

-   **4 · נרמול**

    ---

    תלויות פונקציונליות, צורות נרמול, פירוקים — כולל נספחי סגור וכיסוי קנוני

    [להתחלת הפרק ←](04-normalization.md)

-   **5 · אינדקסים**

    ---

    B⁺-Tree, Hash, אינדקס צביר ולא-צביר, שיקולי בחירה

    [להתחלת הפרק ←](05-indexes.md)

-   **כלי חזרה**

    ---

    [דף מרוכז — כל הנוסחאות והאלגוריתמים](cheatsheet.md)

    [כל התרגילים במקום אחד](exercises.md)

</div>
```

Note: the two כלי חזרה links point at `cheatsheet.md`/`exercises.md`, which don't exist yet — create both as one-line stubs in this task (`# דף מרוכז` + `(בבנייה)`, `# כל התרגילים` + `(בבנייה)`), added to nav:

```yaml
  - דף מרוכז: cheatsheet.md
  - כל התרגילים: exercises.md
```

Also add to `markdown_extensions` in `mkdocs.yml` (needed for `++slash++` key rendering):

```yaml
  - pymdownx.keys
```

- [ ] **Step 2: Build**

Run: `.venv/bin/mkdocs build --strict` — Expected: PASS.

- [ ] **Step 3: Visual sanity check**

Run: `.venv/bin/mkdocs serve -a 127.0.0.1:8123` (background), open `http://127.0.0.1:8123/` in the Claude browser pane, screenshot. Expected: RTL card grid, working sidebar with all chapters.

- [ ] **Step 4: Commit**

```bash
git add content/index.md content/cheatsheet.md content/exercises.md mkdocs.yml
git commit -m "feat: home dashboard with chapter cards"
```

---

### Task 12: דף מרוכז (cheat sheet)

**Files:**
- Replace stub: `content/cheatsheet.md`

**Interfaces:**
- Consumes: all ported chapter pages — every item links back to its full section.
- Produces: final `content/cheatsheet.md`.

- [ ] **Step 1: Write the cheat sheet**

Structure (fill every section by extracting the definitive formulas/rules from the ported chapter pages — condensed restatement, one line per item, each row ends with a `[⤶](<page>.md#<anchor>)` link to the section it came from; use the built site's actual heading anchors, verified by `--strict`):

```markdown
# דף מרוכז — נוסחאות, כללים ואלגוריתמים

## אלגברה רלציונית — אופרטורים

| אופרטור | סימון | מה עושה | |
|---|---|---|---|

(שורה לכל אופרטור: σ, π, ∪, ∩, −, ×, ⋈, ⋈ תנאי, ρ, ÷ — מתוך פרק 1)

## SQL — שלד שאילתה וסדר לוגי

(סדר ההרצה הלוגי FROM→WHERE→GROUP BY→HAVING→SELECT→ORDER BY + תבניות מפתח מפרק 2)

## ERD — עוצמות ומיפוי

(כללי מיפוי ישויות/קשרים לסכמה — מתוך פרק 3)

## תלויות פונקציונליות וצורות נרמול

| צורה | תנאי | איך בודקים | |
|---|---|---|---|

(1NF/2NF/3NF/BCNF מפרק 4; אלגוריתם הסגור מ-04b; שלבי כיסוי קנוני מ-04c)

## אינדקסים — החלטות מהירות

(מתי B⁺-Tree, מתי Hash, צביר מול לא-צביר — מתוך פרק 5)
```

- [ ] **Step 2: Build**

Run: `.venv/bin/mkdocs build --strict` — Expected: PASS (validates every back-link anchor).

- [ ] **Step 3: Commit**

```bash
git add content/cheatsheet.md
git commit -m "feat: condensed cheat-sheet page with back-links"
```

---

### Task 13: כל התרגילים (exercises index)

**Files:**
- Replace stub: `content/exercises.md`

**Interfaces:**
- Consumes: exercise anchors `#exN` from Tasks 3–10.
- Produces: final `content/exercises.md`.

- [ ] **Step 1: Enumerate exercises**

Run: `grep -n '### תרגיל' content/0*.md`
Expected: 36 exercises total — 6+6+6 (chapters 1–3), 5 (chapter 4), 4 (04b), 4 (04c), 5 (chapter 5), 0 in 04a. If the count differs, a port dropped an exercise — fix that page first.

- [ ] **Step 2: Write the index**

`content/exercises.md` — one section per page, one table row per exercise. The רמה/נושא column is the exercise's `*L*` level line; the link uses the `{ #exN }` anchor:

```markdown
# כל התרגילים

36 תרגילים, לפי פרק. הרמה והנושא לצד כל אחד — פתרונות ורמזים בעמוד התרגיל.

## 1 · אלגברה רלציונית

| # | רמה · נושא | |
|---|---|---|
| 1 | קל · σ + π | [לתרגיל](01-relational-algebra.md#ex1) |

(שורה לכל תרגיל, וכך הלאה לכל פרק: 2 · SQL, 3 · ERD, 4 · נרמול, נספח 7.7, נספח כיסוי קנוני, 5 · אינדקסים)
```

- [ ] **Step 3: Build**

Run: `.venv/bin/mkdocs build --strict` — Expected: PASS (validates all 36 anchor links).

- [ ] **Step 4: Commit**

```bash
git add content/exercises.md
git commit -m "feat: all-exercises index with anchor links"
```

---

### Task 14: Full local verification

**Files:**
- Possibly modify: any content page or `content/assets/extra.css` (fixes found during review)

**Interfaces:**
- Consumes: the complete local site.
- Produces: a verified site ready to deploy.

- [ ] **Step 1: Serve**

Run: `.venv/bin/mkdocs serve -a 127.0.0.1:8123` in the background.

- [ ] **Step 2: Screenshot review — all 11 URLs**

In the Claude browser pane, visit each page (`/`, `/01-relational-algebra/`, `/02-sql/`, `/03-erd/`, `/04-normalization/`, `/04a-closure-example/`, `/04b-closure-algorithm/`, `/04c-canonical-cover/`, `/05-indexes/`, `/cheatsheet/`, `/exercises/`) at desktop width; screenshot and CHECK: RTL text renders right-aligned, formulas/SQL render LTR un-scrambled, admonitions colored correctly, no horizontal overflow.

- [ ] **Step 3: Mobile + dark spot-checks**

Resize to mobile preset; screenshot home + chapter 1 + exercises index (hamburger nav works, tables scroll not overflow). Toggle dark mode; screenshot home + one chapter.

- [ ] **Step 4: Interaction checks**

- Search "כיסוי קנוני" → results include the supplement page; click through.
- Search "אינדקס" → results include chapter 5.
- Open a `??? success "פתרון"` block — collapses/expands.
- Walk prev/next footer arrows from home to the last page — order matches nav: בית → 1 → 2 → 3 → 4 → 04a → 04b → 04c → 5 → דף מרוכז → כל התרגילים.

- [ ] **Step 5: Fix anything found, rebuild, re-verify, commit fixes**

```bash
git add -A
git commit -m "fix: local verification fixes (RTL/layout/search)"
```

(Skip the commit if nothing needed fixing.)

---

### Task 15: GitHub repo, CI deploy, live verification

**Files:**
- Create: `.github/workflows/deploy.yml`

**Interfaces:**
- Consumes: verified local site.
- Produces: live site at `https://regaj.github.io/20277-exam-pack/`.

- [ ] **Step 1: Write the workflow**

`.github/workflows/deploy.yml`:

```yaml
name: deploy
on:
  push:
    branches: [main]
permissions:
  contents: write
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: mkdocs gh-deploy --force
```

- [ ] **Step 2: Commit and create the GitHub repo**

```bash
git add .github/
git commit -m "ci: deploy to GitHub Pages on push"
gh repo create regaj/20277-exam-pack --public --source . --push
```

- [ ] **Step 3: Wait for the workflow, then enable Pages on gh-pages**

Run: `gh run watch --repo regaj/20277-exam-pack $(gh run list --repo regaj/20277-exam-pack -L1 --json databaseId -q '.[0].databaseId')`
Expected: workflow succeeds, `gh-pages` branch exists.

Run: `gh api -X POST repos/regaj/20277-exam-pack/pages -f 'source[branch]=gh-pages' -f 'source[path]=/'`
Expected: 201 (or 409 if GitHub already auto-enabled it — that's fine).

- [ ] **Step 4: Verify live**

Poll `https://regaj.github.io/20277-exam-pack/` until 200 (first Pages publish can take ~1–2 min). Then in the Claude browser pane: screenshot home, chapter 1, and exercises index on the live URL; run the Hebrew search "כיסוי קנוני"; click prev/next once each way. Expected: identical behavior to local.

- [ ] **Step 5: Final commit (if any tweaks) and report**

Report the live URL to the user with before/after screenshots.
