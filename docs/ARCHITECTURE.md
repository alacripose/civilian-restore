# Civilian Restore, integrated architecture

## 1. Owner architecture direction

The family projects are not separate ideas that happen to share names.

They are different implementations, services, instruments, clients and bodies participating in one resident architecture.

Treating a Minecraft civilian as an unrelated game bot, a Shploingus resident as a separate experiment.

A Dialin driver slot as a person, or a Windows client.

As a separate agent runtime is architectural drift.

There is one persistent civilian identity and one continuous history.

The family can run many residents and many execution workers, but.

It must not confuse the two.

## 2. Logical composition

```mermaid
flowchart TB
 OWNER[Owner / human participant]
 INGRESS[External ingresses: Freebuff, DeepSeek, others]
 LOCAL[Local language model and shared model services]
 DIALIN[Dialin: live speech, transcript, spectrogram, argument]
 RESIDENT[Persistent civilian identity and lived state]
 S1[System-1 CUA decision cycle]
 LAYA[Laya: typed questioning / decision instrument]
 VON[Von + dynamic classifier]
 AXIS[Unified Axis authority, tickets and proof]
 WORK[Persistent work graph, cadence and scheduler]
 DRIVERS[Attested CUA execution workers]
 BODIES[Debian / Windows / Qt / phone / Minecraft / Shploingus adapters]
 OBS[Independent observation and postcondition verification]
 STORE[Restore store, package and event streams]
 MEMORY[Durable event, evidence and resident memory]

```

OWNER <--> DIALIN

INGRESS <--> RESIDENT

LOCAL <--> RESIDENT

DIALIN <--> RESIDENT
```
 RESIDENT --> S1
```

S1 <--> LAYA

LAYA <--> VON
```
 VON --> S1
 S1 --> AXIS
 AXIS --> WORK
 WORK --> DRIVERS
 DRIVERS --> BODIES
 BODIES --> OBS
 OBS --> MEMORY
```

MEMORY <--> STORE

STORE <--> RESIDENT

WORK <--> MEMORY

DIALIN <--> STORE
```
```

This is a logical ownership/flow view, not a claim that every arrow is currently wired in production.

The first restore task records each actual edge and its source/receipt.

## 3. Resident identity and continuity

The resident's durable identity is independent of:

- model name/provider or prompt session,
- Freebuff or another ingress tool,
- CUA driver name, worker slot, process, container. Socket or host session,
- Minecraft, Shploingus, Debian, Windows, Qt. Phone or other body/client,
- Dialin call/session or current speech turn.

Resident state includes, according to the owning civilian contract.

Durable mind revision, memory/event sequence, cellular state, needs.

Beliefs, affect, intentions, relationships, commitments, skills/practice lineage, possessions/resources and body/session bindings.

Each field must be checked against its owning implementation.

The campaign must not claim full state merely because the architecture describes it.

A worker can be rescheduled without changing the civilian.

A body can disconnect without erasing the resident.

A model can be upgraded or replaced without inventing a new person.

Test completion closes the test's resources and returns the same resident to ordinary life.

## 4. System-1 and shared cognition

The decision loop is one continuous resident operation:

1.

perceive the actual body/world/client/system state with source and freshness.

2.

recover the resident's latest durable state.

3.

update belief, affect, needs and local/cellular hypotheses.

4.

generate candidates and evaluate intentions.

5.

use Laya's typed question/ballot interfaces and Von/dynamic-classifier instruments as the shared family decision layer where the decision contract requires them.

6.

retain model/classifier results as evidence with calibration, version and scope.

7.

submit the intended action to the canonical Axis authority for the exact actor, capability, target, host and scope.

8.

execute through an attested CUA driver and named body adapter.

9.

observe the actual result and independently verify the postcondition.

10.

append the decision, authorization, action, observation, refusal/failure and evidence references to durable records, then.

Update resident practice and memory.

A deterministic low-level reflex may be appropriate where the resident's contract permits it.

That does not create a second decision architecture or authorize bypassing the shared instruments when the action requires them.

Every project must explicitly map its decision path.

no unexplained local substitute is accepted.

**Do not collapse the stages:** Laya/Von output is not an Axis grant.

An intention is not an action, a CUA receipt is not automatically a true postcondition.

A postcondition witness is not automatically a durable resident-memory update.

## 5. Axis as one coherent family authority

The owner describes the star and nine-axis ladder as one conceptual Axis architecture.

The campaign follows that direction while preserving source truth:

