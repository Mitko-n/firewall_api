"""
Firewall Manager Module for Sophos Firewall API

Provides centralized management for multiple Sophos Firewall connections
and batch operations across multiple firewall instances.

Author: Dimitar Nikolov (mitko.nikolov@integrity360.com)

DEVELOPMENT STATUS: This library is under active development and provided "as-is".
Use at your own risk and thoroughly test in development environments.

Version: 0.3.1
"""

import contextlib
from pathlib import Path
from typing import Dict, List, Optional, Union

from .client import SophosFirewall


class SophosFirewallManager:
    """
    Centralized manager for multiple Sophos Firewall connections.

    Provides batch operations and simplified management of multiple firewall instances.
    Useful for multi-site deployments and configuration synchronization.

    Example:
        FirewallManager.add(
            "fw1",
            user_name="admin",
            password="pass",
            firewall_ip="10.0.0.1",
        )
        FirewallManager.add(
            "fw2",
            user_name="admin",
            password="pass",
            firewall_ip="10.0.0.2",
        )

        fw = FirewallManager.get("fw1")
        response = fw.read("IPHost")
    """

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
        fw = SophosFirewall(
            user_name=user_name,
            password=password,
            firewall_ip=firewall_ip,
            port=port,
            certificate_verify=certificate_verify,
            timeout=timeout,
            config_path=config_path,
            config_section=config_section,
            raise_on_error=raise_on_error,
        )
        cls._firewalls[name] = fw
        return fw

    @classmethod
    def get(cls, name: Optional[str]) -> SophosFirewall:
        if name is None:
            raise ValueError("You must specify a firewall name.")
        if name not in cls._firewalls:
            raise KeyError(f"No firewall registered under name '{name}'")
        return cls._firewalls[name]

    @classmethod
    def remove(cls, name: str) -> None:
        if name in cls._firewalls:
            # Close the firewall session before removing it
            try:
                fw = cls._firewalls[name]
                with contextlib.suppress(Exception):
                    fw.close()
            finally:
                del cls._firewalls[name]

    @classmethod
    def clear(cls) -> None:
        for firewall in cls._firewalls.values():
            with contextlib.suppress(Exception):
                firewall.close()
        cls._firewalls.clear()

    @classmethod
    def list(cls) -> List[str]:
        return list(cls._firewalls.keys())
