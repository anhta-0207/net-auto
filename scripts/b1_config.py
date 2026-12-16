"""B1: build each router's OSPF configuration from inventory + template, then push it.

Run with --dry-run to only print the configuration, without connecting.
"""
import sys

from jinja2 import Environment, FileSystemLoader
from netmiko import ConnectHandler

from devices import connection, load_routers

dry_run = "--dry-run" in sys.argv
env = Environment(loader=FileSystemLoader("templates"), trim_blocks=True, lstrip_blocks=True)
template = env.get_template("ospf.j2")

for name, info in load_routers().items():
    config = template.render(**info)
    print(f"========== {name}: configuration ==========")
    print(config)
    if dry_run:
        continue
    with ConnectHandler(**connection(info)) as conn:
        output = conn.send_config_set(config.splitlines())
        output += conn.save_config()
    print(f"---------- {name}: router output ----------")
    print(output)
