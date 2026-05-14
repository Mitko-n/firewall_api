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

import os
import sys
from pathlib import Path

# Add the src directory to the path so we can import the package
project_root = Path(__file__).parent.parent.parent  # examples/scripts -> project root
sys.path.insert(0, str(project_root))

from firewall_api import SophosFirewall, SophosFirewallError  # noqa: E402

# Configuration - Use environment variables for security
FIREWALL_HOST = os.getenv("SOPHOS_HOST", "172.16.17.30")
USERNAME = os.getenv("SOPHOS_USERNAME", "admin")
PASSWORD = os.getenv("SOPHOS_PASSWORD", "Sophos1985")


def main() -> int:
    """Demonstrate basic firewall connection and operations."""
    print("Sophos Firewall - Basic Connection Example")
    print("=" * 50)

    try:
        # Create firewall instance with context manager for safe resource handling
        with SophosFirewall(
            firewall_ip=FIREWALL_HOST,
            user_name=USERNAME,
            password=PASSWORD,
            certificate_verify=False,  # Set to True for production with valid SSL certificates
        ) as fw:

            print(f"Successfully connected to firewall: {FIREWALL_HOST}")

            # Example 1: Get system information
            print("\nSystem Information:")
            print("-" * 30)

            # Get admin settings to verify connection
            try:
                admin_result = fw.read("AdminSettings")
                admin_settings = admin_result.data if admin_result else None
                if admin_settings:
                    print("Connection verified - Admin settings retrieved")
                else:
                    print("No admin settings found")
            except SophosFirewallError as e:
                print(f"Failed to get admin settings: {e}")

            # Example 2: List some basic entities
            print("\nAvailable Entity Types (first 10):")
            print("-" * 40)

            # Get a few common entity types
            common_entities = ["IPHost", "User", "FirewallRule", "Network", "FQDNHost"]

            for entity_type in common_entities:
                try:
                    response = fw.read(entity_type)
                    entities = response.data if response else []
                    count = len(entities) if isinstance(entities, list) else (1 if entities else 0)
                    print(f"  - {entity_type:15}: {count} items")
                except SophosFirewallError as e:
                    print(f"  - {entity_type:15}: Error - {str(e)[:50]}...")

            # Example 3: Get firewall version (if available)
            print("\nFirewall Details:")
            print("-" * 25)
            try:
                # Try to get some system info
                device_result = fw.read("DeviceAccess")
                device_access = device_result.data if device_result else None
                if device_access:
                    print("Device access information retrieved")
                else:
                    print("No device access information available")
            except SophosFirewallError as e:
                print(f"Could not get device info: {e}")

            print(f"\nConnected to: {FIREWALL_HOST}")
            print(f"Username: {USERNAME}")
            print(f"SSL Verify: {not fw.session.verify if fw.session else 'Unknown'}")

    except SophosFirewallError as e:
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
    # Check if credentials are provided via environment variables
    if os.getenv("SOPHOS_PASSWORD") is None:
        print("Warning: Please set your firewall credentials via environment variables!")
        print("\nOptions:")
        print("1. Set environment variables:")
        print("   export SOPHOS_HOST='your-firewall-ip'")
        print("   export SOPHOS_USERNAME='your-username'")
        print("   export SOPHOS_PASSWORD='your-password'")
        print("\n2. Or modify the script to use your credentials")
        sys.exit(1)

    sys.exit(main())
