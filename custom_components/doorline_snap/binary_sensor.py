from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from .const import DOMAIN
from .entity import DoorLineBaseEntity
import logging

_LOGGER = logging.getLogger(__name__)


BUTTON01_EVENT_PRESS = "HMI_BUTTON01_STARTPRESS"
BUTTON01_EVENT_RELEASE = "HMI_BUTTON01_RELEASE"
BUTTON02_EVENT_PRESS = "HMI_BUTTON02_STARTPRESS"
BUTTON02_EVENT_RELEASE = "HMI_BUTTON02_RELEASE"
IO_EVENT = "IO_IN01_CHANGED"

async def async_setup_entry(hass, entry, async_add_entities):
    entry_data = hass.data[DOMAIN][entry.entry_id]
    if entry_data.get("binary_entities_added"):
        return True
    entry_data["binary_entities_added"] = True

    sensors = []
    host = entry.data["host"]

    button01_sensor = DoorLineButton01BinarySensor(entry, "Klingeltaste 1", host)
    button02_sensor = DoorLineButton02BinarySensor(entry, "Klingeltaste 2", host)
    io_sensor = DoorLineInput01BinarySensor(entry, "Schalteingang 1", host)
    conn_sensor = DoorLineSnapConnectionBinarySensor(entry, host)
    sensors += [button01_sensor, button02_sensor, io_sensor, conn_sensor]

    for sensor in sensors:
        entry_data.setdefault("subscribers", []).append(sensor)
    async_add_entities(sensors)

    async def handle_event(event):
        data = event.data
        ev = data.get("ev")
        if ev == BUTTON01_EVENT_PRESS:
            button01_sensor.set_pressed()
        elif ev == BUTTON01_EVENT_RELEASE:
            button01_sensor.set_released(data.get("e_duration"))
        if ev == BUTTON02_EVENT_PRESS:
            button02_sensor.set_pressed()
        elif ev == BUTTON02_EVENT_RELEASE:
            button02_sensor.set_released(data.get("e_duration"))
        elif ev == IO_EVENT:
            io_sensor.set_state(data.get("io_in01"))

    unsub1 = hass.bus.async_listen(f"{DOMAIN}_event_{entry.entry_id}", handle_event)

    async def handle_state_event(event):
        state = event.data.get("state")
        for sensor in sensors:
            sensor.set_available(state)

    unsub2 = hass.bus.async_listen(f"{DOMAIN}_connection_state_{entry.entry_id}", handle_state_event)
    entry_data.setdefault("event_unsubs", []).extend([unsub1, unsub2])
    return True

class DoorLineButton01BinarySensor(DoorLineBaseEntity, BinarySensorEntity):
    """BinarySensor für Klingeltaste 1"""

    def __init__(self, entry, name, host):
        super().__init__(entry)
        self._attr_name = name
        self._attr_unique_id = f"{host}_button1"
        self._is_on = False
        self._last_duration_ms = None
        self._attr_device_class = "opening"
        self._attr_available = False
        self._pending_available = None

    async def async_added_to_hass(self):
        if self._pending_available is not None:
            self.set_available(self._pending_available)

    @property
    def is_on(self):
        return not self._is_on

    @property
    def extra_state_attributes(self):
        if self._last_duration_ms is not None:
            return {"last_press_duration_ms": self._last_duration_ms}
        return {}

    def set_pressed(self):
        self._is_on = True
        self.async_write_ha_state()

    def set_released(self, duration=None):
        self._is_on = False
        if duration is not None:
            self._last_duration_ms = duration
        self.async_write_ha_state()

    def set_available(self, available):
        if not hasattr(self, "hass") or self.hass is None:
            self._pending_available = available
            return
        self._attr_available = available
        self.async_write_ha_state()

class DoorLineButton02BinarySensor(DoorLineBaseEntity, BinarySensorEntity):
    """BinarySensor für Klingeltaste 2"""

    def __init__(self, entry, name, host):
        super().__init__(entry)
        self._attr_name = name
        self._attr_unique_id = f"{host}_button2"
        self._is_on = False
        self._last_duration_ms = None
        self._attr_device_class = "opening"
        self._attr_available = False
        self._pending_available = None

    async def async_added_to_hass(self):
        if self._pending_available is not None:
            self.set_available(self._pending_available)

    @property
    def is_on(self):
        return not self._is_on

    @property
    def extra_state_attributes(self):
        if self._last_duration_ms is not None:
            return {"last_press_duration_ms": self._last_duration_ms}
        return {}

    def set_pressed(self):
        self._is_on = True
        self.async_write_ha_state()

    def set_released(self, duration=None):
        self._is_on = False
        if duration is not None:
            self._last_duration_ms = duration
        self.async_write_ha_state()

    def set_available(self, available):
        if not hasattr(self, "hass") or self.hass is None:
            self._pending_available = available
            return
        self._attr_available = available
        self.async_write_ha_state()

class DoorLineInput01BinarySensor(DoorLineBaseEntity, BinarySensorEntity):
    def __init__(self, entry, name, host):
        super().__init__(entry)
        self._attr_name = name
        self._attr_unique_id = f"{host}_input01"
        self._state = False
        self._attr_device_class = "opening"
        self._attr_available = False
        self._pending_available = None

    async def async_added_to_hass(self):
        if self._pending_available is not None:
            self.set_available(self._pending_available)

    @property
    def is_on(self):
        return not self._state

    def set_state(self, state):
        self._state = state
        self.async_write_ha_state()

    def set_available(self, available):
        if not hasattr(self, "hass") or self.hass is None:
            self._pending_available = available
            return
        self._attr_available = available
        self.async_write_ha_state()

class DoorLineSnapConnectionBinarySensor(DoorLineBaseEntity, BinarySensorEntity):
    """BinarySensor für Verbindung zum Gerät"""

    def __init__(self, entry, host):
        super().__init__(entry)
        self._attr_name = "DoorLine Snap Verbindung"
        self._attr_unique_id = f"{host}_conn_sensor"
        self._state = False
        self._attr_device_class = "connectivity"
        self._attr_available = True

    @property
    def is_on(self):
        return self._state

    def set_available(self, available):
        self._state = available
        _LOGGER.info(f"Connection set_available(): {available}")
        self.async_write_ha_state()
