from abc import ABC, abstractmethod
from typing import List
from .entities import TransactionLog, ProcessingLog, ApplicationLog, ExceptionLog, MetricSnapshot


class TransactionLogRepository(ABC):
    @abstractmethod
    def save(self, log: TransactionLog) -> TransactionLog: ...

    @abstractmethod
    def find_recent(self, limit: int = 50) -> List[TransactionLog]: ...


class ProcessingLogRepository(ABC):
    @abstractmethod
    def save(self, log: ProcessingLog) -> ProcessingLog: ...

    @abstractmethod
    def find_recent(self, limit: int = 50) -> List[ProcessingLog]: ...


class ApplicationLogRepository(ABC):
    @abstractmethod
    def save(self, log: ApplicationLog) -> ApplicationLog: ...

    @abstractmethod
    def find_recent(self, limit: int = 50) -> List[ApplicationLog]: ...


class ExceptionLogRepository(ABC):
    @abstractmethod
    def save(self, log: ExceptionLog) -> ExceptionLog: ...

    @abstractmethod
    def find_recent(self, limit: int = 50) -> List[ExceptionLog]: ...


class MetricsRepository(ABC):
    @abstractmethod
    def get_summary(self) -> MetricSnapshot: ...

    @abstractmethod
    def get_telemetry(self, limit: int = 30) -> List[dict]: ...
