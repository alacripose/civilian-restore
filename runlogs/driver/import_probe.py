"""Import the desk's module graph from its own directory and report the first failure.

    /srv/popit-shell/.venv/bin/python /srv/popit-shell/import_probe.py
"""
from __future__ import annotations

import pathlib
import sys
import traceback

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

try:
    import toast  # noqa: F401
except Exception:  # noqa: BLE001 - the traceback is the report
    traceback.print_exc()
    raise SystemExit(1)
print("imported toast from", HERE)
