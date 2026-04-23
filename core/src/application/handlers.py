import logging
import time
from datetime import datetime, timezone
from uuid import uuid4

from src.domain.processing.entities import ProcessingContext, CommandType
from src.domain.processing.services import ServerStatusChecker
from src.infrastructure.messaging.publisher import RabbitMQEventPublisher

logger = logging.getLogger(__name__)


class CoreCommandHandler:
    def __init__(self, publisher: RabbitMQEventPublisher):
        self._publisher = publisher
        self._checker = ServerStatusChecker()

    def handle(self, command: str, payload: dict, correlation_id: str = None) -> dict:
        ctx = ProcessingContext(
            command_type=CommandType(command) if command in CommandType._value2member_map_ else CommandType.CHECK_STATUS,
            correlation_id=correlation_id or str(uuid4()),
            payload=payload,
        )
        try:
            result = self._dispatch(command, payload, ctx)
            ctx.complete(success=True)
            self._emit_processing_log(ctx)
            return result
        except Exception as e:
            ctx.complete(success=False)
            self._emit_exception_log(ctx, e)
            raise

    def _dispatch(self, command: str, payload: dict, ctx: ProcessingContext) -> dict:
        if command == 'check_status':
            return self._check_status(payload, ctx)
        elif command == 'check_all_statuses':
            return self._check_all_statuses(ctx)
        else:
            logger.warning('Unknown command: %s', command)
            return {'status': 'ignored', 'command': command}

    def _check_status(self, payload: dict, ctx: ProcessingContext) -> dict:
        server_id = payload.get('server_id')
        host = payload.get('host', 'localhost')
        port = int(payload.get('port', 22))
        status = self._checker.check(host, port)
        self._publisher.publish_event('ServerStatusChanged', {
            'server_id': server_id,
            'status': status,
            'occurred_at': datetime.now(timezone.utc).isoformat(),
        })
        return {'server_id': server_id, 'status': status}

    def _check_all_statuses(self, ctx: ProcessingContext) -> dict:
        from src.infrastructure.persistence.models import ServerModel
        servers = ServerModel.objects.values('id', 'host', 'port')
        results = []
        for s in servers:
            status = self._checker.check(s['host'], s['port'])
            self._publisher.publish_event('ServerStatusChanged', {
                'server_id': str(s['id']),
                'status': status,
                'occurred_at': datetime.now(timezone.utc).isoformat(),
            })
            results.append({'server_id': str(s['id']), 'status': status})
        return {'checked': len(results), 'results': results}

    def _emit_processing_log(self, ctx: ProcessingContext):
        try:
            self._publisher.publish_event('ProcessingLogEvent', {
                'message': f'Command {ctx.command_type.value} completed in {ctx.duration_ms:.1f}ms',
                'level': 'INFO',
                'module': 'core.handler',
                'duration_ms': ctx.duration_ms,
                'correlation_id': ctx.correlation_id,
            })
        except Exception:
            logger.debug('Failed to emit processing log', exc_info=True)

    def _emit_exception_log(self, ctx: ProcessingContext, exc: Exception):
        import traceback
        try:
            self._publisher.publish_event('ExceptionLogEvent', {
                'message': str(exc),
                'exception_type': type(exc).__name__,
                'traceback': traceback.format_exc(),
                'module': 'core.handler',
            })
        except Exception:
            logger.debug('Failed to emit exception log', exc_info=True)
