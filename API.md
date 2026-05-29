# MedPulseClinic API

Base URL (Android emulator): `http://10.0.2.2:8000/api/`
Base URL (host machine): `http://127.0.0.1:8000/api/`

All endpoints return JSON. All endpoints except `auth/register/`, `auth/login/`, and `auth/refresh/` require an `Authorization: Bearer <access>` header.

Paginated list endpoints return:
```
{ "count": int, "next": url|null, "previous": url|null, "results": [...] }
```

---

## Auth

### POST /api/auth/register/
Request:
```
{ "email": "doctor@medpulse.dev", "password": "MedPulse123!", "full_name": "Dr. Evelyn Hart", "specialty": "Internal Medicine" }
```
Response 201:
```
{
  "access": "<jwt>",
  "refresh": "<jwt>",
  "user": { "id": 1, "email": "...", "full_name": "...", "specialty": "...", "avatar": null, "avatar_url": null }
}
```

### POST /api/auth/login/
Request:
```
{ "email": "doctor@medpulse.dev", "password": "MedPulse123!" }
```
Response 200:
```
{ "access": "<jwt>", "refresh": "<jwt>", "user": { "id": 1, "email": "...", "full_name": "...", "specialty": "...", "avatar": null, "avatar_url": null } }
```

### POST /api/auth/refresh/
Request: `{ "refresh": "<jwt>" }`
Response 200: `{ "access": "<jwt>" }`

### GET /api/auth/me/
Response 200: `{ "id": 1, "email": "...", "full_name": "...", "specialty": "...", "avatar": null, "avatar_url": null }`

---

## Dashboard

### GET /api/dashboard/summary/
Response 200:
```
{
  "total_appointments": 8,
  "pending_results": 2,
  "urgent_alerts": 3,
  "volume_trend": [ { "day": "2026-05-22", "count": 3 }, ... 7 entries ],
  "recent_reports": [ { "id": 1, "message": "...", "action_type": "visit", "object_ref": "PX-9920", "created_at": "..." }, ... ]
}
```

---

## Patients

### GET /api/patients/
Query params: `?search=<text>` `?status=STABLE|FOLLOW_UP|PENDING_LABS|CRITICAL` `?page=<n>`
Response 200: paginated list of patient objects.

Patient object:
```
{
  "id": 1,
  "full_name": "Elena Vance",
  "patient_code": "PX-9920",
  "age": 34,
  "sex": "F",
  "blood_type": "A+",
  "diagnosis": "Hypertension",
  "status": "STABLE",
  "last_visit": "2026-05-15",
  "doctor": 1,
  "doctor_name": "Dr. Evelyn Hart",
  "created_at": "...",
  "latest_vitals": { "id": 1, "patient": 1, "weight_kg": 68.4, "height_cm": 165.0, "blood_pressure": "120/80", "recorded_at": "..." }
}
```

### POST /api/patients/
Request body: same shape (omit id, created_at, doctor_name, latest_vitals). `doctor` defaults to authenticated user.
Response 201: created patient.

### GET /api/patients/{id}/
Response 200: patient object.

### PUT/PATCH /api/patients/{id}/
Request body: patient fields to update.
Response 200: updated patient.

### DELETE /api/patients/{id}/
Response 204.

---

## Schedule (Appointments)

### GET /api/schedule/
Query params: `?date=YYYY-MM-DD` `?patient=<id>` `?page=<n>`
Response 200: paginated list of appointments.

Appointment object:
```
{
  "id": 1,
  "patient": 1,
  "patient_name": "Elena Vance",
  "patient_code": "PX-9920",
  "doctor": 1,
  "doctor_name": "Dr. Evelyn Hart",
  "scheduled_at": "2026-05-28T09:00:00Z",
  "duration_min": 30,
  "room": "Room 1",
  "kind": "CONSULTATION",
  "status": "SCHEDULED",
  "is_stat": false,
  "created_at": "..."
}
```

### POST /api/schedule/
Request: appointment fields. `doctor` defaults to authenticated user.
Response 201: created appointment.

