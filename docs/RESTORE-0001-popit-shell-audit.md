# RESTORE-0001, Popit Shell evidence record

**Unit:** RESTORE-0001 (family source and runtime integration map), Popit Shell slice

**Recorded:** 2026-11-28

**Method:** read-only source inspection of the pinned refs below.

No build, test, signing, package publication, driver action, host operation or client measurement was performed.

Those acts are reserved to the attested CUA driver under an Axis ticket (`popit-shell/AGENTS.md` §2, RESTORE-0001 work boundary).

And no Axis ticket was held for this unit.

**State:** `present-partial`.

The map rows below are evidence-backed.

the capability they describe is not implemented or not integrated where stated.

## 1. Pin refresh

| Item | Value at this record |
|---|---|
| `alacripose/popit-shell` `main` | `d02acf3466dbf5773f56df20ee14f5faf44caa68` |
| Governance branch `ticket-0009-family-mcp-devkit-refusal-first` | `9bac42f02f7f334fba6427ddd09dad34bece192f` |
| Working tree | clean, `main` checked out |
| `TICKET-0010` criteria | A1, A60 recorded. ticket `State: open` |
| Campaign baseline pins (`restore-manifest.json`) | unchanged. both popit-shell pins still match |

The governance branch and `main` are still divergent.

`main` is the runtime client, the governance branch carries `AGENTS.md`, `docs/family-mcp-devkit.md`, `docs/family-axis-nine-part-suite.md`, `docs/family-questioning-and-publication.md`.

`docs/family-documentation-standard.md` and `TICKET-0010`.

The authority that governs Popit work therefore lives on a branch that the running client does not contain.

That is a standing freshness hazard, not a defect in either ref.

## 2. Claims re-checked against the owning authorities

A first pass of this unit recorded a findings table of invented claims marked "Confirmed".

And "Rejected" before the authorities that own those questions had been read.

It is superseded here and preserved in §8.

The rows below name where each claim is stated, and.

Check it against the pinned source.

| Claim | Stated in | Finding at `d02acf3` | Locator |
|---|---|---|---|
| App manifests are written with empty dependencies | TICKET-0010 A5. `family-mcp-devkit.md` §3.2 | Confirmed | `publish()` builds the manifest with `"dependencies": []` |
| App identity omits a pin-complete dependency suffix | same | Confirmed | identity is `app-{name}@{revision}+{digest}` only |
| A package can sign and verify while its audit is pending | `family-mcp-devkit.md` §4.2. TICKET-0010 A9 | Confirmed | `audit_state = "passed" if audit is not None else "pending"` is written into the signed record. `verify()` returns `"verified": True` and passes `ui_audit` through unchanged |
| The phone tile does not require a passing audit | `family-mcp-devkit.md` §4.2 | Confirmed | `ui/phone.js` derives a tile from `row.verified === true`, `!refusal` and `launch_proof.ok`. `ui_audit` is never read |
| The store lists on `verified`, not on audit | `family-mcp-devkit.md` §4.2 | Confirmed | `tools/app_store.py` refuses on `not row.get("verified")` and copies `ui_audit` into the row |
| `launch_proof()` does not test audit either | not stated in the sources read | New detail | it checks signed bytes, the four regions, the panel and the window mode |
| A surface with findings is refused | `tools/app_package_probe.py` | Confirmed | the kept probe asserts the `app-ui-audit` refusal, and `publish()` raises on `audit["findings"]` |
| An unrestricted root command tool is exposed | `family-mcp-devkit.md` §2, §6.5. TICKET-0010 A13 | Confirmed | MCP catalogue exposes `debian.command`, *"Run one agent command on Debian as root"*, dispatched to `toast.debian.run()` |
| MCP schemas are typed and bounded | TICKET-0010 A11 | Not met | no `additionalProperties: false`, no enum, no string or array bounds |
| A DevKit app or DevKit MCP group exists | TICKET-0010 A10, A12 | Absent | no `devkit` match in `main`. `app_package.APPS` carries `dialin`, `settings`, `prose` and the two desk apps only |
| Signed subscriber admission is completed | `family-mcp-devkit.md` §3.4 | Disconnected | `SettingsPackage.subscribe()` exists at `settings_package.py`. `ui/package.js::attach()` reads the app document and never calls it |
| A real-time audio/spectrogram stream exists | RESTORE-0004 | Absent | no `spectrogram` match in `main`. audio is WAV artifacts and a local HTTPS upload |
| Dialin pins participant names regardless of call state | 2026-11-27 baseline | Refined | the roster is seeded at startup and deliberately **not** dialled (`"A core row is seeded at startup, not called"`). the defect is a sealed-but-participating roster, not a dial-on-boot behaviour |
| Settings is the only UI base and apps are mutated subscriptions | TICKET-0010 A8 | Confirmed and enforced | `app_base.subscription()`, `app-base-stale`, `app-not-mutated`, `app-chrome-handrolled`, `app-bar-control` and the `bar`/`status`/`body`/`foot` region contract |

