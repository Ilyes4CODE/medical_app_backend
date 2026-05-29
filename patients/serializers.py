from rest_framework import serializers
from .models import Patient, Vitals


class VitalsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vitals
        fields = ['id', 'patient', 'weight_kg', 'height_cm', 'blood_pressure', 'recorded_at']
        read_only_fields = ['id', 'recorded_at']


class PatientSerializer(serializers.ModelSerializer):
    display_id = serializers.CharField(source='patient_code', read_only=True)
    phone = serializers.SerializerMethodField()
    sex = serializers.SerializerMethodField()
    doctor_name = serializers.CharField(source='doctor.full_name', read_only=True)
    blood_type = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Patient
        fields = [
            'id', 'full_name', 'patient_code', 'display_id', 'age', 'sex',
            'blood_type', 'diagnosis', 'status', 'last_visit', 'phone',
            'doctor', 'doctor_name', 'created_at',
        ]
        read_only_fields = ['id', 'created_at', 'doctor_name', 'display_id', 'phone']

    def get_phone(self, obj):
        return ''

    def get_sex(self, obj):
        mapping = {'M': 'Male', 'F': 'Female', 'O': 'Other'}
        return mapping.get(obj.sex, obj.sex or '')
