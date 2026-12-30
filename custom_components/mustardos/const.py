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
