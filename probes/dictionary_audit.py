import argparse
import io
import json
import re
import sys
import threading
import time
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

SCHEMA = "civilian-restore.dictionary-audit/1"
FAMILY_SCHEMA = "civilian-restore.dictionary-audit.family/1"
PORT = 5330
ABSOLUTE = re.compile(r"[A-Za-z]:\\\\|[A-Za-z]:\\|/srv/|/home/")
STALE_HOURS = 72


def load_checker(path: Path):
    spec = spec_from_file_location("ui_prose", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def dictionary_of(checker):
    words = sorted(checker.vocabulary())
    phrases = []
    for name in ("PHRASES", "PHRASES_CORE", "BANNED_PHRASES"):
        for value in getattr(checker, name, ()) or ():
            if isinstance(value, str):
                phrases.append(value.lower())
    return {"words": words, "phrases": sorted(set(phrases))}


def age_hours(at):
    if not at:
        return None
    try:
        stamp = datetime.strptime(at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None
    return round((datetime.now(timezone.utc) - stamp).total_seconds() / 3600.0, 1)


def states_of(inventory):
    rules = inventory.get("rules") or {}
    hits = inventory.get("hits")
    if hits is None:
        hits = sum(int(v or 0) for v in rules.values())
    driver = inventory.get("driver") or {}
    leaked = sum(1 for key in (inventory.get("strings") or {}) if ABSOLUTE.search(key))
    age = age_hours(inventory.get("at"))
    refusals = []
    if hits:
        refusals.append("copy_held")
    if leaked:
        refusals.append("absolute-path-leaked")
    if (driver.get("state") or "unknown") != "staged":
        refusals.append("driver-absent")
    return {
        "project": inventory.get("project"),
        "root": inventory.get("root"),
        "at": inventory.get("at"),
        "visible": inventory.get("visible"),
        "hits": hits,
        "by_rule": {k: int(v or 0) for k, v in sorted(rules.items())},
        "cleanliness": "refused" if hits else "clean",
        "freshness": "unknown" if age is None else ("stale" if age > STALE_HOURS else "current"),
        "age_hours": age,
        "driver": driver.get("state") or "unknown",
        "absolute_paths": leaked,
        "refusals": refusals,
    }


def family(prose_root: Path):
    report = {"schema": FAMILY_SCHEMA,
              "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "prose_root": str(prose_root), "projects": []}
    if not prose_root.exists():
        report["refusal"] = "prose-root-absent"
        return report
    for path in sorted(prose_root.glob("*/inventory.json")):
        try:
            inventory = json.load(io.open(path, encoding="utf-8"))
        except (OSError, ValueError):
            report["projects"].append({"project": path.parent.name, "refusals": ["inventory-unreadable"]})
            continue
        report["projects"].append(states_of(inventory))
    report["count"] = len(report["projects"])
    report["clean"] = sum(1 for p in report["projects"] if not p.get("refusals"))
    report["refused"] = report["count"] - report["clean"]
    return report


def audit(inventory_path: Path, checker_path: Path):
    report = {"schema": SCHEMA, "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    checker = load_checker(checker_path)
    dictionary = dictionary_of(checker)
    report["dictionary"] = {"words": len(dictionary["words"]), "phrases": len(dictionary["phrases"])}

    if not inventory_path.exists():
        report["inventory"] = {"path": str(inventory_path), "state": "absent",
                               "refusal": "inventory-absent"}
        report["cleanliness"] = {"state": "unknown", "refusal": "inventory-absent"}
        report["freshness"] = {"state": "unknown"}
        report["driver"] = {"state": "unknown"}
        report["hygiene"] = {"state": "unknown"}
        report["refusals"] = ["inventory-absent"]
        return report

    inventory = json.load(io.open(inventory_path, encoding="utf-8"))
    state = states_of(inventory)
    report["inventory"] = {
        "path": inventory_path.name,
        "state": "present",
        "at": state["at"],
        "project": state["project"],
        "root": state["root"],
        "visible": state["visible"],
        "hits": state["hits"],
        "counted": sum(state["by_rule"].values()),
        "documents": len(inventory.get("documents") or []),
    }
    report["cleanliness"] = {"state": state["cleanliness"], "hits": state["hits"],
                             "by_rule": state["by_rule"]}
    if state["hits"]:
        report["cleanliness"]["refusal"] = "copy_held"
    report["freshness"] = {"state": state["freshness"], "at": state["at"],
                           "age_hours": state["age_hours"]}
    report["driver"] = {"state": state["driver"],
                        "detail": (inventory.get("driver") or {}).get("detail")}
    if state["driver"] != "staged":
        report["driver"]["refusal"] = "driver-absent"
    report["hygiene"] = {"state": "refused" if state["absolute_paths"] else "clean",
                         "absolute_paths": state["absolute_paths"]}
    if state["absolute_paths"]:
        report["hygiene"]["refusal"] = "absolute-path-leaked"

    texts = []

    def walk(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "text" and isinstance(value, str):
                    texts.append(value)
                else:
                    walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(inventory.get("strings"))
    walk(inventory.get("hits_detail"))
    word_hits = {}
    phrase_hits = {}
    for text in texts:
        low = text.lower()
        for word in dictionary["words"]:
            if re.search(r"\b" + re.escape(word) + r"\b", low):
                word_hits[word] = word_hits.get(word, 0) + 1
        for phrase in dictionary["phrases"]:
            if phrase in low:
                phrase_hits[phrase] = phrase_hits.get(phrase, 0) + 1
    report["dictionary"].update({
        "texts": len(texts),
        "by_word": dict(sorted(word_hits.items(), key=lambda r: -r[1])[:10]),
        "by_phrase": dict(sorted(phrase_hits.items(), key=lambda r: -r[1])[:10]),
        "words_found": sum(word_hits.values()),
        "phrases_found": sum(phrase_hits.values()),
    })
    report["refusals"] = [code for part in ("inventory", "cleanliness", "driver", "hygiene")
                          for code in [report[part].get("refusal")] if code]
    return report


SEMANTICS = (
    "A finding is a prose paragraph that the family checker's own rules refuse. "
    "The rule application lives in tools/prose_assert.py, which tools/prose_gate.py "
    "imports too, so the two readings cannot drift. A held artifact is declared "
    "verbatim by its owner. Its findings are listed and totalled separately, because "
    "the artifact is not edited. Exit status is 0 when the failure count is 0, and held "
    "findings never become failures."
)


def shared_rules():
    path = Path(__file__).resolve().parent.parent / "tools" / "prose_assert.py"
    spec = spec_from_file_location("prose_assert", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def measure(path: Path, checker, held: bool, document: bool):
    import hashlib

    raw = path.read_bytes()
    try:
        body = raw.decode("utf-8")
        encoding = "utf-8"
    except UnicodeDecodeError:
        body = raw.decode("utf-8", errors="replace")
        encoding = "utf-8-lossy"
    findings, paragraphs = shared_rules().findings_of(body, checker, document=document)
    return {
        "schema": "civilian-restore.dictionary-audit.text/2",
        "artifact": path.name,
        "held": held,
        "bytes": len(raw),
        "lines": raw.count(b"\n") + 1,
        "encoding": encoding,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "paragraphs": len(paragraphs),
        "findings": len(findings),
        "by_rule": dict(sorted(
            (rule, sum(1 for f in findings if rule in f["rules"]))
            for rule in sorted({r for f in findings for r in f["rules"]}))),
        "detail": findings,
        "absolute_paths": len(ABSOLUTE.findall(body)),
    }


def rows(report):
    return [
        ("inventory", report["inventory"]["state"], str(report["inventory"].get("at") or "")),
        ("cleanliness", report["cleanliness"]["state"], f"{report['cleanliness'].get('hits')} hit(s)"),
        ("freshness", report["freshness"]["state"], f"{report['freshness'].get('age_hours', '?')} h"),
        ("driver", report["driver"]["state"], str(report["driver"].get("detail") or "")),
        ("hygiene", report["hygiene"]["state"], f"{report['hygiene'].get('absolute_paths')} path(s)"),
        ("dictionary", f"{report['dictionary']['words']} word(s)",
         f"{report['dictionary'].get('words_found')} occurrence(s)"),
    ]


def page(report):
    cells = "".join(
        f"<tr><td>{name}</td><td>{state}</td><td>{detail}</td></tr>"
        for name, state, detail in rows(report)
    )
    refusal = ", ".join(report["refusals"]) or "none"
    return (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<title>dictionary audit</title><style>"
        "body{background:#11151a;color:#d7dee8;font:14px/1.5 system-ui;padding:24px}"
        "table{border-collapse:collapse;margin-top:12px}"
        "th,td{border:1px solid #2a323c;padding:6px 10px;text-align:left}"
        ".state{font-weight:600}</style></head><body "
        "data-popit=\"dictionary-audit\">"
        "<h1>dictionary audit</h1>"
        f"<p>refused by name: <span class=\"state\">{refusal}</span></p>"
        "<table id=\"rule-table\"><thead><tr><th>reading</th><th>state</th><th>detail</th></tr>"
        f"</thead><tbody>{cells}</tbody></table>"
        "</body></html>"
    )


def probe(report):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/report.json":
                body = json.dumps(report).encode("utf-8")
                kind = "application/json"
            else:
                body = page(report).encode("utf-8")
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
        checks.append(("surface-named", "data-popit=\"dictionary-audit\"" in home))
        checks.append(("surface-table", "id=\"rule-table\"" in home))
        data = json.loads(urllib.request.urlopen(base + "/report.json", timeout=5).read().decode("utf-8"))
        checks.append(("report-schema", data.get("schema") == SCHEMA))
        checks.append(("report-rows", len(rows(data)) == 6))
        checks.append(("refusals-named", isinstance(data.get("refusals"), list)))
    finally:
        server.shutdown()
        server.server_close()
    failed = [name for name, ok in checks if not ok]
    reason = "surface-absent" if "surface-named" in failed else "probe-refused"
    print(json.dumps({"passed": len(checks) - len(failed), "failed": len(failed),
                      "blocked": 0, "checks": checks, "refusal": reason if failed else None}))
    return 0 if not failed else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("report", "probe", "family", "text"))
    parser.add_argument("--inventory")
    parser.add_argument("--checker")
    parser.add_argument("--prose-root")
    parser.add_argument("--file", action="append", default=[])
    parser.add_argument("--held", action="append", default=[])
    args = parser.parse_args()
    if args.command == "text":
        if not args.file or not args.checker:
            parser.error("--file and --checker are required for text")
        checker = load_checker(Path(args.checker))
        held_names = {Path(name).name for name in args.held}
        targets = list(args.file) + [name for name in args.held if name not in args.file]
        readings = [measure(Path(name), checker, Path(name).name in held_names,
                            Path(name).suffix.lower() == ".md")
                    for name in targets]
        for reading in readings:
            state = "held" if reading["held"] else "checked"
            print(f"{reading['artifact']:34s} {state:7s} {reading['findings']:>3d} finding(s) "
                  f"{reading['bytes']} bytes {reading['lines']} lines sha256:{reading['sha256'][:12]}")
        held_findings = sum(r["findings"] for r in readings if r["held"])
        failures = sum(r["findings"] for r in readings if not r["held"])
        checked = sum(1 for r in readings if not r["held"])
        failing = ",".join(sorted(r["artifact"] for r in readings
                                  if not r["held"] and r["findings"]))
        print(f"docs_checked={checked} held_files={len(readings) - checked} "
              f"held_findings={held_findings} failures={failures} suppressed=0 "
              f"failing=[{failing}]")
        print(SEMANTICS)
        print(json.dumps({"schema": readings[0]["schema"] if readings else None,
                          "files": len(readings), "held_findings": held_findings,
                          "failures": failures, "readings": readings}, indent=2))
        return 0 if failures == 0 else 1
    if args.command == "family":
        if not args.prose_root:
            parser.error("--prose-root is required for family")
        report = family(Path(args.prose_root))
        for project in report["projects"]:
            code = ",".join(project.get("refusals") or []) or "clean"
            print(f"{str(project.get('project')):24s} {str(project.get('cleanliness')):8s} "
                  f"{str(project.get('hits')):>5s} hit  {str(project.get('driver')):8s} "
                  f"{str(project.get('age_hours')):>6s} h  {code}")
        print(f"projects {report.get('count')} clean {report.get('clean')} refused {report.get('refused')}")
        return 0 if not report.get("refused") else 1
    if not args.inventory or not args.checker:
        parser.error("--inventory and --checker are required")
    report = audit(Path(args.inventory), Path(args.checker))
    if args.command == "probe":
        return probe(report)
    for name, state, detail in rows(report):
        print(f"{name:14s} {state:10s} {detail}")
    print(f"refused by name: {', '.join(report['refusals']) or 'none'}")
    return 0 if not report["refusals"] else 1


if __name__ == "__main__":
    sys.exit(main())
