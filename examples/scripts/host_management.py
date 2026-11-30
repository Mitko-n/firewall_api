#!/usr/bin/env python3
"""
Host Management Example

This script demonstrates how to manage different types of hosts in Sophos Firewall:
- IP Hosts (individual IP addresses)
- Networks (IP ranges and subnets)
- FQDN Hosts (domain names)

Includes CRUD operations and best practices for host management.
"""

import sys
from typing import Any, List

from firewall_api import SophosFirewall


def create_ip_host(firewall: SophosFirewall, name: str, ip_address: str, description: str = "") -> bool:
    """Create an IP host entry."""
    host_data = {"Name": name, "IPAddress": ip_address, "HostType": "IP"}

    if description:
        host_data["Description"] = description

    try:
        firewall.create("IPHost", host_data)
        print(f"✅ Created IP host '{name}' ({ip_address})")
        return True
    except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
        print(f"❌ Failed to create IP host '{name}': {exc}")
        return False


def create_network_host(
    firewall: SophosFirewall, name: str, network_address: str, description: str = ""
) -> bool:
    """Create a network host entry."""
    network_data = {"Name": name, "IPAddress": network_address, "HostType": "Network"}

    if description:
        network_data["Description"] = description

    try:
        firewall.create("IPHost", network_data)
        print(f"✅ Created network host '{name}' ({network_address})")
        return True
    except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
        print(f"❌ Failed to create network host '{name}': {exc}")
        return False


def create_fqdn_host(firewall: SophosFirewall, name: str, fqdn: str, description: str = "") -> bool:
    """Create an FQDN host entry."""
    fqdn_data = {"Name": name, "FQDN": fqdn, "HostType": "FQDN"}

    if description:
        fqdn_data["Description"] = description

    try:
        firewall.create("FQDNHost", fqdn_data)
        print(f"✅ Created FQDN host '{name}' ({fqdn})")
        return True
    except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
        print(f"❌ Failed to create FQDN host '{name}': {exc}")
        return False


def list_hosts(firewall: SophosFirewall, host_type: str = "IPHost") -> List[Any]:
    """List hosts of specified type."""
    try:
        response = firewall.read(host_type)
        hosts = response.data

        if not hosts:
            print(f"No {host_type} entries found")
            return []

        print(f"\n🔥 {host_type} Entries ({len(hosts)} found):")
        print("-" * 50)

        for host in hosts[:10]:
            name = host.get("Name", "N/A")
            if host_type == "IPHost":
                address = host.get("IPAddress", "N/A")
                host_type_val = host.get("HostType", "N/A")
                print(f"  - {name:20} | {address:15} | {host_type_val}")
            elif host_type == "FQDNHost":
                fqdn = host.get("FQDN", "N/A")
                print(f"  - {name:20} | {fqdn}")

        if len(hosts) > 10:
            print(f"  ... and {len(hosts) - 10} more entries")

        return hosts

    except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
        print(f"❌ Failed to list {host_type}: {exc}")
        return []


def update_host_description(
    firewall: SophosFirewall, host_name: str, new_description: str, host_type: str = "IPHost"
) -> bool:
    """Update host description."""
    try:
        response = firewall.read(host_type, entity_name=host_name)
        hosts_data = response.data

        if not hosts_data:
            print(f"❌ Host '{host_name}' not found")
            return False

        host = hosts_data[0]
        host["Description"] = new_description

        firewall.update(host_type, host)
        print(f"✅ Updated description for '{host_name}'")
        return True

    except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
        print(f"❌ Failed to update host '{host_name}': {exc}")
        return False


def delete_host(firewall: SophosFirewall, host_name: str, host_type: str = "IPHost") -> bool:
    """Delete a host entry."""
    try:
        firewall.delete(host_type, entity_name=host_name)
        print(f"✅ Deleted {host_type} '{host_name}'")
        return True
    except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
        print(f"❌ Failed to delete host '{host_name}': {exc}")
        return False


def main() -> int:
    """Demonstrate host management operations."""
    print("🔥 Sophos Firewall - Host Management Example")
    print("=" * 50)

    config = "../../.credentials/config.ini"

    try:
        with SophosFirewall(config_path=config, config_section="Firewall") as firewall:
            print("✅ Connected to firewall")

            # Example 1: List existing hosts
            print("\n1️⃣  LISTING EXISTING HOSTS")
            print("=" * 30)
            list_hosts(firewall, "IPHost")

            # Example 2: Create test hosts
            print("\n2️⃣  CREATING TEST HOSTS")
            print("=" * 25)

            test_hosts = [
                {"name": "TEST_HOST_01", "ip": "192.168.100.10"},
                {"name": "TEST_HOST_02", "ip": "192.168.100.11"},
                {"name": "TEST_NETWORK_01", "network": "192.168.200.0/24"},
                {"name": "TEST_FQDN_01", "fqdn": "test.example.com"},
            ]

            created_hosts = []

            for host in test_hosts:
                created = False
                if "ip" in host:
                    created = create_ip_host(firewall, host["name"], host["ip"], "Test IP host")
                elif "network" in host:
                    created = create_network_host(
                        firewall, host["name"], host["network"], "Test network"
                    )
                elif "fqdn" in host:
                    created = create_fqdn_host(
                        firewall, host["name"], host["fqdn"], "Test FQDN host"
                    )
                if created:
                    created_hosts.append(host["name"])

            print(f"\n✅ Created {len(created_hosts)} test hosts")

            # Example 3: Update host description
            print("\n3️⃣  UPDATING HOST DESCRIPTIONS")
            print("=" * 30)

            if created_hosts:
                update_host_description(firewall, created_hosts[0], "Updated description - Modified via API")

            # Example 4: List hosts again
            print("\n4️⃣  LISTING HOSTS AGAIN")
            print("=" * 25)
            list_hosts(firewall, "IPHost")

            # Example 5: Cleanup
            print("\n5️⃣  CLEANUP - DELETE TEST HOSTS")
            print("=" * 35)

            cleanup_choice = input("Delete created test hosts? (y/n): ").lower().strip()
            if cleanup_choice == "y" and created_hosts:
                for host_name in created_hosts:
                    host_type = "FQDNHost" if "FQDN" in host_name else "IPHost"
                    delete_host(firewall, host_name, host_type)
                print(f"\n✅ Deleted {len(created_hosts)} test hosts")
            else:
                print(f"⏭️  Keeping test hosts: {', '.join(created_hosts)}")

    except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
        print(f"\n❌ Error: {exc}")
        return 1

    print("\n✅ Host management example completed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
