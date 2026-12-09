# RESTORE-0003, Continuous resident life and delegated work

**State:** dependent campaign workstream

## Objective

Connect the persistent resident's System-1 intentions and ordinary life cadence to an actual long-running work runtime.

A resident can initiate useful bounded work, delegate subwork to other authorized workers/residents, observe progress and continue across harness/client disconnection without losing identity or task state.

## Required capabilities

- resident cadence and durable lifecycle are driven by the real scheduler.
- work intentions become durable tasks with idempotent IDs, dependencies and progress.
- nested bounded delegation with capability-scoped child contracts and worker assignment.
- concurrent workers, not just one action per Dialin line.
- live events and incremental output, not only final long-poll completion.
- cancellation vs interruption vs pause vs partial completion are separate states.
- retry/recovery and worker replacement preserve resident/task history.
- fairness, queue delay, resource use and starvation are observable.
- the resident can decline, rest, ask for help or change plans without losing continuity.
- code/app development uses typed DevKit/CUA capabilities and Axis tickets, not arbitrary root commands or raw agent writes.

## Constraints

Freebuff's bounded recursive orchestration is a useful reference implementation, not a required fixed limit or a substitute for family civilian life.

CUA workforce capacity must be measured against the Restore target.

Do not conflate worker count, resident count, model calls or concurrent body actions.

## Exit evidence

A real resident starts a multi-step task, delegates at least one child task, receives streamed progress, handles a failure/refusal without losing prior work, continues after the harness disconnects, and.

Resumes with the same resident/task identities and durable evidence.

Axis authority remains intact for every consequential action.
