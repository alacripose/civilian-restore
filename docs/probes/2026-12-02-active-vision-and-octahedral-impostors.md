# Active vision and octahedral impostors: one budget, two instruments

**Date:** 2026-12-02.

**Owning project:** civilian-restore.

**Ticket:** ANALYSIS-0001, `tickets/ANALYSIS-0001-active-vision-and-octahedral-impostors.md`.

**Status:** `present-partial`.

Both sources were read at their pins.

No device or scene measurement was made.

Two published systems answer the same pressure from opposite ends.

One is a perception architecture for edge devices.

The other is a foliage rendering technique for a browser.

Both replace a dense evaluation with a sparse sample and a memory.

Read together, they show where the analogy holds and where it fails.

They also show what a renderer can take from each.

## 1. What was read, and what was not measured

The paper numbers are the authors own.

The tutorial numbers are the author own CPU and Blender measurements.

The comparison uses published claims only.

It reports no frame time of its own.

The live scene did not boot here.

The account probe returned 401 and the runner request was aborted.

The rendered result is therefore unwitnessed.

The reading rests on published text, the world source and the atlas data.

| Source | Pin |
|---|---|
| arXiv 2611.39952v1 | submitted 2026-11-29, metadata 2026-12-01 |
| project page | shinjeongkim.com/avit, read 2026-12-02 |
| world record | id 6b0041d2e78fe5de949e5722, open source, created 2026-11-20 |
| tutorial text | blake3:8b85918dd26f |
| world source | main.ts, blake3:371243845af0 |
| atlas metadata | impostor_data.json, blake3:f01a155b6319 |

## 2. System A: the active vision transformer

arXiv 2611.39952 comes from Imperial College London and Manchester.

The authors convert a pretrained ViT into a foveated encoder.

The method is teacher distillation with a small memory.

A forward pass has three stages.

Foveate the frame to about 97 tokens.

Encode those tokens with the fine-tuned backbone.

Read the canvas, run two self-attention layers, write back, and rescale.

The canvas is the memory.

It is a grid of H/16 by W/16 cells.

Each cell holds the teacher feature for one 16 by 16 patch.

Cells are RMS normalised after writes.

That keeps them bounded across video frames.

Positions use SR-RoPE, taken from CanViT.

Positions are relative to the scene centre, normalised from minus one to one.

Encoder tokens and canvas cells can then exchange geometry at different sizes.

The target is the teacher output on the whole frame.

The loss is mean squared error after every glimpse.

Features are standardised per position and channel.

The RMSE runs over 768 channels for ViT-B.

Predicting the mean feature everywhere scores about 1.

### Cost

On a 720 px frame one glimpse averages 97 tokens, between 43 and 121.

DINOv3 processes 2,025 patches.

Attention is 2 percent of encoder FLOPs against 30 percent.

One glimpse costs 17.8 GFLOPs.

The full frame costs 499 GFLOPs.

The encoder is 28 times cheaper.

With the canvas update the saving is about 21 times.

Four tiled fixations cost 43.1 GFLOPs in the encoder.

With the memory update they cost 54.1 GFLOPs.

That is 9.2 times cheaper than the full frame.

### Training

Fine-tuning runs 100,000 steps at batch 32 on one GH200.

The authors estimate about 22 hours.

CanViT-B trains 166 hours on an H100 with one billion glimpses.

That is 7.5 times the time and 45 times the glimpses.

### Retention

| Task | 1 glimpse | 4 | 16 | Whole frame |
|---|---|---|---|---|
| DAVIS J and F | 52.4 | 57.8 | 63.4 | 66.8 |
| ADE20K mIoU | 42.9 | 44.8 | 46.0 | 48.6 |
| NYUv2 RMSE, lower is better | 0.437 | 0.430 | 0.429 | 0.400 |
| SPair PCK | 41.0 | 45.3 | 49.1 | 54.1 |
| NAVI recall | 47.8 | 50.5 | 53.5 | 57.0 |

The released CanViT-B reaches 49.2, 55.0 and 58.3 on DAVIS at the same glimpse counts.

The fine-tuned model leads it at every count.

### Ablations that matter for rendering

- No canvas rescaling: mean 27.4 against 44.2.
- No self-attention layers: 36.7 against 44.2.
- A rescaled canvas is not optional. The memory needs its normalisation.
- Memory helps slow scenes and lags fast objects. The authors report both.

