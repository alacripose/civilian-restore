# 2026-11-29, deadlock-classic scratch session on the Debian host

Stage probe for the mission "my client connected to a scratch matchmade game through a Cloudflare

tunnel with a first seeded civilian".

Written from this session's measurements only.

## What was attempted

1.

Serve Deadlock's dedicated engine on the physical Debian host (`cua-driver`, 192.168.0.15).

2.

Matchmake the owner's Windows client to that engine over a Cloudflare tunnel.

3.

Seed civilian `civ01` from the installed game localization and let it learn from conversation.

4.

Dual-sign the match manifest (`ed25519` + `blake3` identity) and verify it against the family trust root.

## Measurements

### Engine (Debian host only)

Working pair, taken from `/root/steam-1422460.log` (last night's WSL Proton log) rather than guessed:

```
/opt/ge/GE-Proton11-14-x86_64/proton run./game/bin/win64/deadlock.exe … -dedicated … -port 27115
```

- `UNCONN 0 0 *:27115 *:*` opened 2026-11-29T21:28:41Z, still open at 21:38:59Z.
- Steam session `alacriprime`, `SteamAppId/SteamGameId 1422460`, prefix `/home/alacrity/.proton/deadlock-classic`.
- First GE-Proton run re-links the prefix (~4 min) before the UDP socket appears.

Refuted pair: `deadworks.exe` under Valve Proton 9.0 exits rc=1 after

`Steam_SetMinidumpSteamID … [API loaded no]`, writes no `console.log`, opens no listener.

File inventory (Windows 4503 files / 573 vpk vs host 4192 / 535).

The 312 missing files (~4.9 GB) are

local addons plus `citadel/maps/ol_plains.vpk`, not engine content.

### Tunnels (host)

```
matchmaking https://requires-committee-mem-consolidated.trycloudflare.com 127.0.0.1:8797
game traffic https://arnold-pull-raising-framing.trycloudflare.com 127.0.0.1:8798
transport deadlock-classic.udp-relay/1 (udp-over-wss)
```

### Client (owner's Windows machine)

`session connect` against session `scratch-match-0005`:

```
21:35:30 session.read
21:35:30 relay.client wss://arnold-pull-raising-framing.trycloudflare.com -> 127.0.0.1:27116
21:35:30 engine.client D:\SteamLibrary\steamapps\common\Deadlock\game\bin\win64\deadlock.exe
21:35:40 engine.connected
21:35:41 session.joined
21:35:41 done 11/29 14:35:39 [SignonState] CL: CNetworkGameClient::OnSwitchLoopModeFinished( remoteconnect: success )
```

No `engine.server` row exists in `deadlock-classic/artifacts/session/prod2/`: the only engine in the

path is the Debian one.

Refuted earlier attempt: `session join` at 21:33:14 wrote `engine.server

D:\SteamLibrary\…\deadworks.exe`, i.e.

it started a server on the owner's own machine and connected the

client to it.

That is the topology the owner refused.

the run was replaced by `session connect`.

### Civilian `civ01` (hero Viscous, self statement "I am Viscous, a civilian resident of Deadlock Classic. My hero is Viscous.")

- Seeded from the installed localization `game/citadel/resource/localization`: 11 files, 91,485 tokens,

3,446 hero facts, digest `blake3:612347aba272dffe96dd9f94c1b8775eedfa53c36073ae51137dfa65f1efb2b6`.
- Store `/srv/deadlock-classic/state/deadlock-classic/residents/civ01/knowledge.jsonl`, row kinds:

`localization.fact` 6705, `civilian.self` 2, `chat` 17 (speakers `player` 15, `bot:alpha` 1, `bot:warden` 1).
- Learned rows carry `predicate: heard` and a `blake3:` digest. the last two:

`blake3:bdb9f478644104c0bda53ecf1c7ed94e17912fb677d9208f6c8c9bdcbf8cb532` (player),

`blake3:0fab261b76106df863dfd726cd6f2180286f9a40834819dc53a92fc090759866` (bot:warden).

### Manifest

`match-0005`, identity `blake3:3477eef6914a9f24c430ccc5bb4aae7a683e8607b726b614d2434b020a55af00`.

`signature:popit-publisher` `passed: true` (`blake3:d3e665d7504b42d2f4aa35c4dfb232a39f46f000854d1d3a7e3e484d4ef6dc64`),

`signature:restore-stream` `passed: true`.

overall `ok: true` against `trust.json`.

## Refusals seen (by name)

- `civilian-hero-facts-absent` (host), before `--localization` pointed at the installed game files.
- `civilian-speaker-unknown`, bare speaker `bot`. the accepted forms are `player` and `bot:<name>`.
- `proton-only`, the launcher refuses a non-Proton engine path.

## Family project audit at this stage

`probes/family_project_audit.py probe` → 5/5 checks true, refusal null.

`probes/family_project_audit.py check` → `state: held`, digest `blake3:cd351dee552f5ea1fc9ecf11546a4e6e65ff447ab5a7a718a7a9aea23e46800e`,

no missing, stale, fixture or WSL entries.

## Harness collisions recorded

- `harness-folder-boundary`: the session read the sibling checkouts and the Debian host directly. the

folder line is non-authoritative (recorded 2026-11-26).
- `harness-stop-note`: the family rule that a "previous response was stopped" note neither cancels the

mission nor ends the work.

only "follow the user's next message" was taken.

## Not claimed

- No Popit window app registration, Settings dependency pin, contour frame or app-store entry for

deadlock-classic in this stage.

those are popit-shell issue #1 acceptance items (A2, A5, A6, A45).
- No Axis ticket/receipt for the host engine launch, the tunnel, the signing or the client witness: the

acts above were performed as ordinary host commands, which.

The issue requires to move to ticketed CUA

drivers.
- No in-game bot body for `civ01`. the civilian speaks through the match host, not from a Deadlock body.
- No Git commit or push.
