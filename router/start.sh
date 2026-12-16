#!/bin/sh
# Set the netadmin password, start FRR, then keep sshd running in the foreground
set -e
if [ -z "$NET_PASS" ]; then
  echo "NET_PASS is not set" >&2
  exit 1
fi
echo "netadmin:$NET_PASS" | chpasswd
ssh-keygen -A > /dev/null
/usr/lib/frr/frrinit.sh start
exec /usr/sbin/sshd -D -e
