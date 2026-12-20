# bob — notes

**Source:** [Bndrwe/bob](https://github.com/Bndrwe/bob) @ `bce683c` (20 December 2026). MIT, © 2026 Andrew ([LICENSE](LICENSE)). Copied 20 December 2026. The binary is not copied: the installers download it from upstream's releases and check its SHA-256.

## What it does

**A headless 3D modeller and CPU path tracer for agents, in one 1.1 MB static Linux binary with no dependencies.** The agent writes a short `.pipe` script (shapes piped through operations, materials, lights, camera, render), runs `bob eval`, reads a compact check for every part and fixes its own mistakes before anything is rendered. Output: PNG stills, looping GIFs, Y4M video, and GLB (PBR materials, lights and camera), STL or OBJ.

| Piece | What it does |
|---|---|
| `skills/bob/SKILL.md` | The Claude Code skill: run `bob spec` first (the whole language in about 1,300 tokens), then the loop: write, `bob eval --json`, fix until every part is watertight with no warnings, one `--preview` render (400 px, under a second), then the final render and export. Light power rules of thumb in watts |
| `tools/mcp/` | `bob-mcp.py`, an MCP server in one Python file (standard library only) with four tools: `spec`, `eval`, `render` (returns the PNG to the agent, shrunk to about 512 px) and `inspect` (checks an existing STL/OBJ) |
| `tools/blender/` | `bob_import.py`, a Blender add-on: File > Import > Bob scene. Rebuilds Bob's procedural shaders (wood, marble, brick, windows, metals, glass) as editable node materials and sets up the camera, lights, sky and ground. Also runs headless and can save a packed `.blend` |
| `tools/install.sh`, `tools/install.ps1` | Installers for Linux/macOS and Windows: download the binary from the latest release, check it, save the skill to `~/.claude/skills/bob/`, put `bob-mcp.py` beside the binary and print the `claude mcp add` line. On Windows Bob runs inside WSL, with `bob` commands added on the Windows side |
| `tools/totex.py` | Converts photo textures (JPG/PNG) to the `.hdr` format Bob maps onto meshes with no UVs |
| `tools/bob_cad.py` | Reads the closed solids in a STEP file (needs OpenCascade's Python bindings, `OCP`) |
| `examples/` | 27 scenes: gear train, V8 engine, bicycle, acoustic guitar, office chair, table lamp, sneaker, teapot, camera lens, studio product shot, HDRI and physical-sky lighting, night skyline, terrain, shader showcase, photo textures (`examples/textures/fetch.sh` downloads CC0 photos first) |

**What every part reports:** watertight or not, non-manifold and boundary edges, number of pieces, genus (holes through it), volume, area, bounding box, and warnings such as "parts almost touch (gap 0.0055)", a cut that misses or an unknown material. An agent can check sizes and contact from the boxes alone, with no render.

**Modelling:** primitives, revolve, extrude, tubes along 3D paths, sweeps, lofts, thickened sheets, splines, involute spur gears, screw threads, terrain, 3D text; exact booleans; bevel, shell, subdivision, mirror, arrays, instancing; bend, twist, taper and lattice deforms. **Look:** Principled-style materials with measured metal tints, subsurface scattering, procedural shaders, photo textures, HDRI and physical skies, depth of field, bloom, AgX or ACES tone mapping, transparent PNG for compositing. **Animation:** `render(frames=48, fps=24)` reruns the script with `t` set, so `| rot(0, 0, 90 * t)` spins a part.

## When to use it

- **Product shots and turntables from a sentence**, with no Blender session: "a brass desk lamp, 5-second orbit as a looping GIF". Fast enough to iterate many times in a chat.
- **Parts for 3D printing and MAKEENA mock-ups:** brackets, gears, threaded parts, enclosures, as STL, each checked watertight before export.
- **GLB props for three.js scenes** and Remotion/HyperFrames films (Y-up glTF with PBR materials loads straight into `GLTFLoader`).
- **A first pass for Blender:** build the blockout with Bob, import with the add-on, then light and render in Cycles for the final frames.

**Pick another tool when:** you need Cycles-quality frames, simulation, rigs or an open scene to direct by hand (Blender with [`blender-mcp`](../blender-mcp/NOTES.md) and the Blender skills); a generated organic mesh from a prompt or image ([`mesh-pipeline`](../mesh-pipeline/NOTES.md) with Tripo); a parametric CAD part with a STEP file for engineers ([`mesh-pipeline`](../mesh-pipeline/NOTES.md)'s build123d script). Bob writes no STEP.

## Requirements

- **Linux x86-64** runs the binary natively (cloud agents, CI, dev containers). **Windows:** WSL (`wsl --install`), then `tools/install.ps1`. **macOS:** Docker, Colima or OrbStack. On Apple Silicon turn off Rosetta in Docker: it gives wrong bevels and hangs on cuts (upstream issue #34); the installer uses QEMU.
- Python 3.8+ for the MCP server and `totex.py` (Pillow for `totex.py`). Blender 4.0+ for the add-on (upstream tested 4.0). `ffmpeg` to turn Y4M into MP4.
- Rendering is on the CPU: a 1280 × 720 still takes from a few seconds to a couple of minutes. An experimental CUDA/OptiX build for NVIDIA cards on Windows renders a subset of scenes (not copied; see upstream `tools/optix/`).

## Using it

Install (Windows PowerShell, with WSL already set up):

```powershell
irm https://raw.githubusercontent.com/bndrwe/bob/main/tools/install.ps1 | iex
claude mcp add -s user bob -- py -3 %USERPROFILE%\.local\bin\bob-mcp.py
```

Then ask: *"With Bob, model a white ceramic mug on a walnut table in soft window light. Render 1080p and give me a GLB for Blender."* By hand:

```sh
bob spec
bob eval --json --out plate.glb --render plate.png plate.pipe
bob eval --scene --out scene.glb scene.pipe           # every part, with lights and camera
blender --python tools/blender/bob_import.py -- scene.glb
```

## Limits

- Colours are linear (as glTF), so scripts written for Sculta (the language Bob follows) look paler: raise each channel to the power 2.2.
- Not all of Sculta yet: no NURBS, unwrap, remesh, decimate, bisect, group or pivot.
- The denoiser is simple; for final frames, Blender's OIDN is better.
- Procedural shaders are computed inside Bob; other tools get only the base colour (the settings sit in the material's `extras`) unless you import with the Blender add-on.
- The speed figures in the README (up to 407× faster than Blender on its own 31-part benchmark) are upstream's and cover modelling and saving a GLB, not rendering.

## Tested here

Not tested here. The files were read, not run (no binary was downloaded).

## Changes from upstream

- **Copied**, in upstream's layout so the relative paths work: `skills/bob/`, `tools/mcp/` (README, `bob-mcp.py`), `tools/blender/` (README, `bob_import.py`), `tools/install.sh`, `tools/install.ps1`, `tools/totex.py`, `tools/bob_cad.py`, `examples/` and `.gitignore`. The README is kept as `UPSTREAM-README.md`, with links to folders we left out pointed at upstream, pinned to the commit.
- **Left out:** the binary in `dist/` (1.1 MB; download it from the releases), the Rattle source (`src/`, `proofs/`, `kernel/` and the Bazel files; it needs the Rattle toolchain to build), `bench/` (1.3 MB), the experimental GPU builds (`tools/optix/`, `tools/metal/`), `tools/reel/` (release videos), `tools/macos/`, tests and `.github/`.
- No copied file was changed.
