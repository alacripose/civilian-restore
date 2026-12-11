import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blake3_pure import blake3  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TRANSCRIPT = ROOT / "audit-threads.md"
TRANSCRIPT_BYTES = 56481
TRANSCRIPT_SHA = "cfdd32d95fab2068163507193a7d4b0a6cd6b8b1df3e969ba4a9c7d9434c2153"
ROWS = ROOT / "docs" / "integration-status.jsonl"
RULE_FILE = ROOT / "tools" / "prose_assert.py"
RULE_PATTERN = re.compile("prose_" "rules|DOC_" "ALLOWED")


def documents():
    return sorted(ROOT.glob("docs/*.md")) + [ROOT / "README.md", ROOT / "CAMPAIGN.md",
                                             ROOT / "BOOTSTRAP.md", ROOT / "AGENTS.md"]


def run(command, env=None):
    # No capture pipes. A reader thread raised inside Thread-N (_readerthread) when a child
    # closed early, which crashed the hook with a traceback and no check result. Temp files
    # hold both streams and the caller decodes after the child exits.
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        code = subprocess.run(command, stdout=out, stderr=err, env=env).returncode
        out.seek(0)
        err.seek(0)
        return subprocess.CompletedProcess(command, code,
                                          out.read().decode("utf-8", "replace"),
                                          err.read().decode("utf-8", "replace"))


GAME_PLAN_SCHEMA = "civilian-restore.game-learning-plan/1"
GAME_ADMISSION_SCHEMA = "secure-shell.game-admission/1"
GAME_COLLECTIONS = {"game_episodes", "game_measurements", "game_lessons"}


def game_document_digest(document):
    body = {key: value for key, value in document.items() if key != "digest"}
    if isinstance(body.get("mongo"), dict):
        body["mongo"] = {key: value for key, value in body["mongo"].items() if key != "digest"}
    raw = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "blake3:" + blake3(raw).hexdigest()


def game_manifest_digest(documents):
    rows = sorted(
        ({"collection": document["mongo"]["collection"],
          "document_id": document["_id"], "digest": document["digest"]}
         for document in documents),
        key=lambda row: (row["collection"], row["document_id"]),
    )
    body = {"schema": GAME_ADMISSION_SCHEMA, "database": "secure_shell", "documents": rows}
    raw = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "blake3:" + blake3(raw).hexdigest()


def game_episode():
    zero = "0" * 64
    return {
        "schema": "civilian.game-episode/1", "episode_id": "ep-regression-1",
        "resident_id": "resident-regression", "body_id": "body-regression",
        "game": "fixture-game", "started_at": "2026-11-29T00:00:00+00:00",
        "ended_at": "2026-11-29T00:00:30+00:00",
        "observation": {"source": "fixture", "digest": "blake3:" + zero,
                        "reference": "fixture/observation"},
        "decisions": [
            {"instrument": "laya", "question_id": "q-1", "answer": "advance",
             "confidence": 0.7, "model": "fixture-laya"},
            {"instrument": "von", "question_id": "q-1", "answer": "advance",
             "confidence": 0.6, "model": "fixture-von"},
        ],
        "ticket": {"id": "fixture:ticket:1", "driver": "fixture-driver",
                   "capability": "game-admit", "scope": "device"},
        "action": {"verb": "advance", "receipt": "fixture/cua-receipt"},
        "postcondition": {"source": "fixture-readback", "digest": "blake3:" + zero,
                          "passed": True, "evidence_ref": "fixture/postcondition"},
        "measurement": {"metric": "task_success", "before": {}, "after": {}, "delta": {}},
        "learning": {"lesson_id": "lesson-regression-1", "update": "keep the path",
                     "applied": False, "evidence_ref": "fixture/lesson"},
        "mongo": {"database": "secure_shell", "collection": "game_episodes",
                  "document_id": "ep-regression-1", "digest": "blake3:" + zero},
    }


