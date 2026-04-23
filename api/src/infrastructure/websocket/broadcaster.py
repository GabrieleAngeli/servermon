import asyncio
import json
import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

logger = logging.getLogger(__name__)

GROUP_MONITOR = 'monitor'


def broadcast_sync(event_type: str, payload: dict):
    """Thread-safe broadcast from sync context."""
    try:
        layer = get_channel_layer()
        async_to_sync(layer.group_send)(
            GROUP_MONITOR,
            {'type': 'monitor.event', 'data': {'type': event_type, 'payload': payload}}
        )
    except Exception:
        logger.error('Broadcast failed for %s', event_type, exc_info=True)
