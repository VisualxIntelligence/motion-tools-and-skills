# threejs-scene-fx — notes

**Source:** [MengTo/Skills](https://github.com/MengTo/Skills), MIT, © 2026 Meng To ([LICENSE](LICENSE)). Five skills from `agent-skills/3d/` copied 14 November 2026 @ `3cc9345`; five more added and the ocean synced on 7 December 2026 @ `ce62413`.

## What it is

Ten Three.js skills for atmospheric scenes and tech-explainer effects, extracted from Meng To's single-file scenes and games. Most are written guidance with a small module or shader; several have a runnable demo.

| Folder (skill name) | What it gives |
|---|---|
| `3d-ultra-realistic-water/` | **An open ocean** in `assets/ocean.mjs`: a deep-water Gerstner spectrum shaded per pixel from analytic derivatives, each wave faded at its own pixel footprint (no moiré at the horizon), Fresnel sky-cube and planar reflections, subsurface light through crests, HDR sun glitter, Jacobian lace foam, a Kelvin wake, hull foam, buoyancy queries and aerial perspective. `references/ocean.md` has the constants, render order and post. **New on 7 Dec:** `assets/creek-optics.mjs` and `references/creek.md` for shallow creek water |
| `3d-underwater-god-rays/` | **Volumetric light shafts under water** in `assets/underwater-light.mjs`: one drifting swell field marched along every view ray at half resolution, so the shafts converge on the sun, parallax with the camera and carry caustic streaks; a shimmering surface underside and dappled fish |
| `3d-sky-rays/` | Sun shafts in air shaped by roofs and foliage: a screen-space radial blur of an occlusion mask, with its limits |
| `3d-sky-background/` | A camera-correct sky (procedural atmosphere or panorama) with horizon haze, sunlight aligned to it and coherent environment lighting; golden hour and day-to-night |
| `3d-retina-resolution/` | Rendering at an explicit 200%: drawing buffer, renderer and post-processing sizes kept in sync, pointer coordinates, and measured fallbacks |
| `3d-construction-sequence/` | **New.** A model assembles itself: each piece (footing, column, slab, truss) gets a final transform, a travel vector and a start time; **the wireframe leads and the solid settles**, both from one normalised phase, with shadows that only appear when a piece has landed. Demo included |
| `control-camera-lenses/` | **New.** Photographic lenses: focal length from a sensor gate, a focus plane tracked to the subject's nearer eye, thin-lens depth of field that keeps foreground edges sharp, and millimetres animated separately from the camera move (24 → 35 → 40–58 mm). Demo and `references/check-lens.cjs` |
| `3d-survey-scan/` | **New.** A survey pulse that travels from a point in the world and traces each structure's real edges in cyan, then leaves the scene as it was. One radius uniform drives the solid, line and water passes. Demo included |
| `build-point-cloud-scan/` | **New.** Dots and a coarse wire cage (`assets/scan-cage.mjs`) sweeping over the actual mesh: a character swap bottom to top in about 1.2 s, or a district survey; also a staged construction reveal |
| `build-lens-raindrops/` | **New.** Rain on the lens that bends the live scene: a half-resolution drop field and a refraction pass (`assets/drop-field.frag`, `refract.frag`, WebGL 2), with wetness driven by weather and speed |

Both modules take the project's own `THREE` rather than importing a second copy (the ocean comes from an r169 scene), and neither reads a clock: the ocean takes `waves.update(dt)` and `ocean.update({ time, camera })`, and the god rays read a shared `uTime` uniform you set. So they render frame-exact when the film's clock drives them. The new effects don't keep a clock either: each is a function of a phase, radius or `dt` you pass in.

## When to use it

- **Seascapes, sunsets, underwater and outdoor 3D shots** in a Three.js film or a [`dioramas`](../../starters/dioramas/NOTES.md) page. They pair with [`tidewater-webgpu-fx`](../../starters/tidewater-webgpu-fx/NOTES.md) (an FFT ocean in raw WebGPU) when you need the three.js route instead.
- **`3d-retina-resolution`** for sharp 2× renders in any Three.js capture.
- **Landmark and architecture films** (the Exploded Assembly series, MAKEENA buildings): `3d-construction-sequence` is the wire-to-solid build in three.js; [`../../engineering/skills/build-sequence-film/`](../../engineering/skills/build-sequence-film/NOTES.md) does the same from a BIM model in build order.
- **Tech explainers:** survey scans, point clouds and lens choices give a scene a measured, instrument-like look.
- **For video, drive time from the frame:** pass `time = frame / fps`, a phase from the frame number and a fixed `dt`, not a `THREE.Clock`. `build-lens-raindrops`' wetness filter takes `dt`, so step it once per frame from frame 0.

## Installing

Each subfolder is a skill. Copy or symlink each one you want separately, for example `3d-ultra-realistic-water/` to `~/.claude/skills/3d-ultra-realistic-water/` (see [`../README.md`](../README.md#installing-a-skill)). Upstream: `npx skills add https://github.com/MengTo/Skills --skill 3d-ultra-realistic-water`.

## Changes from upstream

- **Copied:** the five `SKILL.md` files, the two modules (`assets/`), `references/ocean.md`, `REFERENCES.md` files and the two demo prompts (`demo/PROMPT.md`); the repo's `LICENSE` added.
- **Left out:** the two built demos (`demo/index.html`, 0.8 and 1.8 MB, with three.js inlined), their build scripts and UI sources (they rebuild from reference scenes that are not in Meng To's repo either), `preview.jpg` stills and `agents/openai.yaml`. The water and god-rays `SKILL.md` files linked to `demo/index.html`; those two links now point at upstream's demos, pinned to the commit (the only edit to the copied files).
- **Added 7 Dec:** five `SKILL.md` files with their modules, shaders and demos (`demo/index.html` loads a local `three.min.js`); the `agents/openai.yaml` files and the two demo MP4s (6 and 12 MB) left out, with their links pointed at Meng To's repo.
- **Not copied:** the other eleven 3D skills (materials, leaves, seasons, high-poly models, textures, virtual tour, orbit-inspect, a wood-lighting scorecard). They are good for interactive sites, less so for motion; see [`../../docs/reference-only.md`](../../docs/reference-only.md#13-sixth-survey-reviewed-not-copied).
- **Not run here.** Nothing in this folder was executed during the copy.
