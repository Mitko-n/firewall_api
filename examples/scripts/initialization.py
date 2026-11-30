#!/usr/bin/env python3
"""Initiate connection to Sophos Firewall."""

from firewall_api import SophosFirewall

config = "../../.credentials/config.ini"

# Create firewall instance with context manager for safe resource handling
with SophosFirewall(config_path=config, config_section="Firewall") as firewall:
    print(firewall.read("Login"))
