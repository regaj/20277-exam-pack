# 2 · SQL

מסמך לימוד ותרגול · קורס 20277 · מיושר לספר (פרקים 3–5) · תחביר PostgreSQL

!!! note "הסכימה לכל הדוגמאות (בסיס הגינון העירוני)"

    ```sql
    plant(p_name, p_type, p_diameter, p_maxheight)
    area(a_name, a_size)
    planting_map(p_name, a_name, amount)
    ```

    `plant` — פרטי כל צמח. `area` — חלקות הגינון. `planting_map` — איזה צמח שתול באיזו חלקה ובאיזו כמות.

## 2א · שאילתות בסיס: select / from / where

המבנה הבסיסי של כל שאילתה:

```sql
select [distinct] columns
from   tables
where  condition
```

- `select` — אילו עמודות יופיעו בתוצאה.
- `from` — מאילו יחסים.
- `where` — תנאי סינון על השורות (אופציונלי).

**דוגמה:** שמות כל הצמחים מסוג "עץ פרי":

```sql
select p_name
from   plant
where  p_type = 'עץ פרי';
```

!!! warning "distinct — ביטול כפילויות"

    בניגוד לאלגברה, ב-SQL התוצאה **עשויה להכיל שורות כפולות**. כדי לסלק אותן מוסיפים `distinct`. זה קריטי בספירות: `count(a_name)` סופר שורות, אבל `count(distinct a_name)` סופר ערכים שונים.

```sql
select distinct a_name
from   planting_map;
```

### צירוף בין יחסים (join) דרך where

הצירוף ב-SQL נעשה על ידי כתיבת כמה יחסים ב-`from` ותנאי שוויון ב-`where`:

**דוגמה:** כמה שיחים שתולים בכל חלקה:

```sql
select a_name, sum(amount)
from   planting_map, plant
where  planting_map.p_name = plant.p_name
  and  p_type = 'שיח'
group by a_name;
```

תנאי הצירוף `planting_map.p_name = plant.p_name` הוא מה שמונע מכפלה קרטזית חסרת משמעות. אל תשכח אותו לעולם!

### פעולות קבוצה: union / intersect / except

על שתי שאילתות עם **תבנית תוצאה זהה** אפשר להפעיל: `union` (איחוד), `intersect` (חיתוך), `except` (הפרש).

??? question "שאלה למחשבה: מה ההבדל בין `where` על שני יחסים ב-`from` לבין `intersect`?"

    `from t1, t2 where …` מצרף שורות *לרוחב* (מוסיף עמודות). `intersect` פועל על שתי תוצאות *בעלות אותה תבנית* ומחזיר שורות משותפות (לא מוסיף עמודות). הראשון הוא צירוף; השני הוא פעולת קבוצה.

## 2ב · הקבצה: group by, having

חמש פונקציות ההקבצה: `count` , `min` , `max` , `sum` , `avg`. (`sum` ו-`avg` דורשות ערכים מספריים.)

### group by — חלוקה לתת-קבוצות

`group by` מחלקת את השורות לקבוצות לפי ערך משותף, ומחשבת את פונקציית ההקבצה על כל קבוצה בנפרד.

**דוגמה:** כמה צמחים יש מכל סוג:

```sql
select p_type, count(p_name) as num_plants
from   plant
group by p_type;
```

!!! abstract "ההבחנה הכי חשובה: where מול having"

    - `where` מסנן **שורות בודדות** — *לפני* ההקבצה.
    - `having` מסנן **קבוצות שלמות** — *אחרי* ההקבצה, ותנאיו חייבים להיות "קבוצתיים" (כלומר להשתמש בפונקציות הקבצה).

    כלל אצבע: אם התנאי מדבר על שורה יחידה → `where`. אם הוא מדבר על הקבוצה כולה (max, sum, count…) → `having`.

**דוגמה לשילוב:** בכל סוג, כמה צמחים שגובהם המקסימלי מעל מטר (סינון שורות ב-`where` לפני ההקבצה):

```sql
select p_type, count(p_name) as high_plants
from   plant
where  p_maxheight > 1.00
group by p_type;
```

**דוגמה ל-having:** חלקות שבהן הפרש הגבהים (מקסימום פחות מינימום) עולה על 3 מטר:

```sql
select a_name
from   planting_map, plant
where  planting_map.p_name = plant.p_name
group by a_name
having max(p_maxheight) - min(p_maxheight) > 3.00;
```

??? question "שאלה למחשבה: אפשר לשים `count(...) > 5` בפסוק `where`?"

    לא. פונקציות הקבצה מחושבות על קבוצה שלמה, וב-`where` עדיין לא קיימות קבוצות (הוא רץ שורה-שורה, לפני ה-`group by`). תנאי על תוצאת הקבצה חייב לשבת ב-`having`.

## 2ג · קינון שאילתות (subqueries)

תנאי לוגי יכול להשוות ערך בודד לתוצאה של שאילתה פנימית.

