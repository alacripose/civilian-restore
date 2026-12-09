from __future__ import annotations

import hashlib
import json
import os
import pathlib
import struct
import time

DOMAIN_ARTIFACT = "planet-artifact-v1"
ARTIFACT_SCHEMA = 1
TICKET_FORMAT = "civilian.ticket/1"
STATE_ROOT = pathlib.Path(os.environ.get("CUA_TICKET_ROOT", "/var/lib/agent/work"))
TICKETS = STATE_ROOT / "tickets.jsonl"
RECEIPTS = STATE_ROOT / "receipts.jsonl"

LADDERS = {
    "evidence_grade": ["A", "B", "C", "D"],
    "certification_tier": ["bronze", "silver", "gold", "diamond", "platinum"],
    "procedural_gate": ["PASS", "FAIL", "NOT_APPLICABLE", "EXPIRED", "BLOCKED"],
    "grade": ["F", "E", "D", "C", "B", "A", "S", "SS", "SSS"],
    "org_rank": ["applicant", "associate", "member", "senior_member", "lead", "manager",
                 "senior_manager", "director", "senior_director", "vice_president",
                 "senior_vice_president", "chief_operating_officer", "president",
                 "chief_executive_officer"],
    "support_level": ["direct", "strongly_supported", "supported", "inferred", "self_reported",
                      "unverified"],
    "ticket_evidence": ["A", "B", "C", "D"],
    "prose_kind": ["definition", "obligation", "prohibition", "permission", "fact", "principle",
                   "condition", "procedure"],
    "establishment": ["active", "inactive", "stale", "unchecked", "refused"],
}
AXIS_COUNT = 9
BARE_CLAIMANTS = ("evidence_grade", "certification_tier", "grade", "org_rank", "ticket_evidence")
STATES = ("OPEN", "HELD", "ABSENT", "REFUSED")


class Refusal(Exception):
    def __init__(self, code: str, why: str) -> None:
        super().__init__(code)
        self.code = code
        self.why = why


def framed_digest(domain: str, schema: int, payload: bytes) -> str:
    header = domain.encode("utf-8") + struct.pack("<H", schema) + struct.pack("<Q", len(payload))
    return hashlib.sha256(header + payload).hexdigest()


def artifact_digest(payload: bytes) -> str:
    return framed_digest(DOMAIN_ARTIFACT, ARTIFACT_SCHEMA, payload)


def bare_token_axes(token: str) -> list:
    trimmed = (token or "").strip()
    return [name for name in BARE_CLAIMANTS if trimmed in LADDERS[name]]


def refuse_bare(token: str):
    claimants = bare_token_axes(token)
    if not claimants:
        return None
    trimmed = (token or "").strip()
    if len(claimants) == 1:
        only = claimants[0]
        return Refusal("BareTokenRefused",
                       f'bare ladder token "{trimmed}" is UNQUALIFIED — it belongs to {only} and to no '
                       f'other ladder, but a bare ladder token is a bug. Write \'{only} {trimmed}\'')
    joined = " or ".join(claimants)
    return Refusal("BareTokenRefused",
                   f'bare ladder token "{trimmed}" is AMBIGUOUS — claimed by {joined}; write the ladder '
                   f"with the token, e.g. '{claimants[0]} {trimmed}'")


def qualify(ladder: str, token: str) -> str:
    if ladder not in LADDERS:
        raise Refusal("LadderUnknown", f"{ladder} is not one of the nine ladders")
    if token not in LADDERS[ladder]:
        raise Refusal("TokenNotOnLadder", f"{token} is not a token of {ladder}")
    return f"{ladder} {token}"


