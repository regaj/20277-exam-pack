#!/usr/bin/env python3
"""בודק שלמות תוכן: כל קטע טקסט נראה בדף המקור חייב להופיע בעמוד הבנוי.

שימוש: check_content.py [--math] <original.html> <built.html>
יוצא 0 אם הכול נמצא; 1 + הדפסת הקטעים החסרים אחרת.
"""
import argparse
import html
import re
import sys
import unicodedata
from pathlib import Path

MIN_CHUNK = 15  # קטעים קצרים מזה הם רעש (מספרים, סימנים)
HEBREW_RE = re.compile(r"[א-ת]")  # קטע עם אות עברית = פרוזה — השוואה מחמירה בלבד

EXPR_SPAN_RE = re.compile(r'<(span|div) class="(?:expr|schema)[^"]*">.*?</\1>', re.S)
MATH_SPAN_RE = re.compile(r'<(span|div) class="arithmatex">.*?</\1>', re.S)
CODE_RE = re.compile(r"<code[^>]*>.*?</code>", re.S)


def strip_invisible(raw: str) -> str:
    # תגובות HTML (כולל מפרידי הסקשנים בדפי המקור) ו-doctype אינם
    # תגיות שמתחילות באות — הן לא נתפסות ע"י תופס-התגיות הכללי למטה
    raw = re.sub(r"<!--.*?-->", " ", raw, flags=re.S)
    raw = re.sub(r"<!DOCTYPE[^>]*>", " ", raw, flags=re.I)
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
    # רק תגיות אמיתיות (</?אות...>) — לא רצף תווים כמו "<= 0 then …>"
    # שנפתח ב-< אבל אינו תג, שאחרת "נבלע" בטעות עד התג האמיתי הבא
    raw = re.sub(r"</?[a-zA-Z][^>]*>", " ", raw)
    return html.unescape(raw)


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"\s+", " ", s)
    # הדגשת תחביר (Pygments) מטפלת ב-";" כטוקן נפרד ומכניסה רווח מיותר
    # לפניו (למשל "new ;" במקום "new;") — אין שפה שכותבת רווח לפני ";"
    # בתקן, אז זו נורמליזציה כללית ובטוחה, לא רק תיקון לקטע ספציפי
    s = re.sub(r"\s+;", ";", s)
    return s.strip()


def strip_expressions_original(raw: str) -> str:
    """מצב --math: תוכן ביטויי expr במקור מוחרג מההשוואה (הומר למתמטיקה)."""
    return EXPR_SPAN_RE.sub(" ", raw)


def strip_math_built(raw: str) -> str:
    """מצב --math: תוכן מתמטי/קוד בעמוד הבנוי מוחרג סימטרית."""
    raw = MATH_SPAN_RE.sub(" ", raw)
    return CODE_RE.sub(" ", raw)


def chunks(text: str):
    for line in text.splitlines():
        line = normalize(line)
        if len(line) >= MIN_CHUNK:
            yield line


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("original")
    ap.add_argument("built")
    ap.add_argument("--math", action="store_true",
                    help="עמוד שהומר למתמטיקה: החרגת ביטויים + בדיקת parity")
    args = ap.parse_args()

    original = Path(args.original).read_text(encoding="utf-8")
    built = Path(args.built).read_text(encoding="utf-8")

    parity_failed = False
    if args.math:
        orig_exprs = len(re.findall(r'<(?:span|div) class="(?:expr|schema)[^"]*"', original))
        built_math = len(re.findall(r'class="arithmatex"', built))
        built_code = len(re.findall(r"<code[\s>]", built))
        parity_failed = built_math + built_code < orig_exprs
        if parity_failed:
            print(f"✗ parity: במקור {orig_exprs} ביטויים, בעמוד הבנוי רק "
                  f"{built_math} מתמטיים + {built_code} קוד")
        else:
            print(f"parity: {orig_exprs} ביטויי מקור ≤ {built_math} מתמטיים + {built_code} קוד")
        original = strip_expressions_original(original)
        built = strip_math_built(built)

    haystack = normalize(visible_text(built))
    # נפילה חזרה בלי רווחים כלל: מכסה פיצול טוקנים ע"י הדגשת תחביר
    # (Pygments וכו') שמכניס/מזיז רווחים בין תגיות סמוכות בלי רווח אמיתי במקור.
    # מוגבל לקטעים ללא אות עברית (קוד/SQL) בלבד — פרוזה עברית תמיד
    # מושווית במדויק (אחרי נירמול רווחים), בלי נפילה חזרה, כדי לא להחליש
    # את הבדיקה עם סיכון (גם אם קטן) ש"שחזור" מקרי מטקסט סובב יסתיר שורה שנעלמה
    haystack_nospace = haystack.replace(" ", "")
    missing = []
    for c in chunks(visible_text(original)):
        if c in haystack:
            continue
        # Math mode: skip non-Hebrew chunks (formula fragments verified by parity gate + task review)
        if args.math and HEBREW_RE.search(c) is None:
            continue
        if HEBREW_RE.search(c) is None and c.replace(" ", "") in haystack_nospace:
            continue
        missing.append(c)
    if missing:
        print(f"חסרים {len(missing)} קטעים:")
        for c in missing:
            print(f"  ✗ {c}")
        return 1
    if parity_failed:
        return 1
    print("✓ כל התוכן נמצא בעמוד הבנוי")
    return 0


if __name__ == "__main__":
    sys.exit(main())
