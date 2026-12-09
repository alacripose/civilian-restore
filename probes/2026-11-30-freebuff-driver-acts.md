# Freebuff Desktop driven by the driver, not watched

Generated 2026-11-30T07:23:25+00:00.

Digest `blake3:7ce2d52b7d07b28ed15cbeabf6c86f636c3b1592f29005c1126e5894c817d401`.

State `held`.

Route: `POST /v1/tasks on 127.0.0.1:8765 -> call_body -> Policy.authorize -> host_display`.

Viewer role: observation only.

A VNC viewer never carries an act and never appears in a receipt.

- Adapter files: 2. simulated fallbacks left in the surface: 1.
- Held calls (9): deliverable-window-list-2, deliverable-window-list-3, deliverable-screen-capture-1, deliverable-pointer-1, deliverable-capture-2, deliverable-capture-3, deliverable-window-list-4, deliverable-key-1, deliverable-capture-4.
- Refused calls: {"deliverable-window-focus-1": {"status": "refused", "code": "display-adapter-refused", "tool": "window.focus", "task_id": "task-0018", "evidence_ref": "call:deliverable-window-focus-1", "executions": 0, "result_digest": null, "detail": "x-tool-unavailable: Command '['xdotool', 'windowactivate', '--sync', '469']' timed out after 8.0 seconds", "at": "2026-11-30T07:20:38+00:00"}, "deliverable-focus-.
- Live window.list: {"call_id": "deliverable-window-list-final", "task_id": "task-0025", "status": "ok", "code": "ok"} (4 windows).

## Captures (driver-produced, digest re-checked on disk)

- `deliverable-1.png` 326514 bytes sha256:d0b7173c57699b67… copied `artifacts/renders/driver-capture-1.png` match=True
- `deliverable-2.png` 326387 bytes sha256:8e14864a0eb0d0a8… copied `artifacts/renders/driver-capture-2.png` match=True
- `deliverable-3.png` 241985 bytes sha256:5a96e872c5d63ec8… copied `artifacts/renders/driver-capture-3.png` match=True
- `deliverable-4.png` 241174 bytes sha256:466c36eed443e846… copied `artifacts/renders/driver-capture-4.png` match=True

## Receipts

- `deliverable-window-list-2` ok `ok` task `task-0016` evidence `call:deliverable-window-list-2`
- `deliverable-window-list-3` ok `ok` task `task-0017` evidence `call:deliverable-window-list-3`
- `deliverable-window-focus-1` refused `display-adapter-refused` task `task-0018` evidence `call:deliverable-window-focus-1`, x-tool-unavailable: Command '['xdotool', 'windowactivate', '--sync', '469']' timed out after 8.0 seconds
- `deliverable-screen-capture-1` ok `ok` task `task-0019` evidence `call:deliverable-screen-capture-1`
- `deliverable-focus-2` refused `display-adapter-refused` task `task-0021` evidence `call:deliverable-focus-2`, x-tool-failed: 
- `deliverable-pointer-1` ok `ok` task `task-0022` evidence `call:deliverable-pointer-1`
- `deliverable-capture-2` ok `ok` task `task-0023` evidence `call:deliverable-capture-2`
- `deliverable-capture-3` ok `ok` task `task-0024` evidence `call:deliverable-capture-3`
- `deliverable-window-list-4` ok `ok` task `task-0020` evidence `call:deliverable-window-list-4`
- `deliverable-focus-3` refused `display-adapter-refused` task `task-0026` evidence `call:deliverable-focus-3`, x-tool-failed: 
- `deliverable-key-1` ok `ok` task `task-0027` evidence `call:deliverable-key-1`
- `deliverable-capture-4` ok `ok` task `task-0028` evidence `call:deliverable-capture-4`

## Refusals

- none
