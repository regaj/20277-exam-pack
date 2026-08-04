# LaTeX Math (KaTeX) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Render all algebra-like notation on the 20277 exam-pack site as KaTeX math (converted from code chips), fix the `עכשiו` source typo, and keep the completeness checker green via a new `--math` mode.

**Architecture:** KaTeX vendored into `content/assets/katex/` (pinned v0.16.21), wired through `pymdownx.arithmatex` (generic) + a Material `document$` init script. Content conversion happens page-by-page per a fixed LaTeX style guide. `tools/check_content.py` gains a `--math` flag that strips expression spans symmetrically and enforces count parity.

**Tech Stack:** MkDocs Material (existing), pymdownx.arithmatex, KaTeX 0.16.21 (auto-render), Python stdlib (checker).

## Global Constraints

- Repo `~/Projects/20277-exam-pack`; work on branch `latex-math`; commit messages end with `Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>`.
- Build gate: `.venv/bin/mkdocs build --strict` after every task. Unit tests: `.venv/bin/python -m unittest tools.test_check_content -v`.
- iCloud sources remain read-only EXCEPT the single typo edit in Task 1.
- Hebrew prose is VERBATIM — conversion changes expression markup only, never prose.
- Checker modes after this plan: pages 02-sql and 05-indexes keep original mode; pages 01, 03, 04, 04a, 04b, 04c use `--math`. Cheatsheet has no checker (was never checked — it's synthesized content).

### LaTeX style guide (Tasks 4–9 apply this exactly)

1. Inline code expression → `$...$` inline math. Pure-single-formula fenced block → `$$...$$` display math (use `\begin{aligned}...\end{aligned}` inside `$$` for multi-line derivations). Fenced blocks that are worked runs with Hebrew step-comments, ASCII layouts, or schema dumps (e.g. `R1=(A,B,C)   R2=(...)` layout lines, `.tree` diagrams) STAY fenced code.
2. Symbols: `σ_x(R)`→`\sigma_{x}(R)` · `π_a,b(R)`→`\pi_{a,b}(R)` · `⋈`→`\bowtie` (condition join `\bowtie_{cond}`) · `ρ_S(R)`→`\rho_S(R)` · `÷`→`\div` · `∪`→`\cup` · `∩`→`\cap` · `−`→`-` · `×`→`\times` · `∧`→`\land` · `∨`→`\lor` · `¬`→`\neg` · `→`→`\to` · `⊆`→`\subseteq` · `∈`→`\in` · `≠`→`\neq` · `≤`→`\leq` · `≥`→`\geq` · `X⁺`→`X^+` · `F⁺`→`F^+` · `A₁,…,Aₖ`→`A_1,\dots,A_k` · `{A,B}`→`\{A,B\}` · `Fc`→`F_c`.
3. Multi-letter relation/attribute names → `\text{emp}`, `\text{dept\_no}` (escape underscores inside `\text{}`). Single letters stay bare math italic (`R`, `S`, `X`, `A`).
4. String literals: quotes stay, content in `\text{}` — `'Sales'`→`\text{'Sales'}`, `'עץ פרי'`→`\text{'עץ פרי'}`.
5. Comparison/assignment inside conditions stays symbolic: `σ_salary>10000(emp)` → `\sigma_{\text{salary}>10000}(\text{emp})`.
6. Never leave a converted expression half-code (no backticks inside `$...$`). Never convert SQL keywords, file paths, or UI labels.
7. In Markdown tables, inline `$...$` math in cells is allowed and expected (arithmatex processes it).

### File structure

```
content/assets/katex/            # vendored KaTeX 0.16.21 (Task 2)
  katex.min.css  katex.min.js  contrib/auto-render.min.js  fonts/*
content/assets/katex-init.js     # Material document$ hook (Task 2)
mkdocs.yml                       # arithmatex + assets (Task 2)
tools/check_content.py           # --math mode (Task 3)
tools/test_check_content.py      # +3 tests (Task 3)
content/01-relational-algebra.md # Task 4
content/04-normalization.md      # Task 5
content/04a-closure-example.md   # Task 6
content/04b-closure-algorithm.md # Task 6
content/04c-canonical-cover.md   # Task 7 (also Task 1 typo line)
content/03-erd.md                # Task 8
content/cheatsheet.md            # Task 9
```

---

### Task 1: Source typo fix + re-port

**Files:**
- Modify (EXPLICITLY AUTHORIZED source edit): `~/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/canonical_cover_study.html`
- Modify: `content/04c-canonical-cover.md`

**Interfaces:**
- Produces: typo-free source + port; checker (original mode) green on 04c.

- [ ] **Step 1: Verify the typo exists exactly once, in both files**

Run: `grep -c 'עכשiו' "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/canonical_cover_study.html" content/04c-canonical-cover.md`
Expected: `1` for each file. If counts differ, STOP and report BLOCKED.

- [ ] **Step 2: Fix both occurrences** (`עכשiו` → `עכשיו`, Latin i → Hebrew י)

Edit each file replacing the single occurrence. No other changes.

- [ ] **Step 3: Build + checker**

Run: `.venv/bin/mkdocs build --strict && .venv/bin/python tools/check_content.py "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/canonical_cover_study.html" site/04c-canonical-cover/index.html`
Expected: build PASS; checker exit 0.

- [ ] **Step 4: Commit**

```bash
git add content/04c-canonical-cover.md
git commit -m "fix: correct עכשiו typo (source + port)"
```

(The iCloud source is outside the repo — note its edit in the commit body.)

---

### Task 2: KaTeX infrastructure

**Files:**
- Create: `content/assets/katex/` (vendored), `content/assets/katex-init.js`
- Modify: `mkdocs.yml`

**Interfaces:**
- Produces: arithmatex enabled site-wide; `\(...\)`/`\[...\]` spans render via KaTeX on every page; assets self-hosted. Tasks 4–9 rely on `$...$`/`$$...$$` Markdown syntax working.

- [ ] **Step 1: Vendor KaTeX 0.16.21**

```bash
cd /Users/uv/Projects/20277-exam-pack
curl -fsSL -o /tmp/katex.tar.gz https://github.com/KaTeX/KaTeX/releases/download/v0.16.21/katex.tar.gz
tar -xzf /tmp/katex.tar.gz -C /tmp
mkdir -p content/assets/katex/contrib
cp /tmp/katex/katex.min.css /tmp/katex/katex.min.js content/assets/katex/
cp /tmp/katex/contrib/auto-render.min.js content/assets/katex/contrib/
cp -R /tmp/katex/fonts content/assets/katex/fonts
```

Verify: `ls content/assets/katex/fonts | head -3` shows woff2 files.

If the v0.16.21 URL 404s, list tags with `gh api repos/KaTeX/KaTeX/releases -q '.[].tag_name' | head -5` and use the newest 0.16.x instead — record the actual version in your report and in the commit message.

- [ ] **Step 2: Write `content/assets/katex-init.js`**

```js
/* KaTeX auto-render — Material's document$ fires on every (instant) navigation */
document$.subscribe(function () {
  renderMathInElement(document.body, {
    delimiters: [
      { left: "\\(", right: "\\)", display: false },
      { left: "\\[", right: "\\]", display: true },
    ],
    strict: "ignore",
    throwOnError: false,
  });
});
```

- [ ] **Step 3: Wire mkdocs.yml**

Append to `markdown_extensions:`:

```yaml
  - pymdownx.arithmatex:
      generic: true
```

Replace the `extra_css:` block with:

```yaml
extra_css:
  - assets/extra.css
  - assets/katex/katex.min.css
```

Add (new top-level key, after `extra_css`):

```yaml
extra_javascript:
  - assets/katex/katex.min.js
  - assets/katex/contrib/auto-render.min.js
  - assets/katex-init.js
```

- [ ] **Step 4: Build + structural verification**

Run: `.venv/bin/mkdocs build --strict`
Expected: PASS.
Run: `grep -c 'katex' site/index.html`
Expected: ≥3 (css + 2 js + init references).
Run: `ls site/assets/katex/katex.min.js site/assets/katex-init.js`
Expected: both exist.

- [ ] **Step 5: Run existing unit tests** (arithmatex must not break the checker's world)

Run: `.venv/bin/python -m unittest tools.test_check_content -v`
Expected: 8/8 PASS.

- [ ] **Step 6: Commit**

```bash
git add content/assets/katex content/assets/katex-init.js mkdocs.yml
git commit -m "feat: vendor KaTeX 0.16.21 + arithmatex wiring"
```

---

### Task 3: Checker `--math` mode

**Files:**
- Modify: `tools/check_content.py`
- Test: `tools/test_check_content.py`

**Interfaces:**
- Consumes: existing checker pipeline (`visible_text`, `normalize`, `chunks`, `main`).
- Produces: CLI `check_content.py [--math] <original.html> <built.html>`. In `--math` mode: (a) original-side `class="expr…"` span contents and built-side `class="arithmatex"` + `<code>` contents are stripped to a space before comparison; (b) parity gate fails when built math+code spans < original expr-family spans. Tasks 4–8 run this.

- [ ] **Step 1: Write the failing tests** (append to `tools/test_check_content.py`)

```python
MATH_ORIGINAL = """<!DOCTYPE html><html lang="he" dir="rtl"><head><title>t</title></head><body>
<p>אופרטור הבחירה <span class="expr">σ<sub>dept</sub>(emp)</span> בוחר שורות מן היחס.</p>
<p>ההטלה <span class="expr">π_a(R)</span> בוחרת עמודות לפי רשימה נתונה.</p>
</body></html>"""

MATH_BUILT_OK = """<html><body><main>
<p>אופרטור הבחירה <span class="arithmatex">\\(\\sigma_{\\text{dept}}(\\text{emp})\\)</span> בוחר שורות מן היחס.</p>
<p>ההטלה <span class="arithmatex">\\(\\pi_a(R)\\)</span> בוחרת עמודות לפי רשימה נתונה.</p>
</main></body></html>"""

MATH_BUILT_PROSE_MISSING = """<html><body><main>
<p>אופרטור הבחירה <span class="arithmatex">\\(\\sigma_{\\text{dept}}(\\text{emp})\\)</span> בוחר שורות מן היחס.</p>
</main></body></html>"""

MATH_BUILT_EXPR_VANISHED = """<html><body><main>
<p>אופרטור הבחירה <span class="arithmatex">\\(\\sigma_{\\text{dept}}(\\text{emp})\\)</span> בוחר שורות מן היחס.</p>
<p>ההטלה  בוחרת עמודות לפי רשימה נתונה.</p>
</main></body></html>"""


class MathModeTest(unittest.TestCase):
    def run_check(self, original: str, built: str, math: bool = True):
        with tempfile.TemporaryDirectory() as d:
            orig = Path(d) / "orig.html"
            page = Path(d) / "built.html"
            orig.write_text(original, encoding="utf-8")
            page.write_text(built, encoding="utf-8")
            cmd = [sys.executable, str(SCRIPT)]
            if math:
                cmd.append("--math")
            cmd += [str(orig), str(page)]
            return subprocess.run(cmd, capture_output=True, text=True)

    def test_math_mode_converted_page_passes(self):
        result = self.run_check(MATH_ORIGINAL, MATH_BUILT_OK)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_math_mode_still_catches_missing_prose(self):
        result = self.run_check(MATH_ORIGINAL, MATH_BUILT_PROSE_MISSING)
        self.assertEqual(result.returncode, 1)
        self.assertIn("ההטלה", result.stdout)

    def test_math_mode_parity_catches_vanished_expression(self):
        result = self.run_check(MATH_ORIGINAL, MATH_BUILT_EXPR_VANISHED)
        self.assertEqual(result.returncode, 1)
        self.assertIn("parity", result.stdout.lower())
```

- [ ] **Step 2: Run tests to verify the three new ones fail**

Run: `.venv/bin/python -m unittest tools.test_check_content -v`
Expected: 8 old PASS, 3 new FAIL/ERROR (unknown `--math` flag → argparse error captured as non-0/2 exit or missing output).

- [ ] **Step 3: Implement `--math` in `tools/check_content.py`**

Replace the argument handling and add stripping/parity. Concretely — add near the other helpers:

```python
EXPR_SPAN_RE = re.compile(r'<span class="expr[^"]*">.*?</span>', re.S)
MATH_SPAN_RE = re.compile(r'<(span|div) class="arithmatex">.*?</\1>', re.S)
CODE_RE = re.compile(r"<code[^>]*>.*?</code>", re.S)


def strip_expressions_original(raw: str) -> str:
    """מצב --math: תוכן ביטויי expr במקור מוחרג מההשוואה (הומר למתמטיקה)."""
    return EXPR_SPAN_RE.sub(" ", raw)


def strip_math_built(raw: str) -> str:
    """מצב --math: תוכן מתמטי/קוד בעמוד הבנוי מוחרג סימטרית."""
    raw = MATH_SPAN_RE.sub(" ", raw)
    return CODE_RE.sub(" ", raw)
```

Replace `main()`'s argument parsing with argparse and wire the mode:

```python
def main() -> int:
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("original")
    ap.add_argument("built")
    ap.add_argument("--math", action="store_true",
                    help="עמוד שהומר למתמטיקה: החרגת ביטויים + בדיקת parity")
    args = ap.parse_args()

    original = Path(args.original).read_text(encoding="utf-8")
    built = Path(args.built).read_text(encoding="utf-8")

    if args.math:
        orig_exprs = len(re.findall(r'<span class="expr[^"]*"', original))
        built_math = len(re.findall(r'class="arithmatex"', built))
        built_code = len(re.findall(r"<code[\s>]", built))
        if built_math + built_code < orig_exprs:
            print(f"✗ parity: במקור {orig_exprs} ביטויים, בעמוד הבנוי רק "
                  f"{built_math} מתמטיים + {built_code} קוד")
            return 1
        print(f"parity: {orig_exprs} ביטויי מקור ≤ {built_math} מתמטיים + {built_code} קוד")
        original = strip_expressions_original(original)
        built = strip_math_built(built)

    haystack = normalize(visible_text(built))
    ...  # existing comparison loop unchanged (haystack_nospace etc.)
```

Keep the existing loop body (space-stripped fallback for non-Hebrew chunks) exactly as is — only the inputs change. The parity gate is `<` (not `!=`) deliberately: converted pages legitimately contain MORE built code/math than original expr-family spans (`.schema`-derived fences, nav chips), but never fewer.

- [ ] **Step 4: Run all tests**

Run: `.venv/bin/python -m unittest tools.test_check_content -v`
Expected: 11/11 PASS.

- [ ] **Step 5: Regression — original mode unchanged on real pages**

Run: `SRC="$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack"; .venv/bin/mkdocs build --strict && .venv/bin/python tools/check_content.py "$SRC/2_sql.html" site/02-sql/index.html && .venv/bin/python tools/check_content.py "$SRC/canonical_cover_study.html" site/04c-canonical-cover/index.html`
Expected: both exit 0.

- [ ] **Step 6: Commit**

```bash
git add tools/
git commit -m "feat: checker --math mode (symmetric stripping + parity gate)"
```

---

### Task 4: Convert chapter 1 (אלגברה רלציונית)

**Files:**
- Modify: `content/01-relational-algebra.md`

**Interfaces:**
- Consumes: style guide (Global Constraints), infra (Task 2), checker `--math` (Task 3).
- Produces: fully-converted chapter 1; the conversion pattern later tasks mimic.

- [ ] **Step 1: Convert every expression per the style guide**

Inventory to convert: ~125 inline code expressions → `$...$`; the pure-formula fenced blocks (from `.expr big`) → `$$...$$`. Fenced blocks containing Hebrew annotations or multi-expression layout runs stay fenced. Example conversions this page must contain:
- `` `σ_condition(R)` `` → `$\sigma_{\text{condition}}(R)$`
- `` `π_ename( σ_dept='Sales'(emp) )` `` → `$\pi_{\text{ename}}(\sigma_{\text{dept}=\text{'Sales'}}(\text{emp}))$`
- `` `R ⋈ S` `` → `$R \bowtie S$`
- `` `π_ename( emp ⋈ ( π_eid,pid(works_on) ÷ π_pid(project) ) )` `` → `$\pi_{\text{ename}}(\text{emp} \bowtie (\pi_{\text{eid},\text{pid}}(\text{works\_on}) \div \pi_{\text{pid}}(\text{project})))$`
- The `σ_p_type = 'עץ פרי'(plant)` display block → `$$\sigma_{\text{p\_type}=\text{'עץ פרי'}}(\text{plant})$$`

- [ ] **Step 2: Build + math checker**

Run: `.venv/bin/mkdocs build --strict && .venv/bin/python tools/check_content.py --math "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/1_relational_algebra.html" site/01-relational-algebra/index.html`
Expected: build PASS; checker exit 0 with parity line printed. Record the parity numbers in your report.

- [ ] **Step 3: Visual smoke**

Serve (`.venv/bin/mkdocs serve -a 127.0.0.1:8123`, background), render the page headlessly:
`"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --window-size=1400,2400 --screenshot=/tmp/ch1-math.png http://127.0.0.1:8123/20277-exam-pack/01-relational-algebra/`
Read the PNG: formulas must render as math (italic σ, π with real subscripts), NO red error text (KaTeX errors render red), Hebrew inside `\text{}` intact. Kill the serve process after.

- [ ] **Step 4: Commit**

```bash
git add content/01-relational-algebra.md
git commit -m "feat: chapter 1 expressions rendered as KaTeX math"
```

---

### Task 5: Convert chapter 4 (נרמול)

**Files:**
- Modify: `content/04-normalization.md`

**Interfaces:**
- Consumes: style guide, checker `--math`.
- Produces: converted chapter 4.

- [ ] **Step 1: Convert per the style guide**

~149 inline expressions → `$...$` (FD arrows `X → Y` → `$X \to Y$`, closures `X⁺` → `$X^+$`, `(F1 ∪ … ∪ Fk)+ = F+` → `$(F_1 \cup \dots \cup F_k)^+ = F^+$`); the 7 pure-formula `.expr big` fences → `$$...$$`; the 4 `.schema` layout fences (`R1=(A,B,C)   R2=(A,B,D) …`) STAY fenced per style rule 1.

- [ ] **Step 2: Build + math checker**

Run: `.venv/bin/mkdocs build --strict && .venv/bin/python tools/check_content.py --math "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/4_normalization.html" site/04-normalization/index.html`
Expected: PASS + exit 0; record parity numbers.

- [ ] **Step 3: Commit**

```bash
git add content/04-normalization.md
git commit -m "feat: chapter 4 FD/normalization notation as KaTeX math"
```

---

### Task 6: Convert supplements 04a + 04b

**Files:**
- Modify: `content/04a-closure-example.md`, `content/04b-closure-algorithm.md`

**Interfaces:**
- Consumes: style guide, checker `--math`.
- Produces: converted supplements; table cells use inline `$...$` (style rule 7).

- [ ] **Step 1: Convert both pages per the style guide**

04a: 40 inline expressions + the closure table's cells (`{employee_id, dept_no, manager}` → `$\{\text{employee\_id}, \text{dept\_no}, \text{manager}\}$` etc.). 04b: 133 inline + 2 tables' cells; algorithm step lists keep their prose, only embedded expressions convert.

- [ ] **Step 2: Build + math checker (both)**

Run: `SRC="$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack"; .venv/bin/mkdocs build --strict && .venv/bin/python tools/check_content.py --math "$SRC/closure_example.html" site/04a-closure-example/index.html && .venv/bin/python tools/check_content.py --math "$SRC/closure_algorithm_practice.html" site/04b-closure-algorithm/index.html`
Expected: all PASS; record both parity lines.

- [ ] **Step 3: Commit**

```bash
git add content/04a-closure-example.md content/04b-closure-algorithm.md
git commit -m "feat: closure supplements as KaTeX math"
```

---

### Task 7: Convert supplement 04c (כיסוי קנוני)

**Files:**
- Modify: `content/04c-canonical-cover.md`

**Interfaces:**
- Consumes: style guide, checker `--math`; Task 1 already fixed the typo line — do not touch it beyond expression conversion.
- Produces: converted 04c.

- [ ] **Step 1: Convert per the style guide**

126 inline + 7 display fences → math (`Fc` → `$F_c$`, `Fc+ = F+` → `$F_c^+ = F^+$`, step-2 audit table cells to `$...$`); worked-run fences with Hebrew comments stay fenced.

- [ ] **Step 2: Build + math checker**

Run: `.venv/bin/mkdocs build --strict && .venv/bin/python tools/check_content.py --math "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/canonical_cover_study.html" site/04c-canonical-cover/index.html`
Expected: PASS; record parity.

- [ ] **Step 3: Commit**

```bash
git add content/04c-canonical-cover.md
git commit -m "feat: canonical-cover supplement as KaTeX math"
```

---

### Task 8: Convert chapter 3 (ERD — selective)

**Files:**
- Modify: `content/03-erd.md`

**Interfaces:**
- Consumes: style guide, checker `--math`.
- Produces: converted formula-like expressions on chapter 3.

- [ ] **Step 1: Selective conversion**

Convert ONLY formula-like expressions: attribute sets (`{sid}` → `$\{\text{sid}\}$`), schema signatures (`supervisor(sid, sname, city, email)` → `$\text{supervisor}(\text{sid}, \text{sname}, \text{city}, \text{email})$`), cardinality/key notation (`E1`, `E2`, `R` single letters → `$E_1$, $E_2$, $R$` where used as math entities), `N:M`/`N:1`/`1:1` in running prose stay as-is (they are labels, not formulas). Bare identifier chips used as UI-ish labels (e.g., `id`, `address` in the attribute-type bullets) STAY code. The two SVG figures are untouched.

- [ ] **Step 2: Build + math checker**

Run: `.venv/bin/mkdocs build --strict && .venv/bin/python tools/check_content.py --math "$HOME/Library/Mobile Documents/com~apple~CloudDocs/University/Final Projects/20277_exam_pack/3_erd.html" site/03-erd/index.html`
Expected: PASS; record parity.

- [ ] **Step 3: Commit**

```bash
git add content/03-erd.md
git commit -m "feat: ERD set/schema notation as KaTeX math"
```

---

### Task 9: Convert the cheat sheet

**Files:**
- Modify: `content/cheatsheet.md`

**Interfaces:**
- Consumes: style guide; all converted chapters (anchors unchanged — back-links must not change).
- Produces: converted cheat sheet.

- [ ] **Step 1: Convert per the style guide**

The algebra operators table (סימון column → `$\sigma_{\text{condition}}(R)$` etc.), the max/min self-join formula block → `$$...$$`, FD/normal-form rows (`X → Y`, `F⁺`), index-section expressions. SQL skeleton lines (`select [distinct] columns…`) and trigger keywords STAY code. Do NOT touch any `[⤶](...)` back-link.

- [ ] **Step 2: Build (strict validates the 47 back-links survived)**

Run: `.venv/bin/mkdocs build --strict`
Expected: PASS.
Run: `grep -c '⤶' content/cheatsheet.md`
Expected: 47.

- [ ] **Step 3: Commit**

```bash
git add content/cheatsheet.md
git commit -m "feat: cheat-sheet notation as KaTeX math"
```

---

### Task 10: Full visual verification

**Files:**
- Possibly modify: any converted page or `content/assets/extra.css` (fixes found).

**Interfaces:**
- Consumes: complete converted site.
- Produces: verified site ready to merge/deploy.

- [ ] **Step 1: Serve + headless renders of all 7 converted pages**

`.venv/bin/mkdocs serve -a 127.0.0.1:8123` (background), then for each of `01-relational-algebra 03-erd 04-normalization 04a-closure-example 04b-closure-algorithm 04c-canonical-cover cheatsheet`: render `http://127.0.0.1:8123/20277-exam-pack/<page>/` at 1400×2400 to PNG and READ each PNG. Check: math renders (no raw `\(...\)` text, no red KaTeX error boxes), Hebrew-in-math intact (`עץ פרי` in ch1), inline math sits on the RTL text baseline, display math centered, tables with math cells aligned.

- [ ] **Step 2: Console check**

In the Claude browser pane (or headless `--dump-dom` grep for `katex-error`): `grep -c 'katex-error' site/01-relational-algebra/index.html` is NOT sufficient (client-side rendering) — instead load one page in the pane and read console messages; expect zero KaTeX warnings/errors. Fallback if pane unavailable: note it and rely on PNG review (KaTeX errors are visually red).

- [ ] **Step 3: Full gate suite**

Run: `.venv/bin/python -m unittest tools.test_check_content -v` (11/11) and the checker matrix: `--math` on 01/03/04/04a/04b/04c, original mode on 02/05.
Expected: all exit 0.

- [ ] **Step 4: Fix anything found, rebuild, re-verify, commit**

```bash
git add -A
git commit -m "fix: math verification fixes"
```

(Skip commit if nothing needed fixing.)

- [ ] **Step 5: Kill the serve process**

---

### Task 11: Merge + deploy + live verification

**Files:** none new (merge + push).

**Interfaces:**
- Consumes: verified `latex-math` branch.
- Produces: live site with math.

- [ ] **Step 1: Merge to main and push**

```bash
cd /Users/uv/Projects/20277-exam-pack
git switch main && git merge --ff-only latex-math && git push origin main
```

(If ff-only fails because main moved, STOP and report BLOCKED.)

- [ ] **Step 2: Watch CI**

Run: `gh run watch --repo regaj/20277-exam-pack $(gh run list --repo regaj/20277-exam-pack -L1 --json databaseId -q '.[0].databaseId')`
Expected: success (the workflow's strict-build gate runs first).

- [ ] **Step 3: Live verification**

Poll `https://regaj.github.io/20277-exam-pack/01-relational-algebra/` until the new content is live (grep response for `arithmatex`; Pages cache can take ~1-2 min). Then:
- `curl -s https://regaj.github.io/20277-exam-pack/01-relational-algebra/ | grep -c 'class="arithmatex"'` → ≥100
- `curl -s https://regaj.github.io/20277-exam-pack/assets/katex/katex.min.js -o /dev/null -w '%{http_code}'` → 200
- Headless-render the live chapter 1 URL to PNG and READ it: math rendered, no red boxes.

- [ ] **Step 4: Delete the merged branch**

```bash
git branch -d latex-math
```
