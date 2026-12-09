"""Index the deadlock-model-forge AGENTS log: every record heading and every bold rule lead."""
import pathlib
import re

src = pathlib.Path(r"C:\Users\ala\Documents\deadlock-model-forge\AGENTS-LOG.md").read_text(
    encoding="utf-8", errors="replace"
)
out = []
record = None
for line in src.splitlines():
    if line.startswith("## "):
        record = line[3:].strip()
        out.append("\n# " + record)
    elif line.startswith("- **"):
        lead = re.match(r"- \*\*(.+?)\*\*", line)
        if lead:
            out.append("  - " + lead.group(1)[:140])
text = "\n".join(out)
path = pathlib.Path("artifacts/session/forge-rules-index.txt")
path.write_text(text, encoding="utf-8")
print("records", sum(1 for l in out if l.startswith("# ")))
print("rule leads", sum(1 for l in out if l.startswith("  - ")))
print(text[:6000])
