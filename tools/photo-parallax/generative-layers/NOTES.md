# Generative layers: one illustration → 2.5D parallax (banana3-25d-parallax) — notes

**Source:** [maobao-ai/banana3-25d-parallax](https://github.com/maobao-ai/banana3-25d-parallax) @ `bf362ca` (15 Dec 2026). MIT, © 2026 @maobao_ai ([LICENSE](LICENSE)). Copied 13 December 2026 at `1d17032`; scripts, guide and upstream skill updated 15 December 2026 (see [What changed on 15 December](#what-changed-on-15-december)).

## What it is

The other way to split a picture into depth layers. Our pipeline one folder up ([`../NOTES.md`](../NOTES.md)) **measures** depth (Depth Pro 2 or Depth Anything), cuts the near things out and pushes the ground back as a mesh. This one asks an **image model to redraw the picture as 3–6 separate layers**: an opaque back plate with every subject removed and the gap painted in, then each depth plane as its own transparent PNG. A small Python renderer then films the cards with a camera move.

```
image ─ init_task.py ──► task dir, cleaned image (outer border trimmed), aspect ratio
      ─ (you + an image model) ► prompts.md / prompts.json, then L1 plate + L2…LN RGBA layers
      ─ verify_layers.py ─► alpha check, sub-pixel alignment, pixel grafting, SSIM/diff QA sheets (qa/)
      ─ scene_config.json ► depths (Z), painter order, micro-motion, camera, FX
      ─ render_25d_parallax.py ► 8 s 60 fps MP4 with one of six camera presets + a keyframe sheet
```

| File | What it gives |
|---|---|
| `references/prompting-and-depth-guide.md` | **The useful part.** How many layers (3 for a portrait, 4 for horizon/mid/hero/frame, 5–6 for landscapes with flying details); Z bands; pitfalls with fixes: **reflections** (remove the subject's reflection from the plate or it slides), **painted rain or snow** (remove it and add live rain), **watermarks**, and **cut-out notches** (a framing prop with a hole carved round the hero goes *behind* the hero); pixel-lock and transparency wording for the prompts; low/medium/high depth presets; a `scene_config.json` template |
| `scripts/render_25d_parallax.py` | Each layer is a flat card at its Z, warped by a true-perspective homography as the camera drifts, dollies and yaws on a loop; per-layer micro-motion (`bob_x`/`bob_y`, `rot_deg` round a pivot, `alpha_pulse`); depth of field on the plate; vignette; seeded particles (`embers`, `fairy_motes`, `stars`, `rain`). **Six camera presets:** `figure8_loop` (seamless sway), `push_in`, `pull_out`, `pan_drift`, `dolly_zoom` (Vertigo: lock the hero's Z and the background stretches) and `aerial_roll` (drone-chase bank), with Bézier flight arcs, `ping_pong` or a dissolve loop, and an auto-zoom guard against black borders. Up to 8 worker processes; glows done at quarter size. Numpy + OpenCV piped to ffmpeg (x264, CRF 16). **Time-pure and seeded**, so two renders match; CPU only, no browser |
| `scripts/verify_layers.py` | Checks L2…LN are real RGBA; lines every layer up with the original to sub-pixel accuracy (ECC: shift and slight scale); evens out tone across layers; **grafts the original pixels back onto the visible parts of each subject** (faces and brushwork come from the source, not the model; `--no-graft` to skip); then scores before and after (SSIM, PSNR, MAE, 99th-percentile error, for the whole frame and the subject), marks the three worst spots and writes three sheets: re-composite, 4× diff heatmap, 1:1 detail crops. Gives a PASS / WARN / FAIL verdict. Raw model layers are kept in `layers_raw/` |
| `scripts/init_task.py` | Makes the timestamped task folder, trims a solid outer border, reports the nearest aspect ratio |
| `UPSTREAM-SKILL.md` | The original skill, written for Google Antigravity (renamed so it is not installed as a Claude skill by mistake) |

## When to use which

| | Depth route (`../`) | Generative layers (here) |
|---|---|---|
| Best on | **Photos**, real places, news pictures | **Illustrations, paintings, anime, posters**, where depth models guess badly |
| Original pixels | Kept; only the holes behind cut-outs are filled | **Redrawn** by the image model; since 15 Dec the visible parts of subjects get the original pixels grafted back, but the back plate and every hidden area are still generated |
| Ground and walls | One surface that recedes (depth mesh) | Flat cards: the classic 2.5D cut-out look |
| Life in the shot | Camera move only | Camera plus bobbing, swaying and pulsing elements, and particles |
| Needs | Local models (GPU helps) | An image model that keeps framing and gives transparency; CPU for the render |

**Never use the generative route on a news photograph.** Pixel grafting does not change this: the plate and everything behind each subject are new images made by a model, so the result is an altered picture, not the photo. For news, use the depth route, which moves the original pixels, and label the shot as an illustration if anything is filled in.

## Running it with Claude instead of Antigravity

The upstream skill calls Antigravity's built-in `image-generator` (Nano Banana 3) up to three at a time. Here:

1. `python scripts/init_task.py --image art.png --base-dir ./25d-tasks`
2. Plan the layers with the guide and write `prompts.md`/`prompts.json` first (keep the prompts; they are reusable).
3. Make each layer with an image model that takes the cleaned image as a reference: for example a Nano Banana model through the Higgsfield connector or the Gemini API. Ask for a transparent PNG with the wording in the guide. **If a layer comes back on a solid background**, cut it out (Higgsfield's or Adobe's background remover) rather than prompting for a green screen. Respect the guide's fail-fast rule on rate limits: stop and report, don't loop.
4. `python scripts/verify_layers.py --task-dir <dir>`, then read the verdict and the three QA sheets. On FAIL (no transparency, a dropped or invented object) regenerate only that layer, at most twice.
5. Write `scene_config.json` (start from `medium`), then `python scripts/render_25d_parallax.py --config <dir>/scene_config.json`. Pick the camera from the picture, not by habit (upstream's rule): flying subject → `aerial_roll`; centred hero against a big sky or skyline → `dolly_zoom`; corridor, street or path → `push_in`; wide panorama → `pan_drift` (watch for foreground props touching the frame edge); tight close-up → `pull_out`; quiet portrait or a wallpaper loop → `figure8_loop`. Override with `--camera <preset>`; `--workers N` sets the processes.

For a 30 fps film, set `"fps": 30`; for a beat-synced cut, set `duration` to a whole number of bars.

## Cautions

- Image-model layers can drift by a few pixels or change details between layers; the re-composite check exists for this. Expect to regenerate a layer now and then.
- Copyright: only decompose artwork you own or have licensed. A redrawn layer of someone else's painting is still their work.
- The flat-card look breaks on scenes with a strongly receding floor or street; use the depth route for those.

## What changed on 15 December

Seven upstream commits after the first copy: sub-pixel alignment, tone lock and original-pixel grafting with SSIM and diff-heatmap QA in `verify_layers.py`; five then six camera presets with Bézier flight arcs; multiprocess rendering and quarter-size glows; and a camera-choice rule in the skill. `init_task.py` and `requirements.txt` did not change.

## Not tested here

The sandbox does not run downloaded code; the three scripts parse. First run on the workstation: a 3-layer illustration at `low`, then check `qa/qa_video_keyframes.png`.

## Changes from upstream

- `SKILL.md` renamed `UPSTREAM-SKILL.md`; the scripts, guide, licence and `requirements.txt` copied unchanged.
- Left out: the READMEs (English and Chinese) and the two showcase images.
