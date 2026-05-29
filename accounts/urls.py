from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('refresh/', views.RefreshView.as_view(), name='token_refresh'),
    path('me/', views.me, name='me'),
]
