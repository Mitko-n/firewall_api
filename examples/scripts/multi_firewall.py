#!/usr/bin/env python3
"""
Multi-Firewall Management Example

This script demonstrates how to use the FirewallManager class to manage
multiple Sophos Firewalls simultaneously using the correct class-based API.
"""

import os
import sys
from pathlib import Path
from typing import Any, Dict, List

# Add the src directory to the path so we can import the package
project_root = Path(__file__).parent.parent.parent  # examples/scripts -> project root
sys.path.insert(0, str(project_root))

from firewall_api import SophosFirewallError, SophosFirewallManager  # noqa: E402


def main() -> int:
    """Demonstrate multi-firewall management."""
    print("🔥 Sophos Firewall - Multi-Firewall Management Example")
    print("=" * 60)

    # Configuration for multiple firewalls
    firewalls_config: List[Dict[str, Any]] = [
        {
            "name": "HQ-Firewall",
            "firewall_ip": os.getenv("SOPHOS_HOST_1", "172.16.17.30"),
            "user_name": os.getenv("SOPHOS_USERNAME_1", "admin"),
            "password": os.getenv("SOPHOS_PASSWORD_1", "Sophos1985"),
            "certificate_verify": False,
        },
        {
            "name": "Branch-Firewall",
            "firewall_ip": os.getenv("SOPHOS_HOST_2", "172.16.17.10"),
            "user_name": os.getenv("SOPHOS_USERNAME_2", "admin"),
            "password": os.getenv("SOPHOS_PASSWORD_2", "Sophos1985"),
            "certificate_verify": False,
        },
    ]

    # Check if credentials are configured via environment variables
    if any(os.getenv(var) is None for var in ("SOPHOS_PASSWORD_1", "SOPHOS_PASSWORD_2")):
        print("⚠️  Please configure your firewall credentials via environment variables!")
        print("\nSet environment variables:")
        print("  SOPHOS_HOST_1, SOPHOS_USERNAME_1, SOPHOS_PASSWORD_1")
        print("  SOPHOS_HOST_2, SOPHOS_USERNAME_2, SOPHOS_PASSWORD_2")
        return 1

    try:
        print("🔥 Initializing FirewallManager...")

        # Add firewalls to manager
        print("\n1️⃣  ADDING FIREWALLS TO MANAGER")
        print("=" * 40)

        connected_firewalls = []
        for fw_config in firewalls_config:
            try:
                SophosFirewallManager.add(
                    name=fw_config["name"],
                    firewall_ip=fw_config["firewall_ip"],
                    user_name=fw_config["user_name"],
                    password=fw_config["password"],
                    certificate_verify=fw_config["certificate_verify"],
                )
                connected_firewalls.append(fw_config["name"])
                print(f"✅ Added {fw_config['name']} ({fw_config['firewall_ip']})")
            except (SophosFirewallError, ValueError) as e:
                print(f"❌ Failed to add {fw_config['name']}: {e}")

        if not connected_firewalls:
            print("❌ No firewalls connected. Exiting.")
            return 1

        # Example 2: Get information from all firewalls
        print(f"\n2️⃣  GETTING INFORMATION FROM {len(connected_firewalls)} FIREWALLS")
        print("=" * 55)

        # Get IP hosts from all firewalls
        print("\n🔥 IP Hosts Summary:")
        print("-" * 25)

        total_hosts = 0
        for fw_name in connected_firewalls:
            try:
                fw = SophosFirewallManager.get(fw_name)
                response = fw.read("IPHost")
                hosts_data = response.data
                count = len(hosts_data)
                total_hosts += count
                print(f"  • {fw_name:20}: {count:4} hosts")
            except (SophosFirewallError, KeyError) as e:
                print(f"  • {fw_name:20}: Error - {e}")

        print(f"\n🔥 Total hosts across all firewalls: {total_hosts}")

        # Example 3: Create hosts on all firewalls
        print("\n3️⃣  CREATING HOSTS ON ALL FIREWALLS")
        print("=" * 40)

        test_host_data = {
            "Name": "MULTI_TEST_Server",
            "IPAddress": "10.99.99.10",
            "HostType": "IP",
            "Description": "Test server created via multi-firewall manager",
        }

        print("\n🔥 Creation Results:")
        print("-" * 20)

        success_count = 0
        for fw_name in connected_firewalls:
            try:
                fw = SophosFirewallManager.get(fw_name)
                fw.create("IPHost", test_host_data)
                print(f"  ✅ {fw_name}: Created successfully")
                success_count += 1
            except (SophosFirewallError, KeyError) as e:
                print(f"  ❌ {fw_name}: {e}")

        print(f"\n🔥 Success rate: {success_count}/{len(connected_firewalls)} firewalls")

        # Example 4: List all managed firewalls
        print("\n4️⃣  MANAGED FIREWALLS")
        print("=" * 25)

        managed_firewalls = SophosFirewallManager.list()
        print(f"Currently managing {len(managed_firewalls)} firewalls:")
        for fw_name in managed_firewalls:
            print(f"  • {fw_name}")

        # Example 5: Cleanup
        print("\n5️⃣  CLEANUP")
        print("=" * 15)

        cleanup = input("Delete test hosts from all firewalls? (y/n): ").lower().strip()
        if cleanup == "y":
            print("\n🗑️  Deletion Results:")
            print("-" * 20)

            for fw_name in connected_firewalls:
                try:
                    fw = SophosFirewallManager.get(fw_name)
                    fw.delete("IPHost", "MULTI_TEST_Server")
                    print(f"  ✅ {fw_name}: Deleted successfully")
                except (SophosFirewallError, KeyError) as e:
                    print(f"  ❌ {fw_name}: {e}")
        else:
            print("⏭️  Skipping cleanup")

        # Cleanup - remove firewalls from manager
        print("\n🔥 Removing firewalls from manager...")
        for fw_name in connected_firewalls:
            SophosFirewallManager.remove(fw_name)
            print(f"  • Removed {fw_name}")

        print("\n🔥 Session Summary:")
        print("-" * 20)
        print(f"  • Managed firewalls: {len(connected_firewalls)}")
        print(f"  • Connected firewalls: {', '.join(connected_firewalls)}")

    except (SophosFirewallError, KeyError, ValueError) as e:
        print(f"\n❌ Multi-firewall management error: {e}")
        return 1

    print("\n✅ Multi-firewall management example completed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
