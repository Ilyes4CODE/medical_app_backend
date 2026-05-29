from datetime import timedelta
from django.db.models import Count
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from patients.models import Patient
from schedule.models import Appointment
from activity.models import ActivityLog
from schedule.serializers import AppointmentSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_summary(request):
    now = timezone.now()
    today = now.date()
    total_appointments = Appointment.objects.filter(scheduled_at__date=today).count()
    pending_results = Patient.objects.filter(status=Patient.Status.PENDING_LABS).count()
    critical_count = Patient.objects.filter(status=Patient.Status.CRITICAL).count()
    stat_count = Appointment.objects.filter(scheduled_at__date=today, is_stat=True).count()
    urgent_alerts = stat_count + critical_count

    volume_trend = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = Appointment.objects.filter(scheduled_at__date=day).count()
        volume_trend.append(count)

    schedule_qs = Appointment.objects.filter(scheduled_at__date=today).select_related('patient', 'doctor').order_by('scheduled_at')[:8]
    schedule = AppointmentSerializer(schedule_qs, many=True).data

    kind_to_label = {
        'visit': 'Visit Report',
        'prescription': 'Prescription Note',
        'lab': 'Lab Result',
        'admin': 'Admin Note',
    }
    kind_to_uppercase = {
        'visit': 'PATIENT',
        'prescription': 'PRESCRIPTION',
        'lab': 'BLOOD',
        'admin': 'IMAGING',
    }
    recent_reports = []
    for log in ActivityLog.objects.all().select_related('user')[:5]:
        recent_reports.append({
            'id': str(log.id),
            'title': kind_to_label.get(log.action_type, log.message[:32] or 'Report'),
            'subtitle': log.message,
            'kind': kind_to_uppercase.get(log.action_type, 'PATIENT'),
        })

    return Response({
        'total_appointments': total_appointments,
        'pending_results': pending_results,
        'urgent_alerts': urgent_alerts,
        'critical_items_pending': critical_count,
        'volume_trend': volume_trend,
        'schedule': schedule,
        'recent_reports': recent_reports,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def clinic_analytics(request):
    today = timezone.now().date()
    patient_growth = []
    for i in range(7, -1, -1):
        week_end = today - timedelta(days=i * 7)
        week_start = week_end - timedelta(days=7)
        count = Patient.objects.filter(created_at__date__gte=week_start, created_at__date__lte=week_end).count()
        patient_growth.append(count)

    distribution_qs = Appointment.objects.values('kind').annotate(count=Count('id'))
    appointment_distribution = [
        {'label': item['kind'], 'value': item['count']} for item in distribution_qs
    ]

    top_qs = (
        Patient.objects.exclude(diagnosis='')
        .values('diagnosis')
        .annotate(count=Count('id'))
        .order_by('-count')[:5]
    )
    top_diagnoses = [
        {'name': item['diagnosis'], 'count': item['count'], 'trend': '+5%'}
        for item in top_qs
    ]

    return Response({
        'patient_growth': patient_growth,
        'appointment_distribution': appointment_distribution,
        'top_diagnoses': top_diagnoses,
    })
