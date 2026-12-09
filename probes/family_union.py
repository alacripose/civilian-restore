import argparse
import io
import json
import sys
from pathlib import Path

SCHEMA = "civilian-restore.family-union/1"
NOISE = {"c: files", "d: files", "f: files", "docs", "downloaded files", "esd", "boot",
         "config.msi", "filehistory", "found.000", "amd", "autodesk", "cswin64",
         "ala-cities-temp", "ala-cities-target", "awso-target", "deadlock_builds"}


def read_json(path):
    try:
        return json.load(io.open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return None


def drive_of(path):
    text = str(path or "")
    return text[:2].rstrip(":\\/").upper() or "?"


def archive_rows(index):
    rows = {}
    for row in (index or {}).get("rows") or []:
        name = str(row.get("name") or "").strip()
        if not name or name.lower() in NOISE:
            continue
        rows.setdefault(name.lower(), {"name": name, "drive": drive_of(row.get("root")),
                                       "files": row.get("files")})
    return rows


def prose_rows(prose):
    rows = {}
    for path in sorted(prose.glob("*/inventory.json")):
        data = read_json(path)
        if not data:
            continue
        rows[path.parent.name.lower()] = {
            "name": path.parent.name, "drive": drive_of(data.get("root")),
            "hits": data.get("hits"), "visible": data.get("visible"),
        }
    return rows


def manifest_rows(manifest):
    rows = {}
    for item in (manifest or {}).get("source_repositories") or []:
        name = str(item.get("name", "")).split("/")[-1]
        rows[name.lower()] = {"name": name, "repo": item.get("name"), "pin": item.get("commit")}
    return rows


def locate(name, roots):
    for root in roots:
        candidate = Path(root) / name
        if candidate.is_dir():
            head = None
            try:
                raw = (candidate / ".git" / "HEAD").read_text(encoding="utf-8", errors="replace").strip()
                if raw.startswith("ref:"):
                    ref = raw.split(" ", 1)[1].strip()
                    head = (candidate / ".git" / ref).read_text(encoding="utf-8").strip()[:12]
                else:
                    head = raw[:12]
            except OSError:
                head = None
            return drive_of(candidate), head
    return None, None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--roots", default="C:/Users/ala/Documents;C:/Users/ala;F:/Documents;D:/;E:/;H:/;J:/")
    parser.add_argument("--prose", required=True)
    parser.add_argument("--index", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--out", default="runlogs/family-union.json")
    args = parser.parse_args()

    archive = archive_rows(read_json(Path(args.index)))
    prose = prose_rows(Path(args.prose))
    manifest = manifest_rows(read_json(Path(args.manifest)))

    roots = [part for part in args.roots.split(";") if part]

    names = sorted(set(archive) | set(prose) | set(manifest))
    rows = []
    for key in names:
        where, head = (None, None)
        if key in manifest and key not in prose:
            where, head = locate((manifest.get(key) or {}).get("name", ""), roots)
        rows.append({
            "name": (manifest.get(key) or prose.get(key) or archive.get(key))["name"],
            "key": key,
            "found_on": where,
            "found_head": head,
            "in_archive": key in archive,
            "in_prose": key in prose,
            "in_manifest": key in manifest,
            "drive": (archive.get(key) or prose.get(key) or {}).get("drive", "?"),
            "hits": (prose.get(key) or {}).get("hits"),
            "pin": (manifest.get(key) or {}).get("pin"),
        })

    report = {
        "schema": SCHEMA,
        "sources": {"archive_rows": len(archive), "prose_rows": len(prose), "manifest_rows": len(manifest)},
        "union": len(rows),
        "with_prose_reading": sum(1 for r in rows if r["in_prose"]),
        "archive_only": sum(1 for r in rows if r["in_archive"] and not r["in_manifest"]),
        "manifest_without_prose": sum(1 for r in rows if r["in_manifest"] and not r["in_prose"]),
        "rows": rows,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")

    print(f"archive {report['sources']['archive_rows']} prose {report['sources']['prose_rows']} "
          f"manifest {report['sources']['manifest_rows']} union {report['union']}")
    print(f"with prose reading {report['with_prose_reading']} "
          f"manifest without prose {report['manifest_without_prose']}")
    for row in rows:
        marks = "".join(("A" if row["in_archive"] else "-",
                         "P" if row["in_prose"] else "-",
                         "M" if row["in_manifest"] else "-"))
        hits = "" if row["hits"] is None else f"{row['hits']:>5} hit"
        where = row.get("found_on") or row["drive"]
        print(f"  {marks} {str(where):2s} {row['name']:32s} {hits} {row.get('found_head') or ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
