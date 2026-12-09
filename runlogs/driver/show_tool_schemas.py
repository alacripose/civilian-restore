"""Print the registry schema for the display, input and window tools.

Runs on the Debian machine with `python3 -` and reads the registry dump the caller already fetched to
/tmp/tools.json. It is read-only: it prints schemas, nothing else.

    python3 - < runlogs/driver/show_tool_schemas.py
"""
import json
import sys

WANTED = ("window.list", "window.focus", "screen.capture", "input.pointer", "input.key", "input.type",
          "process.start", "process.read")

path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/tools.json"
with open(path, encoding="utf-8") as handle:
    registry = json.load(handle)

for tool in registry.get("tools", []):
    if tool.get("name") in WANTED:
        print(tool["name"], "| scope:", tool.get("scope"), "| side_effect:", tool.get("side_effect"))
        print("   params:", json.dumps(tool.get("parameters", {})))
        print("   refusals:", ", ".join(tool.get("refusals", [])))
