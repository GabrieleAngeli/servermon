import json
import logging
import threading
from typing import Callable

import pika
from django.conf import settings

logger = logging.getLogger(__name__)


class RabbitMQEventConsumer:
    """Consumes domain events from Core and dispatches to registered handlers."""
    _EXCHANGE = 'servermon.events'
    _QUEUE = 'api.events'

    def __init__(self, url: str = None):
        self._url = url or settings.RABBITMQ_URL
        self._handlers: dict[str, Callable] = {}
        self._running = False

    def register(self, event_type: str, handler: Callable):
        self._handlers[event_type] = handler

    def start(self):
        self._running = True
        thread = threading.Thread(target=self._consume, daemon=True)
        thread.start()
        return thread

    def stop(self):
        self._running = False

    def _consume(self):
        while self._running:
            try:
                params = pika.URLParameters(self._url)
                conn = pika.BlockingConnection(params)
                ch = conn.channel()
                ch.exchange_declare(exchange=self._EXCHANGE, exchange_type='topic', durable=True)
                ch.queue_declare(queue=self._QUEUE, durable=True)
                ch.queue_bind(exchange=self._EXCHANGE, queue=self._QUEUE, routing_key='#')
                ch.basic_qos(prefetch_count=10)
                ch.basic_consume(queue=self._QUEUE, on_message_callback=self._on_message)
                logger.info('API event consumer started')
                ch.start_consuming()
            except Exception:
                logger.error('Event consumer error, retrying...', exc_info=True)
                import time
                time.sleep(5)

    def _on_message(self, ch, method, props, body):
        try:
            event_type = method.routing_key
            payload = json.loads(body)
            handler = self._handlers.get(event_type)
            if handler:
                handler(payload)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception:
            logger.error('Error processing message %s', method.routing_key, exc_info=True)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
