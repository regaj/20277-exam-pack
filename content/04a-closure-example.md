# סגור של קבוצת תכונות — דוגמה 7.5

מריצים את אלגוריתם הסגור על כל תת-קבוצה של התכונות בתבנית `Emp`

**התבנית:** `Emp = (employee_id, dept_no, manager)`

**התלויות:** `employee_id → dept_no`  ו־  `dept_no → manager`

הרעיון בכל שורה זהה: מתחילים מהתכונות שב־X (הצרור ההתחלתי), וכל תלות `Y → Z` ש־Y כבר בצרור מוסיפה את Z. ממשיכים עד שאי אפשר להוסיף עוד.

## הטבלה המלאה של הסגורים

| קבוצת תכונות X | הסגור `X+` | מפתח? |
| --- | --- | --- |
| `{employee_id}` | `{employee_id, dept_no, manager}` | superkey |
| `{dept_no}` | `{dept_no, manager}` | לא |
| `{manager}` | `{manager}` | לא |
| `{employee_id, dept_no}` | `{employee_id, dept_no, manager}` | superkey |
| `{employee_id, manager}` | `{employee_id, dept_no, manager}` | superkey |
| `{dept_no, manager}` | `{dept_no, manager}` | לא |
| `{employee_id, dept_no, manager}` | `{employee_id, dept_no, manager}` | superkey |

## שלוש השורות שכדאי לוודא שהבנת

- **`{employee_id}+`**  
  מתחילים `{employee_id}` ← לפי `employee_id → dept_no` מוסיפים `dept_no` ← עכשיו `dept_no` בצרור, לפי `dept_no → manager` מוסיפים `manager` ← קיבלנו את כל `Emp`.
- **`{dept_no}+`**  
  מתחילים `{dept_no}` ← לפי `dept_no → manager` מוסיפים `manager` ← את `employee_id → dept_no` אי אפשר להפעיל (אין לנו `employee_id` בצרור), אז עוצרים. התוצאה: `{dept_no, manager}`.
- **`{manager}+`**  
  אין אף תלות ש־`manager` נמצא באגף שמאל שלה, אז אי אפשר לפתוח כלום. התוצאה: `{manager}` בלבד.

## הפואנטה של כל התרגיל

כל קבוצה שהסגור שלה יצא **כל התבנית** `(= Emp)` היא **superkey** — היא קובעת את כל שאר התכונות. בטבלה אלה שלוש השורות הירוקות.

מבין ה-superkeys, `{employee_id}` היא היחידה בלי תכונה מיותרת, ולכן היא ה-**candidate key**. השתיים האחרות מכילות אותה, אז הן superkeys אבל לא candidate keys.

זה בדיוק הכלי שתשתמש בו בעמ' 184 כדי למצוא מפתחות — רק עם קיצורי-דרך שחוסכים לך לחשב את כל שבע השורות.