- `v in r` — אמת אם `v` מופיע ב-`r`. הופכי: `v not in r`.
- `v = some r` (= `any`) — אמת אם `v` שווה לאיבר כלשהו ב-`r` (שקול ל-`in`).
- `v > all r` — אמת אם `v` גדול מ**כל** איברי `r`. (`v <> all r` שקול ל-`v not in r`.)
- `exists (subquery)` — אמת אם התוצאה הפנימית **אינה ריקה**. הופכי: `not exists`.

**דוגמה (in):** שמות הצמחים שמופיעים באיזושהי חלקה:

```sql
select p_name
from   plant
where  p_name in (select p_name from planting_map);
```

**דוגמה (not exists):** צמח השתול רק בחלקה אחת — כלומר לא קיימת שורה נוספת עם אותו שם צמח וחלקה שונה:

```sql
select p1.p_name
from   planting_map as p1
where  not exists (
         select *
         from   planting_map as p2
         where  p1.p_name = p2.p_name
           and  p1.a_name <> p2.a_name);
```

שים לב לשימוש ב-`as p1` / `as p2` — שני מופעים של אותו יחס, כמו ρ באלגברה. השאילתה הפנימית "רואה" את `p1` מהחיצונית (correlated subquery).

## 2ד · שאילתות "לכל" (universal quantification)

!!! note "הרעיון"

    ל-SQL אין אופרטור "לכל" ישיר. הטריק: הופכים את "*כל* X מקיים Y" ל"**לא קיים** X ש**אינו** מקיים Y". מכאן ה-`double not exists` — שתי שלילות.

    זה בדיוק המקבילה של אופרטור החילוק (÷) מהאלגברה (נושא 1ד).

**דוגמה קלאסית:** חלקות ששתולים בהן **כל** הצמחים שגם שתולים בחלקה "שדרות הזמיר":

```sql
select distinct P.a_name
from   planting_map as P
where  not exists (
         -- צמח בשדרות הזמיר שאינו נמצא בחלקה P
         select p_name
         from   planting_map
         where  a_name = 'שדרות הזמיר'
           and  p_name not in (
                  select P1.p_name
                  from   planting_map as P1
                  where  P.a_name = P1.a_name));
```

המבנה הלוגי: "לא קיים צמח בשדרות הזמיר שאינו נמצא בחלקה P" ⇔ "כל צמח בשדרות הזמיר נמצא ב-P". שתי השלילות (`not exists` + `not in`) יחד מבטאות את ה"לכל".

### ניסוח חלופי עם except

אותה לוגיקה: הקבוצה "צמחי הזמיר פחות צמחי P" ריקה אם"ם P מכילה את כולם. פסוק `except` מבטא בדיוק את ההפרש הזה, ובודקים אם התוצאה ריקה (שוב עם `not exists`).

??? question "שאלה למחשבה: למה שתי השלילות, ולא אחת?"

    כי "לכל" = "לא קיים נגד-דוגמה". השלילה החיצונית (`not exists`) אומרת "אין נגד-דוגמה". אבל מהי נגד-דוגמה? "צמח של הזמיר ש*אינו* ב-P" — וזו כבר שלילה פנימית (`not in`). "אין (צמח שאינו…)" = שתי שלילות = "כל צמח כן…".

## 2ה · הדקים (Triggers)

הדק (טריגר) הוא מנגנון שמבצע פעולה **אוטומטית** כשמתרחש אירוע במסד. הוא בנוי משלושה מרכיבים:

- **אירוע (event):** `insert` / `update` / `delete` על יחס מסוים.
- **תנאי (condition):** תנאי לוגי שנבדק בכל התרחשות של האירוע (לפני או אחרי).
- **פעולה (action):** הוראת SQL שתבוצע.

!!! abstract "משתני השורה old ו-new"

    - `old` — תוכן השורה *לפני* השינוי. משמעותי רק ב-`update` ו-`delete`.
    - `new` — השורה שמבקשים להוסיף, או השורה *אחרי* העדכון. משמעותי רק ב-`insert` ו-`update`.

    ניגשים לעמודה דרך `new.attribute_name` (למשל `new.amount`).

### שלד התחביר ב-PostgreSQL

```sql
create trigger name
  { before | after | instead of }
  { event [ or ... ] }
  on table_name
  [ for [ each ] { row | statement } ]
  [ when ( condition ) ]
  execute procedure function_name();
```

!!! warning "הסמנטיקה הקריטית של הערך המוחזר"

    ב-PostgreSQL פעולת ההדק חייבת להיות בתוך פונקציה שמחזירה טיפוס `trigger`, והיא מחזירה `old`, `new` או `null`. כשההדק הוא `before`:

    - החזרת `null` → הפעולה **לא תבוצע** (חוסמים אותה).
    - החזרת `new` → הפעולה **תבוצע** (מאפשרים).

    `raise notice` מוציא הודעה בלי לעצור; `raise exception` עוצר עם שגיאה.

### דוגמה מלאה

