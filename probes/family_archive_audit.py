import argparse
import json
import os
import re
import subprocess
import sys
import tarfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "civilian-restore.family-archive-audit/1"
ROOTS = [
    (Path.home(), 0),
    (Path.home() / "Documents", 8),
    (Path.home() / "Downloads", 8),
    (Path.home() / "Desktop", 8),
    (Path("F:/Documents"), 8),
    (Path("F:/Downloaded Files"), 8),
    (Path("F:/"), 3),
    (Path("D:/"), 8), (Path("E:/"), 8), (Path("H:/"), 8), (Path("J:/"), 8),
]
SUFFIXES = (".zip", ".7z", ".tar", ".tgz", ".gz", ".rar")
SKIP = {".git", "node_modules", "target", "build", "dist", "obj", "bin", "__pycache__",
        ".venv", "venv", "AppData", "SteamLibrary", "Windows", "Program Files",
        "Program Files (x86)", "ProgramData", "WpSystem", "$RECYCLE.BIN",
        "System Volume Information", "Instances", "instances", "saves", "recycle.bin",
        "shploingus-mod-sources", "planet-models", "Reduced_CSDK_12", "mods",
        "ComfyUI_windows_portable", "ComfyUI_windows_portable_nvidia_cu126"}
FAMILY = ("family", "awso", "bspt", "portal", "civilian", "secure", "laya", "von",
          "deadlock", "openlock", "popit", "shploingus", "soul", "ala", "agent_god")
LEGACY_HOME = Path("D:/Users/alacrity")
FAMILY_NAMES = ("ala-system", "alacripose-landing", "awa3d", "bonsai-demo",
                "civilian-restore", "awso_bspt", "portal_rust", "openlock", "bspt",
                "business-mind", "cua-mc-bot", "open_deadlock", "citadel_compiler",
                "citadel_lua", "reduced_csdk", "community sdk",
                "deadlock compiler assistant", "dota-0423lite")
FAMILY_TEXT = ("civilian restore", "alacripose", "family-development-policy",
               "harness-folder-boundary", "awso_bspt", "portal simulator")
TEXT = (".md", ".txt", ".json", ".toml", ".yaml", ".yml")
MARKERS = ("pyproject.toml", "Cargo.toml", "package.json", "go.mod", "pom.xml",
           "build.gradle", "CMakeLists.txt")


def project_root(path):
    try:
        return ((path / ".git").is_dir() or (path / "AGENTS.md").is_file()
                or any((path / name).is_file() for name in MARKERS))
    except OSError:
        return False


def display(path):
    try:
        path = path.resolve()
    except OSError:
        return path.as_posix()
    try:
        return "<legacy-home>/" + path.relative_to(LEGACY_HOME).as_posix()
    except ValueError:
        pass
    try:
        return "<home>/" + path.relative_to(Path.home()).as_posix()
    except ValueError:
        drive = path.drive.rstrip(":")
        if drive:
            try:
                return f"<drive-{drive}>/" + path.relative_to(Path(drive + ":/")).as_posix()
            except ValueError:
                pass
        return path.as_posix()


def expand(root):
    text = str(root)
    if text.startswith("<home>/"):
        return Path.home() / text[7:]
    if text.startswith("<legacy-home>/"):
        return LEGACY_HOME / text[14:]
    match = re.match(r"<drive-([A-Za-z])>/(.*)", text)
    if match:
        return Path(f"{match.group(1)}:/") / match.group(2)
    return Path(text)


def walk(root, max_depth=8):
    root = Path(root)
    for base, dirs, files in os.walk(root):
        depth = len(Path(base).relative_to(root).parts)
        if depth >= max_depth or (depth > 0 and project_root(Path(base))):
            dirs[:] = []
        else:
            dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
        for name in files:
            if name.lower().endswith(SUFFIXES):
                yield Path(base) / name


def zip_names(path, limit=4000):
    try:
        with zipfile.ZipFile(path) as archive:
            infos = archive.infolist()
            names = [item.filename.replace("\\", "/") for item in infos[:limit]]
            if any(item.filename.lower().endswith("agents.md") for item in infos):
                for item in infos:
                    if item.filename.lower().endswith("agents.md") and item.file_size < 200_000:
                        names.append("AGENTS.md")
            return names, len(infos), None
    except (OSError, zipfile.BadZipFile) as error:
        return [], 0, f"zip-unreadable:{error}"


def tar_names(path, limit=4000):
    try:
        with tarfile.open(path) as archive:
            members = archive.getmembers()
            return [m.name.replace("\\", "/") for m in members[:limit]], len(members), None
    except (OSError, tarfile.TarError) as error:
        return [], 0, f"tar-unreadable:{error}"


