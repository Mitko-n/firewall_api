"""
Basic Connection Example

This script demonstrates how to establish a basic connection to a Sophos Firewall
and perform simple operations like getting system information.

Prerequisites:
- Sophos Firewall with XML API enabled
- Valid admin credentials
- Network connectivity to the firewall
"""

from configparser import ConfigParser
from pathlib import Path

from firewall_api import SophosFirewall


def load_config(config_path: str) -> dict:
    """Load firewall configuration from ini file."""
    config = ConfigParser(interpolation=None)
    config.read(config_path)

    return {
        "user_name": config.get("Firewall", "user_name"),
        "password": config.get("Firewall", "password"),
        "firewall_ip": config.get("Firewall", "firewall_ip"),
        "port": config.getint("Firewall", "port"),
        "certificate_verify": config.getboolean("Firewall", "certificate_verify"),
        "timeout": config.getfloat("Firewall", "timeout"),
    }


def main() -> int:
    """Demonstrate basic firewall connection and operations."""
    print("Sophos Firewall - Basic Connection Example")
    print("=" * 50)
    try:
        # Get config path relative to this script
        script_dir = Path(__file__).parent
        config_path = str(script_dir / "../../.credentials/config.ini")

        # Load configuration
        config = load_config(config_path)

        # Create firewall instance
        fw = SophosFirewall(
            user_name=config["user_name"],
            password=config["password"],
            firewall_ip=config["firewall_ip"],
            port=config["port"],
            certificate_verify=config["certificate_verify"],
            timeout=config["timeout"],
        )

        print("✅ Successfully connected to firewall")

        # Example 1: Get system information
        print("\nSystem Information:")
        print("-" * 30)

        # Get admin settings to verify connection
        try:
            admin_result = fw.read("AdminSettings")
            admin_settings = admin_result.data
            if admin_settings:
                print("Connection verified - Admin settings retrieved")
            else:
                print("No admin settings found")
        except Exception as e:  # noqa: BLE001
            print(f"Failed to get admin settings: {e}")

        # Example 2: List some basic entities
        print("\nAvailable Entity Types (first 10):")
        print("-" * 40)

        # Get a few common entity types
        common_entities = ["IPHost", "User", "FirewallRule", "Network", "FQDNHost"]

        for entity_type in common_entities:
            try:
                response = fw.read(entity_type)
                entities = response.data
                count = len(entities)
                print(f"  - {entity_type:15}: {count} items")
            except Exception as e:  # noqa: BLE001
                print(f"  - {entity_type:15}: Error - {str(e)[:50]}...")

        # Example 3: Get firewall version (if available)
        print("\nFirewall Details:")
        print("-" * 25)
        try:
            # Try to get some system info
            device_result = fw.read("DeviceAccess")
            device_access = device_result.data
            if device_access:
                print("Device access information retrieved")
            else:
                print("No device access information available")
        except Exception as e:  # noqa: BLE001
            print(f"Could not get device info: {e}")


    except Exception as e:  # noqa: BLE001
        print(f"\nConnection failed: {e}")
        print("\nTroubleshooting tips:")
        print("   - Check if the firewall IP is correct and reachable")
        print("   - Verify username and password")
        print("   - Ensure XML API is enabled on the firewall")
        print("   - Check if SSL certificate verification is needed")
        return 1
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        return 1
    except BaseException as e:
        print(f"\nAn unexpected error occurred: {e.__class__.__name__}: {e}")
        raise  # Re-raise the exception for visibility or debugging

    print("\nExample completed successfully!")
    return 0


if __name__ == "__main__":
    main()
