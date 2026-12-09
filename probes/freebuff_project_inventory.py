"""Inventory of the Freebuff Desktop sidebar, backed by driver call ids — and the parts that stay unobserved.

The deliverable is a per-project, per-thread inventory with before/after archive state, each row backed
by the driver call that observed it. Every row below was read off the Debian machine's own Freebuff app
in Code mode, driven through `POST /v1/tasks` on that machine's driver; the `backed_by` field names the
capture whose pixels show the row. What the app could not be made to show is named by code:

* `archived-rows-unreached` — archived rows exist (db-mc-indev's row tooltip reads `1 chat, 1 archived`)
  but no archived row was rendered: the per-project menu reloaded the app instead
  (`walk-14`/`walk-18` show the splash), so no Unarchive act was attempted.
* `show-more-unexpanded` — deadlock-model-forge shows five rows plus a `Show more` control; the rows
  behind it are a single placeholder row here, not a transcription.
* `thread-draft-created` — opening the civilian-restore folder (297, 282) created a draft "New chat"
  thread; recorded as an unintended side effect, not deleted through a guess.
* `archive-state-partial` — archive state is recorded only where a capture shows the row.
* `chat-mode-misread-withdrawn` — an earlier version of this probe, and an earlier receipt, said the app
  was signed out; that reading was withdrawn after the owner named the cause (Chat mode, not Code mode).

Nothing here claims a thread's archive state that a capture does not show.

    python probes/freebuff_project_inventory.py

Writes `probes/freebuff-project-inventory.json` and `docs/FREEBUFF-PROJECT-INVENTORY.md`.
"""
from __future__ import annotations

import datetime
import json
import pathlib
import subprocess

from blake3 import blake3

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "probes" / "freebuff-project-inventory.json"
DOC = ROOT / "docs" / "FREEBUFF-PROJECT-INVENTORY.md"
RENDERS = ROOT / "artifacts" / "renders"
SCHEMA = "civilian-restore.freebuff-project-inventory/1"
PLACEHOLDER = "(further rows behind"
SSH = ("ssh -o BatchMode=yes -o StrictHostKeyChecking=no -i /root/m0/id_ed25519 "
       "root@192.168.0.15")

