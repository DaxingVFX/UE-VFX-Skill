# Unreal VFX technical changelog

> This English version is a direct translation of the Chinese original. It has not been verified.

## v4.1.1 · 2026-12-15

- Fixed a stale readback for the same target incorrectly blocking the current stage. The primary and delivery stages now check the batch ID before handling errors. A missing or mismatched ID rejects the readback and leaves the current state unchanged. Errors in the current batch still block further operations.
- Added the scope of previous UE 5.9.0 (CL 61469031) tests and migration notes for Niagara tool parameters. The original script change passed offline tests. The shot was not rendered again in the engine.
- Workflow records check the script fingerprint. Use the original version for existing tasks and switch to v4.1.1 for new tasks.

## File changes from v2.0.0 to v4.0.1

| Version | Compared with | Added | Modified | Removed | Files in package |
| --- | --- | ---: | ---: | ---: | ---: |
| v2.0.0 | No separate archive | — | — | — | — |
| v2.0.1 | Baseline | — | — | — | 22 |
| v2.0.2 | v2.0.1 | 1 | 1 | 0 | 23 |
| v2.1.3 | v2.0.2 | 1 | 5 | 0 | 24 |
| v2.1.4 | v2.1.3 | 4 | 16 | 0 | 28 |
| v2.1.5 | v2.1.4 | 1 | 12 | 0 | 29 |
| v3.0.0 | v2.1.5 | 21 | 5 | 0 | 50 |
| v3.0.1 | v3.0.0 | 0 | 14 | 0 | 50 |
| v3.0.2 | v3.0.1 | 0 | 10 | 0 | 50 |
| v4.0.0 | v3.0.2 | 8 | 12 | 0 | 58 |
| v4.0.1 | v4.0.0 | 0 | 6 | 0 | 58 |

Files were matched by their relative paths inside the original packages. Modifications were counted by content. No separate v2.0.0 release was found, so v2.0.1 is the verifiable baseline. Comparisons report net changes between archives.

## v2.0.1 · Production workflow baseline

- **Task selection.** Distinguished read-only analysis, standard production, reference matching and original creation. Divided Niagara Systems by independent timing, motion space and control needs. Arranged transitions between systems in Sequencer.
- **Layered production.** Built the onset, motion, peak and exit of the main shape first. Read back key inputs and bindings before adding internal motion, deformation and supporting layers.
- **Materials and simulation.** Reused Guiyue or existing project material instances. Shared silhouette, surface motion and local deformation across meshes, UVs, textures and WPO. Initialized fixed variations in Particle Spawn and placed time-varying properties in Particle Update.
- **Scene and rollback.** Used Spawnables by default for VFX and Cine Cameras in new shots. Kept scenery, lights, post-process volumes and Exponential Height Fog in the level. Retained version copies for structural changes and switched actual references for rollback.

## v2.0.2 · Same-frame comparison

- Added `references/reference-match.md` and connected matching and revisions in `SKILL.md` to comparisons using the same camera, framing and source time.
- Added checks for the center, width and height of the main shape, light and dark surfaces, gaps and both sides of turns. Located maximum expansion, peak brightness and contact separately.
- Separated fixed silhouette masks from continuously moving patterns. Checked for broken card edges, seams, angular breaks and unintended exposure of the background.

## v2.1.3 · Primary layer and batch production

- Added `README.md` and updated the default prompt in `agents/openai.yaml`. New work, reference matching and continued revisions share the same sequence of environment checks, motion analysis, division of work, primary layer, supporting layers and delivery.
- Before batch production, read back the main subject's bindings, motion inputs and visibility range. For a continuous surface, check actual coverage between its edges. Each supporting layer needs a purpose, driver and exit time.
- Before applying textures in batches, check the first item on the target renderer. For a black first frame, inspect camera spawning, transform, camera cuts and preroll. Count assets, sequence bindings and items visible on the same frame separately.

## v2.1.4 · Workflow checks and curve readback

- Made explicit invocation of `$unreal-vfx` in the first message, a requirement to follow the workflow and technical specifications strictly, and confirmation of the loaded version and path prerequisites for production.
- Added `scripts/workflow_gate.py` and `references/workflow-gate.md`. The tool records stages, targets, batch permissions and acceptance evidence locally. Supporting layers require primary-layer acceptance. A single existing value or curve with no structural change can use `local`. Structural changes require the full workflow.
- Added `references/motion-curves.md`. Distinguished overall Sequencer movement from per-particle scaling in Niagara. Check time sources, components, interpolation and tangents, and read back values at two or more unkeyed points between adjacent keys.
- Separated queries from creation. After a write error, read back actual differences first. Added `references/revision-review.md` to examine mandatory language, exceptions and failure criteria.

