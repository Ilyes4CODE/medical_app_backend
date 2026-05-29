from django.conf import settings
from django.db import models


class Patient(models.Model):
    class Status(models.TextChoices):
        STABLE = 'STABLE', 'Stable'
        FOLLOW_UP = 'FOLLOW_UP', 'Follow-Up'
        PENDING_LABS = 'PENDING_LABS', 'Pending Labs'
        CRITICAL = 'CRITICAL', 'Critical'

    class Sex(models.TextChoices):
        MALE = 'M', 'Male'
        FEMALE = 'F', 'Female'
        OTHER = 'O', 'Other'

    full_name = models.CharField(max_length=150)
    patient_code = models.CharField(max_length=20, unique=True)
    age = models.PositiveIntegerField()
    sex = models.CharField(max_length=1, choices=Sex.choices, default=Sex.OTHER)
    blood_type = models.CharField(max_length=5, blank=True)
    diagnosis = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.STABLE)
    last_visit = models.DateField(null=True, blank=True)
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='patients',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.patient_code} - {self.full_name}'


class Vitals(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='vitals')
    weight_kg = models.FloatField(null=True, blank=True)
    height_cm = models.FloatField(null=True, blank=True)
    blood_pressure = models.CharField(max_length=20, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-recorded_at']

    def __str__(self):
        return f'Vitals for {self.patient.full_name} @ {self.recorded_at:%Y-%m-%d}'
