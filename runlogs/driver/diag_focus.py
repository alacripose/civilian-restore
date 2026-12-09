"""Diagnose host_display.window_focus on the host: print each step's own output and error.

    python3 - < runlogs/driver/diag_focus.py
"""
import os
import subprocess
import sys
import traceback

sys.path.insert(0, "/opt/cua-driver/tools")
print("DISPLAY=", os.environ.get("DISPLAY"), "XAUTHORITY=", os.environ.get("XAUTHORITY"))

TARGET = sys.argv[1] if len(sys.argv) > 1 else "39845937"


def probe(argv):
    row = subprocess.run(argv, capture_output=True, text=True, timeout=8)
    print("$", " ".join(argv), "->", row.returncode,
          "|out:", row.stdout.strip()[:120], "|err:", row.stderr.strip()[:120])


for argv in (["xdotool", "getwindowfocus"],
             ["xdotool", "windowraise", TARGET],
             ["xdotool", "getwindowname", TARGET],
             ["xdotool", "getwindowgeometry", "--shell", TARGET],
             ["xprop", "-root", "_NET_ACTIVE_WINDOW"],
             ["xdotool", "windowactivate", TARGET],
             ["xdotool", "getwindowfocus"]):
    probe(argv)

import host_display

try:
    print("focus:", host_display.window_focus({"window": TARGET}))
except Exception:
    traceback.print_exc()