הדק שחוסם הכנסת שורה ל-`planting_map` עם כמות לא-חיובית. קודם מגדירים את הפונקציה, ואז את ההדק:

```sql
create or replace function check_amount() returns trigger as $$
begin
  if new.amount <= 0 then
    raise notice 'amount must be positive';
    return null;   -- חוסם את הפעולה
  else
    return new;    -- מאפשר את הפעולה
  end if;
end;
$$ language plpgsql;

create trigger validate_amount
before insert or update on planting_map
for each row
execute procedure check_amount();
```

??? question "שאלה למחשבה: למה משתמשים ב-`before` ולא `after` כאן?"

    כי אנחנו רוצים *למנוע* הכנסה לא-תקינה. רק ב-`before` החזרת `null` יכולה לחסום את הפעולה. ב-`after` הפעולה כבר בוצעה, אז אין מה לחסום — `after` מתאים לתופעות לוואי (למשל רישום ליומן) אחרי שהשינוי כבר קרה.

## ★ תרגילים — סדר קושי עולה

!!! note

    ```sql
    plant(p_name, p_type, p_diameter, p_maxheight)   area(a_name, a_size)   planting_map(p_name, a_name, amount)
    ```

    נסה כל תרגיל לבד; אם נתקעת — פתח קודם רמז, ורק אז פתרון.

### תרגיל 1 { #ex1 }

*קל · select/where*

שמות כל הצמחים מסוג "שיח".

??? tip "רמז"

    סינון פשוט ב-`where` על `p_type`.

??? success "פתרון"

    ```sql
    select p_name from plant where p_type = 'שיח';
    ```

### תרגיל 2 { #ex2 }

*קל–בינוני · group by*

כמה צמחים יש מכל סוג.

??? tip "רמז"

    קבץ לפי `p_type` וספור עם `count`.

??? success "פתרון"

    ```sql
    select p_type, count(p_name)
    from   plant
    group by p_type;
    ```

### תרגיל 3 { #ex3 }

*בינוני · having*

שמות החלקות שבהן סך השתילים (`sum(amount)`) הוא לפחות 500.

??? tip "רמז"

    קבץ לפי חלקה, ותנאי על ה-`sum` הולך ל-`having`.

??? success "פתרון"

    ```sql
    select a_name
    from   planting_map
    group by a_name
    having sum(amount) >= 500;
    ```

### תרגיל 4 { #ex4 }

*בינוני · צירוף + distinct*

שם וסוג של כל הצמחים השתולים בחלקה "הכניסה" (בלי כפילויות).

??? tip "רמז"

    צרף `plant` ל-`planting_map` על `p_name`, סנן חלקה ב-`where`, והשתמש ב-`distinct`.

??? success "פתרון"

    ```sql
    select distinct plant.p_name, p_type
    from   plant, planting_map
    where  plant.p_name = planting_map.p_name
      and  a_name = 'הכניסה';
    ```

### תרגיל 5 { #ex5 }

*קשה · "לכל" (double not exists)*

שמות הצמחים השתולים ב**כל** החלקות.

??? tip "רמז"

    צמח שתול בכל החלקות ⇔ *לא קיימת* חלקה שהצמח *אינו* שתול בה. שלילה חיצונית על "חלקה שחסרה לצמח".

??? success "פתרון"

    ```sql
    select distinct p.p_name
    from   plant p
    where  not exists (
             select a_name
             from   area
             where  a_name not in (
                      select a_name
                      from   planting_map pm
                      where  pm.p_name = p.p_name));
    ```

    הפנימית מחזירה חלקות שהצמח לא שתול בהן; אם היא ריקה — הצמח בכל החלקות.

### תרגיל 6 { #ex6 }

*קשה · Trigger*

כתוב הדק שחוסם הכנסה או עדכון של צמח ב-`plant` שגובהו המקסימלי אינו חיובי (`p_maxheight <= 0`).

??? tip "רמז"

    פונקציה שמחזירה `trigger`: אם `new.p_maxheight <= 0` → `return null` (חסום), אחרת `return new`. ואז הדק `before insert or update`.

??? success "פתרון"

    ```sql
    create or replace function check_height() returns trigger as $$
    begin
      if new.p_maxheight <= 0 then
        raise notice 'height must be positive';
        return null;
      else
        return new;
      end if;
    end;
    $$ language plpgsql;

    create trigger validate_height
    before insert or update on plant
    for each row
    execute procedure check_height();
    ```

!!! success "סיכום נקודות המפתח"

    - `distinct` מסלק כפילויות; זכור אותו בספירות.
    - צירוף ב-SQL = כמה יחסים ב-`from` + תנאי שוויון ב-`where`. אל תשכח את תנאי השוויון.
    - `where` מסנן שורות לפני ההקבצה; `having` מסנן קבוצות אחריה (עם פונקציות הקבצה).
    - "לכל" ⇐ `double not exists` (או `except` ריק).
    - הדק `before`: `return null` חוסם, `return new` מאפשר.
