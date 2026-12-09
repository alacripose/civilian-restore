# Family project audit

Generated 2026-11-29T01:24:47+00:00 from 1 project roots.

The roster is discovered from project markers.

A source checkout, an AGENTS file, a package manifest or a README with a source tree marks a project.

| Project | Root | Revision | Code | Probes | Packages | Signing | AGENTS |
|---|---|---|---|---|---|---|---|
| `AWSO_BSPT-main` | `<home>/Downloads/AWSO_BSPT-main` | `none` | py:9, js:1, sh:1 | 0 | none | ed25519, sha-256, sha256, gpg | yes |

Canonical markdown: `runlogs/FAMILY-PROJECT-AUDIT-drives.md`.

## Owner inclusion rule

Every project owned or named by the owner is in the roster.

The only excluded projects are Git checkouts whose remote is another person's project.

## Convention coverage

AGENTS present: 1/1.

Harness boundary carried: 0/1.

Family audit block carried: 0/1.

Package manifest present: 0/1.

Signing token present: 1/1.

## Project details

### AWSO_BSPT-main

- Root: `<home>/Downloads/AWSO_BSPT-main`
- Revision: `pin-absent` on `branch-absent`, clean-or-unknown
- Code: py:9, js:1, sh:1
- Probes: 0 (examples: none)
- Packages: none
- Signing formats: ed25519, sha-256, sha256, gpg
- AGENTS: present, harness: absent, family block: absent

## Refusals

- A project without `AGENTS.md` cannot receive the family block.
- A project without a Git revision is `pin-absent`.
- A project with no package manifest is `package-absent`.
- A project with no signing token is `signing-absent`.
- A probe count is a file-name count, not a passing test.

## Limits

The scan reads project markers and small text files.

It does not build, test, sign, publish or execute a project.

A directory without a marker is outside this roster.

That is a discovery limit, not a claim that no project exists.
