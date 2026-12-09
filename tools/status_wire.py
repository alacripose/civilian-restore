import importlib.util
import io
import json
import sys
from pathlib import Path

RELATIONS = {"direct", "boundary", "nearest"}

MAPPING = {
    "layer-01-resident-identity": ("durable-identity", "direct", ""),
    "layer-02-system1-cadence": ("cadence-ticks", "direct", ""),
    "layer-03-laya-seam": ("typed-choice", "direct", ""),
    "layer-04-von-calibration": ("confidence-gate", "boundary", ""),
    "layer-05-axis-vocabulary": ("ticket-evidence", "direct", ""),
    "layer-06-cua-registration": ("ticket-evidence", "boundary", ""),
    "layer-07-body-adapters": ("life-steps", "boundary", ""),
    "layer-08-postcondition": ("deterministic-verification", "direct", ""),
    "layer-09-evidence-ledger": ("decision-ledger", "direct", ""),
    "layer-10-restore-package": ("envelope", "boundary", ""),
    "layer-11-app-factory": ("deterministic-verification", "boundary", ""),
    "layer-12-dialin-media": ("remote-audio", "boundary", ""),
    "layer-13-ingress": ("agent-to-agent", "boundary", "the register covers the remote peer call, not an ingress session"),
    "layer-14-prose-roster": ("closed-world", "nearest", "the register has no copy row, and the named-refusal rule is the closest obligation"),
}

EXEMPTIONS = {
    "being-record": "the register records no being record kind, so the map has no caller or consumer edge to carry",
    "affect-wheel": "a feeling vocabulary inside the civilian record, with no cross-project boundary",
    "gender-species-lifecycle": "the stated family sources leave this vocabulary undefined, so there is nothing to wire",
    "incarnation": "no citizen record and no incarnation path exist, so there is no edge to draw",
    "five-needs": "need decay runs inside the civilian record on the cadence layer that is cited, with no separate boundary",
    "needs-first-care": "a care ordering inside the life surface, exercised by the cited cadence layer",
    "failure-ladder": "state grading inside the civilian record, with no external consumer",
    "extended-needs": "blocked in the register, so no implementation exists to connect",
    "work-lifecycle": "decline, delegate and complete run inside the civilian record and are not a cross-project path",
    "death-corpus": "blocked in the register, and no death record exists to connect",
    "violence-court": "blocked in the register, and no adjudication path exists to connect",
    "ensoulment": "blocked in the register, and the Von substrate has no Popit binding",
    "soul-consent": "blocked in the register, and no consent path exists to connect",
    "corruption-effigies": "owed by the family and not modelled in Popit, so there is no surface to cite",
    "gaia-ecology": "blocked in the register, and no ecology record exists to connect",
    "memory-working": "blocked memory kind, with no store and no caller to connect",
    "memory-episodic": "blocked memory kind, with no store and no caller to connect",
    "memory-semantic": "blocked memory kind, with no store and no caller to connect",
    "memory-procedural": "blocked memory kind, with no store and no caller to connect",
    "memory-social": "blocked memory kind, with no store and no caller to connect",
    "memory-autobiographical": "blocked memory kind, with no store and no caller to connect",
    "per-lane-memory": "partial inside the civilian record, and the register already tracks the gap",
    "relations": "blocked social record, with no store and no caller to connect",
    "commitments": "blocked social record, with no store and no caller to connect",
    "social-contract": "partial inside the civilian record, with no external consumer",
    "subcontract-narrowing": "blocked in the register, and no child contract path exists to connect",
    "office": "blocked in the register, and no office record exists to connect",
    "apprenticeship": "blocked in the register, and skill transfer is unimplemented",
    "speech-acts": "blocked in the register, and no typed speech path exists to connect",
    "noul-condition": "a decision instrument inside the cited decision ledger surface, with no separate boundary",
    "ordinal-score": "a decision instrument inside the cited decision ledger surface, with no separate boundary",
    "duration-chain": "a deterministic solver inside the cited decision ledger surface, with no separate boundary",
    "mood-after-work": "designed only in the register, with no runtime path to connect",
    "user-enrollment": "blocked in the register, and no enrollment flow exists to connect",
    "remote-transport": "the transport is exercised through the remote audio layer, and its landing page has no separate edge",
    "resume": "an in-world earning summary, with no cross-project boundary",
    "retirement": "a lifecycle exit inside the civilian record, with no external boundary",
    "graduation": "an in-world terminal transition, with no cross-project boundary",
    "organization": "blocked in the register, and no institution record exists to connect",
    "learning-tree": "blocked in the register, and skill transfer is unimplemented",
    "materials": "blocked in the register, and work consumes no material, so there is nothing to wire",
    "cells-and-lines": "a record vocabulary proposal with no runtime path, so there is no edge to draw",
}

