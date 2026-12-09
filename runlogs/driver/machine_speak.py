"""The Debian side speaks on the open line, and the desk's own tail is printed as the record.

Runs on the machine. The words go through the desk's owner route, which archives the turn on the
line and yields the answer to the joined external harness instead of the local lane.

    python3 machine_speak.py "<message>" [rows]
"""
import json
import sys
import urllib.error
import urllib.request

DESK = "http://127.0.0.1:5207"
MESSAGE = ("Debian desk calling the Windows side over the WSL channel: the line is open here, "
           "the wish is on it, and this sentence is the message that originates on this machine.")


def post(path: str, body: dict, timeout: int = 120) -> dict:
    request = urllib.request.Request(DESK + path, data=json.dumps(body).encode(),
                                     method="POST",
                                     headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as reply:
            return {"status": reply.status, "body": json.loads(reply.read().decode("utf-8"))}
    except urllib.error.HTTPError as error:
        return {"status": error.code, "body": error.read().decode("utf-8", "replace")[:400]}


def main() -> int:
    text = sys.argv[1] if len(sys.argv) > 1 else MESSAGE
    rows = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    said = post("/api/toast/ask", {"text": text})
    print("ASK", said.get("status"), json.dumps(said.get("body"))[:500])

    state = json.loads(urllib.request.urlopen(DESK + "/api/toast", timeout=20)
                       .read().decode("utf-8"))
    for key in ("revision", "at"):
        print("DESK", key, state.get(key))
    archive = state.get("archive") or []
    if isinstance(archive, dict):
        archive = archive.get("rows") or []
    for row in archive[-rows:]:
        print("ROW", row.get("id"), row.get("kind"), row.get("role"),
              str(row.get("text"))[:160])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
