import json
import logging

from channels.generic.websocket import AsyncWebsocketConsumer

logger = logging.getLogger(__name__)

GROUP_MONITOR = 'monitor'


class MonitorConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add(GROUP_MONITOR, self.channel_name)
        await self.accept()
        logger.debug('WS client connected: %s', self.channel_name)

    async def disconnect(self, code):
        await self.channel_layer.group_discard(GROUP_MONITOR, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        pass

    async def monitor_event(self, event):
        """Called by channel layer group_send from outside."""
        try:
            await self.send(text_data=json.dumps(event.get('data', {})))
        except Exception:
            logger.error('WS send error', exc_info=True)
