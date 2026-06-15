# نظام ورشتي 🚗

نظام SaaS متكامل لإدارة ورش السيارات — متعدد المستأجرين مع عزل كامل للبيانات.

## التقنيات المستخدمة

| الجزء | التقنية |
|-------|---------|
| الواجهة الأمامية | React 18 + Vite + Tailwind CSS + Recharts |
| الخادم الخلفي | Node.js + Express |
| قاعدة البيانات | PostgreSQL |
| المصادقة | JWT + bcryptjs |

## المميزات

- **مصادقة آمنة**: تسجيل دخول/خروج، JWT، تشفير bcrypt
- **عزل البيانات**: كل مستخدم يرى بياناته فقط (`WHERE user_id = $1` في كل استعلام)
- **لوحة تحكم**: إحصائيات + رسوم بيانية (Recharts)
- **إدارة العملاء**: إضافة، تعديل، حذف، بحث
- **طلبات الإصلاح**: CRUD كامل + فلتر بالحالة + تتبع التكلفة
- **واجهة عربية RTL** بخط Cairo

## هيكل المشروع

```
├── backend/
│   ├── src/
│   │   ├── config/       # إعدادات DB و JWT
│   │   ├── middleware/   # auth + errorHandler
│   │   ├── models/       # استعلامات قاعدة البيانات
│   │   ├── controllers/  # منطق API
│   │   ├── routes/       # نقاط النهاية
│   │   └── app.js
│   ├── migrations/       # SQL لإنشاء الجداول
│   └── seeds/            # بيانات تجريبية
└── frontend/
    └── src/
        ├── api/          # استدعاءات axios
        ├── components/   # مكونات مشتركة
        ├── contexts/     # AuthContext
        └── pages/        # صفحات التطبيق
```

## تشغيل المشروع

### 1. إعداد قاعدة البيانات

```bash
createdb warshati_db
psql warshati_db < backend/migrations/001_init.sql
```

### 2. إعداد الخادم الخلفي

```bash
cd backend
cp .env.example .env
# عدّل .env بمعلومات قاعدة البيانات و JWT_SECRET
npm install
npm run seed    # إضافة بيانات تجريبية (اختياري)
npm run dev
```

### 3. تشغيل الواجهة الأمامية

```bash
cd frontend
npm install
npm run dev
```

الخادم الخلفي على: `http://localhost:5000`
الواجهة الأمامية على: `http://localhost:5173`

## بيانات تسجيل الدخول التجريبية

بعد تشغيل `npm run seed`:

| البريد الإلكتروني | كلمة المرور |
|-------------------|-------------|
| ahmed@warshati.com | password123 |
| sara@warshati.com | password123 |

## نقاط API

| الميثود | المسار | الوصف |
|---------|--------|-------|
| POST | `/api/auth/register` | تسجيل مستخدم |
| POST | `/api/auth/login` | تسجيل الدخول |
| GET | `/api/auth/me` | بيانات المستخدم |
| GET | `/api/dashboard/stats` | إحصائيات اللوحة |
| GET/POST | `/api/customers` | قائمة/إضافة عملاء |
| PUT/DELETE | `/api/customers/:id` | تعديل/حذف عميل |
| GET/POST | `/api/repairs` | قائمة/إضافة طلبات |
| PUT/DELETE | `/api/repairs/:id` | تعديل/حذف طلب |
