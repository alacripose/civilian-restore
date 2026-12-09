# Devkit shell faults

Two faults ended runs on 2026-12-01.

Both now have a guard and a rule.

## A backslash in a kit argument kills the run

A kit argument travels as JSON through the shell.

A pair of backslash characters collapses to one before `json.loads` reads it.

That invalidates the escape and the run dies before any call leaves the kit.

Observed: `json.decoder.JSONDecodeError: Invalid escape: line 1 column 22`.

No task id was issued, so nothing ran, and.

The work looked like it had been attempted.

Rule: write every path and cwd with forward slashes, for example `F:/Documents/project`.

Never pass the Windows form.

The preflight in `popit-shell/runlogs/driver/call.py` parses the argument first.

It refuses a malformed one as `kit-arg-backslash` when the error names an escape and the text carries a backslash.

It names the cause and this file.

Any other parse failure is refused as `kit-arg-json`.

## An unknown terminal outcome is not a result

The desktop terminal can lose the answer to a command.

The message is: `Local operation outcome is unknown`.

Rule: never treat it as done and never replay it blind.

Read the target artifact through the kit, read the kit task list, record both receipts, then.

Retry once.

Observed: the prose audit looked like it ran.

`inventory.json` returned `path-absent` and the task list held no matching `shell.exec`, so.

The act never dispatched.

## What a receipt must carry

Name the task id, the call digest and the artifact digest.

A 200 response, a green console line or a prose claim is not evidence.

## Related records

- `civilian-restore/logs/authority/2026-12-01-work-outside-devkit-buffy-3.jsonl`
- `civilian-restore/logs/authority/2026-12-01-shell-escape-collapse-and-unknown-outcome.jsonl`
- `civilian-restore/logs/authority/2026-12-01-read-aloud-fundamental-installed.jsonl`
