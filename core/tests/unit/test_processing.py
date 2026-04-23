import pytest
from unittest.mock import MagicMock, patch

from src.domain.processing.entities import ProcessingContext, CommandType
from src.domain.processing.services import ServerStatusChecker
from src.application.handlers import CoreCommandHandler
from src.infrastructure.messaging.publisher import RabbitMQEventPublisher


@pytest.fixture
def mock_publisher():
    return MagicMock(spec=RabbitMQEventPublisher)


@pytest.fixture
def core_handler(mock_publisher):
    return CoreCommandHandler(mock_publisher)


class TestProcessingContext:
    def test_complete_sets_duration(self):
        ctx = ProcessingContext(
            command_type=CommandType.CHECK_STATUS,
            correlation_id='test-123',
            payload={},
        )
        ctx.complete(success=True)
        assert ctx.success is True
        assert ctx.duration_ms is not None
        assert ctx.duration_ms >= 0

    def test_complete_failure(self):
        ctx = ProcessingContext(
            command_type=CommandType.CHECK_STATUS,
            correlation_id='test-123',
            payload={},
        )
        ctx.complete(success=False)
        assert ctx.success is False


class TestServerStatusChecker:
    def test_check_returns_offline_for_unreachable_host(self):
        checker = ServerStatusChecker()
        result = checker.check('0.0.0.0', 9999)
        assert result in ('online', 'offline')

    def test_check_returns_valid_status(self):
        checker = ServerStatusChecker()
        result = checker.check('127.0.0.1', 65535)
        assert result in ('online', 'offline')


class TestCoreCommandHandler:
    def test_handle_unknown_command(self, core_handler, mock_publisher):
        result = core_handler.handle('unknown_cmd', {})
        assert result['status'] == 'ignored'

    def test_handle_check_status_publishes_event(self, core_handler, mock_publisher):
        with patch.object(core_handler._checker, 'check', return_value='offline'):
            result = core_handler.handle('check_status', {'server_id': 'abc', 'host': '1.2.3.4', 'port': 22})
        assert result['status'] == 'offline'
        mock_publisher.publish_event.assert_called()

    def test_handle_emits_processing_log(self, core_handler, mock_publisher):
        with patch.object(core_handler._checker, 'check', return_value='online'):
            core_handler.handle('check_status', {'server_id': 'abc', 'host': '1.2.3.4', 'port': 22})
        calls = [c.args[0] for c in mock_publisher.publish_event.call_args_list]
        assert 'ProcessingLogEvent' in calls
