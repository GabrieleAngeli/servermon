import logging
import random
from typing import Optional
from uuid import UUID

logger = logging.getLogger(__name__)


class ServerStatusChecker:
    """Domain service: determines server status (simulated for demo)."""

    def check(self, host: str, port: int) -> str:
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex((host, port))
            sock.close()
            return 'online' if result == 0 else 'offline'
        except Exception as e:
            logger.debug('Status check failed for %s:%s — %s', host, port, e)
            return 'offline'
