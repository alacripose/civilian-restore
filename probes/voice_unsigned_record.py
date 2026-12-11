"""Record the voice receipts that carry no signature, and nothing else about them.

1,798 receipts in `popit-shell/runlogs/voice/receipts.jsonl` were written before the desk signed
one. Signing them now would put a signature on a record nobody signed at the time, which is a fake.
So the count and the date range are measured once and written to
`logs/authority/2026-12-11-voice-receipts-unsigned.jsonl`, saying plainly that these rows carry no
signature. The family audit re-measures that row every run: the same number of unsigned rows and the
same first and last date, or it refuses.
"""

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import family_project_audit as audit

POPIT = Path("F:/Documents/popit-shell")
RECEIPTS = POPIT / "runlogs" / "voice" / "receipts.jsonl"
OUT = audit.UNSIGNED_RECORD


def main():
    rows = []
    for line in RECEIPTS.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except ValueError:
            continue
    unsigned = [row for row in rows
                if not any(field in row for field in ("content_identity", "dual_signatures"))]
    signed = [row for row in rows if row not in unsigned]
    dates = sorted(str(row.get("at") or "") for row in unsigned if row.get("at"))
    record = {
        "schema": "civilian-restore.voice-receipts-unsigned/1",
        "at": audit.datetime.now(audit.timezone.utc).isoformat(timespec="seconds"),
        "project": "popit-shell",
        "file": "popit-shell/runlogs/voice/receipts.jsonl",
        "file_digest": "blake3:" + audit.blake3.blake3(RECEIPTS.read_bytes()).hexdigest(),
        "rows": len(rows),
        "unsigned": len(unsigned),
        "signed": len(signed),
        "earliest": dates[0] if dates else "",
        "latest": dates[-1] if dates else "",
        "signature": "none",
        "statement": ("These receipts carry no signature. They were written before the desk signed a "
                      "receipt, and no signature has been added to them since: a signature written now "
                      "would attest a moment that has passed. Every receipt written from 2026-12-11 is "
                      "signed by the publisher key and the desk key over one BLAKE3 content identity."),
        "rule": "civilian-restore/probes/family_project_audit.py signature_evidence re-measures this row.",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in
                      ("rows", "unsigned", "signed", "earliest", "latest")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
