from homeassistant.components.switch import SwitchEntity
from .const import DOMAIN
from .entity import DoorLineBaseEntity

class DoorlineRelaySwitch(DoorLineBaseEntity, SwitchEntity):
    def __init__(self, hass, entry, ws_client, relay_id):
        super().__init__(entry)
        self._attr_name = f"Relais {relay_id}"
        self._attr_unique_id = f"doorline_snap_relay_{relay_id}"
        self.hass = hass
        self.ws_client = ws_client
        self.relay_id = relay_id
        self._state = False

    @property
    def is_on(self):
        return self._state

    async def async_turn_on(self, **kwargs):
        ev = f"IO_OUT0{self.relay_id}_SET"
        await self.ws_client.send({
            "ev": ev,
            "e_state": True
        })
        self._state = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        ev = f"IO_OUT0{self.relay_id}_SET"
        await self.ws_client.send({
            "ev": ev,
            "e_state": False
        })
        self._state = False
        self.async_write_ha_state()

    async def update_state(self, state):
        self._state = state
        self.async_write_ha_state()


async def async_setup_entry(hass, entry, async_add_entities):
    entry_data = hass.data[DOMAIN][entry.entry_id]
    ws_client = entry_data["ws"]
    entities = [
        DoorlineRelaySwitch(hass, entry, ws_client, 1),
        DoorlineRelaySwitch(hass, entry, ws_client, 2)
    ]
    async_add_entities(entities)
