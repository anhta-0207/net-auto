# Automation host: Python with Netmiko, Jinja2, PyYAML and ncclient
FROM python:3.12-slim

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

WORKDIR /lab
CMD ["sleep", "infinity"]
