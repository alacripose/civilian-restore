# Handoff: mission continues from the Debian machine's Freebuff Desktop

Written 2026-11-30.

The Windows Freebuff window was closed.

the work moves to the app on the physical

Debian host (`cua-driver`, LXQt on `:0`, 1024x768).

## What is already true on that machine

- `cua-driver.service` is active on `127.0.0.1:8765`, and the host display adapter

`/opt/cua-driver/tools/host_display.py` is dispatched from `SandboxExecutor.execute`.
- The registry now also declares `input.wheel` and an optional `button` on `input.pointer`

(owner-approved), so a sidebar longer than the screen and a right-click menu are reachable through

the driver.
- `window.focus` returns **ok** with observed activation (`focused` and `_NET_ACTIVE_WINDOW` both

equal the target).

The app has two windows: the input window takes acts, the outer

`Freebuff Desktop` window refuses (`display-adapter-refused`) and that refusal is a measured

limitation, not a blocker.
- Driver receipts are rows in `/var/lib/agent/journal/calls.jsonl`. captures are in

`/var/lib/agent/captures/`.

Nothing in this family is carried by the VNC viewer.

## What is not done

- **Correction, owner-named:** the earlier `desktop-session-signed-out` reading is **withdrawn**. The

app was in **Chat mode**, not Code mode.

Clicking the Code tab through the driver

(`handoff-03-codemode`) brought the Projects sidebar back: `civilian-restore`, `Untitled`,

`deadlock-model-forge` and the open thread `Civilian Restore Popit-Shell Task`

(`artifacts/renders/handoff-03.png`).

The orchestrator's `401` on `/api/account` and `/api/health`

and the empty auth-file listing are real, but they do not mean signed out.

Recorded as

`session-mode-misread-withdrawn` in `popit-shell/artifacts/handoffs/2026-11-30-debian-freebuff.json`.
- The 11 projects are `location: cloud` in `state.json` for account

`d4b8ea3a-69ec-4469-a594-544ce07ae801`.

they appear in Code mode once the app has loaded them.
- The project/thread inventory is partial: `civilian-restore` (2 rows, one of them a draft created by

`inv-06-openproj`), `Untitled`, `deadlock-model-forge` (4 rows) are transcribed from captures

`inv-01`, `inv-04`, `inv-06`.

the other 8 projects have no capture.

## Delivered into the running session

2026-11-30 08:35.

The brief was typed into the civilian-restore session's own composer in Code mode and

submitted, through the driver: `send-handoff-click` (678,607) → `send-handoff-type` →

`send-handoff-enter` (Return), with captures `send-handoff-00/01/02.png`.

The app shows it as a queued

item under the composer, the session was mid-turn (`Working for 52s`), so.

It enters the session when

that turn ends.

`send-handoff-focus` refused with `display-adapter-refused` because the window id belonged

to an earlier launch.

the pointer and key acts carry their own receipts.

Receipt:

`popit-shell/artifacts/handoffs/2026-11-30-debian-freebuff-message.json`.

ledger row

`handoff-message-queued`.

Three messages now sit in that session's queue, in this order: the corrected brief

(`blake3:4ff960de…`), an ordering note (`blake3:acc5fb55…`) saying the card after it is superseded, and

the original wrong brief (`blake3:ad17a33f…`), which the note marks.

Ledger rows:

`handoff-brief-superseded`, `handoff-message-corrected`, `handoff-ordering-note`.

**That first brief was wrong.** It said "16 thread rows, each backed by a

walk capture".

The inventory has **15** transcribed rows plus **1** placeholder for deadlock-model-forge's

`Show more`, and two rows are backed by earlier `inv-` captures, not `walk-`.

The correction is rendered

by `popit-shell/tools/handoff_brief.py` straight from the inventory JSON, so its numbers cannot drift, 

and was sent the same way (`correction-*` call ids).

Ledger rows: `handoff-brief-superseded` (retraction)

and `handoff-message-corrected`.

## Next acts on the Debian machine, in order

1.

**Stay in Code mode.** Chat mode shows no projects and looks like a fresh install.

that misread cost

a withdrawn claim.

Code mode at (228,23) restores the Projects sidebar.

2.

Drive the sidebar with `input.wheel` (scroll) and `input.pointer` (left click.

`button: 3` for a

context menu), capturing after every act with `screen.capture` and keeping the call id.

3.

For each project.

Expand it, capture its thread list, open the archived view (or the thread's

context menu) and unarchive any archived thread through the UI, capturing before and after.

4.

Rebuild the inventory with `python probes/freebuff_project_inventory.py` and reconcile its project

and thread counts against the app's own list.

## Commands that stay useful

```bash
# the driver wire, on the host
curl -s -X POST http://127.0.0.1:8765/v1/tasks -H "authorization: Bearer $TOKEN" \
 -H 'content-type: application/json' \
 -d '{"call_id":"x-1","tool":"window.list","task":{"filter":"Freebuff"}}'
```

The viewer, for watching only:

```powershell
ssh -N -L 5900:127.0.0.1:5900 -i id_ed25519 root@192.168.0.15
& "C:\Program Files\RealVNC\VNC Viewer\vncviewer.exe" -PasswordFile view.pass 127.0.0.1::5900
```
