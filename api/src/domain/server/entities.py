from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4
from .value_objects import ServerEnvironment, ServerStatus


@dataclass
class Server:
    name: str
    host: str
    port: int
    environment: ServerEnvironment
    id: UUID = field(default_factory=uuid4)
    description: str = ''
    status: ServerStatus = ServerStatus.UNKNOWN
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def update(self, name: Optional[str] = None, host: Optional[str] = None,
               port: Optional[int] = None, environment: Optional[ServerEnvironment] = None,
               description: Optional[str] = None) -> None:
        if name is not None:
            self.name = name
        if host is not None:
            self.host = host
        if port is not None:
            self.port = port
        if environment is not None:
            self.environment = environment
        if description is not None:
            self.description = description
        self.updated_at = datetime.utcnow()

    def apply_status(self, status: ServerStatus) -> None:
        self.status = status
        self.updated_at = datetime.utcnow()
