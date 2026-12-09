# Current evidence baseline, 2026-11-27

**Method:** read-only GitHub source inspection and ChatGPT Library document retrieval.

This is not a live runtime acceptance run.

Source heads and statuses were refreshed during this session.

actively changing refs must be refreshed before another status claim.

## 1. Starting governance branch

| Item | Current checked value |
|---|---|
| Repo | [alacripose/popit-shell](https://github.com/alacripose/popit-shell) |
| Governance branch | [`ticket-0009-family-mcp-devkit-refusal-first`](https://github.com/alacripose/popit-shell/tree/ticket-0009-family-mcp-devkit-refusal-first) |
| Branch head | `9bac42f02f7f334fba6427ddd09dad34bece192f` |
| TICKET-0010 | [`tickets/TICKET-0010-family-mcp-devkit-refusal-first.md`](https://github.com/alacripose/popit-shell/blob/ticket-0009-family-mcp-devkit-refusal-first/tickets/TICKET-0010-family-mcp-devkit-refusal-first.md), blob `c23790615617d933cfcd77650dc7c5713d57eec8`, 204 lines, A1, A60 |
| Branch AGENTS | `2155712340f7a9b4fbc8735ca602927f50b8efbd` |
| Family DevKit doc | `7b5ff0996ffed9b2395af348ae05d521ff22bfdc` |
| Family questioning/publication doc | `f014797b3885778a151a6f4ba6b6997bac1a20f8` |
| Family Axis map | `4cda23213fd963f2bd8df15f01dce5cb821b4ab1` |
| Popit/Restore/Axis architecture probe | `87f2209923969c86a0f9d54973071b389196a2fe` |
| Popit Shell current `main` at refresh | `d02acf3466dbf5773f56df20ee14f5faf44caa68` (not the governance branch head) |

The branch already includes A47-A60 question-state, filing, decision instrument, authority/freshness, release evidence, binary log.

And Axis anti-reduction requirements.

Do not duplicate them as missing.

This campaign's architecture adds the owner's newer conceptual clarification of Axis.

As one whole system with typed views, a future edit to TICKET-0010 must be an explicit governed.

Supersession, not a blind append.

## 2. Shploingus Clean, live refresh

| Item | Latest checked evidence |
|---|---|
| Repo | [alacripose/shploingus-clean](https://github.com/alacripose/shploingus-clean) |
| `main` | `4681e1808eeaaab16359779df3724999807c9f2f` |
| Latest commit | 2026-11-27 20:58:14 UTC, measure symlink test against the volume that runs it |
| CI | run `46067175543`, completed `success`, head `4681e18` |
| Release workflow | run `46069197214`, completed `success`, head `4681e18` |
| Previous CI failures | `46065955430` (`d9b39c8`), `46063591907` (`b3c97d0`), `46061258010` (`11e8ed7`) failed. earlier failure on `4af354b` retained in the prior audit |
| Release | [v0.1.0](https://github.com/alacripose/shploingus-clean/releases/tag/v0.1.0), published 2026-11-27 21:21:58 UTC. `shploingus-windows-x64.zip`, 5,618,428 bytes |
| Tag | annotated tag object `d6f50bd0aa5071378a479ff6e5ef0290bbe3dead`, peeled commit `4681e180...`. verification reports `verified: false`, reason `unsigned` |
| Question history | [`docs/HYPERGRILLING.md`](https://github.com/alacripose/shploingus-clean/blob/main/docs/HYPERGRILLING.md), through Round 24 in the audited copy |
| Append-only ledger | [`docs/LEDGER.md`](https://github.com/alacripose/shploingus-clean/blob/main/docs/LEDGER.md), current audited copy through C-193 |

The latest success supersedes the earlier in-progress snapshot for current status.

it does not erase older failures.

The public GitHub Release is not proof of family BLAKE3/Ed25519 package admission, secret scan, performance threshold, Restore stream, or Popit/phone client witness.

## 3. Restore and family source pins

| Repo | Checked main commit | Role / relevant source |
|---|---|---|
| [secure-shell-restore](https://github.com/alacripose/secure-shell-restore) | `e401698344b417877bb6b905fce5104d5175d747` | Restore architecture, implementation plan, Agent Bootstrap API, CUA civilian acceptance and HYPERGRILL v2 |
| [popit-call](https://github.com/alacripose/popit-call) | `393210533fb628fb213b2e166d60c4dd605a0fba` | Dialin call/turn transport. earlier app.js audit found long polling and delayed repoll |
| [ala_civ_bots_prototype](https://github.com/alacripose/ala_civ_bots_prototype) | `2d04c57b5e0146c8a48915d04f4a79743dbde532` | Persistent Java AgentMind/System-1, Axis vocabulary port and Node Mineflayer body operation layer |
| [ala-cities](https://github.com/alacripose/ala-cities) | `72a2f96ae26caae444e42b0ebac7cd5d40b6d246` | C9 civic/work/governance and Laya admissibility ancestry |
| [swf-cell-runtime](https://github.com/alacripose/swf-cell-runtime) | `141bb5da43eb4062ba8938c019f2df20de9079d2` | Cell package/ingest contracts and family ownership boundary |
| [dl-openshell](https://github.com/alacripose/dl-openshell) | `8c818aebfc8d7a80ca3c692cca7b8521cf368114` | Axis-linked UI/client presentation and delivery |
| [hyperskill](https://github.com/alacripose/hyperskill) | `0fb648ac2a333b37d68a6b671eadb933356d489e` | Portable candidate-improvement and delegation protocol |
| [brass-meridian](https://github.com/alacripose/brass-meridian) | `4bce0787f2b9c390af81bf01348d9de49db57574` | Questions 6.0 and 100-row reconciliation structure |
| [Freebuff](https://github.com/CodebuffAI/freebuff) | public source inspected in the supplied audit. no commit pin in this baseline | External ingress/orchestration reference. nested bounded agent spawning and live output |
| [secure-shell](https://github.com/alacripose/secure-shell) *(private)* | not pinned in this public baseline | Debian Axis authority. private source stays out of this repo |

## 4. Source-level findings carried into the campaign

### Popit / Dialin / workforce

- Popit has real package identity/signing and Settings subscription foundations. But the audited path is not yet a complete app factory with a mutable shared functional component. Catalogue. - The source probe records that app packages can carry empty Settings dependencies and `ui_audit: pending`. Launch/verification needs to require exact-payload audit and client proof, not solely cryptographic validity. - `toast.py::app_page()` and the multipurpose `toast.html`/`toast.js` remain evidence of a shared single-body panel approach. Not separately composed subscribed application bodies. - The model-facing CUA bridge exposes a narrow desktop/action adapter plus archive and Debian command tools. No general recursive project development/delegation graph is exposed. A root `debian.command` path is an authority imbalance, not a safe workforce API. - The Windows fleet has four fixed CUA driver names. A fixed desktop pool is not a thousand-worker project workforce. - Dialin's participant strip seeds/pins names regardless of actual open-call status. Driver/model names must not imply civilian presence. - The inspected voice path synthesizes/queues speech artifacts. No real audio-synchronized spectrogram/event stream was found in the source search. This is an unimplemented/unknown integration, not a verified live feature. - Popit Call turn polling is not incremental speech/model streaming.

### Restore / Shploingus / Laya and Von

- Restore acceptance defines a persistent resident. And a ten-stage System-1 → Axis → CUA → observation → evidence/memory path. Its document explicitly labels cellular generativity, full social continuity and several other mechanisms. As not yet implemented/proven in the earlier rechecked prototype. - Restore Debian plan distinguishes installed host. And bounded display control from a driver loop: M3 cellular substrate probes did not establish connection to. The production driver loop, autonomous loop/chat and later milestones remained incomplete in that plan. - Shploingus's `voxel-von → voxel-mcp → nobody` finding is a direct disconnection in the inspected production workspace. It must not be hidden by citing the Von implementation alone. - Shploingus clean-room U7/U12 provides distinct decision evidence. Including a Laya question read by Von in the simulated resident path. This does not by itself prove production-game integration. - ala-cities' Laya admissibility use is wired but its recorded calibration was below the majority-class baseline. It marks results `quotable:false`. Preserve the refusal rather than promoting weak output. - Minecraft `AgentMind` is a substantial persistent System-1/Axis resident implementation, not an unrelated bot project. Its inspected Java decision path did not directly demonstrate the Laya/Von path. The Node Mineflayer body is explicitly the Restore operation layer by owner direction. Don't apply the superseded Node-is-not-a-witness rule.

### Family Axis

- Canonical Shploingus source declares nine typed dimensions: `evidence_grade`, `certification_tier`, `procedural_gate`, `grade`, `org_rank`. `support_level`. `ticket_evidence`. `prose_kind`. `establishment`. - Shploingus matrix has a five-star display, Secure Shell has a six-star receipt projection. The owner's newest direction says these belong to one conceptual Axis architecture, not unrelated ideas. Preserve typed contracts and source-specific views, do not invent a 9-entry STAR_COUNT or collapse to a single........ Score.

### OSS comparison

The supplied audit compared functional effects with the OSS *Simple Sabotage Field Manual* (1944).

Communication delays.

Needless channels, incomplete instructions, bottlenecked assignments and withholding expertise.

This is an analogy of operational effects only.

It is **not evidence of sabotage intent, a named actor's motive or deliberate coordination**.

The family systems need to detect and prevent equivalent capability-loss patterns without accusing people on the basis.

Of resemblance.

## 5. Limits

This was a source and document audit.

No Rust/Java/Python test suite was run by this session, no Debian host or Axis driver was operated.

No CUA ticket or execution receipt was produced, no real Windows/Qt/phone witness was recorded.

No real-time audio/spectrogram stream was witnessed, no thousand-worker or 24-hour acceptance run was performed.

The source pins above are snapshots, not permanent truths.

Refresh all moving refs before implementation or release decisions.