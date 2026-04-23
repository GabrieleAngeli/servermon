import json
import logging
from datetime import datetime
from uuid import UUID

import pika
from django.conf import settings

logger = logging.getLogger(__name__)


def _default(obj):
    if isinstance(obj, (UUID, datetime)):
        return str(obj)
    raise TypeError


class RabbitMQEventPublisher:
    _EXCHANGE = 'servermon.events'

    def __init__(self, url: str = None):
        self._url = url or settings.RABBITMQ_URL
        self._conn = None
        self._channel = None

    def _ensure_connected(self):
        if self._conn is None or self._conn.is_closed:
            params = pika.URLParameters(self._url)
            self._conn = pika.BlockingConnection(params)
            self._channel = self._conn.channel()
            self._channel.exchange_declare(exchange=self._EXCHANGE, exchange_type='topic', durable=True)

    def publish_event(self, event_type: str, payload: dict) -> None:
        try:
            self._ensure_connected()
            body = json.dumps(payload, default=_default).encode()
            self._channel.basic_publish(
                exchange=self._EXCHANGE,
                routing_key=event_type,
                body=body,
                properties=pika.BasicProperties(delivery_mode=2, content_type='application/json'),
            )
        except Exception:
            logger.error('Failed to publish event %s', event_type, exc_info=True)

    def publish_telemetry(self, data: dict) -> None:
        self.publish_event('TelemetryEvent', data)

    def close(self):
        try:
            if self._conn and not self._conn.is_closed:
                self._conn.close()
        except Exception:
            pass