### GET/PUT/PATCH/DELETE /api/schedule/{id}/

---

## Prescriptions

### GET /api/prescriptions/
Query params: `?patient=<id>` `?status=ACTIVE|COMPLETED|DISCONTINUED` `?page=<n>`
Response 200: paginated list.

Prescription object:
```
{
  "id": 1,
  "patient": 1,
  "patient_name": "Elena Vance",
  "doctor": 1,
  "doctor_name": "Dr. Evelyn Hart",
  "medication": "Lisinopril",
  "dosage": "10mg",
  "frequency": "Once daily",
  "start_date": "2026-04-01",
  "end_date": "2026-07-01",
  "adherence_pct": 95,
  "status": "ACTIVE",
  "created_at": "..."
}
```

### POST /api/prescriptions/
### GET/PUT/PATCH/DELETE /api/prescriptions/{id}/

---

## Cabinet (Medications)

### GET /api/cabinet/
Query params: `?status=IN_STOCK|LOW_STOCK|EXPIRED` `?category=Prescription|Vitamin|OTC` `?page=<n>`
Response 200: paginated list of medications.

Medication object:
```
{
  "id": 1,
  "name": "Lisinopril",
  "dosage": "10mg",
  "category": "Prescription",
  "stock_count": 60,
  "expiry_date": "2027-05-28",
  "status": "IN_STOCK",
  "owner": 1,
  "created_at": "...",
  "recent_logs": [ { "id": 1, "medication": 1, "action": "TAKEN", "timestamp": "..." }, ... up to 5 ]
}
```

### POST /api/cabinet/
Request: medication fields (omit owner, set automatically).
Response 201: created medication.

### GET /api/cabinet/{id}/
Response 200: medication object.

### PUT/PATCH/DELETE /api/cabinet/{id}/

### POST /api/cabinet/{id}/log/
Request: `{ "action": "TAKEN" | "MISSED" | "REFILL", "amount": 30 }` (`amount` optional, only used for REFILL, default 30).
Response 201:
```
{
  "log": { "id": 99, "medication": 1, "action": "TAKEN", "timestamp": "..." },
  "medication": { ...updated medication object... }
}
```

---

## Analytics

### GET /api/analytics/clinic/
Response 200:
```
{
  "patient_growth": [ { "week": "2026-05-28", "count": 2 }, ... 8 entries ],
  "appointment_distribution": [ { "label": "CONSULTATION", "count": 5 }, { "label": "POST_OP", "count": 2 }, ... ],
  "top_diagnoses": [ { "name": "Hypertension", "count": 1 }, ... up to 5 ]
}
```

---

## Activity

### GET /api/activity/
Query params: `?action_type=visit|prescription|lab|admin` `?page=<n>`
Response 200: paginated list.

Activity log object:
```
{
  "id": 1,
  "user": 1,
  "user_name": "Dr. Evelyn Hart",
  "message": "Completed consultation with Elena Vance",
  "action_type": "visit",
  "object_ref": "PX-9920",
  "created_at": "..."
}
```

### POST /api/activity/
Request: `{ "message": "...", "action_type": "visit|prescription|lab|admin", "object_ref": "..." }` — `user` defaults to authenticated user.
Response 201: created activity log.

---

## Status enums quick reference

- Patient.status: `STABLE`, `FOLLOW_UP`, `PENDING_LABS`, `CRITICAL`
- Patient.sex: `M`, `F`, `O`
- Appointment.kind: `CONSULTATION`, `POST_OP`, `DIAGNOSTIC`, `FOLLOW_UP`
- Appointment.status: `SCHEDULED`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED`
- Prescription.status: `ACTIVE`, `COMPLETED`, `DISCONTINUED`
- Medication.category: `Prescription`, `Vitamin`, `OTC`
- Medication.status: `IN_STOCK`, `LOW_STOCK`, `EXPIRED`
- MedicationLog.action: `TAKEN`, `MISSED`, `REFILL`
- ActivityLog.action_type: `visit`, `prescription`, `lab`, `admin`
