from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from .entities import Server


class ServerRepository(ABC):
    @abstractmethod
    def find_all(self) -> List[Server]: ...

    @abstractmethod
    def find_by_id(self, server_id: UUID) -> Optional[Server]: ...

    @abstractmethod
    def save(self, server: Server) -> Server: ...

    @abstractmethod
    def delete(self, server_id: UUID) -> None: ...

    @abstractmethod
    def exists(self, server_id: UUID) -> bool: ...
