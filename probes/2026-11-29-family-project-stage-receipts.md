# 2026-11-29, family project audit stage receipts

This probe records the stage-receipt path added to `probes/family_project_audit.py` and the receipts it

produced for the deadlock-classic scratch-match mission.

It is the evidence for the requirement that every

stage carries one receipt that fails by name instead of skipping a class.

## What was added

`python probes/family_project_audit.py stage --stage-input <input.json> [--refresh-registers]` reads a stage

input, builds one class per required class, writes the receipt beside the input under `probes/stages/`, and

emits a single blake3 digest over `{schema, stage, state, classes}`.

`stage` with no input re-reads every

receipt and refuses while.

Any stage is not held or a recorded register block digest no longer matches.

Required classes, in order: `family-registers`, `popit-issue-1`, `civilian-restore-conventions`, `engine`,

`axis-ticket`, `cua-receipt`, `signers`, `settings-package`, `ui-audit-and-launch`, `store-rows`,

`refusals`, `harness-collisions`, `audit-digests`.

Class states: `satisfied`, `failed-by-name` with its refusal, `owner-authorized-and-pending`, `not-entered`.

A stage holds only when every required class is `satisfied`.

The nine popit-shell issue #1 bindings are

cited individually (R1, R9) with their compliance status.

an unrecorded ruling is

`popit-ruling-unrecorded:<id>`.

### The signing class is the family *dual* signature, not two roles

An earlier draft of this receipt modelled signing as two trust roles (a publisher and a stream key) each

signing its own artefact.

That is not the family contract.

`popit-shell/app_package.py` verifies a record

with `signatures` as a list of at least two entries over **the same unsigned record**, from **distinct

trusted public keys** (`app-dual-required`, `app-dual-signature`, `app-dual-untrusted`,

`app-dual-distinct`), beside a `blake3` payload identity printed as `app-<name>@<revision>+blake3:<digest>`.

So the class now requires.

A `blake3` content identity, a primary `ed25519` signature, at least two

`ed25519` signatures that verify over the same record, two distinct fingerprints, and the trust root.

A class short of that is refused `dual-signing-absent:two-distinct-keys`, `…:one-key-signed-twice`,

`…:primary-ed25519-signature`, `…:content-identity-not-blake3` or `…:dual-signature-verify`.

The signed frame is covered by the same identity.

A package must declare every asset it loads

(`contour.js`, `contour-theme.css`, `package.js`, `popit-sw.js`) or it is refused

`app-dependency-undeclared`.

an icon frame is signed only when the package proves the launch it opens

(`launch_proof`).

Those are package-level classes, so they are required on `settings-package` and

`ui-audit-and-launch`, which.

Is where the contour frame and the signed icon frame are named as missing

(`settings-package-absent:…,contour_frames,icon_frame,icon_launch_proof`).

The digest uses the `blake3` module, not a sha256 value labelled blake3.

`selftest` covers the whole path:

`stage-holds-when-complete`, `stage-refuses-missing-class`, `stage-names-unticketed-act`,

`stage-not-entered`, `stage-digest-shape`, 10/10 pass.

## Receipts produced

| Stage | State | Digest | Failed classes |
|---|---|---|---|
| `a-engine-tunnel-session` | `not-held` | `blake3:deebb33ba397bf36d9359c7dd79fad235516c25f505e5ca58b6cd65f893ddb2c` | `popit-issue-1`, `axis-ticket`, `cua-receipt`, `settings-package`, `ui-audit-and-launch` |
| `b-civ01-store` | `not-held` | `blake3:59425697ebaf1244089964826dd41fc71e019c7e88c96f1d4454d69ddfec3416` | same five |
| `c-popit-package-and-desk` | `not-entered` | `blake3:41c5c60b94879a571dbda17f168c0dcfb73fe7aa767877fa6daa935509c5257a` | 13 missing classes enumerated |
| negative control (`controls/`) | `not-held` | `blake3:6d761aaf77a1793e6dd2ef97198eccbb276d98e60fecf7a9ac8376811b339308` | `axis-ticket` refused as `axis-ticket-absent:no-acts-recorded` |

### Satisfied classes in stage (a) and (b)

- `family-registers`, `docs/family-projects.json` `blake3:fcd204e0088041d06557236028f04f29c31e3c8d3c73d3a9820c9fd15407f8a6`,

`docs/FAMILY-PROJECT-AUDIT.md` `blake3:ce0cca711e069877be30cff900aa43444b863942e5ca1657bafb9b3d6f733fea`,

block `blake3:cd351dee552f5ea1fc9ecf11546a4e6e65ff447ab5a7a718a7a9aea23e46800e`, 55 projects.
- `civilian-restore-conventions`, kept probe files and docs recorded, worktree state read from Git.
- `engine`, `UNCONN 0 0 *:27115 *:*`, matchmaking origin `https://requires-committee-mem-consolidated.trycloudflare.com`,

