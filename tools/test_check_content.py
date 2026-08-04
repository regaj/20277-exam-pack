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

    def test_bare_lt_eq_in_original_is_not_swallowed_as_a_tag(self):
        # raw "x <= 0" in the ORIGINAL source (unescaped, valid in real
        # browsers) must not be eaten by the generic tag-stripper up to
        # the next real tag's ">". The built page escapes it properly
        # (&lt;=), which is how mkdocs/Pygments render fenced code.
        original = """<html><body>
<h2>כותרת ראשית של הפרק</h2>
<p>משפט ראשון שחייב להופיע בעמוד הבנוי במלואו.</p>
<div class="sql">if x <= 0 then raise notice 'bad value here';</div>
</body></html>"""
        built = """<html><body><main>
<h2>כותרת ראשית של הפרק</h2>
<p>משפט ראשון שחייב להופיע בעמוד הבנוי במלואו.</p>
<pre><code>if x &lt;= 0 then raise notice 'bad value here';</code></pre>
</main></body></html>"""
        result = self.run_check(original, built)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_pygments_style_token_spacing_still_matches(self):
        # original has plain-text "sum(amount)" (no space); a syntax
        # highlighter on the built page wraps each token in its own
        # <span>, which visible_text() turns into extra internal spaces
        # ("sum (  amount )") that a plain substring check would miss.
        original = """<html><body>
<h2>כותרת ראשית של הפרק</h2>
<p>משפט ראשון שחייב להופיע בעמוד הבנוי במלואו.</p>
<div class="sql">select a_name, sum(amount) from planting_map;</div>
</body></html>"""
        built = """<html><body><main>
<h2>כותרת ראשית של הפרק</h2>
<p>משפט ראשון שחייב להופיע בעמוד הבנוי במלואו.</p>
<div class="highlight"><pre><span></span><code><span class="k">select</span><span class="w"> </span><span class="n">a_name</span><span class="p">,</span><span class="w"> </span><span class="k">sum</span><span class="p">(</span><span class="w">  </span><span class="n">amount</span><span class="w"> </span><span class="p">)</span><span class="w"> </span><span class="k">from</span><span class="w"> </span><span class="n">planting_map</span><span class="p">;</span></code></pre></div>
</main></body></html>"""
        result = self.run_check(original, built)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_hebrew_prose_still_fails_despite_nospace_overlap(self):
        # The whitespace-stripped fallback must never apply to Hebrew
        # prose. Rig the built page so the missing sentence's characters
        # DO appear back-to-back somewhere (smuggled, with no spaces,
        # inside a longer unrelated line) — if the fallback fired here
        # it would wrongly report this genuinely-missing sentence as
        # found. It must still be reported missing (exit 1).
        original = """<html><body>
<h2>כותרת ראשית של הפרק</h2>
<p>משפט ראשון שחייב להופיע בעמוד הבנוי במלואו.</p>
<p>החתול השחור ישן על השטיח הירוק בסלון הגדול.</p>
</body></html>"""
        built = """<html><body><main>
<h2>כותרת ראשית של הפרק</h2>
<p>משפט ראשון שחייב להופיע בעמוד הבנוי במלואו.</p>
<p>יש כאן משהו אחר לגמרי: החתולהשחורישןעלהשטיחהירוקבסלוןהגדול. וזה לא קשור למקור בכלל.</p>
</main></body></html>"""
        result = self.run_check(original, built)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("החתול השחור ישן על השטיח הירוק", result.stdout)

    def test_hebrew_comment_in_code_with_pygments_semicolon_spacing_passes(self):
        # A SQL comment line mixing code and a Hebrew explanation (e.g.
        # "return new; -- מאפשר את הפעולה") contains Hebrew, so it goes
        # through strict matching only (no whitespace-stripped
        # fallback) — but Pygments still tokenizes ";" separately and
        # inserts "new ;" instead of "new;". normalize()'s targeted
        # "no space before ;" rule must resolve this without relying on
        # the (deliberately Hebrew-excluded) nospace fallback.
        original = """<html><body>
<h2>כותרת ראשית של הפרק</h2>
<p>משפט ראשון שחייב להופיע בעמוד הבנוי במלואו.</p>
<div class="sql">return new;    -- מאפשר את הפעולה</div>
</body></html>"""
        built = """<html><body><main>
<h2>כותרת ראשית של הפרק</h2>
<p>משפט ראשון שחייב להופיע בעמוד הבנוי במלואו.</p>
<div class="highlight"><pre><span></span><code><span class="k">return</span><span class="w"> </span><span class="n">new</span><span class="p">;</span><span class="w">    </span><span class="c1">-- מאפשר את הפעולה</span></code></pre></div>
</main></body></html>"""
        result = self.run_check(original, built)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_non_hebrew_chunk_with_extra_operator_spacing_still_passes(self):
        # A second, distinct non-Hebrew (code-like) case for the
        # fallback, beyond the sum(amount) one above: a `having` clause
        # with two function calls and an operator, Pygments-spaced.
        original = """<html><body>
<h2>כותרת ראשית של הפרק</h2>
<p>משפט ראשון שחייב להופיע בעמוד הבנוי במלואו.</p>
<div class="sql">having max(p_maxheight) - min(p_maxheight) > 3.00;</div>
</body></html>"""
        built = """<html><body><main>
<h2>כותרת ראשית של הפרק</h2>
<p>משפט ראשון שחייב להופיע בעמוד הבנוי במלואו.</p>
<div class="highlight"><pre><span></span><code><span class="k">having</span><span class="w"> </span><span class="k">max</span><span class="p">(</span><span class="n">p_maxheight</span><span class="p">)</span><span class="w"> </span><span class="o">-</span><span class="w"> </span><span class="k">min</span><span class="p">(</span><span class="n">p_maxheight</span><span class="p">)</span><span class="w"> </span><span class="o">&gt;</span><span class="w"> </span><span class="mf">3.00</span><span class="p">;</span></code></pre></div>
</main></body></html>"""
        result = self.run_check(original, built)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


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

    def test_math_mode_schema_div_converted_to_math_passes(self):
        # Original: <div class="schema">employee(eid, ename)</div> + Hebrew prose
        # Built: same prose + content as <span class="arithmatex">
        original = """<!DOCTYPE html><html lang="he" dir="rtl"><head><title>t</title></head><body>
<p>הסכמה יחסית למעמד עובדים:</p>
<div class="schema">employee(eid, ename)</div>
</body></html>"""
        built = """<html><body><main>
<p>הסכמה יחסית למעמד עובדים:</p>
<p><span class="arithmatex">\\(\\text{employee}(\\text{eid}, \\text{ename})\\)</span></p>
</main></body></html>"""
        result = self.run_check(original, built)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_math_mode_schema_span_kept_as_code_passes(self):
        # Original: <span class="schema">R1=(A,B,C)</span> + Hebrew prose
        # Built: same prose + content wrapped in <code> inside <pre>
        original = """<!DOCTYPE html><html lang="he" dir="rtl"><head><title>t</title></head><body>
<p>סכמת היחס R1 מוגדרת כך:</p>
<span class="schema">R1=(A,B,C)</span>
</body></html>"""
        built = """<html><body><main>
<p>סכמת היחס R1 מוגדרת כך:</p>
<pre><code>R1=(A,B,C)</code></pre>
</main></body></html>"""
        result = self.run_check(original, built)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_math_mode_partial_span_formula_debris_skipped(self):
        # Original: schemas wrapped in partial spans, with non-Hebrew fragments
        # between them (e.g. "R1=(A,B,C)   R2=(A,B,D)") + separate Hebrew prose line
        # Built: same schemas as separate <code> elements (stripped in --math)
        # plus same Hebrew prose
        # Non-Hebrew formula fragments should be skipped in --math mode;
        # Hebrew prose is verified normally.
        original = """<!DOCTYPE html><html lang="he" dir="rtl"><head><title>t</title></head><body>
<p><span class="schema">R1</span>=(A,B,C)   <span class="schema">R2</span>=(A,B,D)</p>
<p>הסכמות R1 ו־R2 מוגדרות לעיל.</p>
</body></html>"""
        built = """<html><body><main>
<p><code>R1=(A,B,C)</code>   <code>R2=(A,B,D)</code></p>
<p>הסכמות R1 ו־R2 מוגדרות לעיל.</p>
</main></body></html>"""
        result = self.run_check(original, built)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
