from __future__ import annotations

import json
import os
import pathlib
import socket
import subprocess
import time
import urllib.error
import urllib.request

import cua_ticket

SESSION = pathlib.Path("/srv/deadlock-classic/session")
HOST_JSON = SESSION / "host.json"
TUNNEL_JSON = SESSION / "tunnel.json"
GAME_TUNNEL_JSON = SESSION / "game-tunnel" / "tunnel.json"
HOST_OUT = SESSION / "host.out"
REPO = pathlib.Path("/srv/deadlock-classic/project/deadlock-classic")
VENV = pathlib.Path("/srv/deadlock-classic/venv/bin/python")
GAME = pathlib.Path("/srv/packages/steam-library/steamapps/common/Deadlock")
STORE = pathlib.Path("/srv/deadlock-classic/state/deadlock-classic")
CLOUDFLARED = "/usr/local/bin/cloudflared"
PROTON = "/opt/ge/GE-Proton11-14-x86_64/proton"
ENGINE_LOG = pathlib.Path("/tmp/cua-engine-act.log")
ENGINE_WAIT_SECONDS = 180
ENGINE_ARGS = [
    "-noassert", "-insecure", "-DANGER_MODE_ignore_schema_mismatches", "-game", "citadel",
    "-allow-no-lobby-connect", "+tv_enable", "0", "+citadel_upload_replay_enabled", "0",
    "-dedicated", "-convars_visible_by_default", "-allow_no_lobby_connect", "-noassert",
    "+map", "dl_midtown", "+exec", "citadel_botmatch_practice_6v6_hard",
    "citadel_solo_bot_match", "true", "-port", "27115",
]
HOST_PORT = 8797
RELAY_PORT = 8798
ENGINE_PORT = 27115
WAIT_SECONDS = 120

ACTS = {
    "engine.launch": {"executor": "deadlock.host.start", "postcondition": "engine.listening"},
    "tunnel.matchmaking.start": {"executor": "deadlock.host.start", "postcondition": "matchmaking.health-200"},
    "tunnel.game.start": {"executor": "deadlock.host.start", "postcondition": "game-tunnel.answers"},
    "relay.serve": {"executor": "deadlock.host.start", "postcondition": "relay.listening"},
    "manifest.sign": {"executor": "desk.control-surface", "postcondition": "manifest.verifies"},
    "session.connect": {"executor": "desk.control-surface", "postcondition": "relay.records-client"},
}
DESK_ACTS = ("manifest.sign", "session.connect")
DESK_WAIT_SECONDS = 240


class Refusal(Exception):
    def __init__(self, code: str, detail: str) -> None:
        super().__init__(code)
        self.code = code
        self.detail = detail


def _read_json(path: pathlib.Path) -> dict:
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return {}


def _ports() -> dict:
    out = subprocess.run(["ss", "-H", "-lun"], capture_output=True, text=True, timeout=30)
    udp = out.stdout
    out = subprocess.run(["ss", "-H", "-ltn"], capture_output=True, text=True, timeout=30)
    tcp = out.stdout
    return {
        "engine": f":{ENGINE_PORT} " in udp or f":{ENGINE_PORT}\n" in udp,
        "relay": f":{RELAY_PORT} " in tcp or f":{RELAY_PORT}\n" in tcp,
        "host": f":{HOST_PORT} " in tcp or f":{HOST_PORT}\n" in tcp,
    }


def a2s(port: int = ENGINE_PORT, host: str = "127.0.0.1", timeout: float = 4.0):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(timeout)
    try:
        sock.sendto(b"\xff\xff\xff\xffTSource Engine Query\x00", (host, port))
        data, _ = sock.recvfrom(4096)
        return {"reply_bytes": len(data), "head": data[:8].hex()}
    except OSError as error:
        return {"reply_bytes": 0, "error": type(error).__name__}
    finally:
        sock.close()


