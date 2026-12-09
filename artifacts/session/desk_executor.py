import base64
import json
import pathlib
import subprocess
import sys
import time

REPO = pathlib.Path(r"F:/Documents/deadlock-classic")
BRIDGE = [sys.executable, r"F:/Documents/mc3-client13/tools/bridge.py", "run", "--timeout", "200", "--"]
GAME = r"D:/SteamLibrary/steamapps/common/Deadlock"
KEYS = REPO / "artifacts/session/keys"
BOX_DESK = "python3 /opt/cua-driver/tools/cua_desk.py"


def box(command, timeout=300):
    return subprocess.run(BRIDGE + [command], capture_output=True, text=True, timeout=timeout)


def box_json(command, timeout=300):
    out = box(command, timeout=timeout)
    text = out.stdout
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end < 0:
        return {}
    try:
        return json.loads(text[start:end + 1])
    except ValueError:
        return {}


def upload(payload, remote):
    raw = json.dumps(payload, sort_keys=True).encode("utf-8")
    encoded = base64.b64encode(raw).decode("ascii")
    chunks = [encoded[i:i + 600] for i in range(0, len(encoded), 600)]
    for index, chunk in enumerate(chunks):
        operator = ">" if index == 0 else ">>"
        box(f"printf %s {chunk} {operator} {remote}.b64")
    box(f"base64 -d {remote}.b64 > {remote}")


SIGNER = pathlib.Path(__file__).with_name("desk_sign_manifest.py")


def perform_manifest(nonce):
    signed = subprocess.run([sys.executable, str(SIGNER), nonce], capture_output=True,
                            text=True, timeout=240)
    if signed.returncode != 0:
        return {"act": "manifest.sign", "nonce": nonce, "error": "sign-failed",
                "detail": (signed.stdout + signed.stderr)[-600:]}
    try:
        pointer = json.loads(signed.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"act": "manifest.sign", "nonce": nonce, "error": "signer-unreadable",
                "detail": signed.stdout[-400:]}
    payload = json.loads(pathlib.Path(pointer["payload"]).read_text(encoding="utf-8"))
    payload["nonce"] = nonce
    return payload


def perform_connect(nonce):
    host = box_json("cat /srv/deadlock-classic/session/host.json")
    origin = host.get("url", "")
    if not origin:
        return {"act": "session.connect", "nonce": nonce, "error": "host-origin-absent"}
    result = subprocess.run(
        [sys.executable, "-m", "classic.cli", "session", "connect", "--origin", origin,
         "--session", "scratch-match-0005", "--game", GAME, "--relay-port", "27116",
         "--timeout", "90"],
        cwd=str(REPO), capture_output=True, text=True, timeout=150)
    detail = (result.stdout or "")[-600:] + (result.stderr or "")[-400:]
    return {"act": "session.connect", "nonce": nonce,
            "evidence": [f"exit:{result.returncode}", detail]}


def main(rounds=20, gap=6):
    seen = set()
    for _ in range(rounds):
        state = box_json(BOX_DESK + " pending")
        for row in state.get("pending", []):
            nonce = row.get("nonce")
            act = row.get("act")
            if nonce in seen:
                continue
            seen.add(nonce)
            if act == "manifest.sign":
                payload = perform_manifest(nonce)
            elif act == "session.connect":
                payload = perform_connect(nonce)
            else:
                continue
            remote = f"/tmp/desk-submit-{nonce[:8]}.json"
            upload(payload, remote)
            submitted = box_json(f"{BOX_DESK} submit {remote}")
            print(json.dumps({"act": act, "nonce": nonce, "submit": submitted}, default=str)[:400])
        time.sleep(gap)
    return 0


if __name__ == "__main__":
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    sys.exit(main(rounds))
