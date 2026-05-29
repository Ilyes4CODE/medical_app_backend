from django.conf import settings
from django.db import models


class Medication(models.Model):
    class Category(models.TextChoices):
        PRESCRIPTION = 'Prescription', 'Prescription'
        VITAMIN = 'Vitamin', 'Vitamin'
        OTC = 'OTC', 'OTC'

    class Status(models.TextChoices):
        IN_STOCK = 'IN_STOCK', 'In Stock'
        LOW_STOCK = 'LOW_STOCK', 'Low Stock'
        EXPIRED = 'EXPIRED', 'Expired'

    name = models.CharField(max_length=120)
    dosage = models.CharField(max_length=80, blank=True)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.PRESCRIPTION)
    stock_count = models.PositiveIntegerField(default=0)
    expiry_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IN_STOCK)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='medications',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.dosage})'


class MedicationLog(models.Model):
    class Action(models.TextChoices):
        TAKEN = 'TAKEN', 'Taken'
        MISSED = 'MISSED', 'Missed'
        REFILL = 'REFILL', 'Refill'

    medication = models.ForeignKey(Medication, on_delete=models.CASCADE, related_name='logs')
    action = models.CharField(max_length=10, choices=Action.choices)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f'{self.medication.name} - {self.action} @ {self.timestamp:%Y-%m-%d %H:%M}'
