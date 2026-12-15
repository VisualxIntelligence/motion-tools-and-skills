# VFX Layering, Prompting & Pitfall Reference

## 1. What Makes a Great 2.5D Parallax Scene
1. **3–5 clear physical depth bands**: far horizon (`Z = 2200–2600`) → midground structure/water (`Z = 1200–1600`) → hero subject (`Z = 800–1000`) → extreme framing foreground (`Z = 540–680`, e.g., close flowers, balcony, railing, foliage).
2. **Independent living micro-elements**: fairies, seagulls, soot sprites, butterflies, lanterns, sky-fish. Isolating them onto their own RGBA layer creates magical life with zero AI morphing.
3. **Avoid "sliding foot/reflection" glitches**:
   - When a character stands next to a reflective puddle or casts a sharp ground reflection, instruct `L1`/`L2` to remove the character's reflection and replace it with clean ambient puddle light/ripples; keep horizontal `amp_x` modest (`20–32`) and rely more on `dolly_z`.
4. **Remove baked-in static rain/snow & watermarks**:
   - Static painted rain streaks look frozen in mid-air when the camera moves. Remove them across all layers in prompts, then enable `"fx": {"type": "rain", "count": 110}` in `scene_config.json`.
   - Always instruct `L1` to remove corner watermarks/logos cleanly during background inpainting.
5. **Painter's Order vs. Cutout Notches**:
   - Inspect `qa_layers_composite.png` carefully! If a framing element (e.g., hanging flowers in the top-left) has a cutout notch carved around the hero subject (e.g., an umbrella), place it **behind** the hero in `scene_config.json`'s `layers` array so camera parallax never exposes a hard notch.

## 2. Native RGBA Prompt Rules for Nano Banana 3 (`image-generator`)
- **NEVER include a green screen (`#00FF00`) or solid-color fallback!** When a prompt requests `100% true transparent alpha background (RGBA PNG, no solid fill, no white background, no black background, no checkerboard pattern)` with NO fallback color, Antigravity's built-in `gemini-nano-banana-3` saves a native 4-channel **RGBA `.png`** with soft semi-transparent hair/glow edges.
- **Pixel-Lock Invariants**: Every layer prompt MUST specify:
  - Exact `AspectRatio` matching `original_clean.png`.
  - `"Preserve the exact original framing, perspective, lighting, brushwork, and exact pixel coordinates—do not crop, zoom, pan, add borders, or shift any element."`
- **Inpainting Invariants (`L1`, `L2`, `L3`)**: Explicitly name EVERY removed object AND describe what continuous texture fills the hidden region behind it (e.g., `"seamlessly inpainting continuous rippling turquoise creek water all the way to the bottom edge"`).

## 3. 3D Depth Intensity Presets (`low` / `medium` / `high`, Default: `medium`)

| Tier | Camera & Zoom (`scene_config.json`) | Optical DOF (`L1 blur_sigma`) | Best For |
| :--- | :--- | :--- | :--- |
| **`low`（低）** | `amp_x: 24`, `amp_y: 8`, `dolly_z: 36`, `yaw_deg: -0.9`, `base_zoom: 1.10` | `0.6` | Tight-framed portraits, subtle ambient drift |
| **`medium`（中 · 默认）** | `amp_x: 44`, `amp_y: 14`, `dolly_z: 68`, `yaw_deg: -1.55`, `base_zoom: 1.14` | `1.0` | Balanced cinematic 2.5D scenes (default) |
| **`high`（高）** | `amp_x: 68`, `amp_y: 22`, `dolly_z: 105`, `yaw_deg: -2.2`, `base_zoom: 1.22` | `1.5` | Dramatic anime, fantasy, and deep landscape showcases |

## 4. 6 Cinematic Camera Presets (`camera.preset` or `--camera`) & Bezier Flight Rules

| Preset | Motion Style | Loop? | Best For |
| :--- | :--- | :---: | :--- |
| **`figure8_loop`** *(default, alias `orbit`)* | Smooth 3D figure-8 lateral/vertical/dolly sway | Seamless loop | Ambient loops, social reels, wallpapers |
| **`aerial_roll`** *(aliases `roll`, `drone_roll`)* | Drone-chase banking roll (`roll_deg: 8.5`) keeping hero centered in frame while depth planes tilt & swirl around | Seamless loop | Flying characters, aerial/vortex scenes, dynamic chase shots |
| **`push_in`** *(alias `push`)* | Smooth Steadicam dolly push-in along Z with subtle arc | One-way (`ping_pong: true` or `dissolve_loop_frac: 0.12`) | Corridors, forests, atmospheric openings, focal entry |
| **`pull_out`** *(aliases `pull`, `fly_pull`)* | Cinematic reveal pulling backward from hero to wide scene (pairs cleanly with per-layer `motion.flight`) | One-way (`dissolve_loop_frac: 0.12` recommended for flying subjects!) | Establishing reveals, flying characters soaring into the sky |
| **`pan_drift`** *(aliases `pan`, `3d_pan`)* | Wide lateral 3D camera track with counter-yaw | One-way (`ping_pong: true` to loop) | Panoramas, cityscapes, layered side-scroll scenes |
| **`dolly_zoom`** *(aliases `vertigo`, `hitchcock`)* | True optical Hitchcock Vertigo (dollies far backward while telephoto-zooming in so hero `dolly_zoom_lock_z` stays constant size while background expands dramatically +45%–65%) | One-way (`ping_pong: true` to loop) | Dramatic hero focus, suspense/reveal shots, posters |

