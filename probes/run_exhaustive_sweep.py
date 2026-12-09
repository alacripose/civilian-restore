"""Run the house exhaustive sweep and report its receipt.

The sweep is civilian-restore's own instrument (`probes/family_project_audit.py sweep`); this
wrapper only invokes it and prints what it wrote, so no scan rule is invented here.

    python probes/run_exhaustive_sweep.py
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
INSTRUMENT = ROOT / "probes" / "family_project_audit.py"
SWEEP = ROOT / "probes" / "sweep.json"


def main() -> int:
    proc = subprocess.run([sys.executable, str(INSTRUMENT), "sweep"], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=600)
    print("exit", proc.returncode)
    print((proc.stdout or "")[-1200:])
    if proc.stderr:
        print("stderr", proc.stderr[-600:])
    if SWEEP.exists():
        sweep = json.loads(SWEEP.read_text(encoding="utf-8"))
        print(json.dumps({"schema": sweep.get("schema"), "at": sweep.get("at"),
                          "digest": sweep.get("digest"), "state": sweep.get("state"),
                          "refusal": sweep.get("refusal"),
                          "projects": sweep.get("projects") if isinstance(sweep.get("projects"), int) else len(sweep.get("projects") or []),
                          "rows": sweep.get("rows") if isinstance(sweep.get("rows"), int) else len(sweep.get("rows") or [])},
                         indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
