"""Shared helpers: read the inventory and build Netmiko connection settings."""
import os
import sys

import yaml


def load_routers(path="inventory.yaml"):
    """Return the 'routers' part of the inventory as a dict."""
    with open(path) as f:
        return yaml.safe_load(f)["routers"]


def connection(info):
    """Netmiko settings for one router. The password comes from NET_PASS."""
    password = os.environ.get("NET_PASS")
    if not password:
        sys.exit("NET_PASS is empty: set it on the laptop, then run 'docker compose up -d' again")
    return {
        "device_type": "cisco_ios",   # FRR's CLI (vtysh) behaves like Cisco IOS
        "host": info["host"],
        "username": "netadmin",
        "password": password,
    }
