"""Kiểm tra hostname, neighbor và route OSPF. Mã thoát: 0 = PASS, 1 = FAIL.

Với --save: lưu cấu hình ba router, chỉ khi kết quả là PASS.
"""
import re
import sys
import time

from netmiko import ConnectHandler

from devices import connection, load_routers

ATTEMPTS = 10
DELAY = 10      # giây giữa hai lần thử
routers = load_routers()


def check_router(name, info):
    """Trả về danh sách (đạt hay không, mô tả) của một router."""
    me = info["hostname"]
    with ConnectHandler(**connection(info)) as conn:
        hostname = conn.find_prompt().rstrip("#> ")
        neighbor_out = conn.send_command("show ip ospf neighbor")
        route_out = conn.send_command("show ip route ospf")

    results = [(hostname == me, f"{me}: hostname is {hostname}")]
    others = [o for n, o in routers.items() if n != name]

    # Neighbor phải có = router có chung ít nhất một link, so bằng router ID
    expected = {o["loopback"] for o in others if set(info["links"]) & set(o["links"])}
    rows = [line.split() for line in neighbor_out.splitlines()]
    full = {r[0] for r in rows if len(r) > 2 and r[2].startswith("Full")}
    for router_id in sorted(expected):
        results.append((router_id in full, f"{me}: neighbor {router_id} is Full"))
    for router_id in sorted(full - expected):
        results.append((False, f"{me}: unexpected neighbor {router_id}"))

    # Chỉ lấy route OSPF đang được chọn (dòng bắt đầu bằng O>)
    routes = set(re.findall(r"^O>\*?\s+(\S+)", route_out, re.M))
    for o in others:
        for kind, prefix in (("loopback", f"{o['loopback']}/32"), ("LAN", o["lan"])):
            results.append((prefix in routes, f"{me}: route to {o['hostname']} {kind} {prefix}"))
    return results


def check_once():
    results = []
    for name, info in routers.items():
        try:
            results += check_router(name, info)
        except Exception as err:    # router chết hoặc treo: tính là FAIL
            results.append((False, f"{info['hostname']}: cannot check ({type(err).__name__})"))
    for ok, text in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {text}")
    return all(ok for ok, _ in results)


for attempt in range(1, ATTEMPTS + 1):
    print(f"\n##### Attempt {attempt}/{ATTEMPTS}")
    if check_once():
        break
    if attempt < ATTEMPTS:
        print(f"Not ready yet, waiting {DELAY} seconds...")
        time.sleep(DELAY)
else:
    print("\nRESULT: FAIL")
    sys.exit(1)

print("\nRESULT: PASS")
if "--save" in sys.argv:
    for info in routers.values():
        with ConnectHandler(**connection(info)) as conn:
            conn.save_config()
        print(f"{info['hostname']}: configuration saved")
