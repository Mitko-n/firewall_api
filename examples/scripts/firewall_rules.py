#!/usr/bin/env python3
"""
Firewall Rules Management Example

This script demonstrates comprehensive firewall rule management including:
- Creating different types of rules (Allow, Deny, DNAT, etc.)
- Rule ordering and positioning
- Bulk rule operations
- Rule validation and best practices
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


def create_basic_allow_rule(fw: Any, rule_name: str, source: str, destination: str, service: str) -> bool:
    """Create a basic allow rule."""
    rule_data = {
        "Name": rule_name,
        "Description": f"Auto-created rule: {rule_name}",
        "Status": "Enable",
        "PolicyType": "Network",
        "Position": "After",
        "After": "",  # Will be placed at end
        "SourceZones": {"Zone": "LAN"},
        "DestinationZones": {"Zone": "WAN"},
        "SourceNetworks": {"Network": source},
        "DestinationNetworks": {"Network": destination},
        "Services": {"Service": service},
        "Action": "Accept",
        "LogTraffic": "Enable",
    }

    try:
        fw.create("FirewallRule", rule_data)
        print(f"✅ Created allow rule: {rule_name}")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to create rule {rule_name}: {e}")
        return False


def create_deny_rule(fw: Any, rule_name: str, source: str, destination: str, service: str) -> bool:
    """Create a deny rule."""
    rule_data = {
        "Name": rule_name,
        "Description": f"Deny rule: {rule_name}",
        "Status": "Enable",
        "PolicyType": "Network",
        "Position": "After",
        "After": "",
        "SourceZones": {"Zone": "LAN"},
        "DestinationZones": {"Zone": "WAN"},
        "SourceNetworks": {"Network": source},
        "DestinationNetworks": {"Network": destination},
        "Services": {"Service": service},
        "Action": "Drop",
        "LogTraffic": "Enable",
    }

    try:
        fw.create("FirewallRule", rule_data)
        print(f"✅ Created deny rule: {rule_name}")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to create deny rule {rule_name}: {e}")
        return False


def list_firewall_rules(fw: Any, limit: int = 10) -> Any:
    """List firewall rules with details."""
    try:
        response = fw.read("FirewallRule")
        rules_data = response.get("data", []) if response else []
        # Ensure rules is a list
        if not isinstance(rules_data, list):
            rules_data = [rules_data] if rules_data else []

        if not rules_data:
            print("No firewall rules found")
            return []

        rules = rules_data

        print(f"\n🔥 Firewall Rules ({len(rules)} total, showing first {min(limit, len(rules))}):")
        print("-" * 80)
        print(f"{'Name':<25} {'Status':<8} {'Action':<8} {'Source':<15} {'Destination':<15}")
        print("-" * 80)

        for rule in rules[:limit]:
            name = rule.get("Name", "N/A")[:24]
            status = rule.get("Status", "N/A")[:7]
            action = rule.get("Action", "N/A")[:7]

            # Extract source and destination (simplified)
            source_networks = rule.get("SourceNetworks", {})
            destination_networks = rule.get("DestinationNetworks", {})

            source = "Any"
            destination = "Any"

            if isinstance(source_networks, dict) and "Network" in source_networks:
                source = str(source_networks["Network"])[:14]

            if isinstance(destination_networks, dict) and "Network" in destination_networks:
                destination = str(destination_networks["Network"])[:14]

            print(f"{name:<25} {status:<8} {action:<8} {source:<15} {destination:<15}")

        if len(rules) > limit:
            print(f"... and {len(rules) - limit} more rules")

        return rules

    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to list rules: {e}")
        return []


def get_rule_statistics(fw: Any) -> None:
    """Get statistics about firewall rules."""
    try:
        response = fw.read("FirewallRule")
        rules_data = response.get("data", []) if response else []
        # Ensure rules is a list
        if not isinstance(rules_data, list):
            rules_data = [rules_data] if rules_data else []

        if not rules_data:
            return

        rules = rules_data

        # Count by action
        actions: dict = {}
        statuses: dict = {}

        for rule in rules:
            action = rule.get("Action", "Unknown")
            status = rule.get("Status", "Unknown")

            actions[action] = actions.get(action, 0) + 1
            statuses[status] = statuses.get(status, 0) + 1

        print("\n📊 Rule Statistics:")
        print("-" * 25)
        print(f"  Total rules: {len(rules)}")
        print("\n  By Action:")
        for action, count in actions.items():
            print(f"    - {action}: {count}")

        print("\n  By Status:")
        for status, count in statuses.items():
            print(f"    - {status}: {count}")

    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to get rule statistics: {e}")


def disable_rule(fw: Any, rule_name: str) -> bool:
    """Disable a specific rule."""
    try:
        # Get the rule first
        response = fw.read("FirewallRule", entity_name=rule_name)
        rules_data = response.get("data", []) if response else []
        # Ensure rules is a list
        if not isinstance(rules_data, list):
            rules_data = [rules_data] if rules_data else []

        if not rules_data:
            print(f"❌ Rule '{rule_name}' not found")
            return False

        rules = rules_data

        rule = rules[0]
        rule["Status"] = "Disable"

        fw.update("FirewallRule", rule)
        print(f"✅ Disabled rule: {rule_name}")
        return True

    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to disable rule '{rule_name}': {e}")
        return False


def enable_rule(fw: Any, rule_name: str) -> bool:
    """Enable a specific rule."""
    try:
        # Get the rule first
        response = fw.read("FirewallRule", entity_name=rule_name)
        rules_data = response.get("data", []) if response else []
        # Ensure rules is a list
        if not isinstance(rules_data, list):
            rules_data = [rules_data] if rules_data else []

        if not rules_data:
            print(f"❌ Rule '{rule_name}' not found")
            return False

        rules = rules_data

        rule = rules[0]
        rule["Status"] = "Enable"

        fw.update("FirewallRule", rule)
        print(f"✅ Enabled rule: {rule_name}")
        return True

    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to enable rule '{rule_name}': {e}")
        return False


def main() -> int:
    """Demonstrate firewall rule management."""
    print("🔥 Sophos Firewall - Firewall Rules Management Example")
    print("=" * 60)

    if os.getenv("SOPHOS_PASSWORD") is None:
        print("⚠️  Please set your firewall credentials first via environment variables!")
        return 1

    try:
        with SophosFirewall(
            firewall_ip=FIREWALL_HOST, user_name=USERNAME, password=PASSWORD, certificate_verify=False
        ) as fw:
            print(f"✅ Connected to firewall: {FIREWALL_HOST}")

            # Example 1: List existing rules
            print("\n1️⃣  LISTING EXISTING FIREWALL RULES")
            print("=" * 40)

            list_firewall_rules(fw)
            get_rule_statistics(fw)

            # Example 2: Create test rules
            print("\n2️⃣  CREATING TEST FIREWALL RULES")
            print("=" * 35)

            # Define test rules
            test_rules = [
                {"name": "TEST_Allow_HTTP", "type": "allow", "source": "Any", "destination": "Any", "service": "HTTP"},
                {
                    "name": "TEST_Allow_HTTPS",
                    "type": "allow",
                    "source": "Any",
                    "destination": "Any",
                    "service": "HTTPS",
                },
                {"name": "TEST_Deny_P2P", "type": "deny", "source": "Any", "destination": "Any", "service": "Any"},
            ]

            created_rules = []

            for rule_config in test_rules:
                if rule_config["type"] == "allow" and create_basic_allow_rule(
                    fw,
                    rule_config["name"],
                    rule_config["source"],
                    rule_config["destination"],
                    rule_config["service"],
                ):
                    created_rules.append(rule_config["name"])
                elif rule_config["type"] == "deny" and create_deny_rule(
                    fw,
                    rule_config["name"],
                    rule_config["source"],
                    rule_config["destination"],
                    rule_config["service"],
                ):
                    created_rules.append(rule_config["name"])

            print(f"\n🔥 Created {len(created_rules)} test rules")

            # Example 3: Rule management operations
            print("\n3️⃣  RULE MANAGEMENT OPERATIONS")
            print("=" * 35)

            if created_rules:
                # Disable a rule
                if len(created_rules) > 0:
                    disable_rule(fw, created_rules[0])

                # Re-enable the rule
                if len(created_rules) > 0:
                    enable_rule(fw, created_rules[0])

            # Example 4: Search and filter rules
            print("\n4️⃣  SEARCHING AND FILTERING RULES")
            print("=" * 38)

            try:
                # Get all rules and filter for test rules
                response = fw.read("FirewallRule")
                all_rules_data = response.get("data", []) if response else []
                # Ensure rules is a list
                if not isinstance(all_rules_data, list):
                    all_rules_data = [all_rules_data] if all_rules_data else []

                all_rules = all_rules_data
                test_rule_count = sum(1 for rule in all_rules if "TEST_" in rule.get("Name", ""))

                print(f"🔥 Found {test_rule_count} test rules (with 'TEST_' in name)")

                # Show enabled vs disabled rules
                enabled_count = sum(1 for rule in all_rules if rule.get("Status") == "Enable")
                disabled_count = sum(1 for rule in all_rules if rule.get("Status") == "Disable")

                print("📊 Rule status summary:")
                print(f"   - Enabled: {enabled_count}")
                print(f"   - Disabled: {disabled_count}")
                print(f"   - Total: {len(all_rules)}")

            except Exception as e:  # noqa: BLE001
                print(f"❌ Search failed: {e}")

            # Example 5: Cleanup
            print("\n5️⃣  CLEANUP - DELETE TEST RULES")
            print("=" * 35)

            cleanup = input("Delete created test rules? (y/n): ").lower().strip()
            if cleanup == "y":
                for rule_name in created_rules:
                    try:
                        fw.delete("FirewallRule", entity_name=rule_name)
                        print(f"✅ Deleted rule: {rule_name}")
                    except Exception as e:  # noqa: BLE001
                        print(f"❌ Failed to delete rule {rule_name}: {e}")
            else:
                print("⏭️  Skipping cleanup - test rules remain")
                print(f"Created rules: {', '.join(created_rules)}")

            # Final statistics
            print("\n📊 FINAL STATISTICS")
            print("=" * 20)
            get_rule_statistics(fw)

    except Exception as e:  # noqa: BLE001
        print(f"\n❌ Error: {e}")
        return 1

    print("\n✅ Firewall rules management example completed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