def seven_names(path):
    try:
        done = subprocess.run(["7z", "l", "-slt", str(path)], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as error:
        return [], 0, f"archive-tool-absent:{error}"
    if done.returncode != 0:
        return [], 0, "archive-tool-refused"
    names = []
    for line in done.stdout.splitlines():
        if line.startswith("Path = ") and line[7:].strip() != str(path):
            names.append(line[7:].strip().replace("\\", "/"))
    return names, len(names), None


def names_of(path):
    suffix = path.suffix.lower()
    if suffix == ".zip":
        return zip_names(path)
    if suffix in (".tar", ".tgz", ".gz"):
        return tar_names(path)
    if suffix == ".7z":
        return seven_names(path)
    return [], 0, "archive-tool-absent:rar"


def top_entries(names):
    roots = {}
    for name in names:
        if not name or name.endswith("/"):
            continue
        first = name.split("/", 1)[0]
        roots[first] = roots.get(first, 0) + 1
    return sorted(roots.items(), key=lambda item: (-item[1], item[0]))[:8]


def signals(names):
    lower = " ".join(names).lower()
    return sorted({word for word in FAMILY if word in lower})


def family_name(path):
    base = path.name.lower()
    return any(name in base for name in FAMILY_NAMES)


def family_text(path, names):
    found = set()
    targets = [name for name in names if name.lower().endswith(("agents.md", "readme.md"))][:4]
    if path.suffix.lower() == ".zip":
        try:
            with zipfile.ZipFile(path) as archive:
                for name in targets:
                    try:
                        info = archive.getinfo(name)
                        if info.file_size > 160_000:
                            continue
                        text = archive.read(name).decode("utf-8", errors="replace").lower()
                    except (KeyError, OSError):
                        continue
                    found.update(word for word in FAMILY_TEXT if word in text)
        except (OSError, zipfile.BadZipFile):
            return []
    return sorted(found)


def classify(path, names, project_roots, refusals, content=()):
    base = path.name.lower()
    root_names = [item[0].lower() for item in project_roots]
    family = family_name(path) or bool(content) or any(
        any(name in root for name in FAMILY_NAMES) for root in root_names
    )
    agents = any(name.lower().endswith("agents.md") for name in names)
    markers = [name for name in names if name.lower().endswith(
        ("pyproject.toml", "cargo.toml", "package.json", "go.mod", "pom.xml",
         "build.gradle", "cmakelists.txt"))]
    if refusals:
        state = "unreadable"
    elif not names:
        state = "empty"
    elif family:
        state = "family-archive"
    elif markers:
        state = "unknown-project"
    else:
        state = "third-party-reference"
    return {
        "state": state,
        "agents_file": agents,
        "markers": sorted({name.rsplit("/", 1)[-1] for name in markers})[:8],
        "signals": signals(names),
        "content_signals": list(content),
        "project_roots": [item[0] for item in project_roots],
        "entries": len(names),
    }


def scan():
    archives = []
    seen = set()
    for root, depth in ROOTS:
        if not root.exists():
            continue
        print(f"root {display(root)} depth {depth}", flush=True)
        for path in walk(root, depth):
            key = str(path.resolve()).lower()
            if key in seen:
                continue
            seen.add(key)
            names, total, refusal = names_of(path)
            roots = top_entries(names)
            row = {
                "path": display(path),
                "name": path.name,
                "bytes": path.stat().st_size,
                "modified": datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(timespec="seconds"),
                "total_entries": total,
                "refusal": refusal,
            }
            row.update(classify(path, names, roots, [refusal] if refusal else [], family_text(path, names)))
            archives.append(row)
            print(f"archive {row['state']:20s} {row['path']}", flush=True)
    return {
        "schema": SCHEMA,
        "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "roots": [display(root) for root, _ in ROOTS],
        "count": len(archives),
        "archives": sorted(archives, key=lambda row: row["path"].lower()),
    }


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("scan", "check", "selftest"))
    parser.add_argument("--out", default="docs/family-archives.json")
    args = parser.parse_args(argv)
    if args.command == "check":
        source = Path(args.out)
        if not source.is_file():
            print(json.dumps({"state": "refused", "refusal": "archive-export-absent"}))
            return 1
        data = json.loads(source.read_text(encoding="utf-8"))
        family = [a for a in data.get("archives", []) if a.get("state") == "family-archive"]
        missing = [a["path"] for a in family if not expand(a["path"]).is_file()]
        checks = [
            ("schema", data.get("schema") == SCHEMA),
            ("counted", data.get("count", 0) > 0),
            ("family", bool(family)),
            ("paths", not missing),
        ]
        failed = [name for name, ok in checks if not ok]
        print(json.dumps({"state": "held" if not failed else "refused", "checks": checks,
                          "total": data.get("count"), "family": len(family), "missing": missing}))
        return 0 if not failed else 1
    if args.command == "selftest":
        checks = []
        checks.append(("top", top_entries(["a/x", "a/y", "b/z"])[0] == ("a", 2)))
        checks.append(("signal", "awso" in signals(["awso_bspt/AGENTS.md"])))
        checks.append(("classify", classify(Path("ala-system.zip"), ["proj/AGENTS.md"], [("proj", 1)], [])["state"] == "family-archive"))
        failed = [name for name, ok in checks if not ok]
        print(f"SELFTEST {'PASS' if not failed else 'FAIL'} {len(checks) - len(failed)}/{len(checks)}")
        for name, ok in checks:
            print(f"{'pass' if ok else 'FAIL'} {name}")
        return 0 if not failed else 1
    report = scan()
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    print(f"archives {report['count']} written {args.out}")
    for row in report["archives"]:
        print(f"  {row['state']:20s} {row['path']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
