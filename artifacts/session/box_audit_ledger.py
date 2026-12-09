import json
import pathlib

WORK = pathlib.Path("/var/lib/agent/work")
DESK = pathlib.Path("/var/lib/agent/desk")


def rows(path):
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


tickets = rows(WORK / "tickets.jsonl")
receipts = rows(WORK / "receipts.jsonl")
auths = rows(DESK / "authorizations.jsonl")

print("TICKET ROWS", len(tickets))
for row in tickets:
    print(f"  {row.get('ticket'):48s} {row.get('state'):12s} {row.get('verb'):22s} {row.get('digest', '')[:24]}")

print("RECEIPT ROWS", len(receipts))
for row in receipts:
    print(f"  {row.get('ticket'):48s} {row.get('state'):8s} {row.get('digest')}")

latest = {}
for row in tickets:
    latest[row.get("ticket")] = row
receipt_by_ticket = {}
for row in receipts:
    receipt_by_ticket.setdefault(row.get("ticket"), []).append(row)

print("CLOSED WITHOUT RECEIPT")
for ticket, row in sorted(latest.items()):
    if row.get("state") in ("HELD", "ABSENT", "REFUSED", "SUPERSEDED"):
        if ticket not in receipt_by_ticket and row.get("state") != "SUPERSEDED":
            print("  ", ticket, row.get("state"), row.get("verb"))

print("RECEIPTS WITHOUT A CLOSED TICKET")
for ticket in receipt_by_ticket:
    row = latest.get(ticket)
    if row is None or row.get("state") not in ("HELD", "ABSENT", "REFUSED", "SUPERSEDED"):
        print("  ", ticket, "latest", None if row is None else row.get("state"))

print("DUPLICATE RECEIPTS PER TICKET")
for ticket, group in receipt_by_ticket.items():
    if len(group) > 1:
        print("  ", ticket, len(group))

print("CLOSURES PER ACT")
per_act = {}
for ticket, row in latest.items():
    if row.get("state") in ("HELD", "ABSENT", "REFUSED", "SUPERSEDED"):
        per_act.setdefault(row.get("verb"), []).append((ticket, row.get("state")))
for act, group in sorted(per_act.items()):
    print("  ", act, group)

print("AUTHORIZATIONS")
for row in auths:
    print(f"  {row.get('nonce')[:12]} {row.get('ticket'):44s} {row.get('state'):11s} receipt={str(row.get('receipt'))[:24]} why={row.get('why')}")
