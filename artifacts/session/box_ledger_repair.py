import json
import sys

sys.path.insert(0, "/opt/cua-driver/tools")
import cua_ticket

STEPS = [
    ("supersede", "ticket:stage-a:engine.launch", "ticket:stage-a:engine.launch.v2",
     "closed ABSENT by the first act.run before the receipt ledger existed; the executed attempt "
     "is ticket:stage-a:engine.launch.v2, which carries receipt sha256:2a6804797d551e633581a40a590d85d4fc2c3ed6a69a565800878424f6dae23e"),
    ("supersede", "ticket:stage-a:manifest.sign", "ticket:stage-a:manifest.sign.v2",
     "closed ABSENT on an executor failure (sign-failed: classic.match.build refused an empty resident "
     "list); the executed attempt is ticket:stage-a:manifest.sign.v2 with receipt "
     "sha256:0c7c80628827c527dc08cf141c6162aaab22f54f8ffc84dbe947ae96e6ac25d8. v1 keeps its own ABSENT receipt"),
    ("withdraw", "ticket:stage-a:session.connect.v2",
     "minted for a retry that was not needed; the act ran under ticket:stage-a:session.connect"),
    ("withdraw", "ticket:axis-selftest-1", "surface rehearsal before the receipt ledger existed; not a stage act"),
    ("withdraw", "ticket:axis-round2", "surface rehearsal before the receipt ledger existed; not a stage act"),
    ("withdraw", "ticket:axis-round3", "surface rehearsal; the axis surface was exercised, no receipt ledger for it"),
]

for step in STEPS:
    try:
        if step[0] == "supersede":
            result = cua_ticket.supersede(step[1], step[2], step[3])
        else:
            result = cua_ticket.withdraw(step[1], step[2])
        print(step[0], step[1], "->", result.get("state"))
    except cua_ticket.Refusal as refusal:
        print(step[0], step[1], "refused", refusal.code, refusal.why)

print(json.dumps(cua_ticket.audit(), indent=1))