The pending-audit behaviour is not a case of Popit over-claiming.

The owning architecture document states it in §4.2.

And lists *"launchable packages with pending audit or missing client witness"* among the refusals the DevKit must make before acting in §6.5.

TICKET-0010 A9 requires the fix.

What `publish()` implements is a deliberate two-step: record `pending` until the driver measures the page.

Then republish through `ensure()` once a clean report matches the payload digest.

The measurement contract is specified and probed, what is missing is the gate that makes `passed` load-bearing on launch, listing and tile verification.

## 3. Popit's own scope map is the authoritative component list

`civilian_scope.py` (`popit.civilian-scope/1`) already declares Popit's civilian surface against named family artifacts, with `wired` / `partial` / `designed` / `blocked` / `owed` states.

A named blocker and a research question per row.

It is the best existing partial answer to RESTORE-0001 for the client layer.

And it should be reconciled into the family map rather than replaced.

Counted two ways at this pin.

The status argument at each `_item(` call site gives **54 rows at `d02acf3`**.

The module's own `state()` returns 54 with an empty error list.

A read-only count mutates nothing, so it needs no ticket:

| State | Rows |
|---|---|
| `wired` | 13 |
| `partial` | 11 |
| `designed` | 2 |
| `blocked` | 27 |
| `owed` | 1 |

**Reconciliation with the requirement source.** Issue #1 A70 records a measured 46-row status (13 wired, 7 partial, 1 designed, 24 blocked, 1 owed).

This pin carries 54 rows at `d02acf3` (13 wired, 11 partial, 2 designed, 27 blocked, 1 owed).

The `wired` count is unchanged.

The eight additional rows are the OpenLock-planes group, `resume`, `retirement`, `graduation` and `cadence-ticks` as `partial`, `organization`, `learning-tree` and `materials` as `blocked`.

`cells-and-lines` as `designed`, which landed in `23dfd01` after the pin A70 measured.

Both figures are correct for their own pin.

The 46 matches `9301ee1` in all five counts, so.

It is a true earlier reading rather than a regression.

The 54 rows at `d02acf3` are the count at this pin and the authoritative work list.

`_unique()` refuses a repeated id and it returned 54 rows, so.

The eight extra rows are additions rather than duplicates.

The rows that decide the campaign, not merely describe it:

