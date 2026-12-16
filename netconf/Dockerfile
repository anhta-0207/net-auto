# NETCONF device for Part C: Netopeer2 server with the sysrepo datastore
FROM ubuntu:22.04

# The package's post-install script runs its setup scripts in a restricted bash
# that cannot redirect output and fails in a container; run them with plain bash.
RUN apt-get update \
 && (DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends netopeer2 || true) \
 && sed -i 's/bash -r /bash /' /var/lib/dpkg/info/netopeer2.postinst \
 && dpkg --configure -a \
 && rm -rf /var/lib/apt/lists/*

# Interface types (softwareLoopback, ethernetCsmacd, ...) and lab access rules
COPY iana-if-type.yang nacm.xml /tmp/
RUN sysrepoctl -i /tmp/iana-if-type.yang \
 && sysrepocfg --edit=/tmp/nacm.xml --datastore startup --module ietf-netconf-acm \
 && useradd -m -s /bin/bash -G netconf netadmin

COPY start.sh /start.sh
RUN sed -i 's/\r$//' /start.sh && chmod +x /start.sh

EXPOSE 830
CMD ["/start.sh"]
