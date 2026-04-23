import json
import logging
from typing import Callable

import pika
from django.conf import settings

logger = logging.getLogger(__name__)


class RabbitMQCommandConsumer:
    """Consumes commands from API via RabbitMQ and dispatches to handler."""
    _EXCHANGE = 'servermon.commands'
    _QUEUE = 'core.commands'

    def __init__(self, url: str = None):
        self._url = url or settings.RABBITMQ_URL
        self._handler: Callable = None
        self._running = False

    def set_handler(self, fn: Callable):
        self._handler = fn

    def run_blocking(self):
        self._running = True
        while self._running:
            try:
                params = pika.URLParameters(self._url)
                conn = pika.BlockingConnection(params)
                ch = conn.channel()
                ch.exchange_declare(exchange=self._EXCHANGE, exchange_type='direct', durable=True)
                ch.queue_declare(queue=self._QUEUE, durable=True)

                for cmd in ('check_status', 'check_all_statuses'):
                    ch.queue_bind(exchange=self._EXCHANGE, queue=self._QUEUE, routing_key=cmd)

                ch.basic_qos(prefetch_count=5)
                ch.basic_consume(queue=self._QUEUE, on_message_callback=self._on_message)
                logger.info('Core command consumer ready')
                ch.start_consuming()
            except Exception:
                logger.error('Core consumer error, retrying in 5s...', exc_info=True)
                import time
                time.sleep(5)

    def stop(self):
        self._running = False

    def _on_message(self, ch, method, props, body):
        command = method.routing_key
        try:
            payload = json.loads(body)
            reply_to = props.reply_to
            corr_id = props.correlation_id

            result = self._handler(command, payload, corr_id) if self._handler else {}

            if reply_to:
                ch.basic_publish(
                    exchange='',
                    routing_key=reply_to,
                    body=json.dumps(result).encode(),
                    properties=pika.BasicProperties(
                        correlation_id=corr_id,
                        content_type='application/json',
                    ),
                )
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception:
            logger.error('Error handling command %s', command, exc_info=True)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