### Deployment

VGGT-Omega runs at 37 fps on an iPhone 13.

The original encoder runs at 3 fps.

DINOv3-B is 7 to 10 times faster across a phone, a 16-core desktop CPU and a Jetson Nano.

The paper reports up to 92 fps on the phone.
## 3. System B: octahedral tree impostors

The world is a three.js r186 WebGPU demo written in TSL.

The bake runs in Blender 5.2 LTS.

The test tree has 6,265 triangles.

The runtime draws it with 16 triangles.

The pipeline has six steps.

1.

Bake 64 orthographic views over the upper hemisphere into an 8 by 8 atlas.

2.

Store normals and depth in a second atlas with the same layout.

3.

Store the silhouette of each view as 8 rows with a left and right edge.

4.

Encode the camera direction with a hemi-octahedral map onto the grid.

5.

Move the strip corners to the stored edges and sample inside the cut.

6.

Blend the three cells around the sample and correct parallax with depth.

### The view encoding

The direction is (d.x, minus d.z, max(d.y, 0)).

The map divides the first two components by the sum of the absolute components.

The grid coordinate is the sum and the difference, scaled by 0.5 and then by 7.

Views from below the horizon reuse the horizon cells.

### The strip data

Each view carries two 32-bit words.

Row r occupies bits 4r to 4r plus 3.

Left edges cover the left half in 16 steps of 1/32.

Right edges cover the right half the same way.

The pair 15 and 0 marks an empty row.

The whole silhouette costs 8 bytes per view.

The card is one mesh with 8 strips of 4 vertices.

Each strip has its own vertices.

Top and bottom of neighbouring rows must move independently.

### The parallax correction

The bake camera sits 2R from the centre with an orthographic range of 2R.

Depth is stored as (Z minus R) divided by 2R.

A texel therefore sits h above the frame plane, where h is 2R times (0.5 minus depth).

The lookup shifts by the ray offset times (0.5 minus depth).

The offset is the ray components divided by the forward component.

That costs one extra read per view.

The shader reads 9 textures instead of 6.

### Measured results

| Overlap of impostor and mesh outlines, IoU | Mean |
|---|---|
| Steps 1 to 7, no depth | 0.823 |
| Depth step, one direction for the card | 0.836 |
| Depth step, ray from each point to the camera | 0.944 |
| Same with a second step | 0.954 |

Five views were tested, from 8 to 68 degrees above the horizon.

The camera was perspective at 16.3 m from the centre.

| Shaded area, share of the full card | Mean |
|---|---|
| Opaque pixels | 22.7 percent |
| 8 strips, one view, no margin | 33.8 percent |
| Demo, nearest view, with margin | 40 to 55 percent |
| Demo, three blended views | 42 to 72 percent |
| Full card | 100 percent |

The tutorial gives no frame times.

One impostor is too cheap to time in a browser.

The numbers above are the share of fragment work that remains.

### Limits the author states

- Only left and right edges are stored.
- A single depth step picks the wrong surface at sharp edges.
- The error shows as stretched leaf patches inside the crown.
- The card writes flat depth.
- Close up, the strip bounds can clip the outline.
- The shader is per object, not instanced.

## 4. The same trade from two ends

| Question | aViT | Impostor |
|---|---|---|
| Dense baseline | 2,025 patches | 6,265 triangles |
| Sparse sample | 97 tokens a glimpse | 16 triangles |
| Where detail goes | fixation and periphery | silhouette rows |
| What is stored | canvas of teacher features | 64 views, normals, depth |
| How view is indexed | continuous fixation | 8 by 8 hemi-octahedral grid |
| Error corrected by | more glimpses, memory | blending, depth shift |
| Cost bounded by | token budget | strips and card area |
| Measured currency | FLOPs and tokens | triangles and fragments |
| Failure mode | memory lag | slide between views |

The shared shape is amortisation.

Both replace a dense per-frame evaluation with a small sample.

Both keep a representation that outlives the sample.

The difference is what indexes the sample.

The aViT indexes by fixation, a point in image space.

The impostor indexes by view direction, a point on the view sphere.

Fixation is the dual of view direction.

One chooses where to look inside the frame.

The other chooses from which side the object is seen.

That duality is the useful part.

A renderer already reasons in view space.

A perception stack already reasons in fixation space.

The two can share one policy without sharing one data structure.
## 5. Where the analogy breaks

1.

