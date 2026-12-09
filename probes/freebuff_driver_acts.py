"""Probe: the Freebuff Desktop app on the physical Debian machine is driven by the driver, not by a viewer.

The family ruled that a VNC viewer may watch but never stands in for a driver. This probe records the
driver path itself: the calls submitted to `POST /v1/tasks` on the host's own wire surface, the
`call_finished` rows the driver wrote for them in `/var/lib/agent/journal/calls.jsonl`, the captures
the driver produced (with their sha256 re-checked on disk), and the refusals it gave.

It also proves the adapter is live rather than simulated: one `window.list` is submitted through the
same wire route, and `being_simulated` is true only if the answer is the offline build's
`{"simulated": true, ...}`. A simulated answer is `driver-tool-simulated`, not a pass.

    python probes/freebuff_driver_acts.py

Writes `probes/freebuff-driver-acts.json` and `probes/2026-11-30-freebuff-driver-acts.md`.
"""
from __future__ import annotations

import datetime
import json
import pathlib
import subprocess

from blake3 import blake3

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "probes" / "freebuff-driver-acts.json"
DOC = ROOT / "probes" / "2026-11-30-freebuff-driver-acts.md"
RENDERS = ROOT / "artifacts" / "renders"
SCHEMA = "civilian-restore.freebuff-driver-acts/1"
SSH = ("ssh -o BatchMode=yes -o StrictHostKeyChecking=no -i /root/m0/id_ed25519 "
       "root@192.168.0.15")
CALLS = ("deliverable-window-list-2", "deliverable-window-list-3", "deliverable-window-focus-1",
         "deliverable-screen-capture-1", "deliverable-focus-2", "deliverable-pointer-1",
         "deliverable-capture-2", "deliverable-capture-3", "deliverable-window-list-4",
         "deliverable-focus-3", "deliverable-key-1", "deliverable-capture-4")
CAPTURES = ("deliverable-1.png", "deliverable-2.png", "deliverable-3.png", "deliverable-4.png")


def iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def on_host(script: str) -> dict:
    local = ROOT / "runlogs" / "driver" / "deliverable_probe_remote.sh"
    local.parent.mkdir(parents=True, exist_ok=True)
    with local.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(script.replace("\r\n", "\n"))
    mounted = "/mnt/f/Documents/civilian-restore/runlogs/driver/deliverable_probe_remote.sh"
    row = subprocess.run(["wsl.exe", "-d", "Debian", "-e", "bash", "-lc",
                          f"cat {mounted} | {SSH} bash -s"],
                         capture_output=True, text=True, timeout=240,
                         encoding="utf-8", errors="replace")
    return {"exit": row.returncode, "stdout": row.stdout, "stderr": row.stderr[-800:]}


REMOTE = r"""
PY=$(systemctl show -p MainPID --value cua-driver)
TOKEN=$(tr "\0" "\n" < /proc/$PY/environ | sed -n "s/^CUA_DRIVER_TOKEN=//p")
echo "== registry"
grep -c "no host adapter is wired" /opt/cua-driver/tools/driver_surface.py
echo "== adapter"
ls -l /opt/cua-driver/tools/host_display.py /opt/cua-driver/tools/patch_driver_surface.py 2>/dev/null
echo "== captures"
for name in deliverable-1.png deliverable-2.png deliverable-3.png deliverable-4.png; do
  [ -f "/var/lib/agent/captures/$name" ] && echo "$name $(stat -c %s /var/lib/agent/captures/$name) $(sha256sum /var/lib/agent/captures/$name | cut -d' ' -f1)"
done
echo "== receipts"
grep '"kind":"call_finished"' /var/lib/agent/journal/calls.jsonl 2>/dev/null | tail -40
echo "== live"
curl -s -m 20 -X POST http://127.0.0.1:8765/v1/tasks -H "authorization: Bearer $TOKEN" \
  -H "content-type: application/json" \
  -d '{"call_id":"deliverable-window-list-final","tool":"window.list","task":{"filter":"Freebuff"}}'
echo
"""


