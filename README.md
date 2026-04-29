# 🏆 Jamoaviy Ranking Tizimi — O'rnatish Qo'llanmasi

## Loyiha tuzilmasi

```
ranking_project/
├── manage.py
├── requirements.txt
├── ranking_project/
│   ├── settings.py        ← Django + Unfold sozlamalari
│   ├── urls.py
│   └── wsgi.py
├── ranking_app/
│   ├── models.py          ← Barcha modellar
│   ├── admin.py           ← Unfold admin panel
│   ├── admin_dashboard.py ← Dashboard callback
│   ├── views.py           ← Ommaviy ranking sahifasi
│   ├── urls.py
│   ├── templates/
│   │   └── ranking_app/
│   │       └── ranking.html ← Chiroyli frontend
│   └── management/
│       └── commands/
│           └── create_sample_data.py
└── static/
    └── css/
        └── admin_custom.css
```

---

## 1. PostgreSQL sozlash

```bash
# PostgreSQL'ga kiring
psql -U postgres

# Ma'lumotlar bazasi va foydalanuvchi yarating
CREATE DATABASE ranking_db;
CREATE USER ranking_user WITH PASSWORD 'ranking_pass';
GRANT ALL PRIVILEGES ON DATABASE ranking_db TO ranking_user;
\q
```

---

## 2. Virtual muhit va paketlar

```bash
# Virtual muhit yarating
python -m venv venv

# Aktivlashtiring (Linux/Mac)
source venv/bin/activate

# Windows uchun
# venv\Scripts\activate

# Paketlarni o'rnating
pip install -r requirements.txt
```

---

## 3. Django sozlash va ishga tushirish

```bash
# Ma'lumotlar bazasini tayyorlash
python manage.py makemigrations
python manage.py migrate

# Superuser yaratish
python manage.py createsuperuser

# Static fayllar
python manage.py collectstatic

# Test ma'lumotlari yuklash (ixtiyoriy)
python manage.py create_sample_data

# Serverni ishga tushirish
python manage.py runserver
```

---

## 4. Brauzerda ochish

| URL | Tavsif |
|-----|--------|
| `http://localhost:8000/ranking/` | 🌐 Ommaviy ranking sahifasi |
| `http://localhost:8000/admin/` | ⚙️ Admin panel (Unfold) |

---

## 5. Admin panelda ishlash tartibi

### Asosiy jarayon:

1. **Guruh yarating** → Admin > Guruhlar
2. **Jamoalar yarating** → Guruh ichida yoki Jamoalar bo'limida
3. **O'quvchilar qo'shing** → O'quvchilar bo'limida
4. **Jamoalarga biriktiring** → Jamoa a'zoligi orqali
5. **O'quv oyi oching** → O'quv oylari bo'limida
6. **Darslar yarating** → O'quv oyi ichida (inline)
7. **Davomat kiriting** → Dars ichida yoki Davomat bo'limida
8. **Vazifa baholang** → Dars ichida yoki Uyga vazifalar bo'limida

### Ball hisoblash logikasi:
```
Davomat:
  - Vaqtida:  100 ball
  - Kech:     100 - 20 - kech_daqiqa
  - Kelmadi:  0

O'quvchi jami:
  - attendance_avg + homework_avg + extra_points

Jamoa jami:
  - Barcha a'zolar o'rtachasidan
```

---

## 6. Modellar diagrammasi

```
Group (Guruh)
  └── Team (Jamoa)
        └── TeamMembership (A'zolik tarixi)
              └── Student (O'quvchi)

  └── StudyMonth (O'quv oyi)
        └── Lesson (Dars)
              ├── Attendance (Davomat)
              └── Homework (Vazifa)

Student ── ExtraPoints ── StudyMonth
```

---

## 7. Muhim eslatmalar

- ⚠️ `settings.py` dagi `SECRET_KEY` ni ishlab chiqarishda `.env` faylidan oling
- 🔒 `DEBUG = False` qiling production'da
- 🗄️ Oylik reset: yangi `StudyMonth` yaratish kifoya — eski ma'lumotlar saqlanadi
- 🔄 Jamoa almashtirish: `TeamMembership.is_active=True` qilsangiz avtomatik eski yopiladi
- 🎨 Ranking sahifasi responsiv va dark theme'da ishlaydi

---

## 8. Kelajakda qo'shish mumkin

```python
# requirements.txt ga qo'shing:
django-import-export   # Excel import/export
django-chartjs          # Grafiklar
python-telegram-bot     # Telegram bot
celery                  # Avtomatik hisobotlar
```
