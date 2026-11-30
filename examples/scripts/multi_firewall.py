#!/usr/bin/env python3
"""
Multi-Firewall Management Example

This script demonstrates how to use the SophosFirewallManager class to manage
multiple Sophos Firewalls simultaneously using config profiles.
"""

import sys

from firewall_api import SophosFirewallManager


def main() -> int:
    """Demonstrate multi-firewall management."""
    print("🔥 Sophos Firewall - Multi-Firewall Management Example")
    print("=" * 60)

    config = "../../.credentials/config.ini"

    try:
        print("✅ Initializing SophosFirewallManager...")

        # Example 1: Add firewalls to manager
        print("\n1️⃣  ADDING FIREWALLS TO MANAGER")
        print("=" * 40)

        firewalls_config = [
            {"name": "HQ-Firewall", "section": "Firewall1"},
            {"name": "Branch-Firewall", "section": "Firewall2"},
        ]

        connected_firewalls = []
        for firewall_config in firewalls_config:
            try:
                SophosFirewallManager.add(
                    name=firewall_config["name"],
                    config_path=config,
                    config_section=firewall_config["section"],
                )
                connected_firewalls.append(firewall_config["name"])
                print(f"✅ Added {firewall_config['name']}")
            except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
                print(f"❌ Failed to add {firewall_config['name']}: {exc}")

        if not connected_firewalls:
            print("❌ No firewalls connected. Exiting.")
            return 1

        # Example 2: Get information from all firewalls
        print(f"\n2️⃣  GETTING INFORMATION FROM {len(connected_firewalls)} FIREWALLS")
        print("=" * 55)

        print("\n🔥 IP Hosts Summary:")
        print("-" * 25)

        total_hosts = 0
        for firewall_name in connected_firewalls:
            try:
                firewall = SophosFirewallManager.get(firewall_name)
                response = firewall.read("IPHost")
                count = len(response.data)
                total_hosts += count
                print(f"  • {firewall_name:20}: {count:4} hosts")
            except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
                print(f"  • {firewall_name:20}: Error - {exc}")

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
        for firewall_name in connected_firewalls:
            try:
                firewall = SophosFirewallManager.get(firewall_name)
                firewall.create("IPHost", test_host_data)
                print(f"  ✅ {firewall_name}: Created successfully")
                success_count += 1
            except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
                print(f"  ❌ {firewall_name}: {exc}")

        print(f"\n🔥 Success rate: {success_count}/{len(connected_firewalls)} firewalls")

        # Example 4: List all managed firewalls
        print("\n4️⃣  MANAGED FIREWALLS")
        print("=" * 25)

        managed_firewalls = SophosFirewallManager.list()
        print(f"Currently managing {len(managed_firewalls)} firewalls:")
        for firewall_name in managed_firewalls:
            print(f"  • {firewall_name}")

        # Example 5: Cleanup
        print("\n5️⃣  CLEANUP")
        print("=" * 15)

        cleanup = input("Delete test hosts from all firewalls? (y/n): ").lower().strip()
        if cleanup == "y":
            print("\n🗑️  Deletion Results:")
            print("-" * 20)

            for firewall_name in connected_firewalls:
                try:
                    firewall = SophosFirewallManager.get(firewall_name)
                    firewall.delete("IPHost", "MULTI_TEST_Server")
                    print(f"  ✅ {firewall_name}: Deleted successfully")
                except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
                    print(f"  ❌ {firewall_name}: {exc}")
        else:
            print("⏭️  Skipping cleanup")

        # Cleanup - remove firewalls from manager
        print("\n🔥 Removing firewalls from manager...")
        for firewall_name in connected_firewalls:
            SophosFirewallManager.remove(firewall_name)
            print(f"  • Removed {firewall_name}")

        print("\n🔥 Session Summary:")
        print("-" * 20)
        print(f"  • Managed firewalls: {len(connected_firewalls)}")
        print(f"  • Connected firewalls: {', '.join(connected_firewalls)}")

    except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
        print(f"\n❌ Multi-firewall management error: {exc}")
        return 1
    finally:
        SophosFirewallManager.clear()

    print("\n✅ Multi-firewall management example completed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
