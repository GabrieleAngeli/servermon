from dataclasses import dataclass
from typing import Optional
from uuid import UUID
from src.domain.server.value_objects import ServerEnvironment


@dataclass(frozen=True)
class CreateServerCommand:
    name: str
    host: str
    port: int
    environment: ServerEnvironment
    description: str = ''


@dataclass(frozen=True)
class UpdateServerCommand:
    server_id: UUID
    name: Optional[str] = None
    host: Optional[str] = None
    port: Optional[int] = None
    environment: Optional[ServerEnvironment] = None
    description: Optional[str] = None


@dataclass(frozen=True)
class DeleteServerCommand:
    server_id: UUID
