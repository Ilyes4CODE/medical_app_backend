from rest_framework import serializers
from .models import Medication, MedicationLog


class MedicationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicationLog
        fields = ['id', 'medication', 'action', 'timestamp']
        read_only_fields = ['id', 'timestamp']


class MedicationSerializer(serializers.ModelSerializer):
    form = serializers.CharField(source='category', read_only=True)
    stock_current = serializers.IntegerField(source='stock_count', read_only=True)
    stock_total = serializers.SerializerMethodField()
    expires_on = serializers.DateField(source='expiry_date', read_only=True)
    status = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    recent_logs = serializers.SerializerMethodField()

    class Meta:
        model = Medication
        fields = [
            'id', 'name', 'dosage', 'category', 'form',
            'stock_count', 'stock_current', 'stock_total',
            'expiry_date', 'expires_on', 'status', 'description',
            'owner', 'created_at', 'recent_logs',
        ]
        read_only_fields = [
            'id', 'created_at', 'owner', 'recent_logs',
            'form', 'stock_current', 'stock_total', 'expires_on',
            'status', 'description',
        ]

    def get_stock_total(self, obj):
        return max(obj.stock_count, 100)

    def get_status(self, obj):
        mapping = {
            'IN_STOCK': 'HEALTHY',
            'LOW_STOCK': 'LOW',
            'EXPIRED': 'EXPIRED',
        }
        return mapping.get(obj.status, obj.status)

    def get_description(self, obj):
        return f'{obj.category} - {obj.dosage}'

    def get_recent_logs(self, obj):
        return MedicationLogSerializer(obj.logs.all()[:5], many=True).data
