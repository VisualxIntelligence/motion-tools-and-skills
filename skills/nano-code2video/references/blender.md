# Blender (`bpy`) Reference (Adapt, Do Not Expand)

Deliver `scene.py` (all shots & cameras), `render.sh` (+ `audio.py` if audio is needed). Omit unused UI workspaces and extra helper scripts.

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")" && mkdir -p out build
python3 audio.py   # writes build/audio.wav
blender -b -P scene.py -a   # scene.py sets the output path to build/f####.png
ffmpeg -y -framerate 30 -i build/f%04d.png -i build/audio.wav \
  -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k out/final.mp4
rm -r build
```
Hard-code literals; no muxer stream-truncation flags (frames and audio samples must match `DUR` exactly). Look-dev keyframes: replace `-a` with `-f 30 -f 150 ...` in a one-off command (no committed switch).

```python
import bpy
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = 1280, 720, 30
sc.frame_start, sc.frame_end = 1, int(round(DUR * 30))
def add(kind, loc, mat, **kw): ...               # one factory per primitive family + shared node helper
SHOTS = [(f0, f1, cam_pos, cam_target), ...]     # keyframe camera moves in one loop
PROPS = [(x, y, z, scale), ...]                  # place repeated geometry via tuple table + loop
```
