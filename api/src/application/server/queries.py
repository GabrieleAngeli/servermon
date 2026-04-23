from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetAllServersQuery:
    pass


@dataclass(frozen=True)
class GetServerByIdQuery:
    server_id: UUID
