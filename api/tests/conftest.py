import pytest
from unittest.mock import MagicMock
from src.domain.server.entities import Server
from src.domain.server.value_objects import ServerEnvironment, ServerStatus
from src.infrastructure.messaging.publisher import EventPublisher


@pytest.fixture
def mock_publisher():
    pub = MagicMock(spec=EventPublisher)
    return pub


@pytest.fixture
def sample_server():
    return Server(
        name='test-server',
        host='192.168.1.1',
        port=22,
        environment=ServerEnvironment.PRODUCTION,
        description='Test server',
    )
