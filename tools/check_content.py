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
    # עוגני "¶" שה-toc של mkdocs מוסיף אוטומטית לכל כותרת — קישוט UI, לא תוכן
    raw = re.sub(r'<a class="headerlink"[^>]*>.*?</a>', " ", raw, flags=re.S)
    # <bdi> מסמן כיווניות בלבד ואינו תופס רוחב — מוסר לריק, לא לרווח
    raw = re.sub(r"</?bdi>", "", raw, flags=re.I)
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
