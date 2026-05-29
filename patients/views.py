from datetime import timedelta
from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets, filters
from rest_framework.response import Response

from .models import Patient
from .serializers import PatientSerializer, VitalsSerializer
from prescriptions.models import Prescription
from prescriptions.serializers import PrescriptionSerializer
from activity.models import ActivityLog


class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['full_name', 'patient_code', 'diagnosis']
    ordering_fields = ['created_at', 'full_name', 'last_visit']

    def get_queryset(self):
        qs = Patient.objects.all().select_related('doctor')
        status_q = self.request.query_params.get('status')
        if status_q:
            qs = qs.filter(status=status_q.upper())
        search_q = self.request.query_params.get('search')
        if search_q:
            qs = qs.filter(
                Q(full_name__icontains=search_q)
                | Q(patient_code__icontains=search_q)
                | Q(diagnosis__icontains=search_q)
            )
        return qs

    def perform_create(self, serializer):
        if not serializer.validated_data.get('doctor'):
            serializer.save(doctor=self.request.user)
        else:
            serializer.save()

    def retrieve(self, request, *args, **kwargs):
        patient = self.get_object()
        patient_data = PatientSerializer(patient).data
        latest_vitals = patient.vitals.first()
        vitals_block = {
            'weight': f'{latest_vitals.weight_kg} kg' if latest_vitals and latest_vitals.weight_kg else '—',
            'height': f'{latest_vitals.height_cm} cm' if latest_vitals and latest_vitals.height_cm else '—',
            'bp': latest_vitals.blood_pressure if latest_vitals else '—',
        }
        prescriptions = PrescriptionSerializer(
            Prescription.objects.filter(patient=patient).select_related('doctor'), many=True
        ).data
        history = [
            {
                'date': log.created_at.strftime('%b %d, %Y'),
                'title': log.message[:60],
                'description': log.message,
            }
            for log in ActivityLog.objects.filter(object_ref=patient.patient_code).order_by('-created_at')[:6]
        ]
        if not history:
            history = [
                {
                    'date': patient.created_at.strftime('%b %d, %Y'),
                    'title': 'Patient Registered',
                    'description': f'{patient.full_name} added to clinic roster.',
                }
            ]
        today = timezone.now().date()
        lab_results = [
            {
                'name': 'CBC Panel',
                'collected_at': (today - timedelta(days=2)).isoformat(),
                'summary': 'Within reference range',
            },
            {
                'name': 'Lipid Profile',
                'collected_at': (today - timedelta(days=9)).isoformat(),
                'summary': 'LDL borderline',
            },
        ]
        glucose = [88, 92, 95, 101, 96, 110, 98]
        return Response({
            'patient': patient_data,
            'vitals': vitals_block,
            'prescriptions': prescriptions,
            'history': history,
            'lab_results': lab_results,
            'glucose': glucose,
            'glucose_current': glucose[-1],
        })
