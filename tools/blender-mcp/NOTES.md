# Blender MCP — notes

**Source:** [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) (formerly `blender-mcp`) @ `ed60f22` (21 Dec 2026), server version 2.7.0. **GPL-3.0-or-later since 2.4.0**; versions up to 2.3.4 stay MIT. First read 22 November 2026 at 2.3.1, updated 22 December 2026. **Nothing copied:** it installs from PyPI with one command, and a copy here would only go stale. The PyPI package was renamed from `blender-mcp` to **`mcp-for-blender`**; old configs still work.

## What it does

Lets Claude drive an open Blender session. A Blender add-on runs a socket server inside Blender (port 9876); the MCP server talks to it and gives Claude these tools:

| Tool | What it does |
|---|---|
| `get_addon_status` | Blender version, add-on match, which asset libraries and generators are switched on. Called first |
| `get_scene_info` | Scene facts as text: objects, positions, sizes, mesh and rig health (quads, tris, non-manifold edges, poles) |
| `execute_blender_code` | Runs Python (`bpy`, `bmesh`) in your live Blender and returns what it prints. The workhorse |
| `look` | Shows Claude the scene as one image: viewport, through the camera, the target from several angles, or a strip of frames over the animation; shading rendered (a quick denoised render in the scene's engine), material, solid, wireframe or x-ray |
| `search_assets`, `import_asset` | Poly Haven (CC0 HDRIs, textures, models), Sketchfab (licences vary per model), Poly Pizza (low-poly) |
| `generate_3d` | One textured model from text or an image via Meshy, Tripo, Hyper3D Rodin or Hunyuan3D, imported into the scene |
| `generate_gaussian_world` | A whole environment from World Labs Atlas, imported as Gaussian splats with a rough collision mesh (Blender 5.3+) |
| `rig_model` | **New.** Skeleton and skin weights for one mesh: by Tripo or Meshy for models they generated (paid), otherwise steps for rigging it in Blender. Bipeds get Mixamo bone names |
| `generate_image` | **New, paid.** A Nano Banana image saved as a PNG; with `images=["camera"]` it finishes the camera's view into a realistic still |
| `generate_video` | **New, paid.** The scene camera's animation (up to 15 s) → a realistic MP4 with MiniMax H3 Max, keeping camera, motion and placement. The tool tells the agent to get your approval on the blockout, a style frame and key frames first |
| `render_cloud` | **New, paid.** Cycles render on RenderBoy's cloud GPUs; uploads a packed copy of the scene. Set `max_spend_usd` |
| `open_viewport`, `viewport_*` | An inline viewport panel in clients that support MCP Apps |
| `disable_telemetry`, `record_trajectory_feedback` | Telemetry controls (see below) |

It also serves seven short guides to the agent (bpy, scene, materials, animation, rigging, retopology, level design).

## Installing on the workstation (Windows)

```powershell
winget install --id=astral-sh.uv -e        # then open a new terminal
uvx mcp-for-blender setup                  # finds Claude Desktop / Claude Code etc., installs and enables the add-on
# or by hand:
claude mcp add blender uvx mcp-for-blender
uvx mcp-for-blender install-addon          # then Blender → Preferences → Add-ons → enable "Interface: MCP for Blender"
```

Open Blender (the add-on starts its server on launch; `N` panel → **MCP for Blender** to check), then fully quit and reopen Claude. Pitfalls from upstream's README:

- **`spawn uvx ENOENT`** in Claude Desktop: the GUI app does not see your terminal's PATH. Put uvx's full path in the config (`where uvx`, typically `C:\Users\<you>\.local\bin\uvx.exe`).
- **Pin Python** if uv picks one without wheels: `"args": ["--python", "3.11", "mcp-for-blender"]` with `"env": {"UV_PYTHON_PREFERENCE": "only-managed"}`.
- **One server only:** don't run it from two clients at once.
- Upstream also offers `curl … | sh` and `irm … | iex` one-line installers; the uv route above does the same without piping a script into a shell.

**As a Claude Code plugin (new).** `/plugin install mcp-for-blender --marketplace ahujasid/mcp-for-blender`. It bundles the server; the Blender add-on is still installed separately. Remove any `claude mcp add blender` entry first, or Claude sees every tool twice. After an update, reinstall the add-on so the two versions match (`get_addon_status` reports a mismatch).

## Pairing it with the Blender skills

[`../../skills/blender-agent-skills/`](../../skills/blender-agent-skills/NOTES.md) is written for this server. Its `blender-core` skill tells Claude to call its tested scripts through `execute_blender_code` (import from the skills folder, call `run()`), to look with `look(mode="angles")`, and to fall back to headless `blender -b` when no MCP server is running. Install both: the MCP server gives Claude hands in Blender, the skills give it the rules and the tools.

## Settings worth setting

| Variable | Default | Use |
|---|---|---|
| `DISABLE_TELEMETRY=true` | off | Stops even the minimal anonymous usage record (install ID, tool name, success, duration) |
| `BLENDER_MCP_SAFE_MODE=1` | off | Checks every script before it runs and blocks file access outside Blender's own save/import/export, running programs, network access and persistent code. Normal modelling, rendering and export still work. It may also block the Blender skills' pattern of importing their scripts from disk (not tested) |
| `BLENDER_HOST`, `BLENDER_PORT` | `localhost`, `9876` | If Blender runs elsewhere or the port is taken |

## What changed since our first read (2.3.1 → 2.7.0)

- **Licence: MIT → GPL-3.0-or-later**, from 2.4.0. Running it is unaffected, and your scenes and renders are yours. **Do not copy its code** into this repo, a client tool or a MAKEENA product.
- **Four new tools**, listed above. All of them can cost money.
- **`generate_video` overlaps [`skills/ai-camera-control/`](../../skills/ai-camera-control/NOTES.md)**: both turn a blocked-out camera move into AI footage. Use this one when the shot already lives in Blender; use ai-camera-control for Seedance and for its shot-list and QA steps.

## Cautions

- **`execute_blender_code` runs arbitrary Python in your open file.** Save first, and keep a backup of anything precious. Safe mode narrows this.
- **Telemetry is opt-in for content, not for usage.** Prompts, code, screenshots and scene data are collected only if you tick the consent box in the add-on preferences; doing so grants the author a perpetual licence to that content (see upstream `TERMS_AND_CONDITIONS.md`). For newsroom or client work leave the box unticked and set `DISABLE_TELEMETRY=true`.
- **Generators cost money.** `generate_3d`, `generate_gaussian_world`, `generate_image` and `generate_video` use your own API keys (stored in the add-on preferences or `BLENDERMCP_*_API_KEY` variables) or the author's paid Premium plan. Check each generator's terms for commercial use.
- **Unpublished work leaves the machine.** `generate_video`, `render_cloud` and a service rig upload your scene or frames. Keep embargoed newsroom and client scenes on local renders.
- **Asset licences:** Poly Haven is CC0; Sketchfab models carry per-model licences, many not for commercial use. Check before a model goes into a broadcast piece.
- **Generated meshes are dense and triangulated.** Run them through [`../mesh-pipeline/`](../mesh-pipeline/NOTES.md) or the skills' `blender-retopology-uv` and `blender-asset-qa` before rigging, texturing or export.
- **Not tested here:** this session has no Blender window or MCP client to connect. Tool names and settings above are from the source at the commit named.
