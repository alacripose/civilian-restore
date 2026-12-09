import json
import sys

sys.path.insert(0, "/opt/cua-driver/tools")
import cua_ticket

for ticket, why in (
    ("ticket:axis-selftest-1",
     "surface rehearsal run before the receipt ledger existed; not a stage act and never carried a receipt"),
    ("ticket:axis-round2",
     "surface rehearsal run before the receipt ledger existed; not a stage act and never carried a receipt"),
    ("ticket:axis-round3",
     "surface rehearsal run before the receipt ledger existed; not a stage act and never carried a receipt"),
):
    try:
        row = cua_ticket.retire(ticket, why)
        print("retired", ticket, row.get("state"))
    except cua_ticket.Refusal as refusal:
        print("refused", ticket, refusal.code, refusal.why)

print(json.dumps(cua_ticket.audit(), indent=1))