### Vision-Directed Auto-Camera Decision Matrix & Motion Rules (Avoid Robotic Motion!)
When the user does not specify a camera move, visually inspect `original_clean.png` and choose the best fit instead of blindly defaulting to `figure8_loop`:

| Visual Scene Clue | Recommended Preset | Key Safeguard |
| :--- | :--- | :--- |
| Flying / airborne character, sky vortex, dynamic chase | `aerial_roll` *(or `pull_out` + `motion.flight`)* | Keep hero centered in `aerial_roll`; use `dissolve_loop_frac: 0.12` with `motion.flight` so subject never rewinds backwards |
| Strong hero subject + grand distant sky/mountains/city | `dolly_zoom` | Set `dolly_zoom_lock_z` to hero layer's `z` |
| Deep path, tunnel, street, forest vanishing point | `push_in` | Aim steady Z-push along natural depth |
| Wide panorama, skyline, coastline | `pan_drift` | **Edge Guard**: if foreground buildings/foliage sit flush against left/right edges, cap `amp_x <= 36` + `base_zoom >= 1.22` (or choose `push_in`/`dolly_zoom`) |
| Quiet portrait, grounded feet/reflection, wallpaper loop | `figure8_loop` | Keep `amp_x` modest (`20–32`) near ground reflections |

1. **Never move the hero vertically out of frame** unless performing an intentional fly-away shot (`motion.flight`).
2. **Use `dissolve_loop_frac: 0.12` instead of `ping_pong: true` for flying/moving subjects**: prevents characters on broomsticks, birds, or vehicles from awkwardly flying backwards on rewind.
3. **True 3D Flight Arc (`motion.flight`)**: Instead of linear diagonal sliding (which feels like an elevator), use a single C∞-smooth Cubic Bezier arc with subtle outward banking (`arc_x: 0.13`, `dip_y: 0.06`), gravity-escape acceleration (`accel_exp: 1.35`), and exponential 3D depth shrinkage (`depth_mult: 3.8`, keeping physical world size constant so the subject genuinely shrinks into the distant sky/vortex):
   ```json
   "motion": {
     "flight": {
       "enabled": true,
       "start": [0.54, 0.50],
       "target": [0.45, 0.18],
       "arc_x": 0.13,
       "dip_y": 0.06,
       "accel_exp": 1.35,
       "depth_mult": 3.8,
       "bank_deg": 10.0,
       "haze_fade": 0.20
     }
   }
   ```
4. **Border-Safe Auto-Zoom**: The renderer automatically checks L1 corners (including inscribed rotated rectangles for `aerial_roll`) so zero black borders or edge-streaking ever enter frame.

## 5. Standard `scene_config.json` Template (Default: `medium`)

```json
{
  "width": 1080,
  "height": 1920,
  "fps": 60,
  "duration": 8.0,
  "focal_length": 1400.0,
  "base_zoom": 1.14,
  "vignette": 0.15,
  "output_name": "parallax_25d_60fps.mp4",
  "camera": {
    "preset": "figure8_loop",
    "amp_x": 44.0,
    "amp_y": 14.0,
    "dolly_z": 68.0,
    "yaw_deg": -1.55,
    "pitch_deg": 0.55,
    "ping_pong": false
  },
  "fx": {
    "type": "embers",
    "count": 32,
    "seed": 42
  },
  "layers": [
    { "file": "L1.png", "z": 2400, "blur_sigma": 1.0 },
    { "file": "L2.png", "z": 1500, "motion": { "bob_y": 8.0, "bob_y_freq": 2.0, "alpha_pulse": 0.12 } },
    { "file": "L3.png", "z": 960,  "motion": { "bob_y": 5.0, "rot_deg": 0.7, "rot_pivot": [0.5, 0.7] } },
    { "file": "L4.png", "z": 620 }
  ]
}
```
