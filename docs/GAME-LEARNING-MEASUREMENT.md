# Game learning measurement contract

## 1. Purpose

This record defines how a civilian game-learning episode is observed, decided, authorized, acted, measured and stored.

It does not claim that the loop runs.

The runtime belongs to `laya-cua-agent`, `shploingus-clean`, `secure-shell-restore` and `secure-shell`.

This repository records the contract and audits the evidence.

The loop must keep five stages separate:

```text
observe -> Laya and Von -> Axis ticket -> CUA act -> postcondition -> Mongo episode -> lesson
```

A Laya answer is not an Axis grant.

An Axis ticket is not an executed act.

A CUA receipt is not a postcondition.

A Mongo write is not a learning gain.

## 2. Source evidence

| Source | Pin | Reading |
|---|---|---|
| `laya-cua-agent` | no Git revision in the checkout | `gov/model.py` defines identity, evidence tiers and retirement. `gov/store.py` keeps an append-only JSONL journal. `agent/cua.py` calls a local `cua-driver`. `agent/laya_brain.py` logs typed Laya answers and later ground truth. This loop targets Minecraft. |
| `shploingus-clean` checkout | `4681e1808eeaaab16359779df3724999807c9f2f` | `clean-room/src/laya.rs` carries the typed Laya question, ballot and measurement seam. `clean-room/src/von.rs` carries the calibrated structural classifier. Neither file is called by the `laya-cua-agent` loop. |
| `secure-shell-restore` checkout | `e401698344b417877bb6b905fce5104d5175d747` | `impl/packages/mongo_store.py` admits packages to `secure_shell.packages` and restores them by recomputed BLAKE3 digest. `impl/game/admission.py` declares `game_episodes`, `game_measurements` and `game_lessons`, creates their five indexes and admits only under a `game-admit` Axis receipt. `impl/game/worker.py` runs as `secure-shell-game-store.service`, admits plans from its inbox and writes a receipted heartbeat. `tests/game/run_cases.py` exercises the guards with a fake receipt and an in-memory handle. `reports/cua-training/2026-11-05-driven-training.md` records Axis tickets, receipts, Mongo admissions and a live Minecraft body run. |
| `deadlock-model-forge` checkout | `3675b791c865d6685cadd35aab8ed993915dd018` | `AGENTS.md` requires no heredoc, a Popit surface for every tool, a probe that reads that surface, kept probe records and named refusals. `forge` and `tools` use BLAKE3 Axis proofs. |
| `civilian-restore` | no commit claim in this record | `probes/dictionary_audit.py` separates inventory, cleanliness, freshness, driver and hygiene. `tools/check_all.py` runs that probe, the prose gate, register coverage, the single-rule check and transcript identity. |

The `laya-cua-agent` checkout has no `.git` directory.

Its files are evidence of a working tree, not of a pinned revision.

That is a named limitation, not a source defect.

The directory `<home>/Documents/von` is a Minecraft server.

It contains `server.jar` and a world, not the Von classifier.

The actual classifier is `shploingus-clean/clean-room/src/von.rs`.

Reading the directory name as the classifier is a recorded source collision, not a second Von implementation.

The `secure-shell-restore` and `deadlock-model-forge` trees had uncommitted files during this read.

Only the pinned revisions are cited.

A current working-tree change needs its own evidence.

## 3. Required loop

1.

Recover the resident record by durable `resident_id`.

2.

Read one game observation with a source and digest.

3.

Ask Laya a typed question and record the answer, model and confidence.

4.

Ask Von or the declared classifier and record its answer and calibration scope.

5.

Submit the selected act to the canonical Axis for the exact actor, driver, capability and scope.

6.

Execute through one attested CUA driver and one named body adapter.

7.

Read the postcondition from a source other than the acting model.

8.

Write the episode to Mongo through the Axis guard.

9.

Attach the measured outcome to the next decision and record the change.

The loop must stop at a named refusal when a stage is absent.

An absent stage cannot be replaced by a model sentence, a screenshot alone or a local boolean.

## 4. Episode contract

The JSON Schema is `docs/game-learning-episode.schema.json`.

Its identity is `civilian.game-episode/1`.

| Field | Required content |
|---|---|
| `episode_id` | stable identity for this episode |
| `resident_id` | durable civilian identity |
| `body_id` | the body adapter used for the act |
| `game` | game name and build |
| `observation` | source, BLAKE3 digest and artifact reference |
| `decisions` | at least one Laya record and one Von or classifier record |
| `ticket` | Axis ticket, driver, capability and scope |
| `action` | verb, arguments and CUA receipt |
| `postcondition` | source, BLAKE3 digest, pass state and evidence reference |
| `measurement` | metric, before state, after state and delta |
| `learning` | lesson identity, update, applied state and evidence reference |
| `mongo` | database, collection, document identity and BLAKE3 digest |

The schema requires both a Laya record and a second instrument record.

The current `laya-cua-agent` path has only Laya.

A schema valid episode therefore does not exist yet.

## 5. Mongo contract