game tunnel `https://arnold-pull-raising-framing.trycloudflare.com`, transport `deadlock-classic.udp-relay/1`.
- `signers`, `blake3+ed25519`: content identity `blake3:3477eef6…`, trust root `blake3:a9a725dc…`,

primary `ed25519` signature from `blake3:d3e665d7…`, and two distinct `ed25519` signatures

(`blake3:d3e665d7…`, `blake3:74757c37…`) verified over the same unsigned match record.
- `store-rows`, 6,724 rows: `localization.fact` 6,705, `civilian.self` 2, `chat` 17

(speakers `player` 15, `bot:alpha` 1, `bot:warden` 1).

whole-store digest

`sha256:991a5673…` because `b3sum` is absent on the host, with per-row blake3 digests.
- `refusals`, `civilian-hero-facts-absent`, `civilian-speaker-unknown`, `proton-only`.
- `harness-collisions`, `harness-folder-boundary`, `harness-stop-note`, `shell-heredoc-authoring`,

`store-digest-algorithm`.

### Failed by name, with the refusal

- `axis-ticket`, `axis-ticket-absent:engine.launch,tunnel.matchmaking.start,tunnel.game.start,relay.serve,manifest.sign,session.connect`

and `axis-ticket-absent:civilian.seed,store.read,civilian.talk`.

Every engine, tunnel, relay, signing,

seed and conversation act ran as a plain host command through the family ssh path.
- `cua-receipt`, the same acts, `cua-receipt-absent:<act>`. No driver receipt exists for any of them.
- `popit-issue-1`, `popit-ruling-not-satisfied:R3,R4,R5,R6,R8,R9`. R3 (Settings-owned four-region UI),

R4 (signature is not a launch), R5 (payload audit, launch proof, dependency closure, admission and client witness as separate checks), R6 (Axis-ticketed CUA

only), R8 (no heredoc, several host runner scripts were heredoc-authored), R9 (A45 HTTPS desk with

Ed25519 admission and a CUA-managed tunnel, the tunnel here is a plain quick tunnel).
- `settings-package`, `settings-package-absent:settings_pin,package_digest,contour_frames,icon_frame,icon_launch_proof`.

No Settings pin, no package digest, no declared contour frame and no icon frame with a proven launch.
- `ui-audit-and-launch`, `ui-audit-and-launch-absent:payload_ui_audit,launch_proof,dependency_closure,admission,client_witness`.

### Negative control

`probes/stages/controls/a-negative-axis-ticket-removed.input.json` is stage (a) data with `axis_tickets`

removed.

Its receipt is `not-held` and the class records `axis-ticket-absent:no-acts-recorded`, a removed

required class refuses by name instead of being skipped.

### Stage (c)

`c-popit-package-and-desk` is `not-entered`.

the receipt names all 13 required classes as missing and the

input enumerates the actual gap.

No Settings pin or package digest, no declared Settings dependency, no

signed four-region window package (A2), no Restore-compatible dependency pin (A5), no exact-payload UI

audit / launch proof / admission / client witness (A6), no HTTPS desk with Ed25519 admission and single-use

nonce (A45), no ticket and no driver receipt for any of it.

## Owner-authorized and pending

- Publication of any app package, desk origin or tunnel is owner-gated and not started.
- Any identity or trust-root change needed to bind the Popit publisher role and the Restore stream role is

owner-gated.

## Verification run in this stage

- `python probes/family_project_audit.py selftest` → 13/13, including `stage-refuses-one-key-twice`,

`stage-refuses-single-signature` and `stage-names-missing-icon-frame`.
- `stage --stage-input probes/stages/a-engine-tunnel-session.input.json --refresh-registers` → `not-held`,

digest above.
- Same for `b-civ01-store`. `c-popit-package.input.json` → `not-entered`.
- Negative control → `not-held`, `axis-ticket-absent:no-acts-recorded`.
- `refresh` → 55 projects. `check` → `held`, `blake3:cd351dee552f…`.
- `stage` (verify mode) → `refused`, `stage-not-held:a-engine-tunnel-session,b-civ01-store,c-popit-package-and-desk`.

stage (a) and (b) report `register_consistent: true` against the post-refresh register digest.

## Collisions recorded

- `shell-heredoc-authoring`, host runner scripts under `artifacts/session/` were written with `cat > f <<EOF`

before the no-heredoc rule was applied.

R8 is marked failed-by-name for both entered stages as a result.
- `store-digest-algorithm`, the host has no `b3sum`. the whole-store digest is sha256 and is labelled

sha256, not blake3.
- `harness-folder-boundary` and `harness-stop-note`, recorded as non-authoritative per the family rule.

## Not claimed

No Axis ticket, CUA receipt, Settings-derived app package, contour frame, app-store entry, HTTPS desk

witness or publication exists for either entered stage or for stage (c).
