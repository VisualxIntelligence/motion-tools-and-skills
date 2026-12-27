# motion-tools-and-skills

Tools, agent skills, prompts and starters for making motion graphics with AI agents (Claude Code).

- **Code-rendered motion:** Three.js + GSAP, HyperFrames, Remotion, Canvas, WebGL/WebGPU, p5.js.
- **Agent-driven apps:** Blender, Unreal Engine, ComfyUI, DaVinci Resolve.
- **The films it is for:** launch films, news explainers and music videos, with QA gates, sound, captions and licence notes.

Sibling repo: [agentic-tools-and-skills](https://github.com/VisualxIntelligence/agentic-tools-and-skills), for agent skills and tools beyond motion (research, scraping, documents, security, automation).

Everything copied here keeps its upstream licence. Every folder has a `NOTES.md` that says what it does, when to use it, what it needs and what was changed. Where each piece came from is in [`SOURCES.md`](SOURCES.md).

## Start here

1. **Read [`docs/techniques.md`](docs/techniques.md).** It distils the shared method behind all of these projects into working rules for our stack.
2. **Pick a skill** from the tables below, or from [`docs/choosing-a-skill.md`](docs/choosing-a-skill.md) (one default per job, and a starter set), and install it (see [Using a skill](#using-a-skill)).
3. **Check [`docs/reference-only.md`](docs/reference-only.md)** before reusing anything that isn't here: it lists useful material that could not be copied, and why.

## What's inside

| Folder | Holds |
|---|---|
| [`skills/`](skills/README.md) | 42 Claude Code skills that make films |
| [`design/`](design/README.md) | Brand, type, palette and design-system skills: where a film's look comes from |
| [`engineering/`](engineering/README.md) | Buildings as the subject: AEC films and models for MAKEENA |
| [`tools/`](tools/README.md) | Render, check, edit and finish: scripts, and notes for apps and MCP servers |
| [`starters/`](starters/README.md) | Engines and templates to build on |
| [`prompts/`](prompts/README.md) | Film-style prompts, briefs and curated video prompts |
| [`docs/`](docs/README.md) | Guides, grammars and research |

## [`skills/`](skills/README.md) — Claude Code skills

### Launch films and promos

| Skill | Makes |
|---|---|
| [`cinetic`](skills/cinetic/NOTES.md) | Launch, update and feature films from code (Remotion or HyperFrames): copy first, 466 devices, templates, licensed no-credit music, gates |
| [`product-launch-motion`](skills/product-launch-motion/NOTES.md) | UI launch films in one morphing shape, never cut: springs, blur swaps, a cursor driving everything, music first, sub-frame blur; our tested spring kit |
| [`saas-motion-video`](skills/saas-motion-video/NOTES.md) | Software promos with a gated playbook, 101 themes, 24 narrative transitions and a variety audit so no two films look alike |
| [`video-shotcraft`](skills/video-shotcraft/NOTES.md) | Promo films in Remotion from 124 shot recipe cards with tuned components; the cards also work as timing specs for GSAP and HyperFrames (Remotion Company Licence needed for organisational use) |
| [`motionmaxxing`](skills/motionmaxxing/NOTES.md) | Measured eases and ~150 rules from pro work, gates G0–G5; use G5 only on films without broadcast furniture |
| [`html-demo`](skills/html-demo/NOTES.md) | A live app window that plays a product working, drawn in HTML from one clock; a crisp replacement for screen recordings |
| [`kinetic-reel`](skills/kinetic-reel/NOTES.md) | Kinetic-typography reels and promos with three.js layers, a WebGL post pass and a synthesised beat-locked score |
| [`kinetic-type-vault`](skills/kinetic-type-vault/NOTES.md) | 39 ready-made kinetic-type effects (stamp, flip, rush, warp, roll, ransom note, word carousel…), each a skill with fixed steps, variables and a React template |
| [`dimensional-drawing`](skills/dimensional-drawing/NOTES.md) | Apple-style monochrome spec sheets of a UI component or product, and an 11 s film of the sheet drawing itself (camera pull-back, exploded layers); headless render |

### Explainers and news

| Skill | Makes |
|---|---|
| [`html-explainer-video`](skills/html-explainer-video/NOTES.md) | One-minute explainer films where the voice is the clock: every scene lands on its word, in any look and shape, rendered locally |
| [`explainer-video`](skills/explainer-video/NOTES.md) | **new.** Explainer films from 132 ready style templates (maps, globes, data, science, paper cut-out; many after well-known channels), 16:9 and 9:16 at once, with an automatic text-clipping and overlap check and procedural sound |
| [`animated-diagrams`](skills/animated-diagrams/NOTES.md) | Architecture, sequence, flowchart and code-walkthrough diagrams that animate, from text or an existing diagram; voice-over sync; Arabic RTL with mirrored flow |
| [`anatomy`](skills/anatomy/NOTES.md) | Isometric explainer figures: a technical idea drawn as a real, detailed machine with live parts, WebGL light and a readout; records to video |
| [`teardown`](skills/teardown/NOTES.md) | **new.** A real machine as a 3D simulator you can take apart (live panels from the same model, cutaways, an auto tour), and a 60 fps film of it with a synced score |
| [`seecode`](skills/seecode/NOTES.md) | **new.** Diagrams in 45 types from a short JSON spec, animated and explorable, brand-matched from a URL; imports Mermaid and friends; exports SVG, PNG, GIF and MP4 |
| [`hairline`](skills/hairline/NOTES.md) | Isometric line figures that answer the pointer: one object, one gesture, one idea, in a single stroke; also turns an SVG logo into a live figure |
| [`talking-head-b-roll`](skills/talking-head-b-roll/NOTES.md) | Presenter graphics timed to the spoken words |
| [`video-production-skills`](skills/video-production-skills/NOTES.md) | Eleven editorial skills: evidence-linked script, shot plan, explainer-motion brief, voice and caption sync, cover, release QA |
| [`lower-thirds`](skills/lower-thirds/NOTES.md) | Transparent lower thirds as ProRes 4444 / VP9 alpha, with alpha and title-safe checks |
| [`social-media-research`](skills/social-media-research/NOTES.md) | Research before production: outlier posts, trends, transcripts, comments and competitor teardowns across TikTok, Instagram, YouTube, LinkedIn and X (ScrapeCreators API key) |
| [`treg-skills`](skills/treg-skills/NOTES.md) | **new.** AI talking-head ads and AIGC shorts in six approval-gated stages, fast UGC hook clips, a last-few-hours scroll of what's posted on a topic (for news explainers), and a brand's content teardown, all through the treg pay-per-call gateway |
| [`cinematic-video`](skills/cinematic-video/NOTES.md) | Fact-checked documentaries and retrospectives from a one-line brief: a sourced timeline, acts that build, a score synthesised from the same timeline, and a layout probe that fails any cropped or overlapping text (Remotion) |
| [`every-frame-is-code`](skills/every-frame-is-code/NOTES.md) | **Updated to 1.3.** motion-kit: films drawn in one HTML file, with the best method we have for 1–3 minute films (thesis, through-line, callbacks); now with exploded views, miniature worlds, watercolour, cut paper and material looks, talking block characters, and a check that chart shapes match their numbers |
| [`vox-director`](skills/vox-director/NOTES.md) | Vox-style paper-collage explainers from one topic: beat map and style gates, a collage poster per beat, motion, voice, music, captions; a local keyframe engine for piece-by-piece assembly with no video model (Atlas Cloud key) |

### Music videos and painted or styled films

| Skill | Makes |
|---|---|
| [`painted-animation`](skills/painted-animation/NOTES.md) | Hand-painted watercolour cartoons, music and lyric videos (p5.brush); includes the best animation guide in the survey |
| [`motion-graphics-music-video`](skills/motion-graphics-music-video/NOTES.md) | Full music videos from a song: plan, generated characters on green, p5 motion graphics, SFX and VFX (Fal.ai key; VFX on macOS) |
| [`lemo-opuscar`](skills/lemo-opuscar/NOTES.md) | Short films in any of 51 film styles, made entirely in code, including Evidence Films from real data; turn a style into a house style |

### 3D and AI film

| Skill | Makes |
|---|---|
| [`ai-camera-control`](skills/ai-camera-control/NOTES.md) | AI video shots whose camera you wrote in code: a three.js "pill clip" sent to Seedance 2.5 as the reference video, 137 camera-move templates, a previs skill and QA; runs through Higgsfield |
| [`blender-art-direction`](skills/blender-art-direction/NOTES.md) | What a Blender shot should look like: a reference-matching loop with a gap list, camera and lens language, compositing, archviz, frame-triggered destruction, and 25 looks, moods and worlds as rules; pairs with `blender-agent-skills` for execution |
| [`threejs-vfx-kit`](skills/threejs-vfx-kit/NOTES.md) | Effects that read like studio work in three.js: a five-beat grammar (anticipation, hold, hit, aftermath), 12 effect shapes, and a clock-free TypeScript kit with lightning, trails, domes, shockwaves and 1–3-frame impact frames; plus a premium-scene scorecard |
| [`3d-product`](skills/3d-product/NOTES.md) | Product and object films in Blender (Cycles or Octane), from a patent, photos or CAD to a graded film, with a measured gate at every stage |
| [`blender-agent-skills`](skills/blender-agent-skills/NOTES.md) | 28 tested Blender 5.2/5.3 skills: modelling, retopology and UVs, PBR, baking, rigging, animation, time of day, weather, lookdev, rendering, environments, LODs, export to Unreal and web, and an asset QA gate |
| [`img2threejs`](skills/img2threejs/NOTES.md) | One reference image → a code-only, rigged, animatable Three.js model, built in gated passes |
| [`dream-loop`](skills/dream-loop/NOTES.md) | High-fidelity 3D scenes built to a generated target screenshot until a fresh judge scores them 8/10; fal.ai image-to-3D helper |
| [`threejs-scene-fx`](skills/threejs-scene-fx/NOTES.md) | Ten Three.js skills: a realistic ocean, underwater god rays, sky rays, a sky background, 200% rendering, a building that assembles from wireframe to solid, photographic lenses and depth of field, survey and point-cloud scans, rain on the lens |
| [`procedural-film`](skills/procedural-film/NOTES.md) | Eight short skills for directing a 3D short made in Three.js: beats as verb, object, visible change and frame; transitions through a reflection or matched shape; first-person camera, hands, eyewear, AR readouts, dot grids, photoreal sets |

### Craft, review and finishing

| Skill | Makes |
|---|---|
| [`motion-design-principles`](skills/motion-design-principles/NOTES.md) | Durations, stagger, overshoot and choreography decided before code (LottieFiles) |
| [`motion-designer`](skills/motion-designer/NOTES.md) | Code films and overlays with a determinism gate, beat clock and music cut to whole bars; local voice-over now also in Arabic and 22 other languages (Chatterbox) |
| [`claude-motion`](skills/claude-motion/NOTES.md) | Taste rules with numbers, a frame-review loop, sound from one `timeline.json` |
| [`opus-visual-motion-engine`](skills/opus-visual-motion-engine/NOTES.md) | HTML motion pieces with automated render QA (`qa.mjs`) |
| [`hyperframes-motion-reel`](skills/hyperframes-motion-reel/NOTES.md) | Beat-locked reels in HyperFrames, with HyperFrames' rules and pitfalls |
| [`hyperframes-seams`](skills/hyperframes-seams/NOTES.md) | **New.** Cuts between scenes that keep direction and speed, planned in a ledger and measured by a script; HeyGen's own in-house rules |
| [`nano-code2video`](skills/nano-code2video/NOTES.md) | **New.** NVIDIA's rules for making a code film with less code and fewer agent turns, for three.js, Blender, GLSL, Python and C++; by its authors' figures about 40% cheaper with Claude |
| [`awwwards-motion-study`](skills/awwwards-motion-study/NOTES.md) | Learn a reference's motion from frames: record a motion-through pass, tile per element, write a motion inventory, rebuild, re-record and compare |
| [`color-grade`](skills/color-grade/NOTES.md) | Measured `.cube` LUTs for Resolve or Premiere: fix a cast or exposure, fit a whole clip, match one shot to another (Rec.709 only) |
| [`ffmpeg-skill`](skills/ffmpeg-skill/NOTES.md) | Finishing and delivery: 41 checked FFmpeg scripts (cut by words, reframe to 9:16 or 1:1, captions, loudness, LinkedIn/Reels/Shorts/X templates, platform checks) that verify their own output |
| [`slack-gif-creator`](skills/slack-gif-creator/NOTES.md) | Small animated GIFs and stickers drawn in Python, with 20 eases and size validators (Anthropic) |
| [`algorithmic-art`](skills/algorithmic-art/NOTES.md) | Seeded p5.js generative art that starts from a written "algorithmic philosophy", with a seed-and-slider viewer (Anthropic) |

## [`design/`](design/README.md) — brand, type and design systems

Where a film's look comes from, before anything moves. The outputs feed motion tokens, lower thirds, idents and title styles.

- [`brand-identity/`](design/brand-identity/NOTES.md): two to four logo + type + palette sets from one brief.
  - Measured for contrast, colour blindness, glyph coverage and font licences, and compared as cards.
  - Ends with a guidelines kit, logo files and design tokens for the pick.
- [`make-font/`](design/make-font/NOTES.md): your own OFL font fitted to fonts you like, without tracing their outlines.
- [`awwwards-design-md/`](design/awwwards-design-md/NOTES.md): an evidence-backed DESIGN.md from any public URL.
- [`flexoki/`](design/flexoki/NOTES.md): A ready editorial palette (paper and ink, eight accents in 13 steps) as CSS and tokens, with a measured colour-blind-safe chart set.

## [`engineering/`](engineering/README.md) — architecture, engineering and construction

Buildings as the subject, for MAKEENA's real-estate films and AEC explainers. Studies and visualisations only, never engineering advice.

- [`build-sequence-film/`](engineering/skills/build-sequence-film/NOTES.md): a model goes up element by element in build order.
  - One isometric take, with the line drawing warming into colour.
  - 16:9 or 9:16, deterministic frames.
- [`brief-to-ifc/`](engineering/skills/brief-to-ifc/NOTES.md): a brief as numbers → a schema-valid IFC4 model for Revit or Archicad.
  - Grid, footings, frame, slabs, core and a facade with windows.
  - Also writes a named GLB for the film.
- [`factory/`](engineering/skills/factory/NOTES.md): **new.** a one-line factory ("2,000 e-bike motors a day") → a live tilt-shift 3D miniature driven by a real discrete event simulation.
  - Throughput, utilisation and the bottleneck all come from the simulation; add a machine and the bottleneck moves.
  - Records frame by frame to MP4 with scheduled camera moves.
- [`guides/aec-ai-workflows/`](engineering/guides/aec-ai-workflows/NOTES.md): nine AEC visualisation workflows (Chiang Ning's pack, linked not copied), the Revit and Archicad MCP servers, and the safety line for structural tools.
- [`guides/blendergis/`](engineering/guides/blendergis/NOTES.md): **new.** The real streets, buildings and terrain round a site in Blender, and which map sources may appear in a film.

## [`tools/`](tools/README.md) — render, check, edit and finish

### Review and analysis

- [`headless-render/`](tools/headless-render/NOTES.md): review sheets, frame strips, tracked crops and parallel rendering for any time-pure page; GPU probe for headless Chrome.
- [`lemo-core/`](tools/lemo-core/NOTES.md): parallel video render, reading-time check, loudness master with grain, procedural SFX, TTS with a Whisper check, three.js post and CRT passes.
- [`sync-check/`](tools/sync-check/NOTES.md): sound against picture in a rendered MP4 (off-beat hits, startling jumps).
- [`motion-proof/`](tools/motion-proof/NOTES.md): **new.** Prove a code film's motion with numbers (freezes, pops, empty frames, edge distance, loop seam, frames that depend on the one before), then a contact sheet and MP4; with a sample loop and a self-test. Our own, tested.
- [`film-analysis/`](tools/film-analysis/NOTES.md): turn a reference film into cuts, a beat grid and motion heatmaps, and test a finished film for slide-deck feel and empty frames.
- [`yt-dlp/`](tools/yt-dlp/NOTES.md): Fetch reference films and subtitles for the analysis tools, with the study-not-reuse rules.
- [`awwwards-mcp/`](tools/awwwards-mcp/NOTES.md): award-winning web references, and motion measurement of any page (motion DNA, scroll and hover census, motion-through recordings, GSAP stubs). Install notes only; the server installs from npm.

### Sound, voice and captions

- [`song-analysis/`](tools/song-analysis/NOTES.md): song → beat grid, downbeats, sections, per-instrument onsets from separated stems, loudness envelopes, and word-level lyric timing.
- [`cue-clock/`](tools/cue-clock/NOTES.md): **new.** Swap a film's music without re-timing it: moves are written as section and beat, and each take has one cue file. Tested.
- [`sound-sheet/`](tools/sound-sheet/NOTES.md): a motion cue sheet → a deterministic SFX stem, every sound derived from the motion; plus a sound-family generator.
- [`whisperx/`](tools/whisperx/NOTES.md): word-level timestamps for captions and cutting to the voice-over, with Arabic alignment.
- [`vocal-scene-cuts/`](tools/vocal-scene-cuts/NOTES.md): Cut a song into 5–10 s scenes for AI video clips, with every cut in a breath, a gap in the singing, on a bar or at a chord change; vocal or instrumental per scene. Tested.
- [`voicestudio/`](tools/voicestudio/NOTES.md): A local ElevenLabs alternative (cloning, voice design, TTS, timed dubbing, transcription in 646 languages) with an MCP server; the default model weights are non-commercial, and cloned voices need consent.
- [`openverse/`](tools/openverse/NOTES.md): searching openly licensed music and images, and the licence rules for using them.

### Editing and finishing

- [`auto-editor/`](tools/auto-editor/NOTES.md): Cut silence and dead space, and export the edit as a Resolve, Premiere or Kdenlive timeline. Five skills; tested.
- [`davinci-resolve-mcp/`](tools/davinci-resolve-mcp/NOTES.md): Claude drives DaVinci Resolve Studio on Windows: timelines, markers, grades and LUTs, Fusion, render queue, broadcast-legal checks.
- [`v2/`](tools/v2/NOTES.md): Version control for agent-made video projects: every version's code and media back exactly, side-by-side comparison and frame comments for the agent. macOS/Linux (WSL2 on Windows); keep newsroom work local.
- [`kdenlive-mcp/`](tools/kdenlive-mcp/NOTES.md): a headless agent editor that assembles a timeline, renders with output checks and exports OTIO for Resolve.
- [`open-fusion-mcp/`](tools/open-fusion-mcp/NOTES.md): editable Fusion node graphs in Resolve built by an agent; macOS only for now.
- [`effectcraft/`](tools/effectcraft/NOTES.md): an open After Effects-style compositor with an MCP server; alpha, watch.
- [`motion-libraries/`](tools/motion-libraries/NOTES.md): Seeded noise and springs you can trust in a frame-exact film (pmndrs/math), perceptual colour fades and the smooth map zoom (d3-interpolate), and waveform data for audio on screen (BBC audiowaveform).
- [`openshorts/`](tools/openshorts/NOTES.md): Long interviews and panels → reframed, captioned 9:16 clips, with two speakers stacked instead of shrunk; self-hosted with a local LLM so footage stays in-house.
- [`rea-video/`](tools/rea-video/NOTES.md): **new.** Break a reference video down shot by shot: filmed, AI, 3D or code; caption timings, sound stems, cut rhythm; and a remake plan. Runs offline; keep the optional cloud vision model off for unpublished footage.
- [`satori/`](tools/satori/NOTES.md): HTML and CSS → SVG/PNG with no browser, Arabic shaping included: carousel slides, thumbnails and title cards in bulk.
- [`capcut-cli/`](tools/capcut-cli/NOTES.md): Claude builds an editable CapCut draft (cuts, word-timed captions, templates, translated versions) for a social editor to finish; local only, never `--cloud`.
- [`flue/`](tools/flue/NOTES.md): A shell bridge into Premiere Pro, Photoshop, Illustrator, Audition and other apps' own scripting, where no MCP exists.

### 3D, depth and camera

- [`blender-mcp/`](tools/blender-mcp/NOTES.md): setup notes for the MCP server that lets Claude drive an open Blender (installed with uv, not copied), with its telemetry and safe-mode settings. Updated for 2.7.0: now GPL-3.0, with paid video, image, rigging and cloud-render tools.
- [`mesh-pipeline/`](tools/mesh-pipeline/NOTES.md): our own tested scripts for generated and scanned meshes outside Blender.
- [`bob/`](tools/bob/NOTES.md): **new.** a headless modeller and path tracer for agents: a short script → checked parts → product shots, turntable GIFs and GLB/STL, with an MCP server and a Blender importer.
  - Tripo text/image → GLB, and a build123d code-CAD prop.
  - PyMeshLab cleanup, xatlas UVs and meshoptimizer LOD chains.
- [`mixamo-retarget/`](tools/mixamo-retarget/NOTES.md): human joints → animated Mixamo character GLB, in numpy, without Blender.
- [`gnm/`](tools/gnm/NOTES.md): Google's 3D heads and bodies made from sliders, and face motion from an ordinary video; for commercial use. Notes only.
- [`mpfb/`](tools/mpfb/NOTES.md): **new.** People with skeletons, hair and clothes from a short list, through MakeHuman's Blender add-on: site crews, guests and crowds for Blender and Unreal.
- [`freemocap/`](tools/freemocap/NOTES.md): **new.** Motion capture from two or more webcams, to FBX or BVH, free for commercial work. Notes only.
- [`camera-shake/`](tools/camera-shake/NOTES.md): **new.** Nine recorded camera shakes for a clean move in Blender, three.js, flat HTML and Unreal.
- [`usd-check/`](tools/usd-check/NOTES.md): **new.** Checks a USD file before a Blender-to-Unreal hand-off: missing files, units, frame rate, real lens, and whether it is still the same shot.
- [`infinigen/`](tools/infinigen/NOTES.md): **new.** Rooms, furniture and materials built from rules, no asset library. Notes only.
- [`tidewater-asset-pipeline/`](tools/tidewater-asset-pipeline/NOTES.md): CC0 sound sourcing and −23 LUFS normalisation; Blender batch retargeting to GLB and decimation.
- [`photo-parallax/`](tools/photo-parallax/NOTES.md): our own tested pipeline from one photo to a moving-camera shot, and a [generative-layers](tools/photo-parallax/generative-layers/NOTES.md) route for illustrations (an image model redraws the picture as layers; cards with micro-motion and particles; never for news photos).
  - Depth from Depth Anything, Depth Pro 2 or an import; panoptic layers; background fill (OpenCV or SDXL).
  - A time-pure three.js page with dolly, truck, orbit, crane and vertigo moves at any aspect.
  - A commercial-safe path is marked.
- [`depth-anything/`](tools/depth-anything/NOTES.md): depth from one photo for parallax and single-image meshes, with the commercially licensed checkpoints named.
- [`threejs-addons/`](tools/threejs-addons/NOTES.md): three.quarks particles (with a seeding recipe for frame-exact renders), pmndrs/postprocessing, Tweakpane, and Rapier physics stepped one frame at a time.
- [`blender-kiln/`](tools/blender-kiln/NOTES.md): Text or a photo → a clean, measured 3D prop through Blender MCP, textured from CC0 scans, with a licence log per asset; `/kiln optimize` for generated GLBs.
- [`skills/3d-product/references/dsh-blender-modeling/`](skills/3d-product/references/dsh-blender-modeling/NOTES.md): Blender modelling pitfalls, numeric gates, Blender 5.2 API breaks, three-view calibration, verifier checklist.

### Other engines and generators

- [`hyperframes-skills/`](tools/hyperframes-skills/NOTES.md): Which of HyperFrames' nine official skills to use when (registry of 450 blocks, reverse-any-video, style-sampling, remotion-to-hyperframes…).
- [`raea/`](tools/raea/NOTES.md): notes for raea, React + TypeScript video, motion graphics and 3D rendered on your own GPU (a possible fifth stack beside Remotion and HyperFrames); FSL licence, young on Windows.
- [`tdmcp/`](tools/tdmcp/NOTES.md): Derivative's official TouchDesigner MCP and skills, for generative and audio-reactive visuals; setup and licence tiers.
- [`manim/`](tools/manim/NOTES.md): maths and diagram explainers in the 3Blue1Brown manner.
- [`motion-ai-kit/`](tools/motion-ai-kit/NOTES.md): Motion's agent kit: current Motion docs, best practices, and real springs as CSS `linear()` easings.
- [`anidoodle/`](tools/anidoodle/NOTES.md): hand-drawn art as code in 32 styles, from stills to scored films (a plugin).
- [`tegaki/`](tools/tegaki/NOTES.md): handwriting animation from any font, Arabic joining included (tested), frame-exact with controlled time.
- [`comfyui-piflow/`](tools/comfyui-piflow/NOTES.md): MiniMax H3 video with audio in 2–4 steps in ComfyUI, with the workflows for our 4090 and 3090.
- [`frame-interpolation/`](tools/frame-interpolation/NOTES.md): RIFE, in ComfyUI or on the command line, and when not to use it.
- [`comfy-mcp/`](tools/comfy-mcp/NOTES.md): Comfy Org's official MCP: Claude runs, validates and batches our ComfyUI workflows locally, or on Comfy Cloud.
- [`openmontage/`](tools/openmontage/NOTES.md): An agentic production system with 11 pipelines; its documentary montage cut from free archives and its clip-factory and dub pipelines are the parts worth taking. Notes only (AGPL; opens with its own ~141 skills).
- [`waoowaoo/`](tools/waoowaoo/NOTES.md): a self-hosted AI film workspace (brief, references, generated images and video on one canvas, models through OpenRouter); preview, Elastic License 2.0.
- [`opentv/`](tools/opentv/NOTES.md): **new.** An open-source canvas for AI-generated films that Claude can drive, on your own model keys; turn its tracking off first. Notes only.
- [`treg/`](tools/treg/NOTES.md): one pay-per-call wallet for Seedance 2.5, Veo 3.1, Kling v3, Wan 3.0, Runway Aleph, Sora 2 Pro, FLUX Video Upscale, Lyria music, Fish Audio voices and Gemini video understanding (automatic film QA), with listed prices and `treg host` for reference files.

Beat detection, cut detection, green-screen keying, SFX mixing and a synth score also live inside the skills (listed in [`tools/README.md`](tools/README.md)).

## [`starters/`](starters/README.md) — templates to build on

- [`tidewater-webgpu-fx/`](starters/tidewater-webgpu-fx/NOTES.md): FFT ocean, physical sky, caustics, lens flare, motion blur and a full post chain in raw WebGPU/WGSL, with headless capture.
- [`pdoom-video-engine/`](starters/pdoom-video-engine/NOTES.md): a three.js engine for audio-driven films with adaptive per-tile motion blur, true 4K from a 1080p layout and an HDR post chain.
- [`mg-styles-15/`](starters/mg-styles-15/NOTES.md): 15 motion-design films with full source, a `renderAt(t)` render harness and the mgaudio soundtrack toolkit.
- [`papermotion/`](starters/papermotion/NOTES.md): a paper-cutout film engine with rigs, physics and simulation-driven sound, plus its skill.
- [`dioramas/`](starters/dioramas/NOTES.md): cinematic 3D pages with volumetric light, reflections and an AgX post stack.
  - Image → 3D assets through fal (Nano Banana 2 → Meshy 7.1).
  - Deterministic video capture of any live-clock page (dioramas, Anatomy figures, React Bits components), with `--scale` and `--clip`.
- [`hyperframes-motion-library/`](starters/hyperframes-motion-library/NOTES.md): 27 parameterised info graphics for explainers (counters, charts, before/after, source cards, chapter titles).
  - 4 styles, MP4 or transparent ProRes.
  - Batch-rendered from a plan built from the script.
- [`herk-edit-kit/`](starters/herk-edit-kit/NOTES.md): an AI editor for talking-head footage: silence and mistake cutting, storytelling, motion-graphic beats, reels, 406 card drafts and a measured editing playbook.
- [`escapement/`](starters/escapement/NOTES.md): A whole 36 s cinematic 3D short made by Claude Code driving Blender from Python: per-act agents and a director pass, a GPU-locked render queue, an exposure check on every still, and the edit, grade and mix in code.
- [`marketing-videos/`](starters/marketing-videos/NOTES.md): A Remotion project for launch films that mix code with AI footage, with its own skills: measure a reference film frame by frame, Higgsfield B-roll behind a stills-first gate, a real 3D device on screen, a three-layer audio stack.
- [`ambient-loops/`](starters/ambient-loops/NOTES.md): Twenty slow CSS-animated SVG backdrops (risograph dawn, pen-plotter tide, LED departure board, cut-paper garden…) rendered to seamless, frame-exact MP4 loops at any aspect, for plates behind quotes, lower thirds and audiograms. Renderer tested.
- Pointers to the kinetic-reel, painted-cartoon, web-intro and p5-overlay templates inside the skills.

## [`prompts/`](prompts/README.md) — prompts and briefs

- [`film-styles/`](prompts/film-styles/README.md): 51 film-style prompts in one reusable 11-section schema (satellite briefing, archive light table, Swiss motion, data storytelling, isometric infographic, dark keynote, spy titles, glass product, ukiyo-e…).
- [`starters/mg-styles-15/prompts/`](starters/mg-styles-15/prompts/): 15 motion-design style prompts with the source of every film they made, a template for new styles and an AI-jury review rubric.
- [`video-prompts/`](prompts/video-prompts/): 64 + 40 curated motion-design prompts and cases from two large collections of Opus 5.5 videos.

## [`docs/`](docs/README.md) — guides and research

**Method**

- [`techniques.md`](docs/techniques.md): the shared method, applied to our tools.
- [`reference-only.md`](docs/reference-only.md): useful material that could **not** be copied (no licence, or third-party content), with where to find it.

**Motion craft**

- [`guides/`](docs/README.md): motion fundamentals (iart.ai), field rules for code films (Howseen), effect recipes, news-insert rules, motion tokens, Disney principles in frames.
- [`guides/opus-5-6-motion/`](docs/guides/opus-5-6-motion/NOTES.md): **new.** Making films with Opus 5.6: a brief as eight decisions with a tested example, proof before opinion, where to spend effort, and notes that name a time and a number.
- [`guides/emil-kowalski/`](docs/guides/emil-kowalski/NOTES.md): Emil Kowalski's choreography rules (what leads, what follows, what stays still), a build-in-order animation guide with exact curves, and a glossary that names any motion effect for a prompt.
- [`guides/reelforge-grammar/`](docs/guides/reelforge-grammar/NOTES.md): 101 After Effects-style techniques as seek-safe GSAP, 31 verified HyperFrames fragments, and a routing table from scene intent, intensity and mood (English guide to Korean sources).
- [`guides/huashu-motion/`](docs/guides/huashu-motion/NOTES.md): rhythm, the camera as a budget, storyboard laws, UI demo patterns, mix ratios and render traps (English guide to Chinese sources).
- [`guides/react-bits/`](docs/guides/react-bits/NOTES.md): using React Bits backgrounds and text effects in films (loop export, frame-exact capture, picks, licence limits); nothing copied.
- [`guides/hyperframes-libraries/`](docs/guides/hyperframes-libraries/NOTES.md): Ten small effect libraries (Splitting, anime.js, vivus, Rough.js, flubber, Zdog, Matter.js, mo·js, Pts, css-doodle) and how to drive each frame-exactly in HyperFrames: what to seek, what to seed, and why physics is baked.

**Film types**

- [`guides/explainer-grammar/`](docs/guides/explainer-grammar/NOTES.md): eight measured ways to animate a voice-over and which to use for which stretch of VO.
  - Kurzgesagt-style, Vox-style collage, whiteboard, storytime, kinetic type, 3Blue1Brown-style, keynote and finance chart.
  - Twelve rules that hold across all of them.
- [`guides/launch-film-grammar/`](docs/guides/launch-film-grammar/NOTES.md): launch films decided in order with numbers from 47 measured films (registers, structure, type, cuts, sound, review), a sound guide and a film measurer.
- [`guides/lemo-opuscar/`](docs/guides/lemo-opuscar/NOTES.md): directing and pipeline guides for code-made films, and how to make a style your own.
- [`guides/molecular-animation/`](docs/guides/molecular-animation/NOTES.md): Principles for explainers that are honest and beautiful at once: one causal idea, evidence shown on screen (measured vs illustrative), velocity continuity, review on consecutive frames; from a Blender science-film pipeline.

**Working with Claude Code**

- [`choosing-a-skill.md`](docs/choosing-a-skill.md): One default skill per job, which overlapping skills to use instead and when, the five Blender topic pairs, and a 12-skill starter set for `~/.claude/skills/`.
- [`guides/claude-code-workflow/`](docs/guides/claude-code-workflow/NOTES.md): What to install around the film skills: credit tracking (ccusage, session-report, a status line), current library docs (context7), a browser MCP, a look-dev playground, and Claude on this repo's pull requests.

**3D and research**

- [`guides/blender-3d-toolchain/`](docs/guides/blender-3d-toolchain/NOTES.md): fourteen Claude × Blender and 3D asset projects: which step each serves, licence, whether it still works.
  - Blender MCP, Blender skills, build123d, Tripo, AutoRemesher, RetopoFlow, PyMeshLab, xatlas, Material Maker, ArmorPaint, meshoptimizer, glTF-Transform and more.
- [`research/athemeroy/`](docs/research/athemeroy/NOTES.md): a study of 1,000+ agent-made videos, with a production brief, production paths, workflow analysis and data.
- [`research/video-skills-catalogue/`](docs/research/video-skills-catalogue/NOTES.md): **new.** A 662-repo video-skill catalogue checked against this repo: the 16-skill head-to-head test, the biggest unreviewed repos by category and a shortlist for the next surveys.

## Using a skill

Copy a skill folder into `%USERPROFILE%\.claude\skills\` (Windows) or symlink it into `~/.claude/skills/` (macOS, Linux, WSL), then describe the video you want in Claude Code. Details in [`skills/README.md`](skills/README.md#installing-a-skill).

## What stays out of git

- Renders: `*.mp4`, `*.mov`, ProRes masters.
- Unreal caches: `DerivedDataCache/`, `Intermediate/`, `Saved/`, `Binaries/`.
- `node_modules/`, model weights, `.env` files and large media.

See `.gitignore`.

## How the collection grew

Each survey is listed in full, with commits and licences, in [`SOURCES.md`](SOURCES.md).

| # | Date (2026) | Added |
|---|---|---|
| 1 | 6 Oct | The first collection, from ten open-source Opus 5.5 video projects |
| 2 | 21 Oct | Six more repos; three refreshed |
| 3 | 22 Oct | Five more repos |
| 4 | 22 Oct | Material from fifteen of twenty motion-skill repos |
| 5 | 4 Nov | The Anatomy isometric-explainer skill and a guide to React Bits |
| 6 | 14 Nov | dream-loop, Hairline, three of Meng To's skill sets and Emil Kowalski's choreography guides |
| 7 | 15 Nov | Dimensional drawings, a kinetic-type vault, a motion-study method, the Awwwards MCP and the `design/` category |
| 8 | 22 Nov | 28 Blender agent skills, Blender MCP setup notes, a scripted mesh pipeline and a guide to the Claude × Blender toolchain |
| 9 | 22 Nov | The `engineering/` category, with our own build-sequence film and brief-to-IFC skills |
| 10 | 23 Nov | A shot-matching colour-grade skill; notes for raea, TouchDesigner's MCP, Kdenlive MCP, a Fusion MCP, pi-H3 video in ComfyUI, RIFE frame interpolation and Depth Anything |
| 11 | 23 Nov | A tested photo-to-camera-move pipeline from Apple's Depth Pro 2, Mask2Former, SDXL inpainting and DINOv3 |
| 12 | 24 Nov | The cinetic and motionmaxxing skills, an English guide to eight explainer grammars, film-analysis tools; notes for anidoodle, WhisperX, three.js add-ons, Manim, EffectCraft, Openverse and waoowaoo |
| 13 | 24 Nov | Animated technical diagrams (with Arabic RTL), two launch-film skills, a talking-head editing kit, 27 explainer graphics, ReelForge's 101-technique grammar, a launch-film guide measured on 47 films, Huashu's motion references, a sound-from-motion renderer and Tegaki handwriting |
| 14 | 26 Nov | Seedance camera control from code, the DaVinci Resolve MCP, auto-editor (tested), a guide to HyperFrames' official skills, Arabic voice-over through Chatterbox, yt-dlp, the Flexoki palette and social-media research skills |
| 15 | 29 Nov | Blender art direction (37 skills and a reference-matching loop), a three.js VFX kit and scorecard, a tested song-to-scene cutter for AI music videos, and notes for v2 video version control and YUZU Creator Studio |
| 16 | 1 Dec | An FFmpeg finishing-and-delivery skill, a Vox-style collage explainer skill, Anthropic's GIF and generative-art skills, twenty ambient backdrops with a tested loop renderer, honest-explainer principles; notes for CapCut drafts, Flue (Premiere and Photoshop scripting), blender-kiln, Motion's AI kit, Rapier physics and the Claude Code add-ons worth installing |
| 17 | 1 Dec | A sourced-documentary skill with a layout probe, the every-frame-is-code long-form kit, a code-plus-AI-footage launch starter, the ESCAPEMENT Blender film as a starter, and a page for choosing between overlapping skills |
| 18 | 7 Dec | A recheck of Meng To's skills: eight procedural-film skills for directing a Three.js short, five 3D effects (construction sequence, camera lenses, survey and point-cloud scans, lens rain) and two syncs |
| 19 | 8 Dec | OpenShorts for 9:16 cut-downs of long interviews and Satori for stills without a browser (notes); stop-slop, Agent-Reach and TrendRadar reviewed |
| 20 | 10 Dec | Notes on three small libraries (seeded maths and springs, perceptual colour and map zoom, waveform data); twelve of the sixteen in the list were already here |
| 21 | 13 Dec | Notes for OpenMontage (agentic production pipelines), VoiceStudio (local cloning, TTS and dubbing with MCP) and Comfy Org's official ComfyUI MCP, from the GitHub Repo Offer Vault survey in the sibling agentic repo |
| 22 | 13 Dec | A generative-layers route for 2.5D parallax from one illustration (banana3-25d-parallax), beside our depth-based photo pipeline |
| 23 | 14 Dec | How to drive ten effect libraries inside HyperFrames frame-exactly (Splitting, anime.js, vivus, Rough.js, flubber, Zdog, Matter.js, mo·js, Pts, css-doodle) |
| 24 | 15 Dec | The explainer-video skill (132 style templates, dual-aspect layout gate), notes for rea-video (reverse-engineer a reference video), the generative parallax route updated with alignment, pixel grafting and six camera presets, and a gap list from a 662-repo video-skill catalogue |
| 25 | 16 Dec | treg, the pay-per-call gateway: four skills (AI UGC ads and AIGC shorts, UGC hooks, doomscroll for news, growth and content teardowns) and notes mapping its video, image, voice and music models with prices; its gateway and research skills went to the sibling agentic repo |
| 26 | 18 Dec | Teardown (real machines as 3D simulators you take apart, with a film and score), SeeCode (animated diagrams in 45 types with MP4 export) and, in `engineering/`, Factory (a factory line as a tilt-shift miniature on a real event simulation); tinycharts reviewed (non-commercial), Anatomy rechecked (unchanged); a skill factory went to the sibling agentic repo |
| 27 | 20 Dec | Bob (a headless 3D modeller and path tracer for agents, with its skill, MCP server, Blender importer and examples); Freefall (a voice and screen agent) went to the sibling agentic repo as notes |
| 28 | 22 Dec | HeyGen's five in-house HyperFrames skills for cuts between scenes, with a script that measures them; Blender MCP notes updated (now GPL-3.0, new paid tools); Rapier soft bodies and three.js's docs for agents; MMAudio, LYGIA and Theatre.js reviewed and not added; Playwright's CLI went to the sibling agentic repo |
| 29 | 23 Dec | NVIDIA's nano-code2video skill (cheaper code films); motion-kit updated to 1.3 with seven new studies, tested; a cue clock for swapping music, with our converter; a fast stills script and a phone-readability rule for video-shotcraft; notes for OpenTV and Google's GNM. The list's eight older repos had all been surveyed on 1 December and were rechecked; nano-coding and nanolize went to the sibling agentic repo |
| 30 | 25 Dec | From an X article on Opus 5.6 (no repos in it): `motion-proof`, our own tested motion checker with a sample loop, and a guide to directing films with Opus 5.6; the effort, API and prompting part went to the sibling agentic repo |
| 31 | 27 Dec | From a 12-repo "film crew" list: nine recorded camera shakes with our own players, a USD hand-off checker, a people maker on top of MPFB; notes for Infinigen, FreeMoCap and BlenderGIS; a security fix to our copy of HyperFrames' `seam-gate`. MoGe, SAM 3D and Gaffer reviewed and not added |

## Licences

**Our own writing** is [MIT](LICENSE) © 2026 Ahmed Albadri:

- This README, every `README.md` and `NOTES.md`, `SOURCES.md`, `docs/techniques.md`, `docs/reference-only.md` and `prompts/video-prompts/yihui-prompt-index.md`.
- The `NOTES.md`-only folders in `tools/`, everything in `tools/mesh-pipeline/`, `tools/motion-proof/`, `tools/usd-check/` and `tools/mpfb/`, the code (not the data) in `tools/camera-shake/`, and everything in `engineering/`.
- Scripts we added to copied folders:
  - `starters/dioramas/scripts/render-video.mjs` and `starters/dioramas/scripts/capture/virtual-time.js`
  - `skills/video-shotcraft/assets/scripts/build-card-index.py`
  - `skills/product-launch-motion/scripts/motion-kit.mjs`, `motion-kit.test.mjs` and `subframe-blur.sh` (adapted from MIT code)
  - `design/flexoki/flexoki.json` and `check_flexoki.py`
  - `tools/cue-clock/cues-from-audio-json.mjs` and its test
  - the `lang` option in `skills/motion-designer/scripts/tts_chatterbox.py`

English translations of copied material stay under that material's upstream licence.

**Copied folders keep their upstream licence.** Each has its own `LICENSE` file, and [`SOURCES.md`](SOURCES.md) lists them all.

| Licence | Copied material |
|---|---|
| MIT | lemo-opuscar, ClaudeAnimationBase, opus-video-skills, motion-graphics-music-video-skill, tidewater, pdoom-video, mg-styles-15, papermotion, 3d-product, video-production-skills, dioramas, the dsh-blender-plugin modelling notes |
| MIT | Fourth survey: LottieFiles, iart.ai, Lob0Garou, kaventro, whaleyxbt, Sunwood AI Labs, Howseen, charlie947, Promptible, Dylan Tarre; Anatomy (© Ryan) |
| MIT | Sixth survey: dream-loop (© Anshu Chimala), Hairline (© Lucas Marques), Emil Kowalski, Meng To, Leon Lin's sound effects |
| MIT | Seventh survey: dimensional-drawing (© Enes Ozturk), design.how (© Arlan Marat), brand-identity (© Fatih Aydost), awwwards-skills (© Afjal) |
| MIT | Blender agent skills (© EL4CTEO), colour-grade (© Isaac Rowntree), cinetic (© Leonxlnx), explainer-grammar cards and film-analysis scripts (© alchaincyf) |
| MIT | product-launch-motion (© Abubakr Chan), saas-motion-video (© saas-motion-kit contributors), hyperframes-motion-library (© nutllwhy), design-engineering film clusters and sound scripts (© AgentsORG), huashu-design motion references (© alchaincyf) |
| MIT | ai-camera-control (© Sirio Berati; see its `NOTICE.md` for the CC0 rig, the camera curves and Remotion), Flexoki (© Steph Ango), social-media-research (© ScrapeCreators) |
| MIT | Fifteenth survey: blender-art-direction (© blender-skills contributors), threejs-vfx-kit (© Majid Manzarpour) |
| MIT | Twenty-sixth survey: teardown (© elvarofficial, © whaleyxbt; its samples CC0), factory (© Air Supply Technologies Inc.; three.js r185 MIT), SeeCode (© Aryanutkarsh; gifenc, mp4-muxer and webm-muxer MIT) |
| MIT | Twenty-seventh survey: bob (© Andrew; tools/bob) |
| MIT | Twenty-ninth survey: cue-clock's `timing.js` (© 2026 Sarp Yıldız) |
| MIT + use permission | Herk Edit Kit: MIT (© Nate Herk) for the original kit, the Herk Edit Kit Use Permission for its pipeline resources |
| Apache-2.0 | video-shotcraft, img2threejs, the Motion2MixamoRig retarget core, motionmaxxing (© Tejas Makwana), animated-diagrams (© Omar Kamal), the ReelForge grammar (© gongnyang), vocal-scene-cuts (© YUZUKI; see its `NOTICE`), hyperframes-seams (© 2026 HeyGen, Inc.), nano-code2video (© 2026 NVIDIA CORPORATION & AFFILIATES) |
| Apache-2.0 + Additional Terms | treg-skills (© Superdesign Dev Pty Ltd; no hosted, managed or embedded service for third parties without permission) |
| Public domain (Unlicense) | The auto-editor skills |
| CC0 | The motion-token files; the shake recordings in `tools/camera-shake/` (from EatTheFuture/camera_shakify) |
| CC BY 4.0 | The athemeroy research and the adapted case list |

Third-party assets fetched by these tools at install or render time (fonts, sample libraries, models) keep their own licences.
