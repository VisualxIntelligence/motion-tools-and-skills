# Infinigen — notes

**Source:** [princeton-vl/infinigen](https://github.com/princeton-vl/infinigen) @ `3a33ea7` (9 December 2026). BSD-3-Clause (© 2023 Princeton University). Read 27 December 2026. **Nothing copied:** it installs with uv or pip.

An optional extra, `infinigen_gpl`, holds faster GPL-2.0-or-later code. It is off unless you fetch it, and nothing below needs it.

## What it does

Builds 3D rooms, furniture, plants, terrain and materials from rules and a seed number. No AI model and no downloaded assets: every sofa is modelled by code, so nothing has to be cleared. A new seed gives a new sofa; the same seed gives the same one.

**Version 2** is a rewrite with a simple command line. Upstream calls it a **preview** (2.0.0a4): indoor materials, a limited set of objects, simple rooms. Version 1 has the outdoor scenes.

| Version 2 makes | Names |
|---|---|
| Rooms | `room_livingroom_rand`, `room_bedroom_rand`, `room_bathroom_rand`, `room_kitchen_rand`, `room_diningroom_rand` |
| Houses | `house_furnished_rand` (three to eight rooms) |
| Objects | sofas, beds, chairs, tables, desks, storage, lamps, rugs, windows, doors, baths, sinks, taps, plants, vases |
| Materials | brick, scratched metal, patterned fabric, stone, wall paint, carpet and others |

## When to use it

- **Dressing hotel and apartment interiors** (rooms, corridors seen through doors, windows lit at night) where nobody will look closely at one chair.
- **Materials** baked to textures for Blender or Unreal.
- **Many variations** of one room for look tests.
- **Not for a specific hotel's furniture,** or anything a client will compare with a catalogue: you steer it by seed, not by drawing.
- **Not for hero props.** Use [`blender-kiln`](../blender-kiln/NOTES.md) or [`mesh-pipeline`](../mesh-pipeline/NOTES.md).

## Using it

It needs **Python 3.11 and its own Blender 4.2** (`bpy==4.2.0`), so give it its own environment. It doesn't touch the Blender you work in.

```bash
uv venv --python 3.11 && uv pip install infinigen
uv run infinigen --list
uv run infinigen sofa_rand object_demo render_cycles --seed 0        # look at one
uv run infinigen bricks_rand material_sphere export_usd              # USD with the material baked to textures
```

For a whole room, upstream documents the export from Python:

```python
from infinigen2.exporters.usd import export_usd
export_usd(output_folder="outputs/export", target="usd_general")     # not the default "rtx", which is for Omniverse
```

Then run [`usd-check`](../usd-check/NOTES.md) on the result before importing it into Unreal. To bring one back into Blender with its materials and lights, upstream says to use its own `import_usd` rather than File → Import.

- **Pin the version** in a project. Names may change until 2.0 is final.
- **Heavy meshes.** These are made for training computer vision, not for real time. Use Nanite in Unreal, or simplify.

## Windows

Upstream's table is for the older installer: objects and materials are **experimental** on Windows and under WSL2, and terrain doesn't run on Windows at all. Try WSL2 first on the workstation.

**Not tested here:** nothing was installed or rendered.