def http(url: str, timeout: float = 20.0):
    request = urllib.request.Request(url, headers={"user-agent": "cua-driver/act"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return {"status": response.status, "bytes": len(response.read(4096))}
    except urllib.error.HTTPError as error:
        return {"status": error.code, "bytes": 0}
    except (urllib.error.URLError, OSError) as error:
        return {"status": 0, "error": type(error).__name__}


def host_command() -> list:
    return [
        "runuser", "-u", "alacrity", "--", "env", "HOME=/home/alacrity",
        str(VENV), "-m", "classic.cli", "session", "host",
        "--port", str(HOST_PORT), "--out", str(SESSION), "--store", str(STORE),
        "--localization", str(GAME / "game/citadel/resource/localization"),
        "--trust", str(STORE / "trust.json"), "--map", "dl_midtown",
        "--server-host", "127.0.0.1", "--server-port", str(ENGINE_PORT),
        "--tunnel", "--cloudflared", CLOUDFLARED, "--relay-port", str(RELAY_PORT),
    ]


def engine_command() -> list:
    return [
        "runuser", "-u", "alacrity", "--", "env", "HOME=/home/alacrity",
        "DISPLAY=:0", "XAUTHORITY=/home/alacrity/.Xauthority",
        "STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation",
        "STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic",
        "SteamAppId=1422460", "SteamGameId=1422460",
        PROTON, "run", "./game/bin/win64/deadlock.exe", *ENGINE_ARGS,
    ]


def launch_engine() -> dict:
    reply = a2s()
    if reply["reply_bytes"] > 0:
        return {"reused": True, "a2s": reply}
    with ENGINE_LOG.open("ab") as log:
        subprocess.Popen(["setsid", *engine_command()], cwd=str(GAME), stdout=log,
                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    deadline = time.time() + ENGINE_WAIT_SECONDS
    last = reply
    while time.time() < deadline:
        time.sleep(6)
        last = a2s()
        if last["reply_bytes"] > 0:
            return {"reused": False, "a2s": last, "waited": True}
    return {"reused": False, "a2s": last, "waited": True, "timeout": ENGINE_WAIT_SECONDS}


def host_running() -> bool:
    out = subprocess.run(["pgrep", "-af", "classic.cli session host"], capture_output=True, text=True, timeout=30)
    return "classic.cli session host" in out.stdout


def start_host() -> dict:
    if host_running() and _read_json(TUNNEL_JSON).get("url"):
        return {"reused": True, "command": host_command()}
    HOST_JSON.unlink(missing_ok=True)
    TUNNEL_JSON.unlink(missing_ok=True)
    GAME_TUNNEL_JSON.unlink(missing_ok=True)
    SESSION.mkdir(parents=True, exist_ok=True)
    with HOST_OUT.open("ab") as log:
        subprocess.Popen(["setsid", *host_command()], cwd=str(REPO), stdout=log,
                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    deadline = time.time() + WAIT_SECONDS
    while time.time() < deadline:
        host = _read_json(HOST_JSON)
        tunnel = _read_json(TUNNEL_JSON)
        game = _read_json(GAME_TUNNEL_JSON)
        if host.get("url") and tunnel.get("url") and game.get("url"):
            return {"reused": False, "command": host_command(), "host_url": host["url"],
                    "relay_url": tunnel["url"], "game_url": game["url"]}
        time.sleep(3)
    raise Refusal("HostStartFailed", f"host did not publish host.json, tunnel.json and game tunnel within {WAIT_SECONDS}s")


def postcondition(act: str, host: dict) -> dict:
    ports = _ports()
    tunnel = _read_json(TUNNEL_JSON)
    game = _read_json(GAME_TUNNEL_JSON)
    host_doc = _read_json(HOST_JSON)
    matchmaking_url = tunnel.get("url") or host.get("relay_url") or ""
    game_url = game.get("url") or host.get("game_url") or ""
    if act == "engine.launch":
        launched = launch_engine()
        reply = launched.get("a2s", a2s())
        return {"held": reply.get("reply_bytes", 0) > 0,
                "postcondition": f"udp {ENGINE_PORT} answers A2S",
                "evidence": {"ports": _ports(), "launch": launched, "a2s": reply}}
    if act == "tunnel.matchmaking.start":
        probe = http(matchmaking_url + "/health") if matchmaking_url else {"status": 0, "error": "no-url"}
        return {"held": probe.get("status") == 200,
                "postcondition": f"{matchmaking_url}/health answers 200",
                "evidence": {"url": matchmaking_url, "probe": probe, "host_url": host_doc.get("url")}}
    if act == "tunnel.game.start":
        probe = http(game_url + "/health") if game_url else {"status": 0, "error": "no-url"}
        return {"held": probe.get("status") in (200, 400, 426),
                "postcondition": f"{game_url}/health answers the relay",
                "evidence": {"url": game_url, "probe": probe}}
    if act == "relay.serve":
        return {"held": bool(ports["relay"]), "postcondition": f"tcp {RELAY_PORT} accepts connections",
                "evidence": {"ports": ports, "relay_url": tunnel.get("url")}}
    raise Refusal("ActUnknown", f"{act} is not a declared act")


def run(act: str, ticket_id: str) -> dict:
    if act not in ACTS:
        raise Refusal("ActUnknown", f"{act} is not a declared act")
    rows = []
    if cua_ticket.TICKETS.is_file():
        rows = [json.loads(line) for line in cua_ticket.TICKETS.read_text(encoding="utf-8").splitlines() if line.strip()]
    latest = {}
    for row in rows:
        latest[row.get("ticket")] = row
    ticket = latest.get(ticket_id)
    if ticket is None:
        raise Refusal("TicketUnknown", f"{ticket_id} is not in the ledger")
    if ticket.get("state") != "OPEN":
        raise Refusal("TicketClosed", f"{ticket_id} is {ticket.get('state')}; an act is executed once")
    if ticket.get("verb") != act:
        raise Refusal("ActMismatch", f"{ticket_id} authorizes {ticket.get('verb')}, not {act}")
    if act in DESK_ACTS:
        import cua_desk
        authorization = cua_desk.authorize(act, ticket_id)
        deadline = time.time() + DESK_WAIT_SECONDS
        while time.time() < deadline:
            if cua_ticket.RECEIPTS.is_file():
                for line in cua_ticket.RECEIPTS.read_text(encoding="utf-8").splitlines():
                    if not line.strip():
                        continue
                    row = json.loads(line)
                    if row.get("ticket") == ticket_id:
                        return {"ticket": ticket_id, "act": act, "receipt": row["digest"],
                                "state": row["state"], "postcondition": row["postcondition"],
                                "evidence": row.get("observed", {})}
            time.sleep(5)
        raise Refusal("DeskExecutorAbsent",
                      f"authorization {authorization['nonce']} awaited the desktop executor for "
                      f"{DESK_WAIT_SECONDS}s; ticket {ticket_id} stays open")
    host = start_host()
    observed = postcondition(act, host)
    tick = int(ticket.get("window", {}).get("opened", 0)) + int(time.time()) % 1000
    state = "HELD" if observed["held"] else "ABSENT"
    evidence = [f"executor:{ACTS[act]['executor']}",
                f"postcondition:{ACTS[act]['postcondition']}",
                f"host_reused:{host.get('reused')}"]
    closed = cua_ticket.close(ticket, state, tick, observed["postcondition"],
                             "witness:" + observed["postcondition"])
    body = cua_ticket.emit(closed)
    receipt_row = {
        "schema": "civilian.receipt/1",
        "ticket": ticket_id,
        "act": act,
        "state": state,
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "postcondition": observed["postcondition"],
        "evidence": evidence,
        "observed": observed["evidence"],
        "artifact": body["artifact"],
        "digest": body["digest"],
    }
    cua_ticket.RECEIPTS.parent.mkdir(parents=True, exist_ok=True)
    with cua_ticket.RECEIPTS.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(receipt_row, sort_keys=True) + "\n")
    if not observed["held"]:
        raise Refusal("PostconditionNotHeld", f"{act}: {observed['postcondition']} did not hold")
    return {"ticket": ticket_id, "act": act, "receipt": body["digest"],
            "state": state, "postcondition": observed["postcondition"],
            "evidence": observed["evidence"]}


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 2:
        print(json.dumps(run(sys.argv[1], sys.argv[2]), indent=1, default=str))
    else:
        print(json.dumps({"acts": ACTS, "ports": _ports(), "host_running": host_running(),
                          "a2s": a2s()}, indent=1))
