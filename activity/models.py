from django.conf import settings
from django.db import models


class ActivityLog(models.Model):
    class ActionType(models.TextChoices):
        VISIT = 'visit', 'Visit'
        PRESCRIPTION = 'prescription', 'Prescription'
        LAB = 'lab', 'Lab'
        ADMIN = 'admin', 'Admin'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activity_logs',
    )
    message = models.CharField(max_length=255)
    action_type = models.CharField(max_length=20, choices=ActionType.choices, default=ActionType.ADMIN)
    object_ref = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.action_type}] {self.message}'
