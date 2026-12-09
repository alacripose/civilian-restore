# Family project audit

Generated 2026-11-29T01:17:42+00:00 from 15 project roots.

The roster is discovered from project markers.

A source checkout, an AGENTS file, a package manifest or a README with a source tree marks a project.

| Project | Root | Revision | Code | Probes | Packages | Signing | AGENTS |
|---|---|---|---|---|---|---|---|
| `agent_god_files` | `<home>/Documents/agent_god_files` | `none` | rs:42, go:28, sh:14, py:10, ps1:4 | 3 | none | blake3, sha256 | yes |
| `ala_civ_bots_prototype` | `<home>/Documents/ala_civ_bots_prototype` | `897dcda05aa6 dirty` | java:194, mjs:18, py:12, sh:8, js:1 | 7 | build.gradle | ed25519, sha-256, sha256 | yes |
| `ala_package_designer` | `<home>/Documents/ala_package_designer` | `ee136cd6a056 dirty` | rs:78, go:15, cpp:1 | 1 | Cargo.toml | sha-256, sha256 | yes |
| `db-mc-indev` | `<home>/Documents/db-mc-indev` | `17b3099b7e08 dirty` | h:108, py:96, c:26, lua:5, ts:2, js:1 | 4 | none | blake3, ed25519, sha-256, sha256 | yes |
| `deadlock-model-forge` | `<home>/Documents/deadlock-model-forge` | `3675b791c865 dirty` | py:260, js:9, mjs:1, ps1:1, rs:1, sh:1 | 53 | none, dist:111 | blake3, ed25519, sha-256, sha256 | yes |
| `dl-enclave` | `<home>/Documents/dl-enclave` | `462ad767d12c dirty` | mjs:48, py:4, rs:3 | 0 | none | ed25519, sha-256, sha256, gpg, cosign, signify | yes |
| `one-lane` | `<home>/Documents/one-lane` | `none` | none | 0 | none | none | no |
| `openlock` | `<home>/Documents/openlock` | `8c818aebfc8d dirty` | py:39, cs:29, js:29, ps1:8 | 3 | none, dist:7 | blake3, sha-256, sha256 | yes |
| `openlock_modern` | `<home>/Documents/openlock_modern` | `none` | py:65, sh:27, js:9, ps1:4 | 6 | none | blake3, ed25519, sha-256, sha256 | yes |
| `portal_shell` | `<home>/Documents/portal_shell` | `none` | go:71, py:2, sh:1 | 1 | go.mod | blake3, sha-256, sha256 | no |
| `secure-shell` | `<home>/Documents/secure-shell` | `6191703720de` | mjs:57, js:11, py:4, rs:1, sh:1 | 1 | none | ed25519, sha-256, sha256 | yes |
| `secure_shell_v2` | `<home>/Documents/secure_shell_v2` | `e401698344b4 dirty` | py:28 | 0 | none | blake3, ed25519, sha-256, sha256 | yes |
| `shploingus-clean` | `<home>/Documents/shploingus-clean` | `4681e1808eea` | rs:430, sh:12, py:4, cpp:1 | 3 | Cargo.toml | sha-256, sha256 | yes |
| `soul-lens` | `<home>/Documents/soul-lens` | `ca311a4fb0f5 dirty` | js:28, py:15, ps1:2 | 5 | none, dist:2 | sha-256, sha256 | yes |
| `testport1` | `<home>/Documents/testport1` | `d3151222e3c2 dirty` | rs:86, py:5 | 2 | Cargo.toml | sha-256, sha256 | yes |

Canonical markdown: `runlogs/FAMILY-PROJECT-AUDIT-home.md`.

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
