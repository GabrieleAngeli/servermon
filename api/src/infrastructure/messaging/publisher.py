import json
import logging
from abc import ABC, abstractmethod
from dataclasses import asdict
from datetime import datetime
from typing import Any
from uuid import UUID

import pika
from django.conf import settings

logger = logging.getLogger(__name__)


def _default_encoder(obj):
    if isinstance(obj, (UUID, datetime)):
        return str(obj)
    raise TypeError(f'Cannot serialize {type(obj)}')


class EventPublisher(ABC):
    @abstractmethod
    def publish(self, event: Any) -> None: ...


class RabbitMQPublisher(EventPublisher):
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

    def publish(self, event: Any) -> None:
        try:
            self._ensure_connected()
            routing_key = type(event).__name__
            body = json.dumps(asdict(event), default=_default_encoder)
            self._channel.basic_publish(
                exchange=self._EXCHANGE,
                routing_key=routing_key,
                body=body.encode(),
                properties=pika.BasicProperties(delivery_mode=2, content_type='application/json'),
            )
            logger.debug('Published event %s', routing_key)
        except Exception:
            logger.error('Failed to publish event %s', type(event).__name__, exc_info=True)

    def close(self):
        try:
            if self._conn and not self._conn.is_closed:
                self._conn.close()
        except Exception:
            pass


class RabbitMQRPCClient:
    """Sync RPC call via RabbitMQ direct reply-to."""
    _EXCHANGE = 'servermon.commands'

    def __init__(self, url: str = None):
        self._url = url or settings.RABBITMQ_URL

    def call(self, command: str, payload: dict, timeout: float = 5.0) -> dict:
        params = pika.URLParameters(self._url)
        conn = pika.BlockingConnection(params)
        ch = conn.channel()
        ch.exchange_declare(exchange=self._EXCHANGE, exchange_type='direct', durable=True)

        response = {}
        import threading
        ev = threading.Event()

        def on_response(ch, method, props, body):
            response['data'] = json.loads(body)
            ev.set()

        ch.basic_consume(queue='amq.rabbitmq.reply-to', on_message_callback=on_response, auto_ack=True)

        body = json.dumps(payload, default=_default_encoder).encode()
        ch.basic_publish(
            exchange=self._EXCHANGE,
            routing_key=command,
            body=body,
            properties=pika.BasicProperties(
                reply_to='amq.rabbitmq.reply-to',
                delivery_mode=1,
                content_type='application/json',
            ),
        )

        deadline = timeout
        while not ev.is_set() and deadline > 0:
            conn.process_data_events(time_limit=0.5)
            deadline -= 0.5

        conn.close()
        if not ev.is_set():
            raise TimeoutError(f'RPC timeout for command {command}')
        return response.get('data', {})
