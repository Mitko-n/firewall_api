import ipaddress
import re
import warnings
import xml.parsers.expat as _expat
import xml.sax.saxutils
from configparser import ConfigParser
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, TextIO, Union

import requests
import urllib3
import xmltodict
from urllib3.exceptions import InsecureRequestWarning

# Comparison operators
EQ = "="
NOT = "!="
LIKE = "like"


@dataclass
class FirewallApiResponse:
    status: int
    message: str
    data: List[Any]
    transaction_id: Optional[str] = None
    invalid_params: Optional[List[str]] = None

    def __str__(self) -> str:
        """Print response status, message, transaction_id, invalid_params, and data."""
        lines = []

        # status
        status_indicator = "✓" if self.status in (200, 216) else "✗"
        lines.append(f"status: {self.status} {status_indicator}")

        # message
        lines.append(f"message: {self.message}")

        # transaction_id if present
        if self.transaction_id:
            lines.append(f"transaction_id: {self.transaction_id}")

        # invalid_params if present
        if self.invalid_params:
            lines.append(f"invalid_params: {', '.join(self.invalid_params)}")

        # data count
        if self.data:
            lines.append(f"data: {len(self.data)}")

            # Print each entity (dict on separate row)
            if isinstance(self.data[0], dict):
                for idx, entity in enumerate(self.data):
                    lines.append(f"  [{idx}] {entity}")
            else:
                lines.append(f"  {self.data}")
        else:
            lines.append("data: 0")

        return "\n".join(lines)


# Configure warnings
warnings.filterwarnings("ignore", category=SyntaxWarning, message=".*invalid escape sequence.*")
warnings.filterwarnings("always", category=UserWarning)




def _showwarning(
    message: Union[Warning, str],
    category: type[Warning],
    filename: str,  # unused
    lineno: int,
    file: Optional[TextIO] = None,
    line: Optional[str] = None,
) -> None:
    # Suppress unused argument warnings
    _ = (filename, lineno, file, line, category, message)


warnings.showwarning = _showwarning


