"""C4: one change with a bad value is rejected as a whole; the device keeps its old configuration."""
from jinja2 import Environment, FileSystemLoader
from ncclient import manager
from ncclient.operations import RPCError

from nc_devices import INTERFACES_FILTER, load_netconf, nc_connection

env = Environment(loader=FileSystemLoader("templates"), trim_blocks=True, lstrip_blocks=True)
template = env.get_template("interfaces.xml.j2")

# Two new loopbacks in ONE change: lo2 is correct, lo3 has an invalid address
change = [
    {"name": "lo2", "ip": "2.2.2.2", "prefix": 32},
    {"name": "lo3", "ip": "3.3.3.300", "prefix": 32},
]
config = template.render(interfaces=change)


def names(m, ds):
    data = m.get_config(source=ds, filter=("subtree", INTERFACES_FILTER)).data_ele
    return [e.text for e in data.iter("{urn:ietf:params:xml:ns:yang:ietf-interfaces}name")]


for name, info in load_netconf().items():
    with manager.connect(**nc_connection(info)) as m:
        print(f"========== {name} ==========")
        print("running before:", names(m, "running"))
        try:
            with m.locked("candidate"):
                m.edit_config(target="candidate", config=config)
                m.commit()
        except RPCError as err:
            print("The device rejected the change:")
            print(" ", str(err).strip().replace("\n", "\n  "))
            m.discard_changes()     # throw the draft away
        print("running after: ", names(m, "running"), " <- lo2 was not added either")
