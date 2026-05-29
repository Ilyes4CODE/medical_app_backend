from datetime import datetime
from django.utils.dateparse import parse_date
from rest_framework import viewsets
from .models import Appointment
from .serializers import AppointmentSerializer


class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentSerializer

    def get_queryset(self):
        qs = Appointment.objects.all().select_related('patient', 'doctor')
        date_str = self.request.query_params.get('date')
        if date_str:
            day = parse_date(date_str)
            if day is not None:
                qs = qs.filter(scheduled_at__date=day)
        patient_id = self.request.query_params.get('patient')
        if patient_id:
            qs = qs.filter(patient_id=patient_id)
        return qs

    def perform_create(self, serializer):
        if not serializer.validated_data.get('doctor'):
            serializer.save(doctor=self.request.user)
        else:
            serializer.save()
