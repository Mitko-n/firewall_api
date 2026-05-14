"""
Logging configuration for Sophos Firewall API.

Provides structured logging capabilities with configurable levels,
formatters, and handlers for debugging and monitoring API operations.
"""

import logging
import logging.handlers
import re
import sys
from pathlib import Path
from typing import Any, Dict, Optional


class SophosFirewallLogger:
    """Centralized logging configuration for the library."""

    _loggers: Dict[str, logging.Logger] = {}
    _configured = False

    @classmethod
    def get_logger(cls, name: str = "firewall_api") -> logging.Logger:
        """Get or create a logger instance."""
        if name not in cls._loggers:
            cls._loggers[name] = logging.getLogger(name)
            if not cls._configured:
                cls._setup_default_config()

        return cls._loggers[name]

    @classmethod
    def configure(
        cls,
        level: str = "INFO",
        log_file: Optional[str] = None,
        log_format: Optional[str] = None,
        enable_console: bool = True,
    ) -> None:
        """Configure logging with custom settings."""

        # Set default format if none provided
        if log_format is None:
            log_format = (
                "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - "
                "%(funcName)s - %(message)s"
            )

        # Configure root logger
        root_logger = logging.getLogger("firewall_api")
        root_logger.setLevel(getattr(logging, level.upper()))

        # Clear existing handlers
        root_logger.handlers.clear()

        formatter = logging.Formatter(log_format)

        # Console handler
        if enable_console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(formatter)
            console_handler.setLevel(getattr(logging, level.upper()))
            root_logger.addHandler(console_handler)

        # File handler
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)

            file_handler = logging.handlers.RotatingFileHandler(
                log_file, maxBytes=10 * 1024 * 1024, backupCount=5
            )
            file_handler.setFormatter(formatter)
            file_handler.setLevel(getattr(logging, level.upper()))
            root_logger.addHandler(file_handler)

        cls._configured = True

    @classmethod
    def _setup_default_config(cls) -> None:
        """Setup default logging configuration."""
        cls.configure(
            level="WARNING",  # Default to WARNING to avoid noise
            enable_console=False,  # Don't enable console by default
        )

    @classmethod
    def log_api_request(cls, method: str, url: str, data: Optional[str] = None) -> None:
        """Log API request details."""
        logger = cls.get_logger("firewall_api.client")
        logger.debug("API Request: %s %s", method, url)
        if data and logger.isEnabledFor(logging.DEBUG):
            # Mask sensitive data in logs
            masked_data = cls._mask_sensitive_data(data)
            logger.debug("Request data: %s", masked_data)

    @classmethod
    def log_api_response(cls, status_code: int, response_data: Optional[str] = None) -> None:
        """Log API response details."""
        logger = cls.get_logger("firewall_api.client")
        logger.debug("API Response: Status %s", status_code)
        if response_data and logger.isEnabledFor(logging.DEBUG):
            logger.debug("Response data: %s...", response_data[:500])  # Truncate long responses

    @classmethod
    def log_operation(cls, operation: str, entity_type: str, entity_name: Optional[str] = None) -> None:
        """Log firewall operations."""
        logger = cls.get_logger("firewall_api.operations")
        entity_info = f" '{entity_name}'" if entity_name else ""
        logger.info("%s %s%s", operation, entity_type, entity_info)

    @classmethod
    def log_error(cls, operation: str, error: Exception, context: Optional[Dict[str, Any]] = None) -> None:
        """Log errors with context."""
        logger = cls.get_logger("firewall_api.errors")
        logger.error("Error in %s: %s", operation, error)
        if context:
            logger.error("Context: %s", context)
        logger.debug("Error details:", exc_info=True)

    @classmethod
    def _mask_sensitive_data(cls, data: str) -> str:
        """Mask sensitive information in log data."""
        # Mask password in XML
        data = re.sub(r"(<Password>)[^<]+(</Password>)", r"\1***MASKED***\2", data, flags=re.IGNORECASE)

        # Mask username in XML (optional, depending on security requirements)
        data = re.sub(r"(<Username>)[^<]+(</Username>)", r"\1***MASKED***\2", data, flags=re.IGNORECASE)

        return data


# Convenience functions for easy access
def get_logger(name: str = "firewall_api") -> logging.Logger:
    """Get logger instance."""
    return SophosFirewallLogger.get_logger(name)


def configure_logging(**kwargs: Any) -> None:
    """Configure logging with custom settings."""
    SophosFirewallLogger.configure(**kwargs)


def enable_debug_logging(log_file: Optional[str] = None) -> None:
    """Enable debug logging for development."""
    configure_logging(
        level="DEBUG",
        log_file=log_file,
        enable_console=True,
        log_format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
