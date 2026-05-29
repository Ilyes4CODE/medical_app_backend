from rest_framework import serializers
from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    patient_id = serializers.CharField(source='patient.patient_code', read_only=True)
    patient_code = serializers.CharField(source='patient.patient_code', read_only=True)
    doctor_name = serializers.CharField(source='doctor.full_name', read_only=True)
    time = serializers.SerializerMethodField()
    type = serializers.SerializerMethodField()
    location = serializers.CharField(source='room', read_only=True)
    status = serializers.SerializerMethodField()
    notes = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        fields = [
            'id', 'patient', 'patient_name', 'patient_id', 'patient_code',
            'doctor', 'doctor_name', 'scheduled_at', 'time', 'duration_min',
            'room', 'location', 'kind', 'type', 'status', 'is_stat', 'notes',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def get_time(self, obj):
        if obj.scheduled_at is None:
            return ''
        return obj.scheduled_at.strftime('%H:%M')

    def get_type(self, obj):
        labels = {
            'CONSULTATION': 'Consultation',
            'POST_OP': 'Post-Op Review',
            'DIAGNOSTIC': 'Diagnostic',
            'FOLLOW_UP': 'Follow-Up',
        }
        return labels.get(obj.kind, obj.kind)

    def get_status(self, obj):
        if obj.is_stat:
            return 'STAT'
        mapping = {
            'SCHEDULED': 'CONFIRMED',
            'IN_PROGRESS': 'IN_PROGRESS',
            'COMPLETED': 'ARRIVED',
            'CANCELLED': 'CONFIRMED',
        }
        return mapping.get(obj.status, obj.status)

    def get_notes(self, obj):
        return ''
