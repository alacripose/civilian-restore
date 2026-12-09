# Family project ownership and integration map

This map prevents two opposite errors: treating every repository as a separate product.

And treating every repository as if it owns the same code or authority.

A project can own an implementation, consume a service, host an adapter, supply evidence.

Or provide a client/body.

Those roles must be explicit.

| Project | Primary family role | What it contributes to Civilian Restore | Audit boundary / known integration question |
|---|---|---|---|
| [Secure Shell Restore](https://github.com/alacripose/secure-shell-restore) | Restore product architecture and Debian package/store/stream/client plan | Restore package identity, store, streams, migrations, Qt client, agent bootstrap, CUA civilian acceptance, HYPERGRILL v2 | Architecture is broader than implemented milestones. M0, M9 and current implementation receipts must be reconciled. don't promote plan text to a runtime claim. |
| [Secure Shell](https://github.com/alacripose/secure-shell) *(private)* | Debian Axis authority and CUA driver registration/attestation/tickets/receipts | Canonical action authority and privileged driver operation | Private source is not copied here. TICKET-0010 records the currently inspected node driver as only `witness` and `learning-apply`. exact live capabilities must be refreshed through authorized access. |
| [Popit Shell](https://github.com/alacripose/popit-shell) | Modern Windows/Qt and phone client, Settings subscription, app package signer/store projection, Dialin UI | User-facing desk, app/client integration, Settings/component subscription, Dialin participants and conversation surface | Governance entry branch is TICKET-0010. App factory/component composition, pending UI audit gate, Settings dependency pin, real live participants/audio and typed DevKit operations need evidence-backed restore. |
| [Popit Call](https://github.com/alacripose/popit-call) | Call transport/client | Caller, line and turn transport for Dialin | Earlier audit found long-polling turn retrieval (up to 18s, then 900ms wait), not an incremental token/audio event stream. Recheck current transport before implementation. |
| [Shploingus Clean](https://github.com/alacripose/shploingus-clean) | Canonical typed Axis source, voxel system, project question/decision lineage and Laya/Von experiments | Nine typed Axis ladders and coverage. Hypergrilling question history. Laya ballots. Von ONNX classifier. clean-room decision probes | `voxel-von → voxel-mcp → nobody` was recorded as a disconnected production path. clean-room Laya/Von evidence is not proof that the disconnected crate reaches the production game. Recheck current callers and ledger. |
| [ala_civ_bots_prototype](https://github.com/alacripose/ala_civ_bots_prototype) | Persistent Minecraft civilian/System-1 prototype and body operation | Java AgentMind, needs/state, intention, AxisGate, journal, action/verification. Node Mineflayer body/driver | AgentMind's inspected Java path did not directly show Laya/Von calls. Node Mineflayer is explicitly an operation layer under the Restore owner ruling. do not reject it merely for being Node/headless. Confirm how the canonical resident state and instruments are connected. |
| [ala-cities](https://github.com/alacripose/ala-cities) | Civic, work, skills, organizations, governance and evidence ancestry | Resident needs/work/civic continuity and Laya admissibility design | Its Laya use exists, but the recorded calibration was below a majority-class baseline and outputs were `quotable: false`. preserve that refusal. Technical governor is distinct from in-world civic government. |
| [SWF Cell Runtime](https://github.com/alacripose/swf-cell-runtime) | Cell/package ingest and runtime contracts | Package streaming/ingest, format declarations, evidence boundaries and adapters | It is not the overall Restore client/runtime owner. Its own scope ledger must be read for implemented versus designed/not-implemented MCP/runtime portions. |
| [DL OpenShell](https://github.com/alacripose/dl-openshell) | Client/presentation surface | Axis-linked civilian status display and package delivery/UI projection | Presentation tools are not the owner of resident decision/lifecycle. A visible status view is not a full resident runtime. |
| [Hyperskill](https://github.com/alacripose/hyperskill) | Portable bounded candidate-improvement and delegation protocol | Context-budget integrity, seven-field delegation, isolated candidate/review and evidence-backed planning | Protocol is not authority and does not replace Restore HYPERGRILL v2 or per-project evidence. |
| [Brass Meridian](https://github.com/alacripose/brass-meridian) | Project-specific question and reconciliation implementation | Stable question IDs, generated interview, append-only answer reconciliation and coverage gate | Its 100-question/five-round structure is static project interview content, not an autonomous evidence-search agent or universal owner-round size. |
| [Freebuff](https://github.com/CodebuffAI/freebuff) | External harness/orchestration reference | Nested bounded subagents, project specialist tools, concurrency controls and live worker events | Harness capability, not resident identity, civilian memory or Axis authority. Its limits are reference behavior, not the family's required scale target. |

## Role vocabulary

For each layer or feature, the runtime map must use one or more of:

- `owns`: canonical implementation and acceptance authority lives here,
- `implements`: this repo supplies a working component or. Adapter,
- `consumes`: this repo calls another owner's capability,
- `presents`: this repo displays or streams a result,
- `witnesses`:. This repo captures independent evidence,
- `ports`: this repo carries a downstream language/platform representation of a canonical contract,

-.

`references`: documentation/source locator only,
- `unknown`: current caller/owner path not yet established.

A repository name, path or package dependency alone does not prove a `consumes` edge.

The production call site and result path must be found.