def ticket(ticket_id: str, agent_id: str, purpose: str, verb: str, declared_cells: int,
           opened_tick: int, closes_tick: int, commitment: str = "", world: str = "",
           presenter: str = "", verb_basis: str = "") -> dict:
    if not ticket_id:
        raise Refusal("NoTicketId", "a ticket needs its own identity")
    if not agent_id:
        raise Refusal("NoAgent", "a ticket names the being that holds it")
    if declared_cells < 1:
        raise Refusal("BudgetExceeded", "a declared cell budget is at least one cell")
    return {
        "format": TICKET_FORMAT,
        "ticket": ticket_id,
        "commitment": commitment,
        "world": world,
        "agent": agent_id,
        "presenter": presenter,
        "purpose": purpose or "",
        "wish": purpose[5:] if (purpose or "").startswith("wish:") else "",
        "verb": verb or "",
        "verb_basis": verb_basis or "",
        "cells": {"declared": declared_cells, "used": 0},
        "window": {"opened": opened_tick, "closes": closes_tick},
        "state": "OPEN",
        "closed_tick": 0,
        "why": "",
        "witness": "",
        "evidence": [],
    }


def artifact(row: dict) -> str:
    return (f"{TICKET_FORMAT}|{row['ticket']}|{row['commitment']}|{row['agent']}|{row['purpose']}|"
            f"{row['verb']}|{row['state']}|{row['cells']['used']}/{row['cells']['declared']}|"
            f"{row['witness']}|{','.join(row['evidence'])}")


def digest(row: dict) -> str:
    return "sha256:" + artifact_digest(artifact(row).encode("utf-8"))


def spend(row: dict, decision_id: str) -> dict:
    if row["state"] != "OPEN":
        raise Refusal("TicketClosed", f"{row['ticket']} is {row['state']}")
    if row["cells"]["used"] >= row["cells"]["declared"]:
        raise Refusal("BudgetExceeded",
                      f"{row['ticket']} declared {row['cells']['declared']} cells and has spent them")
    row = json.loads(json.dumps(row))
    row["cells"]["used"] += 1
    if decision_id:
        row["evidence"].append(decision_id)
    return row


def close(row: dict, state: str, tick: int, why: str, witness: str) -> dict:
    if state not in STATES:
        raise Refusal("StateUnknown", f"{state} is not a ticket state")
    if row["state"] != "OPEN":
        raise Refusal("TicketClosed", f"{row['ticket']} is {row['state']}")
    if state == "HELD" and not witness:
        raise Refusal("CompletionByDeclaration",
                      "a ticket closes on observed evidence; no witness means unchecked, not held")
    row = json.loads(json.dumps(row))
    row["state"] = state
    row["closed_tick"] = tick
    row["why"] = why or ""
    row["witness"] = witness or ""
    return row


def selection_refusal(need: str, estimate, task: str, targets, plan_live: bool, maximum_cells: int):
    if not need:
        return Refusal("EmptyNeed", "the selection cites no need")
    if estimate is None:
        return Refusal("MissingEstimate", "the selection carries no estimate")
    if not task:
        return Refusal("NoAtomicTask", "the selection names no atomic task")
    if not targets:
        return Refusal("NoTargets", "the selection has no targets")
    if not plan_live:
        return Refusal("PlanNotLive", "the plan behind the selection is not live")
    return None


def supersede(ticket_id: str, by_ticket: str, why: str) -> dict:
    rows = [json.loads(line) for line in TICKETS.read_text(encoding="utf-8").splitlines() if line.strip()] if TICKETS.is_file() else []
    latest = {}
    for row in rows:
        latest[row.get("ticket")] = row
    row = latest.get(ticket_id)
    if row is None:
        raise Refusal("TicketUnknown", f"{ticket_id} is not in the ledger")
    if row.get("state") == "SUPERSEDED":
        raise Refusal("TicketClosed", f"{ticket_id} is already SUPERSEDED")
    replacement = latest.get(by_ticket)
    if replacement is None:
        raise Refusal("TicketUnknown", f"{by_ticket} is not in the ledger")
    if replacement.get("state") not in ("HELD", "ABSENT", "REFUSED"):
        raise Refusal("SupersedeTargetOpen", f"{by_ticket} is {replacement.get('state')}")
    record = dict(row, state="SUPERSEDED", superseded_by=by_ticket, superseded_why=why,
                  superseded_at=round(time.time(), 3))
    with TICKETS.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True) + "\n")
    return record


