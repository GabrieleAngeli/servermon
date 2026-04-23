from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class LogLevel(str, Enum):
    DEBUG = 'DEBUG'
    INFO = 'INFO'
    WARNING = 'WARNING'
    ERROR = 'ERROR'
    CRITICAL = 'CRITICAL'


@dataclass
class TransactionLog:
    message: str
    id: UUID = field(default_factory=uuid4)
    duration_ms: Optional[float] = None
    correlation_id: Optional[str] = None
    server_id: Optional[UUID] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ProcessingLog:
    message: str
    level: LogLevel = LogLevel.INFO
    id: UUID = field(default_factory=uuid4)
    module: str = ''
    duration_ms: Optional[float] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ApplicationLog:
    message: str
    level: LogLevel = LogLevel.INFO
    id: UUID = field(default_factory=uuid4)
    module: str = ''
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ExceptionLog:
    message: str
    exception_type: str
    id: UUID = field(default_factory=uuid4)
    traceback: str = ''
    module: str = ''
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class MetricSnapshot:
    requests_sent: int = 0
    requests_received: int = 0
    avg_processing_ms: float = 0.0
    exception_count: int = 0
    accounting_log_count: int = 0
    timestamp: datetime = field(default_factory=datetime.utcnow)
