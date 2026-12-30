"""Constants for the MustardOS integration."""

import logging
from datetime import timedelta

DOMAIN = "mustardos"
LOGGER = logging.getLogger(__package__)

SCAN_INTERVAL = timedelta(seconds=30)
REQUEST_TIMEOUT = 10

# Device details kept in the config entry, so that Home Assistant can start
# while the console is switched off.
CONF_MAC = "mac"
CONF_MODEL = "model"
CONF_SERIAL = "serial"

# Alert thresholds, set in the integration options.
CONF_TEMPERATURE_ALERT = "temperature_alert"
CONF_STORAGE_WARNING = "storage_warning"
CONF_STORAGE_ALERT = "storage_alert"
DEFAULT_TEMPERATURE_ALERT = 85
DEFAULT_STORAGE_WARNING = 80
DEFAULT_STORAGE_ALERT = 90
