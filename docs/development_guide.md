# Development Guide - firewall Library

**Version**: 0.3.1  
**Author**: Dimitar Nikolov (mitko.nikolov@integrity360.com)

## Table of Contents

- [Development Environment Setup](#development-environment-setup)
- [Code Architecture](#code-architecture)
- [Contributing Guidelines](#contributing-guidelines)
- [Code Quality Standards](#code-quality-standards)
- [Release Process](#release-process)
- [Debugging and Troubleshooting](#debugging-and-troubleshooting)
- [Performance Considerations](#performance-considerations)
- [Security Guidelines](#security-guidelines)

## Development Environment Setup

### Prerequisites

- Python 3.11 or higher
- Git for version control
- Access to a firewall for testing (recommended)

### Initial Setup

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
    cd firewall_api
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   # Install development dependencies
   pip install -e ".[dev]"
   
   # Install additional tools
   pip install jupyter pandas matplotlib
   ```

4. **Verify Installation**
   ```bash
   # Check code style
   flake8 firewall_api/
   
   # Type checking
   mypy firewall_api/
   ```

### Development Tools

#### Required Tools
- **black**: Code formatting
- **isort**: Import sorting
- **flake8**: Linting
- **mypy**: Type checking

#### Optional Tools
- **mkdocs**: Documentation generation
- **bandit**: Security analysis

### IDE Configuration

#### VS Code Settings (`.vscode/settings.json`)
```json
{
    "python.defaultInterpreterPath": "./venv/bin/python",
    "python.formatting.provider": "black",
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.linting.mypyEnabled": true,
    "editor.formatOnSave": true,
    "files.exclude": {
        "**/__pycache__": true,
        "**/*.pyc": true,
        ".mypy_cache": true
    }
}
```

#### PyCharm Configuration
- Enable Black formatter in Tools ? External Tools
- Enable mypy type checking
- Set up flake8 as external linter

### Logging and Configuration Setup

#### Using the Logging Module

The library provides a centralized logging configuration. For development:

```python
from firewall_api.logging import SophosFirewallLogger

# Configure for development (DEBUG level, console output)
SophosFirewallLogger.configure(
    level="DEBUG",
    enable_console=True
)

# Get a logger for your module
logger = SophosFirewallLogger.get_logger("my_development_module")
logger.debug("Debugging firewall connection")
logger.info("Connection established")
```

#### Using Configuration Classes


## Code Architecture

### Project Structure
```
firewall_api/
├── firewall_api/           # Main package
│   ├── __init__.py         # Package exports
│   ├── client.py           # Core SophosFirewall class
│   ├── manager.py          # Multi-firewall management
│   ├── exceptions.py       # Custom exceptions
│   └── logging.py          # Logging configuration
├── examples/               # Usage examples
│   ├── scripts/            # Python example scripts
│   └── notebooks/          # Jupyter notebooks
├── docs/                   # Documentation
├── pyproject.toml          # Project configuration and dependencies
├── mkdocs.yml              # Documentation configuration
├── LICENSE                 # License file
├── README.md               # Project overview
└── .credentials/           # Credentials directory (not in version control)
```

### Core Components Architecture

#### 1. SophosFirewall Class Design

```python
class SophosFirewall:
    """Main class for interacting with individual firewall devices."""
    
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
        """Initialize with credentials and connection settings."""
        # Input validation
        # Session setup
        # SSL configuration
    
    # Public CRUD methods
    def create(self, entity_type: str, entity_data: Dict[str, Any]) -> FirewallApiResponse: ...
    def read(
        self, 
        entity_type: str, 
        entity_name: Optional[str] = None, 
        filter_criteria: str = LIKE
    ) -> FirewallApiResponse: ...
    def update(self, entity_type: str, entity_data: Dict[str, Any]) -> FirewallApiResponse: ...
    def delete(
        self, 
        entity_type: str, 
        entity_name: str, 
        filter_criteria: str = EQ
    ) -> FirewallApiResponse: ...
    
    # Advanced operations
    def create_settings(self, entity_type: str, new_entity_data: Dict[str, Any]) -> FirewallApiResponse: ...
    def update_settings(self, entity_type: str, new_entity_data: Dict[str, Any]) -> FirewallApiResponse: ...
    def delete_settings(self, entity_type: str, new_entity_data: Dict[str, Any]) -> FirewallApiResponse: ...
    
    # Context manager support
    def __enter__(self) -> 'SophosFirewall': ...
    def __exit__(self, exc_type, exc_val, exc_tb) -> None: ...
    
    # Connection management
    def close(self) -> Dict[str, Any]: ...
    
    # Private helper methods
    def _perform_action(
        self,
        xml_action: str,
        entity: str,
        raise_on_error: Optional[bool] = None
    ) -> FirewallApiResponse: ...
    def _format_xml_response(self, response: Dict[str, Any], entity: str) -> FirewallApiResponse: ...
    def _setup_certificate_verification(self, verify: bool) -> None: ...
```

#### 2. SophosFirewallManager Class Design

```python
class SophosFirewallManager:
    """Centralized manager for multiple firewall connections."""
    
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
        """Add firewall instance to registry."""
    
    @classmethod
    def get(cls, name: Optional[str]) -> SophosFirewall:
        """Retrieve firewall by name."""
    
    @classmethod
    def remove(cls, name: str) -> None:
        """Remove and close firewall instance."""
    
    @classmethod
    def clear(cls) -> None:
        """Remove all registered firewalls."""
    
    @classmethod
    def list(cls) -> List[str]:
        """Get list of registered firewall names."""
```

#### 3. Response Standardization

All public CRUD methods return a typed `FirewallApiResponse` dataclass with consistent fields:
```python
from firewall_api import FirewallApiResponse

# FirewallApiResponse dataclass: status:int, message:str, data:List[Any]
response: FirewallApiResponse = fw.create("IPHost", {"Name": "srv1", "IPAddress": "10.0.0.1"})
print(response.status)      # 200
print(response.message)     # "Operation successful"
print(response.data)        # List of created/returned items
```

#### 4. Error Handling Strategy

```python
# Input validation errors (raised when raise_on_error=True)
raise ValidationError("Description of validation error")
raise AuthenticationError("Invalid credentials")

# API communication errors  
return FirewallApiResponse(status=500, message=str(exception), data=[])

# API response errors
return FirewallApiResponse(status=response_code, message=api_message, data=[])
```

### Design Patterns Used

1. **Context Manager Pattern**: Automatic resource cleanup
2. **Factory Pattern**: SophosFirewallManager for instance creation
3. **Template Method Pattern**: Standardized CRUD operations
4. **Strategy Pattern**: Different filter criteria (EQ, NOT, LIKE)

## Contributing Guidelines

### Getting Started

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

3. **Make Your Changes**
   - Follow existing code patterns
   - Add tests for new functionality
   - Update documentation as needed

4. **Test Your Changes**
   ```bash
   # Run full test suite
   pytest
   
   # Check code style
    black firewall_api/ tests/
    isort firewall_api/ tests/
    flake8 firewall_api/ tests/
   mypy firewall_api/
   ```

5. **Submit Pull Request**
   - Clear description of changes
   - Reference any related issues
   - Include test coverage for new features

### Contribution Types

#### 1. Bug Fixes
- Reproduce the bug with a test case
- Fix the issue with minimal code changes
- Ensure all tests pass
- Update documentation if behavior changes

#### 2. New Features
- Discuss major features in GitHub Issues first
- Follow existing API patterns
- Include comprehensive tests
- Update documentation and examples
- Consider backward compatibility

#### 3. Documentation Improvements
- Fix typos and unclear explanations
- Add more examples
- Improve API documentation
- Update README and guides

#### 4. Performance Improvements
- Profile before and after changes
- Include benchmark results
- Ensure no functionality regressions
- Document performance improvements

### Code Review Process

1. **Manual Review**: At least one maintainer review required
2. **Documentation**: User-facing changes need documentation updates

## Code Quality Standards

### Python Style Guide

#### 1. PEP 8 Compliance
- Line length: 100 characters (configured in setup.cfg)
- Use 4 spaces for indentation
- Two blank lines before class definitions
- One blank line before method definitions

#### 2. Naming Conventions
```python
# Classes: PascalCase
class FirewallManager:
    pass

# Functions and variables: snake_case
def create_host():
    host_name = "example"

# Constants: UPPER_SNAKE_CASE
DEFAULT_PORT = 4444
MAX_RETRIES = 3

# Private methods: _leading_underscore
def _private_helper(self):
    pass
```

#### 3. Docstring Style (Google Format)
```python
def create(self, entity_type: str, entity_data: Dict[str, Any]) -> FirewallApiResponse:
    """Create a new entity in the firewall.

    Args:
        entity_type: Type of entity (e.g., "IPHost", "FirewallRule").
        entity_data: Dictionary containing entity attributes.

    Returns:
        `FirewallApiResponse` containing `status`, `message`, and `data`.

    Raises:
        ValueError: If `entity_data` is invalid.

    Example:
        >>> fw = SophosFirewall(user_name="admin", password="pass", firewall_ip="192.168.1.1")
        >>> host_data = {"Name": "Server1", "IPAddress": "10.0.0.1"}
        >>> response = fw.create("IPHost", host_data)
        >>> print(response.status)
        200
    """
```

### Type Hints

Use type hints for all public methods:

```python
from typing import Any, Dict, List, Optional, Union

def read(
    self,
    entity_type: str,
    entity_name: Optional[str] = None,
    filter_criteria: str = LIKE
) -> FirewallApiResponse:
    """Method with comprehensive type hints."""
```

### Code Formatting Tools

#### 1. Black Configuration (pyproject.toml)
```toml
[tool.black]
line-length = 100
target-version = ['py38']
include = '\.pyi?$'
extend-exclude = '''
/(
  # directories
  \.eggs
  | \.git
  | \.hg
  | \.mypy_cache
  | \.tox
  | \.venv
  | build
  | dist
)/
'''
```

#### 2. isort Configuration
```toml
[tool.isort]
profile = "black"
line_length = 100
multi_line_output = 3
include_trailing_comma = true
force_grid_wrap = 0
use_parentheses = true
ensure_newline_before_comments = true
```

#### 3. flake8 Configuration (setup.cfg)
```ini
[flake8]
max-line-length = 100
extend-ignore = 
    E203,  # whitespace before ':'
    W503,  # line break before binary operator
exclude = 
    .git,
    __pycache__,
    build,
    dist,
    *.egg-info,
    .venv,
    .tox
```

### Pre-commit Configuration

#### .pre-commit-config.yaml
```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files

  - repo: https://github.com/psf/black
    rev: 23.3.0
    hooks:
      - id: black

  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort

  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.3.0
    hooks:
      - id: mypy
        additional_dependencies: [types-requests]
```

## Release Process

### Version Management

We follow Semantic Versioning (SemVer):
- **MAJOR**: Incompatible API changes
- **MINOR**: Backward-compatible functionality additions  
- **PATCH**: Backward-compatible bug fixes

#### Version Locations to Update
1. `firewall_api/__init__.py` - `__version__`
2. `pyproject.toml` - `version`
3. `CHANGELOG.md` - New version entry

### Release Checklist

#### 1. Pre-release Preparation
- [ ] Update version numbers
- [ ] Update CHANGELOG.md
- [ ] Run full test suite
- [ ] Update documentation
- [ ] Check all examples work

#### 2. Testing
```bash
# Run comprehensive tests
pytest --cov=firewall_api

# Test across Python versions (if tox configured)
tox

# Test package installation
pip install -e .
python -c "import firewall_api; print(firewall_api.__version__)"
```

#### 3. Documentation Update
```bash
# Generate fresh documentation
mkdocs build

# Test documentation locally
mkdocs serve
```

#### 4. Build and Release
```bash
# Clean previous builds
rm -rf build/ dist/ *.egg-info/

# Build package
python -m build

# Check package
twine check dist/*

# Upload to TestPyPI first
# Upload to TestPyPI first
twine upload --repository testpypi dist/*

# Test installation from TestPyPI
pip install --index-url https://test.pypi.org/simple/ firewall_api

# Upload to PyPI (production)
twine upload dist/*
```

#### 5. Post-release
- [ ] Create GitHub release with changelog
- [ ] Update documentation website
- [ ] Announce release in relevant channels

### Changelog Format

#### CHANGELOG.md Structure
```markdown
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- New features

### Changed
- Changes to existing functionality

### Deprecated
- Soon-to-be removed features

### Removed  
- Removed features

### Fixed
- Bug fixes

### Security
- Security improvements

## [0.3.1] - 2026-02-07

### Added
- Renamed `ApiResult` to `FirewallApiResponse` for clarity
- Fixed import errors throughout the codebase
- Enhanced documentation

### Changed
- Updated all API references to use `FirewallApiResponse`
- Improved version consistency across all files
- Updated Python requirement to 3.11+
- Updated author email to mitko.nikolov@integrity360.com

## [0.3.0] - 2026-02-06

### Fixed
- Import organization and module-level imports
- Documentation updates

## [0.2.0] - 2026-02-05

### Added
- Version bump to 0.9

### Changed
- Updated version references

### Fixed
- Minor fixes

## [0.7.0] - 2026-02-02

### Added
- Multi-firewall management via SophosFirewallManager
- Advanced settings operations
- Comprehensive error handling

### Changed
- Improved response format standardization
- Enhanced input validation

### Fixed
- SSL certificate verification issues
- XML parsing edge cases
```

## Debugging and Troubleshooting

### Debug Configuration

#### 1. Enable Verbose Logging
```python
import logging

# Configure logging for development
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('debug.log'),
        logging.StreamHandler()
    ]
)

# Enable requests debugging
logging.getLogger("requests").setLevel(logging.DEBUG)
logging.getLogger("urllib3").setLevel(logging.DEBUG)
```

#### 2. Debug Mode for Firewall Class
```python
class Firewall:
    def __init__(self, ..., debug=False):
        self.debug = debug
        if debug:
            self._setup_debug_logging()
    
    def _setup_debug_logging(self):
        """Setup debug logging for development."""
        handler = logging.StreamHandler()
        handler.setLevel(logging.DEBUG)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        
        logger = logging.getLogger(__name__)
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
    
    def _perform_action(self, xml_action, entity):
        if self.debug:
            print(f"DEBUG: Sending XML: {xml_action}")
        
        result = super()._perform_action(xml_action, entity)
        
        if self.debug:
            print(f"DEBUG: Received response: {result}")
        
        return result
```

### Common Issues and Solutions

#### 1. SSL Certificate Issues
```python
# Problem: SSL certificate verification fails
# Solution: Disable verification for development
fw = SophosFirewall(user_name="admin", password="password", firewall_ip="192.168.1.1", certificate_verify=False)

# Or: Add certificate to trust store
# export REQUESTS_CA_BUNDLE=/path/to/certificate.pem
```

#### 2. Connection Timeouts
```python
# Problem: Requests timeout
# Solution: Increase timeout and add retry logic
def create_with_retry(fw, entity_type, entity_data, max_retries=3):
    for attempt in range(max_retries):
        try:
            return fw.create(entity_type, entity_data)
        except requests.Timeout:
            if attempt == max_retries - 1:
                raise
            print(f"Timeout, retrying... (attempt {attempt + 1})")
            time.sleep(2 ** attempt)
```

#### 3. XML Parsing Issues
```python
# Problem: Malformed XML responses
# Solution: Add XML validation
def _validate_xml_response(self, response_text):
    try:
        ET.fromstring(response_text)
        return True
    except ET.ParseError as e:
        if self.debug:
            print(f"Invalid XML: {e}")
            print(f"Response: {response_text}")
        return False
```

### Development Tools

#### 1. Interactive Debugging with IPython
```python
# Add to code for breakpoint
import IPython; IPython.embed()

# Or use debugger
import pdb; pdb.set_trace()
```

#### 2. Network Debugging with mitmproxy
```bash
# Install mitmproxy
pip install mitmproxy

# Start proxy
mitmproxy -p 8080

# Configure requests to use proxy
fw = SophosFirewall(
    user_name="admin", password="password", firewall_ip="192.168.1.1",
    proxies={"https": "http://localhost:8080"},
    certificate_verify=False
)
```

#### 3. Memory and Performance Profiling
```python
# Install profiling tools
pip install memory_profiler line_profiler

# Memory profiling
from memory_profiler import profile

@profile
def test_bulk_operations():
    # Your code here
    pass

# Performance profiling  
from line_profiler import LineProfiler

profiler = LineProfiler()
profiler.add_function(fw.create)
profiler.enable_by_count()
# Run code
profiler.print_stats()
```

## Performance Considerations

### 1. Connection Pooling

```python
class OptimizedFirewall(SophosFirewall):
    """Optimized Firewall with connection pooling."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Configure session for performance
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=1,
            pool_maxsize=1,
            max_retries=3
        )
        self.session.mount("https://", adapter)
```

### 2. Batch Operations

```python
def bulk_create_optimized(fw, entity_type, entities_data, batch_size=50):
    """Optimized bulk creation with batching."""
    
    results = []
    total = len(entities_data)
    
    for i in range(0, total, batch_size):
        batch = entities_data[i:i + batch_size]
        batch_results = []
        
        for entity_data in batch:
            result = fw.create(entity_type, entity_data)
            batch_results.append(result)
        
        results.extend(batch_results)
        print(f"Processed batch {i//batch_size + 1}/{(total + batch_size - 1)//batch_size}")
        
        # Brief pause between batches
        time.sleep(0.1)
    
    return results
```

### 3. Caching Responses

```python
from functools import lru_cache
import time

class CachedFirewall(Firewall):
    """Firewall with response caching."""
    
    def __init__(self, *args, **kwargs):
        self.cache_ttl = kwargs.pop('cache_ttl', 300)  # 5 minutes
        super().__init__(*args, **kwargs)
        self._cache = {}
    
    def read(self, entity_type, *args, **kwargs):
        cache_key = f"{entity_type}_{args}_{kwargs}"
        
        # Check cache
        if cache_key in self._cache:
            cached_data, timestamp = self._cache[cache_key]
            if time.time() - timestamp < self.cache_ttl:
                return cached_data
        
        # Fetch fresh data
        result = super().read(entity_type, *args, **kwargs)
        
        # Cache result
        self._cache[cache_key] = (result, time.time())
        
        return result
```

## Security Guidelines

### 1. Credential Management

```python
# ? GOOD: Use environment variables
import os

fw = SophosFirewall(
    user_name=os.getenv("SOPHOS_USERNAME"),
    password=os.getenv("SOPHOS_PASSWORD"),
    firewall_ip=os.getenv("SOPHOS_HOST")
)

# ? GOOD: Use configuration files (not in version control)
import configparser

config = configparser.ConfigParser()
config.read('.credentials/config.ini')

fw = SophosFirewall(
    user_name=config['firewall']['username'],
    password=config['firewall']['password'],
    firewall_ip=config['firewall']['host']
)

# ? BAD: Hardcoded credentials
fw = SophosFirewall(user_name="admin", password="hardcoded_password", firewall_ip="192.168.1.1")
```

### 2. Input Validation

```python
def validate_entity_data(entity_type: str, entity_data: Dict[str, Any]):
    """Validate entity data before sending to API."""
    
    # Validate entity type
    allowed_entities = ["IPHost", "FirewallRule", "User", ...]
    if entity_type not in allowed_entities:
        raise ValueError(f"Invalid entity type: {entity_type}")
    
    # Validate required fields
    required_fields = get_required_fields(entity_type)
    for field in required_fields:
        if field not in entity_data:
            raise ValueError(f"Missing required field: {field}")
    
    # Sanitize string inputs
    for key, value in entity_data.items():
        if isinstance(value, str):
            entity_data[key] = sanitize_string_input(value)
    
    return entity_data

def sanitize_string_input(value: str) -> str:
    """Sanitize string input to prevent injection attacks."""
    
    # Remove potential XML injection characters
    dangerous_chars = ["<", ">", "&", "\"", "'"]
    for char in dangerous_chars:
        value = value.replace(char, "")
    
    # Limit length
    return value[:255]
```

### 3. Secure Session Configuration

```python
def _setup_secure_session(self):
    """Configure session with security best practices."""
    
    # Strong TLS configuration
    self.session.verify = True  # Always verify certificates in production
    
    # Configure timeouts
    self.session.timeout = (10, 30)  # (connect, read) timeouts
    
    # Limit redirects
    self.session.max_redirects = 3
    
    # Add security headers
    self.session.headers.update({
        'User-Agent': 'SophosFirewallAPI/0.3.1',
        'Accept': 'application/xml',
        'Content-Type': 'application/x-www-form-urlencoded'
    })
```

### 4. Logging Security

```python
import logging

class SecurityAwareLogger:
    """Logger that filters sensitive information."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.sensitive_patterns = [
            r'<Password>.*?</Password>',
            r'password["\']?\s*[:=]\s*["\']?[^"\'>\s]+',
            r'Authorization:\s*[^\s]+',
        ]
    
    def log_request(self, request_data: str):
        """Log request with sensitive data filtered."""
        filtered_data = self._filter_sensitive_data(request_data)
        self.logger.debug(f"API Request: {filtered_data}")
    
    def _filter_sensitive_data(self, data: str) -> str:
        """Filter sensitive information from log data."""
        import re
        
        for pattern in self.sensitive_patterns:
            data = re.sub(pattern, '[FILTERED]', data, flags=re.IGNORECASE)
        
        return data
```

### 5. Error Handling Security

```python
def secure_error_handling(self, operation, *args, **kwargs):
    """Handle errors without exposing sensitive information."""
    
    try:
        return operation(*args, **kwargs)
    
    except requests.RequestException as e:
        # Log full error for debugging
        self.logger.debug(f"Request failed: {str(e)}")
        
        # Return sanitized error to user
        return {
            "status": "500",
            "message": "Connection error occurred",
            "data": []
        }
    
    except Exception as e:
        # Log full error for debugging
        self.logger.error(f"Unexpected error: {str(e)}")
        
        # Return generic error message
        return {
            "status": "500", 
            "message": "An unexpected error occurred",
            "data": []
        }
```

---

**Development Guide Version**: 0.3.1
**Last Updated**: February 2, 2026