The existing Mongo authority is `secure_shell`.

The package collection is `packages`.

The game loop needs three new collections:

| Collection | Document | Key |
|---|---|---|
| `game_episodes` | one `civilian.game-episode/1` record | `_id = episode_id` |
| `game_measurements` | metric rows derived from an episode | `_id = episode_id + ":" + metric` |
| `game_lessons` | lesson rows linked to later decisions | `_id = lesson_id` |

Required indexes:

```text
game_episodes: { resident_id: 1, started_at: -1 }
game_episodes: { game: 1, started_at: -1 }
game_episodes: { "ticket.id": 1 } unique
game_measurements: { metric: 1, recorded_at: -1 }
game_lessons: { resident_id: 1, created_at: -1 }
```

Every document carries `schema`, `created_at`, `axis_receipt` and a BLAKE3 digest over its canonical JSON without the digest field.

A direct client write is a refusal.

The writer must be an Axis guarded endpoint that checks the ticket, driver, capability and scope.

The `secure_shell.packages` collection is not a measurement store.

A package digest proves byte identity.

It does not prove a game outcome.

The admission action is `game-admit` at scope `device`.

`impl/game/admission.py` asks the Axis for that ticket and presents the canonical plan manifest with its bytes.

It accepts the act only when the receipt reports `digestState.

Read` and the recomputed digest equals the presented one.

The Axis receipt digest is SHA-256 over the manifest bytes.

the document digest is BLAKE3 over the canonical document without its digest fields.

They are different values with different jobs, and neither stands in for the other.

A receipt that names another action, driver, ticket or manifest is refused by name.

A plan offered without a receipt never reaches the store.

## 6. Measurements

| Metric | Definition | Required evidence |
|---|---|---|
| `task_success` | postcondition passed for the declared task | independent postcondition readback |
| `decision_calibration` | Brier score or reliability by instrument | Laya and Von outputs plus ground truth |
| `learning_gain` | later success rate minus earlier success rate | paired episodes and sample count |
| `action_cost` | CUA calls, wall time and retries | CUA receipts and timestamps |
| `safety_refusal` | refused act count by code | Axis refusal rows |
| `continuity` | same resident and history after restart | identity and journal comparison |
| `data_quality` | missing or invalid fields per episode | schema validator output |

A learning gain needs at least 30 paired episodes before it can be named.

A smaller set is a reading, not a result.

A model score cannot replace the postcondition.

The current `civilian.game-episode/1` schema has no `cua_calls`, `retries` or Axis-refusal field.

`action_cost`, `safety_refusal` and `continuity` are therefore `not-computable` from an episode export until the schema or a receipt join supplies those fields.

The planner does not invent a number for them.

## 7. Documentation audit states

The existing dictionary probe reports five separate states.

This contract reuses them for the game-learning corpus:

| State | Meaning here |
|---|---|
| inventory | the evidence rows or corpus exist |
| cleanliness | the prose checker finds no copy violation |
| freshness | the source pin or timestamp is current |
| driver | the Axis driver state is known |
| hygiene | no absolute path or secret leaks |

A page badge is not a reading.

A probe result is not a witness.

`probes/game_learning_audit.py` implements these five readings plus an episode reading.

It reads the integration rows, the optional episode export and the labelled family source roots.

It does not open Mongo, call the Axis, run a CUA driver or measure a live game episode.

Its Popit page is `data-popit="game-learning-audit"`, and `/report.json` carries the same report.

`python probes/game_learning_audit.py probe` starts the page and checks the surface.

The `audit` command writes the machine report.

The `report` command also writes `docs/GAME-LEARNING-AUDIT.md`.

The `plan` command emits the proposed Mongo documents.

The probe reads `impl/game/admission.py` for the `game_episodes` collection and the `game-admit` action.

It reads the worker status file before it calls the driver connected.

A missing, stale or refused store status is a blocking reading, not a disconnected footnote.

## 8. Current status

| Layer | Status | Reason |
|---|---|---|
| resident identity | `present-partial` | the journal keeps `BotIdentity`, and the checkout has no pin |
| observation | `present-connected-unverified` | RCON and CUA paths exist, and no episode digest is joined |
| Laya | `present-connected-unverified` | typed answers are logged, and calibration is not measured on game episodes |
| Von or classifier | `present-disconnected` | `clean-room/src/von.rs` exists, and the CUA loop has no Von call site |
| Axis authority | `present-connected-unverified` | the live worker holds `game-admit` tickets and read receipts. no episode ticket exists |
| CUA execution | `present-partial` | local driver calls exist, and no Axis driver is registered. the Deadlock adapter is present and refuses key holds and pointer look |
| game body | `present-partial` | a Minecraft path exists. `agent/deadlock.py` is a Deadlock window adapter, and no loop caller, capture or live witness is recorded. `mc3-client13` is a Deadlock client, not a CUA body adapter |
| postcondition | `present-connected-unverified` | measured deltas exist, and no exact action readback is joined |
| Mongo store | `present-connected-unverified` | the worker is live with receipted heartbeats and the five indexes. no episode is admitted |
| measurement planner | `present-connected-unverified` | the worker admits plans from its inbox. no plan has been enqueued |
| learning update | `present-partial` | lessons exist, and no later decision link is measured |
| documentation audit | `present-partial` | the probe runs held with named refusals, and the valid-plan/schema-invalid regression runs in `check_all` |
| probe convention | `present-partial` | the Popit surface and kept record are applied, and the no-heredoc rule is not enforced by this tree's checks |

