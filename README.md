# Civilian Restore

**A family-wide restoration campaign for the persistent civilian and System-1 CUA architecture.**

Civilian Restore is the cross-project campaign for reconnecting the systems that already belong to one family.

Persistent.

Residents, System-1 decision-making, Laya and Von, Axis, CUA drivers, bodies, package/store/stream infrastructure, clients, communication, memory.

Evidence and autonomous work.

It is **not** a new agent runtime, a second Axis, a replacement for Secure Shell Restore.

Or a new home for Popit, Minecraft or Shploingus code.

Those repositories keep ownership of their implementations.

This repository coordinates the source lineage, integration map, restore sequence.

Cross-project contracts and acceptance evidence needed to restore them as one coherent system.

## Why this campaign exists

Across the family, substantial pieces of the intended system exist, but.

Source presence is too often mistaken for integration.

A resident can have a System-1 loop while its Laya/Von instrument path is absent.

A classifier can be implemented and tested behind an MCP server that no production runtime consumes.

A cellular substrate can pass deterministic probes while remaining outside the CUA driver's cadence loop.

A Node Minecraft body can be the actual operation layer without being understood as part of the same resident architecture.

A CUA fleet can execute desktop actions while its model-facing interface lacks project-level delegation.

A signed app can still be unaudited or disconnected from the Settings component base.

The campaign treats these as **cross-layer integration and continuity problems**, not unrelated game bots, apps or experiments.

## The system being restored

One persistent civilian can be reached through different harnesses, models, worker processes, bodies and clients without becoming a different person.

Its inner life and history persist.

System-1 uses the family's decision instruments, including Laya and Von, with local or external models assisting where appropriate.

Axis remains the unified authority and proof system.

CUA drivers execute authorized work through bounded capabilities and real body adapters.

Actual outcomes are observed and verified independently, then written into durable evidence and resident history.

Dialin is the human-facing communication surface for real residents.

It must show who is connected, stream real speech and transcript with speaker identity.

It must also let the owner interject without destroying the current conversation or work.

Freebuff, DeepSeek and other compatible harnesses are ingress and work interfaces.

They do not create new civilian identities.

See these records:

- [owner rulings](docs/OWNER-RULINGS.md)
- [architecture](docs/ARCHITECTURE.md)
- [project ownership map](docs/PROJECT-OWNERSHIP.md)
- [restore sequence](docs/RESTORE-SEQUENCE.md)

## Starting point

