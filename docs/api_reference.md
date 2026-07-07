# API Reference - firewall Library

**Version**: 0.3.1  
**Author**: Dimitar Nikolov (mitko.nikolov@integrity360.com)

## Table of Contents

- [Core Classes](#core-classes)
  - [SophosFirewall](#firewall_api-class)
  - [SophosFirewallManager](#firewallapimanager-class)
- [Logging Module](#logging-module)
- [Constants and Enums](#constants-and-enums)
- [Exception Classes](#exception-classes)
- [Type Definitions](#type-definitions)

## Core Classes

### SophosFirewall Class

The primary class for interacting with individual firewall devices via XML API.

#### Constructor

```python
SophosFirewall(
    user_name: Optional[str] = None,
    password: Optional[str] = None,
    firewall_ip: Optional[str] = None,
    port: Optional[int] = None,
    certificate_verify: Optional[bool] = None,
    timeout: Optional[float] = None,
    config_path: Optional[Union[str, Path]] = None,
    config_section: Optional[str] = None,
    raise_on_error: bool = False,
) -> None
```

**Parameters:**

| Parameter            | Type                   | Default  | Description                                               |
| -------------------- | ---------------------- | -------- | --------------------------------------------------------- |
| `user_name`          | `str`                  | Optional | Administrator username for firewall access                |
| `password`           | `str`                  | Optional | Administrator password for firewall access                |
| `firewall_ip`        | `str`                  | Optional | IP address or hostname of the firewall (without protocol) |
| `port`               | `int`                  | Optional | API port number (typically 4444)                          |
| `certificate_verify` | `bool`                 | Optional | Whether to verify SSL certificates                        |
| `config_path`        | `str` or `Path`        | Optional | Path to INI config with firewall credentials              |
| `config_section`     | `str`                  | Optional | Section name inside config to use                         |
| `timeout`            | `float`                | Optional | Request timeout in seconds                                |
| `raise_on_error`     | `bool`                 | `False`  | Raise exceptions on API errors (vs return result)         |

**Raises:**
- `ValueError`: If any parameter validation fails (missing user_name/password or invalid host/port)

**Example:**
```python
fw = SophosFirewall(
    user_name="admin",
    password="secure_password",
    firewall_ip="192.168.1.1",
    port=4444,
    certificate_verify=False,
    timeout=60.0
)
```

#### Instance Attributes

| Attribute | Type               | Description                |
| --------- | ------------------ | -------------------------- |
| `url`     | `str`              | Complete API endpoint URL  |
| `session` | `requests.Session` | HTTP session for API calls |
| `closed`  | `bool`             | Connection status flag     |
| `timeout` | `float`            | Request timeout value      |

#### Basic CRUD Methods

##### create()

Create a new entity in the firewall.

```python
create(entity_type: str, entity_data: Dict[str, Any]) -> FirewallApiResponse
```

**Parameters:**
- `entity_type` (str): Type of entity (e.g., "IPHost", "FirewallRule")
- `entity_data` (dict): Dictionary containing entity attributes

**Returns:**
- `FirewallApiResponse`: Typed success result containing `status`, `message`, and `data`.

**Raises:**
- `AuthenticationError`, `ValidationError`, `NotFoundError`, `APIError`, `FirewallConnectionError` on failure.

**Example:**
```python
host_data = {
    "Name": "WebServer",
    "IPAddress": "10.0.1.100",
    "HostType": "IP"
}
response = fw.create("IPHost", host_data)
```

##### read()

Read entities from the firewall with optional filtering.

```python
read(
    entity_type: str,
    entity_name: Optional[str] = None,
    filter_criteria: str = LIKE
) -> FirewallApiResponse
```

**Parameters:**
- `entity_type` (str): Type of entity to read
- `entity_name` (str, optional): Entity name to filter by
- `filter_criteria` (str): Filter type (EQ, NOT, LIKE)

**Returns:**
- `FirewallApiResponse`: Typed success result containing `status`, `message`, and `data` (list of entities).

**Raises:**
- `AuthenticationError`, `ValidationError`, `NotFoundError`, `APIError`, `FirewallConnectionError` on failure.

**Examples:**
```python
# Read all IP hosts
all_hosts = fw.read("IPHost")

# Read specific host by name
host = fw.read("IPHost", "WebServer", EQ)

# Read hosts with names containing "Web"
web_hosts = fw.read("IPHost", "Web", LIKE)
```

##### update()

Merge-update an existing entity: overwrites keys you provide, adds new keys, preserves keys you omit.

```python
update(entity_type: str, entity_data: Dict[str, Any]) -> FirewallApiResponse
```

**Parameters:**
- `entity_type` (str): Type of entity to update
- `entity_data` (dict): Dictionary with updated attributes (must include `Name`)

**Returns:**
- `FirewallApiResponse`: Typed success result for the update operation.

**Raises:**
- `ValidationError`: If `Name` is missing from `entity_data`.
- `NotFoundError`: If the entity does not exist.
- `APIError`, `FirewallConnectionError` on failure.

**Behavior:**
- Keys you provide that already exist → **overwritten**
- Keys you provide that don't exist → **added**
- Keys you don't provide → **preserved** from existing entity

**Example:**
```python
# Only IPAddress changes; all other existing fields are preserved
response = fw.update("IPHost", {"Name": "WebServer", "IPAddress": "10.0.1.101"})
```

##### replace()

Full replacement: sends only your data, no merging. If entity exists it is deleted first; if missing it is created directly (upsert).

```python
replace(entity_type: str, entity_data: Dict[str, Any]) -> FirewallApiResponse
```

**Parameters:**
- `entity_type` (str): Type of entity to replace
- `entity_data` (dict): Complete entity data (must include `Name`)

**Returns:**
- `FirewallApiResponse`: Typed success result for the replace operation.

**Raises:**
- `ValidationError`: If `Name` is missing from `entity_data`.
- `APIError`, `FirewallConnectionError` on failure.

**Behavior:**
- Keys you provide → **written as-is**
- Keys you don't provide → **dropped** (not preserved)
- Works whether entity exists or not (upsert)

**Example:**
```python
# Full replacement — only these fields will exist after the call
response = fw.replace("IPHost", {
    "Name": "WebServer",
    "IPAddress": "10.0.1.200",
    "HostType": "IP"
})
```

##### delete()

Delete an entity from the firewall.

```python
delete(
    entity_type: str,
    entity_name: str,
    filter_criteria: str = EQ
) -> FirewallApiResponse
```

**Parameters:**
- `entity_type` (str): Type of entity to delete
- `entity_name` (str): Name of entity to delete
- `filter_criteria` (str): Filter type (EQ, NOT, LIKE)

**Returns:**
- `FirewallApiResponse`: Typed success result for the delete operation.

**Raises:**
- `NotFoundError`, `APIError`, `FirewallConnectionError` on failure.

**Example:**
```python
# Delete host by name
response = fw.delete("IPHost", "WebServer", EQ)
```

#### Advanced Settings Methods

##### create_settings()

Add-only operation for complex entities with multiple sub-components.

```python
create_settings(entity_type: str, new_entity_data: Dict[str, Any]) -> FirewallApiResponse
```

**Parameters:**
- `entity_type` (str): Type of entity to modify
- `new_entity_data` (dict): Partial payload (must include `Name`)

**Returns:**
- `FirewallApiResponse`: Typed success result for the settings create operation.

**Raises:**
- `ValidationError`: If `Name` is missing from `new_entity_data`.
- `NotFoundError`: If the entity does not exist.
- `APIError`, `FirewallConnectionError` on failure.

**Behavior:**
- Reads existing entity first
- Adds only keys/values that are currently missing
- Does not overwrite existing keys/values
- Writes result via `Set operation="update"`

**Use Case**: Adding new rules, policies, or configurations without affecting existing ones.

##### update_settings()

Change-only operation for modifying existing entity properties.

```python
update_settings(entity_type: str, new_entity_data: Dict[str, Any]) -> FirewallApiResponse
```

**Parameters:**
- `entity_type` (str): Type of entity to modify
- `new_entity_data` (dict): Partial payload (must include `Name`)

**Returns:**
- `FirewallApiResponse`: Typed success result for the settings update operation.

**Raises:**
- `ValidationError`: If `Name` is missing from `new_entity_data`.
- `NotFoundError`: If the entity does not exist.
- `APIError`, `FirewallConnectionError` on failure.

**Behavior:**
- Reads existing entity first
- Updates only keys that already exist
- Does not add brand new keys
- Writes result via `Set operation="update"`

**Use Case**: Modifying specific attributes of complex entities.

##### delete_settings()

Remove-only operation for removing specific components from entities.

```python
delete_settings(entity_type: str, new_entity_data: Dict[str, Any]) -> FirewallApiResponse
```

**Parameters:**
- `entity_type` (str): Type of entity to modify
- `new_entity_data` (dict): Partial payload (must include `Name`)

**Returns:**
- `FirewallApiResponse`: Typed success result for the settings delete operation.

**Raises:**
- `ValidationError`: If `Name` is missing from `new_entity_data`.
- `NotFoundError`: If the entity does not exist.
- `APIError`, `FirewallConnectionError` on failure.

**Behavior:**
- Reads existing entity first
- Removes only specified keys/values where present
- Leaves other keys unchanged
- Writes result via `Set operation="update"`

**Use Case**: Removing specific rules or components without deleting entire entity.

#### Connection Management Methods

##### close()

Explicitly close the firewall connection.

```python
close() -> Dict[str, Any]
```

**Example:**
```python
fw = SophosFirewall("admin", "password", "192.168.1.1")
try:
    response = fw.read("IPHost")
finally:
    result = fw.close()
    # result contains status/message/data indicating close outcome
```

##### Context Manager Support

The Firewall class supports context manager protocol for automatic resource cleanup.

```python
def __enter__(self) -> 'SophosFirewall'
def __exit__(self, exc_type, exc_val, exc_tb) -> None
```

**Example:**
```python
with SophosFirewall("admin", "password", "192.168.1.1") as fw:
    response = fw.read("IPHost")
    # Automatic cleanup when exiting context
```

#### Private Helper Methods

##### _setup_certificate_verification()

Configure SSL certificate verification settings.

```python
_setup_certificate_verification(certificate_verify: bool) -> None
```

##### _is_valid_firewall_ip()

Validate firewall IP address or hostname format.

```python
_is_valid_firewall_ip(firewall_ip: str) -> bool
```

##### _format_xml_response()

Format and standardize XML API responses.

```python
_format_xml_response(response: Dict[str, Any], entity: str) -> FirewallApiResponse
```

Behavior notes:
- XML responses are parsed via `xmltodict` with `attr_prefix=""` and
    `cdata_key="text"` so XML attributes appear as normal dict keys (for
    example `code` instead of `@code`) and element text/cdata is available as
    `text` instead of `#text`.
- For backward compatibility the client code also accepts the legacy
    `@`/`#`-prefixed keys when present.

##### _perform_action()

Send XML action to API and return formatted response.

```python
_perform_action(xml_action: str, entity: str) -> FirewallApiResponse
```

### SophosFirewallManager Class

Centralized manager for multiple firewall connections.

#### Class Methods

##### add()

Add a new firewall instance to the manager.

```python
@classmethod
add(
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
) -> SophosFirewall
```

**Parameters:**
- `name` (str): Unique identifier for the firewall instance
- `user_name` (str, optional): Administrator username
- `password` (str, optional): Administrator password
- `firewall_ip` (str, optional): Firewall IP address or hostname
- `port` (int, optional): API port number
- `certificate_verify` (bool, optional): SSL certificate verification
- `timeout` (float, optional): Request timeout in seconds
- `config_path` (str or Path, optional): Path to INI config file
- `config_section` (str, optional): Config section name
- `raise_on_error` (bool): Raise exceptions on API errors

**Returns:**
- `SophosFirewall`: The created firewall instance

**Example:**
```python
fw1 = SophosFirewallManager.add(
    "main_firewall",
    user_name="admin",
    password="password123",
    firewall_ip="192.168.1.1",
    certificate_verify=False
)
```

##### get()

Retrieve a firewall instance by name.

```python
@classmethod
get(cls, name: Optional[str]) -> SophosFirewall
```

**Parameters:**
- `name` (str): Name of the firewall instance to retrieve

**Returns:**
- `SophosFirewall`: The requested firewall instance

**Raises:**
- `ValueError`: If name is None
- `KeyError`: If firewall with given name doesn't exist

**Example:**
```python
fw = SophosFirewallManager.get("main_firewall")
hosts = fw.read("IPHost")
```

##### remove()

Remove a firewall instance from the manager.

```python
@classmethod
remove(cls, name: str) -> None
```

**Parameters:**
- `name` (str): Name of the firewall instance to remove

**Example:**
```python
SophosFirewallManager.remove("main_firewall")
```

##### clear()

Close and remove all registered firewall instances.

```python
@classmethod
clear(cls) -> None
```

**Returns:**
- `None`

**Description:**
Closes all active firewall sessions and removes all firewall instances from the registry. Useful for cleanup or resetting the manager state.

**Example:**
```python
# Clean up all firewall connections
SophosFirewallManager.clear()
```

##### list()

Get list of all registered firewall names.

```python
@classmethod
list(cls) -> List[str]
```

**Returns:**
- `List[str]`: List of registered firewall names

**Example:**
```python
firewall_names = SophosFirewallManager.list()
print(f"Registered firewalls: {firewall_names}")
```

## Logging Module

The `firewall_api.logging` module provides centralized logging setup for the library.

#### SophosFirewallLogger Class

```python
class SophosFirewallLogger:
    """Centralized logging configuration for the library."""
```

##### get_logger()

Get a configured logger instance.

```python
@classmethod
get_logger(cls, name: str = "firewall_api") -> logging.Logger
```

**Parameters:**
- `name`: Logger name (default: "firewall_api")

**Returns:**
- `logging.Logger`: Configured logger instance

**Example:**
```python
from firewall_api.logging import SophosFirewallLogger

logger = SophosFirewallLogger.get_logger("my_app")
logger.info("Application started")
```

##### configure()

Configure logging with custom settings.

```python
@classmethod
configure(
    cls,
    level: str = "INFO",
    log_file: Optional[str] = None,
    log_format: Optional[str] = None,
    enable_console: bool = True
) -> None
```

**Parameters:**
- `level`: Logging level ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
- `log_file`: Optional file path for log output
- `log_format`: Custom log format string
- `enable_console`: Whether to enable console output

**Example:**
```python
from firewall_api.logging import SophosFirewallLogger

# Configure logging to file with DEBUG level
SophosFirewallLogger.configure(
    level="DEBUG",
    log_file="firewall_api.log",
    enable_console=True
)
```

You can also import convenience helpers directly from the package:

```python
from firewall_api import configure_logging, enable_debug_logging, get_logger

configure_logging(level="INFO", enable_console=True)
logger = get_logger("my_app")
logger.info("Application started")
```


## Constants and Enums

### Filter Criteria Constants

```python
EQ = "="        # Exact match filter
NOT = "!="      # Not equal filter  
LIKE = "like"   # Pattern matching filter
```

**Usage:**
```python
from firewall_api import EQ, LIKE, NOT

# Exact match
hosts = fw.read("IPHost", "WebServer", EQ)

# Pattern matching
web_hosts = fw.read("IPHost", "Web", LIKE)

# Not equal
non_web_hosts = fw.read("IPHost", "Web", NOT)
```

### Settings Mode Enum

Internal enumeration for advanced settings operations:

```python
class _SettingsMode(Enum):
    CREATE_ONLY = "create_only"    # Add new items only
    CHANGE_ONLY = "change_only"    # Modify existing items
    DELETE_ONLY = "delete_only"    # Remove items only
```

## Exception Classes

### Base Exception

#### SophosFirewallError

Base exception class for firewall API errors.

```python
class SophosFirewallError(Exception):
    """Base exception for Sophos Firewall API errors."""
```

### Specific Exception Classes

#### AuthenticationError

```python
class AuthenticationError(SophosFirewallError):
    """Raised when authentication fails."""
```

#### APIError

```python
class APIError(SophosFirewallError):
    """Raised when API request fails."""
```

#### ValidationError

```python
class ValidationError(SophosFirewallError):
    """Raised when input validation fails."""
```

#### FirewallConnectionError

```python
class FirewallConnectionError(SophosFirewallError):
    """Raised when connection to firewall fails."""
```

#### ConfigurationError

```python
class ConfigurationError(SophosFirewallError):
    """Raised when configuration is invalid."""
```

#### NotFoundError

```python
class NotFoundError(APIError):
    """Raised when a requested resource is not found on the firewall."""
```

#### ParseError

```python
class ParseError(APIError):
    """Raised when parsing an API response fails."""
```

## Type Definitions

### Common Type Aliases

```python
from typing import Any, Dict, List, Optional, Union
from pathlib import Path

# Entity data type
EntityData = Dict[str, Any]

# File path type
FilePath = Union[str, Path]

# Filter criteria type
FilterCriteria = str  # One of: EQ, NOT, LIKE
```

### Response Structure

All CRUD operations return an `FirewallApiResponse` dataclass:

```python
from dataclasses import dataclass
from typing import List, Any

@dataclass
class FirewallApiResponse:
    status: int          # HTTP status code (200, 216, 400, 404, 500, etc.)
    message: str         # Human-readable status message  
    data: List[Any]      # List of entity data dictionaries
```

**Access response as object attributes:**
```python
response = fw.read("IPHost")
print(response.status)    # int: 200, 216, etc.
print(response.message)   # str: description
print(response.data)      # List[Any]: entity data
```

**Status Codes:**
- `200` / `216`: Success
- `400`: Bad request / validation error
- `401`: Authentication failed
- `404`: Resource not found
- `500`: Server error

### Entity Data Structure

Entity dictionaries vary by type but generally follow these patterns:

#### IPHost Entity
```python
{
    "Name": str,             # Host name
    "IPAddress": str,        # IP address
    "HostType": str,         # "IP", "Network", etc.
    "Description": str       # Optional description
}
```

#### FirewallRule Entity
```python
{
    "Name": str,                    # Rule name
    "Description": str,             # Rule description
    "Status": str,                  # "Enable" or "Disable"
    "IPFamily": str,                # "IPv4" or "IPv6"
    "Position": str,                # "Top", "Bottom", "After", "Before"
    "SourceZones": Dict,            # Source zone configuration
    "DestinationZones": Dict,       # Destination zone configuration
    "SourceNetworks": Dict,         # Source network objects
    "DestinationNetworks": Dict,    # Destination network objects
    "Services": Dict                # Service objects
}
```

## Method Return Examples

### Successful Create Operation
```python
{
    "status": 200,
    "message": "Entity created successfully",
    "data": [
        {
            "Name": "WebServer",
            "IPAddress": "10.0.1.100",
            "HostType": "IP"
        }
    ]
}
```

### Successful Read Operation
```python
{
    "status": 216,
    "message": "Operation completed successfully.",
    "data": [
        {
            "Name": "Host1",
            "IPAddress": "10.0.1.1",
            "HostType": "IP"
        },
        {
            "Name": "Host2", 
            "IPAddress": "10.0.1.2",
            "HostType": "IP"
        }
    ]
}
```

### Error Response
```python
{
    "status": 400,
    "message": "Invalid entity data provided",
    "data": []
}
```

### No Records Found
```python
{
    "status": 404,
    "message": "No records found.",
    "data": [
        {
            "Status": "No. of records Zero."
        }
    ]
}
```

---

**API Reference Version**: 0.3.1
**Last Updated**: February 2, 2026
