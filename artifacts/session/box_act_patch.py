import pathlib

LOOP = pathlib.Path("/opt/cua-driver/tools/cua_loop.py")
TOOLS_ANCHOR = '                    {"name": "axis.close", "args": ["ticket_id", "state", "tick", "why", "witness"]},\n'
TOOLS_ADD = '                    {"name": "act.run", "args": ["act", "ticket_id"]},\n'
POST_ANCHOR = ('                    elif tool.startswith("axis."):\n'
               '                        import cua_ticket\n')
POST_ADD = ('                    elif tool == "act.run":\n'
            '                        import cua_act\n'
            '                        try:\n'
            '                            result = cua_act.run(str(args.get("act", "")), str(args.get("ticket_id", "")))\n'
            '                        except cua_act.Refusal as refusal:\n'
            '                            raise Refusal(refusal.code, refusal.detail) from refusal\n')

text = LOOP.read_text(encoding="utf-8")
if '"act.run"' in text:
    print("act.run already declared")
else:
    if TOOLS_ANCHOR not in text or POST_ANCHOR not in text:
        raise SystemExit("anchor missing")
    text = text.replace(TOOLS_ANCHOR, TOOLS_ANCHOR + TOOLS_ADD, 1)
    text = text.replace(POST_ANCHOR, POST_ADD + POST_ANCHOR, 1)
    LOOP.write_text(text, encoding="utf-8")
    print("act.run declared")
