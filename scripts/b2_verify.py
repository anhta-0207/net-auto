"""B2: check OSPF. Every router must learn the loopback of every other router.

OSPF needs up to about 40 seconds to form neighbours, so the check is retried.
"""
import time

from netmiko import ConnectHandler

from devices import connection, load_routers

ATTEMPTS = 8      # 8 attempts x 10 seconds
routers = load_routers()


def check_once():
    all_ok = True
    for name, info in routers.items():
        with ConnectHandler(**connection(info)) as conn:
            neighbors = conn.send_command("show ip ospf neighbor")
            routes = conn.send_command("show ip route ospf")
        print(f"========== {name} ==========")
        print(neighbors)
        for other, other_info in routers.items():
            if other == name:
                continue
            prefix = f"{other_info['loopback']}/32"
            ok = prefix in routes
            all_ok = all_ok and ok
            print(f"[{'PASS' if ok else 'FAIL'}] {name} has a route to {other} loopback {prefix}")
    return all_ok


for attempt in range(1, ATTEMPTS + 1):
    print(f"\n##### Attempt {attempt}/{ATTEMPTS}")
    if check_once():
        print("\nRESULT: PASS")
        break
    if attempt < ATTEMPTS:
        print("Not ready yet, waiting 10 seconds...")
        time.sleep(10)
else:
    print("\nRESULT: FAIL")
