# `moderngl` / Headless OpenGL + `GLSL` Reference (Adapt, Do Not Expand)

Deliver `render.py` (+ `scene.frag` with `#define SCENE` variants), `render.sh` (+ `audio.py` only if the audio section is `> ~120` lines).

```python
import sys, moderngl, numpy as np
ctx = moderngl.create_standalone_context(); W, H, FPS, DUR = 1280, 720, 30, 24
N_FRAMES = int(round(DUR * FPS))
fbo = ctx.simple_framebuffer((W, H)); fbo.use()
quad = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], dtype='f4'))
VS = '#version 330\nin vec2 p;void main(){gl_Position=vec4(p,0,1);}'
COMMON = open('scene.frag').read()
def fsq(**defs):
    hdr = '#version 330\n' + ''.join(f'#define {k} {v}\n' for k, v in defs.items())
    pr = ctx.program(vertex_shader=VS, fragment_shader=hdr + COMMON)
    return pr, ctx.simple_vertex_array(pr, quad, 'p')
PASSES = [fsq(SCENE=i) for i in range(1, 4)]
def U(pr, **kw):
    for k, v in kw.items():
        if k in pr: pr[k].value = v
```
Use one `scene.frag` (`#if SCENE == 1 ... #elif SCENE == 2`), zero `uDebug` branches. Pipe `fbo.read(components=3)` to `sys.stdout.buffer` and print one `stderr` progress line every 180 frames.

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")" && mkdir -p out build
python3 render.py | ffmpeg -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 30 -i - \
  -i build/audio.wav -vf vflip -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k out/final.mp4
rm -r build
```
`render.py` writes `build/audio.wav` before its first frame. Hard-code literals; no muxer stream-truncation flags (`N_FRAMES` and audio samples must match `DUR` exactly).

| Verbose Pattern (Avoid) | Token-Compact Equivalent (Prefer) |
|---|---|
| `scene1.py`, `scene2.py`, `scene3.py` | One `render.py` + `SHOTS` table / `#define SCENE` |
| `prA=prog(..); vaoA=vao(prA); prB=...` | `PASSES = [fsq(SCENE=i) for i in range(1, 4)]` |
