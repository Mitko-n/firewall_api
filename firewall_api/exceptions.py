"""Custom exceptions for Sophos Firewall API."""


class SophosFirewallError(Exception):
    """Base exception for Sophos Firewall API errors."""


class AuthenticationError(SophosFirewallError):
    """Raised when authentication fails."""


class APIError(SophosFirewallError):
    """Raised when API request fails."""


class ValidationError(SophosFirewallError):
    """Raised when input validation fails."""


class FirewallConnectionError(SophosFirewallError):
    """Raised when connection to firewall fails."""


class ConfigurationError(SophosFirewallError):
    """Raised when configuration is invalid."""


class NotFoundError(APIError):
    """Raised when a requested resource is not found on the firewall."""


class ParseError(APIError):
    """Raised when parsing an API response fails."""
