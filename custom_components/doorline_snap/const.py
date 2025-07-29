from homeassistant.components.devolo_home_network.const import PRODUCT

DOMAIN = "doorline_snap"
DEFAULT_HOST = "doorline-snap.local"
DEFAULT_PORT = 80
DEFAULT_PIN = "0000"

MANUFACTURER = "Telegärtner Elektronik"
PRODUCT_NAME = "DoorLine Snap"

WS_URL = "ws://{host}:{port}/api/ws?pin={pin}"
