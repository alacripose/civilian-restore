# Driver axis ticket surface, 2026-11-29

Status: landed and exercised on the Debian host.

This is one ticketed unit of the platform-first work.

## What the family already had

The axis ticket was not invented here.

It was found by the family implementation sweep:

- `probes/axis-implementation-sweep.json`, digest `blake3:2777e6d15364c7dbaba917156e14c898505c3e22db38d1fe8db2d7a998d16111`, 28 projects scanned, 16 with code matching the ticket vocabulary.
- Implementation: `ala_civ_bots_prototype`.
 - `src/main/java/dev/ensouled/work/Ticket.java`, `civilian.ticket/1`, states OPEN/HELD/ABSENT/REFUSED, declared and used cells, `purpose` carrying `wish:<id>`, `artifact()` and `digest()`.
 - `src/main/java/dev/ensouled/axis/AxisProof.java`, the framed digest: `sha256(domain_utf8 + u16le(schema) + u64le(length) + bytes)`, domain `planet-artifact-v1`, schema `1`.
 - `src/main/java/dev/ensouled/axis/AxisVocabulary.java`, nine ladders and the bare-token refusal.
 - `src/main/java/dev/ensouled/axis/AxisGate.java`, refusal codes `EmptyNeed`, `MissingEstimate`, `NoAtomicTask`, `NoTargets`, `PlanNotLive`, `BudgetExceeded`, `CompletionByDeclaration`.

## What the driver now does

`/opt/cua-driver/tools/cua_ticket.py`, installed root-owned, state under `/var/lib/agent/work/tickets.jsonl`, wired into `/opt/cua-driver/tools/cua_loop.py` as declared tools:

- `axis.state`, `axis.vocab`, `axis.ticket`, `axis.spend`, `axis.close`
- `GET /v1/axis/state`

Nine ladders, the bare-token refusal, the framed digest, cell budgets, `HELD` refused without a witness (`CompletionByDeclaration`), and.

The latest row per ticket as the live state so a closed ticket cannot be closed twice.

## Parity

The port's digest is byte-identical to the family framing, checked on this machine with an independent Node implementation of `AxisProof.digest` (`artifacts/session/framed_digest_check.mjs`):

- artifact `civilian.ticket/1|ticket:selftest-1|commit:1|driver:self|wish:wish-selftest|engine.launch|HELD|1/2|witness:ss-27115|decision:1`
- Python `sha256:20196a897afa8e9af9957fe6fa766f034341d4e0528e60745a884df8637f41dd`
- Node `sha256:20196a897afa8e9af9957fe6fa766f034341d4e0528e60745a884df8637f41dd`

## Live proof through the driver's own route

`sh /tmp/r3.sh` on the host, `cua-loop.service` active after restart:

```
open 200 OPEN sha256:5c74fd3f50f6b25d21ced6bf3d1bd6142f3fc7de41bf93dc9b404d008927b254
spend 200 {'declared': 2, 'used': 1}
close 200 HELD sha256:f7af6cb7620ed98aeabd62448e8a81dd979218821abb24ed9bef8814682366c6
close-again 409 TicketClosed
unknown-ticket 409 TicketUnknown
rows 6 -> 9 tickets 3 open 0 held 3 cells 3
```

## Stage a, after the surface landed

Six act tickets were minted through the driver's own route (`artifacts/session/box_mint_stage_a.py`, run 2026-11-29T23:23Z), one per stage act, and.

Cited in `probes/stages/a-engine-tunnel-session.input.json`:

- `engine.launch` `sha256:fdd3f71a20825915dd87c1cf17d38369f1de3aa472b5154f6032807411c9b7cd`
- `tunnel.matchmaking.start` `sha256:dfa51cb8c198aba95b96f31f84e9c5134350d34c5f7412861b665b56275370c1`
- `tunnel.game.start` `sha256:c8c104036b08218d24d52865f857e6846f13405577399d38cc730ddd965e6121`
- `relay.serve` `sha256:9ab434670a9035a49d9d2fa5e7415e62f1ad111d5c301f79cfa281e56b43f486`
- `manifest.sign` `sha256:412dd231869d77a4651b42c0046eb2a2ef705bbe770d830c75e9c0bd78d3220a`
- `session.connect` `sha256:45594bc991fd0aaafcc4d6b7cbd0fdf30823edb8e25be338918bbd81fc9ef412`

