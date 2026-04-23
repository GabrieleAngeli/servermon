from typing import List, Optional
from uuid import UUID
from datetime import datetime

from src.domain.server.entities import Server
from src.domain.server.value_objects import ServerEnvironment, ServerStatus
from src.domain.server.repositories import ServerRepository
from src.domain.monitoring.entities import (
    TransactionLog, ProcessingLog, ApplicationLog, ExceptionLog, MetricSnapshot
)
from src.domain.monitoring.repositories import (
    TransactionLogRepository, ProcessingLogRepository,
    ApplicationLogRepository, ExceptionLogRepository, MetricsRepository
)
from .models import (
    ServerModel, TransactionLogModel, ProcessingLogModel,
    ApplicationLogModel, ExceptionLogModel, TelemetryModel
)


def _to_server(m: ServerModel) -> Server:
    s = Server(
        id=m.id,
        name=m.name,
        host=m.host,
        port=m.port,
        environment=ServerEnvironment(m.environment),
        description=m.description,
        status=ServerStatus(m.status) if m.status in ServerStatus._value2member_map_ else ServerStatus.UNKNOWN,
        created_at=m.created_at,
        updated_at=m.updated_at,
    )
    return s


class DjangoServerRepository(ServerRepository):
    def find_all(self) -> List[Server]:
        return [_to_server(m) for m in ServerModel.objects.all()]

    def find_by_id(self, server_id: UUID) -> Optional[Server]:
        try:
            return _to_server(ServerModel.objects.get(pk=server_id))
        except ServerModel.DoesNotExist:
            return None

    def save(self, server: Server) -> Server:
        m, _ = ServerModel.objects.update_or_create(
            pk=server.id,
            defaults={
                'name': server.name,
                'host': server.host,
                'port': server.port,
                'environment': server.environment.value,
                'description': server.description,
                'status': server.status.value,
            }
        )
        return _to_server(m)

    def delete(self, server_id: UUID) -> None:
        ServerModel.objects.filter(pk=server_id).delete()

    def exists(self, server_id: UUID) -> bool:
        return ServerModel.objects.filter(pk=server_id).exists()


class DjangoTransactionLogRepository(TransactionLogRepository):
    def save(self, log: TransactionLog) -> TransactionLog:
        TransactionLogModel.objects.create(
            id=log.id, message=log.message, duration_ms=log.duration_ms,
            correlation_id=log.correlation_id or '',
            server_id=log.server_id,
        )
        return log

    def find_recent(self, limit: int = 50) -> List[TransactionLog]:
        return [
            TransactionLog(id=m.id, message=m.message, duration_ms=m.duration_ms,
                           correlation_id=m.correlation_id, timestamp=m.timestamp)
            for m in TransactionLogModel.objects.all()[:limit]
        ]


class DjangoProcessingLogRepository(ProcessingLogRepository):
    def save(self, log: ProcessingLog) -> ProcessingLog:
        ProcessingLogModel.objects.create(
            id=log.id, message=log.message, level=log.level.value,
            module=log.module, duration_ms=log.duration_ms,
        )
        return log

    def find_recent(self, limit: int = 50) -> List[ProcessingLog]:
        from src.domain.monitoring.entities import LogLevel
        return [
            ProcessingLog(id=m.id, message=m.message,
                          level=LogLevel(m.level), module=m.module,
                          duration_ms=m.duration_ms, timestamp=m.timestamp)
            for m in ProcessingLogModel.objects.all()[:limit]
        ]


class DjangoApplicationLogRepository(ApplicationLogRepository):
    def save(self, log: ApplicationLog) -> ApplicationLog:
        ApplicationLogModel.objects.create(
            id=log.id, message=log.message, level=log.level.value, module=log.module,
        )
        return log

    def find_recent(self, limit: int = 50) -> List[ApplicationLog]:
        from src.domain.monitoring.entities import LogLevel
        return [
            ApplicationLog(id=m.id, message=m.message,
                           level=LogLevel(m.level), module=m.module, timestamp=m.timestamp)
            for m in ApplicationLogModel.objects.all()[:limit]
        ]


class DjangoExceptionLogRepository(ExceptionLogRepository):
    def save(self, log: ExceptionLog) -> ExceptionLog:
        ExceptionLogModel.objects.create(
            id=log.id, message=log.message, exception_type=log.exception_type,
            traceback=log.traceback, module=log.module,
        )
        return log

    def find_recent(self, limit: int = 50) -> List[ExceptionLog]:
        return [
            ExceptionLog(id=m.id, message=m.message, exception_type=m.exception_type,
                         traceback=m.traceback, module=m.module, timestamp=m.timestamp)
            for m in ExceptionLogModel.objects.all()[:limit]
        ]


class DjangoMetricsRepository(MetricsRepository):
    def get_summary(self) -> MetricSnapshot:
        from django.db.models import Avg, Count, Sum
        tx_count = TransactionLogModel.objects.count()
        avg_ms = TransactionLogModel.objects.aggregate(avg=Avg('duration_ms'))['avg'] or 0
        exc_count = ExceptionLogModel.objects.count()
        app_count = ApplicationLogModel.objects.count()
        return MetricSnapshot(
            requests_sent=tx_count,
            requests_received=tx_count,
            avg_processing_ms=round(avg_ms, 2),
            exception_count=exc_count,
            accounting_log_count=app_count,
        )

    def get_telemetry(self, limit: int = 30) -> List[dict]:
        return [
            {'ts': m.ts.isoformat(), 'requests_per_min': m.requests_per_min,
             'avg_latency_ms': m.avg_latency_ms, 'error_rate': m.error_rate}
            for m in TelemetryModel.objects.all()[:limit]
        ]
