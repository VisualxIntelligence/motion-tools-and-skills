# usd-check — notes

**Our own script (MIT), written and tested 27 December 2026.** It uses OpenUSD's Python package, `usd-core` 26.11 ([PixarAnimationStudios/OpenUSD](https://github.com/PixarAnimationStudios/OpenUSD) @ `c906570`, Tomorrow Open Source Technology License 1.0). Nothing from OpenUSD is copied.

## What it does

USD is the file format that carries a whole shot (buildings, cameras, lights, materials, animation) between Blender, Unreal and Houdini. When a hand-off goes wrong it is nearly always one of a few dull things, and each costs an hour in the viewport. This checks them in a second and prints PASS, WARN or FAIL.

| Checks | Catches |
|---|---|
| Missing files, broken links | A texture or a referenced file left on another machine |
| Full paths | `C:\Users\…` inside a file someone else has to open |
| Units and up axis, and the size in metres | A tower 40 cm tall; a scene lying on its side |
| Frame rate and frame range | 24 against 25 fps; a shot cut short; keys outside the range |
| Lens and sensor in real millimetres | A 35 mm lens arriving as 3,500 mm |
| No default prim, no camera, empty meshes, meshes without a material | What the next app would load as nothing, or as grey |
| `--against` a second file | Whether it is still the same shot: size, length, mesh count, lens, and how far the camera has moved in centimetres |
| `--validators` | The 30 rules that ship with OpenUSD |

## Using it

```bash
pip install usd-core
python usd_check.py shot.usdc                                                       # what is in here?
python usd_check.py shot.usdc --fps 25 --frames 1-200 --lens 35 --size 20-400       # is it what I asked for?
python usd_check.py from_blender.usdc --against from_unreal.usda                    # did it survive the trip?
```

It exits 1 on any FAIL, so it can stop a build, and never changes the file. `--size` is the longest side of the whole scene in metres, ground plane and sky dome included.

**The lens trap.** USD stores lens and sensor in tenths of a scene unit, not in millimetres. In a scene in metres a 35 mm lens is written `0.35`; in centimetres it is written `35`. Both are right. A script that writes `35` into a metre scene has made a 3,500 mm lens, and the report says so.

## Where it fits

- **Before** importing a Blender shot into Unreal, and again on what Unreal exports.
- **After** [`infinigen`](../infinigen/NOTES.md), whose rooms come out as USD.
- [`blender-agent-skills`](../../skills/blender-agent-skills/NOTES.md)' `blender-export-pipelines` writes the file; this reads it back.

## Tested here

Linux, 27 December 2026.

- `python selftest.py`: a good shot passes, fourteen faults are each named, and the same shot in centimetres or Y-up compares as identical.
- Real round trips through Blender 5.3.1, from metres, centimetres and Y-up: lens, size, length and camera position all survive, 0.0 cm apart.

**Not tested:** a file exported by Unreal, files with heavy instancing or point clouds, Windows (a Windows build of `usd-core` exists). The pip package has no `usdview` or `usdcat`; those need a full OpenUSD build.
