# 2026-11-29 game-learning audit probe

## What ran

```text
python probes/game_learning_audit.py report --checker <checker>
python probes/game_learning_audit.py probe
python tools/check_all.py --config.civilian-check.json
```

The report command wrote `runlogs/game-learning-audit.json` and `docs/GAME-LEARNING-AUDIT.md`.

## Held readings

| Reading | State | Detail |
|---|---|---|
| inventory | present | 15 integration rows, 12 required layers, 0 missing |
| cleanliness | clean | 0 prose findings |
| freshness | current | integration file changed in the run window |
| driver | disconnected | no game-episode Axis action and no game Mongo collection |
| hygiene | clean | 0 absolute paths and 0 credential-like strings |
| episodes | absent | no real episode export supplied |

The Popit probe passed 6 of 6 surface checks.

`data-popit="game-learning-audit"`, the reading, metric and source tables, the report schema, and the named-refusal list.

## Source corrections recorded

- `shploingus-clean` at `4681e1808eeaaab16359779df3724999807c9f2f` carries `clean-room/src/laya.rs` and `clean-room/src/von.rs`.
- The `laya-cua-agent` working tree has no Git revision. Its `agent/laya_brain.py` call site is Laya-only. Its code contains no Deadlock caller.
- `<home>/Documents/von` contains `server.jar` and a world. It is a Minecraft server, not the Von classifier.
- `deadlock-model-forge` at `3675b791c865d6685cadd35aab8ed993915dd018` carries the probe convention and a heredoc audit. This tree does not yet enforce that no-heredoc rule.
- `secure_shell_v2` at `e401698344b417877bb6b905fce5104d5175d747` names the `packages` collection only. No `game_episodes`, `game_measurements` or `game_lessons` collection exists.
- The Axis checkout at `6191703720de610d105c923f1613ec58464a6273` has tickets, drivers and receipts, but no `game_episodes` action.

## Named refusals

- `axis-game-ticket-absent`
- `deadlock-cua-caller-absent`
- `episode-export-absent`
- `game-collection-absent`
- `von-cua-link-absent`
- `von-server-not-classifier`
- `heredoc-enforcement-absent`

## Fixture checks, not measurements

I used a local labelled fixture at `runlogs/game-learning-valid.jsonl` with one synthetic episode.

The audit read it as valid and produced `task_success=1.0`, a Laya Brier score of 0.09, and.

A Von Brier score of 0.16.

These numbers describe the fixture only.

They are not a Deadlock result, a resident result or a learning gain.

The planner produced one episode plan, eight measurement plans and one lesson plan.

Every document stayed `planned-not-admitted`, and its Mongo target is `secure_shell`:

| Collection | Planned documents |
|---|---|
| `game_episodes` | 1 |
| `game_measurements` | 8, including per-episode and summary rows |
| `game_lessons` | 1 |

A malformed fixture was refused with `schema-invalid`.

The plan was refused with `episode-export-absent` when no export was supplied.

## Limits

No Mongo database was opened.

No Axis ticket was issued.

No CUA driver ran.

No Deadlock client was controlled.

No live episode was observed and no admission receipt exists.

The planner is an implementation of the document and measurement contract, not proof of a working store.

The owning implementation is `secure_shell_v2` for the Axis-guarded game collections and the CUA body project for a Deadlock driver.

This repository records those gaps rather than creating a second Axis, Mongo store or CUA workforce.

## Storage-path pass, same day

`secure_shell_v2` now carries `impl/game/admission.py`.

It declares `game_episodes`, `game_measurements` and `game_lessons`, creates the five indexes from §5 of the contract, requests a `game-admit` ticket from the Axis, presents the canonical plan manifest, requires a receipt with `digestState.

Read` and a matching recomputed digest, stamps the receipt, recomputes the stored digest and reads the document back.

A document offered without a receipt is refused before the store is touched.

`tests/game/run_cases.py` ran 12 cases with 0 failed against a fake receipt and an in-memory handle.

The cases cover the five indexes, collection and identity checks, a pre-stamped receipt, a plan-digest mismatch, a duplicate identity, an unread receipt, a receipt naming another manifest, admission and duplicate admission, tampered readback, different bytes under one identity, and.

