from django.urls import path
from . import views

urlpatterns = [
    path('servers/', views.ServerListView.as_view()),
    path('servers/<uuid:pk>/', views.ServerDetailView.as_view()),

    path('logs/transactions/', views.TransactionLogListView.as_view()),
    path('logs/processing/', views.ProcessingLogListView.as_view()),
    path('logs/application/', views.ApplicationLogListView.as_view()),
    path('logs/exceptions/', views.ExceptionLogListView.as_view()),

    path('metrics/summary/', views.MetricsSummaryView.as_view()),
    path('metrics/telemetry/', views.TelemetryListView.as_view()),
    path('metrics/services/', views.ServicesStatusView.as_view()),
]
