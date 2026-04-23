import pytest
from unittest.mock import MagicMock, patch
from uuid import uuid4

from src.application.server.commands import CreateServerCommand, UpdateServerCommand, DeleteServerCommand
from src.application.server.handlers import ServerCommandHandler, ServerQueryHandler, ServerNotFoundError
from src.domain.server.entities import Server
from src.domain.server.value_objects import ServerEnvironment, ServerStatus
from src.domain.server.repositories import ServerRepository
from src.infrastructure.messaging.publisher import EventPublisher


@pytest.fixture
def mock_repo():
    return MagicMock(spec=ServerRepository)


@pytest.fixture
def mock_pub():
    return MagicMock(spec=EventPublisher)


@pytest.fixture
def handler(mock_repo, mock_pub):
    return ServerCommandHandler(mock_repo, mock_pub)


@pytest.fixture
def query_handler(mock_repo):
    return ServerQueryHandler(mock_repo)


class TestCreateServer:
    def test_create_saves_server(self, handler, mock_repo, mock_pub):
        server = Server(name='srv', host='10.0.0.1', port=22, environment=ServerEnvironment.PRODUCTION)
        mock_repo.save.return_value = server

        cmd = CreateServerCommand(name='srv', host='10.0.0.1', port=22, environment=ServerEnvironment.PRODUCTION)
        result = handler.handle_create(cmd)

        mock_repo.save.assert_called_once()
        mock_pub.publish.assert_called_once()
        assert result.name == 'srv'

    def test_create_still_returns_server_if_publish_fails(self, handler, mock_repo, mock_pub):
        server = Server(name='srv', host='10.0.0.1', port=22, environment=ServerEnvironment.PRODUCTION)
        mock_repo.save.return_value = server
        mock_pub.publish.side_effect = RuntimeError('broker down')

        cmd = CreateServerCommand(name='srv', host='10.0.0.1', port=22, environment=ServerEnvironment.PRODUCTION)
        result = handler.handle_create(cmd)
        assert result.name == 'srv'


class TestUpdateServer:
    def test_update_raises_not_found(self, handler, mock_repo):
        mock_repo.find_by_id.return_value = None
        with pytest.raises(ServerNotFoundError):
            handler.handle_update(UpdateServerCommand(server_id=uuid4(), name='new'))

    def test_update_saves_changes(self, handler, mock_repo, mock_pub):
        server = Server(name='old', host='10.0.0.1', port=22, environment=ServerEnvironment.PRODUCTION)
        mock_repo.find_by_id.return_value = server
        mock_repo.save.return_value = server

        handler.handle_update(UpdateServerCommand(server_id=server.id, name='new'))
        mock_repo.save.assert_called_once()
        assert server.name == 'new'


class TestDeleteServer:
    def test_delete_raises_not_found(self, handler, mock_repo):
        mock_repo.exists.return_value = False
        with pytest.raises(ServerNotFoundError):
            handler.handle_delete(DeleteServerCommand(server_id=uuid4()))

    def test_delete_calls_repository(self, handler, mock_repo, mock_pub):
        srv_id = uuid4()
        mock_repo.exists.return_value = True
        handler.handle_delete(DeleteServerCommand(server_id=srv_id))
        mock_repo.delete.assert_called_once_with(srv_id)


class TestQueryHandler:
    def test_get_all_returns_list(self, query_handler, mock_repo):
        servers = [
            Server(name='a', host='10.0.0.1', port=22, environment=ServerEnvironment.PRODUCTION),
            Server(name='b', host='10.0.0.2', port=22, environment=ServerEnvironment.STAGING),
        ]
        mock_repo.find_all.return_value = servers
        from src.application.server.queries import GetAllServersQuery
        result = query_handler.handle_get_all(GetAllServersQuery())
        assert len(result) == 2

    def test_get_by_id_raises_if_missing(self, query_handler, mock_repo):
        mock_repo.find_by_id.return_value = None
        from src.application.server.queries import GetServerByIdQuery
        with pytest.raises(ServerNotFoundError):
            query_handler.handle_get_by_id(GetServerByIdQuery(server_id=uuid4()))
