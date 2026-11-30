
# 🚀 Sophos Firewall CRUD API
![Version](https://img.shields.io/badge/version-0.3.1-blue)
![Development Status](https://img.shields.io/badge/status-under%20development-orange)
![Python Version](https://img.shields.io/badge/python-3.11+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 📋 Overview
This project provides a comprehensive Python SDK for complete CRUD (Create, Read, Update, Delete) operations on Sophos Firewall systems via their XML API. It includes:
- Core modules for API interaction (`firewall_api/`)
- Jupyter notebooks for examples and advanced scenarios (`examples/notebooks/`)
- Documentation and reference materials (`docs/`)

## ⚠️ Development Status
**This library is under active development and provided "as-is". Use at your own risk.**
- Features may change without notice
- Breaking changes may occur between versions
- Test thoroughly before production use
- Community contributions and feedback are welcome

## 📁 Directory Structure
```
firewall_api/
├── firewall_api/          # Core library modules
│   ├── __init__.py        # Package initialization and exports
│   ├── client.py          # Main SophosFirewall class
│   ├── manager.py         # Multi-firewall management
│   └── sample_files/      # Sample XML request/response files
│
├── examples/              # Usage examples
│   ├── scripts/           # Python example scripts
│   │   ├── initialization.py
│   │   ├── basic_connection.py
│   │   ├── batch_operations.py
│   │   ├── firewall_rules.py
│   │   ├── host_management.py
│   │   └── multi_firewall.py
│   └── notebooks/         # Jupyter notebooks (see `examples/notebooks/`)
│       ├── read_entity.ipynb
│       ├── basic_crud_operations.ipynb
│       ├── advanced_entity_management.ipynb
│       └── ...
│
├── docs/                  # Documentation and guides
├── config.ini.example     # Example firewall configuration template
├── pyproject.toml         # Project configuration and dependencies
├── LICENSE                # License file
└── README.md              # Project overview (this file)
```

## 📦 Installation
Install dependencies:
```bash
# Install in development mode
pip install -e .

# Or install from PyPI (when available)
pip install firewall-api
```
For Jupyter notebook support:
```bash
pip install jupyter pandas
```

## ⚙️ Configuration
Copy `config.ini.example` to `.credentials/config.ini` and fill in your firewall connection details. **Never commit credentials to version control.**

## 💡 Usage Example
See the notebooks in the `examples/notebooks/` folder for usage examples. Import and initialize the SDK as follows:
```python
from firewall_api import SophosFirewall

config = "../../.credentials/config.ini"
firewall = SophosFirewall(config_path=config, config_section="Firewall")
print(firewall.read("Login"))
```

## 🔧 CRUD Method Explanation

The SDK provides standard CRUD (Create, Read, Update, Delete) operations for managing firewall entities. Each method interacts with the firewall API and returns a structured response.

### Method Signatures

- **Create:**
	```python
	response = firewall.create(entity_type, entity_data)
	```
	- `entity_type`: The type of entity (e.g., "IPHost", "FirewallRule").
	- `entity_data`: Dictionary of entity attributes.
	- **Behavior:** Sends your payload as-is using `Set operation="add"`. Fails if entity already exists.

- **Read:**
	```python
	response = firewall.read(entity_type, entity_name=None, filter_criteria=LIKE)
	```
	- `entity_type`: The type of entity to read.
	- `entity_name`: Name of the entity to filter by (optional).
	- `filter_criteria`: Filter type (`EQ`, `LIKE`, `NOT`).
	- **Behavior:** Read-only query (`Get`). Returns matching entities in `response.data`.

- **Update:**
	```python
	response = firewall.update(entity_type, entity_data)
	```
	- `entity_type`: The type of entity.
	- `entity_data`: Dictionary with updated attributes (must include `Name`).
	- **Behavior:** Overwrites keys you provide, adds new keys, preserves keys you omit. Requires entity to exist.

- **Replace:**
	```python
	response = firewall.replace(entity_type, entity_data)
	```
	- `entity_type`: The type of entity.
	- `entity_data`: Complete entity data (must include `Name`).
	- **Behavior:** Full replacement — sends only your data, drops everything else. Works whether entity exists or not (upsert).

- **Delete:**
	```python
	response = firewall.delete(entity_type, entity_name, filter_criteria=EQ)
	```
	- `entity_type`: The type of entity.
	- `entity_name`: Name (or value) to match for deletion.
	- `filter_criteria`: Filter type (`EQ`, `LIKE`, `NOT`).
	- **Behavior:** Removes the matching entity using `Remove`. Requires entity to exist.

## 🧩 Additional CRUD Methods (Settings-Level)

These methods modify keys/values **inside an existing entity** (not full entity lifecycle):

- **create_settings:**
	```python
	response = firewall.create_settings(entity_type, new_entity_data)
	```
	- **Behavior:** Add-only. Adds missing keys/values, does not overwrite existing ones.
	- **Requires entity exists:** Yes

- **update_settings:**
	```python
	response = firewall.update_settings(entity_type, new_entity_data)
	```
	- **Behavior:** Change-only. Updates only keys that already exist, does not add new keys.
	- **Requires entity exists:** Yes

- **delete_settings:**
	```python
	response = firewall.delete_settings(entity_type, new_entity_data)
	```
	- **Behavior:** Remove-only. Removes provided keys/values where present.
	- **Requires entity exists:** Yes

All three settings methods use `read` → modify payload in memory → `Set operation="update"`.

### Response Format
All CRUD methods return an `FirewallApiResponse` dataclass with typed fields. Import and inspect like:
```python
from firewall_api import FirewallApiResponse

# FirewallApiResponse has: status:int, message:str, data:List[Any]
response: FirewallApiResponse = firewall.create(entity_type, entity_data)
print(response.status, response.message)
for item in response.data:
	print(item)
```

Note on XML parsing: responses are parsed with `xmltodict` using `attr_prefix=""`
and `cdata_key="text"`. That means XML attributes become plain keys (for example
`code` instead of `@code`, `transactionid` instead of `@transactionid`) and CDATA
content is available under the `text` key instead of `#text`. The client still
contains compatibility checks and will accept the legacy `@`/`#` prefixed keys
when present.

## 📊 CRUD Method Behavior Matrix

| Operation | Entity exists | Entity missing | Notes |
| --------- | ------------- | -------------- | ----- |
| Create    | error         | creates        | Fails if entity already exists |
| Read      | reads         | reads (empty)  | Returns list of matching entities |
| Update    | merge: overwrite + add + preserve untouched | error | Requires entity to exist |
| Replace   | delete + create | creates      | Upsert — keys you omit are dropped |
| Delete    | deletes       | error          | Removes entity by name |

## 📊 Additional CRUD (Settings) Behavior Matrix

| Operation | Entity exists | Entity missing | Notes |
| --------- | ------------- | -------------- | ----- |
| create_settings | add-only | error | Adds missing keys/values; does not overwrite |
| update_settings | change-only | error | Updates existing keys only; does not add new keys |
| delete_settings | remove-only | error | Removes specified keys/values only |

## 📚 Learning Resources
Comprehensive Jupyter notebooks are provided for learning and demonstration:
- `read_entity.ipynb`: Basic entity reading operations
- `basic_crud_operations.ipynb`: Beginner CRUD operations
- `advanced_entity_management.ipynb`: Advanced configuration
- `multi_firewall_management.ipynb`: Multi-firewall management
- `firewall_rule_configuration.ipynb`: Firewall rule setup
- `firewall_rule_advanced.ipynb`: Advanced firewall rules
- `getting_started_tutorial.ipynb`: Complete getting started guide
- `error_handling_patterns.ipynb`: Error handling patterns and response inspection
- `basic_crud_demo.ipynb`: Streamlined `FirewallApiResponse` CRUD demo
- `key_level_crud.ipynb`: Key-level CRUD testing
- `client_initialization.ipynb`: Context-managed client initialization

**Recommended learning sequence:**
1. `getting_started_tutorial.ipynb` (start here)
2. `client_initialization.ipynb`
3. `read_entity.ipynb`
4. `basic_crud_operations.ipynb`
5. `advanced_entity_management.ipynb`
6. `firewall_rule_configuration.ipynb`
7. `firewall_rule_advanced.ipynb`
8. `multi_firewall_management.ipynb`
9. `error_handling_patterns.ipynb`
10. `basic_crud_demo.ipynb`
11. `key_level_crud.ipynb`

Additional resources:
- `examples/scripts/`: Python script examples

## 🏷️ Entity Types
For available entity types see `examples/notebooks/entity_types.txt` or `examples/notebooks/firewall_entities.csv`.

## ⚠️ Disclaimer
**IMPORTANT:** This library is provided "as-is" without warranty of any kind. Users are solely responsible for:
- Validating and testing operations in their environment
- Ensuring compliance with security policies
- Backing up configurations before making changes
- Understanding the impact of API operations on their firewall systems

The author is not liable for any damages or issues arising from the use of this library.

## 🤝 Contributing
Contributions are welcome! Please submit issues or pull requests. For feature requests or questions, contact the author directly.

## 📄 License
This project is licensed under the MIT License. See LICENSE for details.
