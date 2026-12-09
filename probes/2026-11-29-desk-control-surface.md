# Desk control surface and the last two stage-A acts, 2026-11-29

Status.

All six stage-A acts are now closed on the driver ledger, each with a receipt row written by the live driver.

## The route that was built

`manifest.sign` and `session.connect` happen on the host that holds the family keys and runs the client.

The driver had no route there, so one was built in the shape `laya-cua-agent/docs/decisions/0001-control-channel.md` decided.

A typed verb surface with token-bound, single-use authorizations whose results are checked by machine deltas rather than taken on the caller's word.

- `/opt/cua-driver/tools/cua_desk.py`, the surface. Verbs `pending`, `authorize`, `submit`. An authorization is a row with a nonce, the act, the ticket it serves, an issue time and a 900 s expiry. a second authorization for the same ticket supersedes the first by appending a row, so the log stays append-only and no nonce is reusable.
- `/opt/cua-driver/tools/desk_verify_manifest.py`, the driver's own verifier, run under `/srv/deadlock-classic/venv/bin/python` so it uses `classic.match.verify` against the trust keys.
- `artifacts/session/desk_executor.py`, the desktop executor. It polls `pending` through the family bridge, performs the act where the keys and the client are, and submits the result. It never decides the outcome.
- `artifacts/session/desk_sign_manifest.py`, signs a manifest with both family keys using `classic.match` directly, because the CLI pulls in `classic.session`, which needs `websockets` on the desktop host. That dependency was installed for the owner's Python (`websockets 17.4`) so `session.connect` can run at all.
- `act.run` gained the two verbs with executor `desk.control-surface`. it authorizes, then waits for a receipt row and returns it, and a wait that ends without a receipt refuses `DeskExecutorAbsent` and leaves the ticket open.

## Verification is the driver's, not the executor's

- `manifest.sign`: the driver re-verifies the returned manifest with `classic.match.verify` against the trust keys. Observed `identity blake3:e4f64bed4cd7d052582c7a55040a1a4a6acaf265ea333d2f9f33e8bd7f3f1574`, `signers [popit-publisher, restore-stream]`, `ok: true`.
- `session.connect`: the driver reads its own relay log at `/srv/deadlock-classic/session/relay-server.jsonl` and requires a `relay.connected` row stamped after the authorization. Observed `relay_connected_at 2026-11-29T23:51:41Z`, `peer ('127.0.0.1', 51656)`.

## Ledger

`artifacts/session/box_receipts_verify.py` recomputed every receipt digest from its stored artifact: `rows: 7`, `mismatches: []`, `duplicates: []`.

| act | ticket | receipt digest | state |
|---|---|---|---|
| `tunnel.matchmaking.start` | `ticket:stage-a:tunnel.matchmaking.start` | `sha256:eb9acb17fa8bd5ae67e0159845dae0adcadd18581d9e2b03a0696e600339bc38` | HELD |
| `tunnel.game.start` | `ticket:stage-a:tunnel.game.start` | `sha256:0b3dc4fe116eae95df6ea04e73140142413167dfa2552b685c7b2e0cd5edb842` | HELD |
| `relay.serve` | `ticket:stage-a:relay.serve` | `sha256:466f2961500bf6f19aac6ea20292525c65219ab93323a4ceee6ccc0de0c21000` | HELD |
| `engine.launch` | `ticket:stage-a:engine.launch.v2` | `sha256:2a6804797d551e633581a40a590d85d4fc2c3ed6a69a565800878424f6dae23e` | ABSENT |
| `manifest.sign` | `ticket:stage-a:manifest.sign.v2` | `sha256:0c7c80628827c527dc08cf141c6162aaab22f54f8ffc84dbe947ae96e6ac25d8` | HELD |
| `session.connect` | `ticket:stage-a:session.connect` | `sha256:e3d548b1ecf5d65f557e4e26dd64b7f5578a35b23fcb1e8d34605978e8b34c55` | HELD |
| `manifest.sign` (superseded attempt) | `ticket:stage-a:manifest.sign` | `sha256:018ac363a0e1b61f7d9dc7869d0e323068bf582d6a6b5c96b0d50ea79c3d3d2b` | ABSENT |

Replay and cross-ticketing are refused by the driver's own path, and add no row:

```
session.connect on ticket:stage-a:session.connect -> 409 TicketClosed "... is HELD. an act is executed once"
session.connect on ticket:stage-a:manifest.sign.v2 -> 409 TicketClosed "... is HELD. an act is executed once"
```

## The ledger audit that followed, same day

Auditing the ledgers directly, rather than the receipts' own claims, surfaced four rows the report above did not state:

- `ticket:stage-a:engine.launch` (v1) was CLOSED ABSENT with **no receipt row**, so the invariant "a closed ticket has a receipt" was false for it.
- `ticket:stage-a:manifest.sign` (v1) was closed ABSENT *with* its own receipt while `manifest.sign` was also closed HELD under `.v2`: two closures for one act, with nothing saying which one the act stands on.
- `ticket:stage-a:session.connect.v2` was left OPEN though it was never authorized.
- `ticket:axis-selftest-1`, `ticket:axis-round2`, `ticket:axis-round3` were closed HELD with no receipts: surface rehearsals from before the receipt ledger existed.