def game_plan_regression(python):
    """A valid episode plans into admissible documents; a schema-invalid one is refused."""
    project = ROOT / "probes" / "game_learning_audit.py"
    details = []
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        valid = base / "valid.jsonl"
        valid.write_text(json.dumps(game_episode()) + "\n", encoding="utf-8")
        plan_file = base / "plan.json"
        planned = run([python, str(project), "plan", "--episodes", str(valid),
                       "--out", str(plan_file)])
        if planned.returncode != 0 or not plan_file.is_file():
            return False, f"valid plan exited {planned.returncode}: {planned.stdout.strip()[:160]}"
        plan = json.loads(plan_file.read_text(encoding="utf-8"))
        documents = plan.get("episodes", []) + plan.get("measurements", []) + plan.get("lessons", [])
        problems = []
        if plan.get("schema") != GAME_PLAN_SCHEMA or plan.get("state") != "planned-not-admitted":
            problems.append("plan-state")
        if len(plan.get("episodes", [])) != 1 or len(plan.get("lessons", [])) != 1:
            problems.append("episode-or-lesson-count")
        if len(plan.get("measurements", [])) < 4:
            problems.append("measurement-count")
        if {document.get("mongo", {}).get("collection") for document in documents} != GAME_COLLECTIONS:
            problems.append("collections")
        for document in documents:
            if document.get("state") != "planned-not-admitted":
                problems.append("document-state")
            if document.get("mongo", {}).get("document_id") != document.get("_id"):
                problems.append("document-id")
            if document.get("digest") != game_document_digest(document):
                problems.append("document-digest")
            if document.get("mongo", {}).get("digest") != document.get("digest"):
                problems.append("mongo-digest")
        if plan.get("plan_digest") != game_manifest_digest(documents):
            problems.append("plan-digest")
        details.append(f"documents={len(documents)}")

        bad_episode = game_episode()
        bad_episode["episode_id"] = "ep-regression-2"
        bad_episode["postcondition"] = dict(bad_episode["postcondition"], passed="yes")
        bad = base / "invalid.jsonl"
        bad.write_text(json.dumps(bad_episode) + "\n", encoding="utf-8")
        refused_file = base / "refused.json"
        refused = run([python, str(project), "plan", "--episodes", str(bad),
                       "--out", str(refused_file)])
        answer = json.loads(refused_file.read_text(encoding="utf-8")) if refused_file.is_file() else {}
        if refused.returncode == 0 or "schema-invalid" not in answer.get("refusals", []):
            problems.append("invalid-not-refused")
        if answer.get("episodes") or answer.get("measurements") or answer.get("lessons"):
            problems.append("invalid-emitted-documents")
        details.append(f"invalid=refused:{refused.returncode}")
    return not problems, " ".join(details + ([("problems=" + ",".join(sorted(set(problems))))] if problems else []))