- Shploingus defines nine typed Axis dimensions/ladder vocabularies and source-bearing coverage.
- The Java civilian prototype carries a downstream port of that typed vocabulary.
- Shploingus has a five-star matrix display projection.
- Secure Shell has a six-star receipt projection over the typed Axis system.

These are not unrelated concepts.

They are not interchangeable schemas either.

They are distinct typed parts/views in one family architecture.

Preserve every typed dimension, token, owner, provenance and consumer mapping.

Do not turn Axis into one scalar, a green/red boolean, a maximum, percentage or generic maturity score.

Do not invent a separate nine-entry `STAR_COUNT` array until the exact authoritative declaration is located.

TICKET-0010 A54-A60 already protects the nine typed dimensions and warns against collapsing counts.

This campaign adds the owner-level conceptual correction to the interpretation: preserve one Axis whole.

While documenting its source-specific typed projections.

Any wording change to TICKET-0010 must be a superseding, evidence-backed change through its own governed path.

This repository does not silently edit that branch.

## 6. CUA workforce and autonomous work

The resident is not a coding-agent session.

The CUA workforce is an execution substrate used by residents and authorized project tasks.

Its target is a large bounded pool, not one heavyweight LLM/thread per civilian.

And not a handful of fixed desktop slots masquerading as a distributed workforce.

A real work runtime needs:

- durable tasks and parent/child links,
- explicit seven-field delegation contracts where Hyperskill governs the task,
- capability-specific worker. Allocation and attestation,
- bounded fan-out, nested delegation, concurrency and resource budgets,
- streaming progress. Output and typed event records,
- retries, cancellation, partial completion, timeout and recovery semantics,
- fairness. Backpressure and worker health,
- idempotency and persistent receipts,
- resident memory/commitment updates after work outcomes.

A Freebuff-style `spawn_agents` graph is a useful reference for actual nested delegation and live worker output.

It is not the civilian system itself.

The family must connect workforce scheduling to the resident's own cognition, needs, work intentions and Axis authority.

## 7. Dialin, speech and owner interjection

Dialin is the human-facing surface for real residents.

It must distinguish at least:

- civilian/resident identity,
- authenticated active communication participant,
- ingress/client session,
- model provider,
- CUA driver. And worker slot,
- body adapter,
- voice profile/output route.

Registered or seeded does not mean live.

A driver name does not stand in for a resident.

A static persona profile does not establish identity.

The participant list must derive from actual authenticated active sessions.

The live media model needs synchronized speaker-attributed audio chunks, transcript segments, timestamps, playback state and spectrogram/waveform data derived from the same actual audio stream.

A queued WAV/TTS sentence renderer or a decorative waveform is not the same feature.

Owner interjections are ordered durable events in the shared argument/conversation.

They may alter the current discussion and produce honest response from a resident's own state and evidence.

But they do not force-cut the speaker, discard the existing turn, or automatically cancel the underlying task.

The runtime must distinguish conversational interruption from task cancellation.

## 8. Shared Restore store and clients

Secure Shell Restore owns the package/store/stream and restore architecture.

Popit Shell is the modern Windows/Qt and phone client/application layer.

The Debian server/store is not merely a Windows UI backend.

It is the portable shared operational/store surface.

The client renders the same canonical packages and streams according to its surface role.

Every body or client adapter maps to the same resident and event identities.

It cannot create a duplicate local person.

Package identity, revision/dependency pins, content digest, signature, admission, mount receipt, UI audit.

Operational proof and client witness are separate claims and must each be verified.

## 9. Application substrate and family contour

A family app is produced through its canonical factory and mutable Settings subscription/component base.

The correct path is not arbitrary HTML/JS copied into a multipurpose window or a handrolled set of buttons.

The restore must establish, through actual package and runtime evidence:

- canonical template and app factory,
- exact Settings base/dependency pin and shared component/control library,
- inherited family contour. Theme, materials, motion, DPI and layout behavior,
- signed app identity and full required asset manifest. Including icons/manifest,
- exact-payload passing UI audit,
- launch/Qt integration proof,
- discoverability and Settings subscription,
- store/stream admission. And the downstream client witness.

A valid cryptographic signature alone does not prove UI audit, launchability or correct operation.

## 10. Scope boundary

This architecture document describes the target and the mapping requirements.

It does not claim that the current Popit, Restore, Axis, Shploingus, Minecraft or other project implementations already satisfy it.

Those facts are recorded with pins and limitations in `CURRENT-EVIDENCE.md`, then.

Expanded by the CUA driver during RESTORE-0001.
