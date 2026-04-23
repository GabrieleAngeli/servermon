import logging
import time
from uuid import UUID

from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from src.application.server.commands import CreateServerCommand, UpdateServerCommand, DeleteServerCommand
from src.application.server.queries import GetAllServersQuery, GetServerByIdQuery
from src.application.server.handlers import ServerCommandHandler, ServerQueryHandler, ServerNotFoundError
from src.application.monitoring.handlers import MonitoringQueryHandler
from src.application.monitoring.queries import (
    GetMetricsSummaryQuery, GetTelemetryQuery,
    GetTransactionLogsQuery, GetProcessingLogsQuery,
    GetApplicationLogsQuery, GetExceptionLogsQuery
)
from src.domain.server.value_objects import ServerEnvironment
from src.infrastructure.persistence.repositories import (
    DjangoServerRepository, DjangoTransactionLogRepository, DjangoProcessingLogRepository,
    DjangoApplicationLogRepository, DjangoExceptionLogRepository, DjangoMetricsRepository
)
from src.infrastructure.messaging.publisher import RabbitMQPublisher
from src.infrastructure.websocket.broadcaster import broadcast_sync
from .serializers import (
    ServerSerializer, TransactionLogSerializer, ProcessingLogSerializer,
    ApplicationLogSerializer, ExceptionLogSerializer, TelemetrySerializer
)
from src.infrastructure.persistence.models import (
    ServerModel, TransactionLogModel, ProcessingLogModel,
    ApplicationLogModel, ExceptionLogModel, TelemetryModel
)

logger = logging.getLogger(__name__)


def _record_transaction(message: str, duration_ms: float, server_id=None):
    """Persist a transaction log and broadcast real-time updates to WebSocket clients."""
    try:
        entry = TransactionLogModel.objects.create(
            message=message,
            duration_ms=round(duration_ms, 2),
            server_id=server_id,
        )
        broadcast_sync('log_entry', {
            'id': str(entry.id),
            'message': entry.message,
            'duration_ms': entry.duration_ms,
            'timestamp': entry.timestamp.isoformat(),
            'log_type': 'transaction',
        })
        snapshot = DjangoMetricsRepository().get_summary()
        broadcast_sync('metric_update', {
            'type': 'summary',
            'data': {
                'requests_sent': snapshot.requests_sent,
                'requests_received': snapshot.requests_received,
                'avg_processing_ms': snapshot.avg_processing_ms,
                'exception_count': snapshot.exception_count,
                'accounting_log_count': snapshot.accounting_log_count,
            },
        })
    except Exception:
        logger.warning('Failed to record transaction log', exc_info=True)


def _get_server_handler():
    repo = DjangoServerRepository()
    try:
        pub = RabbitMQPublisher()
    except Exception:
        from src.infrastructure.messaging.publisher import EventPublisher
        class NullPublisher(EventPublisher):
            def publish(self, event): pass
        pub = NullPublisher()
    return ServerCommandHandler(repo, pub), ServerQueryHandler(repo)


def _get_monitoring_handler():
    return MonitoringQueryHandler(
        DjangoTransactionLogRepository(),
        DjangoProcessingLogRepository(),
        DjangoApplicationLogRepository(),
        DjangoExceptionLogRepository(),
        DjangoMetricsRepository(),
    )


