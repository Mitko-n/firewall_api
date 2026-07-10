"""Initiate connection to Sophos Firewall."""

from pathlib import Path

from firewall_api import SophosFirewall

# Get config path relative to this script
script_dir = Path(__file__).parent
config_path = str(script_dir / "../../.credentials/config.ini")


# Create firewall instance
try:
    fw = SophosFirewall(config_path=config_path,config_section="Firewall")

    print(fw.read("Login"))
finally:
    fw.close() # pyright: ignore[reportPossiblyUnboundVariable]
