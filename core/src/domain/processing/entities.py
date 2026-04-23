from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class CommandType(str, Enum):
    CREATE_SERVER = 'create_server'
    UPDATE_SERVER = 'update_server'
    DELETE_SERVER = 'delete_server'
    CHECK_STATUS = 'check_status'


@dataclass
class ProcessingContext:
    command_type: CommandType
    correlation_id: str
    payload: dict
    id: UUID = field(default_factory=uuid4)
    received_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    duration_ms: Optional[float] = None
    success: bool = False

    def complete(self, success: bool):
        self.completed_at = datetime.utcnow()
        if self.received_at:
            delta = self.completed_at - self.received_at
            self.duration_ms = delta.total_seconds() * 1000
        self.success = success