class ServerListView(APIView):
    def get(self, request):
        try:
            qs = ServerModel.objects.all()
            serializer = ServerSerializer(qs, many=True)
            return Response(serializer.data)
        except Exception as e:
            logger.error('Error fetching servers', exc_info=True)
            return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self, request):
        serializer = ServerSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            t0 = time.monotonic()
            cmd_handler, _ = _get_server_handler()
            cmd = CreateServerCommand(
                name=serializer.validated_data['name'],
                host=serializer.validated_data['host'],
                port=serializer.validated_data['port'],
                environment=ServerEnvironment(serializer.validated_data['environment']),
                description=serializer.validated_data.get('description', ''),
            )
            server = cmd_handler.handle_create(cmd)
            m = ServerModel.objects.get(pk=server.id)
            _record_transaction(
                f"CREATE server '{m.name}' ({m.host}:{m.port}) env={m.environment}",
                (time.monotonic() - t0) * 1000,
                server_id=m.id,
            )
            return Response(ServerSerializer(m).data, status=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error('Error creating server', exc_info=True)
            return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ServerDetailView(APIView):
    def _get_model(self, pk):
        try:
            return ServerModel.objects.get(pk=pk)
        except ServerModel.DoesNotExist:
            return None

    def get(self, request, pk):
        m = self._get_model(pk)
        if not m:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(ServerSerializer(m).data)

    def patch(self, request, pk):
        m = self._get_model(pk)
        if not m:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = ServerSerializer(m, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            t0 = time.monotonic()
            cmd_handler, _ = _get_server_handler()
            env = serializer.validated_data.get('environment')
            cmd = UpdateServerCommand(
                server_id=UUID(str(pk)),
                name=serializer.validated_data.get('name'),
                host=serializer.validated_data.get('host'),
                port=serializer.validated_data.get('port'),
                environment=ServerEnvironment(env) if env else None,
                description=serializer.validated_data.get('description'),
            )
            server = cmd_handler.handle_update(cmd)
            updated = ServerModel.objects.get(pk=server.id)
            _record_transaction(
                f"UPDATE server '{updated.name}' ({updated.host}:{updated.port})",
                (time.monotonic() - t0) * 1000,
                server_id=updated.id,
            )
            return Response(ServerSerializer(updated).data)
        except ServerNotFoundError:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error('Error updating server', exc_info=True)
            return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def delete(self, request, pk):
        try:
            m = self._get_model(pk)
            if not m:
                return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
            server_name = m.name
            t0 = time.monotonic()
            cmd_handler, _ = _get_server_handler()
            cmd_handler.handle_delete(DeleteServerCommand(server_id=UUID(str(pk))))
            _record_transaction(
                f"DELETE server '{server_name}' (id={pk})",
                (time.monotonic() - t0) * 1000,
            )
            return Response(status=status.HTTP_204_NO_CONTENT)
        except ServerNotFoundError:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error('Error deleting server', exc_info=True)
            return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class TransactionLogListView(APIView):
    def get(self, request):
        limit = int(request.query_params.get('limit', 50))
        qs = TransactionLogModel.objects.all()[:limit]
        return Response(TransactionLogSerializer(qs, many=True).data)


class ProcessingLogListView(APIView):
    def get(self, request):
        limit = int(request.query_params.get('limit', 50))
        qs = ProcessingLogModel.objects.all()[:limit]
        return Response(ProcessingLogSerializer(qs, many=True).data)


class ApplicationLogListView(APIView):
    def get(self, request):
        limit = int(request.query_params.get('limit', 50))
        qs = ApplicationLogModel.objects.all()[:limit]
        return Response(ApplicationLogSerializer(qs, many=True).data)


class ExceptionLogListView(APIView):
    def get(self, request):
        limit = int(request.query_params.get('limit', 50))
        qs = ExceptionLogModel.objects.all()[:limit]
        return Response(ExceptionLogSerializer(qs, many=True).data)


class MetricsSummaryView(APIView):
    def get(self, request):
        try:
            handler = _get_monitoring_handler()
            snapshot = handler.get_summary(GetMetricsSummaryQuery())
            return Response({
                'requests_sent': snapshot.requests_sent,
                'requests_received': snapshot.requests_received,
                'avg_processing_ms': snapshot.avg_processing_ms,
                'exception_count': snapshot.exception_count,
                'accounting_log_count': snapshot.accounting_log_count,
            })
        except Exception as e:
            logger.error('Error fetching metrics', exc_info=True)
            return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class TelemetryListView(APIView):
    def get(self, request):
        limit = int(request.query_params.get('limit', 30))
        qs = TelemetryModel.objects.all()[:limit]
        return Response(TelemetrySerializer(qs, many=True).data)


class ServicesStatusView(APIView):
    def get(self, request):
        return Response([
            {'name': 'API', 'healthy': True},
            {'name': 'CORE', 'healthy': True},
            {'name': 'BROKER', 'healthy': True},
            {'name': 'DB', 'healthy': True},
        ])
