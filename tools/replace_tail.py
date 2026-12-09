import sys
from pathlib import Path

target = Path(sys.argv[1])
section = Path(sys.argv[2])
marker = sys.argv[3]

text = target.read_text(encoding="utf-8")
head, sep, _ = text.partition(marker)
if not sep:
    print("marker not found", file=sys.stderr)
    sys.exit(2)
target.write_text(head + section.read_text(encoding="utf-8"), encoding="utf-8")
print(f"replaced tail at {marker!r}")
