import asyncio
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .websocket_client import DoorlineWebSocketClient
from .service_beep import async_handle_beep_service

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry):
    config = entry.data

    if DOMAIN not in hass.data:
        hass.data[DOMAIN] = {}

    if entry.entry_id in hass.data[DOMAIN]:
        old = hass.data[DOMAIN][entry.entry_id]
        if "ws" in old:
            await old["ws"].close()

    entry_data = {}
    hass.data[DOMAIN][entry.entry_id] = entry_data
    entry_data["subscribers"] = []
    entry_data["event_unsubs"] = []
    entry_data["connected"] = False

    async def message_handler(msg):
        if not entry_data.get("connected", False):
            connection_state_callback(True)
        hass.bus.async_fire(f"{DOMAIN}_event_{entry.entry_id}", msg)

    def connection_state_callback(state: bool):
        old_state = entry_data.get("connected", False)
        if state == old_state:
            return
        _LOGGER.info(f"DoorLine Snap connection state: {old_state} -> {state}")
        entry_data["connected"] = state
        for subscriber in entry_data["subscribers"]:
            _LOGGER.info(f"DoorLine Snap exec set_available()")
            subscriber.set_available(state)
        hass.bus.async_fire(f"{DOMAIN}_connection_state_{entry.entry_id}", {"state": state})

    ws_client = DoorlineWebSocketClient(
        config['host'], config['port'], config['pin'],
        message_callback=message_handler,
        connection_state_callback=connection_state_callback
    )
    entry_data["ws"] = ws_client

    await hass.config_entries.async_forward_entry_setups(
        entry, ["binary_sensor", "switch", "sensor", "button", "camera"]
    )

    hass.services.async_register(
        DOMAIN,
        "beep",
        async_handle_beep_service
    )



    ws_task = asyncio.create_task(ws_client.connect())
    entry_data["ws_task"] = ws_task

    async def handle_service(call):
        await ws_client.send(call.data.get("message"))



    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry):
    if DOMAIN in hass.data and entry.entry_id in hass.data[DOMAIN]:
        entry_data = hass.data[DOMAIN][entry.entry_id]
        if "ws" in entry_data:
            await entry_data["ws"].close()
        if "ws_task" in entry_data:
            entry_data["ws_task"].cancel()
        for unsub in entry_data.get("event_unsubs", []):
            unsub()
        hass.data[DOMAIN].pop(entry.entry_id)
        if not hass.data[DOMAIN]:
            hass.data.pop(DOMAIN)
    if DOMAIN not in hass.data or not hass.data[DOMAIN]:
        hass.services.async_remove(DOMAIN, "send_command")
    results = await asyncio.gather(
        hass.config_entries.async_forward_entry_unload(entry, "binary_sensor"),
        hass.config_entries.async_forward_entry_unload(entry, "switch"),
        hass.config_entries.async_forward_entry_unload(entry, "sensor"),
        hass.config_entries.async_forward_entry_unload(entry, "button"),
        hass.config_entries.async_forward_entry_unload(entry, "camera"),
    )
    return all(results)
