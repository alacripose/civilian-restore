# Evidence and acceptance rules

## 1. Status vocabulary

Use explicit statuses, do not label a file or feature "done".

| Status | Meaning |
|---|---|
| `integrated-and-witnessed` | Real production caller/consumer path is demonstrated. required execution, postcondition and persistence evidence exists for the stated scope. |
| `present-connected-unverified` | Components and an apparent production call path exist, but the end-to-end behavior has not been witnessed for this scope. |
| `present-disconnected` | Component exists, but the production caller or downstream consumer is absent or explicitly not connected. |
| `present-partial` | Some required behavior or fields work. named portions are missing. |
| `designed-only` | Architecture/spec/plan exists. implementation is not evidenced. |
| `not-implemented` | The authoritative scope/ledger or source inspection explicitly records no implementation. |
| `blocked` | A named dependency, authority, scope, environment or gate prevents work. |
| `unknown` | Evidence is insufficient to classify. do not infer absence or presence. |
| `refused` | A real gate rejected the request. preserve the exact refusal and scope. |

A component's status and its integration status may differ.

A classifier can be `present` while its production integration is `present-disconnected`.

A test can pass while the runtime production path is `unknown`.

## 2. Evidence ladder

Track these as separate claims:

1.

**Declaration:** a document/schema says the capability should exist.

2.

**Source presence:** the implementation is in a pinned commit.

3.

**Caller path:** the actual production caller invokes it and passes the required data.

4.

**Consumer path:** a real downstream component receives and uses the result.

5.

**Test evidence:** the relevant test ran on the exact source.

record command, environment, exit and output.

6.

**Execution evidence:** the attested CUA/host/body operation ran with actor, ticket, scope and receipt.

7.

**Postcondition evidence:** independent readback from the actual world/client/store/host confirms the effect.

8.

**Continuity evidence:** after restart, disconnection, worker reassignment or body change, the same resident and history continue.

Do not skip levels by inference.

A mock path is not a production path.

A screenshot is not a durable-state witness.

A worker's report is not host truth.

## 3. Minimum evidence record

For each material claim, record:

- stable claim/requirement ID,
- owning repo and authority role,
- exact commit SHA. Branch/tag and file/blob path,
- source locator or line range,
- upstream dependencies and actual caller/consumer,
- state classification. And why,
- test/build/workflow run ID, exact head SHA and conclusion, if applicable,
- Axis ticket, driver identity. Capability/scope and receipt, if applicable,
- expected vs observed postcondition and independent witness,
- limitations, exclusions. Conflicts and next discriminating action,
- supersession link when newer evidence changes the status.

No secret, private key, local absolute path or private source text is copied into this public repo.

Private sources may be named with an authorized link and a safe evidence summary.

## 4. Resident vertical-slice acceptance

A slice counts only if it uses the real existing path for the chosen resident/body.

At minimum:

- recover the same durable AgentId and mind revision,
- observe actual inputs from the real environment,
- update. The resident's state/needs/beliefs through its real System-1 path,
- demonstrate the Laya/Von/classifier seam required by the family decision. Contract, including source version, input, output, calibration/scope. And refusal states,
- demonstrate Axis authority for the exact action. And actor,
- execute through a real attested CUA body adapter,
- independently read back the actual world/system/client postcondition,

-.

Persist decision, authorization, execution, observation, evidence and resident-memory updates,
- reject a deliberately invalid/unauthorized case. And preserve its refusal/history,
- restart or disconnect/reconnect and prove the same resident and records continue.

No mock substitute, model-generated success text, or test written only to agree with the implementation closes the slice.

## 5. Long-running acceptance targets

The Restore acceptance contract preserves these targets:

- at least 1,000 concurrent System-1 worker slots in a declared capacity cohort, with measured throughput. P50/p95/p99 latency, queue delay, memory, CPU/GPU, database, stream. Fairness and crash/recovery behavior,
- a 24-hour continuous simulation run with persistent residents and ordinary life, work, rest. Learning, cooperation, disagreement, help/refusal and client interactions,
- start/end comparison of AgentIds, mind revisions, cellular hashes, memory/event sequence. Needs/affect, relationships, skill lineage, commitments, resources and body/session bindings,
- separate fault-injection runs for process restart, database outage. Interrupted stream, corrupt snapshot, stale package and rollback,
- a post-test continuation phase proving residents return to ordinary. Life.

These are **acceptance targets**, not claims that 1,000 workers or the 24-hour run have already passed.

## 6. Package, app and client acceptance

Treat these as separate gates:

- canonical package identity and content digest,
- dependency pins and compatible schema domain,
- publisher signature. And trust verification,
- package admission and mount receipt,
- complete signed asset manifest,
- exact-current-payload UI audit pass,
- launch. Proof and application registry/discovery,
- real client witness on the target Qt/phone surface,
- rollback/recovery evidence.

A GitHub Release, BLAKE3 digest, Ed25519 signature or valid manifest alone does not establish all the other claims.

## 7. Preserve negative evidence

Failed workflows, skipped steps, refusals, timeouts, unavailable tests and incomplete scans remain recorded.

A later success is a new event.

it does not erase the earlier failure.

“Not found in this repo” is not “does not exist anywhere.” An owner-reported result is distinguished from a source-backed or independently measured result.
