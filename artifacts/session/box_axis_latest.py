import pathlib

LOOP = pathlib.Path("/opt/cua-driver/tools/cua_loop.py")
NEW = '''def _axis_tool(tool, args, cua_ticket):
    path = cua_ticket.TICKETS
    rows = []
    if path.is_file():
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    latest = {}
    for row in rows:
        latest[row.get("ticket")] = row
    if tool == "axis.state":
        return cua_ticket.state()
    if tool == "axis.vocab":
        return {"axis_count": cua_ticket.AXIS_COUNT, "ladders": cua_ticket.LADDERS,
                "bare_claimants": list(cua_ticket.BARE_CLAIMANTS)}
    if tool == "axis.ticket":
        row = cua_ticket.ticket(
            str(args.get("ticket_id", "")), str(args.get("agent_id", "")),
            str(args.get("purpose", "")), str(args.get("verb", "")),
            int(args.get("declared_cells", 1)), int(args.get("opened_tick", 0)),
            int(args.get("closes_tick", 0)), str(args.get("commitment", "")),
            str(args.get("world", "")), str(args.get("presenter", "")),
            str(args.get("verb_basis", "")))
        return cua_ticket.emit(row)
    ticket_id = str(args.get("ticket_id", ""))
    row = latest.get(ticket_id)
    if row is None:
        raise cua_ticket.Refusal("TicketUnknown", "no ticket " + ticket_id)
    if row.get("state") != "OPEN":
        raise cua_ticket.Refusal("TicketClosed", ticket_id + " is " + str(row.get("state")))
    if tool == "axis.spend":
        return cua_ticket.emit(cua_ticket.spend(row, str(args.get("decision_id", ""))))
    if tool == "axis.close":
        closed = cua_ticket.close(row, str(args.get("state", "HELD")), int(args.get("tick", 0)),
                                  str(args.get("why", "")), str(args.get("witness", "")))
        return cua_ticket.emit(closed)
    raise cua_ticket.Refusal("tool-unknown", tool)
'''

text = LOOP.read_text(encoding="utf-8")
start = text.index("def _axis_tool(")
end = text.index("\n\nclass Refusal", start)
text = text[:start] + NEW + text[end:]
LOOP.write_text(text, encoding="utf-8")
print("axis tools read the latest row")
