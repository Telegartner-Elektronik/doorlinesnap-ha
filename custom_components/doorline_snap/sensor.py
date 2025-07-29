from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.entity import EntityCategory
from .const import DOMAIN
from .entity import DoorLineBaseEntity

SENSOR_DEFINITIONS = [
    # key,                  name,                       unit,   state_class,          device_class,       entity_category,                      count_key
    ("io_sensor_light",     "Umgebungshelligkeit",      "lx",   "measurement",        "illuminance",      None,                                   None),
    ("sys_uptime",          "System Uptime",            "s",    "measurement",        "duration",         None,                                   None),
    ("hmi_button01_elapsed","Zeit seit Klingel 1",      "s",    "measurement",        "duration",         None,           "hmi_button01_count"),
    ("hmi_button02_elapsed","Zeit seit Klingel 2",      "s",    "measurement",        "duration",         None,           "hmi_button02_count"),
    ("hmi_button01_count",  "Klingel 1 Zähler",         None,   "total_increasing",   None,               None,                                   None),
    ("hmi_button02_count",  "Klingel 2 Zähler",         None,   "total_increasing",   None,               None,                                   None),
    ("wlan_rssi",           "WLAN Signal",              "dBm",  "measurement",        "signal_strength",  None,                                   None),
    ("sys_fw_version",      "Firmware-Version",         None,   None,                 None,               EntityCategory.DIAGNOSTIC,              None),
    ("sys_type",            "Gerätename",               None,   None,                 None,               EntityCategory.DIAGNOSTIC,              None),
]

async def async_setup_entry(hass, entry, async_add_entities):
    entry_data = hass.data[DOMAIN][entry.entry_id]
    sensors = []
    host = entry.data["host"]
    for key, name, unit, state_class, device_class, category, count_key in SENSOR_DEFINITIONS:
        sensor = DoorLineSnapSensor(
            entry, key, f"DoorLine Snap {name}", host, unit, state_class, device_class, category, count_key
        )
        sensors.append(sensor)
        entry_data.setdefault("subscribers", []).append(sensor)
    async_add_entities(sensors)

    async def on_status_update(event):
        data = event.data
        if data.get("ev") == "MON_STATUS_INTERVAL":
            counts = {
                "hmi_button01_count": data.get("hmi_button01_count"),
                "hmi_button02_count": data.get("hmi_button02_count"),
            }
            for entity in sensors:
                await entity.async_update_state(data, counts)

    unsub1 = hass.bus.async_listen(f"{DOMAIN}_event_{entry.entry_id}", on_status_update)
    entry_data.setdefault("event_unsubs", []).extend([unsub1])
    return True

class DoorLineSnapSensor(DoorLineBaseEntity, SensorEntity):
    def __init__(self, entry, key, name, host, unit, state_class, device_class, entity_category, count_key=None):
        super().__init__(entry)
        self._attr_name = name
        self._attr_unit_of_measurement = unit
        self._attr_state_class = state_class if state_class else None
        self._attr_device_class = device_class if device_class else None
        self._attr_entity_category = entity_category if entity_category else None
        self._attr_unique_id = f"{host}_sensor_{key}"
        self._key = key
        self._count_key = count_key
        self._state = None
        self._attr_available = False
        self._pending_available = None

    @property
    def state(self):
        return self._state

    async def async_added_to_hass(self):
        if self._pending_available is not None:
            self.set_available(self._pending_available)

    def set_available(self, available):
        if not hasattr(self, "hass") or self.hass is None:
            self._pending_available = available
            return
        self._attr_available = available

    async def async_update_state(self, payload, counts):
        if self._count_key and self._key.endswith("_elapsed"):
            count_value = counts.get(self._count_key)
            if count_value in (None, 0):
                self._state = None
                self.async_write_ha_state()
                return
        value = payload.get(self._key)
        if value is not None:
            self._state = value
            self.async_write_ha_state()
