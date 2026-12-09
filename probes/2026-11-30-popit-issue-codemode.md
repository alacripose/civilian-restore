# popit issue #1 through the CUA development kit

Generated 2026-11-30T06:21:55+00:00.

Probe `probes/popit-issue-codemode.json` digest `blake3:b51f17145435036bfa145ae5b8b75d18435c886242d57c67e4a1a97e521ccdf5`.

State: `held`.

## What was run

`tools/run_popit_issue_codemode.py` in popit-shell composes one turn of fenced `tool` blocks and the

kit executes it: family refusals brought forward, the Debian host probed, `tools/gate.py`,

`tools/app_package_probe.py` and `tools/ui_audit_kit.py` run as script files, the ledger chained.

| receipt | state | digest recomputed |
|---|---|---|
| `codemode` | `held` | match |
| `package_facts` | `held` | match |
| `admission` | `held` | match |
| `ui_audit` | `held` | match |
| `seed` | `held` | match |
| `talk_player` | `held` | match |
| `talk_warden` | `held` | match |
| `store_read` | `held` | match |

## Verified values

- Settings pin `popit-settings@277+blake3:442f747a8b4cd917eb4252a1a9cffdd90935b305b74adfcf3ada9e977e9f7d5e`. package `app-dialin@196+blake3:c9a06e097a8ec1826591f5cc8525919eda09c3ef2585dbff4b6333b7927005d1`.
- Contour frames `{"contour.json": "blake3:7fbbf2621774c2f05e7bf364e3555ec48495c3925808fe2986e0c3a8d889352b", "controls": ["plus"], "ui/contour.js": "blake3:257b174bb83604a1f074dd03d37aa719888503d7e95477a93e466af06252391d"}`.
- Launch proof `True`. dependency declared `True`.
- Dual signers `[('Popit settings publisher', 'blake3:bd1365d29c356', True), ('Owner desk', 'blake3:fd55a62beef92', True)]`.
- Admission `Buffy harness` fingerprint `blake3:2500e33bf87d84ccc6bf38df7fa428657751d32f8e1bb616afa7819c197416d7`, replay attempt `envelope-replay`, witness surfaces `7`.
- Debian host `DESKTOP-1PSLSA3` store `active` axis `200`. WSL is the transport, never the workspace, and the restore target is the physical Debian machine.
- Public desk `https://phentermine-rebecca-dvd-examinations.trycloudflare.com` answered `200`.
- Civilian store `3439` rows, by kind `{"localization.fact": 3436, "civilian.self": 1, "chat": 2}`, digest `blake3:f3d5d2d78f00f0c39be14508d5858a1c4a0449cd7da2bcd9e33217faaa7a0cce`.
- Kit ledger `291` rows, by kind `{"call": 22, "turn": 2, "family": 261, "act": 4, "autology": 2}`, head `blake3:fced6262e4dcde17b427f70fa9e4659a100a4ed8029b408669125ab9b007c008`.

## Refusals and collisions

- collision `inline-probe-in-harness`: inline python heredocs ran as harness commands while the kit was being wired. no file was authored through a heredoc, and every kept probe is a script file
- collision `desk-tunnel-provisioning-rate-limited`: the first tunnel attempt answered 429 from trycloudflare. the second attempt provisioned and its origin is the one recorded
- collision `wsl-transport-never-workspace`: Debian work was carried by wsl.exe as transport only. WSL was never a workspace and never the restore target

## Stage inputs written

- `F:/Documents/civilian-restore/probes/stages/c-popit-package-and-desk.input.json`
- `F:/Documents/civilian-restore/probes/stages/b-civ01-store.input.json`
- `F:/Documents/civilian-restore/probes/stages/a-engine-tunnel-session.input.json`
