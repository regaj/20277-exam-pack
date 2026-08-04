# סגור של קבוצת תכונות — דוגמה 7.5

מריצים את אלגוריתם הסגור על כל תת-קבוצה של התכונות בתבנית $\text{Emp}$

**התבנית:** $\text{Emp} = (\text{employee\_id}, \text{dept\_no}, \text{manager})$

**התלויות:** $\text{employee\_id} \to \text{dept\_no}$  ו־  $\text{dept\_no} \to \text{manager}$

הרעיון בכל שורה זהה: מתחילים מהתכונות שב־X (הצרור ההתחלתי), וכל תלות $Y \to Z$ ש־Y כבר בצרור מוסיפה את Z. ממשיכים עד שאי אפשר להוסיף עוד.

## הטבלה המלאה של הסגורים

| קבוצת תכונות X | הסגור $X^+$ | מפתח? |
| --- | --- | --- |
| $\{\text{employee\_id}\}$ | $\{\text{employee\_id}, \text{dept\_no}, \text{manager}\}$ | superkey |
| $\{\text{dept\_no}\}$ | $\{\text{dept\_no}, \text{manager}\}$ | לא |
| $\{\text{manager}\}$ | $\{\text{manager}\}$ | לא |
| $\{\text{employee\_id}, \text{dept\_no}\}$ | $\{\text{employee\_id}, \text{dept\_no}, \text{manager}\}$ | superkey |
| $\{\text{employee\_id}, \text{manager}\}$ | $\{\text{employee\_id}, \text{dept\_no}, \text{manager}\}$ | superkey |
| $\{\text{dept\_no}, \text{manager}\}$ | $\{\text{dept\_no}, \text{manager}\}$ | לא |
| $\{\text{employee\_id}, \text{dept\_no}, \text{manager}\}$ | $\{\text{employee\_id}, \text{dept\_no}, \text{manager}\}$ | superkey |

## שלוש השורות שכדאי לוודא שהבנת

- **$\{\text{employee\_id}\}^+$**  
  מתחילים $\{\text{employee\_id}\}$ ← לפי $\text{employee\_id} \to \text{dept\_no}$ מוסיפים $\text{dept\_no}$ ← עכשיו $\text{dept\_no}$ בצרור, לפי $\text{dept\_no} \to \text{manager}$ מוסיפים $\text{manager}$ ← קיבלנו את כל $\text{Emp}$.
- **$\{\text{dept\_no}\}^+$**  
  מתחילים $\{\text{dept\_no}\}$ ← לפי $\text{dept\_no} \to \text{manager}$ מוסיפים $\text{manager}$ ← את $\text{employee\_id} \to \text{dept\_no}$ אי אפשר להפעיל (אין לנו $\text{employee\_id}$ בצרור), אז עוצרים. התוצאה: $\{\text{dept\_no}, \text{manager}\}$.
- **$\{\text{manager}\}^+$**  
  אין אף תלות ש־$\text{manager}$ נמצא באגף שמאל שלה, אז אי אפשר לפתוח כלום. התוצאה: $\{\text{manager}\}$ בלבד.

## הפואנטה של כל התרגיל

כל קבוצה שהסגור שלה יצא **כל התבנית** $(= \text{Emp})$ היא **superkey** — היא קובעת את כל שאר התכונות. בטבלה אלה שלוש השורות הירוקות.

מבין ה-superkeys, $\{\text{employee\_id}\}$ היא היחידה בלי תכונה מיותרת, ולכן היא ה-**candidate key**. השתיים האחרות מכילות אותה, אז הן superkeys אבל לא candidate keys.

זה בדיוק הכלי שתשתמש בו בעמ' 184 כדי למצוא מפתחות — רק עם קיצורי-דרך שחוסכים לך לחשב את כל שבע השורות.
