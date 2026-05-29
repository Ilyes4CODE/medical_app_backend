from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/dashboard/', include('analytics.dashboard_urls')),
    path('api/patients/', include('patients.urls')),
    path('api/schedule/', include('schedule.urls')),
    path('api/prescriptions/', include('prescriptions.urls')),
    path('api/cabinet/', include('cabinet.urls')),
    path('api/analytics/', include('analytics.urls')),
    path('api/activity/', include('activity.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
