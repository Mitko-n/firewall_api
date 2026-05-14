"""Small demo script for `CRUDHelper` usage."""
import os
from firewall_api import SophosFirewall
from firewall_api.helpers import CRUDHelper
from firewall_api import LIKE


def main():
    config = "../../.credentials/config.ini"
    try:
        fw = SophosFirewall(config_path=config, config_section="Firewall")
    except ValueError:
        # Try environment variable fallback for quick demos
        user = os.environ.get("FIREWALL_USERNAME")
        pwd = os.environ.get("FIREWALL_PASSWORD")
        host = os.environ.get("FIREWALL_HOST")
        port = os.environ.get("FIREWALL_PORT")
        if user and pwd and host:
            fw = SophosFirewall(user, pwd, host, int(port) if port else None)
        else:
            print(
                "Missing firewall credentials. Provide '../../.credentials/config.ini'",
                "or set FIREWALL_USERNAME, FIREWALL_PASSWORD, FIREWALL_HOST (optional FIREWALL_PORT) environment variables.",
            )
            return
    helper = CRUDHelper(client=fw)

    # Try a safe read (won't raise if error_mode='return')
    res = helper.read("IPHost", "NON_EXISTENT_NAME", LIKE, error_mode="return")
    print("Read result:", res)

    # Try create with return-mode so script continues on failure
    payload = {"Name": "DEMO_HOST", "IPFamily": "IPv4", "HostType": "IP", "IPAddress": "10.0.0.1"}
    create_res = helper.create("IPHost", payload, error_mode="return")
    print("Create result:", create_res)


if __name__ == "__main__":
    main()
