# RESTORE-0002, One real resident vertical slice

**State:** dependent campaign ticket.

selection waits for RESTORE-0001 evidence

## Objective

Demonstrate the family's actual resident decision and execution stack end to end using one existing resident and one real body adapter selected from the production-path map.

Prove the intended architecture, not a mock reconstruction.

## Preconditions

- RESTORE-0001 has identified the canonical resident identity and persistent state owner.
- The selected production path is reachable and its actual caller/consumer chain is recorded.
- Laya/Von/classifier contracts and calibrations relevant to this decision are available.
- The canonical Axis authority, driver identity, capability and ticket boundary are known.
- The real body adapter and independent postcondition reader are available.
- The trusted test/evidence runner is outside the implementing agent's ability to redefine.

## Required path

`recover resident → perceive → update resident state → generate/select intention → Laya/Von/classifier instrument path → Axis authorization → attested CUA body act → independent observation/postcondition → durable event/evidence → resident memory update`

Exact substeps may differ by body, but.

Every required responsibility must map to a real existing owner and caller.

No stage may be silently skipped or replaced with an agent-authored assertion.

## Negative and continuity cases

- Deliberately submit an unsupported or unauthorized candidate and show the named refusal before the prohibited effect.
- Preserve the refusal and failed attempt in authoritative records.
- Restart/disconnect/reconnect or reassign the worker and prove the same resident identity, history and unresolved commitments continue.
- Distinguish resident decision, attempted action, actual action, observed effect and accepted proof.

## Exit evidence

Exact source pins, build/test run, Axis ticket, attested driver receipt, body result, independent postcondition, durable event/memory readback and continuity comparison.

An LLM summary, test fixture alone or screenshot-only result is insufficient.
