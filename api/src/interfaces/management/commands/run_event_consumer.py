import logging
from django.core.management.base import BaseCommand
from src.infrastructure.messaging.consumer import RabbitMQEventConsumer
from src.infrastructure.websocket.broadcaster import broadcast_sync
from src.infrastructure.persistence.models import (
    TransactionLogModel, ProcessingLogModel, ApplicationLogModel,
    ExceptionLogModel, TelemetryModel
)

logger = logging.getLogger(__name__)


def handle_server_status(payload: dict):
    from src.infrastructure.persistence.models import ServerModel
    server_id = payload.get('server_id')
    new_status = payload.get('status', 'unknown')
    try:
        ServerModel.objects.filter(pk=server_id).update(status=new_status)
    except Exception:
        logger.error('Failed to update server status', exc_info=True)
    broadcast_sync('server_status', {'server_id': server_id, 'status': new_status})


def handle_transaction_log(payload: dict):
    try:
        TransactionLogModel.objects.create(
            message=payload.get('message', ''),
            duration_ms=payload.get('duration_ms'),
            correlation_id=payload.get('correlation_id', ''),
        )
    except Exception:
        logger.error('Failed to save transaction log', exc_info=True)
    broadcast_sync('log_entry', {**payload, 'log_type': 'transaction'})


def handle_processing_log(payload: dict):
    try:
        ProcessingLogModel.objects.create(
            message=payload.get('message', ''),
            level=payload.get('level', 'INFO'),
            module=payload.get('module', ''),
            duration_ms=payload.get('duration_ms'),
        )
    except Exception:
        logger.error('Failed to save processing log', exc_info=True)
    broadcast_sync('log_entry', {**payload, 'log_type': 'processing'})


def handle_application_log(payload: dict):
    try:
        ApplicationLogModel.objects.create(
            message=payload.get('message', ''),
            level=payload.get('level', 'INFO'),
            module=payload.get('module', ''),
        )
    except Exception:
        logger.error('Failed to save application log', exc_info=True)
    broadcast_sync('log_entry', {**payload, 'log_type': 'application'})


def handle_exception_log(payload: dict):
    try:
        ExceptionLogModel.objects.create(
            message=payload.get('message', ''),
            exception_type=payload.get('exception_type', 'Unknown'),
            traceback=payload.get('traceback', ''),
            module=payload.get('module', ''),
        )
    except Exception:
        logger.error('Failed to save exception log', exc_info=True)
    broadcast_sync('log_entry', {**payload, 'log_type': 'exception'})


def handle_telemetry(payload: dict):
    try:
        TelemetryModel.objects.create(
            requests_per_min=payload.get('requests_per_min', 0),
            avg_latency_ms=payload.get('avg_latency_ms', 0),
            error_rate=payload.get('error_rate', 0),
        )
    except Exception:
        logger.error('Failed to save telemetry', exc_info=True)
    broadcast_sync('metric_update', {'type': 'telemetry', 'data': payload})


class Command(BaseCommand):
    help = 'Consume events from Core service via RabbitMQ and relay to WebSocket clients'

    def handle(self, *args, **options):
        consumer = RabbitMQEventConsumer()
        consumer.register('ServerStatusChanged', handle_server_status)
        consumer.register('TransactionLogEvent', handle_transaction_log)
        consumer.register('ProcessingLogEvent', handle_processing_log)
        consumer.register('ApplicationLogEvent', handle_application_log)
        consumer.register('ExceptionLogEvent', handle_exception_log)
        consumer.register('TelemetryEvent', handle_telemetry)

        self.stdout.write(self.style.SUCCESS('API event consumer started. Ctrl+C to stop.'))
        thread = consumer.start()
        try:
            thread.join()
        except KeyboardInterrupt:
            consumer.stop()
            self.stdout.write(self.style.WARNING('Stopped.'))
