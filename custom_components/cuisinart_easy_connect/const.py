"""Constants for the Cuisinart Easy Connect integration."""

from datetime import timedelta
from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "cuisinart_easy_connect"
MANUFACTURER = "Cuisinart"
MODEL = "CGWM-043"

DEFAULT_SCAN_INTERVAL = timedelta(seconds=5)

BASE_BLUETOOTH_UUID = "0000{}-0000-1000-8000-00805f9b34fb"

SHORT_SERVICE_UUIDS = {
    "ffc0",
    "ff90",
    "ffe0",
}

SERVICE_UUIDS = {
    BASE_BLUETOOTH_UUID.format("ffc0"),
    BASE_BLUETOOTH_UUID.format("ff90"),
    BASE_BLUETOOTH_UUID.format("ffe0"),
    "5833ff01-9b8b-5191-6142-22a4536ef123",
}

LOCAL_NAME_PREFIXES = {
    "tfg",
}

CHARACTERISTICS_READ = {
    "2a23",
    "2a26",
}

CHARACTERISTICS_NOTIFY = {
    "ffe4",
}

ASCII_CHARACTERISTICS = {
    "2a26",
}
