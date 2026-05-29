from django.urls import path
from . import views

urlpatterns = [
    path('clinic/', views.clinic_analytics, name='clinic_analytics'),
]