The governed development path begins at [`popit-shell` → `ticket-0009-family-mcp-devkit-refusal-first`](https://github.com/alacripose/popit-shell/tree/ticket-0009-family-mcp-devkit-refusal-first).

Its `TICKET-0010-family-mcp-devkit-refusal-first.md` currently contains A1-A60.

That branch is the **development-governance and DevKit starting point**.

It is not the entire Restore campaign, and.

It does not claim that the DevKit runtime or full civilian system is implemented.

The first Civilian Restore work unit is [RESTORE-0001: Family source and runtime integration map](tickets/RESTORE-0001-family-source-and-runtime-map.md).

It is an evidence-exhaustion and mapping unit, not permission to begin broad implementation.

It must use the Restore HYPERGRILL v2 / Axis / CUA path for its authorized operations.

The first implementation slice is chosen from that map, using an actual production path rather than a mock.

## What RESTORE-0001 recorded

The first work unit is finished as a read.

It produced ten records, four probes and nine local tools.

Every record that is campaign prose passes the family prose checker with zero failures.

No record claims a witness.

| Output | What it records |
|---|---|
| `docs/source-and-owner-map.md` | one owner, role and revision per family project |
| `docs/production-path-map.md` | the caller and consumer graph, with each edge's state |
| `docs/integration-status.jsonl` | fourteen source-pinned rows in the campaign status vocabulary |
| `docs/contradictions-and-supersessions.md` | ten earlier claims kept beside the evidence that replaces them |
| `docs/drive-coverage.md` | why projects looked missing, measured from the family's own index |
| `docs/first-vertical-slice-selection.md` | the chosen resident path and its four prerequisites |
| `docs/proposed-tickets.md` | seven dependency-ordered tickets, each owned by its repo |
| `docs/RESTORE-0001-execution-receipt.md` | what was read and run, with exclusions and limits |
| `docs/issue-1-ingestion-receipt.md` | the issue artifact, its digest and the two corrections it forced |
| `docs/audit-threads-reading.md` | the owner thread, its measured reading and its claims against the pins |

The readings those documents share:

| Reading | Value |
|---|---|
| layers carrying a witness | 0 |
| owner projects audited | 55 |
| family archives read | 33 of 1035 |
| prose projects read | 11 |
| prose projects clean | 0 |
| copy hits across the family | 13085 |
| manifest repos with no prose reading | 9 |
| Axis drivers registered | 0 |
| layer rows citing a register row | 14 |
| register rows cited or exempted with a reason | 54 of 54 |
| register rows exempted but implemented | 16 |

The zero on the first row is the point.

A signed package, a passing test and a present source file are each weaker than a witness, and.

The status vocabulary keeps them apart.

One command runs every campaign check.

It is `python tools/check_all.py --checker ui_prose.py --register civilian_scope.py`.

It runs the dictionary probe, the family gate, register coverage, the family project audit and the archive audit.

It then runs the game-learning audit, a live store liveness check and a game-plan regression that requires one valid plan and one schema-invalid refusal.

It also runs the single-rule grep and the transcript identity check.

It exits non-zero when any step fails.

The coverage step is the same `tools/status_wire.py` the campaign cites.

The family roster and the archive sweep are generated from `probes/family_project_audit.py` and `probes/family_archive_audit.py`.

The canonical tables are `docs/FAMILY-PROJECT-AUDIT.md`, `docs/family-projects.json` and `docs/family-archives.json`.

The CSDK lineage is separate from Primelock.

The family CSDK checkouts are not the official CSDK.

Primelock addons are staged in the Project8Staging Reduced_CSDK_10 tree.

See `docs/FAMILY-CSDK-CHECKOUTS.md`.

The Deadlock game-learning contract is `docs/GAME-LEARNING-MEASUREMENT.md`.

Its held readings are in `docs/GAME-LEARNING-AUDIT.md`.

The planner emits full `game_episodes`, `game_measurements` and `game_lessons` documents with a manifest digest.

The writer is `secure_shell_v2`'s `impl/game/admission.py`, which.

Declares the three collections and five indexes and admits only under a `game-admit` Axis receipt.

The permanent service is `impl/game/worker.py` under `deploy/secure-shell-game-store.service`, enabled on the Debian host.

It writes a receipted heartbeat every 15 seconds, so.

The audit reads the store as connected.

No episode is admitted yet, and the audit names `episode-admission-absent`.

A pre-commit hook at `.githooks/pre-commit` runs that sequence, so.

A commit is refused when any step fails.

The hook is enabled with `git config core.hooksPath.githooks`, and.

It reads the machine paths from `.civilian-check.json`, which stays untracked.

## Campaign state at kickoff

```
AUDIT BASELINE RECORDED
 |
 v
RESTORE-0001 Family source + production-path map
 |
 v
RESTORE-0002 One real resident vertical slice
 |
 +------> RESTORE-0003 Continuous life + delegated work
 |
 +------> RESTORE-0004 Dialin live communication + interjection
 |
 +------> RESTORE-0005 Shared package/app substrate + DevKit gates
 |
 v
RESTORE-0006 Cross-body continuity + scale acceptance
```

The downstream workstreams are dependent campaign lanes, not independent product silos.

Their sequencing is refined from evidence by the CUA driver.

The first slice must establish the shared contracts before parallel implementation expands.

## Current evidence is not implementation completion

The November 27 audit baseline records source-level evidence and several confirmed disconnected paths.

It does not claim a live Debian Restore run or a full resident continuity test.

Nor does it claim a Windows, Qt and phone witness.

It also does not claim a real time audio test, a 1,000 worker capacity test or a 24 hour acceptance run.

Status labels and evidence requirements are defined in [EVIDENCE-AND-ACCEPTANCE.md](docs/EVIDENCE-AND-ACCEPTANCE.md).

Shploingus is a live repository.

At the latest check captured in the baseline, `main` was `4681e1808eeaaab16359779df3724999807c9f2f`.

The latest CI and release workflows for that commit succeeded.

The public v0.1.0 release points to that commit, and its annotated tag is unsigned.

Earlier failed CI runs remain in the history.

Refresh the refs, tag and Actions runs before making a new status claim.

## Source repositories

- [Popit Shell](https://github.com/alacripose/popit-shell): Windows Qt and phone client, Settings subscriptions, app packages and the Dialin surface.
- [Popit Call](https://github.com/alacripose/popit-call): Dialin call transport.
- [Secure Shell Restore](https://github.com/alacripose/secure-shell-restore): Restore architecture, Debian store, package and stream, civilian acceptance contracts.
- [Shploingus Clean](https://github.com/alacripose/shploingus-clean): canonical typed Axis source, project questioning history, Laya and Von, clean-room decision work.
- [ala_civ_bots_prototype](https://github.com/alacripose/ala_civ_bots_prototype): persistent Minecraft civilian, System-1 and the Node body operation path.
- [ala-cities](https://github.com/alacripose/ala-cities): civic, work, governance and evidence ancestry, plus Laya admissibility work.
- [SWF Cell Runtime](https://github.com/alacripose/swf-cell-runtime): package and cell runtime, plus ingest-side contracts.
- [DL OpenShell](https://github.com/alacripose/dl-openshell): package and client presentation, plus the status surface.
- [Hyperskill](https://github.com/alacripose/hyperskill): bounded candidate improvement, material decisions and the delegation protocol.
- [Brass Meridian](https://github.com/alacripose/brass-meridian): static project question and reconciliation implementation.

The private [Secure Shell](https://github.com/alacripose/secure-shell) repository remains an authority source for Debian Axis and driver behavior.

This public campaign does not copy private source, credentials, keys or private artifacts into itself.

## How to use this repository

1.

Read `AGENTS.md`, then the documents under `docs/`.

2.

Refresh the source pins in `docs/CURRENT-EVIDENCE.md` before relying on current status.

3.

Start with RESTORE-0001.

Use the actual family questioning, evidence, ticket and CUA/Axis systems.

do not replace them with an agent-authored checklist or unreceipted shell commands.

4.

Keep implementation and evidence in the repository that owns the relevant layer.

Record cross-repository references and receipts here.

5.

Do not close work because.

A module exists, a model says it worked, a package is signed, or a test passed in isolation.

Close only the exact acceptance obligations supported by evidence.

## Public repository scope

This is a public coordination and acceptance repository.

It contains original campaign documents and public source links.

it does not vendor the source code of the family projects.

No credentials, local paths, personal data, private source or secret-bearing artifacts belong here.

A public Git repository, a signed release, a Restore package admission, a Popit app signature and a client witness are distinct publication surfaces.
