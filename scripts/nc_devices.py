"""Part C helpers: read the NETCONF devices from the inventory and build ncclient settings."""
import os
import sys
import xml.dom.minidom

import yaml

INTERFACES_FILTER = '<interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"/>'


def load_netconf(path="inventory.yaml"):
    """Return the 'netconf' part of the inventory as a dict."""
    with open(path) as f:
        return yaml.safe_load(f)["netconf"]


def nc_connection(info):
    """ncclient settings for one NETCONF device. The password comes from NET_PASS."""
    password = os.environ.get("NET_PASS")
    if not password:
        sys.exit("NET_PASS is empty: set it on the laptop, then run 'docker compose up -d' again")
    return {
        "host": info["host"],
        "port": 830,                  # standard port for NETCONF over SSH
        "username": "netadmin",
        "password": password,
        "hostkey_verify": False,      # lab only: do not check the SSH host key
        "look_for_keys": False,
        "allow_agent": False,
    }


def pretty(xml_text):
    """Indent XML so it is easy to read."""
    return xml.dom.minidom.parseString(xml_text).toprettyxml(indent="  ").split("\n", 1)[1].strip()