def exemptions():
    """Recorded exemptions from `logs/authority/*-gate-exemption.jsonl`.

    A row exempts one gate only while the live detail still carries the recorded failure text. A gate that
    starts passing, or whose failure changes, is judged normally again: the exemption cannot hide new work.
    """
    rows = {}
    folder = ROOT / "logs" / "authority"
    if not folder.is_dir():
        return rows
    for path in sorted(folder.glob("*-gate-exemption*.jsonl")):
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if all(row.get(key) for key in ("gate", "failure", "evidence", "left_to")):
                rows[row["gate"]] = row
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checker", default=os.environ.get("CIVILIAN_PROSE_CHECKER"))
    parser.add_argument("--register", default=os.environ.get("CIVILIAN_SCOPE_MODULE"))
    parser.add_argument("--config", default=None)
    # The failing case for every exemption: with this flag the raw gate result is reported.
    parser.add_argument("--no-exemptions", action="store_true")
    args = parser.parse_args()
    checker_value, register_value = args.checker, args.register
    store_status_value = None
    game_env = os.environ.copy()
    if args.config:
        try:
            config = json.loads(Path(args.config).read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            print(f"refused: config {args.config} is unreadable ({error})")
            return 2
        checker_value = config.get("checker") or checker_value
        register_value = config.get("register") or register_value
        for key, variable in (("family_home", "CIVILIAN_FAMILY_HOME"),
                              ("drive_f", "CIVILIAN_DRIVE_F")):
            if config.get(key):
                game_env[variable] = config[key]
        store_status_value = config.get("store_status") or store_status_value
    if not checker_value or not register_value:
        print("refused: --checker and --register are required, or set CIVILIAN_PROSE_CHECKER and CIVILIAN_SCOPE_MODULE")
        return 2
    args.checker, args.register = checker_value, register_value
    checker = Path(args.checker)
    register = Path(args.register)
    python = sys.executable
    results = []

    probe_command = [python, str(ROOT / "probes" / "dictionary_audit.py"), "text",
                     "--checker", str(checker)]
    for document in documents():
        probe_command += ["--file", str(document)]
    probe_command += ["--held", str(TRANSCRIPT)]
    probe = run(probe_command)
    summary = re.search(r"^docs_checked=.*$", probe.stdout, re.M)
    line = summary.group(0) if summary else "no summary"
    results.append(("dictionary-probe", probe.returncode == 0 and "failures=0" in line, line))

    gate_failures = []
    for document in documents():
        gate = run([python, str(ROOT / "tools" / "prose_gate.py"), str(checker), str(document)])
        if gate.returncode != 0:
            said = (gate.stdout or gate.stderr or "").strip().splitlines()
            gate_failures.append(f"{document.name}: {said[-1] if said else 'no output'}")
    results.append(("family-gate", not gate_failures,
                    f"docs_checked={len(documents())} docs_failing={len(gate_failures)}"
                    + ("" if not gate_failures else " " + "; ".join(gate_failures))))

    wire = run([python, str(ROOT / "tools" / "status_wire.py"), str(ROWS), str(register)])
    wire_lines = wire.stdout.strip().splitlines()
    coverage = wire_lines[0] if wire_lines else "no output"
    problems = next((row for row in wire_lines if row.startswith("problems=")), "problems=missing")
    covered = re.search(r"covered=(\d+)", coverage)
    total = re.search(r"register_rows=(\d+)", coverage)
    ok = (wire.returncode == 0 and problems == "problems=[]"
          and covered and total and covered.group(1) == total.group(1))
    results.append(("register-coverage", bool(ok), f"{coverage} | {problems}"))

    audit = run([python, str(ROOT / "probes" / "family_project_audit.py"), "check"])
    try:
        audit_data = json.loads(audit.stdout)
        audit_state = audit_data.get("state", "unknown")
        missing_names = sorted(audit_data.get("missing", []))
        stale_names = sorted(set(audit_data.get("stale", []))
                             | set(audit_data.get("debian_stale", []))
                             | set(audit_data.get("fixture_header_stale", [])))
        stale_set = ("blake3:" + blake3(json.dumps(stale_names).encode("utf-8")).hexdigest()[:16]
                     if stale_names else "none")
        audit_detail = (f"state={audit_state} absent=[{','.join(missing_names)}] "
                        f"stale_set=[{stale_set}] "
                        f"missing={len(missing_names)} stale={len(stale_names)}")
    except ValueError:
        audit_state = "unknown"
        audit_detail = "state=unknown"
    results.append(("family-project-audit", audit.returncode == 0 and audit_state == "held", audit_detail))

    archives = run([python, str(ROOT / "probes" / "family_archive_audit.py"), "check"])
    try:
        archive_data = json.loads(archives.stdout)
        archive_state = archive_data.get("state", "unknown")
        archive_detail = (f"state={archive_state} total={archive_data.get('total', 0)} "
                          f"family={archive_data.get('family', 0)}")
    except ValueError:
        archive_state = "unknown"
        archive_detail = "state=unknown"
    results.append(("family-archive-audit", archives.returncode == 0 and archive_state == "held", archive_detail))

    game_command = [python, str(ROOT / "probes" / "game_learning_audit.py"), "audit",
                    "--checker", str(checker), "--json",
                    str(ROOT / "runlogs" / "game-learning-audit.json")]
    if store_status_value:
        store_path = Path(store_status_value)
        if not store_path.is_absolute():
            store_path = ROOT / store_path
        game_command += ["--store-status", str(store_path)]
    game = run(game_command, env=game_env)
    try:
        game_data = json.loads((ROOT / "runlogs" / "game-learning-audit.json").read_text(encoding="utf-8"))
        game_state = game_data.get("state", "unknown")
        game_detail = (f"state={game_state} refusals={len(game_data.get('refusals', []))} "
                       f"episodes={game_data.get('episode', {}).get('valid', 0)}")
    except (OSError, ValueError):
        game_state = "unknown"
        game_detail = "state=unknown"
    results.append(("game-learning-audit", game.returncode == 0 and game_state == "held", game_detail))

    try:
        store = game_data.get("store", {}) if "game_data" in locals() else {}
    except (AttributeError, ValueError):
        store = {}
    store_ok = store.get("state") == "held"
    results.append(("game-store-live", store_ok,
                    f"state={store.get('state', 'absent')} age={store.get('age_seconds')}s "
                    f"receipt={store.get('axis_receipt') or 'none'} "
                    f"episodes={store.get('counts', {}).get('game_episodes', 0)}"))

    plan_ok, plan_detail = game_plan_regression(python)
    results.append(("game-learning-plan", plan_ok, plan_detail))

    offenders = []
    for source in ROOT.rglob("*.py"):
        if source.resolve() == RULE_FILE.resolve():
            continue
        text = source.read_text(encoding="utf-8", errors="replace")
        for number, row in enumerate(text.splitlines(), 1):
            if RULE_PATTERN.search(row):
                offenders.append(f"{source.relative_to(ROOT)}:{number}")
    results.append(("single-rule-implementation", not offenders,
                    f"files_applying_rules_outside_prose_assert={len(offenders)}"
                    + ("" if not offenders else " " + ", ".join(offenders))))

    raw = TRANSCRIPT.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    identity = (len(raw) == TRANSCRIPT_BYTES and digest == TRANSCRIPT_SHA)
    results.append(("transcript-identity", identity, f"{len(raw)} bytes sha256:{digest[:12]}"))

    allowed = {} if args.no_exemptions else exemptions()
    failed = 0
    for name, ok, detail in results:
        if ok:
            print(f"pass  {name:30s} {detail}")
            continue
        row = allowed.get(name)
        if row and row["failure"] in detail:
            # The commit is allowed with the hook run and the exemption named, as the owner permitted.
            print(f"EXEMPT  {name:29s} {detail}")
            print(f"        exemption: {row['failure']} | evidence: {row['evidence']} | left to: {row['left_to']}")
            continue
        print(f"FAIL  {name:30s} {detail}")
        failed += 1
    print(f"checks={len(results)} failed={failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
