# Bob

**A 3D modeling, lighting and rendering engine for AI agents.** One 1.11 MB file, no dependencies.

> **Bob is built for AI agents.** You tell your agent what you want; it writes a short Bob script,
> reads the checks Bob sends back, fixes its own mistakes and hands you the model, picture or video.
> To edit by hand, open Bob's files in Blender or any 3D tool.

**[Download the latest release](https://github.com/bndrwe/bob/releases/latest)** or [install in one
line](#how-to-use-it). If you want to support future work on Bob,
[buy me a coffee](https://buymeacoffee.com/bndrw88).

- **Small:** one static binary of 1,105,392 bytes, no dependencies.
- **Fast:** on Bob's 31-part benchmark set, up to 407x faster than Blender (192x on average) and
  up to 4.3x faster than Sculta (1.9x on average) ([numbers and limits](#benchmarks)).
- **Photoreal:** a CPU path tracer with HDRI and physical skies, real metals, glass, subsurface
  scattering, photo textures, depth of field and lens effects.
- **Made for agents:** the core language fits on one screen (`bob spec`, about 1,300 tokens), and
  every part comes back with compact checks an agent can read (closed solid, holes, volume, size,
  parts that almost touch), so it can see and fix its own mistakes. Errors give the line, the
  column and the fix, and `--preview` checks a scene without a full render. Since 0.1.7 an agent
  reads about 43% fewer tokens learning Bob and checking its work. Works from the shell or as an
  [MCP server](tools/mcp/README.md).

![Bob against Sculta and Blender](https://raw.githubusercontent.com/bndrwe/bob/bce683c/bench/results/figures/summary.png)

## How to use it

You don't need to learn Bob. Your agent does.

**1. Install it.** Paste this to your coding agent (Claude Code, Codex, Cursor, or any agent with a
shell):

```
Install Bob from github.com/bndrwe/bob by running its installer: tools/install.sh on Linux or
macOS, tools/install.ps1 in PowerShell on Windows. Then run `bob spec` to learn the language.
```

It runs natively on Linux and in cloud agents, and on macOS and Windows through Docker or WSL. Using Claude Desktop, Cursor
or another MCP app? The installer also sets up Bob's [MCP server](tools/mcp/README.md) and prints
the line to add.

**2. Ask for what you want, in plain words.**

> A white ceramic coffee mug on a walnut table, soft morning light from a window. Render it at
> 1080p and give me a GLB I can open in Blender.

> A wall bracket for a 25 mm pipe with two screw holes, as an STL I can 3D print.

> A 5 second camera orbit around a brass desk lamp, as a looping GIF.

**3. Your agent builds it with Bob.** It writes a few lines of Bob script and runs it. Bob builds
each part, usually in milliseconds, and reports back on each one: is it a closed solid, how many pieces,
how many holes, its volume and size, and whether two parts almost touch without being joined.
That last one catches mistakes a person would only notice in the picture:

```
warning: parts "mug" and "handle" almost touch (gap 0.0055); join them with add() or move one
- mug: V=128 F=98 WT=ok NM=0 B=0 g=0 vol=0.167 bbox=[-0.40,-0.40,0.00]..[0.40,0.40,1.00]
- handle: V=300 F=290 WT=ok NM=0 B=0 g=0 vol=0.005 bbox=[0.41,-0.05,0.20]..[0.64,0.05,0.80]
```

The agent reads that, attaches the handle, and runs it again:

```
- mug: V=422 F=400 WT=ok NM=0 B=0 g=1 vol=0.172 bbox=[-0.40,-0.40,0.00]..[0.62,0.40,1.00]
```

One solid part with one hole through it (`g=1`, the handle loop). Then Bob renders the scene.

**4. Get your files.** Pictures as PNG, animations as GIF or video, and models as GLB, STL or OBJ
for Blender, a 3D printer, a game engine or a web page.

**5. Change it by asking.** "Make the mug blue and the handle thicker." The agent edits the script
and Bob rebuilds it, usually in well under a second. To edit by hand, open the GLB in Blender; Bob's add-on
brings in its materials, camera and lights ([details](#using-bobs-files-in-other-tools)).

<details>
<summary><b>Install it yourself</b></summary>

On Linux or macOS:

```sh
curl -fsSL https://raw.githubusercontent.com/bndrwe/bob/main/tools/install.sh | sh
```

On Windows, in PowerShell:

```powershell
irm https://raw.githubusercontent.com/bndrwe/bob/main/tools/install.ps1 | iex
```

Bob is a 64-bit Linux program (its compiler, Rattle, only targets x86-64 Linux), which is where
most agents run anyway: cloud agents, CI and dev containers run it natively. On a Mac the installer
runs it through Docker (Docker Desktop, OrbStack or Colima), on Windows through WSL, so `bob`
works the same everywhere. On Apple Silicon the installer runs it under QEMU inside Docker,
because Docker's default Rosetta emulation gives wrong results for Bob
([#34](https://github.com/bndrwe/bob/issues/34)). The installers also save `skills/bob/SKILL.md` as a Claude Code skill;
for other agents, put it wherever the agent reads its instructions.

To download the binary by hand, take it from the
[latest release](https://github.com/bndrwe/bob/releases/latest). Each new binary on `main` is
kept in [`dist/`](https://github.com/bndrwe/bob/blob/bce683c/dist) and published as a release automatically.

```sh
curl -LO https://github.com/bndrwe/bob/releases/latest/download/bob-linux-x86_64
curl -LO https://github.com/bndrwe/bob/releases/latest/download/SHA256SUMS
sha256sum -c SHA256SUMS && chmod +x bob-linux-x86_64
```

</details>

<details>
<summary><b>Write a script yourself</b></summary>

`plate.pipe`:

```
plate = box(4.0, 2.0, 0.4)
  | bevel(vertical, 0.3, segs=6)
  | cut(cyl(0.5, 0.6, segs=64))
  | cut(cyl(0.25, 0.6, segs=48), at=[(1.4,0.5,0),(-1.4,0.5,0),(1.4,-0.5,0),(-1.4,-0.5,0)])
  | mat("steel", metallic=1, roughness=0.3)
light("area", at=(-3,-4,5), look=(0,0,0), power=900, size=3)
camera((4.2,-5.0,3.4), (0,0,0), fov=34)
render(size=(1280,720), spp=64)
```

```sh
bob eval --json --out plate.glb --render plate.png plate.pipe
bob spec        # the language; bob spec all for every topic
```

More scenes are in [examples/](examples).

</details>

## What it does

- **Modeling:** boxes, cylinders, cones, spheres, tori, revolve, extrude, tubes, terrain,
  involute spur gears and screw threads, with sweeps along 3D paths, lofts through cross-sections,
  thickened sheets and spline and Bezier curves for organic parts, bend, twist, taper, curve and
  lattice deforms, instanced copies and 3D text. Union, cut and intersect with exact local booleans and a BSP
  fallback. Bevel, shell, solidify, subdivision surface, mirror, array and radial copies.
- **Checks:** every part reports watertightness, non-manifold and boundary edges, shell count,
  genus, volume, area and bounding box, and where a leak or a stray piece is, so an agent can see
  its own mistakes and fix them.
- **Materials:** a Principled-style BSDF (metal, roughness, glass, clearcoat, sheen, emission) with
  energy-conserving rough metals, measured metal edge tints, brushed metal and subsurface
  scattering for porcelain, marble and wax. Procedural shaders
  (wood and floor planks, marble, brick, noise, voronoi, water ripples, wear and dirt, and more)
  and photo textures mapped onto any mesh with no UVs (`tools/totex.py` converts photos).
- **Light and rendering:** point, spot, area and sun lights, HDRI and physical skies. A path tracer
  with a BVH and denoiser on every core, depth of field, bloom, lens effects and AgX or ACES tone
  mapping. `render(transparent=true)` writes an RGBA PNG for compositing: no ground or sky
  backdrop, while the sky still lights the model. Experimental GPU builds, [CUDA/OptiX](https://github.com/bndrwe/bob/blob/bce683c/tools/optix/README.md) for NVIDIA cards on
  Windows and [Metal](https://github.com/bndrwe/bob/blob/bce683c/tools/metal/README.md) for Apple Silicon, render a subset of scenes.
- **Animation:** anything can move; Bob writes PNG frames, a looping GIF or a Y4M video
  ([below](#animation)).
- **Export:** GLB with PBR materials, lights and camera, plus STL and OBJ.

The language follows Sculta-Pipe (Sculta was formerly Forma), and Sculta scripts that use only
operations and options Bob has run unchanged, though colours differ (see [Limits](#limits)).

## Animation

Anything can move: `render(frames=48, fps=24)` reruns the script for every frame with `t`
(seconds) and `frame` set, so `| rot(0, 0, 90 * t)` spins a part. `--render clip.gif` writes a
looping GIF, `clip.y4m` a video (`ffmpeg -i clip.y4m clip.mp4`) and `f.png` numbered frames
(`bob spec anim`).

## Using Bob's files in other tools

- **Blender, three.js, Unity, Unreal, Godot:** use GLB. It carries meshes, PBR materials, lights
  and the camera. In Blender: File > Import > glTF.
- **3D printing and slicers:** use STL.
- **Everything else:** OBJ.

`--out` saves only the last part of a script, since earlier parts are usually build steps. Add
`--scene` to save every part:

```sh
bob eval --scene --out scene.glb scene.pipe
```

Procedural shaders (wood, marble, windows and so on) are computed inside Bob, so other tools get
their base colour, with the shader's settings stored in the material's `extras`. For Blender,
the add-on `tools/blender/bob_import.py` rebuilds those shaders as editable node materials and
sets up Bob's camera, lights, sky and ground. Install it with Edit > Preferences > Add-ons >
Install, then use File > Import > Bob scene on a `--scene` GLB or a `.pipe`.
You can also [save a packed `.blend` file in the background](tools/blender/README.md#save-an-editable-file)
and set each part's origin to its centre or base.

## Benchmarks

32 test parts in `bench/tasks`, 5 runs each on a shared 4-core machine. Each figure is a geometric
mean over 31 parts; the chess pawn is left out because Blender's script for it uses no boolean, so
it is not the same job. Every engine starts, builds the part and saves a GLB. Measured with Bob
0.1.7.

| | Bob | Sculta 0.4.8 | Blender 4.0.2 |
|---|---|---|---|
| Whole run (start, build, save GLB) | 3.20 ms | 6.22 ms (1.9x slower) | 614 ms (192x slower) |
| Modeling step only | 1.12 ms | 2.39 ms (2.1x slower) | 28.9 ms (26x slower) |
| Peak memory | 1.90 MB | 6.20 MB (3.3x more) | 219 MB (115x more) |
| Cold start | 0.95 ms | 1.67 ms | 413 ms |
| Program size | 1.08 MB | 4.06 MB | 149 MB, plus 467 MB of libraries |
| Script size (words and symbols) | 70 | 70 (same script) | 719 with the bpy helpers it needs |
| Closed solids | 32 of 32 | 32 of 32 | 32 of 32 |

Bob is faster than Sculta on all 31 parts (1.28x to 4.3x) and faster than Blender on every part's
whole run (70x to 407x). The machine is shared, so single-part ratios carry some noise. These are
Bob's own test parts, small and quick to build, so Blender's startup time dominates its numbers; on
a large scene (Shanghai, 62 meshes) an earlier Bob built it about 7x faster than Blender.

Outside this set, an outside test of 2,919 Sculta models on Bob 0.1.5 found Bob used less CPU time
than Sculta on 69% of the models that built, but a few very slow ones made its total about 3x
Sculta's; the three they checked were slow bevels on outlines with holes, fixed in 0.1.6. On a
400-point outline Bob now bevels in about 0.02 s (Sculta about 0.04 s), runs `bevel(all)` in about
0.05 s (Sculta 0.02 s) and bevels its top rim with a hole cut through it in about 0.06 s (Sculta
0.02 s). Full method and per-part tables: [bench/results/BLENDER.md](https://github.com/bndrwe/bob/blob/bce683c/bench/results/BLENDER.md).
Charts: [bench/results/figures/benchmarks.pdf](https://github.com/bndrwe/bob/blob/bce683c/bench/results/figures/benchmarks.pdf).

To run them: `python3 bench/compare.py` checks and times every part against Sculta,
`python3 bench/blender_bench.py` adds Blender, and `bench/tests.sh` runs the regression suite.
Prerequisites are in [bench/README.md](https://github.com/bndrwe/bob/blob/bce683c/bench/README.md).

## Limits

- **The release binary renders on the CPU.** A 1280x720 still takes from a few seconds to a
  couple of minutes depending on the scene and machine. Two experimental GPU renderers can be
  built separately and support a subset of scenes: [Metal on Apple Silicon](https://github.com/bndrwe/bob/blob/bce683c/tools/metal/README.md)
  and [CUDA/OptiX on Windows with an NVIDIA card](https://github.com/bndrwe/bob/blob/bce683c/tools/optix/README.md).
- **Linux binary:** Bob is a 64-bit Linux program. macOS and Windows run it through Docker or WSL.
  On Apple Silicon, Rosetta emulation gives wrong bevels and hangs on cuts
  ([#34](https://github.com/bndrwe/bob/issues/34)), so the installer uses QEMU; if you set up
  Docker yourself, turn off "Use Rosetta" in Docker Desktop.
- **Not all of Sculta:** no `nurbs`, `unwrap`, `remesh`, `decimate`, `bisect`, `group` or `pivot`
  yet. On Sculta's own scripts, docs and tests, 652 of 719 give the same result in Bob (`bench/compat.py`).
  Unknown options are errors, so a Sculta script using an option Bob lacks stops with a message.
  Bob reads colours as linear values (as glTF does), while Sculta reads them as sRGB, so a Sculta
  script's colours look paler in Bob; raise each channel to the power 2.2 to match.
- **Denoising:** Bob's denoiser is simple; for final frames Blender's OIDN denoiser is likely
  better.

## Building

Bob is written in [Rattle](https://github.com/anthropics/rattle), Anthropic's verified systems
language. Every source file is `.rt`.

- `src/*.rt`: the modeller, booleans, exporters and path tracer. Only `cli.rt` does IO; every other
  module is confined. `bazel build //:bob_proved` proves every operator, index, cast and float
  operation safe. Where a bound depends on the input, `src/at.rt` and `src/conv.rt` check it at
  run time and panic, as Rust would.
- `kernel/`: Rattle with proved contracts for the closed-solid check and the GLB container. See
  [kernel/README.md](https://github.com/bndrwe/bob/blob/bce683c/kernel/README.md).

```sh
ln -s /path/to/rattle third_party/rattle   # a checkout of anthropics/rattle, with build/rattle bootstrapped
bazel build //:bob                         # optimized, proofs skipped
bazel build //:bob_with_symbols            # with function names, for profilers
bazel build //:bob_proved                  # proves the kernel's contracts and the whole program safe
```

## License

MIT. See [LICENSE](LICENSE).
