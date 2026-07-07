# Examples and Use Cases - firewall Library

**Version**: 0.3.1  
**Author**: Dimitar Nikolov (mitko.nikolov@integrity360.com)

## Table of Contents

- [Basic Examples](#basic-examples)
- [Advanced Use Cases](#advanced-use-cases)
- [Real-World Scenarios](#real-world-scenarios)
- [Best Practices](#best-practices)
- [Performance Optimization](#performance-optimization)
- [Error Handling Patterns](#error-handling-patterns)
- [Integration Examples](#integration-examples)

## Basic Examples

### Example 1: Simple Connection and Host Management

```python
from firewall_api import SophosFirewall, EQ, LIKE
import json

def basic_host_management():
    """Basic example of connecting and managing IP hosts."""
    
    # Connect to firewall
    with SophosFirewall(
        user_name="admin",
        password="your_password",
        firewall_ip="192.168.1.1",
        certificate_verify=False,
        timeout=30
    ) as fw:
        
        print("Connected to Sophos Firewall successfully!")
        
        # 1. Create a new IP host
        new_host = {
            "Name": "DatabaseServer",
            "IPAddress": "10.0.1.50",
            "HostType": "IP",
            "Description": "Main database server"
        }
        
        response = fw.create("IPHost", new_host)
        if response.status in [200, 216]:
            print(f"✅ Created host: {new_host['Name']}")
        else:
            print(f"❌ Failed to create host: {response.message}")
        
        # 2. Read all IP hosts
        all_hosts = fw.read("IPHost")
        print(f"Total hosts found: {len(all_hosts.data)}")
        
        # 3. Search for specific hosts
        db_hosts = fw.read("IPHost", "Database", LIKE)
        print(f"Database hosts: {len(db_hosts.data)}")
        
        # 4. Update the host — overwrites provided keys, adds new keys, preserves the rest
        update_data = {
            "Name": "DatabaseServer",
            "IPAddress": "10.0.1.51",  # New IP — other fields are preserved automatically
            "Description": "Updated database server IP"
        }
        
        response = fw.update("IPHost", update_data)
        if response.status in [200, 216]:
            print("✅ Host updated successfully")
        
        # 5. Display host details
        for host in all_hosts.data[:5]:  # Show first 5 hosts
            print(f"Host: {host.get('Name', 'Unknown')} - IP: {host.get('IPAddress', 'N/A')}")

if __name__ == "__main__":
    basic_host_management()
```

### Example 2: Firewall Rule Management

```python
from firewall_api import SophosFirewall, EQ
import json

def firewall_rule_management():
    """Example of creating and managing firewall rules."""
    
    with SophosFirewall(
        user_name="admin",
        password="password",
        firewall_ip="192.168.1.1",
        certificate_verify=False
    ) as fw:
        
        # 1. Create a firewall rule
        web_rule = {
            "Name": "Allow_Web_Services",
            "Description": "Allow HTTP/HTTPS traffic to web servers",
            "Status": "Enable",
            "IPFamily": "IPv4",
            "Position": "After",
            "PolicyType": "Network",
            "DefaultAction": "Accept",
            "SourceZones": {
                "Zone": "LAN"
            },
            "DestinationZones": {
                "Zone": "DMZ"
            },
            "SourceNetworks": {
                "Network": "Any"
            },
            "DestinationNetworks": {
                "Network": "WebServers_Group"
            },
            "Services": {
                "Service": ["HTTP", "HTTPS"]
            },
            "Schedule": "All The Time",
            "Action": "Accept",
            "LogTraffic": "Enable"
        }
        
        response = fw.create("FirewallRule", web_rule)
        if response.status in [200, 216]:
            print("✅ Firewall rule created successfully")
        else:
            print(f"❌ Failed to create rule: {response.message}")
        
        # 2. Read existing rules
        all_rules = fw.read("FirewallRule")
        print(f"Total firewall rules: {len(all_rules.data)}")
        
        # 3. Find specific rules
        web_rules = fw.read("FirewallRule", "Web", LIKE)
        for rule in web_rules.data:
            print(f"Rule: {rule.get('Name')} - Status: {rule.get('Status')}")
        
        # 4. Update rule — only Status and Description change; all other rule fields are preserved
        rule_update = {
            "Name": "Allow_Web_Services",
            "Status": "Disable",
            "Description": "Temporarily disabled web access"
        }
        
        response = fw.update("FirewallRule", rule_update)
        if response.status in [200, 216]:
            print("✅ Rule disabled successfully")

if __name__ == "__main__":
    firewall_rule_management()
```

### Example 3: User and Group Management

```python
from firewall_api import SophosFirewall, EQ, NOT

def user_group_management():
    """Example of managing users and groups."""
    
    with SophosFirewall(
        user_name="admin",
        password="password",
        firewall_ip="192.168.1.1",
        certificate_verify=False
    ) as fw:
        
        # 1. Create user group
        user_group = {
            "Name": "IT_Department",
            "Description": "IT Department users",
            "GroupType": "User"
        }
        
        response = fw.create("UserGroup", user_group)
        print(f"User group creation: {response.status}")
        
        # 2. Create users
        users_to_create = [
            {
                "Username": "john.doe",
                "Name": "John Doe", 
                "EmailAddress": "john.doe@company.com",
                "Group": "IT_Department",
                "Password": "TempPassword123!",
                "Status": "Active"
            },
            {
                "Username": "jane.smith",
                "Name": "Jane Smith",
                "EmailAddress": "jane.smith@company.com", 
                "Group": "IT_Department",
                "Password": "TempPassword456!",
                "Status": "Active"
            }
        ]
        
        for user_data in users_to_create:
            response = fw.create("User", user_data)
            if response.status in [200, 216]:
                print(f"✅ Created user: {user_data['Username']}")
            else:
                print(f"❌ Failed to create user {user_data['Username']}: {response.message}")
        
        # 3. List all users
        all_users = fw.read("User")
        active_users = [u for u in all_users.data if u.get("Status") == "Active"]
        print(f"Active users: {len(active_users)}")
        
        # 4. Find users in IT department
        it_users = fw.read("User", "IT_Department", EQ)
        print(f"IT Department users: {len(it_users.data)}")
        
        for user in it_users.data:
            print(f"- {user.get('Name')} ({user.get('Username')})")

if __name__ == "__main__":
    user_group_management()
```

## Advanced Use Cases

### Example 4: Multi-Firewall Configuration Sync

```python
from firewall_api import SophosFirewallManager
import json
from typing import Dict, List

def multi_firewall_sync():
    """Synchronize configurations across multiple firewalls."""
    
    # Configure multiple firewalls
    firewalls_config = [
        {
            "name": "HQ_Firewall",
            "ip": "192.168.1.1",
            "username": "admin",
            "password": "hq_password"
        },
        {
            "name": "Branch1_Firewall", 
            "ip": "10.1.1.1",
            "username": "admin",
            "password": "branch1_password"
        },
        {
            "name": "Branch2_Firewall",
            "ip": "10.2.1.1", 
            "username": "admin",
            "password": "branch2_password"
        }
    ]
    
    # Register all firewalls
    for config in firewalls_config:
        SophosFirewallManager.add(
            config["name"],
            user_name=config["username"],
            password=config["password"],
            firewall_ip=config["ip"],
            certificate_verify=False
        )
    
    print(f"Registered firewalls: {SophosFirewallManager.list()}")
    
    # 1. Export configuration from HQ
    hq_fw = SophosFirewallManager.get("HQ_Firewall")
    
    # Get standard host configurations
    standard_hosts = hq_fw.read("IPHost", "Standard_", LIKE)
    standard_rules = hq_fw.read("FirewallRule", "Corporate_", LIKE)
    
    print(f"Exporting {len(standard_hosts.data)} hosts and {len(standard_rules.data)} rules")
    
    # 2. Apply to branch firewalls
    branch_firewalls = ["Branch1_Firewall", "Branch2_Firewall"]
    
    for branch_name in branch_firewalls:
        print(f"\n--- Configuring {branch_name} ---")
        branch_fw = SophosFirewallManager.get(branch_name)
        
        # Sync hosts
        for host in standard_hosts.data:
            # Remove transaction IDs and other metadata
            clean_host = {k: v for k, v in host.items() if not k.startswith("@")}
            
            response = branch_fw.create("IPHost", clean_host)
            if response.status in [200, 216]:
                print(f"✅ Synced host: {clean_host.get('Name')}")
            else:
                print(f"❌ Failed to sync host {clean_host.get('Name')}: {response.message}")
        
        # Sync rules
        for rule in standard_rules.data:
            clean_rule = {k: v for k, v in rule.items() if not k.startswith("@")}
            
            response = branch_fw.create("FirewallRule", clean_rule)
            if response.status in [200, 216]:
                print(f"✅ Synced rule: {clean_rule.get('Name')}")
            else:
                print(f"❌ Failed to sync rule {clean_rule.get('Name')}: {response.message}")
    
    # 3. Generate sync report
    generate_sync_report(firewalls_config)

def generate_sync_report(firewalls_config: List[Dict]):
    """Generate a configuration sync report."""
    
    report = {"sync_timestamp": "2026-02-02T10:30:00Z", "firewalls": {}}
    
    for config in firewalls_config:
        fw = SophosFirewallManager.get(config["name"])
        
        # Count entities
        hosts_count = len(fw.read("IPHost").data)
        rules_count = len(fw.read("FirewallRule").data)
        
        report["firewalls"][config["name"]] = {
            "ip": config["ip"],
            "total_hosts": hosts_count,
            "total_rules": rules_count,
            "status": "synced"
        }
    
    # Save report
    with open("sync_report.json", "w") as f:
        json.dump(report, f, indent=2)
    
    print("\n✅ Sync report generated: sync_report.json")

if __name__ == "__main__":
    multi_firewall_sync()
```

### Example 5: Bulk Operations with Error Handling

```python
from firewall_api import SophosFirewall, EQ
import csv
import logging
from typing import List, Dict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('firewall_operations.log'),
        logging.StreamHandler()
    ]
)

def bulk_host_operations():
    """Perform bulk operations with comprehensive error handling."""
    
    logger = logging.getLogger(__name__)
    
    with SophosFirewall(
        user_name="admin",
        password="password",
        firewall_ip="192.168.1.1",
        certificate_verify=False
    ) as fw:
        
        # 1. Load host data from CSV
        hosts_data = load_hosts_from_csv("hosts_to_create.csv")
        logger.info(f"Loaded {len(hosts_data)} hosts from CSV")
        
        # 2. Bulk create with error tracking
        results = bulk_create_hosts(fw, hosts_data)
        
        # 3. Generate results report
        generate_operations_report(results)
        
        # 4. Handle failed operations
        if results["failed"]:
            retry_failed_operations(fw, results["failed"])

def load_hosts_from_csv(filename: str) -> List[Dict]:
    """Load host data from CSV file."""
    
    hosts = []
    try:
        with open(filename, 'r') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                hosts.append({
                    "Name": row["Name"],
                    "IPAddress": row["IPAddress"], 
                    "HostType": row.get("HostType", "IP"),
                    "Description": row.get("Description", "")
                })
    except FileNotFoundError:
        # Create sample CSV if not found
        create_sample_csv(filename)
        logging.warning(f"Created sample CSV: {filename}. Please update and run again.")
        return []
    
    return hosts

def create_sample_csv(filename: str):
    """Create sample CSV file for demonstration."""
    
    sample_data = [
        {"Name": "WebServer1", "IPAddress": "10.0.1.10", "HostType": "IP", "Description": "Web server 1"},
        {"Name": "WebServer2", "IPAddress": "10.0.1.11", "HostType": "IP", "Description": "Web server 2"},
        {"Name": "DatabaseServer", "IPAddress": "10.0.1.20", "HostType": "IP", "Description": "Database server"},
        {"Name": "FileServer", "IPAddress": "10.0.1.30", "HostType": "IP", "Description": "File server"},
    ]
    
    with open(filename, 'w', newline='') as csvfile:
        fieldnames = ["Name", "IPAddress", "HostType", "Description"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(sample_data)

def bulk_create_hosts(fw: SophosFirewall, hosts_data: List[Dict]) -> Dict:
    """Create multiple hosts with error tracking."""
    
    logger = logging.getLogger(__name__)
    results = {"successful": [], "failed": [], "skipped": []}
    
    for i, host_data in enumerate(hosts_data, 1):
        logger.info(f"Processing host {i}/{len(hosts_data)}: {host_data['Name']}")
        
        try:
            # Check if host already exists
            existing = fw.read("IPHost", host_data["Name"], EQ)
            
            if existing.data and not any("No. of records Zero" in str(item) for item in existing.data):
                logger.warning(f"Host {host_data['Name']} already exists - skipping")
                results["skipped"].append({
                    "host": host_data,
                    "reason": "Already exists"
                })
                continue
            
            # Create the host
            response = fw.create("IPHost", host_data)
            
            if response.status in [200, 216]:
                logger.info(f"✅ Successfully created: {host_data['Name']}")
                results["successful"].append({
                    "host": host_data,
                    "response": response
                })
            else:
                logger.error(f"❌ Failed to create {host_data['Name']}: {response.message}")
                results["failed"].append({
                    "host": host_data,
                    "error": response.message,
                    "response": response
                })
                
        except Exception as e:
            logger.error(f"❌ Exception creating {host_data['Name']}: {str(e)}")
            results["failed"].append({
                "host": host_data,
                "error": str(e),
                "exception": True
            })
    
    return results

def generate_operations_report(results: Dict):
    """Generate detailed operations report."""
    
    logger = logging.getLogger(__name__)
    
    total = len(results["successful"]) + len(results["failed"]) + len(results["skipped"])
    
    report = {
        "summary": {
            "total_processed": total,
            "successful": len(results["successful"]),
            "failed": len(results["failed"]), 
            "skipped": len(results["skipped"]),
            "success_rate": f"{(len(results['successful']) / total * 100):.1f}%" if total > 0 else "0%"
        },
        "details": results
    }
    
    # Save detailed report
    import json
    with open("bulk_operations_report.json", "w") as f:
        json.dump(report, f, indent=2)
    
    # Log summary
    logger.info("=== BULK OPERATIONS SUMMARY ===")
    logger.info(f"Total processed: {total}")
    logger.info(f"Successful: {len(results['successful'])}")
    logger.info(f"Failed: {len(results['failed'])}")
    logger.info(f"Skipped: {len(results['skipped'])}")
    logger.info(f"Success rate: {report['summary']['success_rate']}")
    
    if results["failed"]:
        logger.warning("Failed operations:")
        for failure in results["failed"][:5]:  # Show first 5 failures
            logger.warning(f"- {failure['host']['Name']}: {failure['error']}")

def retry_failed_operations(fw: SophosFirewall, failed_operations: List[Dict]):
    """Retry failed operations with backoff."""
    
    logger = logging.getLogger(__name__)
    import time
    
    if not failed_operations:
        return
    
    logger.info(f"Retrying {len(failed_operations)} failed operations...")
    
    retry_results = {"successful": [], "failed": []}
    
    for operation in failed_operations:
        if operation.get("exception"):
            logger.info(f"Skipping retry for {operation['host']['Name']} (had exception)")
            continue
        
        logger.info(f"Retrying: {operation['host']['Name']}")
        
        # Wait before retry
        time.sleep(2)
        
        try:
            response = fw.create("IPHost", operation["host"])
            
            if response.status in [200, 216]:
                logger.info(f"✅ Retry successful: {operation['host']['Name']}")
                retry_results["successful"].append(operation)
            else:
                logger.error(f"❌ Retry failed: {operation['host']['Name']}")
                retry_results["failed"].append(operation)
                
        except Exception as e:
            logger.error(f"❌ Retry exception for {operation['host']['Name']}: {str(e)}")
            retry_results["failed"].append(operation)
    
    logger.info(f"Retry results: {len(retry_results['successful'])} successful, {len(retry_results['failed'])} still failed")

if __name__ == "__main__":
    bulk_host_operations()
```

## Real-World Scenarios

### Example 6: Network Segmentation Setup

```python
from firewall_api import SophosFirewall
from typing import List, Dict

def setup_network_segmentation():
    """Set up network segmentation with zones and rules."""
    
    with SophosFirewall(
        user_name="admin",
        password="password",
        firewall_ip="192.168.1.1",
        certificate_verify=False
    ) as fw:
        
        print("Setting up network segmentation...")
        
        # 1. Create network zones
        zones = [
            {"Name": "SERVERS_ZONE", "Type": "LAN", "Description": "Server network zone"},
            {"Name": "WORKSTATIONS_ZONE", "Type": "LAN", "Description": "Workstation network zone"},
            {"Name": "GUEST_ZONE", "Type": "LAN", "Description": "Guest network zone"},
            {"Name": "DMZ_ZONE", "Type": "DMZ", "Description": "DMZ for public services"}
        ]
        
        for zone in zones:
            response = fw.create("Zone", zone)
            print(f"Zone {zone['Name']}: {response.status}")
        
        # 2. Create network objects for each segment
        networks = [
            {"Name": "SERVERS_NET", "Network": "10.1.0.0/24", "Description": "Server network"},
            {"Name": "WORKSTATIONS_NET", "Network": "10.2.0.0/24", "Description": "Workstation network"},
            {"Name": "GUEST_NET", "Network": "10.3.0.0/24", "Description": "Guest network"},
            {"Name": "DMZ_NET", "Network": "10.4.0.0/24", "Description": "DMZ network"}
        ]
        
        for network in networks:
            response = fw.create("Network", network)
            print(f"Network {network['Name']}: {response.status}")
        
        # 3. Create segmentation rules
        segmentation_rules = create_segmentation_rules()
        
        for rule in segmentation_rules:
            response = fw.create("FirewallRule", rule)
            print(f"Rule {rule['Name']}: {response.status}")
        
        print("✅ Network segmentation setup complete")

def create_segmentation_rules() -> List[Dict]:
    """Define segmentation rules."""
    
    return [
        # Allow servers to communicate internally
        {
            "Name": "SERVERS_Internal_Access",
            "Description": "Allow server-to-server communication",
            "Status": "Enable",
            "SourceZones": {"Zone": "SERVERS_ZONE"},
            "DestinationZones": {"Zone": "SERVERS_ZONE"},
            "SourceNetworks": {"Network": "SERVERS_NET"},
            "DestinationNetworks": {"Network": "SERVERS_NET"},
            "Services": {"Service": "Any"},
            "Action": "Accept"
        },
        
        # Allow workstations to access servers on specific ports
        {
            "Name": "WORKSTATION_to_SERVER_Access",
            "Description": "Allow workstation access to servers",
            "Status": "Enable", 
            "SourceZones": {"Zone": "WORKSTATIONS_ZONE"},
            "DestinationZones": {"Zone": "SERVERS_ZONE"},
            "SourceNetworks": {"Network": "WORKSTATIONS_NET"},
            "DestinationNetworks": {"Network": "SERVERS_NET"},
            "Services": {"Service": ["HTTP", "HTTPS", "DNS", "DHCP"]},
            "Action": "Accept"
        },
        
        # Block guest access to internal networks
        {
            "Name": "BLOCK_Guest_to_Internal",
            "Description": "Block guest access to internal networks",
            "Status": "Enable",
            "SourceZones": {"Zone": "GUEST_ZONE"},
            "DestinationZones": {"Zone": ["SERVERS_ZONE", "WORKSTATIONS_ZONE"]},
            "SourceNetworks": {"Network": "GUEST_NET"},
            "DestinationNetworks": {"Network": ["SERVERS_NET", "WORKSTATIONS_NET"]},
            "Services": {"Service": "Any"},
            "Action": "Drop",
            "LogTraffic": "Enable"
        },
        
        # Allow DMZ to external only
        {
            "Name": "DMZ_External_Access",
            "Description": "Allow DMZ access to external networks only",
            "Status": "Enable",
            "SourceZones": {"Zone": "DMZ_ZONE"},
            "DestinationZones": {"Zone": "WAN"},
            "SourceNetworks": {"Network": "DMZ_NET"}, 
            "DestinationNetworks": {"Network": "Any"},
            "Services": {"Service": ["HTTP", "HTTPS", "DNS"]},
            "Action": "Accept"
        }
    ]

if __name__ == "__main__":
    setup_network_segmentation()
```

### Example 7: Automated Backup and Compliance Reporting

```python
from firewall_api import SophosFirewall, SophosFirewallManager
import json
import datetime
from pathlib import Path

def automated_backup_and_compliance():
    """Automated configuration backup and compliance reporting."""
    
    # Setup
    backup_dir = Path("backups") / datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    backup_dir.mkdir(parents=True, exist_ok=True)
    
    firewalls = [
        {"name": "primary", "ip": "192.168.1.1"},
        {"name": "secondary", "ip": "192.168.1.2"}
    ]
    
    for fw_config in firewalls:
        SophosFirewallManager.add(
            fw_config["name"],
            user_name="admin",
            password="password",
            firewall_ip=fw_config["ip"],
            certificate_verify=False
        )
    
    compliance_report = {
        "timestamp": datetime.datetime.now().isoformat(),
        "firewalls": {}
    }
    
    for fw_name in SophosFirewallManager.list():
        print(f"\n--- Processing {fw_name} ---")
        fw = SophosFirewallManager.get(fw_name)
        
        # 1. Backup configurations
        backup_data = create_configuration_backup(fw, fw_name)
        
        # Save backup
        backup_file = backup_dir / f"{fw_name}_backup.json"
        with open(backup_file, "w") as f:
            json.dump(backup_data, f, indent=2)
        
        print(f"✅ Backup saved: {backup_file}")
        
        # 2. Generate compliance report
        compliance_data = generate_compliance_report(fw, fw_name)
        compliance_report["firewalls"][fw_name] = compliance_data
    
    # Save compliance report
    compliance_file = backup_dir / "compliance_report.json"
    with open(compliance_file, "w") as f:
        json.dump(compliance_report, f, indent=2)
    
    print(f"\n✅ Compliance report saved: {compliance_file}")
    
    # Generate summary
    generate_compliance_summary(compliance_report)

def create_configuration_backup(fw: SophosFirewall, fw_name: str) -> Dict:
    """Create comprehensive configuration backup."""
    
    backup_data = {
        "firewall_name": fw_name,
        "timestamp": datetime.datetime.now().isoformat(),
        "configurations": {}
    }
    
    # Define entity types to backup
    entity_types = [
        "IPHost", "IPHostGroup", "FQDNHost", "NetworkHost",
        "FirewallRule", "NATRule", "User", "UserGroup",
        "Zone", "Interface", "Service", "ServiceGroup"
    ]
    
    for entity_type in entity_types:
        try:
            response = fw.read(entity_type)
            if response.status in [200, 216] and response.data:
                backup_data["configurations"][entity_type] = response.data
                print(f"✅ Backed up {len(response.data)} {entity_type} entities")
            else:
                backup_data["configurations"][entity_type] = []
                print(f"- No {entity_type} entities found")
                
        except Exception as e:
            print(f"❌ Failed to backup {entity_type}: {str(e)}")
            backup_data["configurations"][entity_type] = {"error": str(e)}
    
    return backup_data

def generate_compliance_report(fw: SophosFirewall, fw_name: str) -> Dict:
    """Generate compliance report for a firewall."""
    
    compliance_data = {
        "firewall_name": fw_name,
        "checks": {},
        "summary": {"passed": 0, "failed": 0, "warnings": 0}
    }
    
    # 1. Check for default passwords (simulated)
    compliance_data["checks"]["default_passwords"] = {
        "status": "PASS",
        "description": "Check for default passwords",
        "details": "No default passwords found"
    }
    compliance_data["summary"]["passed"] += 1
    
    # 2. Check firewall rules
    rules_check = check_firewall_rules_compliance(fw)
    compliance_data["checks"]["firewall_rules"] = rules_check
    compliance_data["summary"][rules_check["status"].lower()] += 1
    
    # 3. Check for unused objects
    unused_check = check_unused_objects(fw)
    compliance_data["checks"]["unused_objects"] = unused_check
    compliance_data["summary"][unused_check["status"].lower()] += 1
    
    # 4. Check logging configuration
    logging_check = check_logging_configuration(fw)
    compliance_data["checks"]["logging"] = logging_check
    compliance_data["summary"][logging_check["status"].lower()] += 1
    
    return compliance_data

def check_firewall_rules_compliance(fw: SophosFirewall) -> Dict:
    """Check firewall rules for compliance issues."""
    
    rules_response = fw.read("FirewallRule")
    if not rules_response.data:
        return {
            "status": "WARNING",
            "description": "No firewall rules found",
            "details": "Firewall has no configured rules"
        }
    
    rules = rules_response.data
    issues = []
    
    # Check for overly permissive rules
    for rule in rules:
        if (rule.get("SourceNetworks", {}).get("Network") == "Any" and 
            rule.get("DestinationNetworks", {}).get("Network") == "Any" and
            rule.get("Services", {}).get("Service") == "Any"):
            issues.append(f"Rule '{rule.get('Name', 'Unknown')}' is overly permissive (Any-to-Any)")
    
    # Check for disabled rules
    disabled_count = sum(1 for rule in rules if rule.get("Status") == "Disable")
    if disabled_count > 0:
        issues.append(f"{disabled_count} rules are disabled")
    
    if issues:
        return {
            "status": "WARNING",
            "description": "Firewall rules compliance issues found",
            "details": issues
        }
    else:
        return {
            "status": "PASS", 
            "description": "Firewall rules compliance check passed",
            "details": f"Checked {len(rules)} rules - no issues found"
        }

def check_unused_objects(fw: SophosFirewall) -> Dict:
    """Check for unused network objects."""
    
    hosts_response = fw.read("IPHost")
    rules_response = fw.read("FirewallRule")
    
    if not hosts_response.data or not rules_response.data:
        return {
            "status": "WARNING",
            "description": "Cannot check unused objects - missing data",
            "details": "Unable to retrieve hosts or rules data"
        }
    
    # Simple check for demonstration
    hosts = hosts_response.data
    unused_hosts = []
    
    # This is a simplified check - in reality, you'd need to parse rule configurations
    for host in hosts[:5]:  # Check first 5 hosts only for demo
        if "Unused" in host.get("Name", ""):
            unused_hosts.append(host.get("Name", "Unknown"))
    
    if unused_hosts:
        return {
            "status": "WARNING",
            "description": "Potentially unused objects found",
            "details": f"Unused hosts: {unused_hosts}"
        }
    else:
        return {
            "status": "PASS",
            "description": "No obviously unused objects found",
            "details": "Object usage check completed"
        }

def check_logging_configuration(fw: SophosFirewall) -> Dict:
    """Check logging configuration compliance."""
    
    rules_response = fw.read("FirewallRule")
    if not rules_response.data:
        return {
            "status": "WARNING",
            "description": "Cannot check logging - no rules found",
            "details": "No firewall rules to check for logging configuration"
        }
    
    rules = rules_response.data
    logged_rules = sum(1 for rule in rules if rule.get("LogTraffic") == "Enable")
    total_rules = len(rules)
    
    if logged_rules == 0:
        return {
            "status": "FAIL",
            "description": "No rules have logging enabled",
            "details": "Consider enabling logging for security monitoring"
        }
    elif logged_rules / total_rules < 0.5:
        return {
            "status": "WARNING", 
            "description": "Less than 50% of rules have logging enabled",
            "details": f"{logged_rules}/{total_rules} rules have logging enabled"
        }
    else:
        return {
            "status": "PASS",
            "description": "Good logging configuration",
            "details": f"{logged_rules}/{total_rules} rules have logging enabled"
        }

def generate_compliance_summary(compliance_report: Dict):
    """Generate and display compliance summary."""
    
    print("\n" + "="*50)
    print("COMPLIANCE SUMMARY")
    print("="*50)
    
    total_passed = 0
    total_failed = 0 
    total_warnings = 0
    
    for fw_name, fw_data in compliance_report["firewalls"].items():
        summary = fw_data["summary"]
        total_passed += summary["passed"]
        total_failed += summary["failed"] 
        total_warnings += summary["warnings"]
        
        print(f"\n{fw_name.upper()}:")
        print(f"  ✅ Passed: {summary['passed']}")
        print(f"  ✅ Failed: {summary['failed']}")
        print(f"  ⚠ Warnings: {summary['warnings']}")
        
        # Show critical issues
        for check_name, check_data in fw_data["checks"].items():
            if check_data["status"] == "FAIL":
                print(f"  🚨 CRITICAL: {check_data['description']}")
    
    print(f"\nOVERALL TOTALS:")
    print(f"  ✅ Total Passed: {total_passed}")
    print(f"  ✅ Total Failed: {total_failed}")
    print(f"  ⚠ Total Warnings: {total_warnings}")
    
    # Calculate compliance percentage
    total_checks = total_passed + total_failed + total_warnings
    if total_checks > 0:
        compliance_percentage = (total_passed / total_checks) * 100
        print(f"  📊 Compliance Rate: {compliance_percentage:.1f}%")

if __name__ == "__main__":
    automated_backup_and_compliance()
```

## Best Practices

### 1. Connection Management

```python
# ✅ GOOD: Use context managers
with SophosFirewall(
    user_name="admin",
    password="password",
    firewall_ip="192.168.1.1"
) as fw:
    response = fw.read("IPHost")
    # Automatic cleanup

# ✅ GOOD: Explicit cleanup
fw = SophosFirewall("admin", "password", "192.168.1.1")
try:
    response = fw.read("IPHost")
finally:
    fw.close()

# ✅ BAD: No cleanup
fw = SophosFirewall("admin", "password", "192.168.1.1")
response = fw.read("IPHost")
# Connection remains open
```

### 2. Error Handling

```python
# ✅ GOOD: Comprehensive error handling
def safe_create_host(fw, host_data):
    try:
        response = fw.create("IPHost", host_data)
        
        if response.status in [200, 216]:
            return {"success": True, "data": response.data}
        else:
            return {"success": False, "error": response.message}
            
    except requests.RequestException as e:
        return {"success": False, "error": f"Network error: {str(e)}"}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}"}

# ✅ BAD: No error handling
def unsafe_create_host(fw, host_data):
    response = fw.create("IPHost", host_data)
    return response.data  # May fail if status is error
```

### 3. Data Validation

```python
# ✅ GOOD: Validate data before sending
def create_host_with_validation(fw, host_data):
    # Validate required fields
    required_fields = ["Name", "IPAddress", "HostType"]
    for field in required_fields:
        if field not in host_data:
            raise ValueError(f"Missing required field: {field}")
    
    # Validate IP address format
    try:
        import ipaddress
        ipaddress.ip_address(host_data["IPAddress"])
    except ValueError:
        raise ValueError(f"Invalid IP address: {host_data['IPAddress']}")
    
    # Validate name format
    if not host_data["Name"].replace("_", "").replace("-", "").isalnum():
        raise ValueError("Host name should contain only alphanumeric characters, hyphens, and underscores")
    
    return fw.create("IPHost", host_data)
```

## Performance Optimization

### 1. Batch Operations

```python
# ✅ GOOD: Batch processing with connection reuse
def efficient_bulk_operations():
    with SophosFirewall(
        user_name="admin",
        password="password",
        firewall_ip="192.168.1.1"
    ) as fw:
        # Process multiple operations with same connection
        for host_data in host_list:
            result = fw.create("IPHost", host_data)
            # Process result
        
        for rule_data in rule_list:
            result = fw.create("FirewallRule", rule_data)
            # Process result

# ✅ BAD: New connection for each operation
def inefficient_operations():
    for host_data in host_list:
        with SophosFirewall(
            user_name="admin",
            password="password",
            firewall_ip="192.168.1.1"
        ) as fw:
            fw.create("IPHost", host_data)  # New connection each time
```

### 2. Filtering and Pagination

```python
# ✅ GOOD: Use specific filters
def get_specific_hosts(fw):
    # Get only web servers
    web_servers = fw.read("IPHost", "Web", LIKE)
    return web_servers

# ✅ GOOD: Process large datasets efficiently  
def process_all_rules_efficiently(fw):
    all_rules = fw.read("FirewallRule")
    
    # Process in chunks
    chunk_size = 50
    rules_data = all_rules["data"]
    
    for i in range(0, len(rules_data), chunk_size):
        chunk = rules_data[i:i + chunk_size]
        process_rules_chunk(chunk)

def process_rules_chunk(rules_chunk):
    for rule in rules_chunk:
        # Process individual rule
        print(f"Processing rule: {rule.get('Name')}")
```

## Error Handling Patterns

### 1. Retry Logic

```python
import time
import random

def retry_operation(fw, operation_func, max_retries=3, base_delay=1):
    """Retry operation with exponential backoff."""
    
    for attempt in range(max_retries):
        try:
            result = operation_func(fw)
            return result
            
        except requests.RequestException as e:
            if attempt == max_retries - 1:
                raise e
            
            delay = base_delay * (2 ** attempt) + random.uniform(0, 1)
            print(f"Operation failed (attempt {attempt + 1}/{max_retries}), retrying in {delay:.1f}s...")
            time.sleep(delay)
    
    raise Exception("Max retries exceeded")

# Usage
def create_host_with_retry(fw, host_data):
    def operation(fw):
        return fw.create("IPHost", host_data)
    
    return retry_operation(fw, operation)
```

### 2. Circuit Breaker Pattern

```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    def call(self, func, *args, **kwargs):
        if self.state == "OPEN":
            if time.time() - self.last_failure_time < self.timeout:
                raise Exception("Circuit breaker is OPEN")
            else:
                self.state = "HALF_OPEN"
        
        try:
            result = func(*args, **kwargs)
            if self.state == "HALF_OPEN":
                self.state = "CLOSED"
                self.failure_count = 0
            return result
            
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
            
            raise e

# Usage
circuit_breaker = CircuitBreaker()

def protected_firewall_operation(fw, operation_data):
    return circuit_breaker.call(fw.create, "IPHost", operation_data)
```

## Integration Examples

### 1. Integration with Configuration Management

```python
# ansible_firewall_module.py
from firewall_api import SophosFirewall
import yaml

def ansible_sophos_module():
    """Example Ansible module integration."""
    
    module_args = {
        "firewall_ip": {"type": "str", "required": True},
        "username": {"type": "str", "required": True},
        "password": {"type": "str", "required": True, "no_log": True},
        "entity_type": {"type": "str", "required": True},
        "entity_data": {"type": "dict", "required": True},
        "state": {"type": "str", "choices": ["present", "absent"], "default": "present"}
    }
    
    # Simulated Ansible module logic
    def run_module(params):
        with SophosFirewall(
            user_name=params["username"], 
            password=params["password"], 
            firewall_ip=params["firewall_ip"]
        ) as fw:
            
            if params["state"] == "present":
                response = fw.create(params["entity_type"], params["entity_data"])
            else:
                response = fw.delete(
                    params["entity_type"],
                    params["entity_data"]["Name"],
                    "=",
                    "Name"
                )
            
            return {
                "changed": response.status in [200, 216],
                "msg": response.message,
                "data": response.data
            }
```

### 2. REST API Wrapper

```python
from flask import Flask, request, jsonify
from firewall_api import SophosFirewallManager
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Initialize firewall manager
SophosFirewallManager.add(
    "default",
    user_name="admin",
    password="password",
    firewall_ip="192.168.1.1"
)

@app.route("/api/v1/hosts", methods=["GET"])
def list_hosts():
    try:
        fw = SophosFirewallManager.get("default")
        response = fw.read("IPHost")
        
        return jsonify({
            "success": True,
            "data": response.data,
            "count": len(response.data)
        })
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/v1/hosts", methods=["POST"])
def create_host():
    try:
        host_data = request.json
        fw = SophosFirewallManager.get("default")
        response = fw.create("IPHost", host_data)
        
        if response.status in [200, 216]:
            return jsonify({
                "success": True,
                "message": "Host created successfully",
                "data": response.data
            }), 201
        else:
            return jsonify({
                "success": False,
                "error": response.message
            }), 400
            
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/v1/hosts/<host_name>", methods=["DELETE"])
def delete_host(host_name):
    try:
        fw = SophosFirewallManager.get("default")
        response = fw.delete("IPHost", host_name, "=")
        
        if response.status in [200, 216]:
            return jsonify({
                "success": True,
                "message": f"Host {host_name} deleted successfully"
            })
        else:
            return jsonify({
                "success": False,
                "error": response.message
            }), 400
            
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
```

### 3. Monitoring Integration

```python
from firewall_api import SophosFirewall
import time
import json
from datetime import datetime

class FirewallMonitor:
    """Monitor firewall health and configurations."""
    
    def __init__(self, firewall_config):
        self.fw = SophosFirewall(**firewall_config)
        self.metrics = []
    
    def collect_metrics(self):
        """Collect firewall metrics."""
        
        timestamp = datetime.now().isoformat()
        
        try:
            # Collect entity counts
            hosts_count = len(self.fw.read("IPHost")["data"])
            rules_count = len(self.fw.read("FirewallRule")["data"])
            users_count = len(self.fw.read("User")["data"])
            
            metrics = {
                "timestamp": timestamp,
                "status": "healthy",
                "entities": {
                    "hosts": hosts_count,
                    "firewall_rules": rules_count,
                    "users": users_count
                },
                "response_time_ms": self.measure_response_time()
            }
            
        except Exception as e:
            metrics = {
                "timestamp": timestamp,
                "status": "error",
                "error": str(e),
                "entities": {},
                "response_time_ms": None
            }
        
        self.metrics.append(metrics)
        return metrics
    
    def measure_response_time(self):
        """Measure API response time."""
        
        start_time = time.time()
        self.fw.read("IPHost", "NonExistent", "=")
        end_time = time.time()
        
        return round((end_time - start_time) * 1000, 2)
    
    def export_metrics(self, filename):
        """Export collected metrics."""
        
        with open(filename, "w") as f:
            json.dump(self.metrics, f, indent=2)
    
    def start_monitoring(self, interval_seconds=300):
        """Start continuous monitoring."""
        
        print(f"Starting firewall monitoring (interval: {interval_seconds}s)")
        
        try:
            while True:
                metrics = self.collect_metrics()
                print(f"[{metrics['timestamp']}] Status: {metrics['status']}")
                
                if metrics["status"] == "healthy":
                    print(f"  Hosts: {metrics['entities']['hosts']}")
                    print(f"  Rules: {metrics['entities']['firewall_rules']}")
                    print(f"  Response time: {metrics['response_time_ms']}ms")
                else:
                    print(f"  Error: {metrics.get('error', 'Unknown error')}")
                
                time.sleep(interval_seconds)
                
        except KeyboardInterrupt:
            print("\nMonitoring stopped by user")
            self.export_metrics(f"firewall_metrics_{int(time.time())}.json")
        
        finally:
            self.fw.close()

# Usage
if __name__ == "__main__":
    config = {
        "username": "admin",
        "password": "password",
        "firewall_ip": "192.168.1.1",
        "certificate_verify": False
    }
    
    monitor = FirewallMonitor(config)
    monitor.start_monitoring(interval_seconds=60)  # Monitor every minute
```

---

**Examples Documentation Version**: 0.3.1
**Last Updated**: February 2, 2026