- **`durable-identity`, `blocked`.** *"No AgentId/identity record is built. Popit's lane identity is a name string in `civilians.json`."* Campaign invariant 2 (resident continuity) has no implementation on the Popit side. And Popit records that fact itself. - **`cadence-ticks`, `partial`.** *"`life_tick` decays needs when a call happens to arrive, nothing advances a civilian's record on its own cadence. So an idle lane stops living."* Invariant 6 (continuous operation) fails at source level: the resident's life is call-driven. - **`being-record`, `blocked`.** No being record kind exists, identity is a free-text name on a grant. - **`memory-*`, `blocked`, six rows.** Working, episodic, semantic, procedural, social and autobiographical memory have no record kind. The conversation archive is not memory. - **`deterministic-verification`, `partial`.** `verify` accepts the owner's boolean instead of running a machine check over an artifact. The campaign's postcondition stage has no verifier to stand on. - **`retirement`, `partial`.** *"A lane can be `dead` on the failure ladder, which is not retirement: there is no exit path. No retained record and no right to be left alone afterwards."*

Coverage gap in the scope map itself.

It has **no row for Axis authority, CUA ticketing, package conformance or Dialin media**.

Those are exactly the layers RESTORE-0001 must map, so.

The scope map cannot be used as a complete substitute for the family map.

## 4. Production path, as it actually runs today

Traced from caller to consumer in the pinned source.

Nothing below is a claim of witnessed behaviour.

```
name string (civilians.json / dialin.py roster)
 |
 | no AgentId, no revision, no lineage <-- durable-identity: blocked
 v
life_tick / life_apply (in-process, call-driven) <-- cadence-ticks: partial
 |
 v
civilian_features.py decide / gate / verify <-- verify takes a boolean
 |
 +--> axis_bridge.py --> loopback SSH tunnel --> Debian /v1/chat/completions
 | loop token read into memory from the host, never written to disk
 |
 +--> toast.debian.run() <-- arbitrary command, as root, no ticket
 |
 v
voice.py --> Piper WAV artifact --> played on the Windows client
 |
 v
archive / session_archive ledger records
```

What this path does and does not contain:

- **Axis is reached as a model endpoint. Not as an authority.** `axis_bridge.py` calls the Debian host's own chat completions over a loopback tunnel. There is no ticket, no grant, no capability check. And no receipt crossing from Popit into an Axis authorization decision. Per `AGENTS.md` §7 this is a `references`/`consumes` edge for answers, and `not-integrated` for authority. - **The MCP surface contains an authority imbalance.** `debian.command` grants a model-facing caller root execution on the host. `TICKET-0010` A13 requires it removed by name, the pinned `main` still ships it. This is the single largest concrete gap between the recorded requirement and the running client. And it is the reason the DevKit cannot be built on the current catalogue unchanged. - **Speech is a synthesized artifact chain, not a live event stream.** `voice.py` generates WAV files locally. The Debian host is headless by declaration. There is no transcript/spectrogram synchronised to source audio, so RESTORE-0004 has no Popit-side substrate in this pin. - **The evidence boundary is real but the gate is weaker than documented.** Signing, tamper detection. Trust registry, region contract, bar-control refusal and app-base staleness are enforced in `verify()`. Audit state is not.

## 4a. Local authority the harness-only passes did not read

