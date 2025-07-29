from .const import DOMAIN, MANUFACTURER, PRODUCT_NAME

class DoorLineBaseEntity:
    def __init__(self, entry):
        self._entry_id = entry.entry_id
        self._host = entry.data["host"]
        self._port = entry.data.get("port", 80)

    @property
    def device_info(self):
        url = f"http://{self._host}" if self._port == 80 else f"http://{self._host}:{self._port}"
        return {
            "identifiers": {(DOMAIN, self._entry_id)},
            "name": f"{PRODUCT_NAME} ({self._entry_id})",
            "manufacturer": MANUFACTURER,
            "suggested_area": "Entrance",
            "model": PRODUCT_NAME,
            "configuration_url": url
        }