## v2.1.5 · Batch evidence and full-shot decoding

- Record the source of the first instruction. Generate a separate ID for each write batch. Link readbacks to the batch ID and check whether actual changes exceed the planned scope.
- For local revisions, locate channels by binding, track, section, input and component. Compare keys, interpolation, tangents, intermediate values and visuals before editing and after saving and reopening.
- Added `scripts/inspect_shot.py`. It calls `ffprobe` to read the video stream, dimensions, frame rate, time base and frame timestamps. SHA-256 identifies the deliverable. Stop full-shot acceptance if decoding fails or specifications differ.
- Added checks for motion handoffs, loss of broad bright surfaces and regional exits. Record local changes, full-shot playback and fulfillment of the brief separately.

## v3.0.0 · Element and motion guides

- Added eight `references/element-*.md` and thirteen `references/fx-*.md` guides. Select guides separately for a subject's visible form and actual motion. For compound effects, record the affected objects and handoff times.
- Added `catalog` and `route` to `workflow_gate.py`. The former lists guides. The latter calculates required reading from the starting draft and grants no write permission.
- Use `specialties` in the starting record to document selection criteria. At the primary and delivery stages, check `control`, `at`, `result` and `view` under matching keys for the artist control, observation time, result and visual evidence respectively.

## v3.0.1 · Frame numbers, component bindings and loops

- Register original sequence frame numbers under `frames` for each specialty in full-shot acceptance. Check range, order and duplicates. Link observations to the actual decoded video.
- Record parent and child bindings, `auto_activate`, activation source and lifecycle per system and placement in `shot_bindings`. Check spawn templates, level instances and objects being evaluated separately.
- Added `loop_test` for cycle boundaries, starting partway through, stopping emission and retriggering. Asynchronous operations remain within the original batch. Read back before requesting a repair for any additional adjustment.
- Added troubleshooting for module input trees, static switches, per-axis scaling, later writes overriding earlier ones and renderer bindings. Check persistent underlying shapes separately from local changes at specific times.

## v3.0.2 · Local revisions and shape assessment

- Begin revisions at the earliest interval where the original timeline diverges. Compare before, during and after the change to distinguish timing offsets, speed, underlying shape and opacity.
- Refined checks on bright flame cores and translucent sheets of flame, fragment heights and lifetimes, radial values and regional exits in area patterns, and bright cores and translucent bands in trails. At intersections, follow the head, continuous section and remaining tip of each branch.
- Verify cessation, dissipation and renewed output on the same component when retriggering. For structural revisions, record retained assets, isolated copies and actual changed inputs separately. This release made no script changes.

## v4.0.0 · Workflow selection and documentation structure

- Added `references/core/rhythm.md`, `layers.md` and `workflow.md`. Organized the main entry point around timing, layering and workflow, retaining element and motion guides.
- Separated read-only analysis, creation, revision and game adaptation. A single nonstructural change uses `local`. Multiple or structural changes use `revise`. Added `build.md`, `accept.md` and `adapt.md` under `references/workflow/` for production, acceptance and asset adaptation.
- `approach` distinguishes `reference`, `sketch`, `named`, `creative`, `standard` and `mixed`. Added `references/art/sketch.md` to preserve shapes and relationships visible in a drawing while allowing unspecified space, timing and transitions to be designed. Merge required reading by subject for mixed sources.
- Added `references/tech/noise.md`. Separated main texture panning, local UV distortion, stable masks and vertex displacement. Check noise contrast, offset gain, panning speed and phase independently.
- The workflow tool generates stage guidance from task sources. Curve revisions retain at least two common unkeyed sample times before and after editing. Reopened readbacks use separate evidence files.

## v4.0.1 · First-item visibility and camera bindings

- Added a troubleshooting order for an invisible first item in `references/workflow/build.md`. Check world, time, camera and activation first, followed by particle spawning, lifetime, position and renderer slots. Then inspect the material instance and pixel output.
- Check translucent colored surfaces, additive bright spots and cutout silhouettes separately. Distinguish Opacity Mask and its clip threshold in Masked mode from Opacity and particle alpha in Translucent mode. After correction, recheck initial visibility, the main form and exit under identical conditions.
- Added handling for camera-component queries that return no results by type in `references/shot-review.md`. Verify the existing Cine Camera template, actual component properties and camera cut binding first.
- Added independent review, five-person voting and a three-round limit in `references/revision-review.md`. If disagreement remains after round three, sample equal numbers under the same conditions with and without the change. User requirements and measured evidence take precedence over voting.