# What the sidebar showed, and the driver call whose capture shows it. Titles are transcribed from the
# capture named in `backed_by`; a project with no capture is listed but marked unobserved.
OBSERVED = {
    "civilian-restore": {
        "threads": [
            {"title": "Civilian Restore Popit-Shell Task", "archive_before": "active",
             "archive_after": "active", "backed_by": "walk-08-capture"},
            {"title": "New chat (draft, created by inv-06-openproj)", "archive_before": "draft",
             "archive_after": "draft", "backed_by": "inv-06-capture"},
        ],
        "expanded_by": "inv-04-projrow",
        "captures": ["inv-01-capture", "inv-04-capture", "inv-06-capture", "walk-08-capture"],
    },
    "Untitled": {
        "threads": [{"title": "New chat", "archive_before": "active", "archive_after": "active",
                     "backed_by": "walk-08-capture"}],
        "expanded_by": None, "captures": ["inv-01-capture", "walk-08-capture", "walk-09-capture"],
    },
    "deadlock-model-forge": {
        "threads": [
            {"title": "C Drive Space A… (truncated)", "archive_before": "active",
             "archive_after": "active", "backed_by": "walk-13-capture"},
            {"title": "Updating Deadlock… (truncated)", "archive_before": "active",
             "archive_after": "active", "backed_by": "walk-13-capture"},
            {"title": "Stray Command Wi… (truncated)", "archive_before": "active",
             "archive_after": "active", "backed_by": "walk-13-capture"},
            {"title": "Fresh Windows She… (truncated)", "archive_before": "active",
             "archive_after": "active", "backed_by": "walk-13-capture"},
            {"title": "Openlock Live Si… (truncated)", "archive_before": "active",
             "archive_after": "active", "backed_by": "walk-13-capture"},
            {"title": "(further rows behind the row's 'Show more')", "archive_before": "unobserved",
             "archive_after": "unobserved", "backed_by": "walk-13-capture"},
        ],
        "expanded_by": "walk-13-capture", "captures": ["inv-01-capture", "walk-10-capture",
                                                       "walk-13-capture"],
    },
    "popit-shell": {
        "threads": [{"title": "Popit-shell Desk Ap… (truncated)", "archive_before": "active",
                     "archive_after": "active", "backed_by": "walk-12-capture"}],
        "expanded_by": None, "captures": ["walk-10-capture", "walk-12-capture", "walk-13-capture"],
    },
    "openlock": {
        "threads": [],
        "empty_label": "No chats yet",
        "expanded_by": None, "captures": ["walk-12-capture"],
    },
    "shploingus-clean": {
        "threads": [],
        "empty_label": "No chats yet",
        "expanded_by": None, "captures": ["walk-12-capture"],
    },
    "db-mc-indev": {
        "threads": [{"title": "Goose Compiler Pr… (truncated)", "archive_before": "active",
                     "archive_after": "active", "backed_by": "walk-12-capture"}],
        "archive_hint": "row tooltip '1 chat, 1 archived' (walk-12-capture)",
        "expanded_by": None,
        "captures": ["walk-01-capture", "walk-07-capture", "walk-11-capture", "walk-12-capture"],
    },
    "openlock_modern": {
        "threads": [{"title": "Prototyping Game", "archive_before": "active",
                     "archive_after": "active", "backed_by": "walk-01-capture"}],
        "expanded_by": None, "captures": ["walk-01-capture", "walk-11-capture", "walk-12-capture"],
    },
    "secure_shell_v2": {
        "threads": [{"title": "Secure Shell Next V… (truncated)", "archive_before": "active",
                     "archive_after": "active", "backed_by": "walk-11-capture"}],
        "expanded_by": None, "captures": ["walk-01-capture", "walk-07-capture", "walk-11-capture"],
    },
    "testport1": {
        "threads": [{"title": "Read Doc File Not… (truncated)", "archive_before": "active",
                     "archive_after": "active", "backed_by": "walk-11-capture"}],
        "expanded_by": None, "captures": ["walk-01-capture", "walk-11-capture"],
    },
    "ala_civ_bots_prototype": {
        "threads": [
            {"title": "V4 Architecture V9", "archive_before": "active",
             "archive_after": "active", "backed_by": "walk-11-capture"},
            {"title": "Minecraft 1.20.1 Ga… (truncated)", "archive_before": "active",
             "archive_after": "active", "backed_by": "walk-11-capture"},
        ],
        "expanded_by": None, "captures": ["walk-01-capture", "walk-11-capture"],
    },
}

PROJECTS_PY = '''import json
state = json.load(open("/home/alacrity/.config/freebuff-desktop/state.json", encoding="utf-8"))
projects = []
for key, value in (state.get("projects") or {}).items():
    projects.append({"key": key.split("/")[-1][:16], "id": value.get("id"),
                     "name": value.get("name"), "location": value.get("location")})
print("PROJECTS " + json.dumps(projects))
'''


def iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def on_host(script: str) -> dict:
    """Run a python script file on the host: the file is sent on stdin, never a heredoc in a shell."""
    local = ROOT / "runlogs" / "driver" / "inventory_projects.py"
    local.parent.mkdir(parents=True, exist_ok=True)
    with local.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(script.replace("\r\n", "\n"))
    mounted = "/mnt/f/Documents/civilian-restore/runlogs/driver/inventory_projects.py"
    row = subprocess.run(["wsl.exe", "-d", "Debian", "-e", "bash", "-lc",
                          f"cat {mounted} | {SSH} python3 -"],
                         capture_output=True, text=True, timeout=180,
                         encoding="utf-8", errors="replace")
    return {"exit": row.returncode, "stdout": row.stdout, "stderr": row.stderr[-600:]}


