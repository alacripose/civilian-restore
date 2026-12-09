# Issue 1 ingestion receipt

A80 requires the artifact itself, its byte count, its physical line count, its encoding and its digest, plus the intervals that were read.

This record meets that requirement for the owner supplied copy of issue 1.

| Field | Value |
|---|---|
| Source identity | `alacripose/popit-shell` issue 1 |
| Artifact | `httpsgithub.comalacriposepopit-shellissues1.txt` |
| Bytes | 34686 |
| Physical lines | 173 |
| Line endings | 172 CRLF, no bare LF |
| Encoding | UTF-8, 186 non ascii bytes, no NUL |
| SHA-256 | `d62991705d9d3cbc6c0c1eb5b09650e4645dd72712d9befcd5f6496d5aa84963` |
| Line intervals read | 1 to 173, the whole file |
| Omitted or clipped | none |
| Read on | 2026-11-28 |

## What this replaces

An earlier read of the same issue came through a fetched page.

That rendering carried visible ellipses, so.

It was recorded as a rendering and not as a transcript.

This artifact has no ellipses, no clipping and no NUL bytes, and.

It is read end to end.

The earlier limit is superseded here and it is kept in `docs/RESTORE-0001-execution-receipt.md` for history.

## What the complete text adds

A11 is longer in the artifact than the rendering showed.

Its exact words are that nonzero unaccepted hits must show `copy_held`.

It forbids `copy_clean` while any hit is unaccepted.

Inventory completion, reference freshness and driver blocking stay three separate states.

That is a naming requirement, not a preference.

A12 lists the negative tests the ticket expects.

They include heredoc writes, arbitrary temporary source files and direct MCP writes.

They also include un-ticketed process termination, netstat derived PID only lifecycle, masked pipeline exit codes and false CUA receipts.

A70 quotes the measured status as 46 rows, with 13 wired, 7 partial, 1 designed, 24 blocked and 1 owed.

That is the exact vector of `civilian_scope.py` at `9301ee1`.

The module gained eight rows at `23dfd01`, and the pin holds 54 rows at `d02acf3`.

That count is authoritative, and `docs/audit-threads-reading.md` carries the evidence for both.

The evidence section states that the public portal checker source could not be reached through the connected integration.

This unit read that checker on the local disk, so.

The two claims are not the same claim and both are kept.

## Two corrections this text forced on this campaign

The first is the status name.

`probes/dictionary_audit.py` reported `copy-not-clean`.

A11 names the state `copy_held` and forbids `copy_clean` while any unaccepted hit remains.

The probe now emits `copy_held` and it never emits `copy_clean` for a nonzero count.

The second is a defect in this campaign's own verification.

A12 names masked pipeline exit codes as a negative test.

Several readings in this unit piped a command into `tail` before reading `$?`.

That reports the exit of `tail`, not the exit of the check.

The same list names netstat derived PID only lifecycle, and.

One listener reading in this unit used netstat alone.

Both readings are weaker than they were described, and.

Both are repaired from here by capturing the status of the command itself.

## What the complete text does not change

The pins stand.

The live Axis still reports no driver, so `source-edit` and `build` still refuse `driver-unknown`.

The Rev06 supersessions in the audit record still govern their rows.

The count of witnessed layers is still zero.
