# 🐍 Example Scripts (`scripts/`)

This directory contains standalone Python scripts demonstrating specific functionality of the `firewall_api` library.

## 📜 Scripts

- **[initialization.py](initialization.py)**: Minimal context-managed client initialization from config profile
- **[basic_connection.py](basic_connection.py)**: Simple connection and basic operations
- **[batch_operations.py](batch_operations.py)**: Bulk operations and batch processing
- **[firewall_rules.py](firewall_rules.py)**: Basic firewall rule operations
- **[host_management.py](host_management.py)**: Managing hosts (IP hosts, networks, FQDN hosts)
- **[multi_firewall.py](multi_firewall.py)**: Managing multiple firewalls

## ▶️ Running Scripts

Each script can be run independently from `examples/scripts/`:

```bash
cd examples/scripts
python basic_connection.py
```

## 📋 Prerequisites

1. Install the `firewall-api` package
2. Configure your firewall credentials in `../../.credentials/config.ini`

## 🔗 Related

- [Examples README](../README.md)
- [Jupyter Notebooks](../notebooks/)
- [Main Project Documentation](../../docs/)
