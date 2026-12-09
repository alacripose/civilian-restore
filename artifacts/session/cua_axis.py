from __future__ import annotations

import hashlib
import json
import os
import pathlib
import time

SCHEMA = "family.axis/1"
ROOT = pathlib.Path(os.environ.get("CUA_AXIS_ROOT", "/var/lib/agent/axis"))
TICKETS = ROOT / "tickets.jsonl"
RECEIPTS = ROOT / "receipts.jsonl"
DEFAULT_TTL = 900

ACTS = {
    "engine.launch": {"mutating": True, "host": "debian", "owner": "deadlock-classic"},
    "engine.query": {"mutating": False, "host": "debian", "owner": "deadlock-classic"},
    "tunnel.matchmaking.start": {"mutating": True, "host": "debian", "owner": "deadlock-classic"},
    "tunnel.game.start": {"mutating": True, "host": "debian", "owner": "deadlock-classic"},
    "relay.serve": {"mutating": True, "host": "debian", "owner": "deadlock-classic"},
    "manifest.sign": {"mutating": True, "host": "windows", "owner": "deadlock-classic"},
    "session.connect": {"mutating": True, "host": "windows", "owner": "deadlock-classic"},
    "package.build": {"mutating": True, "host": "debian", "owner": "popit-shell"},
    "package.sign": {"mutating": True, "host": "windows", "owner": "popit-shell"},
    "package.admit": {"mutating": True, "host": "debian", "owner": "secure-shell"},
    "store.ingest": {"mutating": True, "host": "debian", "owner": "secure-shell"},
    "corpus.ingest": {"mutating": True, "host": "debian", "owner": "cua-driver"},
    "fs.write": {"mutating": True, "host": "debian", "owner": "cua-driver"},
}


class Refusal(Exception):
    def __init__(self, code: str, detail: str) -> None:
        super().__init__(code)
        self.code = code
        self.detail = detail


def _now() -> float:
    return round(time.time(), 3)


def _digest(payload) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "blake3:" + hashlib.sha256(body).hexdigest()


def _append(path: pathlib.Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")


def _rows(path: pathlib.Path) -> list:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def ticket(act: str, scope: str, actor: str, evidence=None, ttl: int = DEFAULT_TTL) -> dict:
    if act not in ACTS:
        raise Refusal("act-unknown", f"{act} is not a declared act")
    if not scope:
        raise Refusal("scope-absent", "a ticket needs the scope it authorizes")
    for row in _rows(TICKETS):
        if row.get("act") == act and row.get("state") == "open" and row.get("expires_at", 0) > _now():
            raise Refusal("ticket-already-open", f"{row['ticket_id']} authorizes {act} until {row['expires_at']}")
    issued = _now()
    body = {
        "schema": SCHEMA,
        "kind": "ticket",
        "act": act,
        "scope": scope,
        "actor": actor,
        "evidence": evidence or [],
        "issued_at": issued,
        "expires_at": issued + int(ttl),
        "state": "open",
        "mutating": ACTS[act]["mutating"],
        "host": ACTS[act]["host"],
        "owner": ACTS[act]["owner"],
    }
    body["ticket_id"] = _digest(body)
    _append(TICKETS, body)
    return body


def receipt(ticket_id: str, postcondition: str, evidence=None, held: bool = True) -> dict:
    ticket = next((row for row in _rows(TICKETS) if row.get("ticket_id") == ticket_id), None)
    if ticket is None:
        raise Refusal("ticket-unknown", f"{ticket_id} is not in {TICKETS}")
    if ticket.get("state") != "open":
        raise Refusal("ticket-closed", f"{ticket_id} is {ticket.get('state')}")
    if ticket.get("expires_at", 0) <= _now():
        raise Refusal("ticket-expired", f"{ticket_id} expired at {ticket['expires_at']}")
    if not postcondition:
        raise Refusal("postcondition-absent", "a receipt states the postcondition that was observed")
    body = {
        "schema": SCHEMA,
        "kind": "receipt",
        "ticket_id": ticket_id,
        "act": ticket["act"],
        "scope": ticket["scope"],
        "actor": ticket["actor"],
        "at": _now(),
        "postcondition": postcondition,
        "evidence": evidence or [],
        "state": "held" if held else "failed",
    }
    body["receipt_id"] = _digest(body)
    _append(RECEIPTS, body)
    closed = dict(ticket, state="held" if held else "failed", closed_at=body["at"], receipt_id=body["receipt_id"])
    _append(TICKETS, closed)
    return body


def state() -> dict:
    tickets = _rows(TICKETS)
    receipts = _rows(RECEIPTS)
    open_rows = [row for row in tickets if row.get("state") == "open" and row.get("expires_at", 0) > _now()]
    return {
        "schema": SCHEMA,
        "declared_acts": sorted(ACTS),
        "tickets": len(tickets),
        "open": [{"act": row["act"], "ticket_id": row["ticket_id"], "expires_at": row["expires_at"]} for row in open_rows],
        "receipts": len(receipts),
        "held": sum(1 for row in receipts if row.get("state") == "held"),
        "failed": sum(1 for row in receipts if row.get("state") == "failed"),
    }


def selftest() -> dict:
    global ROOT, TICKETS, RECEIPTS
    original = (ROOT, TICKETS, RECEIPTS)
    ROOT = pathlib.Path("/tmp/cua-axis-selftest")
    TICKETS = ROOT / "tickets.jsonl"
    RECEIPTS = ROOT / "receipts.jsonl"
    if ROOT.exists():
        for path in ROOT.iterdir():
            path.unlink()
    try:
        refusals = {}
        try:
            ticket("nonsense.act", "x", "driver:self")
        except Refusal as refusal:
            refusals["unknown_act"] = refusal.code
        try:
            ticket("engine.launch", "", "driver:self")
        except Refusal as refusal:
            refusals["no_scope"] = refusal.code
        row = ticket("engine.launch", "udp/27115 dedicated", "driver:self", ["probe:a2s"])
        try:
            ticket("engine.launch", "again", "driver:self")
        except Refusal as refusal:
            refusals["double_ticket"] = refusal.code
        done = receipt(row["ticket_id"], "listener 27115 present", ["probe:ss"])
        try:
            receipt(row["ticket_id"], "again")
        except Refusal as refusal:
            refusals["closed_ticket"] = refusal.code
        observed = state()
        return {
            "schema": SCHEMA,
            "refusals": refusals,
            "receipt_state": done["state"],
            "open_after": observed["open"],
            "tickets": observed["tickets"],
            "receipts": observed["receipts"],
        }
    finally:
        ROOT, TICKETS, RECEIPTS = original


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "state":
        print(json.dumps(state(), indent=1))
    elif len(sys.argv) > 4 and sys.argv[1] == "ticket":
        print(json.dumps(ticket(sys.argv[2], sys.argv[3], sys.argv[4])))
    elif len(sys.argv) > 3 and sys.argv[1] == "receipt":
        print(json.dumps(receipt(sys.argv[2], sys.argv[3])))
    else:
        print(json.dumps(selftest(), indent=1))
