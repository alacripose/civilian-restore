# Family project audit

Generated 2026-11-29T01:18:02+00:00 from 0 project roots.

The roster is discovered from project markers.

A source checkout, an AGENTS file, a package manifest or a README with a source tree marks a project.

| Project | Root | Revision | Code | Probes | Packages | Signing | AGENTS |
|---|---|---|---|---|---|---|---|

Canonical markdown: `runlogs/FAMILY-PROJECT-AUDIT-d.md`.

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
