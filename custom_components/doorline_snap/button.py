import asyncio
from homeassistant.components.button import ButtonEntity
from .const import DOMAIN
from .entity import DoorLineBaseEntity


_BUZZER_MODES = (
    ("beep", "Normal", 300, 900, 1, 0),
    ("shortbeep", "Kurz", 150, 900, 1, 0),
    ("longbeep", "Lang", 1000, 900, 1, 0),
    ("extralong", "Extralang", 1000, 900, 1, 0),
    ("doublebeep", "Doppel", 150, 900, 2, 0.5),
    ("tripplebeep", "Dreifach", 150, 900, 3, 0.5),
)


class DoorlineBuzzerButton(DoorLineBaseEntity, ButtonEntity):
    def __init__(self, hass, entry, ws_client, mode, display_name, duration, frequency, count, pause, entry_id):
        self.hass = hass
        super().__init__(entry)
        self.ws_client = ws_client
        self._mode = mode
        self._duration = duration
        self._frequency = frequency
        self._count = count
        self._pause = pause
        self._attr_name = f"Buzzer: {display_name}"
        self._attr_unique_id = f"doorline_snap_buzzer_{mode}_{entry_id}"

    async def async_press(self):
        for _ in range(self._count):
            await self.ws_client.send({
                "ev": "HMI_BEEP_TRIGGER",
                "e_duration": self._duration,
                "e_frequency": self._frequency,
            })
            if self._pause and _ < self._count - 1:
                await asyncio.sleep(self._pause)


_BACKLIGHT_MODES = (
    ("beep", "Normal", 300, 1, 0),
    ("shortbeep", "Kurz", 150, 1, 0),
    ("longbeep", "Lang", 1000, 1, 0),
    ("extralong", "Extralang", 1000, 1, 0),
    ("doublebeep", "Doppel", 150, 2, 0.5),
    ("tripplebeep", "Dreifach", 150, 3, 0.5),
)


class DoorlineBacklightButton(ButtonEntity):
    def __init__(self, hass, entry, ws_client, mode, display_name, duration, count, pause, entry_id):
        self.hass = hass
        self._entry_id = entry.entry_id
        self.ws_client = ws_client
        self._mode = mode
        self._duration = duration
        self._count = count
        self._pause = pause
        self._attr_name = f"LED Taste: {display_name}"
        self._attr_unique_id = f"doorline_snap_backlight_{mode}_{entry_id}"

    async def async_press(self):
        for _ in range(self._count):
            await self.ws_client.send({
                "ev": "HMI_BACKLIGHT_TRIGGER",
                "e_duration": self._duration,
            })
            if self._pause and _ < self._count - 1:
                await asyncio.sleep(self._pause)


async def async_setup_entry(hass, entry, async_add_entities):
    entry_data = hass.data[DOMAIN][entry.entry_id]
    ws_client = entry_data["ws"]
    entities = []
    for (mode, display_name, duration, frequency, count, pause) in _BUZZER_MODES:
        entities.append(DoorlineBuzzerButton(
            hass, entry, ws_client, mode, display_name, duration, frequency, count, pause, entry.entry_id
        ))
    for (mode, display_name, duration, count, pause) in _BACKLIGHT_MODES:
        entities.append(DoorlineBacklightButton(
            hass, entry, ws_client, mode, display_name, duration, count, pause, entry.entry_id
        ))
    async_add_entities(entities)
