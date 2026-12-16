"""C3: build XML from inventory + template, put it in the candidate datastore, then commit."""
from jinja2 import Environment, FileSystemLoader
from ncclient import manager

from nc_devices import INTERFACES_FILTER, load_netconf, nc_connection

env = Environment(loader=FileSystemLoader("templates"), trim_blocks=True, lstrip_blocks=True)
template = env.get_template("interfaces.xml.j2")


def names(m, ds):
    """Interface names currently in one datastore."""
    data = m.get_config(source=ds, filter=("subtree", INTERFACES_FILTER)).data_ele
    return [e.text for e in data.iter("{urn:ietf:params:xml:ns:yang:ietf-interfaces}name")]


for name, info in load_netconf().items():
    config = template.render(**info)
    print(f"========== {name}: XML to send ==========")
    print(config)
    with manager.connect(**nc_connection(info)) as m:
        # Lock the candidate so that no other session can edit it meanwhile
        with m.locked("candidate"):
            m.edit_config(target="candidate", config=config)
            print("candidate:", names(m, "candidate"))
            print("running:  ", names(m, "running"), " <- not changed yet")
            m.commit()          # apply the whole candidate at once
        print("after commit, running:", names(m, "running"))
