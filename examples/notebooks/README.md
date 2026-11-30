# 📓 Jupyter Notebooks (`notebooks/`)

This directory contains Jupyter notebooks demonstrating usage of the `firewall_api` library, including CRUD operations, advanced management, and configuration scenarios.

## 📋 Contents
- `read_entity.ipynb`: Examples for reading firewall entities
- `basic_crud_operations.ipynb`: Basic create, read, update, delete operations
- `advanced_entity_management.ipynb`: Advanced entity management scenarios
- `multi_firewall_management.ipynb`: Managing multiple firewalls in parallel
- `firewall_rule_configuration.ipynb`: Firewall rule configuration and automation
- `firewall_rule_advanced.ipynb`: Advanced firewall rule configuration and scenarios
- `getting_started_tutorial.ipynb`: Step-by-step getting started tutorial
- `error_handling_patterns.ipynb`: Error handling patterns and response inspection
- `basic_crud_demo.ipynb`: Streamlined `FirewallApiResponse` CRUD demo
- `key_level_crud.ipynb`: Key-level CRUD operations (`create_settings`, `update_settings`, `delete_settings`)
- `client_initialization.ipynb`: Context-managed client initialization
- `entity_types.txt`: List of supported entity types
- `firewall_entities.csv`: Example entity data for reference and reading
- `README.md`: This file

## 💡 Usage
Open these notebooks in JupyterLab or VS Code to explore and run the examples interactively. All notebooks initialize `SophosFirewall` from `config = "../../.credentials/config.ini"`.

## 🔗 See Also
- Main project [README](../../README.md)
- [firewall_api/](../../firewall_api/) for API library
