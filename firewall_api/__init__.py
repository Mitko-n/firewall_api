"""
Sophos Firewall API - Python Library for Sophos Firewall XML API Management.

A comprehensive Python library that provides CRUD operations for Sophos Firewall
management through their XML API interface. Supports 200+ entity types and
offers both single and multi-firewall management capabilities.

Author: Dimitar Nikolov (mitko.nikolov@integrity360.com)

DEVELOPMENT STATUS: This library is under active development and provided "as-is".
Use at your own risk and thoroughly test in development environments before
production use.

Features:
- Full CRUD operations (Create, Read, Update, Delete)
- Context manager support for safe resource handling
- Multi-firewall batch operations via SophosFirewallManager
- Comprehensive error handling and validation
- SSL certificate verification controls
- Filter operations (EQ, NOT, LIKE)
- 200+ supported entity types

Version: 0.3.1
Python: 3.11+
License: MIT
"""

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _importlib_version

from .client import (
    EQ,
    LIKE,
    NOT,
    FirewallApiResponse,
    SophosFirewall,
)
from .exceptions import (
    APIError,
    AuthenticationError,
    ConfigurationError,
    FirewallConnectionError,
    SophosFirewallError,
    ValidationError,
)
from .logging import configure_logging, enable_debug_logging, get_logger
from .manager import SophosFirewallManager

# Fallback constant version (used when metadata lookup isn't available)
_FALLBACK_VERSION = "0.3.1"


def _pkg_version(name: str) -> str:
    try:
        return _importlib_version(name)
    except PackageNotFoundError:
        return _FALLBACK_VERSION


__author__ = "Dimitar Nikolov"

__all__ = [
    "SophosFirewall",
    "SophosFirewallManager",
    "LIKE",
    "NOT",
    "EQ",
    "FirewallApiResponse",
    "__version__",
    "__version_info__",
    "__author__",
    "SophosFirewallError",
    "AuthenticationError",
    "APIError",
    "ValidationError",
    "FirewallConnectionError",
    "ConfigurationError",
    "get_logger",
    "configure_logging",
    "enable_debug_logging",
]


def _get_version() -> str:
    # Call the discovered version function (or fallback) and return its value.
    return _pkg_version("firewall_api")


__version__ = _get_version()
try:
    __version_info__ = tuple(map(int, __version__.split(".")))
except ValueError:
    __version_info__ = ()
