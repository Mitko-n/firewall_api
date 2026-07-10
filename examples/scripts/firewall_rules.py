#!/usr/bin/env python3
"""
Firewall Rules Management Example

Demonstrates firewall rule management operations:
- Create firewall rules with NetworkPolicy configuration
- List and read firewall rules
- Update and move rules
- Delete test rules

Template Reference:
Uses the proven pattern from 05_firewall_rule_advanced.ipynb
"""

import sys
from configparser import ConfigParser
from pathlib import Path

from utils import print_data

from firewall_api import SophosFirewall


def load_config(config_path: str) -> dict:
    """Load firewall configuration from ini file."""
    config = ConfigParser(interpolation=None)
    config.read(config_path)

    return {
        "customer_name": config.get("Firewall", "customer_name"),
        "user_name": config.get("Firewall", "user_name"),
        "password": config.get("Firewall", "password"),
        "firewall_ip": config.get("Firewall", "firewall_ip"),
        "port": config.getint("Firewall", "port"),
        "certificate_verify": config.getboolean("Firewall", "certificate_verify"),
        "timeout": config.getfloat("Firewall", "timeout"),
    }


def create_allow_rule(fw: SophosFirewall, rule_name: str, source_network: str,
                      dest_network: str, service: str) -> bool:
    """Create an allow firewall rule."""
    rule_data = {
        "Name": rule_name,
        "IPFamily": "IPv4",
        "Status": "Enable",
        "Position": "Top",
        "PolicyType": "Network",
        "NetworkPolicy": {
            "Action": "Accept",
            "LogTraffic": "Enable",
            "SourceZones": {"Zone": "LAN"},
            "DestinationZones": {"Zone": "WAN"},
            "SourceNetworks": {"Network": source_network},
            "DestinationNetworks": {"Network": dest_network},
            "Services": {"Service": service},
        },
    }

    try:
        response = fw.create("FirewallRule", rule_data)
        print(f"✅ Created allow rule: {rule_name}")
        print_data(response.data)
        return True
    except (ConnectionError, ValueError, RuntimeError) as e:
        print(f"❌ Failed to create rule {rule_name}: {e}")
        return False


def create_deny_rule(fw: SophosFirewall, rule_name: str) -> bool:
    """Create a simple deny firewall rule that drops all traffic."""
    rule_data = {
        "Name": rule_name,
        "IPFamily": "IPv4",
        "Status": "Enable",
        "Position": "Bottom",
        "PolicyType": "Network",
        "NetworkPolicy": {
            "Action": "Drop",
            "LogTraffic": "Enable",
            "SkipLocalDestined": "Disable",
            "Schedule": "All The Time",
        },
    }

    try:
        response = fw.create("FirewallRule", rule_data)
        print(f"✅ Created deny rule: {rule_name}")
        print_data(response.data)
        return True
    except (ConnectionError, ValueError, RuntimeError) as e:
        print(f"❌ Failed to create deny rule {rule_name}: {e}")
        return False


def create_dnat_rule(fw: SophosFirewall, rule_name: str, source_network: str,
                     port_notation: str) -> bool:
    """Create a DNAT (Destination NAT) firewall rule for RDP.

    Args:
        port_notation: Port reference like "#Port2:1" or "#Port2:0"
    """
    rule_data = {
        "Name": rule_name,
        "Description": rule_name,
        "IPFamily": "IPv4",
        "Status": "Enable",
        "Position": "Top",
        "PolicyType": "Network",
        "NetworkPolicy": {
            "Action": "Accept",
            "LogTraffic": "Enable",
            "SkipLocalDestined": "Disable",
            "SourceZones": {"Zone": "WAN"},
            "DestinationZones": {"Zone": "LAN"},
            "Schedule": "All The Time",
            "SourceNetworks": {"Network": source_network},
            "Services": {"Service": "RDP"},
            "DestinationNetworks": {"Network": port_notation},
        },
    }

    try:
        response = fw.create("FirewallRule", rule_data)
        print(f"✅ Created DNAT rule: {rule_name}")
        print_data(response.data)
        return True
    except (ConnectionError, ValueError, RuntimeError) as e:
        print(f"❌ Failed to create DNAT rule {rule_name}: {e}")
        return False


def list_rules(fw: SophosFirewall, limit: int = 10) -> list:
    """List firewall rules."""
    try:
        response = fw.read("FirewallRule")
        rules = response.data

        if not rules:
            print("No firewall rules found")
            return []

        print(f"\n🔥 Firewall Rules ({len(rules)} total, showing first {min(limit, len(rules))}):")
        print("-" * 80)
        print(f"{'Name':<30} {'Status':<8} {'Action':<8} {'Source':<15}")
        print("-" * 80)

        for rule in rules[:limit]:
            name = rule.get("Name", "N/A")[:29]
            status = rule.get("Status", "N/A")[:7]

            # Try to get Action from NetworkPolicy
            action = "N/A"
            if isinstance(rule.get("NetworkPolicy"), dict):
                action = rule["NetworkPolicy"].get("Action", "N/A")[:7]

            # Try to get source network
            source = "Any"
            if isinstance(rule.get("NetworkPolicy"), dict):
                source_nets = rule["NetworkPolicy"].get("SourceNetworks", {})
                if isinstance(source_nets, dict) and "Network" in source_nets:
                    source = str(source_nets["Network"])[:14]

            print(f"{name:<30} {status:<8} {action:<8} {source:<15}")

        if len(rules) > limit:
            print(f"... and {len(rules) - limit} more rules")

        return rules
    except (ConnectionError, ValueError, RuntimeError) as e:
        print(f"❌ Failed to list rules: {e}")
        return []


