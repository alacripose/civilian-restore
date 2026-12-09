#!/usr/bin/env python3
"""Audit the Deadlock game-learning contract and plan its Axis/Mongo measurements.

The probe follows the documentation-audit shape already used by
`probes/dictionary_audit.py`: inventory, cleanliness, freshness, driver and
hygiene are separate readings, and every absent layer is a named refusal.

It reads the integration rows and an optional episode export. It does not open
Mongo, call Axis or run a CUA driver. The `plan` command produces the documents
that an Axis-guarded writer would admit; it never writes them itself, because a
direct client write is the refusal this contract exists to prevent.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

SCHEMA = "civilian-restore.game-learning-audit/1"
PLAN_SCHEMA = "civilian-restore.game-learning-plan/1"
ADMISSION_SCHEMA = "secure-shell.game-admission/1"
EPISODE_SCHEMA = "civilian.game-episode/1"
MEASUREMENT_SCHEMA = "civilian.game-measurement/1"
LESSON_SCHEMA = "civilian.game-lesson/1"
PORT = 5331
ROOT = Path(__file__).resolve().parent.parent
FAMILY_HOME = Path(os.environ.get("CIVILIAN_FAMILY_HOME", str(Path.home() / "Documents")))
DRIVE_F = Path(os.environ.get("CIVILIAN_DRIVE_F", str(ROOT.parent)))
INTEGRATION = ROOT / "docs" / "game-learning-integration.jsonl"
EPISODE_SCHEMA_FILE = ROOT / "docs" / "game-learning-episode.schema.json"
MEASUREMENT_DOC = ROOT / "docs" / "GAME-LEARNING-MEASUREMENT.md"
REPORT_JSON = ROOT / "runlogs" / "game-learning-audit.json"
REPORT_MD = ROOT / "docs" / "GAME-LEARNING-AUDIT.md"
STORE_SCHEMA = "secure-shell.game-store-status/1"
STORE_STATUS = FAMILY_HOME / "secure_shell_v2" / "reports" / "game-store-status.json"
STORE_FRESH_SECONDS = 120
STORE_INDEXES = {"resident_started", "game_started", "ticket_id", "metric_recorded",
                 "resident_created"}
ABSOLUTE = re.compile(r"[A-Za-z]:[\\/]|/home/|/Users/")
SECRET = re.compile(r"mongodb://[^ \n]*@|password\s*[:=]|bearer\s+[A-Za-z0-9._-]{12,}", re.IGNORECASE)
REQUIRED_LAYERS = {
    "resident identity", "observation", "Laya typed decision", "Von or classifier",
    "Axis authority", "CUA execution", "game body", "postcondition readback",
    "Mongo measurement store", "learning update", "documentation audit", "probe convention",
}
TOP_REQUIRED = (
    "schema", "episode_id", "resident_id", "body_id", "game", "started_at", "ended_at",
    "observation", "decisions", "ticket", "action", "postcondition", "measurement",
    "learning", "mongo",
)
def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    if not path.is_file():
        return rows
    for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError as error:
            rows.append({"__line__": number, "__error__": str(error)})
            continue
        if isinstance(row, dict):
            row["__line__"] = number
            rows.append(row)
        else:
            rows.append({"__line__": number, "__error__": "row is not an object"})
    return rows


def episode_body(row: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in row.items() if key != "__line__"}


def schema_validator():
    if not EPISODE_SCHEMA_FILE.is_file():
        return None
    try:
        from jsonschema import Draft202012Validator, FormatChecker
        schema = json.loads(EPISODE_SCHEMA_FILE.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        return Draft202012Validator(schema, format_checker=FormatChecker())
    except Exception:  # noqa: BLE001 - a missing validator is a named refusal
        return None


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def prose_findings(checker_path: Path | None) -> tuple[str, list[dict[str, Any]], str | None]:
    if checker_path is None or not checker_path.is_file():
        return "unknown", [], "checker-absent"
    try:
        checker = load_module(checker_path, "game_learning_prose")
        rules = load_module(ROOT / "tools" / "prose_assert.py", "game_learning_rules")
    except Exception as error:  # noqa: BLE001 - a missing checker is a named refusal
        return "unknown", [], f"checker-unreadable:{type(error).__name__}"
    findings: list[dict[str, Any]] = []
    for name in (MEASUREMENT_DOC, REPORT_MD):
        if not name.is_file():
            continue
        found, _ = rules.findings_of(name.read_text(encoding="utf-8", errors="replace"),
                                     checker, document=True)
        for item in found:
            findings.append({"document": name.name, "rules": item.get("rules", []),
                             "text": item.get("text", "")[:180]})
    return ("refused" if findings else "clean"), findings, None


def contains(root: Path, token: str, suffixes: tuple[str, ...]) -> bool:
    if not root.is_dir():
        return False
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix not in suffixes:
            continue
        if any(part in {".git", "node_modules", "target", "dist"} for part in path.parts):
            continue
        try:
            if token in path.read_text(encoding="utf-8", errors="ignore"):
                return True
        except OSError:
            continue
    return False


def source_findings() -> list[dict[str, Any]]:
    """Read the family source labels without publishing local absolute paths."""
    specs = [
        ("laya-cua-agent", DRIVE_F / "laya-cua-agent", "laya-cua-agent",
         "Minecraft CUA loop; no Git revision in the checkout"),
        ("laya-typed", FAMILY_HOME / "shploingus-clean", "shploingus-clean",
         "clean-room/src/laya.rs carries the typed question, ballot and measurement seam"),
        ("von-classifier", FAMILY_HOME / "shploingus-clean", "shploingus-clean",
         "clean-room/src/von.rs carries the calibrated structural classifier"),
        ("von-directory", FAMILY_HOME / "von", "von-directory",
         "server.jar and a world; this is a Minecraft server, not the Von classifier"),
        ("deadlock-model-forge", FAMILY_HOME / "deadlock-model-forge",
         "deadlock-model-forge", "model/asset probe convention; no CUA game-loop caller"),
        ("mc3-client13", DRIVE_F / "mc3-client13", "mc3-client13",
         "stripped CSDK13 client; no CUA driver caller"),
        ("mongo-store", FAMILY_HOME / "secure_shell_v2", "secure_shell_v2",
         "impl/packages/mongo_store.py admits packages; impl/game/admission.py admits game documents under a game-admit receipt"),
        ("axis", FAMILY_HOME / "secure-shell", "secure-shell",
         "Axis driver/ticket/receipt server; game-admit is declared by the admitted driver and no game receipt is recorded here"),
    ]
    rows = []
    for label, path, owner, detail in specs:
        row = {"label": label, "owner": owner, "state": "absent", "pin": None, "detail": detail}
        if path.is_dir():
            row["state"] = "present"
            if (path / ".git").is_dir():
                try:
                    proc = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                                          capture_output=True, text=True, timeout=5)
                    if proc.returncode == 0:
                        row["pin"] = proc.stdout.strip() or None
                except (OSError, subprocess.TimeoutExpired):
                    pass
        rows.append(row)
    by_label = {row["label"]: row for row in rows}
    if by_label.get("mongo-store", {}).get("state") == "present":
        found = contains(FAMILY_HOME / "secure_shell_v2" / "impl", "game_episodes",
                         (".py", ".js", ".mjs", ".ts"))
        writer = contains(FAMILY_HOME / "secure_shell_v2" / "impl", "game-admit",
                          (".py", ".js", ".mjs", ".ts"))
        by_label["mongo-store"]["game_collection_found"] = found
        by_label["mongo-store"]["game_admission_found"] = writer
        by_label["mongo-store"]["detail"] += ("; game_episodes token "
                                               + ("found" if found else "absent")
                                               + "; game-admit action "
                                               + ("found" if writer else "absent"))
    if by_label.get("axis", {}).get("state") == "present":
        found = contains(FAMILY_HOME / "secure-shell", "game_episodes",
                         (".py", ".js", ".mjs", ".ts"))
        by_label["axis"]["game_action_found"] = found
        by_label["axis"]["detail"] += "; game_episodes token " + ("found" if found else "absent")
    if by_label.get("laya-cua-agent", {}).get("state") == "present":
        body = DRIVE_F / "laya-cua-agent" / "agent" / "deadlock.py"
        body_found = body.is_file()
        wired = (contains(DRIVE_F / "laya-cua-agent", "agent.deadlock", (".py",))
                 or contains(DRIVE_F / "laya-cua-agent", "from .deadlock", (".py",)))
        by_label["laya-cua-agent"]["deadlock_body_found"] = body_found
        by_label["laya-cua-agent"]["deadlock_cua_found"] = wired
        by_label["laya-cua-agent"]["detail"] += (
            "; Deadlock body " + ("present" if body_found else "absent")
            + "; loop caller " + ("present" if wired else "absent"))
    if by_label.get("laya-typed", {}).get("state") == "present":
        laya_file = FAMILY_HOME / "shploingus-clean" / "clean-room" / "src" / "laya.rs"
        found = laya_file.is_file() and any(
            token in laya_file.read_text(encoding="utf-8", errors="ignore")
            for token in ("Classifier::", "von::", "Von::"))
        by_label["laya-typed"]["von_link_found"] = found
    if by_label.get("deadlock-model-forge", {}).get("state") == "present":
        by_label["deadlock-model-forge"]["heredoc_audit"] = (
            (FAMILY_HOME / "deadlock-model-forge" / "tools" / "heredoc_audit.py").is_file())
        by_label["deadlock-model-forge"]["detail"] += "; heredoc audit " + (
            "present" if by_label["deadlock-model-forge"]["heredoc_audit"] else "absent")
    return rows


def source_refusals(rows: list[dict[str, Any]]) -> list[str]:
    states = {row["label"]: row for row in rows}
    refusals = []
    if states.get("von-classifier", {}).get("state") == "present":
        if not states.get("laya-typed", {}).get("von_link_found"):
            refusals.append("von-cua-link-absent")
    else:
        refusals.append("von-absent")
    if states.get("von-directory", {}).get("state") == "present":
        refusals.append("von-server-not-classifier")
    if not states.get("laya-cua-agent", {}).get("deadlock_cua_found"):
        refusals.append("deadlock-cua-caller-absent")
    if (states.get("laya-cua-agent", {}).get("deadlock_body_found")
            and not states.get("laya-cua-agent", {}).get("deadlock_cua_found")):
        refusals.append("deadlock-body-caller-absent")
    if states.get("mongo-store", {}).get("state") == "present" and not states["mongo-store"].get("game_collection_found"):
        refusals.append("game-collection-absent")
    writer = states.get("mongo-store", {}).get("game_admission_found")
    if states.get("mongo-store", {}).get("state") == "present" and not writer:
        refusals.append("axis-mongo-writer-absent")
    if states.get("axis", {}).get("state") == "present" and not writer:
        refusals.append("axis-game-ticket-absent")
    if states.get("deadlock-model-forge", {}).get("heredoc_audit"):
        if not (ROOT / "tools" / "heredoc_audit.py").is_file():
            refusals.append("heredoc-enforcement-absent")
    return refusals


def inventory() -> dict[str, Any]:
    rows = read_jsonl(INTEGRATION)
    errors = [row for row in rows if "__error__" in row]
    ids = [row.get("id") for row in rows if row.get("id")]
    layers = sorted({row.get("layer") for row in rows if row.get("layer")})
    missing = sorted(REQUIRED_LAYERS - set(layers))
    schema = None
    schema_error = None
    if EPISODE_SCHEMA_FILE.is_file():
        try:
            schema = json.loads(EPISODE_SCHEMA_FILE.read_text(encoding="utf-8"))
        except ValueError as error:
            schema_error = str(error)
    else:
        schema_error = "schema-file-absent"
    required = schema.get("required", []) if isinstance(schema, dict) else []
    schema_ok = bool(schema and schema.get("$id") == EPISODE_SCHEMA and
                     all(field in required for field in TOP_REQUIRED))
    return {
        "state": "present" if rows and not errors else ("refused" if errors else "absent"),
        "rows": len(rows), "ids": len(ids), "unique_ids": len(set(ids)),
        "layers": layers, "missing_layers": missing,
        "row_errors": errors,
        "schema": {"state": "present" if schema_ok else "refused",
                   "id": schema.get("$id") if isinstance(schema, dict) else None,
                   "error": schema_error},
    }


def validate_episode(episode: dict[str, Any]) -> list[str]:
    episode = episode_body(episode)
    errors = [f"missing:{key}" for key in TOP_REQUIRED if key not in episode]
    if episode.get("schema") != EPISODE_SCHEMA:
        errors.append("schema")
    validator = schema_validator()
    if validator is not None:
        for error in validator.iter_errors(episode):
            path = ".".join(str(part) for part in error.absolute_path) or "schema"
            errors.append(f"schema:{path}")
    decisions = episode.get("decisions")
    if not isinstance(decisions, list):
        errors.append("decisions")
    else:
        instruments = {d.get("instrument") for d in decisions if isinstance(d, dict)}
        if "laya" not in instruments:
            errors.append("laya-absent")
        if not ({"von", "classifier"} & instruments):
            errors.append("von-or-classifier-absent")
        for index, decision in enumerate(decisions):
            if not isinstance(decision, dict) or not decision.get("question_id"):
                errors.append(f"decision-{index}")
    for key in ("observation", "ticket", "action", "postcondition", "measurement", "learning", "mongo"):
        if not isinstance(episode.get(key), dict):
            errors.append(f"object:{key}")
    post = episode.get("postcondition")
    if isinstance(post, dict) and not isinstance(post.get("passed"), bool):
        errors.append("postcondition-passed")
    mongo = episode.get("mongo")
    if isinstance(mongo, dict):
        if mongo.get("database") != "secure_shell":
            errors.append("mongo-database")
        if mongo.get("collection") != "game_episodes":
            errors.append("mongo-collection")
    return sorted(set(errors))


def episode_reading(path: Path | None) -> dict[str, Any]:
    if path is None:
        return {"state": "absent", "path": None, "rows": 0, "valid": 0, "invalid": 0,
                "refusal": "episode-export-absent", "errors": [], "rows_detail": []}
    rows = read_jsonl(path)
    details = []
    for row in rows:
        errors = ["row-error"] if "__error__" in row else validate_episode(row)
        details.append({"line": row.get("__line__"), "id": row.get("episode_id"),
                        "state": "invalid" if errors else "valid", "errors": errors})
    valid = sum(1 for row in details if row["state"] == "valid")
    invalid = len(details) - valid
    return {"state": "present" if rows else "absent", "path": path.name, "rows": len(rows),
            "valid": valid, "invalid": invalid,
            "refusal": None if rows and not invalid else ("schema-invalid" if rows else "episode-export-absent"),
            "errors": [row for row in details if row["state"] == "invalid"][:20],
            "rows_detail": details}


def brier(episodes: list[dict[str, Any]]) -> dict[str, Any]:
    scores: dict[str, list[float]] = {"laya": [], "von": [], "classifier": []}
    for episode in episodes:
        outcome = 1.0 if episode.get("postcondition", {}).get("passed") is True else 0.0
        for decision in episode.get("decisions", []):
            instrument = decision.get("instrument")
            confidence = decision.get("confidence")
            if instrument in scores and isinstance(confidence, (int, float)):
                scores[instrument].append((float(confidence) - outcome) ** 2)
    return {name: {"value": round(sum(values) / len(values), 4), "sample": len(values)}
            for name, values in scores.items() if values}


def metrics(episodes: list[dict[str, Any]], invalid: int) -> list[dict[str, Any]]:
    total = len(episodes) + invalid
    rows = []
    if total:
        passed = sum(1 for e in episodes if e.get("postcondition", {}).get("passed") is True)
        rows.append({"metric": "task_success", "value": round(passed / total, 4),
                     "sample": total, "state": "measured",
                     "definition": "postcondition.passed over all exported episodes"})
    else:
        rows.append({"metric": "task_success", "value": None, "sample": 0,
                     "state": "unmeasured", "reason": "episode-export-absent"})
    calibration = brier(episodes)
    if calibration:
        for instrument, reading in calibration.items():
            rows.append({"metric": "decision_calibration", "instrument": instrument,
                         "value": reading["value"], "sample": reading["sample"], "state": "measured",
                         "definition": f"Brier score for {instrument} against the postcondition"})
    else:
        rows.append({"metric": "decision_calibration", "value": None, "sample": 0,
                     "state": "unmeasured", "reason": "no-paired-confidence"})
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for episode in episodes:
        key = (str(episode.get("resident_id")), str(episode.get("game")))
        grouped.setdefault(key, []).append(episode)
    gain = []
    for key, group in grouped.items():
        if len(group) < 30:
            continue
        group.sort(key=lambda e: str(e.get("started_at")))
        half = len(group) // 2
        before = sum(1 for e in group[:half] if e.get("postcondition", {}).get("passed") is True) / half
        after = sum(1 for e in group[half:] if e.get("postcondition", {}).get("passed") is True) / (len(group) - half)
        gain.append({"resident_id": key[0], "game": key[1], "value": round(after - before, 4),
                     "sample": len(group)})
    if gain:
        rows.append({"metric": "learning_gain", "value": round(sum(g["value"] for g in gain) / len(gain), 4),
                     "sample": sum(g["sample"] for g in gain), "state": "measured",
                     "definition": "later success rate minus earlier success rate; groups of at least 30"})
    else:
        rows.append({"metric": "learning_gain", "value": None, "sample": 0,
                     "state": "unmeasured", "reason": "fewer-than-30-paired-episodes"})
    rows.append({"metric": "data_quality", "value": round(len(episodes) / total, 4) if total else None,
                 "sample": total, "state": "measured" if total else "unmeasured",
                 "definition": "valid episode rows over rows supplied"})
    for name in ("action_cost", "safety_refusal", "continuity"):
        rows.append({"metric": name, "value": None, "sample": 0, "state": "not-computable",
                     "reason": "schema-has-no-cua-call-or-refusal-row"})
    return rows


def store_reading(path: Path | None) -> dict[str, Any]:
    """The live store's own status file, written by the worker under an Axis receipt."""
    if path is None or not path.is_file():
        return {"state": "absent", "refusal": "store-status-absent", "age_seconds": None,
                "counts": {}, "axis_receipt": None, "at": None}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"state": "refused", "refusal": "store-status-unreadable", "age_seconds": None,
                "counts": {}, "axis_receipt": None, "at": None}
    age = round(time.time() - path.stat().st_mtime, 1)
    mongo = data.get("mongo") if isinstance(data.get("mongo"), dict) else {}
    indexes = mongo.get("indexes") if isinstance(mongo.get("indexes"), dict) else {}
    present = {name for group in indexes.values() if isinstance(group, list) for name in group}
    counts = mongo.get("counts") if isinstance(mongo.get("counts"), dict) else {}
    refusal = None
    if data.get("schema") != STORE_SCHEMA:
        refusal = "store-status-schema"
    elif data.get("state") != "held" or data.get("refusal"):
        refusal = str(data.get("refusal") or "store-refused")
    elif age > STORE_FRESH_SECONDS:
        refusal = "store-status-stale"
    elif mongo.get("ping") is not True:
        refusal = "store-mongo-unreachable"
    elif not STORE_INDEXES <= present:
        refusal = "store-index-absent"
    elif not data.get("axis_receipt"):
        refusal = "store-receipt-absent"
    return {"state": "held" if refusal is None else "refused", "refusal": refusal,
            "age_seconds": age, "counts": counts, "axis_receipt": data.get("axis_receipt"),
            "at": data.get("at"), "store": data.get("store"),
            "self_attested": (data.get("worker") or {}).get("self_attested"),
            "processed": (data.get("worker") or {}).get("processed"),
            "refused": (data.get("worker") or {}).get("refused")}


