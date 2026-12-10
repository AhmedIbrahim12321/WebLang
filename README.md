# WebLang — HTML Compiler

مشروع تعليمي لمادة Compiler Construction. لغة WebLang لغة صغيرة مصممة لإنشاء صفحات ويب مع تنفيذ العمليات الحسابية والمتغيرات والشروط والحلقات.

## التشغيل على Windows / VS Code
1. فك ضغط الملف وافتح فولدر WebLang نفسه في VS Code.
2. تأكد من وجود Python 3.10 أو أحدث: `python --version`.
3. افتح Terminal واكتب `python main.py` (أو `py main.py` على Windows).
4. اضغط Compile؛ راجع Console وTokens وAST وSymbols وHTML.
5. اضغط Preview لفتح الصفحة في المتصفح. Save HTML لحفظها في مكان تختاره.

المشروع يستخدم مكتبات Python القياسية فقط. واجهة Tkinter تتطلب تثبيت Python مع Tcl/Tk (عادة موجود في تثبيت Windows). لا يحتاج API أو pip. لو لم تتوفر الواجهة، استخدم:

```bash
python main.py examples/demo.web -o output.html
python -m unittest -v
```

## قواعد اللغة
- كل أمر في سطر مستقل. تبدأ الصفحة بـ `PAGE "Name"` وتنتهي بـ `END`.
- الكلمات المحجوزة غير حساسة لحالة الحروف؛ أسماء المتغيرات حساسة لها، وتستخدم الحروف الإنجليزية والأرقام والشرطة السفلية ولا تبدأ برقم.
- النصوص بين علامتي اقتباس مزدوجتين؛ الأرقام بدون اقتباس. `TRUE` و`FALSE` للقيم المنطقية.
- `#` يبدأ تعليقًا. المسافات في بداية السطر اختيارية.
- `LET name = expression` لتعريف متغير أو تحديثه بنفس النوع.
- `TITLE`, `TEXT`, `BUTTON` لإضافة عنوان وفقرة وزر (زر عرض فقط، لا ينفذ أحداثًا).
- `IMAGE "photo.png"` لإضافة صورة، و`LINK "Label" "https://example.com"` لإضافة رابط. المسارات النسبية تُحسب من مكان ملف HTML الناتج.
- `COLOR blue` يغير لون النص في العناصر التالية، و`BACKGROUND white` يغير خلفية الصفحة بالكامل. الألوان المتاحة محددة في semantic.py.
- `PRINT expression` يعرض نتيجة في Console وليس في صفحة HTML.
- العمليات `+ - * /`، والمقارنة `== != < > <= >=`، والأقواس. الضرب والقسمة قبل الجمع والطرح. `+` يجمع رقمين أو يدمج نصين.
- `IF condition THEN ... ELSE ... END` شرط؛ ELSE اختياري.
- `WHILE condition DO ... END` حلقة؛ DO اختياري. الشرط يجب أن يكون منطقيًا.
- كل IF أو WHILE لها END خاص بها، وآخر END يغلق PAGE. المتغيرات الجديدة داخل كتلة محلية لها، والمتغيرات الموجودة يمكن تحديثها.

```text
PAGE "My page"
LET x = 10 + 5 * 2
PRINT x
TITLE "Welcome"
IF x >= 20 THEN
    COLOR green
    TEXT "Success"
END
LET i = 1
WHILE i <= 3 DO
    TEXT i
    LET i = i + 1
END
END
```

Console: 20. الصفحة تحتوي Welcome وSuccess ثم 1 و2 و3.

## شرح كل ملف

| الملف | المسؤولية |
|---|---|
| lexer.py | يستخدم Regular Expressions لفصل الكلمات والأرقام والرموز. Token يحتوي النوع والقيمة والسطر والعمود. |
| parser.py | يستخدم Recursive Descent للتحقق من Grammar وبناء AST على شكل dictionaries. expression ثم additive ثم term ثم factor لتحقيق أولوية العمليات. |
| semantic.py | يفحص أنواع التعبيرات ووجود المتغيرات باستخدام Symbol Table؛ يرفض الألوان غير المدعومة والشروط غير المنطقية. |
| interpreter.py | يقيّم التعبيرات ويمر على AST، ينفذ LET وIF وWHILE وPRINT، ويجمع أوامر بناء الصفحة بعد تقييم قيمها. يوجد حد 10000 خطوة لتجنب الحلقات غير المنتهية. |
| code_generator.py | يحول أوامر العرض إلى HTML/CSS. يستخدم escape لحماية النصوص من تفسيرها كوسوم HTML. |
| compiler.py | يجمع المراحل بالترتيب ويحفظ النتائج الوسيطة. يتوقف عند أول خطأ. |
| gui.py | واجهة Tkinter، محرر، أزرار، تبويبات النتائج. المعاينة خارج البرنامج في المتصفح. |
| main.py | نقطة البداية، يشغّل GUI أو يستقبل مسار الملف في Terminal. |
| grammar.txt | القواعد الرسمية EBNF للغة. |
| examples/ | برامج للتجربة، منها مثال خطأ متعمد، ومخرجات HTML. |
| test_compiler.py | اختبارات آلية للمراحل والأخطاء. |
| output.html | نتيجة ترجمة demo.web. |
| REPORT.md | تقرير التصميم باللغة الإنجليزية. |

## مثال تتبع المراحل
`LET x = 10 + 5 * 2`

1. Lexer: LET, IDENT(x), =, NUMBER(10), +, NUMBER(5), *, NUMBER(2).
2. Parser: LET(x, Add(10, Multiply(5, 2))).
3. Semantic: x نوعه number والعمليات متوافقة.
4. Interpreter: 5*2=10 ثم 10+10=20؛ يخزن x=20.
5. عند تنفيذ `TEXT x` يتم توليد `<p style="color: black">20</p>` إذا لم يتغير اللون. `PRINT x` يظهر 20 في Console.

## حدود الإصدار
لا يدعم الدوال التي يعرفها المستخدم أو JavaScript أو HTML الخام. يدعم أولوية العمليات ورسائل الأخطاء. الهدف تعليمي: ينفذ AST (خيار Interpreter في وصف المادة) ويضيف مولد HTML/CSS؛ HTML ليس C-like code أو Python bytecode. الصور الخارجية تتطلب اتصالًا بالإنترنت. لا يوجد تنفيذ لأحداث الأزرار. المعاينة في متصفح خارجي.
