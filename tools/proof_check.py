import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
raw = path.read_text(encoding="utf-8")
data = json.loads(raw[raw.index("{\n"):])
held = [row for row in data["readings"] if row["held"]]
checked = [row for row in data["readings"] if not row["held"]]

assert len(held) == 1, f"expected one held artifact, saw {len(held)}"
artifact = held[0]
listed = len(artifact["detail"])
print(f"held_artifact={artifact['artifact']}")
print(f"held_findings={artifact['findings']} listed={listed} capped={'no' if listed == artifact['findings'] else 'yes'}")
print(f"rule_instances={sum(artifact['by_rule'].values())} absolute_paths={artifact['absolute_paths']}")
print(f"checked_docs={len(checked)} checked_with_findings={sum(1 for row in checked if row['findings'])}")
print(f"declared_totals docs_checked={data['files'] - len(held)} held_files={len(held)} "
      f"held_findings={data['held_findings']} failures={data['failures']}")

problems = []
if listed != artifact["findings"]:
    problems.append("held findings are capped")
if data["failures"] != 0:
    problems.append("failures is not zero")
if any(row["findings"] for row in checked):
    problems.append("a checked document carries a finding")
print(f"problems={problems}")
assert not problems, problems