def withdraw(ticket_id: str, why: str) -> dict:
    rows = [json.loads(line) for line in TICKETS.read_text(encoding="utf-8").splitlines() if line.strip()] if TICKETS.is_file() else []
    latest = {}
    for row in rows:
        latest[row.get("ticket")] = row
    row = latest.get(ticket_id)
    if row is None:
        raise Refusal("TicketUnknown", f"{ticket_id} is not in the ledger")
    if row.get("state") != "OPEN":
        raise Refusal("TicketClosed", f"{ticket_id} is {row.get('state')}")
    record = dict(row, state="WITHDRAWN", withdrawn_why=why, withdrawn_at=round(time.time(), 3))
    with TICKETS.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True) + "\n")
    return record


def emit(row: dict, path: pathlib.Path = None) -> dict:
    target = path or TICKETS
    target.parent.mkdir(parents=True, exist_ok=True)
    body = dict(row, artifact=artifact(row), digest=digest(row))
    with target.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(body, sort_keys=True) + "\n")
    return body


def state(path: pathlib.Path = None) -> dict:
    target = path or TICKETS
    rows = []
    if target.is_file():
        rows = [json.loads(line) for line in target.read_text(encoding="utf-8").splitlines() if line.strip()]
    latest = {}
    for row in rows:
        latest[row.get("ticket")] = row
    current = list(latest.values())
    return {
        "format": TICKET_FORMAT,
        "axis_count": AXIS_COUNT,
        "ladders": {name: tok for name, tok in LADDERS.items()},
        "rows": len(rows),
        "tickets": len(current),
        "open": sum(1 for row in current if row.get("state") == "OPEN"),
        "held": sum(1 for row in current if row.get("state") == "HELD"),
        "absent": sum(1 for row in current if row.get("state") == "ABSENT"),
        "refused": sum(1 for row in current if row.get("state") == "REFUSED"),
        "cells_spent": sum(row.get("cells", {}).get("used", 0) for row in current),
        "store": str(target),
    }


def selftest() -> dict:
    trial = pathlib.Path("/tmp/cua-ticket-selftest.jsonl")
    if trial.exists():
        trial.unlink()
    refusals = {}
    for label, probe in (
        ("empty_need", lambda: selection_refusal("", 1, "t", ["x"], True, 4)),
        ("missing_estimate", lambda: selection_refusal("n", None, "t", ["x"], True, 4)),
        ("no_task", lambda: selection_refusal("n", 1, "", ["x"], True, 4)),
        ("no_targets", lambda: selection_refusal("n", 1, "t", [], True, 4)),
        ("plan_not_live", lambda: selection_refusal("n", 1, "t", ["x"], False, 4)),
        ("bare_token", lambda: refuse_bare("A")),
        ("bad_ladder", lambda: qualify("nonsense", "A")),
        ("bad_token", lambda: qualify("grade", "bronze")),
        ("no_cells", lambda: ticket("t", "driver:self", "wish:w1", "act", 0, 1, 9)),
    ):
        try:
            result = probe()
            if isinstance(result, Refusal):
                refusals[label] = result.code
        except Refusal as refusal:
            refusals[label] = refusal.code
    row = ticket("ticket:selftest-1", "driver:self", "wish:wish-selftest", "engine.launch",
                 2, 10, 40, commitment="commit:1", world="world:box")
    row = spend(row, "decision:1")
    refusals["budget"] = ""
    try:
        spend(spend(row, "decision:2"), "decision:3")
    except Refusal as refusal:
        refusals["budget"] = refusal.code
    try:
        close(row, "HELD", 20, "", "")
    except Refusal as refusal:
        refusals["by_declaration"] = refusal.code
    closed = close(row, "HELD", 21, "listener present", "witness:ss-27115")
    emitted = emit(closed, trial)
    observed = state(trial)
    trial.unlink()
    return {
        "format": TICKET_FORMAT,
        "axis_count": AXIS_COUNT,
        "qualified": qualify("support_level", "direct"),
        "refusals": refusals,
        "state": emitted["state"],
        "cells": emitted["cells"],
        "artifact": emitted["artifact"],
        "digest": emitted["digest"],
        "open_after_close": observed["open"],
        "ladder_examples": {name: tokens[:2] for name, tokens in LADDERS.items()},
    }


