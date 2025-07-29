import logging
import asyncio
import json
from aiohttp import ClientSession, WSMsgType
from .const import WS_URL


_LOGGER = logging.getLogger(__name__)

class DoorlineWebSocketClient:
    def __init__(self, host, port, pin, message_callback, connection_state_callback):
        self.host = host
        self.port = port
        self.pin = pin
        self.message_callback = message_callback
        self.connection_state_callback = connection_state_callback
        self.session = None
        self.ws = None
        self.connected = False
        self._watchdog_task = None
        self._watchdog_cancel = asyncio.Event()
        self._last_event = None

    async def connect(self):
        while True:
            try:
                url = WS_URL.format(host=self.host, port=self.port, pin=self.pin)
                self.session = ClientSession()
                self.ws = await self.session.ws_connect(url)
                self.connected = True
                _LOGGER.info(f"WebSocket connected: {url}")
                self.connection_state_callback(True)
                self._last_event = asyncio.get_event_loop().time()
                self._watchdog_cancel.clear()
                self._watchdog_task = asyncio.create_task(self._watchdog())
                await self.receive_loop()
            except Exception as exc:
                _LOGGER.warning(f"WebSocket connection failed: {exc}")
                self.connected = False
                self.connection_state_callback(False)
            try:
                if self.session:
                    await self.session.close()
            except Exception:
                pass
            self.ws = None
            self.session = None
            if self._watchdog_task:
                self._watchdog_cancel.set()
            _LOGGER.info("WebSocket reconnect in 10s...")
            await asyncio.sleep(10)

    async def receive_loop(self):
        async for msg in self.ws:
            if msg.type == WSMsgType.TEXT:
                try:
                    data = json.loads(msg.data)
                    self._last_event = asyncio.get_event_loop().time()
                    await self.message_callback(data)
                except Exception as exc:
                    _LOGGER.error(f"Error in message handler: {exc}")
                    continue
            elif msg.type in (WSMsgType.ERROR, WSMsgType.CLOSED):
                _LOGGER.warning(f"WebSocket closed (msg.type={msg.type})")
                break
        _LOGGER.info("WebSocket receive loop ended, will reconnect.")
        self.connected = False
        self.connection_state_callback(False)

    async def send(self, message):
        if self.ws and self.connected:
            await self.ws.send_json(message)

    async def close(self):
        if self._watchdog_task:
            self._watchdog_cancel.set()
        self.connected = False
        if self.ws:
            await self.ws.close()
        if self.session:
            await self.session.close()

    async def _watchdog(self):
        """Setze Verbindung auf getrennt, wenn >60s kein Event kam."""
        while not self._watchdog_cancel.is_set():
            await asyncio.sleep(5)
            if self.connected and self._last_event:
                age = asyncio.get_event_loop().time() - self._last_event
                if age > 40:
                    _LOGGER.warning("WebSocket watchdog: No event for 40s, forcing reconnect")
                    await self.close()
                    self.connection_state_callback(False)
                    break
