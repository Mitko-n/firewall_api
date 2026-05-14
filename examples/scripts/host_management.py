#!/usr/bin/env python3
"""
Host Management Example

This script demonstrates how to manage different types of hosts in Sophos Firewall:
- IP Hosts (individual IP addresses)
- Networks (IP ranges and subnets)
- FQDN Hosts (domain names)

Includes CRUD operations and best practices for host management.
"""

import os
import sys
from pathlib import Path
from typing import Any

# Add the src directory to the path so we can import the package
project_root = Path(__file__).parent.parent.parent  # examples/scripts -> project root
sys.path.insert(0, str(project_root))

from firewall_api import SophosFirewall  # noqa: E402

# Configuration
FIREWALL_HOST = os.getenv("SOPHOS_HOST", "172.16.17.30")
USERNAME = os.getenv("SOPHOS_USERNAME", "admin")
PASSWORD = os.getenv("SOPHOS_PASSWORD", "Sophos1985")


def create_ip_host(fw: Any, name: str, ip_address: str, description: str = "") -> bool:
    """Create an IP host entry."""
    host_data = {"Name": name, "IPAddress": ip_address, "HostType": "IP"}

    if description:
        host_data["Description"] = description

    try:
        fw.create("IPHost", host_data)
        print(f"✅ Created IP host '{name}' ({ip_address})")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to create IP host '{name}': {e}")
        return False


def create_network_host(fw: Any, name: str, network_address: str, description: str = "") -> bool:
    """Create a network host entry."""
    network_data = {"Name": name, "IPAddress": network_address, "HostType": "Network"}

    if description:
        network_data["Description"] = description

    try:
        fw.create("IPHost", network_data)
        print(f"✅ Created network host '{name}' ({network_address})")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to create network host '{name}': {e}")
        return False


def create_fqdn_host(fw: Any, name: str, fqdn: str, description: str = "") -> bool:
    """Create an FQDN host entry."""
    fqdn_data = {"Name": name, "FQDN": fqdn, "HostType": "FQDN"}

    if description:
        fqdn_data["Description"] = description

    try:
        fw.create("FQDNHost", fqdn_data)
        print(f"✅ Created FQDN host '{name}' ({fqdn})")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to create FQDN host '{name}': {e}")
        return False


def list_hosts(fw: Any, host_type: str = "IPHost") -> Any:
    """List hosts of specified type."""
    try:
        response = fw.read(host_type)
        hosts = response.get("data", []) if response else []
        # Ensure hosts is a list
        if not isinstance(hosts, list):
            hosts = [hosts] if hosts else []

        if not hosts:
            print(f"No {host_type} entries found")
            return []

        print(f"\n🔥 {host_type} Entries ({len(hosts)} found):")
        print("-" * 50)

        for host in hosts[:10]:  # Show first 10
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

    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to list {host_type}: {e}")
        return []


def update_host_description(fw: Any, host_name: str, new_description: str, host_type: str = "IPHost") -> bool:
    """Update host description."""
    try:
        # First get the existing host
        response = fw.read(host_type, entity_name=host_name)
        hosts_data = response.get("data", []) if response else []
        # Ensure hosts_data is a list
        if not isinstance(hosts_data, list):
            hosts_data = [hosts_data] if hosts_data else []

        if not hosts_data:
            print(f"❌ Host '{host_name}' not found")
            return False

        host = hosts_data[0]
        host["Description"] = new_description

        fw.update(host_type, host)
        print(f"✅ Updated description for '{host_name}'")
        return True

    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to update host '{host_name}': {e}")
        return False


def delete_host(fw: Any, host_name: str, host_type: str = "IPHost") -> bool:
    """Delete a host entry."""
    try:
        fw.delete(host_type, entity_name=host_name)
        print(f"✅ Deleted {host_type} '{host_name}'")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to delete host '{host_name}': {e}")
        return False


