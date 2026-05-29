import random
from datetime import timedelta, date, datetime, time
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db import transaction

from accounts.models import User
from patients.models import Patient, Vitals
from schedule.models import Appointment
from prescriptions.models import Prescription
from cabinet.models import Medication, MedicationLog
from activity.models import ActivityLog


PATIENT_NAMES = [
    ('Elena Vance', 'PX-9920', 34, 'F', 'A+', 'Hypertension', 'STABLE'),
    ('Marcus Thorne', 'PX-9921', 48, 'M', 'O-', 'Post-op recovery', 'FOLLOW_UP'),
    ('Sarah Jenkins', 'PX-9922', 29, 'F', 'B+', 'Migraine', 'STABLE'),
    ('Julian Reed', 'PX-9923', 56, 'M', 'AB+', 'Type 2 Diabetes', 'PENDING_LABS'),
    ('Aisha Khan', 'PX-9924', 41, 'F', 'O+', 'Asthma', 'STABLE'),
    ('David Chen', 'PX-9925', 63, 'M', 'A-', 'Coronary Artery Disease', 'CRITICAL'),
    ('Maria Lopez', 'PX-9926', 37, 'F', 'B-', 'Anemia', 'PENDING_LABS'),
    ('Tobias Bell', 'PX-9927', 22, 'M', 'O+', 'Anxiety disorder', 'FOLLOW_UP'),
    ('Priya Sharma', 'PX-9928', 31, 'F', 'A+', 'Pregnancy follow-up', 'STABLE'),
    ('Nathaniel Cole', 'PX-9929', 52, 'M', 'AB-', 'Chronic back pain', 'STABLE'),
    ('Yuki Tanaka', 'PX-9930', 45, 'F', 'B+', 'Hypothyroidism', 'FOLLOW_UP'),
    ('Omar Hassan', 'PX-9931', 67, 'M', 'O-', 'Atrial Fibrillation', 'CRITICAL'),
]

MEDICATIONS = [
    ('Lisinopril', '10mg', 'Prescription', 60, 365, 'IN_STOCK'),
    ('Metformin', '500mg', 'Prescription', 90, 540, 'IN_STOCK'),
    ('Atorvastatin', '20mg', 'Prescription', 30, 365, 'IN_STOCK'),
    ('Amoxicillin', '500mg', 'Prescription', 4, 90, 'LOW_STOCK'),
    ('Ibuprofen', '200mg', 'OTC', 120, 730, 'IN_STOCK'),
    ('Acetaminophen', '500mg', 'OTC', 80, 600, 'IN_STOCK'),
    ('Vitamin D3', '1000IU', 'Vitamin', 100, 500, 'IN_STOCK'),
    ('Vitamin B12', '1000mcg', 'Vitamin', 60, 400, 'IN_STOCK'),
    ('Omega-3', '1000mg', 'Vitamin', 75, 365, 'IN_STOCK'),
    ('Albuterol Inhaler', '90mcg', 'Prescription', 2, 180, 'LOW_STOCK'),
    ('Levothyroxine', '50mcg', 'Prescription', 45, 365, 'IN_STOCK'),
    ('Sertraline', '50mg', 'Prescription', 30, 300, 'IN_STOCK'),
    ('Warfarin', '5mg', 'Prescription', 0, -10, 'EXPIRED'),
    ('Cetirizine', '10mg', 'OTC', 50, 540, 'IN_STOCK'),
    ('Magnesium', '400mg', 'Vitamin', 90, 365, 'IN_STOCK'),
]

