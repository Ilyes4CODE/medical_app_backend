from django.conf import settings
from django.db import models
from patients.models import Patient


class Appointment(models.Model):
    class Kind(models.TextChoices):
        CONSULTATION = 'CONSULTATION', 'Consultation'
        POST_OP = 'POST_OP', 'Post-Op'
        DIAGNOSTIC = 'DIAGNOSTIC', 'Diagnostic'
        FOLLOW_UP = 'FOLLOW_UP', 'Follow-Up'

    class Status(models.TextChoices):
        SCHEDULED = 'SCHEDULED', 'Scheduled'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        COMPLETED = 'COMPLETED', 'Completed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='appointments',
    )
    scheduled_at = models.DateTimeField()
    duration_min = models.PositiveIntegerField(default=30)
    room = models.CharField(max_length=50, blank=True)
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.CONSULTATION)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    is_stat = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['scheduled_at']

    def __str__(self):
        return f'{self.patient.full_name} @ {self.scheduled_at:%Y-%m-%d %H:%M}'