def main() -> int:
    """Demonstrate host management operations."""
    print("🔥 Sophos Firewall - Host Management Example")
    print("=" * 50)

    if os.getenv("SOPHOS_PASSWORD") is None:
        print("⚠️  Please set your firewall credentials first via environment variables!")
        return 1

    try:
        with SophosFirewall(
            firewall_ip=FIREWALL_HOST, user_name=USERNAME, password=PASSWORD, certificate_verify=False
        ) as fw:
            print(f"✅ Connected to firewall: {FIREWALL_HOST}")

            # Example 1: List existing hosts
            print("\n1️⃣  LISTING EXISTING HOSTS")
            print("=" * 30)

            list_hosts(fw, "IPHost")
            list_hosts(fw, "FQDNHost")

            # Example 2: Create new hosts
            print("\n2️⃣  CREATING NEW HOSTS")
            print("=" * 25)

            # Create some example hosts (use unique names to avoid conflicts)
            test_hosts = [
                {"name": "TEST_Server_01", "ip": "192.168.100.10", "desc": "Test server 1"},
                {"name": "TEST_Workstation_01", "ip": "192.168.100.20", "desc": "Test workstation"},
                {"name": "TEST_Network_DMZ", "network": "10.0.1.0/24", "desc": "DMZ network"},
            ]

            created_hosts = []

            for host in test_hosts[:2]:  # Create IP hosts
                if create_ip_host(fw, host["name"], host["ip"], host["desc"]):
                    created_hosts.append(host["name"])

            # Create network host
            if create_network_host(fw, test_hosts[2]["name"], test_hosts[2]["network"], test_hosts[2]["desc"]):
                created_hosts.append(test_hosts[2]["name"])

            # Create FQDN host
            if create_fqdn_host(fw, "TEST_Google_DNS", "dns.google.com", "Google DNS server"):
                created_hosts.append("TEST_Google_DNS")

            # Example 3: Update host descriptions
            print("\n3️⃣  UPDATING HOST DESCRIPTIONS")
            print("=" * 35)

            if created_hosts:
                update_host_description(fw, created_hosts[0], "Updated test server description")

            # Example 4: Search for specific hosts
            print("\n4️⃣  SEARCHING FOR HOSTS")
            print("=" * 25)

            try:
                # Search for hosts with "TEST" in the name
                ip_response = fw.read("IPHost")
                fqdn_response = fw.read("FQDNHost")

                ip_hosts_data = ip_response.get("data", []) if ip_response else []
                fqdn_hosts_data = fqdn_response.get("data", []) if fqdn_response else []

                # Ensure data is in list format
                if not isinstance(ip_hosts_data, list):
                    ip_hosts_data = [ip_hosts_data] if ip_hosts_data else []
                if not isinstance(fqdn_hosts_data, list):
                    fqdn_hosts_data = [fqdn_hosts_data] if fqdn_hosts_data else []

                test_ip_hosts = [
                    host for host in ip_hosts_data if isinstance(host, dict) and "TEST" in host.get("Name", "")
                ]
                test_fqdn_hosts = [
                    host for host in fqdn_hosts_data if isinstance(host, dict) and "TEST" in host.get("Name", "")
                ]

                print(f"Found {len(test_ip_hosts)} IP hosts with 'TEST' in name")
                print(f"Found {len(test_fqdn_hosts)} FQDN hosts with 'TEST' in name")

            except Exception as e:  # noqa: BLE001
                print(f"❌ Search failed: {e}")

            # Example 5: Cleanup - Delete created test hosts
            print("\n5️⃣  CLEANUP - DELETING TEST HOSTS")
            print("=" * 40)

            cleanup_choice = input("Delete created test hosts? (y/n): ").lower().strip()
            if cleanup_choice == "y":
                for host_name in created_hosts:
                    if "Google" in host_name:
                        delete_host(fw, host_name, "FQDNHost")
                    else:
                        delete_host(fw, host_name, "IPHost")
            else:
                print("⏭️  Skipping cleanup - test hosts remain")
                print(f"Created hosts: {', '.join(created_hosts)}")

    except Exception as e:  # noqa: BLE001
        print(f"\n❌ Error: {e}")
        return 1

    print("\n✅ Host management example completed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
