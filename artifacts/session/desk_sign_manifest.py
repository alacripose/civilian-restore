import json
import pathlib
import sys
import tempfile

REPO = pathlib.Path(r"F:/Documents/deadlock-classic")
sys.path.insert(0, str(REPO))


def main(nonce: str) -> int:
    from classic import match as match_module

    keys = REPO / "artifacts/session/keys"
    manifest = match_module.build(
        f"act-{nonce[:8]}", {"name": "deadlock_classic"},
        {"role": "debian", "origin": "https://example.invalid/match"},
        [{"resident_id": "civ01", "hero": "viscous", "body_id": "debian-proton",
          "persistent": True}],
        {"account_id": "act-desktop"})
    for signer, key, public in (("popit-publisher", "publisher.key", "publisher.pem"),
                                ("restore-stream", "stream.key", "stream.pem")):
        match_module.sign(manifest, signer, keys / key, (keys / public).read_text(encoding="utf-8"))
    manifest["identity"] = match_module.identity(manifest)
    trust = json.loads((keys / "trust.json").read_text(encoding="utf-8"))
    payload = {
        "act": "manifest.sign",
        "nonce": nonce,
        "manifest": manifest,
        "trust": trust,
        "evidence": [f"manifest:{manifest.get('match_id')}",
                     "signers:" + ",".join(row["signer"] for row in manifest["signatures"]),
                     f"keys:{keys}"],
    }
    out = pathlib.Path(tempfile.gettempdir()) / f"desk-manifest-{nonce[:8]}.json"
    out.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
    print(json.dumps({"ok": True, "payload": str(out), "identity": manifest["identity"][:24]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
