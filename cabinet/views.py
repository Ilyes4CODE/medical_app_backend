from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Medication, MedicationLog
from .serializers import MedicationSerializer, MedicationLogSerializer


class MedicationViewSet(viewsets.ModelViewSet):
    serializer_class = MedicationSerializer

    def get_queryset(self):
        qs = Medication.objects.all().prefetch_related('logs')
        status_q = self.request.query_params.get('status')
        if status_q:
            qs = qs.filter(status=status_q.upper())
        category_q = self.request.query_params.get('category')
        if category_q:
            qs = qs.filter(category__iexact=category_q)
        return qs

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=['post'], url_path='log')
    def log(self, request, pk=None):
        med = self.get_object()
        action_value = request.data.get('action', '').upper()
        if action_value not in dict(MedicationLog.Action.choices):
            return Response(
                {'detail': 'Invalid action. Use TAKEN, MISSED, or REFILL.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        log = MedicationLog.objects.create(medication=med, action=action_value)
        if action_value == MedicationLog.Action.TAKEN and med.stock_count > 0:
            med.stock_count -= 1
        elif action_value == MedicationLog.Action.REFILL:
            med.stock_count += int(request.data.get('amount', 30))
        if med.stock_count == 0 and med.status != Medication.Status.EXPIRED:
            med.status = Medication.Status.LOW_STOCK
        elif med.stock_count <= 5 and med.status != Medication.Status.EXPIRED:
            med.status = Medication.Status.LOW_STOCK
        elif med.status != Medication.Status.EXPIRED:
            med.status = Medication.Status.IN_STOCK
        med.save(update_fields=['stock_count', 'status'])
        return Response(
            {
                'log': MedicationLogSerializer(log).data,
                'medication': MedicationSerializer(med).data,
            },
            status=status.HTTP_201_CREATED,
        )
