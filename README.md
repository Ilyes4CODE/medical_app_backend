# MedPulseClinic Backend

Django 5 + DRF + SimpleJWT REST API for the MedPulseClinic Android app.

## Stack

- Python 3.10
- Django 5.1
- Django REST Framework
- djangorestframework-simplejwt (12h access tokens)
- django-cors-headers (open in dev)
- Pillow (avatar uploads)
- SQLite (file at `backend/db.sqlite3`)

## First-time setup (PowerShell)

```powershell
cd C:\Users\Ilyes\Desktop\MedPulseClinic\backend
py -3.10 -m venv venv
& .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py runserver 0.0.0.0:8000
```

`0.0.0.0:8000` binds to all interfaces so the Android emulator can hit `http://10.0.2.2:8000/api/`.

## Subsequent runs

```powershell
cd C:\Users\Ilyes\Desktop\MedPulseClinic\backend
& .\venv\Scripts\Activate.ps1
python manage.py runserver 0.0.0.0:8000
```

## Re-seeding

The seed command wipes the existing patients, appointments, prescriptions, cabinet, activity, and the seeded `doctor@medpulse.dev` account, then recreates them.

```powershell
python manage.py seed
```

Or via the wrapper script:

```powershell
python seed.py
```

## Seeded credentials

- Email: `doctor@medpulse.dev`
- Password: `MedPulse123!`
- Also a Django superuser (use the same credentials at `/admin/`).

## API contract

See `API.md` for the full endpoint list. Base URL from the Android emulator is `http://10.0.2.2:8000/api/`.

## Project layout

```
backend/
  venv/
  manage.py
  medpulse/        # project settings, urls, wsgi, asgi
  accounts/        # custom User + auth views + seed command
  patients/        # Patient + Vitals
  schedule/        # Appointment
  prescriptions/   # Prescription
  cabinet/         # Medication + MedicationLog
  analytics/       # dashboard summary + clinic analytics
  activity/        # ActivityLog
  requirements.txt
  API.md
  README.md
  seed.py
  .gitignore
```

## Notes

- `DEBUG = True` and `ALLOWED_HOSTS = ['*']` — local development only.
- `CORS_ALLOW_ALL_ORIGINS = True` — local development only.
- Per project convention, Python source files contain no comments.
