from homeassistant.core import ServiceCall
from .const import DOMAIN

async def async_handle_beep_service(call: ServiceCall):
    hass = call.hass
    data = call.data

    entry_data = next(iter(hass.data[DOMAIN].values()))
    ws_client = entry_data["ws"]

    duration = data.get("e_duration", 500)
    frequency = data.get("e_frequency", 900)

    await ws_client.send({
        "ev": "HMI_BEEP_TRIGGER",
        "e_duration": duration,
        "e_frequency": frequency,
    })
