from rest_framework import serializers
from .models import Prescription


class PrescriptionSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='medication', read_only=True)
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.full_name', read_only=True)
    prescribed_by = serializers.CharField(source='doctor.full_name', read_only=True)
    refills_left = serializers.SerializerMethodField()
    pharmacy = serializers.SerializerMethodField()
    next_refill = serializers.DateField(source='end_date', read_only=True)
    urgency = serializers.SerializerMethodField()

    class Meta:
        model = Prescription
        fields = [
            'id', 'patient', 'patient_name', 'doctor', 'doctor_name',
            'medication', 'name', 'dosage', 'frequency',
            'start_date', 'end_date', 'next_refill',
            'adherence_pct', 'status', 'refills_left',
            'prescribed_by', 'pharmacy', 'urgency', 'created_at',
        ]
        read_only_fields = [
            'id', 'created_at', 'patient_name', 'doctor_name', 'name',
            'refills_left', 'prescribed_by', 'pharmacy', 'next_refill', 'urgency',
        ]

    def get_refills_left(self, obj):
        return 3 if obj.status == 'ACTIVE' else 0

    def get_pharmacy(self, obj):
        return 'MedPulse Pharmacy'

    def get_urgency(self, obj):
        if obj.adherence_pct >= 95:
            return 'OK'
        if obj.adherence_pct >= 80:
            return 'MID'
        if obj.adherence_pct >= 60:
            return 'SOON'
        return 'DUE_TODAY'
