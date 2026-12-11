"""Write one new voice receipt through the desk's own writer, and verify both signatures.

The receipt is a probe receipt: it records that this probe ran and produced no audio, so it claims
nothing about speech. It is written by `voice.VoiceService._record`, the same writer the desk uses,
so the signing path that every new receipt now goes through is the path this probe measures.

`play=False` keeps the synthesizer from the owner's speakers. Nothing is signed twice and no old row
is touched: only the last line, the new one, is verified.
"""

import json
import sys
from pathlib import Path

POPIT = Path("F:/Documents/popit-shell")
sys.path.insert(0, str(POPIT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice  # noqa: E402  (popit-shell's own voice layer)
import family_project_audit as audit  # noqa: E402


def main():
    service = voice.VoiceService(play=False)
    receipt = {
        "schema": voice.SCHEMA, "row": "voice-signing-probe", "id": "signing-probe",
        "profile": "civilian", "label": "signing probe", "engine": "spectrogram",
        "channel": "probe", "chars": 0, "text": "",
        "at": audit.datetime.now(audit.timezone.utc).isoformat(timespec="seconds"),
        "state": "refused", "refusal": "probe-no-audio", "produced": False,
        "reason": "the probe measures the receipt writer, not the voice",
    }
    before = voice.RECEIPTS.read_bytes().count(b"\n")
    service._record(receipt)
    lines = [line for line in voice.RECEIPTS.read_text(encoding="utf-8").splitlines() if line.strip()]
    after = len(lines)
    row = json.loads(lines[-1])

    identity = voice.receipt_identity(row)
    body = {key: value for key, value in row.items()
            if key not in ("content_identity", "dual_signatures")}
    checks = []
    for item in row.get("dual_signatures") or []:
        checks.append({
            "signer": item.get("signer"),
            "algorithm": item.get("algorithm"),
            "verified_now": voice.envelope.verify_payload(body, item.get("signature"),
                                                          item.get("public_key")),
            "declared_verified": item.get("verified"),
            "signature_bytes": len(str(item.get("signature") or "")),
            "public_key_head": str(item.get("public_key") or "").splitlines()[:1],
        })
    result = {
        "schema": "civilian-restore.voice-receipt-signing/1",
        "at": audit.datetime.now(audit.timezone.utc).isoformat(timespec="seconds"),
        "receipts_before": before,
        "receipts_after": after,
        "new_rows": after - before,
        "row": row,
        "content_identity_recomputes": identity == row.get("content_identity"),
        "signatures": checks,
        "dual": len({item["signer"] for item in checks}) == 2
                and all(item["verified_now"] for item in checks),
    }
    out = Path(__file__).resolve().parent / "voice-receipt-signing.json"
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in
                      ("receipts_before", "receipts_after", "new_rows",
                       "content_identity_recomputes", "dual")}, indent=2))
    for item in checks:
        print(item["signer"], item["algorithm"], "verified_now", item["verified_now"],
              "declared", item["declared_verified"])
    print("identity", row.get("content_identity"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
