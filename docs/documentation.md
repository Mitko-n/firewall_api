# firewall_api - Complete Documentation

**Version:** 0.3.1  
**Author:** Dimitar Nikolov (mitko.nikolov@integrity360.com)  
**License:** MIT  
**Python Requirements:** 3.11+

## Table of Contents

- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start Guide](#quick-start-guide)
- [Core Components](#core-components)
- [API Reference](#api-reference)
- [Examples](#examples)
- [Development](#development)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

### Project Structure

```
firewall_api/
├── firewall_api/               # Core library modules
│   ├── __init__.py             # Package initialization and exports
│   ├── client.py               # Main SophosFirewall class
│   ├── manager.py              # Multi-firewall management
│   └── logging.py              # Logging configuration
│
├── examples/                   # Usage examples
│   ├── scripts/                # Python example scripts
│   │   ├── basic_connection.py
│   │   ├── batch_operations.py
│   │   ├── firewall_rules.py
│   │   ├── host_management.py
│   │   └── multi_firewall.py
│   └── notebooks/              # Jupyter notebooks
│       ├── 00_read_entity.ipynb
│       ├── 01_basic_crud_operations.ipynb
│       ├── 02_advanced_entity_management.ipynb
│       └── ...
│
├── docs/                       # Documentation sources
├── pyproject.toml              # Project configuration and dependencies
├── README.md                   # Top-level README
└── LICENSE                     # License file
```

### Core Design Patterns

#### 1. Class-Based API Design
- Main `SophosFirewall` class handles individual firewall connections
- `SophosFirewallManager` class provides multi-firewall orchestration
- Consistent method signatures across all operations

#### 2. Context Manager Support
```python
with SophosFirewall(user_name="admin", password="pass", firewall_ip="192.168.1.1") as fw:
    response = fw.read("IPHost")
    # Automatic cleanup on exit
```

#### 3. Standardized Response Format
All operations return an `FirewallApiResponse` dataclass:
```python
from firewall_api import FirewallApiResponse

# FirewallApiResponse has these attributes:
# - status: int (HTTP status code like 200, 216, 404, 500)
# - message: str (description of the result)
# - data: List[Any] (list of entity data)

# Access response attributes (not dictionary keys):
response.status   # int
response.message  # str
response.data     # List[Any]
```

## Installation

### Requirements

- Python 3.11 or higher
- Internet connection for API calls
- Access to firewall XML API (port 4444 by default)

### Basic Installation

```bash
# Clone the repository
git clone <repository-url>
cd <repository-dir>

# Install in editable mode with all dependencies
pip install -e ".[dev,docs,jupyter]"
```

### Development Installation

```bash
# Install development dependencies
pip install -e ".[dev]"

# Install Jupyter support for notebooks
pip install jupyter pandas matplotlib
```

### Using pip (when published)

```bash
pip install firewall_api
```

## Quick Start Guide

### Basic Connection and Operations

```python
from firewall_api import SophosFirewall, EQ, LIKE, NOT

# Create firewall connection
fw = SophosFirewall(
    user_name="admin",
    password="your_password",
    firewall_ip="192.168.1.1",
    port=4444,
    certificate_verify=False,
    timeout=30
)

# Read all IP hosts
response = fw.read("IPHost")
print(f"Found {len(response.data)} hosts")

# Create a new IP host
host_data = {
    "Name": "TestHost",
    "IPAddress": "10.0.0.100",
    "HostType": "IP"
}
response = fw.create("IPHost", host_data)

# Update an existing host
update_data = {
    "Name": "TestHost",
    "IPAddress": "10.0.0.101"
}
response = fw.update("IPHost", update_data)

# Delete a host
response = fw.delete("IPHost", "TestHost", EQ)

# Close connection
fw.close()
```

### Using Context Manager (Recommended)

```python
from firewall_api import SophosFirewall

with SophosFirewall(user_name="admin", password="password", firewall_ip="192.168.1.1", certificate_verify=False) as fw:
    # Read firewall rules with filter
    rules = fw.read("FirewallRule", "WEB", LIKE)
    
    for rule in rules.data:
        print(f"Rule: {rule.get('Name', 'Unknown')}")
```

### Multi-Firewall Management

```python
from firewall_api import SophosFirewallManager

# Add multiple firewalls
SophosFirewallManager.add("fw1", user_name="admin", password="pass1", firewall_ip="10.0.0.1")
SophosFirewallManager.add("fw2", user_name="admin", password="pass2", firewall_ip="10.0.0.2")

# Get and use specific firewall
fw1 = SophosFirewallManager.get("fw1")
hosts = fw1.read("IPHost")

# List all registered firewalls
firewall_names = SophosFirewallManager.list()
print(f"Registered firewalls: {firewall_names}")
```

## Core Components

### 1. SophosFirewall Class

The main class for interacting with individual firewall devices.

#### Class Signature

```python
class SophosFirewall:
    def __init__(
        self,
        user_name: Optional[str] = None,
        password: Optional[str] = None,
        firewall_ip: Optional[str] = None,
        port: Optional[int] = None,
        certificate_verify: Optional[bool] = None,
        timeout: Optional[float] = None,
        config_path: Optional[Union[str, Path]] = None,
        config_section: Optional[str] = None,
        raise_on_error: bool = False,
    ) -> None:
        """Initialize SophosFirewall with credentials and connection settings."""
```

#### Constructor Parameters

| Parameter            | Type                      | Default  | Description                                    |
| -------------------- | ------------------------- | -------- | ---------------------------------------------- |
| `user_name`          | str                       | None     | Firewall admin username (or from config)       |
| `password`           | str                       | None     | Firewall admin password (or from config)       |
| `firewall_ip`        | str                       | None     | Firewall IP address or hostname (or config)    |
| `port`               | int                       | 4444     | API port number                                |
| `certificate_verify` | bool                      | True     | SSL certificate verification                   |
| `timeout`            | float                     | 30.0     | Request timeout in seconds                     |
| `config_path`        | str / Path                | None     | Path to INI config file with credentials       |
| `config_section`     | str                       | None     | Config section name (auto-detected if None)    |
| `raise_on_error`     | bool                      | False    | Raise exceptions on API errors (vs return)     |

#### Key Methods

##### Basic CRUD Operations

```python
def create(self, entity_type: str, entity_data: Dict[str, Any]) -> FirewallApiResponse:
    """Create new entity and return FirewallApiResponse."""

def read(
    self, 
    entity_type: str, 
    entity_name: Optional[str] = None, 
    filter_criteria: str = LIKE
) -> FirewallApiResponse:
    """Read entities with optional filtering and return FirewallApiResponse."""

def update(self, entity_type: str, entity_data: Dict[str, Any]) -> FirewallApiResponse:
    """Merge-update existing entity: overwrites present keys, adds new keys, preserves untouched keys.
    Requires entity to exist (raises NotFoundError if absent)."""

def replace(self, entity_type: str, entity_data: Dict[str, Any]) -> FirewallApiResponse:
    """Full replacement: sends only your data, drops everything else.
    Works whether entity exists or not (upsert)."""

def delete(
    self, 
    entity_type: str, 
    entity_name: str, 
    filter_criteria: str = EQ
) -> FirewallApiResponse:
    """Delete entity by name and return FirewallApiResponse."""
```

##### Advanced Settings Operations

```python
def create_settings(self, entity_type: str, new_entity_data: Dict[str, Any]) -> FirewallApiResponse:
    """Add-only operations for settings."""

def update_settings(self, entity_type: str, new_entity_data: Dict[str, Any]) -> FirewallApiResponse:
    """Change-only operations for settings."""

def delete_settings(self, entity_type: str, new_entity_data: Dict[str, Any]) -> FirewallApiResponse:
    """Remove-only operations for settings."""
```

##### Connection Management

```python
def close(self) -> None:
    """Close the firewall connection."""

def __enter__(self) -> "SophosFirewall":
    """Context manager entry."""

def __exit__(self, exc_type, exc_val, exc_tb) -> None:
    """Context manager exit with automatic cleanup."""
```

### 2. SophosFirewallManager Class

Centralized manager for multiple firewall connections.

#### Class Signature

```python
class SophosFirewallManager:
    _firewalls: Dict[str, SophosFirewall] = {}
    
    @classmethod
    def add(
        cls,
        name: str,
        user_name: Optional[str] = None,
        password: Optional[str] = None,
        firewall_ip: Optional[str] = None,
        port: Optional[int] = None,
        certificate_verify: Optional[bool] = None,
        timeout: Optional[float] = None,
        config_path: Optional[Union[str, Path]] = None,
        config_section: Optional[str] = None,
        raise_on_error: bool = False,
    ) -> SophosFirewall:
        """Add a new firewall instance to the manager."""
    
    @classmethod
    def get(cls, name: Optional[str]) -> SophosFirewall:
        """Get firewall by name."""
    
    @classmethod
    def remove(cls, name: str) -> None:
        """Remove firewall instance by name."""
    
    @classmethod
    def clear(cls) -> None:
        """Remove all registered firewalls."""
    
    @classmethod
    def list(cls) -> List[str]:
        """List all registered firewall names."""
```

#### Class Methods Reference

| Method         | Returns      | Description                           |
| -------------- | ------------ | ------------------------------------- |
| `add(...)`     | SophosFirewall | Add firewall instance                |
| `get(name)`    | SophosFirewall | Get firewall by name                 |
| `remove(name)` | None         | Remove firewall instance             |
| `clear()`      | None         | Remove all registered firewalls      |
| `list()`       | List[str]    | List all registered firewall names   |

### 3. Data Utils Module

Utility functions for data manipulation and formatting.

#### Key Functions

- `print_data(data, format, numbering, total, keys, missing)` - Pretty print data
- `read_csv_to_list_of_dict(file_path, delimiter)` - CSV to dictionary conversion
- `write_list_of_dict_to_csv(data, file_path, fieldnames)` - Dictionary to CSV export
- `read_xml(file_path)` - XML file reading
- `write_xml(data, file_path, root_element)` - XML file writing

## API Reference

### Filter Criteria Constants

The library provides three filter criteria constants:

```python
from firewall_api import EQ, LIKE, NOT

# EQ = "="          # Exact match
# NOT = "!="        # Not equal
# LIKE = "like"     # Pattern matching
```

### Response Status Codes

Common status codes returned by the API:

| Code | Description                      |
| ---- | -------------------------------- |
| 200  | Success                          |
| 216  | Operation completed successfully |
| 400  | Bad request / Invalid parameters |
| 401  | Authentication failed            |
| 404  | Resource not found               |
| 500  | Internal server error            |

### Supported Entity Types

The library supports 200+ entity types including:

#### Network Objects
- `IPHost` - IP address hosts
- `IPHostGroup` - Groups of IP hosts
- `FQDNHost` - Fully qualified domain name hosts
- `NetworkHost` - Network definitions
- `MACHost` - MAC address hosts

#### Security Policies
- `FirewallRule` - Firewall rules
- `NATRule` - NAT rules
- `WebFilterPolicy` - Web filtering policies
- `ApplicationFilterPolicy` - Application filtering policies

#### System Configuration
- `User` - User accounts
- `UserGroup` - User groups
- `Zone` - Network zones
- `Interface` - Network interfaces

#### VPN Configuration
- `IPSecConnection` - IPSec VPN connections
- `SSLVPNPolicy` - SSL VPN policies
- `Certificate` - SSL certificates

### Error Handling

The library includes comprehensive error handling. By default, API errors (e.g., 400/404/500) do **not** raise exceptions; instead, methods return an `FirewallApiResponse` object. You can opt-in to exception-based error handling by setting `raise_on_error=True` when constructing the client.

#### Exception Hierarchy

```text
SophosFirewallError               # Base exception
├── AuthenticationError           # Authentication failures
├── APIError                      # Generic API failures
│   ├── NotFoundError             # Requested entity/resource missing
│   └── ParseError                # Response parsing failures
├── ValidationError               # Input validation failures
├── FirewallConnectionError       # Connection or transport failures
└── ConfigurationError            # Invalid configuration
```

#### Common Error Scenarios


1. **Connection Errors**
   ```python
    from firewall_api import SophosFirewall
   try:
       fw = SophosFirewall("admin", "wrong_pass", "192.168.1.1")
       response = fw.read("IPHost")
   except Exception as e:
       print(f"Connection failed: {e}")
   ```

2. **Validation Errors**
   ```python
    from firewall_api import SophosFirewall
   try:
       fw = SophosFirewall("", "password", "192.168.1.1")  # Empty username
   except ValueError as e:
       print(f"Validation error: {e}")
   ```

3. **API Errors (Default: No Exception)**
   ```python
    from firewall_api import SophosFirewall
   fw = SophosFirewall("admin", "password", "192.168.1.1")
   result = fw.create("IPHost", {"Name": "Test"})
   if result.status not in (200, 216):
       print(f"API Error: {result.message}")
   else:
       print("Success!", result.data)
   ```

4. **API Errors (With Exception Handling)**
   ```python
    from firewall_api import SophosFirewall
   fw = SophosFirewall("admin", "password", "192.168.1.1", raise_on_error=True)
   try:
       result = fw.create("IPHost", {"Name": "Test"})
       print("Success!", result.data)
   except Exception as e:
       print(f"API Exception: {e}")
   ```

## Examples

### Example 1: Host Management

```python
from firewall_api import SophosFirewall, EQ

def manage_hosts():
    with SophosFirewall(user_name="admin", password="password", firewall_ip="192.168.1.1", certificate_verify=False) as fw:
        # Create multiple hosts
        hosts_to_create = [
            {"Name": "Server1", "IPAddress": "10.0.1.10", "HostType": "IP"},
            {"Name": "Server2", "IPAddress": "10.0.1.11", "HostType": "IP"},
            {"Name": "Workstation1", "IPAddress": "10.0.2.10", "HostType": "IP"}
        ]
        
        for host in hosts_to_create:
            # Option 1: Status check (default)
            result = fw.create("IPHost", host)
            if result.status in (200, 216):
                print(f"Created host: {host['Name']}")
            else:
                print(f"Failed to create {host['Name']}: {result.message}")

        # Option 2: Exception-based (if raise_on_error=True)
        # fw = SophosFirewall(..., raise_on_error=True)
        # try:
        #     result = fw.create("IPHost", host)
        #     print(f"Created host: {host['Name']}")
        # except Exception as e:
        #     print(f"Failed to create {host['Name']}: {e}")

        # List all hosts
        all_hosts = fw.read("IPHost")
        print(f"Total hosts: {len(all_hosts.data)}")

        # Update a specific host
        update_data = {"Name": "Server1", "IPAddress": "10.0.1.20"}
        result = fw.update("IPHost", update_data)

        # Delete a host
        result = fw.delete("IPHost", "Workstation1", EQ)

if __name__ == "__main__":
    manage_hosts()
```

### Example 2: Firewall Rule Management

```python
from firewall_api import SophosFirewall, LIKE

def manage_firewall_rules():
    with SophosFirewall(user_name="admin", password="password", firewall_ip="192.168.1.1", certificate_verify=False) as fw:
        # Create a firewall rule
        rule_data = {
            "Name": "Allow_Web_Traffic",
            "Description": "Allow HTTP and HTTPS traffic",
            "Status": "Enable",
            "IPFamily": "IPv4",
            "Position": "After",
            "PolicyType": "Network",
            "DefaultAction": "Accept",
            "SourceZones": {"Zone": "LAN"},
            "DestinationZones": {"Zone": "WAN"},
            "SourceNetworks": {"Network": "Any"},
            "DestinationNetworks": {"Network": "Any"},
            "Services": {"Service": ["HTTP", "HTTPS"]}
        }
        
        response = fw.create("FirewallRule", rule_data)
        if response.status == 200:
            print("Firewall rule created successfully")
        
        # Find all web-related rules
        web_rules = fw.read("FirewallRule", "Web", LIKE)
        print(f"Found {len(web_rules.data)} web-related rules")
        
        # List rule details
        for rule in web_rules.data:
            print(f"Rule: {rule.get('Name', 'Unknown')} - Status: {rule.get('Status', 'Unknown')}")

if __name__ == "__main__":
    manage_firewall_rules()
```

### Example 3: Batch Operations

```python
from firewall_api import SophosFirewallManager
import json

def batch_operations():
    # Register multiple firewalls
    firewalls_config = [
        {"name": "fw_main", "ip": "192.168.1.1", "user": "admin", "pass": "pass1"},
        {"name": "fw_backup", "ip": "192.168.1.2", "user": "admin", "pass": "pass2"},
        {"name": "fw_remote", "ip": "10.0.0.1", "user": "admin", "pass": "pass3"}
    ]
    
    # Add all firewalls
    for config in firewalls_config:
        SophosFirewallManager.add(
            config["name"],
            user_name=config["user"],
            password=config["pass"],
            firewall_ip=config["ip"],
            certificate_verify=False
        )
    
    # Perform operations on all firewalls
    all_hosts_data = {}
    
    for fw_name in SophosFirewallManager.list():
        fw = SophosFirewallManager.get(fw_name)
        response = fw.read("IPHost")
        all_hosts_data[fw_name] = response.data
        print(f"{fw_name}: {len(response.data)} hosts")
    
    # Export data
    with open("all_firewall_hosts.json", "w") as f:
        json.dump(all_hosts_data, f, indent=2)
    
    print("Batch operation completed")

if __name__ == "__main__":
    batch_operations()
```

## Development

### Development Setup

1. **Clone and Setup Environment**
   ```bash
   git clone <repository>
    cd firewall_api
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -e ".[dev]"
   ```

2. **Run Development Checks**
   ```bash
 # Code formatting
 black firewall_api/

 # Import sorting
 isort firewall_api/

 # Linting
 flake8 firewall_api/
   
   # Type checking
   mypy firewall_api/
   ```

### Code Style Guidelines

- **Python Style**: Follow PEP 8 with line length of 100 characters
- **Docstring Style**: Google style docstrings
- **Type Hints**: Use type hints for all public methods
- **Error Handling**: Prefer explicit error handling over silent failures

### Documentation Generation

The project uses MkDocs for documentation:

```bash
# Install MkDocs
pip install mkdocs mkdocs-material

# Serve documentation locally
mkdocs serve

# Build documentation
mkdocs build
```

### Release Process

1. **Version Bump**
   - Update version in `pyproject.toml`
   - Update version in `firewall_api/__init__.py`
   - Update CHANGELOG.md

2. **Build and Release**
   ```bash
   python -m build
   twine upload dist/*
   ```

## Troubleshooting

### Common Issues

#### 1. SSL Certificate Errors

**Problem**: SSL certificate verification fails

**Solution**:
```python
# Disable certificate verification for testing
fw = SophosFirewall(user_name="admin", password="password", firewall_ip="192.168.1.1", certificate_verify=False)
```

#### 2. Connection Timeouts

**Problem**: Requests timeout before completion

**Solutions**:
```python
# Increase timeout
fw = SophosFirewall(user_name="admin", password="password", firewall_ip="192.168.1.1", timeout=60)

# Check network connectivity
# Verify firewall is accessible on specified port
```

#### 3. Authentication Failures

**Problem**: Login credentials rejected

**Solutions**:
- Verify username/password are correct
- Check if account is locked
- Ensure API access is enabled for the user
- Verify firewall IP and port

#### 4. XML Parsing Errors

**Problem**: Malformed XML responses

**Solutions**:
```python
# Add debugging to see raw responses
import logging
logging.basicConfig(level=logging.DEBUG)

# Check firewall firmware version compatibility
```

#### 5. Entity Not Found Errors

**Problem**: Operations fail with "entity not found"

**Solutions**:
```python
# Check if entity type is supported
response = fw.read("IPHost")  # Verify entity type name

# Use correct filter criteria
response = fw.read("IPHost", "exact_name", EQ)
```

### Debug Mode

Enable verbose logging for troubleshooting:

```python
import logging
from firewall_api import SophosFirewall

# Enable debug logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Your firewall operations here
```

### Performance Optimization

1. **Use Context Managers**
   ```python
   # Preferred - automatic cleanup
   with SophosFirewall(user_name="admin", password="pass", firewall_ip="192.168.1.1") as fw:
       response = fw.read("IPHost")
   ```

2. **Batch Operations**
   ```python
   # Efficient for multiple operations
   for entity_data in bulk_data:
       fw.create("IPHost", entity_data)
   ```

3. **Connection Reuse**
   ```python
   # Reuse connection for multiple operations
   fw = SophosFirewall(user_name="admin", password="pass", firewall_ip="192.168.1.1")
   try:
       for operation in operations:
           result = fw.read("IPHost", operation["filter"])
   finally:
       fw.close()
   ```

## Contributing

We welcome contributions to improve the firewall_api library!

### How to Contribute

1. **Fork the Repository**
   ```bash
   git fork <repository-url>
   git clone <your-fork-url>
    cd firewall_api
   ```

2. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make Changes**
   - Add your improvements
   - Write tests for new functionality
   - Update documentation as needed

4. **Test Your Changes**
   ```bash
   pytest
   flake8 firewall_api/
   mypy firewall_api/
   ```

5. **Submit Pull Request**
   - Create a pull request with clear description
   - Include test coverage for new features
   - Update documentation if needed

### Contribution Guidelines

- **Code Quality**: Follow existing code style and patterns
- **Testing**: All new features must include unit tests
- **Documentation**: Update relevant documentation
- **Compatibility**: Maintain backward compatibility when possible
- **Security**: Never commit credentials or sensitive information

### Areas for Contribution

- **New Entity Types**: Add support for additional Sophos entity types
- **Error Handling**: Improve error messages and handling
- **Performance**: Optimize API calls and response processing
- **Documentation**: Improve examples and tutorials
- **Testing**: Increase test coverage and add integration tests

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Support

- **Issues**: Report bugs and feature requests on GitHub Issues
- **Documentation**: Refer to this documentation and the `doc/` directory
- **Examples**: Check the `examples/notebooks/` directory (scripts are in `examples/scripts/`)
- **Community**: Join discussions in GitHub Discussions

## Acknowledgments

- Sophos for providing the XML API interface
- Contributors to the Python requests and xmltodict libraries
- The open-source community for tools and inspiration

---

**Last Updated**: February 2, 2026
**Documentation Version**: 0.3.1