ORDER = ("id", "layer", "component", "owner", "role", "pin", "locator", "register_row",
         "register_relation", "register_note", "status", "integration", "caller", "consumer",
         "evidence", "refusal", "next")


def register_items(module_path: Path):
    spec = importlib.util.spec_from_file_location("civilian_scope", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    seen = {}
    for item in module.ITEMS:
        seen[item["id"]] = item
    return seen


def lines(path: Path):
    return [json.loads(line) for line in io.open(path, encoding="utf-8") if line.strip()]


def ordered(row):
    out = {key: row[key] for key in ORDER if key in row}
    for key in row:
        if key not in out:
            out[key] = row[key]
    return out


def stored_problems(rows, items):
    out = []
    for row in rows:
        if row["id"] not in MAPPING:
            continue
        stored = row.get("register_row")
        expected = MAPPING[row["id"]][0]
        if stored is None:
            continue
        if stored not in items:
            out.append(f"dangling-reference: {row['id']} cites {stored}, which is not in the pinned register")
        elif stored != expected:
            out.append(f"citation-drift: {row['id']} stores {stored} but its mapping is {expected}")
    return out


def check(rows, items, exemptions):
    problems = []
    cited = {}
    for row in rows:
        if row["id"] not in MAPPING:
            problems.append(f"{row['id']}: layer row has no mapping")
            continue
        register_row, relation, note = MAPPING[row["id"]]
        if register_row not in items:
            problems.append(f"dangling-reference: {row['id']} maps to {register_row}, which is not in the pinned register")
        if relation not in RELATIONS:
            problems.append(f"{row['id']}: relation {relation} outside {sorted(RELATIONS)}")
        if relation == "nearest" and not note:
            problems.append(f"{row['id']}: nearest citation needs a note")
        if relation != "nearest" and note and row["id"] != "layer-13-ingress":
            problems.append(f"{row['id']}: note on a non-nearest citation")
        cited.setdefault(register_row, []).append(row["id"])
    for key in exemptions:
        if key not in items:
            problems.append(f"exemption for {key}, which is not in the pinned register")
    for key in sorted(set(cited) & set(exemptions)):
        problems.append(f"both cited and exempted: {key}")
    covered = set(cited) | set(exemptions)
    for key in sorted(set(items) - covered):
        problems.append(f"coverage: {key} is neither cited by a layer row nor exempted")
    for key in sorted(covered - set(items)):
        problems.append(f"coverage: {key} is not a pinned register row")
    return cited, problems


def main():
    rows_path = Path(sys.argv[1])
    module_path = Path(sys.argv[2])
    write = "--write" in sys.argv
    drop = None
    if "--drop" in sys.argv:
        drop = sys.argv[sys.argv.index("--drop") + 1]
    items = register_items(module_path)
    rows = lines(rows_path)
    problems_before = stored_problems(rows, items)
    wired = []
    for row in rows:
        if row["id"] in MAPPING:
            register_row, relation, note = MAPPING[row["id"]]
            merged = dict(row)
            merged["register_row"] = register_row
            merged["register_relation"] = relation
            merged["register_note"] = note
            wired.append(ordered(merged))
        else:
            wired.append(row)
    exemptions = dict(EXEMPTIONS)
    if drop:
        exemptions.pop(drop, None)
    cited, problems = check(wired, items, exemptions)
    problems = problems_before + problems
    exempted = set(exemptions)
    print(f"layers={len(wired)} cited_rows={len(cited)} exempted_rows={len(exempted)} "
          f"register_rows={len(items)} covered={len(set(cited) | exempted)}")
    implemented = [key for key in sorted(exempted) if items[key]["status"] in ("wired", "partial", "designed")]
    print(f"exempted_but_implemented={len(implemented)}: {', '.join(implemented)}")
    if drop:
        print(f"dropped_row={drop} (demonstration only)")
    for key in sorted(cited):
        print(f"cited     {key:26s} {items[key]['status']:9s} {', '.join(cited[key])}")
    for key in sorted(exempted):
        print(f"exempted  {key:26s} {items[key]['status']:9s} {exemptions[key]}")
    print(f"problems={problems}")
    if write and not problems and not drop:
        with io.open(rows_path, "w", encoding="utf-8", newline="\n") as handle:
            for row in wired:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"written {rows_path}")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