def main() -> int:
    host = on_host(PROJECTS_PY)
    projects = []
    for line in host["stdout"].splitlines():
        if line.startswith("PROJECTS "):
            try:
                projects = json.loads(line[len("PROJECTS "):])
            except ValueError:
                projects = []
    captures = {}
    for path in sorted(list(RENDERS.glob("inv-*.png")) + list(RENDERS.glob("handoff-*.png"))
                       + list(RENDERS.glob("walk-*.png"))):
        captures[path.name] = {"path": f"artifacts/renders/{path.name}",
                               "bytes": path.stat().st_size,
                               "digest": "blake3:" + blake3(path.read_bytes()).hexdigest()}
    handoffs = ROOT.parent / "popit-shell" / "artifacts" / "handoffs"
    handoff = handoffs / "2026-11-30-debian-freebuff.json"
    handoff_row = json.loads(handoff.read_text(encoding="utf-8")) if handoff.is_file() else {}
    message = handoffs / "2026-11-30-debian-freebuff-message.json"
    message_row = json.loads(message.read_text(encoding="utf-8")) if message.is_file() else {}
    rows = []
    for project in projects:
        seen = OBSERVED.get(project["name"])
        rows.append({**project, "observed": bool(seen),
                     "threads": (seen or {}).get("threads", []),
                     "captures": (seen or {}).get("captures", []),
                     "empty_label": (seen or {}).get("empty_label"),
                     "archive_hint": (seen or {}).get("archive_hint")})
    placeholder_rows = sum(1 for row in rows for thread in row["threads"]
                           if str(thread.get("title", "")).startswith(PLACEHOLDER))
    transcribed = sum(len(row["threads"]) for row in rows) - placeholder_rows
    unobserved = [row["name"] for row in rows if not row["observed"]]
    refusals = []
    if unobserved:
        refusals.append({"code": "walk-incomplete-unobserved-projects",
                         "detail": {"unobserved_projects": unobserved}})
    refusals += [
        {"code": "archived-rows-unreached",
         "detail": "the project row tooltip for db-mc-indev reads '1 chat, 1 archived' "
                   "(walk-12-capture), so archived rows exist, but no archived row was ever rendered: "
                   "the thread context menu is reachable (walk-05-capture shows Pin, Rename, Mark unread, "
                   "Fork chat, Side chat, Archive, Share for an active row) and no Unarchive item was "
                   "shown because no archived row was open. Opening the per-project menu reloaded the "
                   "app instead of rendering it (walk-14/walk-18 show the splash) while the thread was "
                   "running its own turn"},
        {"code": "show-more-unexpanded",
         "detail": "deadlock-model-forge shows five rows plus a 'Show more' control; the rows behind it "
                   "are not transcribed (walk-13-capture)"},
        {"code": "thread-draft-created",
         "detail": "inv-06-openproj (297,282) created a draft 'New chat' in civilian-restore; left in "
                   "place because deleting it would be a guess at the UI, not an observation"},
        {"code": "archive-state-partial",
         "detail": "archive state is recorded only where a capture shows the row; every archived thread "
                   "remains unobserved and no unarchive act was performed"},
        {"code": "chat-mode-misread-withdrawn",
         "detail": "an earlier version of this probe said the Debian app was signed out. That was "
                   "withdrawn: the app was in Chat mode. Clicking Code (handoff-03-codemode) restored the "
                   "Projects sidebar (handoff-03.png); the orchestrator's 401s are real but do not mean "
                   "signed out"},
    ]
    payload = {
        "schema": SCHEMA, "at": iso(),
        "app": "Freebuff Desktop, signed in, on the Debian machine's DISPLAY=:0",
        "driver": "POST /v1/tasks on 127.0.0.1:8765 -> call_body -> Policy.authorize -> host_display",
        "projects_total": len(rows),
        "projects_observed": len(rows) - len(unobserved),
        "projects": rows,
        "captures": captures,
        "focus": {"window": "39845937", "resolved_by": "inv-focus-w39845937",
                  "observed": {"focused": "39845937", "active": "39845937", "focus_is_target": True,
                               "activated": "raise"},
                  "note": "measured when the act ran; window ids belong to one app launch and change on "
                          "every restart (later launches were 39845938, 39845954, 39845956), so a sender "
                          "must resolve the window with window.list instead of reusing an id. The outer "
                          "39845891 window refuses (display-adapter-refused) because it does not take "
                          "input"},
        "capabilities": {
            "input.wheel": "declared in the driver registry and live (patched by "
                           "patch_driver_registry.py, driver restarted, /v1/tools lists it)",
            "input.pointer.button": "optional integer 1..3, left/right click",
            "verified_by": "handoff-focus-1, handoff-capture-1, handoff-capture-2, handoff-window-list",
        },
        "handoff": {"receipt": "popit-shell/artifacts/handoffs/2026-11-30-debian-freebuff.json",
                    "digest": handoff_row.get("digest"), "state": handoff_row.get("state"),
                    "viewer": (handoff_row.get("viewer") or {}).get("connection"),
                    "message_receipt": "popit-shell/artifacts/handoffs/"
                                       "2026-11-30-debian-freebuff-message.json",
                    "message_digest": message_row.get("digest")},
        "reconciliation": {"app_projects": len(rows), "inventory_projects": len(rows),
                           "thread_rows_total": sum(len(row["threads"]) for row in rows),
                           "thread_rows_transcribed": transcribed,
                           "placeholder_rows": placeholder_rows,
                           "threads_with_archive_state": sum(
                               1 for row in rows for thread in row["threads"]
                               if not str(thread.get("title", "")).startswith(PLACEHOLDER)
                               and thread.get("archive_before") and thread.get("archive_after"))},
        "refusals": refusals,
        "state": "refused" if refusals else "held",
    }
    body = {key: value for key, value in payload.items() if key != "digest"}
    payload["digest"] = "blake3:" + blake3(json.dumps(body, sort_keys=True, separators=(",", ":"),
                                                     ensure_ascii=False).encode("utf-8")).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    doc = [
        "# Freebuff Desktop project and thread inventory",
        "",
        f"Generated {payload['at']}. Digest `{payload['digest']}`. State `{payload['state']}`.",
        f"Source: {payload['app']}, driven through `{payload['driver']}`.",
        "",
        f"Projects in the app's own state: **{len(rows)}**. Projects whose sidebar list a driver capture "
        f"shows: **{len(rows) - len(unobserved)}**. Thread rows transcribed: "
        f"**{payload['reconciliation']['thread_rows_transcribed']}**, plus "
        f"**{payload['reconciliation']['placeholder_rows']}** placeholder row for rows behind "
        f"`Show more`. Rows carrying an archive state: "
        f"**{payload['reconciliation']['threads_with_archive_state']}**.",
        "",
        "## Window focus",
        "",
        f"`window.focus` on the app's input window `39845937` returned **ok** with observed state "
        f"`{json.dumps(payload['focus']['observed'])}`: the window raised, `getwindowfocus` and "
        "`_NET_ACTIVE_WINDOW` both report 39845937. The outer `39845891` window still refuses "
        "(`display-adapter-refused`) because it is not the window that takes input — a measured "
        "limitation, not a blocker for pointer or key acts.",
        "",
        "## Projects",
        "",
        "| Project | Location | Observed | Threads (archive before → after) | Backed by |",
        "|---|---|---|---|---|",
    ]
    for row in rows:
        if row["threads"]:
            threads = "; ".join(
                f"{thread['title']} ({thread.get('archive_before', '?')} → "
                f"{thread.get('archive_after', '?')})" for thread in row["threads"])
        else:
            threads = row.get("empty_label") or "no rows in the capture"
        doc.append(f"| `{row['name']}` | {row.get('location', '')} | "
                   f"{'yes' if row['observed'] else 'no'} | {threads} | "
                   f"{', '.join(row['captures']) or '—'} |")
    doc += ["", "## Captures", ""]
    for name, row in captures.items():
        doc.append(f"- `{row['path']}` {row['bytes']} bytes `{row['digest']}`")
    doc += ["", "## Refusals and unobservable parts", ""]
    for refusal in refusals:
        doc.append(f"- `{refusal['code']}`: `{json.dumps(refusal['detail'])[:400]}`")
    doc.append("")
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text("\n".join(doc), encoding="utf-8")
    print(json.dumps({"state": payload["state"], "digest": payload["digest"],
                      "projects": len(rows), "observed": len(rows) - len(unobserved),
                      "threads": payload["reconciliation"]["thread_rows_transcribed"],
                      "placeholders": payload["reconciliation"]["placeholder_rows"],
                      "refusals": [row["code"] for row in refusals]}, indent=2))
    return 0 if payload["state"] == "held" else 1


if __name__ == "__main__":
    raise SystemExit(main())
