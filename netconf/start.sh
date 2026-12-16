#!/bin/sh
# Set the netadmin password, then run the NETCONF server in the foreground
set -e
if [ -z "$NET_PASS" ]; then
  echo "NET_PASS is not set" >&2
  exit 1
fi
echo "netadmin:$NET_PASS" | chpasswd
exec netopeer2-server -d -v 1
