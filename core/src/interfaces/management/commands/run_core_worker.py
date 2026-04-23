import logging
import threading
import time
from datetime import datetime, timezone

from django.core.management.base import BaseCommand

from src.application.handlers import CoreCommandHandler
from src.infrastructure.messaging.consumer import RabbitMQCommandConsumer
from src.infrastructure.messaging.publisher import RabbitMQEventPublisher

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Run Core domain worker: processes commands from broker and emits events'

    def handle(self, *args, **options):
        publisher = RabbitMQEventPublisher()
        handler = CoreCommandHandler(publisher)
        consumer = RabbitMQCommandConsumer()
        consumer.set_handler(handler.handle)

        # Periodic telemetry emitter
        stop_event = threading.Event()
        telemetry_thread = threading.Thread(
            target=self._telemetry_loop,
            args=(publisher, stop_event),
            daemon=True
        )
        telemetry_thread.start()

        # Periodic status checker
        status_thread = threading.Thread(
            target=self._status_loop,
            args=(handler, stop_event),
            daemon=True
        )
        status_thread.start()

        self.stdout.write(self.style.SUCCESS('Core worker started. Ctrl+C to stop.'))
        try:
            consumer.run_blocking()
        except KeyboardInterrupt:
            stop_event.set()
            consumer.stop()
            publisher.close()
            self.stdout.write(self.style.WARNING('Core worker stopped.'))

    def _telemetry_loop(self, publisher: RabbitMQEventPublisher, stop: threading.Event):
        import random
        while not stop.is_set():
            try:
                publisher.publish_telemetry({
                    'ts': datetime.now(timezone.utc).isoformat(),
                    'requests_per_min': round(random.uniform(10, 100), 1),
                    'avg_latency_ms': round(random.uniform(5, 200), 1),
                    'error_rate': round(random.uniform(0, 5), 2),
                })
            except Exception:
                logger.debug('Telemetry emit failed', exc_info=True)
            stop.wait(30)

    def _status_loop(self, handler: CoreCommandHandler, stop: threading.Event):
        while not stop.is_set():
            try:
                handler.handle('check_all_statuses', {})
            except Exception:
                logger.debug('Status check loop error', exc_info=True)
            stop.wait(60)