class SophosFirewall:
    """
    Sophos Firewall API Interface - Basic + Advanced CRUD.

    Provides create/read/update/delete operations and advanced settings
    helpers: create_settings (add only), update_settings (change only),
    and delete_settings (remove only).
    """

    class _SettingsMode(Enum):
        CREATE_ONLY = "create_only"
        CHANGE_ONLY = "change_only"
        DELETE_ONLY = "delete_only"
        READ = "read"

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
    ):
        """
        Initialize SophosFirewall.

        Credentials and host resolution precedence:
        1. Explicit constructor args (`user_name`, `password`, `firewall_ip`).
        2. Values from the config file when `config_path` is provided.

        :param config_path: Optional path to INI file containing firewall settings.
        """
        self.session: Optional[requests.Session] = None  # Ensure attribute always exists

        # Class-level error handling mode
        self.raise_on_error = raise_on_error

        # Parse INI if provided and select section/profile
        cfg_host = cfg_user = cfg_pass = cfg_port = cfg_cert = cfg_timeout = None
        if config_path:
            try:
                cfg = ConfigParser()
                cfg.read(str(config_path))
                # Determine which section to use:
                # explicit config_section, then 'Firewall', then any 'Firewall*', then first section
                section = None
                if config_section and cfg.has_section(config_section):
                    section = config_section
                else:
                    for s in cfg.sections():
                        if s.lower() == "firewall":
                            section = s
                            break
                    if section is None:
                        for s in cfg.sections():
                            if s.lower().startswith("firewall"):
                                section = s
                                break
                    if section is None and cfg.sections():
                        section = cfg.sections()[0]

                if section:
                    cfg_host = cfg.get(section, "firewall_ip", fallback=cfg.get(section, "host", fallback=None))
                    cfg_user = cfg.get(section, "user_name", fallback=cfg.get(section, "username", fallback=None))
                    cfg_pass = cfg.get(section, "password", fallback=None)
                    cfg_port = cfg.get(section, "port", fallback=None)
                    cfg_cert = cfg.get(section, "certificate_verify", fallback=None)
                    cfg_timeout = cfg.get(section, "timeout", fallback=None)
            except (KeyError, ValueError, AttributeError, TypeError):
                cfg_host = cfg_user = cfg_pass = cfg_port = cfg_cert = cfg_timeout = None

        # No environment fallbacks: require explicit constructor args or INI values
        # Resolve final values with precedence: explicit arg > ini value
        final_host = firewall_ip if firewall_ip is not None else cfg_host
        final_user = user_name if user_name is not None else cfg_user
        final_pass = password if password is not None else cfg_pass

        final_port = port if port is not None else (int(cfg_port) if cfg_port else 4444)
        if certificate_verify is not None:
            final_cert = certificate_verify
        else:
            final_cert = str(cfg_cert).lower() in ("1", "true", "yes", "on") if cfg_cert is not None else True

        final_timeout = timeout if timeout is not None else (float(cfg_timeout) if cfg_timeout else 30.0)

        # Validate resolved values
        if not final_user or not isinstance(final_user, str):
            raise ValueError("Username is required and must be a string")
        if not final_pass or not isinstance(final_pass, str):
            raise ValueError("Password is required and must be a string")
        if not final_host or not isinstance(final_host, str) or \
                not self._is_valid_firewall_ip(final_host):
            raise ValueError("firewall_ip must be a valid IP or hostname without protocol")
        if re.match(r"^https?://", final_host, re.IGNORECASE):
            raise ValueError("firewall_ip must not include protocol")
        if not 1 <= int(final_port) <= 65535:
            raise ValueError("Port must be 1-65535")
        if float(final_timeout) <= 0:
            raise ValueError("Timeout must be > 0")

        # Build URL and XML login payload using f-strings for better readability
        self.url = f"https://{final_host}:{final_port}/webconsole/APIController"
        escaped_password = xml.sax.saxutils.escape(final_pass)
        self.xml_login = (
            f"<Login><Username>{final_user}</Username>"
            f"<Password>{escaped_password}</Password></Login>"
        )

        self.session = requests.Session()
        self._setup_certificate_verification(final_cert)

        self.headers = {"Accept": "application/xml", "Content-Type": "application/x-www-form-urlencoded"}
        self.closed = False
        self.timeout = final_timeout

    # -------------------------
    # Helper methods
    # -------------------------
    def _setup_certificate_verification(self, certificate_verify: bool) -> None:
        """
        Setup certificate verification for requests session.
        :param certificate_verify: Whether to verify SSL certificates.
        """
        if self.session is not None:
            if certificate_verify:
                self.session.verify = True
            else:
                self.session.verify = False
                try:
                    urllib3.disable_warnings(InsecureRequestWarning)
                except ImportError:
                    urllib3.disable_warnings()

    def _is_valid_firewall_ip(self, firewall_ip: str) -> bool:
        """
        Validate firewall_ip as IP address or hostname.
        :param firewall_ip: IP address or hostname to validate.
        :return: True if valid, False otherwise.
        """
        try:
            ipaddress.ip_address(firewall_ip)
            return True
        except ValueError:
            # Check if it could be a valid hostname
            if re.match(r"^\d+\.\d+\.\d+\.\d+$", firewall_ip):
                return False  # Looks like IP but failed ipaddress validation

            # Validate as hostname
            pattern = (
                r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)"
                r"(\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))*\.?$"
            )
            regex = re.compile(pattern)
            return bool(regex.match(firewall_ip.rstrip(".")))

    def _format_xml_response(self, response: Dict[str, Any], entity: str) -> FirewallApiResponse:
        """Format and standardize XML API response into FirewallApiResponse.

        :param response: Parsed XML response dict.
        :param entity: Entity type string.
        :return: FirewallApiResponse
        """
        response = response.get("Response", {})
        # Handle explicit Status block
        if "Status" in response and isinstance(response["Status"], dict):
            status = response["Status"]
            code = status.get("@code", status.get("code", ""))
            message = status.get("#text", status.get("text", ""))
            try:
                code_int = int(code) if str(code).isdigit() else 0
            except (ValueError, TypeError):
                code_int = 0
            return FirewallApiResponse(status=code_int, message=str(message), data=[])

        if entity in response:
            entity_data = response[entity]
            entity_data = [entity_data] if isinstance(entity_data, dict) else entity_data

            # Extract transaction_id before removing it from data
            transaction_id = None
            if entity_data and isinstance(entity_data[0], dict):
                transaction_id = entity_data[0].get("@transactionid") or entity_data[0].get("transactionid")

            # Extract invalid_params if present in error response
            invalid_params = None
            if entity_data and isinstance(entity_data[0], dict) and "InvalidParams" in entity_data[0]:
                invalid_params_data = entity_data[0]["InvalidParams"]
                if isinstance(invalid_params_data, dict):
                    params = invalid_params_data.get("Params")
                    if isinstance(params, str):
                        invalid_params = [params]
                    elif isinstance(params, list):
                        invalid_params = params

            # Remove transaction IDs from data
            entity_data = [
                {k: v for k, v in item.items() if k not in ("@transactionid", "transactionid")} for item in entity_data
            ]
            
            # Special handling for Login authentication responses
            if entity == "Login" and entity_data and isinstance(entity_data[0], dict):
                auth_status = entity_data[0].get("status")
                if auth_status == "Authentication Successful":
                    return FirewallApiResponse(
                        status=200,
                        message="Authentication Successful",
                        data=entity_data,
                        transaction_id=transaction_id,
                        invalid_params=invalid_params
                    )
                elif auth_status == "Authentication Failure":
                    return FirewallApiResponse(
                        status=401,
                        message="Authentication Failure",
                        data=entity_data,
                        transaction_id=transaction_id,
                        invalid_params=invalid_params
                    )
            
            # Check for 'No. of records Zero.'
            if (
                isinstance(entity_data, list)
                and len(entity_data) == 1
                and isinstance(entity_data[0], dict)
                and entity_data[0].get("Status", "") == "No. of records Zero."
            ):
                return FirewallApiResponse(
                    status=404,
                    message="No records found.",
                    data=entity_data,
                    transaction_id=transaction_id,
                    invalid_params=invalid_params
                )
            return FirewallApiResponse(
                status=216,
                message="Operation completed successfully.",
                data=entity_data,
                transaction_id=transaction_id,
                invalid_params=invalid_params
            )

        return FirewallApiResponse(status=404, message="Resource not found.", data=[])

    def _perform_action(self, xml_action: str, entity: str) -> FirewallApiResponse:
        """
        Send XML action to API and return formatted response.
        :param xml_action: XML string for the API action.
        :param entity: Entity type string.
        :return: FirewallApiResponse
        """

        if self.closed or self.session is None:
            raise RuntimeError("Connection closed")

        full_xml = f"<Request>{self.xml_login}{xml_action}</Request>"
        try:
            resp = self.session.post(
                self.url,
                headers=self.headers,
                data={"reqxml": full_xml},
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            if self.raise_on_error:
                raise RuntimeError("Failed to send request") from exc
            return FirewallApiResponse(status=0, message=f"Failed to send request: {exc}", data=[])

        try:
            resp.raise_for_status()
        except requests.HTTPError as exc:
            if self.raise_on_error:
                # Transport-level HTTP errors
                raise RuntimeError(f"HTTP error: {exc}") from exc
            return FirewallApiResponse(status=getattr(resp, "status_code", 0), message=f"HTTP error: {exc}", data=[])

        try:
            parsed = xmltodict.parse(resp.content.decode(), attr_prefix="", cdata_key="text")
        except (_expat.ExpatError, UnicodeDecodeError) as exc:
            if self.raise_on_error:
                raise ValueError("Failed to parse XML response") from exc
            return FirewallApiResponse(status=0, message="Failed to parse XML response", data=[])

        result = self._format_xml_response(parsed, entity)
        result = self._surface_nested_status(result)

        # Map non-success status codes to exceptions only when requested
        if result.status in (200, 216):
            return result

        if self.raise_on_error:
            # Authentication errors
            if result.status in (401, 403) or "auth" in (result.message or "").lower():
                raise RuntimeError(result.message)

            # Not found
            if result.status == 404:
                raise KeyError(result.message)

            # Validation / bad request
            if 400 <= result.status < 500:
                raise ValueError(result.message)

            # Fallback to generic error for 5xx and others
            raise RuntimeError(result.message)

        # Default (non-raising) behavior: return FirewallApiResponse containing status/message/data
        return result

    def _entity_merge(self, current: Dict[str, Any], new: Dict[str, Any]) -> Dict[str, Any]:
        """
        Deep merge: add and overwrite all keys from new into current, recursing into dicts.
        :param current: The current entity dict.
        :param new: The new entity dict to merge.
        :return: The merged entity dict.
        """
        for k, v in new.items():
            if isinstance(v, dict) and isinstance(current.get(k), dict):
                self._entity_merge(current[k], v)
            else:
                current[k] = v
        return current

    def _remove_spaces(self, data: Any) -> Any:
        """
        Recursively remove spaces from string values except for certain keys.
        :param data: The data to process.
        :return: Data with spaces removed from string values.
        """
        if not isinstance(data, dict):
            return data
        for k, v in data.items():
            if isinstance(v, dict):
                data[k] = self._remove_spaces(v)
            elif isinstance(v, list):
                data[k] = [self._remove_spaces(i) if isinstance(i, dict) else i for i in v]
            elif isinstance(v, str) and k not in ["Name", "Description", "RuleName", "ServiceName"]:
                data[k] = v.replace(" ", "")
        return data

    # -------------------------
    # Resource management
    # -------------------------
    def __enter__(self) -> "SophosFirewall":
        return self

    def __exit__(
        self, exc_type: Optional[type], exc_value: Optional[BaseException], traceback: Optional[object]
    ) -> None:
        self.close()

    def close(self) -> Dict[str, Any]:
        if not self.closed and self.session:
            self.session.close()
            self.session = None
            self.closed = True
            return {"status": "200", "message": "Session closed", "data": []}
        return {"status": "400", "message": "Session already closed", "data": []}

    # -------------------------
    # Status code post-processing
    # -------------------------
    def _surface_nested_status(self, response: Any) -> Any:
        """
        Surface nested status code/message to top-level FirewallApiResponse or dict.
        Also surfaces invalid_params if present and status is error.
        :param response: FirewallApiResponse or API response dict.
        :return: response with surfaced status/message/invalid_params if present.
        """
        # FirewallApiResponse path
        if hasattr(response, "data") and isinstance(response.data, list) and len(response.data) > 0:
            first = response.data[0]
            if isinstance(first, dict) and "Status" in first:
                status_field = first["Status"]
                if isinstance(status_field, dict):
                    code = status_field.get("@code", status_field.get("code", ""))
                    message = status_field.get("#text", status_field.get("text", ""))
                else:
                    code = ""
                    message = str(status_field)

                if str(code).isdigit():
                    code_int = int(code)
                    try:  # noqa: SIM105
                        response.status = code_int
                    except (ValueError, AttributeError):
                        pass
                    response.message = message

                    # Surface invalid_params if this is an error and not already set
                    if code_int >= 400 and not response.invalid_params and "InvalidParams" in first:
                        invalid_params_data = first["InvalidParams"]
                        if isinstance(invalid_params_data, dict):
                            params = invalid_params_data.get("Params")
                            if isinstance(params, str):
                                response.invalid_params = [params]
                            elif isinstance(params, list):
                                response.invalid_params = params
            return response

        data = response.get("data") if isinstance(response, dict) else None
        if data and isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict) and "Status" in data[0]:
            status_field = data[0]["Status"]
            if isinstance(status_field, dict):
                code = status_field.get("@code", status_field.get("code", ""))
                message = status_field.get("#text", status_field.get("text", ""))
            else:
                code = ""
                message = str(status_field)

            if str(code).isdigit():
                try:
                    response["status"] = str(code)
                    response["message"] = message
                except (TypeError, KeyError):
                    pass
            else:
                response["status"] = response.get("status", "")
        return response

    # -------------------------
    # Basic CRUD
    # -------------------------
    def create(self, entity_type: str, entity_data: Dict[str, Any]) -> FirewallApiResponse:
        """
        Create a new entity.
        :param entity_type: The type of entity to create.
        :param entity_data: The data for the entity to create.
        :return: API response dict.
        """
        if entity_type == "Services":
            entity_data = self._remove_spaces(entity_data)

        xml_body = xmltodict.unparse({entity_type: entity_data}, full_document=False)
        xml_action = f'<Set operation="add">{xml_body}</Set>'
        result = self._perform_action(xml_action, entity_type)
        return result

    def read(self, entity_type: str, entity_name: Optional[str] = None, filter_criteria: str = LIKE) -> FirewallApiResponse:
        """
        Read an entity or list of entities.
        :param entity_type: The type of entity to read.
        :param entity_name: Optional name of the entity to filter by.
        :param filter_criteria: Filter type (EQ, NOT, LIKE). Default is LIKE.
        :return: API response dict.
        """
        inner_xml = (
            '<Filter><key name="Name" criteria="' + filter_criteria + '">' + entity_name + "</key></Filter>"
            if entity_name else ""
        )
        xml_action = f"<Get><{entity_type}>{inner_xml}</{entity_type}></Get>"
        result = self._perform_action(xml_action, entity_type)
        return result

    def update(self, entity_type: str, entity_data: Dict[str, Any]) -> FirewallApiResponse:
        """
        Merge update: modifies existing keys and adds new keys to the firewall entity.
        Keys you provide that already exist are overwritten. Keys you provide that don't exist are added.
        Keys you omit are preserved from the existing entity.
        Requires entity to exist; raises KeyError if absent.
        :param entity_type: The type of entity to update.
        :param entity_data: The data for the entity to update (must include 'Name').
        :return: API response dict.
        """
        entity_name = entity_data.get("Name")
        if not entity_name:
            raise ValueError("entity_data must contain 'Name'")

        # Read existing entity (will raise KeyError if absent)
        existing = self.read(entity_type, entity_name, EQ)
        if existing.status != 216 or not existing.data:
            raise KeyError("Entity not found")

        current = existing.data[0]
        # Deep merge: overwrite provided keys, add new keys, preserve untouched keys
        merged = self._entity_merge(current, entity_data)

        # Delete existing entity (will raise on failure)
        self.delete(entity_type, entity_name, EQ)

        # Create new merged entity (will raise on failure)
        create_result = self.create(entity_type, merged)
        return create_result

    def replace(self, entity_type: str, entity_data: Dict[str, Any]) -> FirewallApiResponse:
        """
        Full replacement: sends only your data without merging.
        If entity exists, deletes it first. If entity missing, creates as new.
        Use this for complete entity overwrite; omitted keys are not preserved.
        :param entity_type: The type of entity to replace.
        :param entity_data: The complete data for the entity (must include 'Name').
        :return: API response dict.
        """
        entity_name = entity_data.get("Name")
        if not entity_name:
            raise ValueError("entity_data must contain 'Name'")

        if entity_type == "Services":
            entity_data = self._remove_spaces(entity_data)

        # Try to read entity; delete only when it exists.
        # Missing entity (404) is treated as create-on-missing behavior.
        try:
            existing = self.read(entity_type, entity_name, EQ)
            if existing.status == 216 and existing.data:
                # Entity exists, delete it first
                self.delete(entity_type, entity_name, EQ)
            elif existing.status == 404:
                # Entity does not exist, proceed to create
                pass
            else:
                raise RuntimeError(
                    f"Failed to verify existing entity before replace: "
                    f"status={existing.status}, message={existing.message}"
                )
        except KeyError:
            # Entity does not exist, proceed to create
            pass

        # Create with provided data (without merge)
        create_result = self.create(entity_type, entity_data)
        return create_result

    def delete(self, entity_type: str, entity_name: str, filter_criteria: str = EQ) -> FirewallApiResponse:
        """
        Delete an entity by name.
        :param entity_type: The type of entity to delete.
        :param entity_name: The name of the entity to delete.
        :param filter_criteria: Filter type (EQ, NOT, LIKE). Default is EQ.
        :return: API response dict.
        """
        if entity_type in ["FirewallRule", "LocalServiceACL"]:
            inner_xml = (
                "<Name>" + entity_name + "</Name>"
                if entity_type == "FirewallRule"
                else "<RuleName>" + entity_name + "</RuleName>"
            )
        else:
            inner_xml = '<Filter><key name="Name" criteria="' + filter_criteria + '">' + entity_name + "</key></Filter>"
        xml_action = f"<Remove><{entity_type}>{inner_xml}</{entity_type}></Remove>"
        result = self._perform_action(xml_action, entity_type)
        return result

    def _settings_add_only(self, current_settings: Any, new_settings: Any) -> Any:
        """
        Add-only logic (create_settings).
        :param current_settings: The current data structure.
        :param new_settings: The new settings to add.
        :return: The merged data structure.
        """
        if isinstance(current_settings, dict) and isinstance(new_settings, dict):
            # Merge dicts, add new keys, recurse for existing keys
            return {
                **current_settings,
                **{
                    k: self._settings_add_only(current_settings[k], v) if k in current_settings else v
                    for k, v in new_settings.items()
                },
            }
        elif isinstance(current_settings, str) and isinstance(new_settings, list):
            current_list = [current_settings] if current_settings else []
            return current_list + [item for item in new_settings if item not in current_list]
        elif isinstance(current_settings, list) and isinstance(new_settings, list):
            return current_settings + [item for item in new_settings if item not in current_settings]
        else:
            return current_settings

    def _settings_change_only(self, current_settings: Any, new_settings: Any) -> Any:
        """
        Change-only logic (update_settings).
        :param current_settings: The current data structure.
        :param new_settings: The new settings to apply.
        :return: The changed data structure.
        """
        if isinstance(current_settings, dict) and isinstance(new_settings, dict):
            # Only update keys that exist in current_settings
            return {
                k: (
                    self._settings_change_only(current_settings[k], new_settings[k])
                    if (
                        k in new_settings
                        and isinstance(current_settings[k], dict)
                        and isinstance(new_settings[k], dict)
                    )
                    else new_settings[k] if k in new_settings else current_settings[k]
                )
                for k in current_settings
            }
        elif isinstance(current_settings, list) and isinstance(new_settings, list):
            # Replace with new_settings
            return list(new_settings)
        else:
            return new_settings if new_settings is not None else current_settings

    def _settings_delete_only(self, current_settings: Any, new_settings: Any) -> Any:
        """
        Remove-only logic (delete_settings).
        :param current_settings: The current data structure.
        :param new_settings: The settings specifying what to remove.
        :return: The data structure with specified items removed.
        """
        if isinstance(current_settings, dict) and isinstance(new_settings, dict):
            # Remove keys present in new_settings, except 'Name'
            result = {}
            for k in current_settings:
                if k == "Name":
                    result[k] = current_settings[k]
                elif k in new_settings:
                    val = self._settings_delete_only(current_settings[k], new_settings[k])
                    if val not in [None, {}, [], ""]:
                        result[k] = val
                else:
                    result[k] = current_settings[k]
            return result
        elif isinstance(current_settings, str) and isinstance(new_settings, list):
            current_list = [current_settings]
            filtered = [i for i in current_list if i not in new_settings]
            if not filtered:
                return None
            return filtered[0] if len(filtered) == 1 else filtered
        elif isinstance(current_settings, list) and isinstance(new_settings, list):
            filtered = [i for i in current_settings if i not in new_settings]
            if not filtered:
                return None
            return filtered if len(filtered) > 1 else filtered[0]
        elif current_settings == new_settings:
            return None
        else:
            return current_settings

    def _settings_operation(
        self, entity_type: str, new_entity_data: Dict[str, Any], mode: "_SettingsMode"
    ) -> FirewallApiResponse:
        """
        Internal settings operation handler for advanced CRUD.
        :param entity_type: The type of entity to update.
        :param new_entity_data: The data for the entity.
        :param mode: The settings operation mode.
        :return: API response dict.
        """
        entity_name = new_entity_data.get("Name")
        if not entity_name:
            raise ValueError("new_entity_data must contain 'Name'")

        existing = self.read(entity_type, entity_name, EQ)
        if existing.status != 216 or not existing.data:
            raise KeyError("Entity not found")

        current = existing.data[0]

        if mode == self._SettingsMode.CREATE_ONLY:
            merged = self._settings_add_only(current, new_entity_data)
        elif mode == self._SettingsMode.CHANGE_ONLY:
            merged = self._settings_change_only(current, new_entity_data)
        elif mode == self._SettingsMode.DELETE_ONLY:
            merged = self._settings_delete_only(current, new_entity_data)
        else:
            merged = current

        # Ensure merged XML uses the entity tag as root to match API expectations
        merged_body = xmltodict.unparse({entity_type: merged}, full_document=False)
        xml_action = f'<Set operation="update">{merged_body}</Set>'
        return self._perform_action(xml_action, entity_type)

    # -------------------------
    # Advanced CRUD
    # -------------------------
    def create_settings(self, entity_type: str, new_entity_data: Dict[str, Any]) -> FirewallApiResponse:
        """
        Add-only update to an entity's settings (creates new keys/values).
        :param entity_type: The type of entity to update.
        :param new_entity_data: The data to add to the entity's settings.
        :return: API response dict.
        """
        return self._settings_operation(entity_type, new_entity_data, self._SettingsMode.CREATE_ONLY)

    def update_settings(self, entity_type: str, new_entity_data: Dict[str, Any]) -> FirewallApiResponse:
        """
        Change-only update to an entity's settings (modifies existing keys/values).
        :param entity_type: The type of entity to update.
        :param new_entity_data: The data to change in the entity's settings.
        :return: API response dict.
        """
        return self._settings_operation(entity_type, new_entity_data, self._SettingsMode.CHANGE_ONLY)

    def delete_settings(self, entity_type: str, new_entity_data: Dict[str, Any]) -> FirewallApiResponse:
        """
        Remove-only update to an entity's settings (removes specified keys/values).
        Note: For full entity replacement, use replace() instead.
        :param entity_type: The type of entity to update.
        :param new_entity_data: The data to remove from the entity's settings.
        :return: API response dict.
        """
        return self._settings_operation(entity_type, new_entity_data, self._SettingsMode.DELETE_ONLY)


# -------------------------
# End of firewall_api/client.py