The ledger now has its own declared mechanisms for exactly these cases, in `cua_ticket.py`.

`supersede(ticket, by_ticket, why)`, `withdraw(ticket, why)`, `retire(ticket, why)`, and an `audit()` verb that reports the invariant.

They append rows.

they never rewrite one.

| ticket | recorded state | route |
|---|---|---|
| `ticket:stage-a:engine.launch` | SUPERSEDED | by `ticket:stage-a:engine.launch.v2` (receipt `sha256:2a680479…`), which is the executed attempt. v1 was closed by the first act.run, whose process died before the receipt ledger existed |
| `ticket:stage-a:manifest.sign` | SUPERSEDED | by `.v2` (receipt `sha256:0c7c8062…`). v1 keeps its own ABSENT receipt `sha256:018ac363…`, so the act has one closure and both attempts stay visible |
| `ticket:stage-a:session.connect.v2` | WITHDRAWN | minted for a retry that was not needed. the act ran under `ticket:stage-a:session.connect` |
| `ticket:axis-selftest-1`, `ticket:axis-round2`, `ticket:axis-round3` | RETIRED | surface rehearsals before the receipt ledger. not stage acts |

`cua_ticket.py audit` after the repair: `tickets: 12`, `rows: 33`, `receipts: 7`, `closed_without_receipt: []`, `receipts_without_closed_ticket.

[]`, `duplicate_receipts: []`, `duplicate_closures: []`, `open.

[]`, and one closure ticket for each of the six stage acts.

Both held receipts were then reproduced from the driver side rather than read back from the report:

- `desk_verify_manifest.py` re-run on the retained desktop payload `desk-manifest-25798767.json`: `{"ok": true, "identity": "blake3:e4f64bed4cd7d052582c7a55040a1a4a6acaf265ea333d2f9f33e8bd7f3f1574", "signers": ["popit-publisher", "restore-stream"], "match_id": "act-25798767"}`, matching the receipt's observed identity.
- The driver relay log row `{"at": "2026-11-29T23:51:41Z", "kind": "relay.connected", "peer": "('127.0.0.1', 51656)",...}` is still present (`relay.connected` count 4), so `session.connect` re-derives from the driver's own log.

## Current stage value

The stage digest named in this probe is the value at the time of that pass.

The current render for the same input is `blake3:1b0a2ca29ce26b21035af963adba802cb48828cb05f70b13cbf2b5892bde4baa` (`not-held`.

`popit-issue-1`, `settings-package`, `ui-audit-and-launch`), recorded in `docs/session-work-account-2026-11-30.md`.

## Later the same night

`probes/2026-11-29-civilian-work-independent-of-game.md` moves the `engine` class out of `STAGE_REQUIRED` into `STAGE_ADVISORY` on the owner's ruling that the game is not the civilian blocker, so.

The stage render now answers `blake3:c42c07501ba50bc409b70d491a8f3f3cb6a7335ecc1f29e4c243a98ca177cbe2` for the same six citations, with `engine` recorded as advisory and excluded from `failed_classes`.

## Defects kept rather than hidden

- `ticket:stage-a:engine.launch` (v1) was closed ABSENT with no receipt row: the driver closed it and crashed on the receipt write before the ledger existed (`AttributeError: module 'cua_ticket' has no attribute 'RECEIPTS'`). It is not rebuilt into a receipt. it is recorded SUPERSEDED by `engine.launch.v2`, and the invariant it exposed is now checked by `cua_ticket.py audit` rather than by prose.
- `ticket:stage-a:manifest.sign` closed ABSENT on an executor failure (`sign-failed`, caused by a missing resident slot in `classic.match.build`), which is why the executed attempt is `.v2`.
- The engine still binds UDP 27115 and answers no A2S query, so its receipt is ABSENT rather than HELD. The Windows client's video settings were not touched.

## Stage

`stage --stage-input probes/stages/a-engine-tunnel-session.input.json` with six receipt citations: `state.

Not-held`, `failed_classes: popit-issue-1, settings-package, ui-audit-and-launch`, `cua-receipt` satisfied with all six acts.

The first render, taken before this probe file existed, was `blake3:cd2c04e21f8186400b19b82c63c0dc688cf23e1b5d5fdbf51ad242d586859c2f`.

the stage digest covers the `civilian-restore-conventions` class, whose `kept_probes` list is the `probes/*.md` directory listing, so.

Adding this file moved the digest by design.

Two consecutive renders after the file existed both answered `blake3:33d7e6c301ab9ca8173febc7aebb2f13e0b94b552fc71ae041f8a6fda2d16a7d`, and.

`probes/stages/a-engine-tunnel-session.json` on disk carries that same value.
