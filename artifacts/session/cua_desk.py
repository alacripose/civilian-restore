from __future__ import annotations

import json
import os
import pathlib
import subprocess
import time
import uuid

import cua_ticket

ROOT = pathlib.Path(os.environ.get("CUA_DESK_ROOT", "/var/lib/agent/desk"))
AUTH = ROOT / "authorizations.jsonl"
RELAY_LOG = pathlib.Path("/srv/deadlock-classic/session/relay-server.jsonl")
VERIFIER = pathlib.Path(os.environ.get("CUA_DESK_VERIFIER", "/opt/cua-driver/tools/desk_verify_manifest.py"))
VENV = pathlib.Path("/srv/deadlock-classic/venv/bin/python")
TTL = 900

VERBS = {
    "manifest.sign": {"verification": "manifest.verifies", "scope": "dual signature over the match manifest"},
    "session.connect": {"verification": "relay.records-client", "scope": "client dials the relay tunnel"},
}


class Refusal(Exception):
    def __init__(self, code: str, detail: str) -> None:
        super().__init__(code)
        self.code = code
        self.detail = detail


def _now() -> float:
    return round(time.time(), 3)


def _rows(path: pathlib.Path) -> list:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _append(path: pathlib.Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")


def authorize(act: str, ticket_id: str) -> dict:
    if act not in VERBS:
        raise Refusal("ActUnknown", f"{act} is not a desktop verb")
    latest = {}
    for row in _rows(cua_ticket.TICKETS):
        latest[row.get("ticket")] = row
    ticket = latest.get(ticket_id)
    if ticket is None:
        raise Refusal("TicketUnknown", f"{ticket_id} is not in the ledger")
    if ticket.get("state") != "OPEN":
        raise Refusal("TicketClosed", f"{ticket_id} is {ticket.get('state')}")
    if ticket.get("verb") != act:
        raise Refusal("ActMismatch", f"{ticket_id} authorizes {ticket.get('verb')}, not {act}")
    for row in _rows(AUTH):
        if row.get("ticket") == ticket_id and row.get("state") == "open":
            _append(AUTH, dict(row, state="superseded", superseded_at=_now()))
    row = {
        "schema": "civilian.desk-authorization/1",
        "nonce": uuid.uuid4().hex,
        "act": act,
        "ticket": ticket_id,
        "scope": VERBS[act]["scope"],
        "verification": VERBS[act]["verification"],
        "issued_at": _now(),
        "expires_at": _now() + TTL,
        "state": "open",
    }
    _append(AUTH, row)
    return row


def pending() -> dict:
    latest = {}
    for row in _rows(AUTH):
        latest[row.get("nonce")] = row
    open_rows = [row for row in latest.values()
                 if row.get("state") == "open" and row.get("expires_at", 0) > _now()]
    return {"schema": "civilian.desk-authorization/1", "pending": open_rows}


def _verify_manifest(payload: dict) -> dict:
    if not VENV.is_file():
        return {"ok": False, "error": "verifier-python-absent"}
    handle = ROOT / f"manifest-{uuid.uuid4().hex}.json"
    handle.parent.mkdir(parents=True, exist_ok=True)
    handle.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
    try:
        out = subprocess.run([str(VENV), str(VERIFIER), str(handle)], capture_output=True,
                             text=True, timeout=120)
    finally:
        handle.unlink(missing_ok=True)
    if out.returncode != 0:
        return {"ok": False, "error": "verifier-failed", "stderr": out.stderr[-300:]}
    try:
        return json.loads(out.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"ok": False, "error": "verifier-unreadable", "stdout": out.stdout[-300:]}


def _verify_relay(issued_at: float, payload: dict) -> dict:
    rows = _rows(RELAY_LOG)
    for row in rows:
        if row.get("kind") != "relay.connected":
            continue
        stamp = row.get("at", "")
        try:
            epoch = time.mktime(time.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
        except ValueError:
            continue
        if epoch + 5 < issued_at:
            continue
        return {"ok": True, "relay_connected_at": stamp, "peer": row.get("peer")}
    return {"ok": False, "error": "no-relay-connection-after-authorization",
            "rows_seen": len(rows), "since": issued_at, "payload": payload.get("evidence", [])}


def submit(path: str) -> dict:
    payload = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    act = payload.get("act", "")
    nonce = payload.get("nonce", "")
    latest = {row.get("nonce"): row for row in _rows(AUTH)}
    row = latest.get(nonce)
    if row is None:
        raise Refusal("AuthorizationUnknown", f"{nonce} was never issued")
    if row.get("state") != "open":
        raise Refusal("AuthorizationUsed", f"{nonce} was already spent")
    if row.get("expires_at", 0) <= _now():
        raise Refusal("AuthorizationExpired", f"{nonce} expired")
    if act != row.get("act"):
        raise Refusal("ActMismatch", f"{nonce} authorizes {row.get('act')}, not {act}")
    ticket_id = row["ticket"]
    latest_ticket = {r.get("ticket"): r for r in _rows(cua_ticket.TICKETS)}.get(ticket_id)
    if latest_ticket is None or latest_ticket.get("state") != "OPEN":
        raise Refusal("TicketClosed", f"{ticket_id} is not open")
    if payload.get("error"):
        _append(AUTH, dict(row, state="failed", failed_at=_now(), why=str(payload.get("error"))))
        raise Refusal("ExecutorFailed",
                      str(payload.get("error")) + ": " + str(payload.get("detail", ""))[:300])
    if act == "manifest.sign":
        observed = _verify_manifest(payload)
        postcondition = "the dual signature over the manifest verifies against the trust keys"
    else:
        observed = _verify_relay(float(row["issued_at"]), payload)
        postcondition = "the host relay log records a client connection after the authorization"
    state = "HELD" if observed.get("ok") else "ABSENT"
    closed = cua_ticket.close(latest_ticket, state, int(time.time()), postcondition,
                             "witness:" + (observed.get("error") or VERBS[act]["verification"]))
    body = cua_ticket.emit(closed)
    receipt = {
        "schema": "civilian.receipt/1",
        "ticket": ticket_id,
        "act": act,
        "state": state,
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "postcondition": postcondition,
        "evidence": [f"executor:desk.control-surface", f"authorization:{nonce}",
                     f"verification:{VERBS[act]['verification']}"],
        "observed": observed,
        "artifact": body["artifact"],
        "digest": body["digest"],
    }
    cua_ticket.RECEIPTS.parent.mkdir(parents=True, exist_ok=True)
    with cua_ticket.RECEIPTS.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(receipt, sort_keys=True) + "\n")
    _append(AUTH, dict(row, state="spent", spent_at=_now(), receipt=receipt["digest"]))
    return receipt


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "pending":
        print(json.dumps(pending(), indent=1))
    elif len(sys.argv) > 3 and sys.argv[1] == "authorize":
        print(json.dumps(authorize(sys.argv[2], sys.argv[3]), indent=1))
    elif len(sys.argv) > 2 and sys.argv[1] == "submit":
        print(json.dumps(submit(sys.argv[2]), indent=1))
    else:
        print(json.dumps({"verbs": VERBS, "pending": pending()["pending"]}, indent=1))
