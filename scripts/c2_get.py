"""C2: read the interface configuration from the running and candidate datastores."""
import sys

from ncclient import manager

from nc_devices import INTERFACES_FILTER, load_netconf, nc_connection, pretty

datastores = sys.argv[1:] or ["running"]

for name, info in load_netconf().items():
    with manager.connect(**nc_connection(info)) as m:
        for ds in datastores:
            reply = m.get_config(source=ds, filter=("subtree", INTERFACES_FILTER))
            print(f"========== {name}: {ds} ==========")
            print(pretty(reply.data_xml))
