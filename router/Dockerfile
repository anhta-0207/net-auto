# Lab router: FRRouting + SSH. Logging in over SSH opens the FRR CLI (vtysh).
FROM ubuntu:24.04

RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      frr openssh-server iproute2 iputils-ping \
 && rm -rf /var/lib/apt/lists/*

# Turn on the OSPF daemon (zebra and staticd always run)
RUN sed -i 's/^ospfd=no/ospfd=yes/' /etc/frr/daemons

# Account used by the automation scripts; its login shell is vtysh
RUN useradd -m -s /usr/bin/vtysh -G frr,frrvty netadmin \
 && echo /usr/bin/vtysh >> /etc/shells \
 && sed -i 's/^session\s\+required\s\+pam_loginuid.so/session optional pam_loginuid.so/' /etc/pam.d/sshd \
 && mkdir -p /run/sshd

COPY frr.conf /etc/frr/frr.conf
COPY start.sh /start.sh
# Remove Windows line endings in case the files were edited on Windows
RUN sed -i 's/\r$//' /start.sh /etc/frr/frr.conf \
 && chown frr:frr /etc/frr/frr.conf && chmod 640 /etc/frr/frr.conf \
 && chmod +x /start.sh

EXPOSE 22
CMD ["/start.sh"]
