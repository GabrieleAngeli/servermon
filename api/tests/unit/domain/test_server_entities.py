import pytest
from datetime import datetime
from src.domain.server.entities import Server
from src.domain.server.value_objects import ServerEnvironment, ServerStatus


class TestServerEntity:
    def test_create_server_sets_defaults(self):
        server = Server(name='srv', host='10.0.0.1', port=22, environment=ServerEnvironment.PRODUCTION)
        assert server.status == ServerStatus.UNKNOWN
        assert server.description == ''
        assert server.id is not None

    def test_update_changes_name(self):
        server = Server(name='old', host='10.0.0.1', port=22, environment=ServerEnvironment.STAGING)
        prev_updated = server.updated_at
        server.update(name='new')
        assert server.name == 'new'
        assert server.updated_at >= prev_updated

    def test_update_partial_leaves_unchanged_fields(self):
        server = Server(name='srv', host='10.0.0.1', port=22, environment=ServerEnvironment.PRODUCTION)
        server.update(port=8080)
        assert server.name == 'srv'
        assert server.port == 8080

    def test_apply_status_updates_status(self):
        server = Server(name='srv', host='10.0.0.1', port=22, environment=ServerEnvironment.PRODUCTION)
        server.apply_status(ServerStatus.ONLINE)
        assert server.status == ServerStatus.ONLINE

    def test_update_with_none_values_changes_nothing(self):
        server = Server(name='srv', host='10.0.0.1', port=22, environment=ServerEnvironment.PRODUCTION)
        server.update(name=None, host=None)
        assert server.name == 'srv'
        assert server.host == '10.0.0.1'
