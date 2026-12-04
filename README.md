# University Attendance Demo — Backend

هذا المستودع يحتوي على Backend فقط لنظام الحضور الجامعي التجريبي.

## التشغيل المحلي

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python scripts/prepare_demo.py
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

فحص الصحة:

```text
http://127.0.0.1:8000/health
```

## النشر على Render

يوجد ملف `render.yaml` داخل هذا المجلد لإنشاء Backend وقاعدة PostgreSQL. اضبط الأسرار من لوحة Render فقط، ولا تضعها في GitHub:

- `SECRET_KEY`
- `JWT_SECRET_KEY`
- `ALLOWED_ORIGINS` برابط الواجهة الأمامية

يتم إنشاء `DATABASE_URL` تلقائيًا عند ربط قاعدة PostgreSQL في Render.
