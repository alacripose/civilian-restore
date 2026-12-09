# Civilian work does not depend on the game's server state, 2026-11-29

Owner line, verbatim.

"the game is not the blocker for civilian work and the civilians are not supposed to depend on deadlock's server state for work".

## What was wrong

`probes/family_project_audit.py` listed `engine` among `STAGE_REQUIRED`.

The stage class for the game engine is `failed-by-name` whenever the engine answers no A2S query, and.

A required class that fails makes the whole stage `not-held`.

So the acceptance instrument itself reported the game server as a blocker on civilian readiness, and.

No amount of civilian work could move the stage while deadlock's engine was down.

That is the dependency the owner names, in the one place it actually lived.

## What changed

- `engine` is no longer in `STAGE_REQUIRED`. It is in `STAGE_ADVISORY = ("engine",)` and its class carries `advisory: true, gating: false` plus the owner's basis sentence.
- `stage_state` and the refusal text are computed from `STAGE_REQUIRED` alone, so the game can be down without the stage becoming un-holdable for a game reason.
- `write_stage` emits `advisory_classes` next to `classes`, so the game's measured state is still recorded and still visible. it simply cannot gate.
- The class now reads `state_now` (the receipt state) when present, so it reports the engine as ABSENT rather than SATISFIED on the strength of a stale 21:42Z measurement. `probes/stages/a-engine-tunnel-session.input.json` records `state_now: ABSENT`, `latest_receipt: sha256:2a6804797d551e633581a40a590d85d4fc2c3ed6a69a565800878424f6dae23e`, and `gating: false`.

## The commons is already independent, and that is measured

The driver's civilian autonomy surface shares no code with the Deadlock executors.

`cua_loop.py` references no game path, engine port or session.

Reading the live loop while.

The engine is down (`/v1/state`, token read inside the host script and never printed):

```
{"ok": true, "documents": 6878, "corpus": "sha256:761572f95fde9...",
 "autonomy_state": null, "tick": 59431, "wish_index": 59472, "next_wish_in_s": 0}
{"axis_state": null, "format": "civilian.ticket/1", "axis_count": 9}
engine_listeners=0
```

The civilians are at tick 59431 with a wish issued on the current tick (`next_wish_in_s.

0`) while.

`ss -lun` shows 0 listeners on the engine's UDP port 27115 and no `deadlock.exe` process exists.

The engine's own receipt in the same ledger is ABSENT (`sha256:2a680479…`), so.

This is civilian work with the game down, not a game measurement.

## The stage, after the change

`stage --stage-input probes/stages/a-engine-tunnel-session.input.json`, twice:

```
run1 not-held blake3:c42c07501ba50bc409b70d491a8f3f3cb6a7335ecc1f29e4c243a98ca177cbe2 ['popit-issue-1', 'settings-package', 'ui-audit-and-launch']
stable True
on-disk blake3:c42c07501ba50bc409b70d491a8f3f3cb6a7335ecc1f29e4c243a98ca177cbe2 match True
engine class failed-by-name gating False advisory failed-by-name
engine in failed False
```

The digest moved from `blake3:64f373a3…` to this value because.

The stage digest covers `civilian-restore-conventions`, whose `kept_probes` list is the `probes/*.md` directory listing, and.

This file joined it.

Content edits to an existing probe cannot move it.

only adding or removing a probe does.

The refusal names only civilian classes now.

`popit-issue-1` (R3, R4, R5, R6, R8, R9), `settings-package`, `ui-audit-and-launch`.

The stage state `a-engine-tunnel-session=not-held` is also the row in the exhaustive sweep `probes/sweep.json` digest `blake3:106a472cacf8`.

that stage remains not-held, and.

It is now not-held only for civilian reasons.

## Where the value stands now

The render above was true when written.

After the 2026-11-30 account joined the prose ledger the stage answers `blake3:1b0a2ca29ce26b21035af963adba802cb48828cb05f70b13cbf2b5892bde4baa` for the same input and the same failed classes.

see `docs/session-work-account-2026-11-30.md`.

## What this does not do

It does not close the engine act, does not upgrade the engine receipt, and.

Does not touch the engine A2S probe or the client's video settings.

The engine remains ABSENT and recorded.

It does not claim the six stage-A act receipts are a game-side success.

`cua-receipt` stays satisfied because.

Each act, including the ABSENT engine act, carries a real receipt row.
