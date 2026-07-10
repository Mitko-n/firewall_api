#!/usr/bin/env python3
"""
Multi-Firewall Management Example

This script demonstrates how to use the FirewallManager class to manage
multiple Sophos Firewalls simultaneously using the correct class-based API.
"""

import sys
from configparser import ConfigParser
from pathlib import Path

from firewall_api import SophosFirewall, SophosFirewallManager


def load_config(config_path: str, section: str = "Firewall") -> dict:
    """Load firewall configuration from ini file."""
    config = ConfigParser(interpolation=None)
    config.read(config_path)

    return {
        "user_name": config.get(section, "user_name"),
        "password": config.get(section, "password"),
        "firewall_ip": config.get(section, "firewall_ip"),
        "port": config.getint(section, "port"),
        "certificate_verify": config.getboolean(section, "certificate_verify"),
        "timeout": config.getfloat(section, "timeout"),
    }


def main() -> int:
    """Demonstrate multi-firewall management."""
    print("🔥 Sophos Firewall - Multi-Firewall Management Example")
    print("=" * 60)

    try:
        # Get config path relative to this script
        script_dir = Path(__file__).parent
        config_path = str(script_dir / "../../.credentials/config.ini")

        # Load first firewall
        cfg1 = load_config(config_path, "Firewall1")
        fw1 = SophosFirewall(
            user_name=cfg1["user_name"],
            password=cfg1["password"],
            firewall_ip=cfg1["firewall_ip"],
            port=cfg1["port"],
            certificate_verify=cfg1["certificate_verify"],
            timeout=cfg1["timeout"],
        )

        # Load second firewall
        cfg2 = load_config(config_path, "Firewall2")
        fw2 = SophosFirewall(
            user_name=cfg2["user_name"],
            password=cfg2["password"],
            firewall_ip=cfg2["firewall_ip"],
            port=cfg2["port"],
            certificate_verify=cfg2["certificate_verify"],
            timeout=cfg2["timeout"],
        )

        print("✅ Initialized FirewallManager...")

        # Add firewalls to manager
        print("\n1️⃣  ADDING FIREWALLS TO MANAGER")
        print("=" * 40)

        firewalls_config = [
            {"name": "HQ-Firewall", "instance": fw1},
            {"name": "Branch-Firewall", "instance": fw2},
        ]

        connected_firewalls = []
        for fw_config in firewalls_config:
            try:
                SophosFirewallManager.add(
                    name=fw_config["name"],
                    firewall=fw_config["instance"],
                )
                connected_firewalls.append(fw_config["name"])
                print(f"✅ Added {fw_config['name']}")
            except ValueError as e:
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
            except KeyError as e:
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
            except KeyError as e:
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
                except KeyError as e:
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

    except (KeyError, ValueError) as e:
        print(f"\n❌ Multi-firewall management error: {e}")
        return 1

    print("\n✅ Multi-firewall management example completed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