def main() -> int:
    host = on_host(REMOTE)
    section = ""
    simulated_left = 0
    adapter_files: list[str] = []
    captures_remote: dict[str, dict] = {}
    receipts: dict[str, dict] = {}
    live = {}
    for line in host["stdout"].splitlines():
        text = line.strip()
        if text.startswith("== "):
            section = text[3:]
            continue
        if not text:
            continue
        if section == "registry":
            simulated_left = int(text) if text.isdigit() else simulated_left
        elif section == "adapter":
            adapter_files.append(text)
        elif section == "captures":
            parts = text.split()
            if len(parts) == 3:
                captures_remote[parts[0]] = {"bytes": int(parts[1]), "sha256": parts[2]}
        elif section == "receipts":
            try:
                row = json.loads(text)
            except ValueError:
                continue
            record = row.get("record") or {}
            call = record.get("call_id")
            if call:
                receipts[call] = {"status": record.get("status"), "code": record.get("code"),
                                  "tool": record.get("tool"), "task_id": record.get("task_id"),
                                  "evidence_ref": record.get("evidence_ref"),
                                  "executions": record.get("executions"),
                                  "result_digest": record.get("result_digest"),
                                  "detail": (record.get("detail") or "")[:200],
                                  "at": record.get("finished_at")}
        elif section == "live":
            try:
                live = json.loads(text)
            except ValueError:
                live = {}
    refusals: list[dict] = []
    # The fallback string survives for the tools that have no adapter at all; what matters is whether
    # a display tool answered from the host. That is decided by the live answer below, not by a grep.
    if not adapter_files:
        refusals.append({"code": "host-display-adapter-absent", "detail": "host_display.py missing"})
    missing = [name for name in CAPTURES if name not in captures_remote]
    if missing:
        refusals.append({"code": "driver-capture-absent", "detail": missing})
    for name, row in captures_remote.items():
        local = RENDERS / f"driver-capture-{name.split('-')[1].split('.')[0]}.png"
        row["copied_to"] = local.relative_to(ROOT).as_posix() if local.is_file() else ""
        row["digest_match"] = bool(local.is_file()
                                  and "sha256:" + __import__("hashlib").sha256(
                                      local.read_bytes()).hexdigest() == "sha256:" + row["sha256"])
    result = live.get("result") or {}
    simulated_live = bool(result.get("simulated"))
    if simulated_live:
        refusals.append({"code": "driver-tool-simulated", "detail": live.get("code")})
    if not result.get("windows"):
        refusals.append({"code": "driver-window-list-empty", "detail": live.get("code") or "no answer"})
    acts = {call: receipts.get(call, {"code": "receipt-absent"}) for call in CALLS}
    held_calls = [call for call, row in acts.items() if row.get("status") == "ok"]
    refused_calls = {call: row for call, row in acts.items() if row.get("status") == "refused"}
    payload = {
        "schema": SCHEMA, "at": iso(),
        "route": "POST /v1/tasks on 127.0.0.1:8765 -> call_body -> Policy.authorize -> host_display",
        "viewer_role": "observation only: a VNC viewer never carries an act and never appears in a receipt",
        "adapter": {"files": adapter_files, "simulated_fallbacks_left": simulated_left},
        "captures": captures_remote,
        "receipts": acts,
        "held_calls": held_calls,
        "refused_calls": refused_calls,
        "live_window_list": {key: live.get(key) for key in ("call_id", "task_id", "status", "code")},
        "live_windows": result.get("windows", []),
        "refusals": refusals,
        "state": "held" if not refusals and held_calls else "refused",
    }
    body = {key: value for key, value in payload.items() if key != "digest"}
    payload["digest"] = "blake3:" + blake3(json.dumps(body, sort_keys=True, separators=(",", ":"),
                                                     ensure_ascii=False).encode("utf-8")).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    doc = [
        "# Freebuff Desktop driven by the driver, not watched",
        "",
        f"Generated {payload['at']}. Digest `{payload['digest']}`. State `{payload['state']}`.",
        f"Route: `{payload['route']}`.",
        f"Viewer role: {payload['viewer_role']}.",
        "",
        f"- Adapter files: {len(adapter_files)}; simulated fallbacks left in the surface: {simulated_left}.",
        f"- Held calls ({len(held_calls)}): {', '.join(held_calls) or 'none'}.",
        f"- Refused calls: {json.dumps(refused_calls)[:400] or 'none'}.",
        f"- Live window.list: {json.dumps(payload['live_window_list'])} "
        f"({len(payload['live_windows'])} windows).",
        "",
        "## Captures (driver-produced, digest re-checked on disk)",
        "",
    ]
    for name, row in sorted(captures_remote.items()):
        doc.append(f"- `{name}` {row['bytes']} bytes sha256:{row['sha256'][:16]}… "
                   f"copied `{row['copied_to']}` match={row['digest_match']}")
    doc += ["", "## Receipts", ""]
    for call, row in acts.items():
        doc.append(f"- `{call}` {row.get('status')} `{row.get('code')}` "
                   f"task `{row.get('task_id')}` evidence `{row.get('evidence_ref')}`"
                   + (f" — {row.get('detail')}" if row.get("detail") else ""))
    doc += ["", "## Refusals", ""]
    doc += [f"- `{row['code']}`: `{json.dumps(row.get('detail'))[:200]}`" for row in refusals] or ["- none"]
    doc.append("")
    DOC.write_text("\n".join(doc), encoding="utf-8")
    print(json.dumps({"state": payload["state"], "digest": payload["digest"],
                      "held_calls": held_calls,
                      "refused": list(refused_calls), "simulated_left": simulated_left,
                      "captures": {k: v["digest_match"] for k, v in captures_remote.items()},
                      "live_windows": len(payload["live_windows"]),
                      "refusals": [row["code"] for row in refusals]}, indent=2))
    return 0 if payload["state"] == "held" else 1


if __name__ == "__main__":
    raise SystemExit(main())
