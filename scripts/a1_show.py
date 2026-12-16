"""A1: run a few show commands on every router."""
from netmiko import ConnectHandler

from devices import connection, load_routers

COMMANDS = ["show interface brief", "show ip route"]

for name, info in load_routers().items():
    print(f"========== {name} ({info['host']}) ==========")
    with ConnectHandler(**connection(info)) as conn:
        for command in COMMANDS:
            print(f"--- {command}")
            print(conn.send_command(command))
