---
name: nano-code2video
description: Use whenever asked to create, render, or generate a procedural video, animation, motion graphic, explainer, GLSL/WebGL shader film, Blender/Three.js/C++/2D canvas render, or synced procedural audio-visual piece with code ("code2video"). Writes a minimal-token, deterministic, spec-compliant codebase on the first pass via shared helpers, declarative shot tables, and one direct render path, in few agent turns.
---

# Nano Code2Video

Optimize for **minimal `cl100k_base` code token count** that renders the exact declared video, reached in **few agent turns**—**never** lower visual/audio
quality, cut brief specs, or use token-inflating fake line-golf. Before writing code, read **only** the reference file of
your stack (table in §1), plus `references/audio.md` if audio is needed. Never load unrelated stacks.

## 1. Up-Front Plan & Minimal File Topology

Plan in scratch (never commit planning notes) before creating files:
1. **Hard-code the spec**: Fix `W, H, FPS, DUR` (and `SR = 44100` for audio) as module-level literals. Compute exact
   `N_FRAMES = int(round(DUR * FPS))` and `N_SAMPLES = int(round(DUR * SR))`.
2. **Flat `1–4` file deliverable (`depth <= 1`)**: Everything `bash render.sh` does not read does not exist in the repo.
   Where the reference lists a separate driver, keep it apart from the scene, so a look-dev edit never re-reads or
   patches it.
3. **Shot list as one table**: Express acts, shots, camera moves, palettes, captions, and audio cues as one tuple/struct
   table (`SHOTS = [(t0, t1, ...), ...]`) or relative durations driven by one loop—never duplicate scene scripts,
   shaders, or parallel arrays per act.
4. **Shared primitives first**: Define reusable math (`ease`, `lerp`, `TAU = 2*pi`), camera/projection, shader builders
   (`fsq`, `U`), geometry/material factories, cached font loader (`lru_cache`, load only drawn fonts), and audio helpers
   (`span`, `filt`, `put`) once up front; extract a helper on the **2nd** repetition.
5. **Soft size calibration (`150–600` lines)**: Typical `24–60 s` single-stack pieces (including audio) land around
   `150–600` lines, not counting a driver copied from this skill's `assets/`. Complex 3D geometry, multi-camera
   choreography, or longer (`>60 s`) films scale naturally with content—**never** drop brief-required visual details,
   elements, or audio to hit a line target.

| Stack | Reference (starts with its minimal deliverable file set) |
|---|---|
| Python 2D (`numpy` / `PIL` / `cairo`), Matplotlib / Manim | `references/python2d.md` |
| `moderngl` / OpenGL + `GLSL` | `references/moderngl.md` |
| Blender (`bpy`) | `references/blender.md` |
| Browser / JS (`Three.js` / `Canvas`) | `references/threejs.md` |
| Pure C++17 + `ffmpeg` | `references/cpp.md` |
| Procedural Audio (`numpy` / `scipy`) | `references/audio.md` |

## 2. Single Direct Render Path & Default-Banned Outer Bloat

Unless the task prompt **explicitly requests** them, omit all outer scaffolding:
- **No CLI, env switches, or config layers**: No `argparse`, `sys.argv`, `${W:-960}`, `FULL`/`DRAFT`/`--preview` switches,
  JSON config merges, single-default parameter dicts, or checkpoint/resume/timing logs. Smoke-test shorter runs via
  temporary shell overrides in `/tmp` scratch, never committed knobs. **Two exceptions, because they save turns**: a
  driver copied from this skill's `assets/` stays byte-identical apart from its spec line (timestamp preview included)
  and is outside the dead-code and no-switch checks; and a full render prints one `stderr` progress line per ~180 frames.
- **No extra docs or auxiliary tools**: No `README`, `.gitignore`, `requirements.txt`, `package-lock.json`, `LICENSE`,
  `docs/`, contact-sheet/montage/poster/probe scripts, interactive/web preview UIs, or secondary OS/API ports (the §5
  contact sheets are one-off `/tmp` commands, never committed scripts). A 2–3 line header comment in `render.sh` suffices.
- **Environment engines, zero vendoring**: Import rendering engines, WebGL/3D frameworks, GL contexts, 2D libraries,
  numerical packages, and `ffmpeg` directly from the installed environment. Never commit `node_modules/`, `vendor/`,
  third-party library copies, stubs, lockfiles, or asset-scraping scripts.
