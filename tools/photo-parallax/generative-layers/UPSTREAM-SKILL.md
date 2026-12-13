---
name: banana3-25d-parallax
description: >-
  End-to-end 2.5D parallax video production workflow from a single flat image
  using Antigravity's built-in Nano Banana 3 (`image-generator`) with
  rate-limit-safe batched concurrency (max 3 concurrent calls). Creates an
  isolated `YYYYMMDD_HHMMSS` working directory per task, dynamically analyzes
  visual depth planes (3-6 layers) and VFX pitfalls, saves full layer prompts
  (`prompts.md` and `prompts.json`), splits layers in batches of up to 3 as
  native 4-channel RGBA PNGs, verifies alignment/alpha channels, and renders a
  60fps true-perspective 2.5D MP4 video with custom micro-motion and atmospheric
  FX. Use whenever the user sends an image and asks to analyze how to split
  layers, decompose with Nano Banana 3, or turn one flat image into a 2.5D
  parallax video.
---

# Banana 3 → 2.5D Parallax Video Skill

Turn ONE flat illustration or photo into a studio-grade, zero-AI-morphing **60fps 2.5D parallax MP4** using parallel native RGBA layer decomposition via Antigravity's built-in `image-generator` (`gemini-nano-banana-3`).

Every run gets its own timestamped directory named **`YYYYMMDD_HHMMSS`** (e.g. `20261209_235512`), preserves all generated prompts, verifies every RGBA alpha channel, and renders a verified 60fps seamless-loop MP4.

## Directory Convention

Default task root (override with `--base-dir` if the user specifies another directory):
`./25d-tasks/YYYYMMDD_HHMMSS/`

```text
YYYYMMDD_HHMMSS/
├── original_raw.<ext>        # Exact user-supplied source image
├── original_clean.png        # Auto-cropped borderless artwork (used for splitting)
├── prompts.md                # Saved depth analysis + One-Shot & Per-Layer English prompts
├── prompts.json              # Machine-readable prompt & layer specification
├── scene_config.json         # Z-depths, painter order, micro-motion, camera & FX config
├── layers/                   # L1.png .. LN.png (L1 opaque plate; L2..LN native RGBA PNGs)
├── qa/                       # qa_layers_composite.png & qa_video_keyframes.png
└── output/                   # parallax_25d_60fps.mp4
```

## Workflow

*(Below, `<SKILL_DIR>` refers to the folder containing this `SKILL.md`.)*

### Step 1 — Initialize Timestamped Workspace & Inspect Image
Run [init_task.py](./scripts/init_task.py) on the user's uploaded image:

```bash
python "<SKILL_DIR>/scripts/init_task.py" --image "<path-to-uploaded-image>" --base-dir "./25d-tasks"
```

This prints JSON containing `task_dir`, `clean_image`, `cropped_size`, and `aspect_ratio` (`9:16`, `16:9`, `3:4`, `4:3`, `2:3`, `3:2`, or `1:1`).
- Always inspect the uploaded image visually and check if `init_task.py` detected and trimmed a solid outer frame/border.

### Step 2 — Dynamic Depth Analysis & Prompt Saving (Mandatory!)
Read [prompting-and-depth-guide.md](./references/prompting-and-depth-guide.md) when planning complex scenes (water reflections, static painted rain, watermarks, overlapping cutout notches).

1. **Inspect the image first and decide the optimal layer count dynamically (typically 3 to 6 layers — NEVER hardcode 5 layers!)**:
   - Let the artwork's real spatial planes dictate `N`:
     - **3 layers**: clean minimal scenes / portraits with background + hero subject + subtle foreground frame or floating elements.
     - **4 layers**: classic far horizon + midground environment + hero subject + near framing prop.
     - **5–6 layers**: rich multi-plane landscapes with independent living micro-elements (fairies, seagulls, soot sprites, butterflies, wind-chimes, overhanging foliage + bottom wildflowers).
   - Never artificially split one flat surface just to pad layer count, and never merge two elements that sit at very different Z-depths.
   - **L1 (Opaque Background Plate)**: Far sky/forest/sea/walls with ALL foreground subjects, props, watermarks, and distracting subject reflections removed and seamlessly inpainted.
   - **L2..LN (Native RGBA Transparent PNGs)**: Each distinct physical depth plane ordered cleanly from far to near.
2. **Always save BOTH files inside `task_dir` BEFORE calling `image-generator`:**
   - `prompts.md`: Clear depth breakdown table + copy-paste-ready **One-Shot Multi-Layer Web Prompt** + **Per-Layer Individual Prompts** (so the user can reuse or run them on Gemini Web / AI Studio anytime).
   - `prompts.json`: Structured list of layers with `id`, `name`, `role`, `z`, `prompt`.

### Step 3 — Rate-Limited Parallel Layer Extraction with Nano Banana 3 (Max 3 Concurrent)
Antigravity's built-in `image-generator` (`gemini-nano-banana-3`) outputs **1 file per call**, and automatically writes a **true 4-channel RGBA `.png`** whenever transparency is produced.