PRESCRIPTIONS_DATA = [
    ('Lisinopril', '10mg', 'Once daily', 95, 'ACTIVE'),
    ('Metformin', '500mg', 'Twice daily', 88, 'ACTIVE'),
    ('Atorvastatin', '20mg', 'Once daily at night', 92, 'ACTIVE'),
    ('Albuterol Inhaler', '90mcg', 'As needed', 75, 'ACTIVE'),
    ('Levothyroxine', '50mcg', 'Once daily', 97, 'ACTIVE'),
    ('Sertraline', '50mg', 'Once daily', 80, 'ACTIVE'),
    ('Amoxicillin', '500mg', 'Three times daily', 100, 'COMPLETED'),
    ('Ibuprofen', '200mg', 'As needed', 65, 'ACTIVE'),
    ('Warfarin', '5mg', 'Once daily', 85, 'ACTIVE'),
    ('Vitamin D3', '1000IU', 'Once daily', 70, 'ACTIVE'),
]

ACTIVITY_MESSAGES = [
    ('Completed consultation with Elena Vance', 'visit', 'PX-9920'),
    ('Issued prescription for Lisinopril', 'prescription', 'PX-9920'),
    ('Lab results received for Julian Reed', 'lab', 'PX-9923'),
    ('Reviewed post-op chart for Marcus Thorne', 'visit', 'PX-9921'),
    ('Scheduled follow-up for Sarah Jenkins', 'admin', 'PX-9922'),
    ('Ordered blood panel for Maria Lopez', 'lab', 'PX-9926'),
    ('Updated medication list for David Chen', 'prescription', 'PX-9925'),
    ('Patient intake completed for Aisha Khan', 'admin', 'PX-9924'),
    ('Discharge summary signed for Tobias Bell', 'visit', 'PX-9927'),
    ('Prenatal check completed for Priya Sharma', 'visit', 'PX-9928'),
    ('Refilled prescription for Yuki Tanaka', 'prescription', 'PX-9930'),
    ('Cardiology consult requested for Omar Hassan', 'admin', 'PX-9931'),
    ('Imaging review for Nathaniel Cole', 'lab', 'PX-9929'),
    ('Stat alert triggered for Omar Hassan', 'admin', 'PX-9931'),
    ('Discontinued Warfarin for safety review', 'prescription', 'PX-9931'),
    ('Vitals recorded for Elena Vance', 'visit', 'PX-9920'),
    ('Lab panel scheduled for Julian Reed', 'lab', 'PX-9923'),
    ('Telehealth session with Sarah Jenkins', 'visit', 'PX-9922'),
    ('Annual physical for Aisha Khan', 'visit', 'PX-9924'),
    ('Allergy panel ordered for Tobias Bell', 'lab', 'PX-9927'),
    ('Echo scheduled for David Chen', 'lab', 'PX-9925'),
    ('Care plan updated for Maria Lopez', 'admin', 'PX-9926'),
    ('Pharmacy notified for Yuki Tanaka', 'prescription', 'PX-9930'),
    ('Wellness coaching session with Priya Sharma', 'visit', 'PX-9928'),
    ('Insurance pre-auth completed', 'admin', ''),
]

APPOINTMENT_KINDS = ['CONSULTATION', 'POST_OP', 'DIAGNOSTIC', 'FOLLOW_UP']
ROOMS = ['Room 1', 'Room 2', 'Room 3', 'Telehealth A', 'Lab B']