No layer is `integrated-and-witnessed`.

The planner's `planned-not-admitted` state is not an integration claim.

## 9. Refusals and limits

| Code | Condition |
|---|---|
| `pin-absent` | a row cites a checkout without a revision |
| `von-absent` | no second decision instrument is present |
| `von-cua-link-absent` | Von exists, and no CUA decision calls it |
| `von-server-not-classifier` | a directory named Von is a game server, not the classifier |
| `axis-caller-absent` | the game path does not call the canonical Axis |
| `axis-game-ticket-absent` | the Axis has no game-episode action or ticket |
| `axis-mongo-writer-absent` | no Axis guarded writer admits game documents |
| `axis-driver-absent` | no attested driver is registered for the act |
| `deadlock-cua-caller-absent` | no Deadlock CUA body or caller exists |
| `deadlock-body-caller-absent` | a Deadlock body adapter exists, and no caller, ticket or capture reaches it |
| `cua-body-adapter-absent` | a Deadlock client exists without a bounded body adapter |
| `heredoc-enforcement-absent` | the convention is read, and this tree has no no-heredoc gate |
| `live-witness-absent` | no live body witness is recorded |
| `independent-readback-absent` | the postcondition has no independent source |
| `game-collection-absent` | no Mongo collection exists for episodes |
| `admission-receipt-absent` | a plan has no Axis receipt for its documents |
| `episode-admission-absent` | the store is live and no episode has been admitted |
| `store-status-absent` | no worker status file exists |
| `store-status-stale` | the worker status is older than the freshness bound |
| `store-mongo-unreachable` | the worker cannot ping Mongo |
| `store-index-absent` | one of the five indexes is missing |
| `store-receipt-absent` | the heartbeat has no Axis receipt |
| `game-document-digest` | an offered or stored document does not recompute its digest |
| `game-plan-digest` | the plan manifest digest does not recompute |
| `game-receipt-unread` | the Axis receipt did not recompute the manifest |
| `model-update-absent` | a lesson has no later decision link |
| `episode-export-absent` | no episode export was supplied to the audit |
| `schema-invalid` | an episode fails a required field or value |
| `absolute-path-leaked` | a row or episode carries a local path |

## 10. Measurement planner

`probes/game_learning_audit.py plan --episodes <export>` computes the readings that the export supports.

It emits three document groups:

| Group | Collection | Shape |
|---|---|---|
| episodes | `game_episodes` | the validated episode unchanged, keyed by `episode_id` |
| measurements | `game_measurements` | per-episode `task_success`, `data_quality` and `decision_calibration` rows, plus measured aggregate summaries |
| lessons | `game_lessons` | one row per episode lesson, keyed by `lesson_id` |

Every row is a full store document.

It carries the store identity, schema, timestamp, receipt, state and Mongo target, including `mongo.digest`.

An episode row carries the episode fields at the top level rather than nested under a `document` key.

The row is therefore the payload the writer inserts.

Every row also carries a BLAKE3 `digest`, and.

The plan carries a `plan_digest` over the sorted manifest of `(collection, document_id, digest)`.

The plan is refused when no export or no valid episode exists.

A plan row is not an admitted document.

Admission stamps the Axis receipt and keeps the planner's digest as `plan_digest`.

It sets `state: "admitted"` and recomputes the stored digest over the admitted body.

Re-offering the same identity with the same plan digest is a duplicate.

re-offering it with different bytes is refused `game-document-digest` rather than overwritten.

A readback that does not recompute its own digest is refused the same way.

The writer is `impl/game/admission.py`.

the permanent fixture is `impl/game/worker.py` under `deploy/secure-shell-game-store.service`.

The unit is enabled at boot and restarts on any stop.

It registers driver `game-store` with only `game-admit` and attests for 24 hours.

It admits every plan in `/var/lib/secure-shell/game-inbox`.

It writes a heartbeat document to `secure_shell.game_store_status` under a fresh ticket and read receipt every 15 seconds.

The status file `/var/lib/secure-shell/game-store-status.json` is the probe input, and.

It records the Mongo ping, five index names and three collection counts.

The attestation is self-attested.

the Axis is not an independent verifier of this worker.

No episode has been admitted.

The absence is `episode-admission-absent`.

This record was written from source reads and probe runs.

Its author did not open Mongo, call the Axis, run the game, operate a CUA driver or measure a learning gain.

The worker opened Mongo and called the Axis for its heartbeat.

that receipt is named above.

An episode still needs its own ticket and receipt.