def audit(checker_path: Path | None, episode_path: Path | None = None,
          store_path: Path | None = None) -> dict[str, Any]:
    inv = inventory()
    clean_state, clean_findings, clean_refusal = prose_findings(checker_path)
    source = source_findings()
    episode = episode_reading(episode_path)
    store = store_reading(store_path)
    episode_rows = []
    if episode_path is not None and episode_path.is_file():
        episode_rows = [row for row in read_jsonl(episode_path)
                        if "__error__" not in row and not validate_episode(row)]
    metric_rows = metrics(episode_rows, episode.get("invalid", 0))
    raw = ""
    for path in (MEASUREMENT_DOC, INTEGRATION, episode_path):
        if path is not None and path.is_file():
            raw += path.read_text(encoding="utf-8", errors="replace") + "\n"
    leaks = len(ABSOLUTE.findall(raw))
    secrets = len(SECRET.findall(raw))
    age = None
    if INTEGRATION.is_file():
        age = round((time.time() - INTEGRATION.stat().st_mtime) / 3600.0, 1)
    refusals = []
    if inv["state"] != "present" or inv["missing_layers"] or inv["row_errors"]:
        refusals.append("integration-inventory-refused")
    if inv["schema"]["state"] != "present":
        refusals.append("episode-schema-refused")
    if clean_state == "refused":
        refusals.append("copy_held")
    if clean_refusal:
        refusals.append(clean_refusal)
    if leaks:
        refusals.append("absolute-path-leaked")
    if secrets:
        refusals.append("credential-leaked")
    if episode.get("refusal"):
        refusals.append(episode["refusal"])
    refusals.extend(source_refusals(source))
    if store.get("refusal"):
        refusals.append(store["refusal"])
    if store.get("state") == "held" and not store.get("counts", {}).get("game_episodes"):
        refusals.append("episode-admission-absent")
    blocking = [code for code in refusals if code in {
        "integration-inventory-refused", "episode-schema-refused", "copy_held",
        "checker-absent", "checker-unreadable", "absolute-path-leaked", "credential-leaked",
        "schema-invalid", "store-status-absent", "store-status-unreadable",
        "store-status-stale", "store-status-schema", "store-mongo-unreachable",
        "store-index-absent", "store-receipt-absent", "store-refused",
    }]
    return {
        "schema": SCHEMA, "at": now(),
        "state": "held" if not blocking else "refused",
        "inventory": inv,
        "cleanliness": {"state": clean_state, "findings": clean_findings,
                        "refusal": clean_refusal},
        "freshness": {"state": "unknown" if age is None else ("stale" if age > 72 else "current"),
                      "age_hours": age, "source": "docs/game-learning-integration.jsonl"},
        "driver": {"state": "connected" if store.get("state") == "held" else "disconnected",
                   "axis": next((row for row in source if row["label"] == "axis"), {}),
                   "mongo": next((row for row in source if row["label"] == "mongo-store"), {})},
        "hygiene": {"state": "refused" if leaks or secrets else "clean",
                    "absolute_paths": leaks, "credentials": secrets},
        "source": source,
        "episode": episode,
        "store": store,
        "metrics": metric_rows,
        "refusals": sorted(set(refusals)),
        "blocking": blocking,
    }


