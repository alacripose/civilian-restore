# ANALYSIS-0001: active vision and octahedral impostors

**Kind:** owner-named analysis work.

**Opened:** 2026-12-02.

**Owning project:** civilian-restore, the coordination and evidence home.

**Owner request:** an extended detail analysis of arXiv 2611.39952 alongside the Kvyverse world octahedral-tree-impostors, for rendering, carried through the dev kit.

No implementation is owned here.

No renderer, package or store is modified by this ticket.

## 1. Scope

Read both published sources at their pins.

Write one analysis that compares them for rendering.

Do not adopt a technique.

Do not measure a GPU.

Out of scope.

Implementation in any family renderer, asset production, package publication, performance claims about a family scene.

## 2. Sources and pins

| Source | Pin | What it supports |
|---|---|---|
| arXiv 2611.39952v1 | submitted 2026-11-29, metadata 2026-12-01, cs.CV | abstract, method, experiments, appendix tables |
| project page, shinjeongkim.com/avit | read 2026-12-02 | author list, affiliation, funding, code link |
| Kvyverse world record | world id 6b0041d2e78fe5de949e5722, created 2026-11-20, open source | title, author, asset inventory |
| tutorial_v3.txt | blake3:8b85918dd26f | technique, strip packing, parallax formula, measured IoU and shaded area |
| main.ts | blake3:371243845af0 | runtime, three.js r186 WebGPU and TSL |
| impostor_data.json | blake3:f01a155b6319 | grid 8, radius 3.721, centre, 64 packed bounds, silhouette radii |
| atlas asset hashes | albedo and normal-depth assets listed in the world asset record | bake outputs exist, not re-derived here |

## 3. Claims this ticket supports

| Id | Claim | Source row |
|---|---|---|
| C1 | The paper converts a pretrained ViT to foveated glimpses with a persistent canvas. | abstract, sections 3.1 to 3.4 |
| C2 | One glimpse costs 17.8 GFLOPs against 499 for the full frame. | section 3.1, appendix A.3 |
| C3 | The world draws a 6,265 triangle tree with 16 triangles. | tutorial, header and part 2 |
| C4 | Depth parallax raises silhouette IoU from 0.823 to 0.944. | tutorial, step 8 table |
| C5 | Both spend a fixed budget where detail matters, in different currencies. | analysis section 4 |
| C6 | The two are complementary instruments, not substitutes. | analysis section 5 |

Claims about the state of any family project are excluded.

Those require the sweep digest and a row id.

## 4. Acceptance

- A1: the analysis exists at `docs/probes/2026-12-02-active-vision-and-octahedral-impostors.md`.
- A2: every number names the table, section or measure it came from.
- A3: the prose gate runs on the file, and every hit is fixed or recorded.
- A4: kit task ids and file digests are recorded under `logs/records/`.
- A5: no local absolute path, credential or private source is copied in.

## 5. Blockers and refusals

- B1 `repo-absent`: an authenticated read of the campaign repository on GitHub answers 404. The ticket exists as a repository file, not as a GitHub issue.
- B2 `branch-absent`: the checkout has no commits and no remote. A branch and a pull request cannot exist from here.
- B3 `scene-unwitnessed`: the runner did not boot in the local browser. The live scene was not seen, so only published text and assets are read.

## 6. Status

`present-partial`: both sources are read at their pins and the analysis is written.

The GitHub ticket, branch and pull request gates are blocked by B1 and B2.
