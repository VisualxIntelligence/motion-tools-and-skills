# threejs-vfx-kit — notes

**Source:** [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills) @ `8cbda8b` (27 Nov 2026): two of its ten skills, `threejs-aaa-vfx-builder` and `threejs-aaa-graphics-builder`. MIT, © 2026 Majid Manzarpour ([LICENSE](LICENSE)). Copied 29 November 2026.

## What it is

Two Agent Skills written for browser games that are just as useful for **code-rendered Three.js films**: how to make effects and 3D scenes look authored rather than "glowing primitives", with a drop-in TypeScript kit.

| Skill | Gives |
|---|---|
| `threejs-aaa-vfx-builder/` | **Effects that read like studio work.** Six laws (shape and value before bloom; a five-beat timing grammar; no "spinning circles"; depth-softened contact; zero-allocation and NaN-safe shaders; coupling to camera and sound), a matrix of 12 distinct 3D effect shapes (rails, cones, cages, tendrils, chains, waves, swarms, domes, singularities…), and the kit below |
| `threejs-aaa-graphics-builder/` | **The pass that turns a basic scene premium**: forms first, then materials, then lighting, then effects. Authoring recipes, a shader cookbook (`onBeforeCompile` surfaces, skies, `HalfFloatType` bloom), render budgets and a 10-category visual scorecard with three calibration pictures |

**The kit** (`threejs-aaa-vfx-builder/assets/vfx-kit/`, strict TypeScript, about 1,800 lines):

| File | Has |
|---|---|
| `VfxTimeline.ts` | Eases, `pulseEnvelope` (attack, hold, decay over a window), a seeded RNG, and `collectCrossedCues` (fires sound cues when the playhead crosses them) |
| `ProceduralVfxTextures.ts` | One atlas baked at start-up: noise, curl flowmap, smoke puff, star glint. No image files |
| `VfxGeometry.ts` | Polar rings, arc ribbons, energy domes, beams and helices, shards, debris, **fractal lightning strips** and **ribbon trails** with pre-allocated buffers |
| `VfxShaders.ts` | Depth-fade (soft contact where effects touch surfaces), two-phase flowmap erosion, colour-ramp dissolves, SDF sigils, guarded powers |
| `ImpactPostPass.ts` | One full-screen pass: **radial shockwave, heat haze, chromatic split, flash, colour wash, lens bubble, black-hole lensing, and five 1–3-frame "impact frames"** (shattered dial, diagonal slash, eclipse corona, crystal fracture, RGB scan glitch) |

## Why it fits our films

- **The five-beat grammar is motion design:** anticipation → telegraph → a brief hold → the hit → aftermath. In a film it maps onto a beat drop: pull in for a bar, hold 50–110 ms of near-silence, hit on the downbeat with a 1–3-frame impact frame and a shockwave, then let embers and light decay over 0.4–1.2 s. Pair with [`../motionmaxxing/`](../motionmaxxing/NOTES.md)'s measured eases and [`../../tools/song-analysis/`](../../tools/song-analysis/NOTES.md)'s downbeats.
- **It is already frame-exact.** The kit never reads a clock or `Math.random()`: effects are pure functions of effect time with a seeded RNG, which is exactly what our determinism gates need. Drive it with `t = frame / fps`.
- **Good uses:** title slams and logo reveals (impact frame + shockwave), "breakthrough" moments in news explainers (lightning, a dome breaking), data reveals with energy beams, transitions (the diagonal-slash or glitch impact frame as a 2-frame cut), and the OVERLOAD-style collapse (crystal fracture, singularity).
- **The scorecard** is a useful self-check for any 3D film shot: score art direction, hero, world, materials, lighting and VFX/motion 0–3 from a still before calling it finished.

## Using it in a film (adapting the game wording)

- **"Gameplay" means the subject.** "Never hide hitboxes or the next player decision" becomes "never cover the headline, the face or the number".
- **"Hitstop" means the hold before the hit.** Do it in the timeline, not by pausing a game loop.
- **Bloom settings carry over unchanged:** a `HalfFloatType` composer, `UnrealBloomPass` threshold ≥ 1.05, radius 0.22–0.34, strength 0.25–0.45, so only the hot cores bloom. Check every effect with bloom off first.
- **Put `uTime` on the film clock:** set `ImpactPostPass`'s `uTime` and every shader time uniform from the frame, and reset the pass with `resetImpactPostUniforms` at scene starts so nothing is left distorted.
- **Sibling skills are not copied.** The SKILL.md files mention `threejs-game-director`, `threejs-gameplay-systems`, `threejs-qa-release` and the image, 3D and audio generators. For a film, read those mentions as: our render QA (`headless-render`, `opus-visual-motion-engine`'s `qa.mjs`), [`../../tools/sound-sheet/`](../../tools/sound-sheet/NOTES.md) for SFX on the cues, and [`../../tools/mesh-pipeline/`](../../tools/mesh-pipeline/NOTES.md) for Tripo models. For an actual browser game, install the whole pack from upstream.

## Installing

Each subfolder is a skill; copy or symlink each to `~/.claude/skills/` (see [`../README.md`](../README.md#installing-a-skill)). Copy `assets/vfx-kit/` into a project's `src/vfx/` and import from `./vfx`. Upstream (all ten skills): `npx skills add majidmanzarpour/threejs-game-skills --skill '*' -a claude-code -g -y`.

## Tested here (29 Nov 2026)

- **The kit type-checks under `strict`** with three 0.184.0 + @types/three 0.184.1 (upstream's target) and with three 0.187.0 + @types/three 0.187.0 (the newest version our starters use), TypeScript 7.0.2, no errors.
- **Not rendered here.** The sandbox does not run downloaded code in a browser. Before using it in a film, build one impact (anticipation → hold → shockwave + impact frame → embers) on the workstation and render it twice to check the frames match.

## Changes from upstream

- **Copied:** the two skill folders unchanged (SKILL.md, references, the kit and the three scorecard pictures, which are the author's own game screenshots) and the licence.
- **Left out:** the other eight skills (game director, gameplay systems, UI, debug, QA and release, 3D, image and audio generators), the Vite game scaffold, the Codex `agents/openai.yaml` files, the install scripts and tests.
