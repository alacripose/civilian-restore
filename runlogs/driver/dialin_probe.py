"""Read the dial-in desk's own state on the machine: what it trusts, what line is open, what it needs.

Run on the Debian machine only. It reads the desk's loopback listener and its own register files;
it performs no act.

    python3 dialin_probe.py
"""
import json
import pathlib
import subprocess
import urllib.request

DESK = "http://127.0.0.1:5207"
TOAST = pathlib.Path("/srv/popit-shell/runlogs/toast")


def main() -> int:
    with urllib.request.urlopen(DESK + "/api/toast", timeout=10) as reply:
        body = json.loads(reply.read().decode("utf-8"))
    print("desk revision", body.get("revision"), "at", body.get("at"))

    trust = json.loads((TOAST / "envelope-trust.json").read_text(encoding="utf-8"))
    for key in trust.get("keys", []):
        print("trust", key.get("name"), key.get("fingerprint")[:32])

    ledger = json.loads((TOAST / "calls.json").read_text(encoding="utf-8"))
    rows = ledger.get("rows") if isinstance(ledger, dict) else ledger
    rows = rows or []
    print("calls", len(rows), "open", [r.get("id") for r in rows if r.get("state") == "open"])
    print("agents", sorted({str(r.get("agent")) for r in rows}))

    found = subprocess.run(["grep", "-n", "-E", "INCOME_ROOT|INCOME_CORE|INCOME_DB",
                            "/srv/popit-shell/calls.py"], capture_output=True, text=True)
    for line in (found.stdout or "").splitlines()[:6]:
        print("income", line.strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
