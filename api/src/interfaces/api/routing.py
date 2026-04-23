from django.urls import path
from src.infrastructure.websocket.consumers import MonitorConsumer

websocket_urlpatterns = [
    path('ws/monitor/', MonitorConsumer.as_asgi()),
]
