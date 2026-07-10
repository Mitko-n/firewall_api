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
from pathlib import Path
from configparser import ConfigParser
from typing import Any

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
        hosts = response.data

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
        hosts_data = response.data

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

    try:
        # Get config path relative to this script
        script_dir = Path(__file__).parent
        config_path = str(script_dir / "../../.credentials/config.ini")
        
        # Load configuration
        cfg = load_config(config_path)
        
        # Create firewall instance
        fw = SophosFirewall(
            user_name=cfg["user_name"],
            password=cfg["password"],
            firewall_ip=cfg["firewall_ip"],
            port=cfg["port"],
            certificate_verify=cfg["certificate_verify"],
            timeout=cfg["timeout"],
        )
        
        print("✅ Connected to firewall")

        # Example 1: List existing hosts
        print("\n1️⃣  LISTING EXISTING HOSTS")
        print("=" * 30)

        list_hosts(fw, "IPHost")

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
            if "ip" in host:
                if create_ip_host(fw, host["name"], host["ip"], "Test IP host"):
                    created_hosts.append(host["name"])
            elif "network" in host:
                if create_network_host(fw, host["name"], host["network"], "Test network"):
                    created_hosts.append(host["name"])
            elif "fqdn" in host:
                if create_fqdn_host(fw, host["name"], host["fqdn"], "Test FQDN host"):
                    created_hosts.append(host["name"])

        print(f"\n✅ Created {len(created_hosts)} test hosts")

        # Example 3: Update host description
        print("\n3️⃣  UPDATING HOST DESCRIPTIONS")
        print("=" * 30)

        if created_hosts:
            update_host_description(fw, created_hosts[0], "Updated description - Modified via API")

        # Example 4: List hosts again
        print("\n4️⃣  LISTING HOSTS AGAIN")
        print("=" * 25)
        list_hosts(fw, "IPHost")

        # Example 5: Cleanup
        print("\n5️⃣  CLEANUP - DELETE TEST HOSTS")
        print("=" * 35)

        cleanup_choice = input("Delete created test hosts? (y/n): ").lower().strip()
        if cleanup_choice == "y" and created_hosts:
            for host_name in created_hosts:
                # Determine host type
                if "NETWORK" in host_name:
                    delete_host(fw, host_name, "IPHost")
                elif "FQDN" in host_name:
                    delete_host(fw, host_name, "FQDNHost")
                else:
                    delete_host(fw, host_name, "IPHost")
            print(f"\n✅ Deleted {len(created_hosts)} test hosts")
        else:
            print(f"⏭️  Keeping test hosts: {', '.join(created_hosts)}")

        print("\n✅ Host management example completed!")
            print("✅ Connected to firewall")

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

                ip_hosts_data = ip_response.data
                fqdn_hosts_data = fqdn_response.data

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
