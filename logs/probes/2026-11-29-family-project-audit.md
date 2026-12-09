# 2026-11-29 family project audit

## Scope

This record reads the family project roster and the family archive class across the owner's drives.

The roster rule is every project owned or named by the owner.

The only excluded projects are six third-party Git checkouts whose remote belongs to another person.

The older-account root is written as `<legacy-home>`.

The other drives are written as `<drive-F>`, `<drive-D>` and `<home>`.

These are placeholders, not literal Windows paths.

## Readings

| Reading | Value |
|---|---|
| Extracted projects | 55 |
| Excluded third-party checkouts | 6 |
| Family archives | 33 of 1,035 |
| Third-party archive references | 625 |
| Unreadable archives | 362 |
| Unknown project archives | 13 |
| Empty archives | 2 |
| Archive-only project rows | 10 |

The canonical roster is `docs/FAMILY-PROJECT-AUDIT.md`.

The machine rows are `docs/family-projects.json` and `docs/family-archives.json`.

## CSDK lineage

The family has its own CSDK checkouts across time.

They are not the official CSDK checkout.

The 13 rows include CSDK10, CSDK11, CSDK12 and CSDK13 material, plus the compiler and Lua surfaces.

The extracted rows are in the family roster.

The archived rows remain archive-only until extraction.

The CSDK record is `docs/FAMILY-CSDK-CHECKOUTS.md`.

## Primelock boundary

Primelock is a separate lineage.

Its addons are staged under `Project8Staging/Reduced_CSDK_10/content/citadel_addons` in the older account.

The addon folders are `primelock_3lane`, `primelock_assets`, `primelock_openlock` and `openlock_primelock_em1_soldier`.

The local `<drive-F>/Documents/primelock` entry is one compiled model file.

It is not a CSDK root and it is not the official CSDK.

## Checks run

`python probes/family_project_audit.py merge` rebuilt the roster and archive rows.

`python probes/family_project_audit.py agents --create` rewrote the generated block in all 55 extracted project AGENTS files.

`python probes/family_project_audit.py check` returned `held` with no missing and no stale blocks.

`python probes/family_archive_audit.py check` returned `held` for 1,035 archives and 33 family archives.

`python tools/prose_gate.py F:/Documents/portal-shell/tools/ui_prose.py` passed for the canonical audit, the CSDK record and the root AGENTS file.

`python tools/check_all.py --config.civilian-check.json` ran the campaign checks.

## Limits

This is a source and archive audit.

It did not build, compile, install or run a CSDK checkout, Primelock or a game client.

Presence is not production integration.

A family-owned checkout is not an official CSDK claim.