def digest(document: dict[str, Any]) -> str:
    from blake3 import blake3
    body = {key: value for key, value in document.items() if key != "digest"}
    if isinstance(body.get("mongo"), dict):
        body["mongo"] = {key: value for key, value in body["mongo"].items() if key != "digest"}
    return "blake3:" + blake3(json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def measurement(created: str, episode: dict[str, Any], metric: str, value: float,
                sample: int, evidence: str, instrument: str | None = None) -> dict[str, Any]:
    suffix = metric + ((":" + instrument) if instrument else "")
    document_id = episode["episode_id"] + ":" + suffix
    return {
        "_id": document_id, "schema": MEASUREMENT_SCHEMA, "created_at": created,
        "recorded_at": created,
        "episode_id": episode["episode_id"], "resident_id": episode["resident_id"],
        "game": episode["game"], "metric": metric, "instrument": instrument,
        "value": round(value, 4), "sample": sample, "evidence_ref": evidence,
        "axis_receipt": None, "state": "planned-not-admitted",
        "mongo": {"database": "secure_shell", "collection": "game_measurements",
                  "document_id": document_id},
    }


def manifest_of(documents: list[dict[str, Any]]) -> dict[str, Any]:
    rows = sorted(
        ({"collection": document["mongo"]["collection"], "document_id": document["_id"],
          "digest": document["digest"]} for document in documents),
        key=lambda row: (row["collection"], row["document_id"]),
    )
    return {"schema": ADMISSION_SCHEMA, "database": "secure_shell", "documents": rows}


def manifest_digest(documents: list[dict[str, Any]]) -> str:
    from blake3 import blake3
    raw = json.dumps(manifest_of(documents), sort_keys=True, separators=(",", ":"))
    return "blake3:" + blake3(raw.encode("utf-8")).hexdigest()


def episode_document(episode: dict[str, Any], created: str) -> dict[str, Any]:
    """The episode as the store's document, not as a nested plan artifact."""
    document = dict(episode)
    document["_id"] = episode["episode_id"]
    document["created_at"] = created
    document["axis_receipt"] = None
    document["state"] = "planned-not-admitted"
    document["mongo"] = {"database": "secure_shell", "collection": "game_episodes",
                         "document_id": episode["episode_id"], "digest": ""}
    document["digest"] = digest(document)
    document["mongo"]["digest"] = document["digest"]
    return document


def plan(episode_path: Path | None) -> dict[str, Any]:
    if episode_path is None or not episode_path.is_file():
        return {"schema": PLAN_SCHEMA, "state": "refused", "refusals": ["episode-export-absent"]}
    rows = [episode_body(row) for row in read_jsonl(episode_path) if "__error__" not in row]
    valid = [row for row in rows if not validate_episode(row)]
    if not valid:
        return {"schema": PLAN_SCHEMA, "state": "refused", "refusals": ["schema-invalid"]}
    created = now()
    measurements = []
    episodes = []
    lessons = []
    for episode in valid:
        outcome = 1.0 if episode.get("postcondition", {}).get("passed") is True else 0.0
        episodes.append(episode_document(episode, created))
        measurements.append(measurement(created, episode, "task_success", outcome, 1,
                                        episode.get("postcondition", {}).get("evidence_ref")
                                        or episode["episode_id"]))
        measurements.append(measurement(created, episode, "data_quality", 1.0, 1,
                                        episode.get("observation", {}).get("reference")
                                        or episode["episode_id"]))
        for decision in episode.get("decisions", []):
            instrument = decision.get("instrument")
            confidence = decision.get("confidence")
            if isinstance(confidence, (int, float)):
                measurements.append(measurement(
                    created, episode, "decision_calibration", (float(confidence) - outcome) ** 2,
                    1, episode.get("postcondition", {}).get("evidence_ref")
                    or episode["episode_id"], instrument))
        learning = episode.get("learning", {})
        lesson_id = learning.get("lesson_id") or episode["episode_id"] + ":lesson"
        lesson = {
            "_id": lesson_id, "schema": LESSON_SCHEMA, "created_at": created,
            "lesson_id": learning.get("lesson_id"), "episode_id": episode["episode_id"],
            "resident_id": episode["resident_id"], "update": learning.get("update"),
            "applied": learning.get("applied"), "evidence_ref": learning.get("evidence_ref"),
            "axis_receipt": None, "state": "planned-not-admitted",
            "mongo": {"database": "secure_shell", "collection": "game_lessons",
                      "document_id": lesson_id},
        }
        lesson["digest"] = digest(lesson)
        lesson["mongo"]["digest"] = lesson["digest"]
        lessons.append(lesson)
    for reading in metrics(valid, 0):
        if reading.get("state") != "measured" or reading.get("value") is None:
            continue
        suffix = reading["metric"] + ((":" + reading["instrument"]) if reading.get("instrument") else "")
        document_id = "summary:" + suffix
        measurements.append({
            "_id": document_id, "schema": MEASUREMENT_SCHEMA, "created_at": created,
            "recorded_at": created,
            "episode_id": None, "resident_id": None, "game": None,
            "metric": reading["metric"], "instrument": reading.get("instrument"),
            "value": reading["value"], "sample": reading.get("sample", 0),
            "evidence_ref": "docs/game-learning-audit.json",
            "axis_receipt": None, "state": "planned-not-admitted",
            "mongo": {"database": "secure_shell", "collection": "game_measurements",
                      "document_id": document_id},
        })
    documents = episodes + measurements + lessons
    for row in documents:
        row["digest"] = digest(row)
        row["mongo"]["digest"] = row["digest"]
    return {"schema": PLAN_SCHEMA, "state": "planned-not-admitted",
            "at": created, "episodes": episodes, "measurements": measurements,
            "lessons": lessons, "metrics": metrics(valid, 0),
            "axis": {"action": "game-admit", "scope": "device", "receipt": None},
            "plan_digest": manifest_digest(documents),
            "refusals": ["admission-receipt-absent"]}


def rows(report: dict[str, Any]) -> list[tuple[str, str, str]]:
    store = report.get("store", {})
    counts = store.get("counts", {})
    return [
        ("inventory", report["inventory"]["state"],
         f"{report['inventory']['rows']} row(s), {len(report['inventory']['missing_layers'])} missing"),
        ("cleanliness", report["cleanliness"]["state"],
         f"{len(report['cleanliness']['findings'])} finding(s)"),
        ("freshness", report["freshness"]["state"], f"{report['freshness']['age_hours']} h"),
        ("driver", report["driver"]["state"], "Axis/Mongo caller"),
        ("hygiene", report["hygiene"]["state"],
         f"{report['hygiene']['absolute_paths']} path(s), {report['hygiene']['credentials']} secret(s)"),
        ("episodes", report["episode"]["state"],
         f"{report['episode']['valid']} valid, {report['episode']['invalid']} invalid"),
        ("store", store.get("state", "absent"),
         f"{counts.get('game_episodes', 0)} episode(s), receipt "
         f"{store.get('axis_receipt') or 'none'}, age {store.get('age_seconds')} s"),
    ]


def page(report: dict[str, Any]) -> str:
    state_cells = "".join(f"<tr><td>{name}</td><td>{state}</td><td>{detail}</td></tr>"
                          for name, state, detail in rows(report))
    metric_cells = "".join(
        f"<tr><td>{item['metric']}</td><td>{item.get('value')}</td>"
        f"<td>{item.get('sample')}</td><td>{item.get('state')}</td></tr>"
        for item in report["metrics"]
    )
    source_cells = "".join(
        f"<tr><td>{item['label']}</td><td>{item['owner']}</td><td>{item['state']}</td>"
        f"<td>{item['pin'] or 'none'}</td></tr>" for item in report["source"]
    )
    refusal_cells = "".join(f"<li>{code}</li>" for code in report["refusals"])
    store = report.get("store", {})
    counts = store.get("counts", {})
    store_cells = "".join(
        f"<tr><td>{name}</td><td>{counts.get(name, 0)}</td></tr>"
        for name in ("game_episodes", "game_measurements", "game_lessons")
    )
    return (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<title>game learning audit</title><style>"
        "body{background:#11151a;color:#d7dee8;font:14px/1.5 system-ui;padding:24px}"
        "table{border-collapse:collapse;margin-top:12px}th,td{border:1px solid #2a323c;"
        "padding:6px 10px;text-align:left}.state{font-weight:600}</style></head><body "
        "data-popit=\"game-learning-audit\">"
        "<h1>game learning audit</h1>"
        f"<p>state: <span class=\"state\">{report['state']}</span></p>"
        "<table id=\"reading-table\"><thead><tr><th>reading</th><th>state</th><th>detail</th>"
        f"</tr></thead><tbody>{state_cells}</tbody></table>"
        "<h2>metrics</h2><table id=\"metric-table\"><thead><tr><th>metric</th><th>value</th>"
        f"<th>sample</th><th>state</th></tr></thead><tbody>{metric_cells}</tbody></table>"
        "<h2>source lineage</h2><table id=\"source-table\"><thead><tr><th>label</th><th>owner</th>"
        f"<th>state</th><th>pin</th></tr></thead><tbody>{source_cells}</tbody></table>"
        "<h2>store</h2><table id=\"store-table\"><thead><tr><th>collection</th><th>documents</th>"
        f"</tr></thead><tbody>{store_cells}</tbody><tfoot><tr><td>state</td><td>{store.get('state')}"
        f"</td></tr><tr><td>axis receipt</td><td>{store.get('axis_receipt') or 'none'}</td></tr>"
        f"<tr><td>age</td><td>{store.get('age_seconds')} s</td></tr></tfoot></table>"
        f"<h2>refusals</h2><ul id=\"refusal-table\">{refusal_cells}</ul>"
        "</body></html>"
    )


def probe(report: dict[str, Any]) -> int:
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
        checks.append(("surface-named", "data-popit=\"game-learning-audit\"" in home))
        checks.append(("reading-table", "id=\"reading-table\"" in home))
        checks.append(("metric-table", "id=\"metric-table\"" in home))
        checks.append(("source-table", "id=\"source-table\"" in home))
        checks.append(("store-table", "id=\"store-table\"" in home))
        data = json.loads(urllib.request.urlopen(base + "/report.json", timeout=5).read().decode("utf-8"))
        checks.append(("report-schema", data.get("schema") == SCHEMA))
        checks.append(("refusals-named", isinstance(data.get("refusals"), list)))
    finally:
        server.shutdown()
        server.server_close()
    failed = [name for name, ok in checks if not ok]
    print(json.dumps({"passed": len(checks) - len(failed), "failed": len(failed),
                      "checks": checks, "refusal": "surface-absent" if failed else None}))
    return 0 if not failed else 1


def render(report: dict[str, Any]) -> str:
    lines = ["# Game learning audit", "", f"Generated {report['at']}.", ""]
    lines += ["| Reading | State | Detail |", "|---|---|---|"]
    for name, state, detail in rows(report):
        lines.append(f"| {name} | {state} | {detail} |")
    lines += ["", "## Metrics", "", "| Metric | Value | Sample | State |", "|---|---|---|---|"]
    for item in report["metrics"]:
        lines.append(f"| `{item['metric']}` | {item.get('value')} | {item.get('sample')} | {item.get('state')} |")
    lines += ["", "## Source lineage", "", "| Label | Owner | State | Pin |", "|---|---|---|---|"]
    for item in report["source"]:
        lines.append(f"| `{item['label']}` | `{item['owner']}` | {item['state']} | `{item['pin'] or 'none'}` |")
    lines += ["", "## Refusals", ""]
    lines += [f"- `{code}`" for code in report["refusals"]] or ["- none"]
    store = report.get("store", {})
    counts = store.get("counts", {})
    lines += ["", "## Store", "",
              f"State `{store.get('state')}` with Axis receipt "
              f"`{store.get('axis_receipt') or 'none'}` at age {store.get('age_seconds')} s.", "",
              "| Collection | Documents |", "|---|---|"]
    lines += [f"| `{name}` | {counts.get(name, 0)} |"
              for name in ("game_episodes", "game_measurements", "game_lessons")]
    lines += ["", "## Limits", "",
              "This probe reads the integration rows, an optional episode export and the family source labels.",
              "It does not open Mongo, call Axis, run a CUA driver or measure a live Deadlock episode.",
              "A planned measurement is not an admitted Mongo document.", ""]
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="game_learning_audit")
    parser.add_argument("command", choices=("audit", "report", "probe", "plan"))
    parser.add_argument("--checker", default=os.environ.get("CIVILIAN_PROSE_CHECKER"))
    parser.add_argument("--episodes")
    parser.add_argument("--store-status", default=os.environ.get("CIVILIAN_STORE_STATUS",
                                                                str(STORE_STATUS)))
    parser.add_argument("--json", default=str(REPORT_JSON))
    parser.add_argument("--markdown", default=str(REPORT_MD))
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    checker = Path(args.checker) if args.checker else None
    episodes = Path(args.episodes) if args.episodes else None
    if args.command == "plan":
        result = plan(episodes)
        payload = json.dumps(result, indent=2, sort_keys=True)
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(payload + "\n", encoding="utf-8")
        print(payload)
        return 0 if result.get("state") != "refused" else 1
    store = Path(args.store_status) if args.store_status else None
    report = audit(checker, episodes, store)
    if args.command in ("audit", "report"):
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        if args.command == "report":
            Path(args.markdown).write_text(render(report), encoding="utf-8")
        print(f"state={report['state']} refusals={len(report['refusals'])} "
              f"episodes={report['episode']['valid']} metrics={len(report['metrics'])}")
        return 0 if report["state"] == "held" else 1
    return probe(report)


if __name__ == "__main__":
    sys.exit(main())
