from rest_framework import serializers
from .models import ActivityLog


class ActivityLogSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    actor = serializers.CharField(source='user.full_name', read_only=True)
    title = serializers.CharField(source='message', read_only=True)
    description = serializers.SerializerMethodField()
    kind = serializers.SerializerMethodField()
    occurred_at = serializers.DateTimeField(source='created_at', read_only=True)

    class Meta:
        model = ActivityLog
        fields = [
            'id', 'user', 'user_name', 'actor',
            'message', 'title', 'description',
            'action_type', 'kind', 'object_ref',
            'created_at', 'occurred_at',
        ]
        read_only_fields = [
            'id', 'created_at', 'user_name', 'actor',
            'title', 'description', 'kind', 'occurred_at',
        ]

    def get_description(self, obj):
        if obj.object_ref:
            return f'Ref: {obj.object_ref}'
        return obj.message

    def get_kind(self, obj):
        mapping = {
            'visit': 'PATIENT',
            'prescription': 'PRESCRIPTION',
            'lab': 'LAB',
            'admin': 'SCHEDULE',
        }
        return mapping.get(obj.action_type, 'ALERT')
