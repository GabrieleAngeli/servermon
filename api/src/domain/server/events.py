from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class ServerCreated:
    server_id: UUID
    name: str
    occurred_at: datetime


@dataclass(frozen=True)
class ServerUpdated:
    server_id: UUID
    occurred_at: datetime


@dataclass(frozen=True)
class ServerDeleted:
    server_id: UUID
    occurred_at: datetime


@dataclass(frozen=True)
class ServerStatusChanged:
    server_id: UUID
    status: str
    occurred_at: datetime
