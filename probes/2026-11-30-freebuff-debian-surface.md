# Freebuff Desktop on the physical Debian surface

Generated 2026-11-30T06:55:35+00:00.

Probe digest `blake3:e630f658ce4caeaff2fa82f290d24e434485a44ed31ee9626dc018b43b0dbb48`.

State `refused`.

Window state `held`.

sign-in surface `refused` (`plaintext-loopback-surface`).

- Host `cua-driver`, display geometry `1024 768`.
- Orchestrator: `orchestrator listening on http://127.0.0.1:40959`.
- Freebuff window: [{"id": "41943041", "name": "freebuff", "geometry": "WINDOW=41943041 X=10 Y=10 WIDTH=10 HEIGHT=10 SCREEN=0"}, {"id": "41943043", "name": "freebuff", "geometry": "WINDOW=41943043 X=0 Y=0 WIDTH=200 HEIGHT=200 SCREEN=0"}, {"id": "39845891", "name": "Freebuff Desktop", "geometry": "WINDOW=39845891 X=0 Y=0 WIDTH=1024 HEIGHT=736 SCREEN=0"}].
- Sign-in surface: `http://127.0.0.1` digest `blake3:1054cf8d1e7d5bf1b17110e31cd38ff3661390d21ad2beb2945ef1750f610097`, refused, the token is not reproduced here.
- Windows seen: 11. captures on disk: 7.

## Why the surface is refused

The app's launch link is plaintext loopback with no signer.

The family convention is the dual signature.

Two distinct trusted Ed25519 keys, with `dual-signing-absent:…` refusals (`popit-shell/probes/2026-11-29-family-project-stage-receipts.md`).

The kit applies that to surfaces in `popit-shell/tools/cua_devkit/surface.py`.

this probe mirrors the refusal code.

## Acts (real pointer events on the machine's own display)

- `launch` -> Freebuff Desktop window mapped at 0,0 1024x736
- `click` Continue in browser [512, 418] -> the app offered Open browser again / Copy sign-in link
- `click` Copy sign-in link [512, 418] -> the clipboard held the launch link. recorded as a digest, not a token
- `scroll` Freebuff Desktop [512, 400] -> captured
- `open` sign-in launch link in the machine's own Firefox -> Firefox opened the loopback launch URL. the surface was refused, not admitted

## Captures

- `artifacts/renders/debian-01-signin.png` 26528 bytes `blake3:fbce01c5aee940f742ea007470cc129c6c22956abe6e3212ff21cc3558e9dca4`
- `artifacts/renders/debian-02-after-click.png` 29655 bytes `blake3:337038d1a343462f65daa8b0ee6509fe061a41a97e6296ed364809cf06c2597b`
- `artifacts/renders/debian-03-scrolled.png` 42260 bytes `blake3:7221e69c31622a57c71d3459216f79cd7952bc4f1efe11d3840c0945a17d0cf7`
- `artifacts/renders/debian-05-firefox.png` 32382 bytes `blake3:14478e1a8f2e0f58a14928a6d80cd247a01133d5c8a6191848366bb92d06e269`
- `artifacts/renders/debian-login-page.png` 15831 bytes `blake3:ddca87c93789372a01bd64e6eb5c408fda7031be9d1eea15e64e7d9dfe0ca921`
- `artifacts/renders/physical-debian-freebuff.png` 26565 bytes `blake3:a663bc44683d08e2661426eaf6806bdce0d8a6fc41853e1f4fdb7c2e072e77e6`
- `artifacts/renders/physical-debian-root.png` 192850 bytes `blake3:4f5ddaa1d1383dc814e20b2edf82cf413ef090bca61a8ce7542df7ddfa964753`

## Refusals

- `plaintext-loopback-surface`: `"http scheme on 127.0.0.1"`
- `surface-not-dual-signed`: `"the app's launch link carries no signer. the family requires two distinct trusted Ed25519 keys, and this probe can supply none"`
