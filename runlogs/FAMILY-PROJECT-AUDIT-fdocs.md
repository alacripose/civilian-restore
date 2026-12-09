# Family project audit

Generated 2026-11-29T01:17:56+00:00 from 21 project roots.

The roster is discovered from project markers.

A source checkout, an AGENTS file, a package manifest or a README with a source tree marks a project.

| Project | Root | Revision | Code | Probes | Packages | Signing | AGENTS |
|---|---|---|---|---|---|---|---|
| `claude-skills` | `F:/Documents/_skills-audit/claude-skills` | `b9eb735afa82 dirty` | js:610, py:557, sh:44, mjs:14, c:8, glsl:8 | 0 | none | sha256 | yes |
| `stop-slop` | `F:/Documents/_skills-audit/stop-slop` | `8da1f030185b` | none | 0 | none | none | no |
| `ala-system` | `F:/Documents/ala-system` | `2e72b3405d0e dirty` | js:30, sh:1 | 0 | package.json | sha256 | yes |
| `alacripose-landing` | `F:/Documents/alacripose-landing` | `624ef231eb03` | py:14, mjs:5 | 3 | package.json | sha256 | no |
| `AWA3D` | `F:/Documents/AWA3D` | `c915fbe5869b dirty` | rs:42, py:22, js:9, mjs:4, ps1:2 | 1 | none | sha-256, sha256 | yes |
| `blender-src` | `F:/Documents/blender-src` | `1e241abe3021` | h:1836, cpp:1001, py:165, c:29, sh:12, glsl:2 | 0 | pyproject.toml, CMakeLists.txt | none | no |
| `brass-meridian` | `F:/Documents/brass-meridian` | `9c221e3dc544` | mjs:14, ts:11, py:2, rs:1 | 1 | package.json, dist:4 | ed25519, sha256, gpg | yes |
| `bspt` | `F:/Documents/bspt` | `none` | none | 0 | none | none | yes |
| `civilian-restore` | `F:/Documents/civilian-restore` | `none dirty` | py:14, cs:1 | 2 | none | blake3, ed25519, sha-256, sha256, gpg, cosign, signify | yes |
| `deadlock-classic` | `F:/Documents/deadlock-classic` | `c1e1a9229c59 dirty` | py:34, js:4, cs:1, sh:1 | 0 | none, dist:2 | ed25519, sha-256, sha256 | yes |
| `income-engine` | `F:/Documents/income-engine` | `none` | py:7, js:1, mjs:1 | 0 | none | sha256 | no |
| `laya-cua-agent` | `F:/Documents/laya-cua-agent` | `none` | py:31, sh:7 | 0 | pyproject.toml | sha256, gpg | no |
| `mako-ios6` | `F:/Documents/mako-ios6` | `68af4d0808a1` | h:1504, c:1116, cpp:130, sh:23, py:5, js:1 | 1 | none | blake3, ed25519, sha-256, sha256 | yes |
| `mc3-client13` | `F:/Documents/mc3-client13` | `4c01b774594b dirty` | py:7 | 0 | none | ed25519, sha256 | yes |
| `minidoc` | `F:/Documents/minidoc` | `none` | none | 0 | none | none | yes |
| `popit-blender` | `F:/Documents/popit-blender` | `5a84736d2123 dirty` | py:45, js:2, sh:1 | 26 | none, dist:2 | sha256 | yes |
| `popit-shell` | `F:/Documents/popit-shell` | `d02acf3466db` | py:41, js:19, mjs:2, ps1:2 | 22 | none | blake3, ed25519, sha-256, sha256 | no |
| `portal-shell` | `F:/Documents/portal-shell` | `5d16b1376ed1 dirty` | go:76, py:8, sh:1 | 1 | go.mod | blake3, sha-256, sha256 | yes |
| `stripe` | `F:/Documents/stripe` | `none` | js:1 | 0 | package.json | none | no |
| `unstoppable-ref` | `F:/Documents/unstoppable-ref` | `5879663827e1` | py:15 | 0 | none | sha256 | no |
| `wayfinder-hand` | `F:/Documents/wayfinder-hand` | `none` | java:12 | 0 | build.gradle | none | no |

Canonical markdown: `runlogs/FAMILY-PROJECT-AUDIT-fdocs.md`.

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
