from __future__ import annotations

import json
import os
import pathlib
import time

SCHEMA = "civilian.being/1"
STATE = pathlib.Path(os.environ.get("CUA_BEING_STATE", "/var/lib/agent/being.json"))
FACES = ("civilian", "pilot", "god", "mob", "plant", "incarnate")


class Refusal(Exception):
    def __init__(self, code: str, detail: str) -> None:
        super().__init__(code)
        self.code = code
        self.detail = detail


def _now() -> float:
    return round(time.time(), 3)


def _empty(agent_id: str) -> dict:
    return {
        "schema": SCHEMA,
        "id": agent_id,
        "faces": ["civilian", "agent"],
        "born_at": _now(),
        "generation": 1,
        "revision": 1,
        "contexts": [],
        "history": [],
    }


def load() -> dict:
    if not STATE.is_file():
        return {}
    return json.loads(STATE.read_text(encoding="utf-8"))


def save(record: dict) -> dict:
    record["revision"] = int(record.get("revision", 1)) + 1
    STATE.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(record, sort_keys=True, indent=1)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(payload, encoding="utf-8")
    os.replace(tmp, STATE)
    return record


def adopt(agent_id: str, generation: int = 1) -> dict:
    record = load()
    if record:
        if record.get("id") != agent_id:
            raise Refusal("being-id-conflict", f"{STATE} already holds {record.get('id')}")
        return record
    record = _empty(agent_id)
    record["generation"] = generation
    return save(record)


def enter(program: str, body: str, receipt: str = "") -> dict:
    record = load()
    if not record:
        raise Refusal("being-absent", "no being record; adopt an identity first")
    for row in record["contexts"]:
        if row.get("program") == program and not row.get("exited_at"):
            raise Refusal("context-already-open", f"{program} is already entered")
    row = {
        "program": program,
        "body": body,
        "entered_at": _now(),
        "exited_at": None,
        "receipt": receipt,
    }
    record["contexts"].append(row)
    record["history"].append({"at": row["entered_at"], "event": "entered", **row})
    return save(record)


def leave(program: str, receipt: str = "") -> dict:
    record = load()
    if not record:
        raise Refusal("being-absent", "no being record")
    for row in record["contexts"]:
        if row.get("program") == program and not row.get("exited_at"):
            row["exited_at"] = _now()
            row["exit_receipt"] = receipt
            record["history"].append({"at": row["exited_at"], "event": "left", **row})
            return save(record)
    raise Refusal("context-not-open", f"{program} is not entered")


def state() -> dict:
    record = load()
    if not record:
        raise Refusal("being-absent", f"no being record at {STATE}")
    open_contexts = [r["program"] for r in record["contexts"] if not r.get("exited_at")]
    return {
        "schema": SCHEMA,
        "id": record["id"],
        "faces": record["faces"],
        "generation": record["generation"],
        "revision": record["revision"],
        "born_at": record["born_at"],
        "open_contexts": open_contexts,
        "contexts": record["contexts"],
        "history_count": len(record["history"]),
    }


def selftest() -> dict:
    original = STATE
    trial = pathlib.Path("/tmp/cua-being-selftest.json")
    if trial.exists():
        trial.unlink()
    global STATE
    STATE = trial
    try:
        adopt("driver:self", 1)
        enter("deadlock", "debian-proton:deadlock.exe", "receipt:test")
        entered = state()
        left = leave("deadlock", "receipt:test-exit")
        closed = state()
        refused = ""
        try:
            enter("deadlock", "x")
            enter("deadlock", "y")
        except Refusal as refusal:
            refused = refusal.code
        return {
            "schema": SCHEMA,
            "open_after_enter": entered["open_contexts"],
            "open_after_leave": closed["open_contexts"],
            "history": closed["history_count"],
            "refusal": refused,
            "revision": left["revision"],
        }
    finally:
        STATE = original
        if trial.exists():
            trial.unlink()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        print(json.dumps(selftest()))
    elif len(sys.argv) > 1 and sys.argv[1] == "state":
        print(json.dumps(state()))
    elif len(sys.argv) > 3 and sys.argv[1] == "enter":
        print(json.dumps(state()))
        enter(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "")
    elif len(sys.argv) > 1 and sys.argv[1] == "adopt":
        adopt(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
        print(json.dumps(state()))
    else:
        print(json.dumps(selftest()))