def retire(ticket_id: str, why: str) -> dict:
    rows = [json.loads(line) for line in TICKETS.read_text(encoding="utf-8").splitlines() if line.strip()] if TICKETS.is_file() else []
    latest = {}
    for row in rows:
        latest[row.get("ticket")] = row
    row = latest.get(ticket_id)
    if row is None:
        raise Refusal("TicketUnknown", f"{ticket_id} is not in the ledger")
    if row.get("state") in ("RETIRED", "SUPERSEDED"):
        raise Refusal("TicketClosed", f"{ticket_id} is already {row.get('state')}")
    record = dict(row, state="RETIRED", retired_why=why, retired_at=round(time.time(), 3))
    with TICKETS.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True) + "\n")
    return record


def audit() -> dict:
    tickets = [json.loads(line) for line in TICKETS.read_text(encoding="utf-8").splitlines() if line.strip()] if TICKETS.is_file() else []
    receipts = [json.loads(line) for line in RECEIPTS.read_text(encoding="utf-8").splitlines() if line.strip()] if RECEIPTS.is_file() else []
    latest = {}
    for row in tickets:
        latest[row.get("ticket")] = row
    covered = {}
    for row in receipts:
        covered.setdefault(row.get("ticket"), []).append(row)
    closed = ("HELD", "ABSENT", "REFUSED")
    missing = sorted(ticket for ticket, row in latest.items()
                     if row.get("state") in closed and ticket not in covered)
    orphan = sorted(ticket for ticket in covered
                    if ticket not in latest or latest[ticket].get("state") not in closed + ("SUPERSEDED",))
    duplicate_receipts = sorted(ticket for ticket, group in covered.items() if len(group) > 1)
    duplicate_closures = sorted(
        ticket for ticket in {row.get("ticket") for row in tickets}
        if sum(1 for row in tickets if row.get("ticket") == ticket
               and row.get("state") in closed) > 1)
    per_act = {}
    for ticket, row in latest.items():
        if row.get("state") in closed:
            per_act.setdefault(row.get("verb"), []).append(ticket)
    return {
        "tickets": len({row.get("ticket") for row in tickets}),
        "rows": len(tickets),
        "receipts": len(receipts),
        "closed_without_receipt": missing,
        "receipts_without_closed_ticket": orphan,
        "duplicate_receipts": duplicate_receipts,
        "duplicate_closures": duplicate_closures,
        "closures_per_act": {act: sorted(ids) for act, ids in per_act.items()},
        "superseded": sorted(t for t, row in latest.items() if row.get("state") == "SUPERSEDED"),
        "withdrawn": sorted(t for t, row in latest.items() if row.get("state") == "WITHDRAWN"),
        "retired": sorted(t for t, row in latest.items() if row.get("state") == "RETIRED"),
        "open": sorted(t for t, row in latest.items() if row.get("state") == "OPEN"),
    }


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "audit":
        print(json.dumps(audit(), indent=1))
    elif len(sys.argv) > 4 and sys.argv[1] == "supersede":
        print(json.dumps(supersede(sys.argv[2], sys.argv[3], " ".join(sys.argv[4:])), indent=1)[:400])
    elif len(sys.argv) > 3 and sys.argv[1] == "withdraw":
        print(json.dumps(withdraw(sys.argv[2], " ".join(sys.argv[3:])), indent=1)[:400])
    elif len(sys.argv) > 3 and sys.argv[1] == "retire":
        print(json.dumps(retire(sys.argv[2], " ".join(sys.argv[3:])), indent=1)[:400])
    elif len(sys.argv) > 1 and sys.argv[1] == "state":
        print(json.dumps(state(), indent=1))
    elif len(sys.argv) > 1 and sys.argv[1] == "digest":
        print(json.dumps({"framed": "sha256:" + artifact_digest(sys.argv[2].encode("utf-8")),
                          "artifact": sys.argv[2]}))
    else:
        print(json.dumps(selftest(), indent=1))