def move_rule(fw: SophosFirewall, rule_name: str, position: str, after_rule: str = None) -> bool: # type: ignore
    """Move a firewall rule to a new position."""
    try:
        update_data = {
            "Name": rule_name,
            "Position": position,
        }

        if after_rule:
            update_data["After"] = {"Name": after_rule} # type: ignore

        fw.update("FirewallRule", update_data)
        print(f"✅ Moved rule '{rule_name}' to position '{position}'")
        return True
    except (ConnectionError, ValueError, RuntimeError) as e:
        print(f"❌ Failed to move rule '{rule_name}': {e}")
        return False


def delete_rule(fw: SophosFirewall, rule_name: str) -> bool:
    """Delete a firewall rule."""
    try:
        fw.delete("FirewallRule", entity_name=rule_name)
        print(f"✅ Deleted rule: {rule_name}")
        return True
    except (ConnectionError, ValueError, RuntimeError) as e:
        print(f"❌ Failed to delete rule '{rule_name}': {e}")
        return False


def main() -> int:
    """Main example demonstrating firewall rule management."""
    # Get config path relative to this script
    script_dir = Path(__file__).parent
    config_path = str(script_dir / "../../.credentials/config.ini")

    print("🔥 Sophos Firewall - Firewall Rules Management Example")
    print("=" * 70)

    try:
        # Load configuration
        print("\n1️⃣  LOADING CONFIGURATION")
        print("=" * 70)
        config = load_config(config_path)
        print(f"✅ Loaded config for firewall: {config['firewall_ip']}")

        # Connect to firewall
        print("\n2️⃣  CONNECTING TO FIREWALL")
        print("=" * 70)
        fw = SophosFirewall(
            user_name=config["user_name"],
            password=config["password"],
            firewall_ip=config["firewall_ip"],
            port=config["port"],
            certificate_verify=config["certificate_verify"],
            timeout=config["timeout"],
        )
        fw.read("Login")
        print("✅ Connected to firewall")

        # List existing rules
        print("\n3️⃣  LISTING EXISTING FIREWALL RULES")
        print("=" * 70)
        list_rules(fw, limit=5)

        # Create test rules
        print("\n4️⃣  CREATING TEST FIREWALL RULES")
        print("=" * 70)

        created_rules = []

        # Create allow rule
        if create_allow_rule(fw, "TEST_Allow_HTTPS", "192.168.10.0/24", "192.168.10.0/24", "HTTPS"):
            created_rules.append("TEST_Allow_HTTPS")

        # Create another allow rule
        if create_allow_rule(fw, "TEST_Allow_HTTP", "192.168.30.0/24", "192.168.30.0/24", "HTTP"):
            created_rules.append("TEST_Allow_HTTP")

        # Create deny rule
        if create_deny_rule(fw, "TEST_Deny_SSH"):
            created_rules.append("TEST_Deny_SSH")

        # Create DNAT rule
        if create_dnat_rule(fw, "TEST_DNAT_RDP", "192.168.122.0/24", "#Port2:1"):
            created_rules.append("TEST_DNAT_RDP")

        print(f"\n🔥 Created {len(created_rules)} test rules: {', '.join(created_rules)}")

        # Move rules
        if len(created_rules) >= 2:
            print("\n5️⃣  MOVING FIREWALL RULES")
            print("=" * 70)
            print(f"Will move '{created_rules[1]}' to position 'After' '{created_rules[0]}'")
            input("Press Enter to proceed with move...")

            move_rule(fw, created_rules[1], "After", created_rules[0])

            print("\n✅ Move operation completed!")
            input("Press Enter to list rules and see the change...")

        # List rules again
        print("\n6️⃣  LISTING RULES AFTER CHANGES")
        print("=" * 70)
        list_rules(fw, limit=5)

        # Cleanup
        print("\n7️⃣  CLEANUP - DELETING TEST RULES")
        print("=" * 70)

        cleanup = input("Delete created test rules? (y/n): ").lower().strip()
        if cleanup == "y":
            for rule_name in created_rules:
                delete_rule(fw, rule_name)
            print(f"✅ Deleted {len(created_rules)} test rules")
        else:
            print(f"⏭️  Keeping test rules: {', '.join(created_rules)}")

        print("\n✅ Firewall rules example completed!")
        return 0
    except (ConnectionError, ValueError, FileNotFoundError, RuntimeError) as e:
        print(f"\n❌ Error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
