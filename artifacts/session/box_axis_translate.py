import pathlib

LOOP = pathlib.Path("/opt/cua-driver/tools/cua_loop.py")
OLD = "                        result = _axis_tool(tool, args, cua_ticket)\n"
NEW = ("                        try:\n"
       "                            result = _axis_tool(tool, args, cua_ticket)\n"
       "                        except cua_ticket.Refusal as refusal:\n"
       "                            raise Refusal(refusal.code, refusal.why) from refusal\n")

text = LOOP.read_text(encoding="utf-8")
if "except cua_ticket.Refusal as refusal:" in text:
    print("already translated")
else:
    if OLD not in text:
        raise SystemExit("anchor missing")
    LOOP.write_text(text.replace(OLD, NEW, 1), encoding="utf-8")
    print("translated")