Features against appearance.

The canvas holds 768-channel features.

The atlas holds colour.

It also stores normal and depth.

2.

Accumulation.

The canvas accumulates across glimpses and frames.

The atlas is frozen at bake time.

Only blend weights change at runtime.

3.

Training cost.

The aViT needs a teacher and 22 GPU-hours.

The impostor needs a Blender bake.

4.

Coverage.

The aViT can fixate anywhere.

The atlas covers the upper hemisphere only.

5.

Error metric.

Silhouette IoU and feature RMSE are not comparable.

A high IoU says the outline matches.

It says nothing about the features inside.

6.

Cost model.

Tokens and FLOPs do not convert to triangles and fragments.

The first break matters most.

An impostor is an appearance approximation.

An aViT is a feature approximation.

Neither can stand in for the other.

## 6. What a renderer can take

### 6.1 Fixation as an LOD selector

The paper drives fixations with a YOLO11 tracker.

A renderer can drive LOD rings with the same boxes.

The object policy answers the latency question with one fixation or several.

This is a design proposal.

No implementation was attempted in this pass.

### 6.2 Memory as LOD hysteresis

The canvas carries detail across frames and degrades when motion is fast.

Renderers need the same stability from frame to frame.

The paper supplies a measured failure mode, and a mechanism.

Carried memory lags fast objects.

A renderer can read that as a warning about stale rings.

### 6.3 The plane assumption

The impostor corrects a flat-plane assumption with baked depth.

The canvas avoids the assumption by storing one feature per cell.

A per-view feature atlas is the natural join of the two.

It would bake features per view and use depth to correct the lookup.

Neither source tests that design.

It is plausible from both, and unproven.

### 6.4 Strips as a fragment instrument

Alpha-tested foliage wastes fragments.

Strips and the silhouette circle cut the shaded area to 42 to 72 percent with blending.

That gain does not depend on a learned model.

It is the cheapest transferable result in either source.

### 6.5 What not to borrow

- Do not use an aViT as an appearance model.
- Do not quote silhouette IoU as a feature score.
- Do not assume a 64-view atlas survives a close camera.
- Do not compare the 28 times FLOPs saving with the 390 times triangle saving.

## 7. Failure vocabulary, side by side

| Visible symptom | Impostor cause | aViT analogue |
|---|---|---|
| Slide between views | Point lies off the frame plane | Canvas drift without rescale |
| Stretched leaves | One depth step at a sharp edge | Memory lag on fast motion |
| Popping | Blend weights change fast | Read before enough glimpses |
| Clipped outline | Flat strip bounds up close | Fixation outside trained scale |
| Blur | Mip chosen from shifted uv | Many writes without normalisation |

The table is a reading aid.

The columns are analogies, not a shared cause.

## 8. Gates before a renderer adopts either

Four gates, each from the sources own method.

1.

Silhouette IoU at 8 to 68 degrees.

Target at least 0.90 with parallax.

2.

Shaded-area share.

Target at most 0.75 with blending.

3.

Strip containment over 12 test views.

The article reports no escape.

4.

A crown-with-trunk scene for depth-edge artifacts.

Gates 1 to 3 run on the CPU against rendered references.

No GPU is needed.

That is how the tutorial measured IoU.

## 9. Open questions

- Does a foveated encoder help choose LOD, or only describe the frame afterwards?
- Can a per-view feature atlas replace the canvas for static scenes?
- What is the token cost of an impostor-sized region in a real scene?
- Does depth dilation survive alpha edges in feature space?
- Does a 16-token strip budget beat a 97-token fovea on foliage at equal error?

## 10. Provenance and limits

| Kit task | Act | Digest |
|---|---|---|
| 3758 | tools.list, 55 desktop roots bound | call blake3:d027d9245faf |
| 3760 | git status, no commits yet | result blake3:988648f67240 |
| 3761 | git remote, none configured | result blake3:e2f9242b902a |
| 3763 | prose checker source read | digest blake3:5518abe8155e |
| 3764 | ticket written | blake3:277f0b12df93 |
| 3765 | collision row written | blake3:94502d5d9056 |
| 3766 | analysis part 1 | blake3:d33ac28b7340 |
| 3767 | analysis part 2 | blake3:1775d9e12ae4 |

Limits: no live scene, no GPU run, no family renderer touched.

The live demo failed to boot.

The GitHub ticket is blocked by an absent repository.
