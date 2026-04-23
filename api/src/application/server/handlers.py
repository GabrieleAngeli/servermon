import logging
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from src.domain.server.entities import Server
from src.domain.server.repositories import ServerRepository
from src.domain.server.events import ServerCreated, ServerUpdated, ServerDeleted
from src.infrastructure.messaging.publisher import EventPublisher
from .commands import CreateServerCommand, UpdateServerCommand, DeleteServerCommand
from .queries import GetAllServersQuery, GetServerByIdQuery

logger = logging.getLogger(__name__)


class ServerNotFoundError(Exception):
    pass


class ServerCommandHandler:
    def __init__(self, repo: ServerRepository, publisher: EventPublisher):
        self._repo = repo
        self._publisher = publisher

    def handle_create(self, cmd: CreateServerCommand) -> Server:
        server = Server(
            name=cmd.name,
            host=cmd.host,
            port=cmd.port,
            environment=cmd.environment,
            description=cmd.description,
        )
        saved = self._repo.save(server)
        try:
            self._publisher.publish(ServerCreated(
                server_id=saved.id,
                name=saved.name,
                occurred_at=datetime.utcnow()
            ))
        except Exception:
            logger.warning('Failed to publish ServerCreated event', exc_info=True)
        return saved

    def handle_update(self, cmd: UpdateServerCommand) -> Server:
        server = self._repo.find_by_id(cmd.server_id)
        if server is None:
            raise ServerNotFoundError(f'Server {cmd.server_id} not found')
        server.update(
            name=cmd.name,
            host=cmd.host,
            port=cmd.port,
            environment=cmd.environment,
            description=cmd.description,
        )
        saved = self._repo.save(server)
        try:
            self._publisher.publish(ServerUpdated(server_id=saved.id, occurred_at=datetime.utcnow()))
        except Exception:
            logger.warning('Failed to publish ServerUpdated event', exc_info=True)
        return saved

    def handle_delete(self, cmd: DeleteServerCommand) -> None:
        if not self._repo.exists(cmd.server_id):
            raise ServerNotFoundError(f'Server {cmd.server_id} not found')
        self._repo.delete(cmd.server_id)
        try:
            self._publisher.publish(ServerDeleted(server_id=cmd.server_id, occurred_at=datetime.utcnow()))
        except Exception:
            logger.warning('Failed to publish ServerDeleted event', exc_info=True)


class ServerQueryHandler:
    def __init__(self, repo: ServerRepository):
        self._repo = repo

    def handle_get_all(self, query: GetAllServersQuery) -> List[Server]:
        return self._repo.find_all()

    def handle_get_by_id(self, query: GetServerByIdQuery) -> Optional[Server]:
        server = self._repo.find_by_id(query.server_id)
        if server is None:
            raise ServerNotFoundError(f'Server {query.server_id} not found')
        return server
