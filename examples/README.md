# 📁 Examples Directory

This directory contains usage examples and tutorials for the `firewall_api` library.

## 🏗️ Structure

- **scripts/**: Python example scripts demonstrating specific functionality
- **notebooks/**: Jupyter notebooks with interactive tutorials and advanced examples

## 🐍 Scripts (`scripts/`)

The scripts directory contains standalone Python files that demonstrate specific use cases:

- [`initialization.py`](scripts/initialization.py): Context-managed client initialization from config profile
- [`basic_connection.py`](scripts/basic_connection.py): Basic firewall connection and authentication
- [`batch_operations.py`](scripts/batch_operations.py): Batch operations for managing multiple entities
- [`firewall_rules.py`](scripts/firewall_rules.py): Firewall rule management examples
- [`host_management.py`](scripts/host_management.py): Host and network object management
- [`multi_firewall.py`](scripts/multi_firewall.py): Managing multiple firewall devices

## 📓 Notebooks (`notebooks/`)

The notebooks directory contains Jupyter notebooks with interactive tutorials:

- **Getting Started**: [`getting_started_tutorial.ipynb`](notebooks/getting_started_tutorial.ipynb), [`client_initialization.ipynb`](notebooks/client_initialization.ipynb)
- **Basic Operations**: [`read_entity.ipynb`](notebooks/read_entity.ipynb), [`basic_crud_operations.ipynb`](notebooks/basic_crud_operations.ipynb), [`basic_crud_demo.ipynb`](notebooks/basic_crud_demo.ipynb)
- **Advanced Management**: [`advanced_entity_management.ipynb`](notebooks/advanced_entity_management.ipynb), [`key_level_crud.ipynb`](notebooks/key_level_crud.ipynb)
- **Multi-Firewall**: [`multi_firewall_management.ipynb`](notebooks/multi_firewall_management.ipynb)
- **Firewall Rules**: [`firewall_rule_configuration.ipynb`](notebooks/firewall_rule_configuration.ipynb), [`firewall_rule_advanced.ipynb`](notebooks/firewall_rule_advanced.ipynb)
- **Error Handling**: [`error_handling_patterns.ipynb`](notebooks/error_handling_patterns.ipynb)

## 📋 Prerequisites

1. Install the `firewall-api` package:
   ```bash
   pip install firewall-api
   ```

2. Copy [`../config.ini.example`](../config.ini.example) to `.credentials/config.ini` and update it with your firewall connection details.

## 🔒 Security Note

**Never hardcode credentials in production scripts.** Use configuration files, environment variables, or secure credential management systems.

## ▶️ Running Examples

### Scripts
```bash
cd examples/scripts
python basic_connection.py
```

### Notebooks
Open the notebooks in JupyterLab or VS Code and run interactively.

## ⚙️ Configuration

All examples expect credentials to be configured in `../../.credentials/config.ini` relative to the example location:

```python
config = "../../.credentials/config.ini"
firewall = SophosFirewall(config_path=config, config_section="Firewall")
```

## 📖 Related Documentation

- [Main README](../README.md)
- [API Documentation](../docs/)
- [API Library](../firewall_api/)
