# FadiMind — مساحة العمل والتطبيقات التفاعلية

تطبيق ومشروع تقني ضمن حساب [zeidanf03-arch](https://github.com/zeidanf03-arch)، يجمع بين تنظيم خطوات العمل واستكشاف ملفات البيانات محلياً عبر Streamlit، مع توثيق التحديثات على الفرع `main`.

## المزايا

- **سجل المهام والخطوات:** إضافة المهام والأفكار وتحديد المرحلة والأولوية والملاحظات. يُحفظ السجل ضمن جلسة Streamlit الحالية.
- **مستكشف البيانات:** رفع ملفات CSV وXLSX لمعاينة البيانات وعدد الصفوف والأعمدة والقيم المفقودة.
- **البحث السريع:** تصفية صفوف الجدول بمطابقة نصية غير حساسة لحالة الأحرف عبر الأعمدة.
- **إدارة الاعتماديات والخصوصية:** تثبيت المكتبات من `requirements.txt`، مع قواعد `.gitignore` لاستبعاد الملفات المؤقتة والبيانات المحلية.

تتم معالجة الملفات المرفوعة داخل التطبيق لمعاينتها، ولا يحفظها التطبيق إلى مستودع المشروع.

## متطلبات المشروع

يتطلب المشروع Python وحزم `streamlit` و`pandas` و`numpy` و`scikit-learn` و`joblib` و`openpyxl`. تُدار الحزم عبر `requirements.txt`.

## التشغيل محلياً

من جذر المستودع، أنشئ بيئة افتراضية وفعّلها، ثم ثبّت الاعتماديات وشغّل التطبيق:

```bash
python -m venv .venv
```

على Linux أو macOS:

```bash
source .venv/bin/activate
```

على Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

ثم:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## الملفات الرئيسية

- `app.py` — تطبيق Streamlit وسجل المهام ومستكشف البيانات.
- `requirements.txt` — اعتماديات Python.
- `.gitignore` — الملفات والمجلدات المحلية المستبعدة من Git.
- `index.html` — صفحة FadiMind التعريفية.

## حفظ التغييرات ورفعها

اختبر تعديلاتك محلياً وتأكد من عدم تضمين بيانات أو أسرار شخصية، ثم نفّذ:

```bash
git status
git add README.md
git commit -m "Add comprehensive README for app features and setup"
git push origin main
```
