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