- **Zero scratch residue**: Keep temporary previews, frame dumps, and debug scripts strictly in `/tmp` (or delete before
  finishing), and delete all unused imports, dead functions, and unreferenced constants.

## 3. Token-Compact Code & Selective Safety Floor

- **Dense, agent-first code**: Use module-level execution and flat functions/closures instead of single-caller `main()`,
  `Renderer`, `Scene`, or `Film` classes. Omit docstrings, section banners, ASCII dividers, commented-out code, and prose
  comments (keep a rare 1-line note only for non-obvious constants, units, or seeds).
- **Compact idioms (genuine token savings)**: Use destructured imports/aliases (`const {sin,cos,PI}=Math`,
  `from numpy.linalg import norm`), `1` over `1.0`, MIDI/Hz literals (`bar % n` chord tables over note-name dicts),
  struct-of-arrays field loops (`L('x y vx vy')`), terse local/helper names (`fsq`, `U`, `L`, `span`), and compact
  semicolon statements where they genuinely reduce boilerplate tokens.
- **GLSL & vectorized hot loops**: Keep one shader with `#define SCENE` variants and shared GLSL header strings (no
  `uDebug` or dead uniforms). Generate curves, meshes, terrains, and audio from formulas with fixed, component-isolated
  PRNG seeds rather than giant literal arrays; hoist loop invariants and synthesize audio/frames in vectorized blocks.
- **Hybrid defensive floor**: Skip unreachable internal checks (`n == 0` guards, redundant type/range wrappers), **except**:
  1. **Audio bounds & exact A/V stream parity**: Slice audio writes cleanly within `[0, N_SAMPLES)` (`put()` bounds guard),
     match `N_FRAMES` and `N_SAMPLES` to `DUR` exactly without muxer stream-truncation flags, and ensure finite
     (`NaN`/`Inf`-free), non-clipping, non-silent audio before muxing.
  2. **Loud compile & tool errors**: Keep `set -euo pipefail` in `render.sh` and surface shader compile, subprocess, or
     render failures immediately—never swallow exceptions silently.

## 4. Visual Polish Floor ("Compact Is Not Plain")

Spend saved tokens on visible craft inside shared helpers and table rows: at `720p`, keep titles/captions `>= 40 px` with
high contrast, clear title & end cards, persistent beat/section cues, and smooth camera motion, grading, AA, or glow.

## 5. Low-Turn Workflow & Deterministic Verification

In multi-turn trajectories, **95%+ of total tokens come from `turns × context_size`**, not code output:

1. **Determinism**: Fix all PRNG seeds (`np.random.default_rng(7)`) and RNG draw order; never use wall-clock or set order.
2. **One setup probe**: Verify GPU/tools/paths in **one** shell call, then write code.
3. **Use the stack skeleton directly**: Copy or adapt the capture/pipe skeleton of `references/<stack>.md` as-is—never
   burn turns benchmarking transport or hitting avoidable OOMs / slow `-preset medium` timeouts.
4. **Contact-sheet look-dev (1–2 focused passes)**: Render 6–8 keyframes across all acts into `/tmp` (the reference's
   preview command where it gives one, else a one-off `/tmp` command that calls the frame function at those times—never
   a committed switch), tile into **ONE** contact-sheet JPEG (`tile=3x2` or `4x2`, ~1440px wide, `-q:v 2`), inspect it in
   **1** image-view call, fix visual defects (framing, occlusion, lighting, shader noise), and verify with **1** updated
   sheet. Never view 10+ solo frames across multiple turns. In the last fix, also remove unrequested CLI/env/debug flags
   and dead functions, imports, or constants, so the full render runs the final code.
5. **One low-poll full render**: Run `bash render.sh` **once end-to-end** from a clean output directory. Wait in **long
   intervals** (`90–120 s` per poll or one blocking wait) instead of 15 short polls; read the `stderr` progress lines
   (never write binary file parsers to guess progress).
6. **One-call final QA**: Run `ffprobe` (exact resolution, FPS, frame count, matching A/V duration, non-silent audio
   peak/RMS, optional stream SHA-256) and extract **ONE** final contact-sheet JPEG of the check timestamps (title at peak
   brightness, mid-act shots, end card) in **one** shell command; if the film has text, add one 1:1 crop of a title
   frame to that command. Inspect that single sheet for legibility and brief completeness (crop 1:1 only if a specific
   artifact appears), delete `/tmp` scratch, and confirm only `render.sh` + required source/assets remain. Stop once
   clean.
