"""Lưu running-config của từng router vào backups/<hostname>-<thời gian>.cfg"""
from datetime import datetime
from pathlib import Path

from netmiko import ConnectHandler

from devices import connection, load_routers

backup_dir = Path("backups")
backup_dir.mkdir(exist_ok=True)
stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

for name, info in load_routers().items():
    with ConnectHandler(**connection(info)) as conn:
        config = conn.send_command("show running-config")
    path = backup_dir / f"{info['hostname']}-{stamp}.cfg"
    path.write_text(config + "\n")
    print(f"{name}: saved {len(config.splitlines())} lines to {path}")