class Command(BaseCommand):
    help = 'Seeds the database with sample MedPulseClinic data.'

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write('Seeding MedPulseClinic data...')

        ActivityLog.objects.all().delete()
        MedicationLog.objects.all().delete()
        Medication.objects.all().delete()
        Prescription.objects.all().delete()
        Appointment.objects.all().delete()
        Vitals.objects.all().delete()
        Patient.objects.all().delete()
        User.objects.filter(email='doctor@medpulse.dev').delete()

        doctor = User.objects.create_superuser(
            email='doctor@medpulse.dev',
            password='MedPulse123!',
            full_name='Dr. Evelyn Hart',
            specialty='Internal Medicine',
            is_staff=True,
            is_superuser=True,
        )
        self.stdout.write(self.style.SUCCESS(f'Created doctor user: {doctor.email}'))

        patients = []
        today = timezone.now().date()
        for entry in PATIENT_NAMES:
            name, code, age, sex, blood, dx, status = entry
            p = Patient.objects.create(
                full_name=name,
                patient_code=code,
                age=age,
                sex=sex,
                blood_type=blood,
                diagnosis=dx,
                status=status,
                last_visit=today - timedelta(days=random.randint(1, 30)),
                doctor=doctor,
            )
            Vitals.objects.create(
                patient=p,
                weight_kg=round(random.uniform(55, 95), 1),
                height_cm=round(random.uniform(155, 190), 1),
                blood_pressure=f'{random.randint(110, 140)}/{random.randint(70, 90)}',
            )
            patients.append(p)
        self.stdout.write(self.style.SUCCESS(f'Created {len(patients)} patients'))

        now = timezone.now()
        today_start = datetime.combine(today, time(8, 0), tzinfo=now.tzinfo)
        appointments_created = 0
        chosen_for_today = random.sample(patients, 8)
        offsets = [-3, -1, 0, 1, 2, 4, 6, 8]
        for idx, p in enumerate(chosen_for_today):
            sched = today_start + timedelta(hours=offsets[idx])
            kind = random.choice(APPOINTMENT_KINDS)
            is_stat = idx == 5
            ap_status = 'COMPLETED' if offsets[idx] < 0 else 'SCHEDULED'
            Appointment.objects.create(
                patient=p,
                doctor=doctor,
                scheduled_at=sched,
                duration_min=random.choice([15, 30, 45, 60]),
                room=random.choice(ROOMS),
                kind=kind,
                status=ap_status,
                is_stat=is_stat,
            )
            appointments_created += 1
        for _ in range(4):
            p = random.choice(patients)
            sched = today_start + timedelta(days=random.randint(-7, 7), hours=random.randint(0, 9))
            Appointment.objects.create(
                patient=p,
                doctor=doctor,
                scheduled_at=sched,
                duration_min=30,
                room=random.choice(ROOMS),
                kind=random.choice(APPOINTMENT_KINDS),
                status='SCHEDULED',
                is_stat=False,
            )
            appointments_created += 1
        self.stdout.write(self.style.SUCCESS(f'Created {appointments_created} appointments'))

        for idx, data in enumerate(PRESCRIPTIONS_DATA):
            med, dosage, freq, adh, st = data
            p = patients[idx % len(patients)]
            start = today - timedelta(days=random.randint(5, 60))
            end = start + timedelta(days=random.randint(30, 180))
            Prescription.objects.create(
                patient=p,
                doctor=doctor,
                medication=med,
                dosage=dosage,
                frequency=freq,
                start_date=start,
                end_date=end,
                adherence_pct=adh,
                status=st,
            )
        self.stdout.write(self.style.SUCCESS(f'Created {len(PRESCRIPTIONS_DATA)} prescriptions'))

        for med_data in MEDICATIONS:
            name, dosage, cat, stock, expiry_days, st = med_data
            Medication.objects.create(
                name=name,
                dosage=dosage,
                category=cat,
                stock_count=stock,
                expiry_date=today + timedelta(days=expiry_days),
                status=st,
                owner=doctor,
            )
        self.stdout.write(self.style.SUCCESS(f'Created {len(MEDICATIONS)} medications'))

        all_meds = list(Medication.objects.all())
        for _ in range(20):
            med = random.choice(all_meds)
            MedicationLog.objects.create(
                medication=med,
                action=random.choice(['TAKEN', 'MISSED', 'REFILL']),
            )

        for i, (msg, atype, ref) in enumerate(ACTIVITY_MESSAGES):
            log = ActivityLog.objects.create(
                user=doctor,
                message=msg,
                action_type=atype,
                object_ref=ref,
            )
            offset = timedelta(days=random.randint(0, 7), hours=random.randint(0, 23))
            ActivityLog.objects.filter(pk=log.pk).update(created_at=timezone.now() - offset)
        self.stdout.write(self.style.SUCCESS(f'Created {len(ACTIVITY_MESSAGES)} activity log entries'))

        self.stdout.write(self.style.SUCCESS('Seed complete. Login: doctor@medpulse.dev / MedPulse123!'))
