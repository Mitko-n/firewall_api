"""
Example usage of firewall_api.logging with colored output.

This script demonstrates how to use the logging utilities provided in firewall_api/logging.py,
including colored log output for better readability in the console.
"""

import logging
import sys

from firewall_api.logging import SophosFirewallLogger, get_logger


# --- Colored Formatter ---
class ColoredFormatter(logging.Formatter):
    COLORS = {
        'DEBUG': '\033[94m',    # Blue
        'INFO': '\033[92m',     # Green
        'WARNING': '\033[93m',  # Yellow
        'ERROR': '\033[91m',    # Red
        'CRITICAL': '\033[95m', # Magenta
    }
    RESET = '\033[0m'

    def format(self, record: logging.LogRecord) -> str:
        color = self.COLORS.get(record.levelname, self.RESET)
        message = logging.Formatter.format(self, record)
        return f"{color}{message}{self.RESET}"

# --- Configure logging with color ---
def configure_colored_logging(level: str = "DEBUG") -> None:
    logger = logging.getLogger("firewall_api")
    logger.setLevel(getattr(logging, level.upper()))
    logger.handlers.clear()
    formatter = ColoredFormatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    logger.addHandler(handler)

# --- Example usage ---
if __name__ == "__main__":
    # Use colored logging for the demo
    configure_colored_logging()

    log = get_logger()
    log.info("This is an info message.")
    log.warning("This is a warning.")
    log.error("This is an error.")
    log.debug("This is a debug message.")

    # Log API request/response
    SophosFirewallLogger.log_api_request("GET", "https://api.example.com/resource", data="<Password>secret</Password>")
    SophosFirewallLogger.log_api_response(200, "<xml>response</xml>")

    # Log operation and error
    SophosFirewallLogger.log_operation("CREATE", "FirewallRule", "AllowSSH")
    try:
        raise ValueError("Example error")
    except ValueError as e:
        SophosFirewallLogger.log_error("CREATE FirewallRule", e, context={"rule": "AllowSSH"})

    print("\n\033[96mAll logging examples completed.\033[0m")

#
# Explanation:
# - This script configures colored logging for console output using a custom formatter.
# - It demonstrates info, warning, error, and debug messages.
# - Shows how to log API requests, responses, operations, and errors using SophosFirewallLogger.
# - Sensitive data in API logs is masked automatically.
# - Colors help distinguish log levels for easier reading.
