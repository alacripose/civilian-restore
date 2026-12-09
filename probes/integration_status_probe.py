import argparse
import io
import json
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

SCHEMA = "civilian-restore.integration-status/1"
PORT = 5331
STATUSES = {
    "integrated-and-witnessed", "present-connected-unverified", "present-disconnected",
    "present-partial", "designed-only", "not-implemented", "blocked", "unknown", "refused",
}
ROLES = {"owns", "implements", "consumes", "presents", "witnesses", "ports", "references", "unknown"}
REQUIRED = ("id", "layer", "component", "owner", "role", "pin", "locator", "status",
            "integration", "evidence", "next")
LOCAL = ("root", "repos", "path", "folder", "directory")
PIN_LENGTH = 40


def load(path: Path):
    rows = []
    problems = []
    with io.open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            text = line.strip()
            if not text:
                continue
            try:
                row = json.loads(text)
            except ValueError:
                problems.append(f"line {number}: not json")
                continue
            missing = [field for field in REQUIRED if field not in row]
            if missing:
                problems.append(f"line {number}: missing {','.join(missing)}")
            if row.get("status") not in STATUSES:
                problems.append(f"line {number}: status {row.get('status')!r} outside the vocabulary")
            if row.get("role") not in ROLES:
                problems.append(f"line {number}: role {row.get('role')!r} outside the role set")
            pin = row.get("pin")
            if pin is not None and (len(str(pin)) not in (PIN_LENGTH, 12) or any(c not in "0123456789abcdef" for c in str(pin))):
                problems.append(f"line {number}: pin {pin!r} is not a hex revision")
            rows.append(row)
    ids = [r.get("id") for r in rows]
    if len(ids) != len(set(ids)):
        problems.append("duplicate id")
    layers = {}
    for row in rows:
        layers[row.get("layer")] = layers.get(row.get("layer"), 0) + 1
    by_status = {}
    for row in rows:
        by_status[row.get("status")] = by_status.get(row.get("status"), 0) + 1
    return rows, problems, by_status


def report(path: Path, root: Path):
    rows, problems, by_status = load(path)
    leaked = 0
    for row in rows:
        text = json.dumps(row)
        for marker in ("F:\\\\", "C:\\\\", "/srv/", "/home/"):
            if marker in text:
                leaked += 1
                break
    return {
        "schema": SCHEMA,
        "source": path.name,
        "rows": len(rows),
        "layers": len({r.get("layer") for r in rows}),
        "by_status": dict(sorted(by_status.items())),
        "problems": problems,
        "state": "refused" if problems or leaked else "clean",
        "refusal": "status-row-invalid" if problems else ("absolute-path-leaked" if leaked else None),
        "absolute_paths": leaked,
        "witnessed": by_status.get("integrated-and-witnessed", 0),
    }


def page(data):
    cells = "".join(
        f"<tr><td>{name}</td><td>{count}</td></tr>" for name, count in data["by_status"].items()
    )
    return (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<title>integration status</title><style>"
        "body{background:#11151a;color:#d7dee8;font:14px/1.5 system-ui;padding:24px}"
        "table{border-collapse:collapse;margin-top:12px}"
        "th,td{border:1px solid #2a323c;padding:6px 10px;text-align:left}</style></head>"
        "<body data-popit=\"integration-status\">"
        "<h1>integration status</h1>"
        f"<p>rows {data['rows']} over {data['layers']} layer(s). "
        f"State {data['state']}. Witnessed {data['witnessed']}.</p>"
        "<table id=\"status-table\"><thead><tr><th>status</th><th>rows</th></tr></thead>"
        f"<tbody>{cells}</tbody></table>"
        "<p>Problems are listed in the report beside this page.</p>"
        "</body></html>"
    )


def probe(data):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/report.json":
                body = json.dumps(data).encode("utf-8")
                kind = "application/json"
            else:
                body = page(data).encode("utf-8")
                kind = "text/html; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            return

    server = HTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    time.sleep(0.3)
    checks = []
    try:
        base = f"http://127.0.0.1:{PORT}"
        home = urllib.request.urlopen(base + "/", timeout=5).read().decode("utf-8")
        checks.append(("surface-named", "data-popit=\"integration-status\"" in home))
        checks.append(("surface-table", "id=\"status-table\"" in home))
        payload = json.loads(urllib.request.urlopen(base + "/report.json", timeout=5).read().decode("utf-8"))
        checks.append(("report-schema", payload.get("schema") == SCHEMA))
        checks.append(("rows-counted", payload.get("rows", 0) > 0))
        checks.append(("state-named", payload.get("state") in ("clean", "refused")))
    finally:
        server.shutdown()
        server.server_close()
    failed = [name for name, ok in checks if not ok]
    print(json.dumps({"passed": len(checks) - len(failed), "failed": len(failed), "blocked": 0,
                      "checks": checks,
                      "refusal": "surface-absent" if "surface-named" in failed else
                                 ("probe-refused" if failed else None)}))
    return 0 if not failed else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("report", "probe"))
    parser.add_argument("--rows", required=True)
    args = parser.parse_args()
    config = Path(__file__).resolve().parent.parent / "restore-manifest.json"
    root = config.parent if config.exists() else Path(".").resolve()
    data = report(Path(args.rows), root)
    if args.command == "probe":
        return probe(data)
    print(f"rows        {data['rows']}")
    print(f"layers      {data['layers']}")
    print(f"witnessed   {data['witnessed']}")
    print(f"state       {data['state']}")
    for name, count in data["by_status"].items():
        print(f"  {name:32s} {count}")
    for problem in data["problems"]:
        print(f"problem     {problem}")
    print(f"refused by name: {data['refusal'] or 'none'}")
    return 0 if data["state"] == "clean" else 1


if __name__ == "__main__":
    sys.exit(main())
