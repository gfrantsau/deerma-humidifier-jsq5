DOMAIN = "deerma_humidifier_jsq5"
MODEL = "deerma.humidifier.jsq5"

CONF_TOKEN = "token"
CONF_POLL_INTERVAL = "poll_interval"

DEFAULT_POLL_INTERVAL = 10
MIN_POLL_INTERVAL = 5
MAX_POLL_INTERVAL = 120

MODE_OFF = "Off"
MODES = {
    "Low": 1,
    "Medium": 2,
    "High": 3,
    "Constant Humidity": 4,
}

DEVICE_FAULTS = {
    0: "No Faults",
    1: "Insufficient Water",
    2: "Water Tank Not Installed",
}
