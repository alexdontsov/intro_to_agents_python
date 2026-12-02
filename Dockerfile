FROM python:3.12-slim

WORKDIR /opt/agents

COPY examples/requirements.txt /opt/agents/requirements.txt
RUN pip install --no-cache-dir -r /opt/agents/requirements.txt

WORKDIR /opt/agents/examples

CMD ["sleep", "infinity"]
