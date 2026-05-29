from rest_framework import viewsets
from .models import Prescription
from .serializers import PrescriptionSerializer


class PrescriptionViewSet(viewsets.ModelViewSet):
    serializer_class = PrescriptionSerializer

    def get_queryset(self):
        qs = Prescription.objects.all().select_related('patient', 'doctor')
        patient_id = self.request.query_params.get('patient')
        if patient_id:
            qs = qs.filter(patient_id=patient_id)
        status_q = self.request.query_params.get('status')
        if status_q:
            qs = qs.filter(status=status_q.upper())
        return qs

    def perform_create(self, serializer):
        if not serializer.validated_data.get('doctor'):
            serializer.save(doctor=self.request.user)
        else:
            serializer.save()
