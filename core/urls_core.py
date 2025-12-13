from django.urls import path
from .views import (
    AIRecommendationsView,
    DeviceControlView,
    DeviceStatesView,
    EnergyReadingsView,
    HealthCheckView,
)

urlpatterns = [
    path('health/', HealthCheckView.as_view(), name='health-check'),
    path('ai-recommendations/', AIRecommendationsView.as_view(), name='ai-recommendations'),
    path('device-control/', DeviceControlView.as_view(), name='device-control'),
    path('device-states/', DeviceStatesView.as_view(), name='device-states'),
    path('device-states/<str:device_id>/', DeviceStatesView.as_view(), name='device-state-detail'),
    path('energy-readings/', EnergyReadingsView.as_view(), name='energy-readings'),
]