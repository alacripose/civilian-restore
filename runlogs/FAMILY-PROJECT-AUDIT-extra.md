# Family project audit

Generated 2026-11-29T01:22:31+00:00 from 6 project roots.

The roster is discovered from project markers.

A source checkout, an AGENTS file, a package manifest or a README with a source tree marks a project.

| Project | Root | Revision | Code | Probes | Packages | Signing | AGENTS |
|---|---|---|---|---|---|---|---|
| `gpui-probe` | `F:/gpui-probe` | `none` | rs:1 | 0 | Cargo.toml | none | no |
| `planet-shploingus` | `F:/planet-shploingus` | `115fdf743b24 dirty` | rs:91, cpp:1, sh:1 | 0 | Cargo.toml | sha-256, sha256 | yes |
| `shploingus` | `F:/shploingus` | `1f47a7adc01b dirty` | rs:258, py:51, ps1:2 | 4 | Cargo.toml | sha-256, sha256 | yes |
| `shploingus-game` | `F:/shploingus-game` | `c5f78d6dfa69 dirty` | rs:84, py:16, mjs:5, sh:1 | 3 | Cargo.toml | blake3, sha-256, sha256 | yes |
| `Strata` | `F:/Strata` | `296b59d2f73c` | py:378, cpp:373, h:244, ts:50, sh:28, js:3 | 13 | CMakeLists.txt | sha-256, sha256 | yes |
| `structurizr-rs` | `F:/structurizr-rs` | `59a5c4a93bfc` | rs:107, sql:2, ts:2, c:1, go:1, js:1 | 0 | Cargo.toml | none | no |

Canonical markdown: `runlogs/FAMILY-PROJECT-AUDIT-extra.md`.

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
