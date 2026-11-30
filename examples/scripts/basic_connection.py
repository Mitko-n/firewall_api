#!/usr/bin/env python3
"""
Basic Connection Example

This script demonstrates how to establish a basic connection to a Sophos Firewall
and perform simple operations like getting system information.

Prerequisites:
- Sophos Firewall with XML API enabled
- Valid admin credentials
- Network connectivity to the firewall
"""

import sys

from firewall_api import SophosFirewall


def main() -> int:
    """Demonstrate basic firewall connection and operations."""
    print("Sophos Firewall - Basic Connection Example")
    print("=" * 50)

    config = "../../.credentials/config.ini"

    try:
        with SophosFirewall(config_path=config, config_section="Firewall") as firewall:
            print("✅ Successfully connected to firewall")

            # Example 1: Get system information
            print("\nSystem Information:")
            print("-" * 30)

            try:
                admin_result = firewall.read("AdminSettings")
                if admin_result.data:
                    print("Connection verified - Admin settings retrieved")
                else:
                    print("No admin settings found")
            except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
                print(f"Failed to get admin settings: {exc}")

            # Example 2: List some basic entities
            print("\nAvailable Entity Types:")
            print("-" * 40)

            common_entities = ["IPHost", "User", "FirewallRule", "Network", "FQDNHost"]
            for entity_type in common_entities:
                try:
                    response = firewall.read(entity_type)
                    count = len(response.data)
                    print(f"  - {entity_type:15}: {count} items")
                except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
                    print(f"  - {entity_type:15}: Error - {str(exc)[:50]}...")

            # Example 3: Get device access details
            print("\nFirewall Details:")
            print("-" * 25)
            try:
                device_result = firewall.read("DeviceAccess")
                if device_result.data:
                    print("Device access information retrieved")
                else:
                    print("No device access information available")
            except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
                print(f"Could not get device info: {exc}")

    except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
        print(f"\nConnection failed: {exc}")
        print("\nTroubleshooting tips:")
        print("   - Check if the firewall IP is correct and reachable")
        print("   - Verify username and password")
        print("   - Ensure XML API is enabled on the firewall")
        print("   - Check if SSL certificate verification is needed")
        return 1
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        return 1

    print("\nExample completed successfully!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