**STRICT CONCURRENCY CAP — MAX 3 CONCURRENT CALLS:**
- **NEVER run more than 3 `invoke_subagent` (`TypeName: "image-generator"`) calls simultaneously**, to avoid triggering API rate limits or risk-control throttling.
- Split all planned layers into sequential batches of **at most 3 layers**, and **wait for the current batch to finish completely** before launching the next batch:
  - 3 layers → Batch 1: `L1, L2, L3`
  - 4 layers → Batch 1: `L1, L2, L3` → *(wait for all 3 to complete)* → Batch 2: `L4`
  - 5 layers → Batch 1: `L1, L2, L3` → *(wait for all 3 to complete)* → Batch 2: `L4, L5`
  - 6 layers → Batch 1: `L1, L2, L3` → *(wait for all 3 to complete)* → Batch 2: `L4, L5, L6`
- Pass `clean_image` as the reference image and the exact `aspect_ratio` reported by `init_task.py`.
- **CRITICAL RULE — NEVER mention green screen (`#00FF00`) or solid-color fallback in the prompt!** Request strictly:
  `Output a PNG with a 100% true transparent alpha background (no solid color fill, no white background, no black background, no checkerboard pattern).`
- Enforce pixel-locked alignment: `Preserve exact original framing, perspective, lighting, brushwork, and exact pixel coordinates—do not crop, zoom, pan, add borders, or shift any element.`
- **Quota / Capacity Handling (Fail-Fast)**: If any subagent returns `HTTP 429 RESOURCE_EXHAUSTED` or `HTTP 503 UNAVAILABLE`, **immediately stop launching remaining batches** and do **not** retry in a loop. Save whatever layers succeeded into `layers/`, report the exact quota status clearly, and point the user to `<task_dir>/prompts.md` and `<task_dir>/layers/` so they can split remaining layers on the web and drop them into `layers/` to resume seamlessly.

### Step 4 — Collect, Verify Alpha Channels & Visual QA
Once all layers are available, copy them into `<task_dir>/layers/` (`L1.png`, `L2.png`, ...) and run [verify_layers.py](./scripts/verify_layers.py):

```bash
python "<SKILL_DIR>/scripts/verify_layers.py" --task-dir "<task_dir>"
```

1. Confirm `L2..LN` have genuine `RGBA` mode with `alpha == 0` transparency.
2. Visually inspect `<task_dir>/qa/qa_layers_composite.png` to confirm:
   - The `Re-Composited` panel matches `original_clean.png` with zero misalignment or halos.
   - Check **painter's order**: if a framing element has a cutout notch carved around the hero subject, place it **behind** the hero in `scene_config.json` so camera parallax never exposes a gap.

### Step 5 — Author `scene_config.json` & Render 60fps 2.5D MP4
Write `<task_dir>/scene_config.json` configuring:
- **3D Depth Intensity Preset (`depth_intensity`: `low` / `medium` / `high` — DEFAULT: `medium`)**:
  - **`low`（低 · 克制微动）**：gentle editorial drift (`amp_x: 24`, `amp_y: 8`, `dolly_z: 36`, `yaw_deg: -0.9`, `base_zoom: 1.10`, `L1 blur_sigma: 0.6`). Best for grounded portraits with tight framing.
  - **`medium`（中 · 默认 · 平衡电影感）**：classic balanced 2.5D depth (`amp_x: 44`, `amp_y: 14`, `dolly_z: 68`, `yaw_deg: -1.55`, `base_zoom: 1.14`, `L1 blur_sigma: 1.0`). Use `medium` by default unless the user specifies `low` or `high`.
  - **`high`（高 · 强立体感）**：dramatic stereoscopic parallax (`amp_x: 68`, `amp_y: 22`, `dolly_z: 105`, `yaw_deg: -2.2`, `base_zoom: 1.22`, `L1 blur_sigma: 1.5`; always ensure sufficient `base_zoom` so zero black edges ever pull into frame).
- Output resolution (`1080×1920` for `9:16`, `1080×1620` for `2:3`, `1920×1080` for `16:9`, etc.), `fps: 60`, `duration: 8.0` (seamless loop), `focal_length`.
- Per-layer `file`, `z` (larger Z = farther, slower parallax), `blur_sigma` (optical DOF on L1 only), and living micro-motion (`bob_x`, `bob_y`, `rot_deg`, `rot_pivot`, `alpha_pulse`).
- Optional atmospheric FX (`embers`, `fairy_motes`, `stars`, `rain`, or `none`).

Run [render_25d_parallax.py](./scripts/render_25d_parallax.py):

```bash
python "<SKILL_DIR>/scripts/render_25d_parallax.py" --config "<task_dir>/scene_config.json"
```

### Step 6 — Visual Keyframe Inspection & Delivery
1. Visually inspect `<task_dir>/qa/qa_video_keyframes.png` (`0.0s`, `2.0s`, `4.0s`, `6.0s`) to verify crisp 3D depth separation, zero black borders, and smooth micro-motion.
2. Deliver links to `output/parallax_25d_60fps.mp4`, `prompts.md`, and the QA contact sheets.