`secure-shell` (the v2 checkout on the owner's disk) carries architecture that the ChatGPT-era documents on the popit-shell branch do not contain.

Four items change claims in this record.

**The delegation action exists.** `server/civilians.mjs` declares `REQUIRED_CAPABILITIES = ["cua_delegate", "witness"]`.

And `server/civilian-life.mjs` emits every CUA-bound candidate as `cua.

{ action: "cua_delegate", scope: "device", state: "ticket-required" }`.

So the Axis vocabulary does carry a delegation action and a required-capability pair.

What is absent is a registered driver declaring it, not the verb.

This record previously implied the Axis had no project-development vocabulary, which is wrong.

**MongoDB is mandatory, and.

`ARCHITECTURE.md` is stale about it.** Owner direction of 2026-11-28 makes MongoDB a non-refuseable requirement for every family project.

The supersession was already recorded, so this is not a new decision.

The local record agrees.

`docs/DECISIONS.md` 2026-11-04 supersedes the 2026-10-31 "no MongoDB" row.

It makes MongoDB mandatory on the Debian host outside a CUA-provided scratch workspace.

That workspace can never be promoted to authority.

The decision cites `SECURE-SHELL-RESTORE@1.ARCHITECTURE.md` §§3 and the owner's words in `answers.txt` line 250.

`mongod` is listening on 27017 in the Debian host now.

That matches the superseding row.

`docs/ARCHITECTURE.md:120` still says "No MongoDB".

It therefore contradicts the superseding decision.

That is a stale document for its owning repository to correct, not an open question.

**The Windows client is the dialin desk.** Owner direction, 2026-11-28.

`docs/ARCHITECTURE.md` §5 and `docs/DECISIONS.md` (2026-10-31) name a fork of the Openlock window manager.

As the display owner and record that fork refusing "the Popit surface".

That row is superseded for the client role: the dialin desk is the Windows client.

The Openlock row stays as the record of what was decided in October rather than being edited.

Away, and.

A supersession row in `DECISIONS.md` is still owed so the two documents stop disagreeing.

The owner's own brief agrees and is the stronger citation.

`OPENLOCK-CONFLUENT-DREAMS-INTERLINE-REV06.md` line 193 records that "The Restore architecture selects MongoDB.

As canonical durable authority on Debian (except isolated CUA scratch workspaces).

Qt 6 as the first native client, BLAKE3 content identity, Debian signing, a stream contract.

Mount receipts as a subordinate contract, and.

Client-owned display/rendering." One sentence carries both rulings: MongoDB canonical.

And a Qt native client rather than the Openlock fork.

That brief is local, and it is the document the ChatGPT-era audit never cited.

**A hygiene finding in the owning repository.** `popit-shell/docs/prose/ala-system/index.html` embeds absolute local paths in committed content.

Observed directly in that file.

The campaign requires public repositories to carry no local absolute paths.

My count of how many report pages are affected was inconclusive because.

My pattern was mis-escaped.

So the affected file count is unknown and is stated as such rather than estimated.

**The gate vocabulary is three-way, and.

This record was using the wrong one.** `docs/DECISIONS.md` (2026-10-31) requires gates.

To answer `held`, `absent` or `refused`, and.

`docs/FIRST-TEN-HOURS.md` repeats it: "an absent witness is a state.

Not a refusal", and only `refused` fails.

This record used the campaign's `blocked`/`unknown` statuses for a missing client witness.

Under the local rule a missing witness is `absent`.

Which is a distinct third state and not a failure.

That distinction is the difference between "the desk is not running" and "the desk was asked.

And refused", and it should be preserved rather than flattened.

**The rule that shapes all of the above:** `docs/ARCHITECTURE.md` §4, "The user surface is the test surface".

A headless backend check is admissible evidence for the backend and not for the shell.

And a browser page is a development fixture rather than a witness.

That is the local, stronger form of the blocker recorded in §5.

And it comes from the project's own architecture rather than from the proposal documents.

## 5. Named blockers for this unit

Recorded per `EVIDENCE-AND-ACCEPTANCE.md` §1.

none of these were worked around.

| Blocker | Scope affected | Why it was not cleared |
|---|---|---|
| No Axis ticket held for any mutation | all source edits, builds, tests, signing, publication, installation, client measurement in `popit-shell` | `AGENTS.md` §2 and RESTORE-0001 forbid model-authored mutation. a missing typed capability is a named blocker, not permission for an ungoverned path |
| No attested driver identity available to this harness | the same class of acts | a harness is ingress context, not a driver (`OWNER-RULINGS.md` 2026-11-27) |
| DevKit MCP group does not exist in the pinned source | typed project/package/ticket/status operations required by A10, A13 | it is a requirement of TICKET-0010, not an implemented surface |
| No CUA driver is registered on the live Axis (inspected 2026-11-28) | every ticketed act: source edit, build, test, signing, publication, client measurement | `GET /api/axis/state` from the running Axis returned `"drivers":[]` with `tickets:0, receipts:0, refusals:0`. a ticket request for `source-edit` and one for `build` each returned HTTP 409 `{"refused":"driver-unknown","subject":"node-1","why":"not registered"}`, and the state was unchanged afterwards. The civilians measure reports `0/2 required capabilities declared` against `["cua_delegate","witness"]`. The reference driver declares `CAPABILITIES = ["witness", "learning-apply"]`, and `requestTicket` refuses any action outside a driver's declared set as `ticket-capability`, so no registered driver can edit source, build, test or sign a package, and none declares `cua_delegate` |
| No test, gate or probe executed | every `wired` row in §3 | executing `tools/gate.py`, the probes or the suites is a gated act. all `wired` rows are therefore `present-connected-unverified` for the purposes of this campaign, not witnessed |

The requirement source states the same boundary in its own words.

Issue #1 requires that "Every source edit, app build, test, signing/publishing act.

Process lifecycle operation and client measurement occurs through ticketed CUA drivers.

A model or MCP endpoint cannot self-authorize," and records that "the family Debian driver must perform.

And witness implementation through the authorized process." Its evidence section also states plainly that no runtime DevKit.

Parser gate, Axis driver capability, package migration, CUA receipt, Windows/Qt witness or OTA phone witness is claimed.

That makes A2 (a measured CUA window for the DevKit app).

A6 (a real client witness as a launch condition).

And A10 (actual client review) unreachable from a tooling alone, regardless of how the code is written.

They need a driver receipt, and A6.

And A10 additionally need a real Windows/Qt or OTA phone witness.

The only alternative to that receipt is a false one, which.

A12 lists as a negative test.

Consequence: no row in this record may be cited as a pass.

Popit's `wired` rows are Popit's own self-assessment at a pinned commit, and.

They remain `present-connected-unverified` until a driver-run receipt exists.

## 6. Smallest next authorized units

Dependency-ordered, each owned by the correct repository and authority.

None of these is authorized by RESTORE-0001 alone.

each needs its own ticket.

1.

**`popit-shell`, remove `debian.command` from the MCP catalogue.** TICKET-0010 A13.

Smallest, highest-value, fully reversible.

Blocked only on an Axis ticket for the edit and a driver to perform it.

2.

**`popit-shell`, make audit state load-bearing.** Require `ui_audit == "passed"` with a matching payload digest before `launch_proof()`.

Before the store lists a package, and before a tile verifies.

TICKET-0010 A9.

Needs a kept negative fixture: a package with `pending` must be refused by name.

3.

**`popit-shell`, pin the Settings identity into app manifests and identities.** TICKET-0010 A5.

The gap is one field in `publish()` plus the identity suffix.

But it changes the digest domain of every app.

So it must ship with a revision migration and consumer fixtures.

4.

**`popit-shell`, a durable identity record, owned by the family.

Not invented here.** `durable-identity` is `blocked` pending a family schema, Popit must not author its own.

This is an owner/spec question for the campaign surface, not a Popit decision.

5.

**`popit-shell`, cadence owned by a process, with a tick receipt.** `cadence-ticks`.

Depends on 4, because a cadence that advances an unnamed lane advances nothing durable.

6.

**`civilian-restore`, reconcile `civilian_scope.py` into the family map** and add the four missing layers (Axis authority, CUA ticketing.

Package conformance, Dialin media) as first-class rows.

## 7. What this record does not establish

- That any Popit capability works. No gate, probe, suite, window, package or client was measured. - That TICKET-0010 acceptance is progressed beyond the documents already on the governance branch. - That the Debian Axis driver is reachable, attested or ticketed from this machine today. The last recorded state is a snapshot, not a live reading. - That the family map is complete. Only the Popit slice was inspected in this unit, Popit Call, Secure Shell Restore, Shploingus, `ala_civ_bots_prototype`, `ala-cities`. SWF Cell Runtime, DL OpenShell, Hyperskill and Brass Meridian were not re-read for this record.

A later pass does not erase this record.

Superseding evidence must be appended with its own pin and boundary.

## 8. Retained failure: this unit's first pass

Recorded per `EVIDENCE-AND-ACCEPTANCE.md` §7 and `popit-shell/AGENTS.md` §5.

The first pass is named here rather than deleted, because.

An erased error teaches the next unit nothing.

What went wrong:

- Findings were issued before the authorities that own the questions were read: `docs/family-mcp-devkit.md` (which answers the. Pending-audit question in §4.2 and requires it refused in §6.5), `docs/family-development-policy.md`. And the kept probe `tools/app_package_probe.py` that defines the intended pending/findings contract. `AGENTS.md` §1 makes reading those a precondition of planning. - Several rows **rejected claims no authority made**. Manufacturing a claim and then rejecting it is worse than leaving the row `unknown`: it reads. As a correction of the baseline while proving only that the source was not read. - `launch_proof()` was read only as far as the first return and its behaviour was nevertheless described. - Grep output was treated as verification. A match line is a locator, not a reading. The same section of `AGENTS.md` calls a static scan supplemental. - One search was issued with its flag after the path spec. And failed outright (`fatal: unable to resolve revision: -A`). The failure was noticed and the question left open instead of being re-run. Which is the exact "observe the error, keep going" pattern the ticket exists to stop.

What the correction changed:

- §2 was rewritten against the owning documents and the probe. And each row now names where its claim is stated. - The status breakdown in §3 was re-derived by counting the status argument at every call site. (13/11/2/27/1, sum 54) rather than read by eye. The earlier figure was correct, the method by which it was produced was not. And an unverified figure that happens to be right is still not evidence. - The subscriber-admission disconnection in `family-mcp-devkit.md` §3.4 was found only on the second pass. And is now a row.

What the correction did not change.

The pins, the source locators, the named blockers in §5.

And the rule that no row in this record is a pass.

## 9. Answers from the family brief, 2026-11-28

The unit read `popit_base/references/OPENLOCK-CONFLUENT-DREAMS-INTERLINE-REV06.md`.

That document answers questions left open in §4a and §5.

Each answer is appended as a dated line.

`secure-shell/docs/history/AGENTS.full.md` forbids deleting an older line to make a record look current.

Row one, the store.

The brief's part "Secure Shell Restore.

The target architecture" says the architecture "selects MongoDB as canonical durable authority on Debian".

It adds one exception, isolated CUA scratch workspaces.

Four local files still carry the older refusal.

They are `ARCHITECTURE.md` §6, `PLAN.md` §6, `SELECTIONS.md` S2-F, and `FIRST-TEN-HOURS.md`.

`DECISIONS.md` 2026-11-04 already adopts a store on the Debian host.

The brief names the store.

The four refusal lines give way to it and to the owner decision of 2026-11-28.

Row two, the client.

The brief names Qt 6 as the first native client.

It gives Qt 6 rendering, focus, input and CUA observation.

That ends the client question for the Restore target.

The Windows dialin desk stays the Windows client under the same owner decision.

`SELECTIONS.md` S1 forked the Openlock Panorama shell on 2026-10-31.

That fork gives way to Qt 6 here.

It stays the evidence of what a display must carry.

Row three, the path.

The brief fixes one order.

Content identity comes first.

Then the Debian signature, then the admission decision, then.

The stream, then the client mount, then the client witness.

§4 of this record lists the same path from Popit's code.

The brief fixes the order and the owner of each step.

Row four, the identity.

The canonical form is `name@<monotonic-integer-revision>+blake3:<64 lowercase hex>`.

Popit writes `app-{name}@{revision}+{digest}` over a SHA-256 digest.

The brief's legacy policy treats that form as a legacy pattern.

Legacy patterns are quarantined, identified and migrated, and refused by name.

§6 unit 3 called this one field.

It is one field plus a digest domain, so every existing app identity moves.

Row five, the stars.

The brief says the six-star model covers civilian cadence, jobs, courts and learning trees.

That is the five axes of §2 plus the receipt axis.

A star with no lens stays refused.

A lens with no reading stays absent.

The brief states its own limit, and the record keeps it.

The planning document "explicitly does not claim implementation or client witness".

Nothing in these rows is a pass.

It is a change of authority, and the next unit inherits it.

## 10. The dictionary audit, and what the prose badge hid

Issue #1 was read live on 2026-11-28, sections A1 to A80.

The fetched rendering carries visible ellipses, so.

It is a rendering and not a complete transcript.

A80 requires that limit to be recorded rather than hidden, and it is recorded here.

The issue names the rule this unit was missing: "Prose inventory, copy cleanliness, reference coverage.

Reference freshness and driver availability must be separate states." It also states that the report "says 1,739.

Drawn strings and 741 hits while displaying passed".

A11 makes that ambiguous status its own acceptance item.

The program's own inventory agrees with the issue on both counts.

`docs/prose/popit-shell/inventory.json` carries `visible: 1739` and `hits: 741`, and its eleven rule counters sum to 741.

The inventory carries no status field at all.

The word "passed" is computed in the page, not in the reading.

`probes/dictionary_audit.py` reads that inventory and reports five separate states.

Measured on the pinned copy:

| Reading | State | Detail |
|---|---|---|
| inventory | present | rendered 2026-11-26T03:08:52Z |
| cleanliness | refused | 741 hits, code `copy-not-clean` |
| freshness | current | 49.1 hours old |
| driver | staged | `/srv/ingest/family-prose/popit-shell` |
| hygiene | refused | 60 absolute paths, code `absolute-path-leaked` |

So the page was wrong by its own data.

Cleanliness is refused with 741 hits, and the badge over the same reading said passed.

Page generation is not clean copy, which is the sentence the issue already states.

The probe takes its word list from the family checker itself, so.

A dictionary here cannot drift from the one the family uses.

It found 116 dictionary words across the inventory's texts, and 1322 occurrences in all.

The hygiene row is a second defect on the same artifact.

Sixty keys under `strings` are absolute Windows paths, so.

The generated page publishes local paths beside the copy.

That is refused by name, and popit-shell already owns `tools/redact_paths.py` for the repair.

One reconciliation belongs here.

A70 of the issue names a 46-row status, with 13 wired, 7 partial, 1 designed, 24 blocked and 1 owed.

That vector is exactly `civilian_scope.py` at `9301ee1`.

The pinned module yields 54 rows, because `23dfd01` added eight and removed none.

The two readings do name different revisions, and.

The revision is now identified rather than guessed.

A44 holds the stale quote against the current source, so.

The campaign adopts 54 and keeps 46 as history.

`docs/audit-threads-reading.md` carries the table.

`probe` mode starts its own server and reads its own surface.

6 passed, 0 failed, 0 blocked.

A missing surface answers `surface-absent`, as TICKET-0003 requires of any tool that claims a reading.

The boundary is stated in the source itself.

This is a read of another project's generated reading.

It is not a popit-shell app, it does not repair the badge, and.

It does not run the program's own `probe` subcommand.

A11 stays open until popit-shell's report separates its own states.

## 11. One probe reads the family, and the sweep is retired

The owner stopped the directory sweep on 2026-11-28, in the words "Stop using bash locate commands.

Dictionary audit probes are to replace this family wide".

So the roster and each project's root now come from the prose program's own inventory.

Which carries a `root` field beside every reading it makes.

`probes/dictionary_audit.py family --prose-root <popit-shell>/docs/prose` reads every `*/inventory.json` and reports the separated states per project.

Measured on 2026-11-28:

| Project | Cleanliness | Hits | Driver | Age |
|---|---|---|---|---|
| deadlock-model-forge | refused | 4157 | staged | 49.1 h |
| ala-system | refused | 2947 | staged | 49.1 h |
| db-mc-indev | refused | 2360 | staged | 49.1 h |
| brass-meridian | refused | 884 | staged | 49.1 h |
| portal-shell | refused | 853 | staged | 49.1 h |
| popit-shell | refused | 741 | staged | 49.1 h |
| alacripose-landing | refused | 443 | staged | 49.1 h |
| AWA3D | refused | 350 | staged | 49.1 h |
| income-engine | refused | 221 | staged | 49.1 h |
| mc3-client13 | refused | 100 | staged | 49.1 h |
| laya-cua-agent | refused | 29 | staged | 49.1 h |

The totals are 11 projects, 0 clean, 11 refused, and 13085 hits.

Every project carries the same two refusals, `copy-not-clean` and `absolute-path-leaked`.

All eleven were rendered in the same second, 49.1 hours before this reading.

Eleven pages display `passed` over those numbers.

That is the ambiguity A11 names, measured at family scale rather than in Popit alone.

The roster is the limit of the instrument, and that limit is itself a finding.

The projects read are the eleven above.

Seven projects named in `restore-manifest.json` are absent from the roster.

Secure-shell, shploingus-clean, ala_civ_bots_prototype, ala-cities, popit-call, swf-cell-runtime and dl-openshell.

Hyperskill has no checkout at a path this machine reads.

So the probe replaces the sweep for the projects it reads, and.

It declines to speak for the ones it does not.

A map row for a project outside the roster is `unknown` with that reason attached, not an inference from a directory name.

The repair is one roster row per project, owned by popit-shell's prose program, and.

It needs its own ticket.

The boundary holds.

No source outside this repository was edited, no gate in another project was run.

And the eleven refusals stand until each owning project repairs them.

## 12. The roster is eleven literal names, and the roots are two folders

Section 11 said seven projects were "absent from the roster" and stopped there.

That was true about the list and misleading about the projects.

The owner asked the fair question on 2026-11-28, which.

Is whether those projects are missing from the drives or being ignored.

The source answers it, and the answer is not flattering to the roster.

`ROSTER` in `popit-shell/tools/prose_family.py` is a literal tuple of eleven names.

`PROJECTS_ROOTS` is a tuple of two folders, the `Documents` folder on the F drive and the `Documents` folder under the home directory.

`report()` reads `ROSTER` by default.

The `--project` flag accepts any name it can resolve under those two roots.

So the gap has three different causes, and they are not the same thing.

| Project | On the drive | Under a program root | In `ROSTER` | Cause of the gap |
|---|---|---|---|---|
| shploingus-clean | yes | yes | no | left out of the literal list |
| ala_civ_bots_prototype | yes | yes | no | left out of the literal list |
| secure-shell | yes | yes | no | left out of the literal list |
| ala-cities | yes | no | no | sits one folder above both roots |
| secure-shell-restore | no checkout found | no | no | not staged on this machine |
| popit-call | no checkout found | no | no | not staged on this machine |
| swf-cell-runtime | no checkout found | no | no | not staged on this machine |
| dl-openshell | no checkout found | no | no | not staged on this machine |
| hyperskill | skill folder only | no | no | installed as a skill, not a checkout |

None of these are other people's projects.

Every one is `alacripose/*` in `restore-manifest.json`, and `secure-shell` is the private one.

The only external project in the map is Freebuff, and it is marked `references`.

Three of the nine are readable by the program today with one flag.

They are the owner's own projects, and the program never names them.

That is a list defect, and.

It costs less to repair than a staging problem does.

The repair belongs to popit-shell, and it is two edits.

Add the three names it can already read, and.

Add the home folder as a third root so `ala-cities` resolves.

This record applies neither edit.

A roster row is a source change in that project, and.

It needs that project's own ticket.