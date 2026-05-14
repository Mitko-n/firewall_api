# 📁 Examples Directory

This directory contains usage examples and tutorials for the firewall_api library.

## 🏗️ Structure

- **scripts/**: Python example scripts demonstrating specific functionality
- **notebooks/**: Jupyter notebooks with interactive tutorials and advanced examples

## 🐍 Scripts (`scripts/`)

The scripts directory contains standalone Python files that demonstrate specific use cases:

-- [`basic_connection.py`](examples/scripts/basic_connection.py): Basic firewall connection and authentication
-- [`batch_operations.py`](examples/scripts/batch_operations.py): Batch operations for managing multiple entities
-- [`firewall_rules.py`](examples/scripts/firewall_rules.py): Firewall rule management examples
-- [`host_management.py`](examples/scripts/host_management.py): Host and network object management
-- [`multi_firewall.py`](examples/scripts/multi_firewall.py): Managing multiple firewall devices

## 📓 Notebooks (`notebooks/`)

The notebooks directory contains Jupyter notebooks with interactive tutorials:

- **Getting Started**: [`06_getting_started_tutorial.ipynb`](notebooks/06_getting_started_tutorial.ipynb)
- **Basic Operations**: [`00_read_entity.ipynb`](notebooks/00_read_entity.ipynb), [`01_basic_crud_operations.ipynb`](notebooks/01_basic_crud_operations.ipynb)
- **Advanced Management**: [`02_advanced_entity_management.ipynb`](notebooks/02_advanced_entity_management.ipynb)
- **Multi-Firewall**: [`03_multi_firewall_management.ipynb`](notebooks/03_multi_firewall_management.ipynb)
- **Firewall Rules**: [`04_firewall_rule_configuration.ipynb`](notebooks/04_firewall_rule_configuration.ipynb), [`05_firewall_rule_advanced.ipynb`](notebooks/05_firewall_rule_advanced.ipynb)

## 📋 Prerequisites

1. Install the firewall_api package:
   ```bash
   pip install firewall_api
   ```

2. Configure your firewall connection details (see individual examples for specific setup)

## 🔒 Security Note

**Never hardcode credentials in production scripts.** Use environment variables, configuration files, or secure credential management systems.

## ▶️ Running Examples

### Scripts
```bash
cd examples/scripts
python basic_connection.py
```

### Notebooks
Open the notebooks in Jupyter Lab or VS Code and run interactively.

## ⚙️ Configuration

All examples expect credentials to be configured in `../../.credentials/config.ini` relative to the example location.

## 📖 Related Documentation

- [Main README](../README.md)
- [API Documentation](../docs/)
- [API Library](../firewall_api/)
