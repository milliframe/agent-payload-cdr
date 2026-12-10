"""Inspect an MCP payload, Markdown reply or model file with agent-payload-cdr.

    pip install "milliframe>=0.1.0"
    python check_agent_payload.py tool-reply.json

Run from a container sharing the offline server's network (--network=container:mf)
where mf-server runs with --network=none. Nothing leaves your machine.
"""

import sys

from milliframe import Client, verify_custody_digest

client = Client.from_local_server("http://127.0.0.1:8080")
event = client.analyze(file=sys.argv[1], model="agent-payload-cdr")
print(event.fused_verdict, [c.code for c in event.reason_codes])
check = verify_custody_digest(event, input_file=sys.argv[1])
print("digest verified" if check.ok else check.problems)
