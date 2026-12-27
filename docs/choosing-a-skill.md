# Choosing a skill

The repo collects many skills that do similar jobs on purpose: each was kept for a strength the others lack. **Installing them all at once is the mistake.** Claude Code picks a skill by its description, and about a dozen descriptions here say "launch film", "promo" or "explainer". With several of them in `~/.claude/skills/`, which one runs is unpredictable. This page names one default per job, says when to use the others instead, and suggests a starter set to keep installed.

Checked 1 December 2026, updated 25 December: no two skills share a name, here or with the skills already on the account. The overlaps below are in what the skills do.

## One default per job

**Engine note.** Remotion needs a paid company licence for organisations of 4+ people. For Al Jazeera or MAKEENA work, prefer the HTML, HyperFrames and Blender routes unless a licence is in place. The defaults below are chosen with that in mind.

| Job | Default | Use instead when… | Engine |
|---|---|---|---|
| **Launch, update or feature film for software** | [`cinetic`](../skills/cinetic/NOTES.md) (`--engine hyperframes`) | one continuous morphing UI with a cursor → [`product-launch-motion`](../skills/product-launch-motion/NOTES.md); you want 101 themes and a variety audit so no two films match → [`saas-motion-video`](../skills/saas-motion-video/NOTES.md); you want shot-by-shot recipe cards → [`video-shotcraft`](../skills/video-shotcraft/NOTES.md) (Remotion); code plus AI footage → the [`marketing-videos`](../starters/marketing-videos/NOTES.md) starter (Remotion) | HyperFrames or Remotion |
| **The app shown working inside a film** | [`html-demo`](../skills/html-demo/NOTES.md) | — | HTML |
| **Kinetic-type reel or showreel** | [`kinetic-reel`](../skills/kinetic-reel/NOTES.md) | one ready-made type effect → [`kinetic-type-vault`](../skills/kinetic-type-vault/NOTES.md); beat-locked in HyperFrames → [`hyperframes-motion-reel`](../skills/hyperframes-motion-reel/NOTES.md) | HTML/three.js |
| **One-minute explainer to a voice-over** | [`html-explainer-video`](../skills/html-explainer-video/NOTES.md) | starting from a ready-made style template (globe, map, data race…), or needing 16:9 and 9:16 with an automatic layout check → [`explainer-video`](../skills/explainer-video/NOTES.md); a news stretch in paper collage → [`vox-director`](../skills/vox-director/NOTES.md); pure canvas, pixel or retro → [`every-frame-is-code`](../skills/every-frame-is-code/NOTES.md) | HTML |
| **Documentary, retrospective or history film with sourced facts** | [`cinematic-video`](../skills/cinematic-video/NOTES.md) | — | Remotion (licence) |
| **1–3 minute film with a story** | any of the above, plus the method in [`every-frame-is-code/14-long-form.md`](../skills/every-frame-is-code/14-long-form.md) (thesis, through-line, callbacks) | — | — |
| **Animated diagrams** (architecture, sequence, flow, code) | [`animated-diagrams`](../skills/animated-diagrams/NOTES.md) | a quick editorial diagram, chart or timeline from a JSON spec, brand-matched, or converting Mermaid/DOT/draw.io → [`seecode`](../skills/seecode/NOTES.md); a technical idea as a machine → [`anatomy`](../skills/anatomy/NOTES.md); a single line figure → [`hairline`](../skills/hairline/NOTES.md) | HyperFrames/GSAP |
| **Graphics over a presenter** | [`talking-head-b-roll`](../skills/talking-head-b-roll/NOTES.md) | a whole talking-head edit → the [`herk-edit-kit`](../starters/herk-edit-kit/NOTES.md) starter | HTML |
| **AI presenter, UGC-style ad or AIGC short with recurring characters** | [`treg-skills/ai-ugc-video`](../skills/treg-skills/NOTES.md) (six approval-gated stages, Seedance or Avatar IV) | many quick hook variants from trending videos → [`treg-skills/make-ugc`](../skills/treg-skills/NOTES.md); avoid both skills' "Less Restriction" Seedance routes for client work | treg (paid per call) |
| **Lower thirds and broadcast overlays** | [`lower-thirds`](../skills/lower-thirds/NOTES.md) | simple burned-in straps on a social cut → [`ffmpeg-skill`](../skills/ffmpeg-skill/NOTES.md) | Canvas → alpha video |
| **Music video** | [`motion-graphics-music-video`](../skills/motion-graphics-music-video/NOTES.md) (characters, Fal.ai) | watercolour and ink → [`painted-animation`](../skills/painted-animation/NOTES.md); a film style from a library of 51 → [`lemo-opuscar`](../skills/lemo-opuscar/NOTES.md); cutting a song into scenes → [`tools/vocal-scene-cuts`](../tools/vocal-scene-cuts/NOTES.md) | p5 / HTML |
| **Simulation-style film** (agents, particles, machines) | [`claude-motion`](../skills/claude-motion/NOTES.md) | a real machine you can take apart, as a live page and a film → [`teardown`](../skills/teardown/NOTES.md) (built on claude-motion); a factory or production line with honest throughput numbers → [`engineering/factory`](../engineering/skills/factory/NOTES.md) | HTML / three.js |
| **3D short with a story, in Three.js** | [`procedural-film`](../skills/procedural-film/NOTES.md) (direction, transitions, first-person camera) | the same in Blender → the [`escapement`](../starters/escapement/NOTES.md) starter | three.js |
| **A building or landmark assembling itself** | [`threejs-scene-fx/3d-construction-sequence`](../skills/threejs-scene-fx/3d-construction-sequence/SKILL.md) (wire leads, solid settles) | from a BIM model in build order → [`engineering/build-sequence-film`](../engineering/skills/build-sequence-film/NOTES.md); in Blender → `blender-agent-skills` | three.js |
| **Physical product film** | [`3d-product`](../skills/3d-product/NOTES.md) | a quick product still, turntable GIF or GLB prop from a sentence, with no Blender session → [`tools/bob`](../tools/bob/NOTES.md) (blockout to import into Blender for final frames) | Blender |
| **AI video with a camera move you wrote** | [`ai-camera-control`](../skills/ai-camera-control/NOTES.md) | — | three.js previs (in Remotion) or Blender → Higgsfield/Seedance |
| **Make a clean camera move feel filmed** | [`tools/camera-shake`](../tools/camera-shake/NOTES.md) (recorded shake) | a 2D page where a gentle drift is enough → `handheld()` in [`motion-designer`](../skills/motion-designer/NOTES.md); bright UI promos → none | Blender, three.js, HTML, Unreal |
| **People in a 3D scene** | [`tools/mpfb`](../tools/mpfb/NOTES.md) for crews and crowds | close-ups in Unreal → MetaHuman; a face moved by a video → [`tools/gnm`](../tools/gnm/NOTES.md) | Blender → FBX |
| **Move a shot between Blender and Unreal** | USD or FBX from `blender-export-pipelines` in [`blender-agent-skills`](../skills/blender-agent-skills/NOTES.md), then [`tools/usd-check`](../tools/usd-check/NOTES.md) on the USD | — | Python |
| **Finishing and delivery** (cuts, reframes, captions, loudness, platform checks) | [`ffmpeg-skill`](../skills/ffmpeg-skill/NOTES.md) | an editable Resolve/Premiere timeline → [`tools/auto-editor`](../tools/auto-editor/NOTES.md); an editable CapCut project → [`tools/capcut-cli`](../tools/capcut-cli/NOTES.md) | FFmpeg |
| **Long interview or panel → 9:16 social clips** | [`tools/openshorts`](../tools/openshorts/NOTES.md) (picks moments, reframes, captions; local LLM for newsroom footage) | you already know the cut → `ffmpeg-skill`; an editable CapCut project → `tools/capcut-cli` | Docker app |
| **Stills in bulk** (carousel slides, thumbnails, title cards) | [`tools/satori`](../tools/satori/NOTES.md) | anything that moves → the HTML/GSAP route and `tools/headless-render` | Node |
| **A still that moves in depth** | a photo → [`tools/photo-parallax`](../tools/photo-parallax/NOTES.md) (keeps the original pixels) | an illustration or painting → [`photo-parallax/generative-layers`](../tools/photo-parallax/generative-layers/NOTES.md) (redraws it as layers; never for news photos) | three.js / Python |
| **Camera move across a map** (country → city → street) | `interpolateZoom` in [`tools/motion-libraries`](../tools/motion-libraries/NOTES.md#d3-interpolate-colour-and-zoom-transitions-that-look-right) | a 3-D map with contours → MengTo's `interactive-topography` (reference only, §25) | any renderer |
| **One small effect inside a HyperFrames film** (hand-drawn arrow, line drawing, shape morph, burst, falling letters, generative pattern) | the matching library in [`docs/guides/hyperframes-libraries`](guides/hyperframes-libraries/NOTES.md), driven from `render(t)` | GSAP plugins (SplitText, DrawSVG, MorphSVG) when GSAP is already the timeline | HTML |
| **Work out how a reference video was made** (shot list, timing, which parts are filmed, AI, 3D or code) | [`tools/rea-video`](../tools/rea-video/NOTES.md) | — | Python CLI |
| **What is being posted about a topic right now** (picking the story and clips for a news explainer) | [`treg-skills/doomscroll`](../skills/treg-skills/NOTES.md) | outlier posts, transcripts and comments with a ScrapeCreators key → [`social-media-research`](../skills/social-media-research/NOTES.md); how a brand's content is made, channel by channel → [`treg-skills/rea-growth`](../skills/treg-skills/NOTES.md) | treg (paid per call) |
| **Cuts between scenes that keep the momentum** (a film that feels like separate slides) | [`hyperframes-seams`](../skills/hyperframes-seams/NOTES.md), all five folders, installed in the project only | one unbroken morph with no cuts → [`product-launch-motion`](../skills/product-launch-motion/NOTES.md); a 3D short → [`procedural-film`](../skills/procedural-film/NOTES.md)'s shot transitions | HyperFrames / GSAP |
| **The same code film for less money** (a one-off, or many variants) | [`nano-code2video`](../skills/nano-code2video/NOTES.md), in the project only and **without** another film skill beside it | you will keep editing the film, or want review tools and draft renders → the skill for that job above | three.js, Blender, GLSL, Python, C++ |
| **An illustrated look** (exploded product, miniature world, painted plate, cut paper, wood or felt) | [`every-frame-is-code`](../skills/every-frame-is-code/NOTES.md) guides 22–27, starting from the matching study | hand-painted cartoon characters → [`painted-animation`](../skills/painted-animation/NOTES.md); photoreal miniatures → the [`dioramas`](../starters/dioramas/NOTES.md) starter; an idea as an isometric machine → [`anatomy`](../skills/anatomy/NOTES.md) | Canvas / three.js |
| **Colour** | [`color-grade`](../skills/color-grade/NOTES.md) | — | `.cube` LUTs |

**Broad "make any video" skills.** [`motion-designer`](../skills/motion-designer/NOTES.md), [`motionmaxxing`](../skills/motionmaxxing/NOTES.md) and [`opus-visual-motion-engine`](../skills/opus-visual-motion-engine/NOTES.md) each claim launch films, promos, explainers and kinetic type at once. The account already has a generalist, `motion-director`, so don't install these beside it. Read their rules instead: motionmaxxing's measured eases and G0–G5 gates, motion-designer's determinism gate and Arabic voice-over, and opus-visual-motion-engine's `qa.mjs`. The same goes for [OpenMontage](../tools/openmontage/NOTES.md), a whole production system that brings about 141 skill folders of its own: open it as its own project, not inside one that has these skills installed.

## Blender: install one side of each pair

[`blender-agent-skills`](../skills/blender-agent-skills/NOTES.md) has tested Blender 5.2/5.3 scripts; [`blender-art-direction`](../skills/blender-art-direction/NOTES.md) says what a shot should look like. Five topics are covered by both:

| Topic | Install | Leave out |
|---|---|---|
| Lighting and look-dev | `blender-lighting-lookdev` | `lighting`, `lookdev` (and the account already has `cinematic-lighting`) |
| Rendering | `blender-rendering` | `rendering` |
| Materials | `blender-pbr-materials`, `blender-texturing` | `materials` |
| Physics and destruction | `blender-simulation` | `physics-sim` (read its frame-triggered destruction notes) |
| Environments | `blender-environment-kits` | `environment-artist`, `set-dressing` |

From blender-art-direction, install what has no twin: `blender-director` (with the reference-image-matching loop), `camera-cinematography`, `compositing`, `archviz`, and the one look, mood or world a project needs. Its generic folder names (`lighting`, `rendering`, `materials`) would also collide with any other skill of the same name in `~/.claude/skills/`. For a whole film made in Blender, start from the [`escapement`](../starters/escapement/NOTES.md) starter.

## Overlaps that are fine

These do similar work but are not triggered by a request's wording, or do different jobs:

- **Frame renderers:** [`tools/headless-render`](../tools/headless-render/NOTES.md), `tools/lemo-core`, claude-motion's `capture.mjs`, every-frame-is-code's `render.mjs` and [`starters/ambient-loops`](../starters/ambient-loops/NOTES.md)' loop renderer. Use the one that came with the film's skill.
- **Motion checks:** [`tools/motion-proof`](../tools/motion-proof/NOTES.md) for the movement (any page with `renderAt(t)`), opus-visual-motion-engine's `qa.mjs` for on-screen text, motion-designer's `check.mjs` for seek order, saas-motion-video's `loop_check.py` for the seam of a finished MP4.
- **Reference-film analysis:** [`tools/film-analysis`](../tools/film-analysis/NOTES.md), every-frame-is-code's `analyze.mjs`, marketing-videos' `motion-from-reference` and [`awwwards-motion-study`](../skills/awwwards-motion-study/NOTES.md) (for websites).
- **Captions and transcripts:** [`tools/whisperx`](../tools/whisperx/NOTES.md) for word timing (Arabic included), then ffmpeg-skill or the film's own caption layer to draw them.
- **Motion rules:** [`motion-design-principles`](../skills/motion-design-principles/NOTES.md) and the guides in [`docs/guides/`](README.md) are reference reading, not competing producers.

## A starter set for `~/.claude/skills/`

These twelve sit beside what the account already has (`motion-director`, the Remotion and GSAP plugins, the three.js skills, `cinematic-lighting`) without two of them answering the same request:

1. `cinetic`: launch and update films
2. `html-demo`: the app working inside a film
3. `html-explainer-video`: one-minute voice-over explainers
4. `cinematic-video`: sourced documentaries and retrospectives
5. `animated-diagrams`: diagrams that build, with Arabic RTL
6. `talking-head-b-roll`: graphics over a presenter
7. `lower-thirds`: broadcast overlays with alpha
8. `ai-camera-control`: AI shots with a written camera
9. `3d-product`: product films in Blender
10. `blender-agent-skills`: the bundle, with the five pairs above resolved in its favour
11. `blender-art-direction`: only `blender-director`, `camera-cinematography`, `compositing`
12. `ffmpeg-skill`: finishing and delivery for every film

Everything else stays in the repo and goes into a project's `.claude/skills/` when that project needs it. Starters such as `marketing-videos` already carry their skills that way.
