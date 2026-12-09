import json
import pathlib
import sys
import tempfile

sys.path.insert(0, "/srv/deadlock-classic/project/deadlock-classic")
from classic import match as match_module


def main(path: str) -> int:
    payload = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    manifest = payload.get("manifest")
    trust = payload.get("trust")
    if not isinstance(manifest, dict) or not isinstance(trust, dict):
        print(json.dumps({"ok": False, "error": "payload-shape"}))
        return 0
    handle = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
    json.dump(trust, handle, sort_keys=True)
    handle.close()
    try:
        verified = match_module.verify(manifest, handle.name)
    except Exception as error:
        print(json.dumps({"ok": False, "error": type(error).__name__, "detail": str(error)[:300]}))
        return 0
    finally:
        pathlib.Path(handle.name).unlink(missing_ok=True)
    print(json.dumps({"ok": True, "identity": verified.get("identity"),
                      "signers": [row.get("signer") for row in manifest.get("signatures", [])],
                      "match_id": manifest.get("match_id")}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
