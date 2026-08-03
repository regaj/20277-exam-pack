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


if __name__ == "__main__":
    unittest.main()
