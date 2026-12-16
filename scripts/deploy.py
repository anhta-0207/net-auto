"""Sinh cấu hình từ inventory + template rồi đẩy xuống router, KHÔNG lưu."""
import sys

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from netmiko import ConnectHandler

from devices import connection, load_routers

dry_run = "--dry-run" in sys.argv

# StrictUndefined: inventory thiếu trường nào thì báo lỗi ngay
env = Environment(loader=FileSystemLoader("templates"), trim_blocks=True,
                  lstrip_blocks=True, undefined=StrictUndefined)
template = env.get_template("ospf.j2")

for name, info in load_routers().items():
    config = template.render(**info)
    print(f"========== {info['hostname']}: configuration ==========")
    print(config)
    if dry_run:
        continue

    with ConnectHandler(**connection(info)) as conn:
        output = conn.send_config_set(config.splitlines())
    print(f"---------- {info['hostname']}: router output ----------")
    print(output)

    # Router từ chối lệnh nào thì in dòng bắt đầu bằng %
    errors = [line for line in output.splitlines() if line.lstrip().startswith("%")]
    if errors:
        print(f"[FAIL] {info['hostname']}")
        print("\n".join(errors))
        sys.exit(1)
    print(f"[OK] {info['hostname']}: applied, not saved")