Idempotent index creation.

The planner now emits full store documents instead of nested plan artifacts, and.

Adds a `plan_digest` over the sorted manifest of `(collection, document_id, digest)`.

`tools/check_all.py` added `game-learning-plan`.

One valid fixture produced 10 documents across all three collections, every digest recomputed, and.

A fixture with `postcondition.passed` set to a string was refused with `schema-invalid` and emitted no documents.

`python probes/game_learning_audit.py report` held with six refusals after this change, and.

The Popit probe passed 6 of 6 checks.

`python tools/check_all.py --config.civilian-check.json` passed 9 of 9 checks.

No Mongo database was opened, no Axis ticket was issued and no real episode was admitted.

The source read also found `laya-cua-agent/agent/deadlock.py`, which the earlier pass did not record.

It is a Deadlock window adapter.

It finds `deadlock.exe` by pid, captures PNG frames with BLAKE3, classifies menu, loading and in-game from measured features, and.

Refuses key holds and pointer look because `cua-driver` exposes neither actuator.

No importer, loop caller, Axis ticket, live capture or independent postcondition reaches it.

The earlier sentence that no Deadlock CUA body was found is superseded by this paragraph.

the adapter is present and disconnected, and.

The checkout still has no Git revision.

### Refusals after the storage-path pass

- `admission-receipt-absent`
- `deadlock-body-caller-absent`
- `deadlock-cua-caller-absent`
- `episode-export-absent`
- `heredoc-enforcement-absent`
- `von-cua-link-absent`
- `von-server-not-classifier`

### What this pass did not establish

The receipt and the store write are tested against a fake Axis and an in-memory handle, not against the Debian host.

The five indexes have not been created on a live `mongod`.

No real episode export exists.

The Deadlock adapter has not run against a live window in this pass, and.

Its scene thresholds are provisional.

These are the remaining evidence gaps, not passes.

## Live store pass, same day

**Owner instruction, verbatim:** "never let the mongo store system get disconnected again so it can finally be a permanent fixture that the family already needs it to be and actually receive updates".

`deploy/install-game-store.sh` installed `secure-shell-game-store.service` on the Debian host.

The unit is enabled, active and restarted on any stop.

It reads the sealed `mongo-uri` credential through `LoadCredentialEncrypted`, creates the three collections and five indexes, admits plans from `/var/lib/secure-shell/game-inbox` under a `game-admit` ticket, and.

Writes a heartbeat under a fresh receipt every 15 seconds.

| Check | Result |
|---|---|
| unit enabled and active | `enabled`, `active` |
| live Mongo ping | `1.0` |
| collections | `game_episodes`, `game_lessons`, `game_measurements`, `game_store_status` |
| indexes | `resident_started`, `game_started`, `ticket_id`, `metric_recorded`, `resident_created` |
| episode counts | 0 episodes, 0 measurements, 0 lessons |
| Axis driver | `game-store`, `cua-node`, capability `game-admit`, `trusted: true` |
| heartbeat | receipt `sha256:` over the manifest, updated every cycle |
| worker tests | `tests/game/run_cases.py` 15 cases, 0 failed |
| campaign checks | `check_all` 10 checks, 0 failed, including `game-store-live` |
| Popit probe | 7 of 7 surface checks, including `store-table` |

The Axis was restarted twice during the pass.

The worker re-registered and re-attested its driver on the next cycle, and.

The heartbeat continued.

the status file crossed the restart with a fresh receipt.

This is the recovery path the unit exists for, not a clean-path claim.

This supersedes three sentences in the previous section.

The five indexes have now been created on the live `mongod`, the receipt and store write have now run against the real Axis and Mongo (for heartbeats, not episodes), and.

The store is no longer only a tested module.

It does not supersede the episode gaps.

No real episode export exists, no episode is admitted, and.

The Deadlock adapter still has no live window run in this pass.

The driver is self-attested.

the Axis is not an independent verifier of the worker.

A heartbeat is not a game measurement, and.

`game_store_status` is an operational collection rather than one of the three contract collections.