`python probes/family_project_audit.py stage --stage-input probes/stages/a-engine-tunnel-session.input.json` then answered `state.

Not-held`, digest `blake3:2ac5a32c320fa41e5678cafbbbf646c0f5b241369a70485a831bdb5690fe8c75`, with `axis-ticket` no longer in the failed classes.

What remains is `popit-issue-1` (R3, R4, R5, R6, R8, R9), `cua-receipt`, `settings-package` and `ui-audit-and-launch`.

## Executive surface and receipts, 2026-11-29T23:35Z

The driver now declares `act.run` (`/opt/cua-driver/tools/cua_act.py`) with a fixed executor per act, and.

Closes a ticket only on an observed postcondition.

Four stage acts were executed through the live route and produced receipts in `/var/lib/agent/work/receipts.jsonl`.

every digest was recomputed from its stored artifact by `artifacts/session/box_receipts_verify.py`.

`rows: 4`, `mismatches: []`, `duplicates: []`.

| act | ticket | receipt digest | state | postcondition observed |
|---|---|---|---|---|
| `tunnel.matchmaking.start` | `ticket:stage-a:tunnel.matchmaking.start` | `sha256:eb9acb17fa8bd5ae67e0159845dae0adcadd18581d9e2b03a0696e600339bc38` | HELD | `https://bidding-international-occasions-promptly.trycloudflare.com/health` 200 |
| `tunnel.game.start` | `ticket:stage-a:tunnel.game.start` | `sha256:0b3dc4fe116eae95df6ea04e73140142413167dfa2552b685c7b2e0cd5edb842` | HELD | `https://societies-corrected-being-urgent.trycloudflare.com/health` answers the relay |
| `relay.serve` | `ticket:stage-a:relay.serve` | `sha256:466f2961500bf6f19aac6ea20292525c65219ab93323a4ceee6ccc0de0c21000` | HELD | tcp 8798 accepts connections |
| `engine.launch` | `ticket:stage-a:engine.launch.v2` | `sha256:2a6804797d551e633581a40a590d85d4fc2c3ed6a69a565800878424f6dae23e` | ABSENT | engine launched under GE-Proton11-14, udp 27115 bound, A2S answered nothing in 180 s |

Replay and mismatch are refused by the driver.

A second `act.run` on the same ticket answered `409 TicketClosed` (`...

is ABSENT.

an act is executed once`), and.

An act run against another act's ticket answered `409 TicketClosed` because.

That ticket was already consumed.

The `engine.launch` ticket minted before the engine was launched closed `ABSENT` on the first attempt, which.

Is why the executed attempt uses `ticket:stage-a:engine.launch.v2`.

the absence is kept, not erased.

`stage --stage-input probes/stages/a-engine-tunnel-session.input.json` after the update: digest `blake3:133e166883537c63c489f416e1b7d4cd5b5ce88521b8f39c1fcb512161bf5826`, `state: not-held`, `failed_classes: popit-issue-1, cua-receipt, settings-package, ui-audit-and-launch`.

`manifest.sign` and `session.connect` were not executed.

Their tickets are still OPEN, their acts run on the owner's Windows machine (the two family keys live there, and.

The client is the owner's), and this driver runs on the Debian host.

Executing them here would require either moving private keys onto the host or launching a client that is not the one the act names.

## What this does not show

- The six acts stage `a-engine-tunnel-session` needs tickets for (`engine.launch`, `tunnel.matchmaking.start`, `tunnel.game.start`, `relay.serve`, `manifest.sign`, `session.connect`) are not yet executed by the driver, so they have no driver receipts. A ticket is not a receipt, and no receipt was written for an act the driver did not perform.
- The Deadlock engine on the host is still not answering A2S, and the owner's Windows client was not got past the Valve logo.
