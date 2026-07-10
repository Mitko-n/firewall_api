#!/usr/bin/env python3
"""
Batch Operations Example

This script demonstrates how to perform bulk operations efficiently,
including creating multiple objects at once, batch updates, and
bulk deletions with proper error handling.
"""

import sys
import time
from configparser import ConfigParser
from pathlib import Path
from typing import Any, Dict, List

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


def batch_create_hosts(fw: SophosFirewall, host_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Create multiple hosts in batch with progress tracking."""
    print(f"🚀 Creating {len(host_list)} hosts in batch...")

    results: Dict[str, Any] = {"success": [], "failed": [], "total": len(host_list)}

    for i, host_data in enumerate(host_list, 1):
        try:
            # Show progress
            print(f"   [{i:2d}/{len(host_list)}] Creating {host_data['Name']}...", end="")

            # Create the host
            fw.create("IPHost", host_data)

            results["success"].append(host_data["Name"])
            print(" ✅")

            # Small delay to avoid overwhelming the firewall
            time.sleep(0.1)

        except Exception as e:  # noqa
            results["failed"].append({"name": host_data["Name"], "error": str(e)})
            print(f" ❌ {str(e)[:50]}...")

    return results


def batch_update_descriptions(fw: SophosFirewall, host_names: List[str], new_description_suffix: str) -> Dict[str, Any]:
    """Update descriptions for multiple hosts."""
    print(f"🔄 Updating descriptions for {len(host_names)} hosts...")

    results: Dict[str, Any] = {"success": [], "failed": [], "total": len(host_names)}

    for i, host_name in enumerate(host_names, 1):
        try:
            print(f"   [{i:2d}/{len(host_names)}] Updating {host_name}...", end="")

            # Get current host data
            response = fw.read("IPHost", host_name, "=")
            if not response.data:
                results["failed"].append({"name": host_name, "error": "Host not found"})
                print(" ❌ Not found")
                continue

            hosts = response.data

            host = hosts[0]
            current_desc = host.get("Description", "")
            host["Description"] = f"{current_desc} {new_description_suffix}".strip()

            # Update the host
            _ = fw.update("IPHost", host)

            results["success"].append(host_name)
            print(" ✅")

            time.sleep(0.1)

        except Exception as e:  # noqa
            results["failed"].append({"name": host_name, "error": str(e)})
            print(f" ❌ {str(e)[:50]}...")

    return results


def batch_delete_hosts(fw: SophosFirewall, host_names: List[str]) -> Dict[str, Any]:
    """Delete multiple hosts with confirmation."""
    print(f"🗑️  Deleting {len(host_names)} hosts...")

    results: Dict[str, Any] = {"success": [], "failed": [], "total": len(host_names)}

    for i, host_name in enumerate(host_names, 1):
        try:
            print(f"   [{i:2d}/{len(host_names)}] Deleting {host_name}...", end="")

            fw.delete("IPHost", entity_name=host_name)

            results["success"].append(host_name)
            print(" ✅")

            time.sleep(0.1)

        except Exception as e:  # noqa
            results["failed"].append({"name": host_name, "error": str(e)})
            print(f" ❌ {str(e)[:50]}...")

    return results


def generate_test_hosts(count: int = 10) -> List[Dict[str, Any]]:
    """Generate test host data for batch operations."""
    hosts = []

    for i in range(1, count + 1):
        host_data = {
            "Name": f"BATCH_TEST_Host_{i:02d}",
            "IPAddress": f"192.168.100.{i + 10}",
            "HostType": "IP",
            "Description": f"Batch test host {i} - created by batch operation",
        }
        hosts.append(host_data)

    return hosts


def print_batch_results(operation_name: str, results: Dict[str, Any]) -> None:
    """Print formatted results of batch operation."""
    print(f"\n📊 {operation_name.upper()} RESULTS:")
    print("-" * 40)
    print(f"   ✅ Successful: {len(results['success'])}")
    print(f"   ❌ Failed: {len(results['failed'])}")
    print(f"   📊 Total: {results['total']}")

    success_rate = (len(results["success"]) / results["total"] * 100) if results["total"] > 0 else 0
    print(f"   📈 Success Rate: {success_rate:.1f}%")

    if results["failed"]:
        print("\n   Failed operations:")
        for failure in results["failed"][:5]:  # Show first 5 failures
            print(f"      • {failure['name']}: {failure['error'][:50]}...")

        if len(results["failed"]) > 5:
            print(f"      ... and {len(results['failed']) - 5} more failures")


def main() -> int:
    """Demonstrate batch operations."""
    print("🔄 Sophos Firewall - Batch Operations Example")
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

        # Example 1: Generate test data
        print("\n1️⃣  GENERATING TEST DATA")
        print("=" * 30)

        host_count = 15
        test_hosts = generate_test_hosts(host_count)

        print(f"📝 Generated {len(test_hosts)} test hosts")
        print("   Sample hosts:")
        for host in test_hosts[:3]:
            print(f"      • {host['Name']} ({host['IPAddress']})")
        print(f"      ... and {len(test_hosts) - 3} more")

        # Example 2: Batch create hosts
        print("\n2️⃣  BATCH CREATE OPERATIONS")
        print("=" * 35)

        create_results = batch_create_hosts(fw, test_hosts)
        print_batch_results("Create", create_results)

        if not create_results["success"]:
            print("❌ No hosts were created successfully. Skipping remaining operations.")
            return 1

        # Example 3: Batch update descriptions
        print("\n3️⃣  BATCH UPDATE OPERATIONS")
        print("=" * 35)

        # Update only successfully created hosts
        hosts_to_update = create_results["success"][:10]  # Update first 10
        update_results = batch_update_descriptions(fw, hosts_to_update, "[BATCH_UPDATED]")
        print_batch_results("Update", update_results)

        # Example 4: Show some statistics
        print("\n4️⃣  BATCH STATISTICS")
        print("=" * 25)

        try:
            # Count total IP hosts
            response = fw.read("IPHost")
            all_hosts_data = response.data
            total_hosts = len(all_hosts_data)

            # Count our test hosts
            test_host_count = sum(1 for host in all_hosts_data if "BATCH_TEST" in host.get("Name", ""))

            print(f"📊 Total IP hosts in firewall: {total_hosts}")
            print(f"📊 Our test hosts: {test_host_count}")
            print(f"📊 Success rate for creates: {len(create_results['success'])} / {len(test_hosts)}")
            print(f"📊 Success rate for updates: {len(update_results['success'])} / {len(hosts_to_update)}")

        except Exception as e:  # noqa
            print(f"❌ Failed to get statistics: {e}")

        # Example 5: Cleanup with confirmation
        print("\n5️⃣  CLEANUP OPERATIONS")
        print("=" * 28)

        cleanup = input("Delete all created test hosts? (y/n): ").lower().strip()
        if cleanup == "y":
            # Delete all successfully created hosts
            delete_results = batch_delete_hosts(fw, create_results["success"])
            print_batch_results("Delete", delete_results)
        else:
            print("⏭️  Skipping cleanup")
            print(
                f"Created hosts: {', '.join(create_results['success'][:5])}"
                + (
                    f" ... and {len(create_results['success']) - 5} more"
                    if len(create_results["success"]) > 5
                    else ""
                )
            )

        # Final summary
        print("\n📋 BATCH OPERATIONS SUMMARY")
        print("=" * 35)
        print(f"   🏭 Hosts processed: {len(test_hosts)}")
        print(f"   ✅ Successfully created: {len(create_results['success'])}")
        print(f"   🔄 Successfully updated: {len(update_results['success'])}")
        if cleanup == "y":
            print(f"   🗑️  Successfully deleted: {len(delete_results['success'])}")

    except Exception as e:  # noqa
        print(f"\n❌ Error: {e}")
        return 1

    print("\n✅ Batch operations example completed!")
    print("💡 Tips for production batch operations:")
    print("   • Use smaller batches to avoid timeouts")
    print("   • Implement retry logic for failed operations")
    print("   • Add progress indicators for long operations")
    print("   • Log all operations for audit purposes")
    print("   • Test with small batches first")

    return 0


if __name__ == "__main__":
    sys.exit(main())
