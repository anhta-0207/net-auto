"""C1: connect over NETCONF and see what the device supports."""
from ncclient import manager

from nc_devices import load_netconf, nc_connection

YANG_LIBRARY = '<yang-library xmlns="urn:ietf:params:xml:ns:yang:ietf-yang-library"/>'
YL = "{urn:ietf:params:xml:ns:yang:ietf-yang-library}"

for name, info in load_netconf().items():
    with manager.connect(**nc_connection(info)) as m:
        print(f"========== {name} ({info['host']}): session {m.session_id} ==========")
        print("NETCONF capabilities announced in <hello>:")
        for cap in sorted(m.server_capabilities):
            if cap.startswith("urn:ietf:params:netconf:capability:"):
                print("  ", cap.split("?")[0])
        # The YANG library lists every data model (YANG module) the device implements
        data = m.get(filter=("subtree", YANG_LIBRARY)).data_ele
        modules = sorted({mod.findtext(f"{YL}name") for mod in data.iter(f"{YL}module")})
        print(f"YANG modules ({len(modules)}):")
        print("  ", ", ".join(modules))
