#!/usr/bin/env python3
"""
Batch Operations Example

This script demonstrates how to perform bulk operations efficiently,
including creating multiple objects at once, batch updates, and
bulk deletions with proper error handling.
"""

import sys
import time
from typing import Any, Dict, List

from firewall_api import EQ, SophosFirewall


def batch_create_hosts(firewall: SophosFirewall, host_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Create multiple hosts in batch with progress tracking."""
    print(f"🚀 Creating {len(host_list)} hosts in batch...")

    results: Dict[str, Any] = {"success": [], "failed": [], "total": len(host_list)}

    for index, host_data in enumerate(host_list, 1):
        try:
            print(f"   [{index:2d}/{len(host_list)}] Creating {host_data['Name']}...", end="")

            firewall.create("IPHost", host_data)

            results["success"].append(host_data["Name"])
            print(" ✅")

            # Small delay to avoid overwhelming the firewall
            time.sleep(0.1)

        except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
            results["failed"].append({"name": host_data["Name"], "error": str(exc)})
            print(f" ❌ {str(exc)[:50]}...")

    return results


def batch_update_descriptions(
    firewall: SophosFirewall, host_names: List[str], new_description_suffix: str
) -> Dict[str, Any]:
    """Update descriptions for multiple hosts."""
    print(f"🔄 Updating descriptions for {len(host_names)} hosts...")

    results: Dict[str, Any] = {"success": [], "failed": [], "total": len(host_names)}

    for index, host_name in enumerate(host_names, 1):
        try:
            print(f"   [{index:2d}/{len(host_names)}] Updating {host_name}...", end="")

            response = firewall.read("IPHost", host_name, EQ)
            if not response.data:
                results["failed"].append({"name": host_name, "error": "Host not found"})
                print(" ❌ Not found")
                continue

            host = response.data[0]
            current_desc = host.get("Description", "")
            host["Description"] = f"{current_desc} {new_description_suffix}".strip()

            firewall.update("IPHost", host)

            results["success"].append(host_name)
            print(" ✅")

            time.sleep(0.1)

        except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
            results["failed"].append({"name": host_name, "error": str(exc)})
            print(f" ❌ {str(exc)[:50]}...")

    return results


def batch_delete_hosts(firewall: SophosFirewall, host_names: List[str]) -> Dict[str, Any]:
    """Delete multiple hosts with confirmation."""
    print(f"🗑️  Deleting {len(host_names)} hosts...")

    results: Dict[str, Any] = {"success": [], "failed": [], "total": len(host_names)}

    for index, host_name in enumerate(host_names, 1):
        try:
            print(f"   [{index:2d}/{len(host_names)}] Deleting {host_name}...", end="")

            firewall.delete("IPHost", entity_name=host_name)

            results["success"].append(host_name)
            print(" ✅")

            time.sleep(0.1)

        except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
            results["failed"].append({"name": host_name, "error": str(exc)})
            print(f" ❌ {str(exc)[:50]}...")

    return results


def generate_test_hosts(count: int = 10) -> List[Dict[str, Any]]:
    """Generate test host data for batch operations."""
    hosts = []

    for index in range(1, count + 1):
        host_data = {
            "Name": f"BATCH_TEST_Host_{index:02d}",
            "IPAddress": f"192.168.100.{index + 10}",
            "HostType": "IP",
            "Description": f"Batch test host {index} - created by batch operation",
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
        for failure in results["failed"][:5]:
            print(f"      • {failure['name']}: {failure['error'][:50]}...")

        if len(results["failed"]) > 5:
            print(f"      ... and {len(results['failed']) - 5} more failures")


def main() -> int:
    """Demonstrate batch operations."""
    print("🔄 Sophos Firewall - Batch Operations Example")
    print("=" * 50)

    config = "../../.credentials/config.ini"

    try:
        with SophosFirewall(config_path=config, config_section="Firewall") as firewall:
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

            create_results = batch_create_hosts(firewall, test_hosts)
            print_batch_results("Create", create_results)

            if not create_results["success"]:
                print("❌ No hosts were created successfully. Skipping remaining operations.")
                return 1

            # Example 3: Batch update descriptions
            print("\n3️⃣  BATCH UPDATE OPERATIONS")
            print("=" * 35)

            hosts_to_update = create_results["success"][:10]
            update_results = batch_update_descriptions(firewall, hosts_to_update, "[BATCH_UPDATED]")
            print_batch_results("Update", update_results)

            # Example 4: Show statistics
            print("\n4️⃣  BATCH STATISTICS")
            print("=" * 25)

            try:
                response = firewall.read("IPHost")
                all_hosts_data = response.data
                total_hosts = len(all_hosts_data)
                test_host_count = sum(1 for host in all_hosts_data if "BATCH_TEST" in host.get("Name", ""))

                print(f"📊 Total IP hosts in firewall: {total_hosts}")
                print(f"📊 Our test hosts: {test_host_count}")
                print(f"📊 Success rate for creates: {len(create_results['success'])} / {len(test_hosts)}")
                print(f"📊 Success rate for updates: {len(update_results['success'])} / {len(hosts_to_update)}")

            except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
                print(f"❌ Failed to get statistics: {exc}")

            # Example 5: Cleanup with confirmation
            print("\n5️⃣  CLEANUP OPERATIONS")
            print("=" * 28)

            cleanup = input("Delete all created test hosts? (y/n): ").lower().strip()
            delete_results: Dict[str, Any] = {"success": []}
            if cleanup == "y":
                delete_results = batch_delete_hosts(firewall, create_results["success"])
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

    except (ConnectionError, KeyError, OSError, RuntimeError, ValueError) as exc:
        print(f"\n❌ Error: {exc}")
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
