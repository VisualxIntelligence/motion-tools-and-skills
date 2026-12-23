# Python 2D (`numpy` + `PIL` / `cairo`), Matplotlib / Manim Reference (Adapt, Do Not Expand)

Deliver `render.py`, `render.sh` (+ `audio.py` only if the audio section is `> ~120` lines).

## `render.sh` (5–8 Lines, Exact Stream Lengths)
```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")" && mkdir -p out build
python3 audio.py   # writes build/audio.wav (or write wav before spawning ffmpeg inside render.py)
python3 render.py | ffmpeg -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 30 -i - \
  -i build/audio.wav -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k out/final.mp4
rm -r build
```
Hard-code literals (`1280x720`, `-r 30`). Never use `${W:-960}`, `FULL/DRAFT` switches, timing echoes, or muxer stream-truncation flags (`N_FRAMES` and `build/audio.wav` samples must match `DUR` exactly). Parallel CPU segments: `for i in {0..7}; do python3 render.py "$i" 8 & done; wait` + deterministic concat.

## `render.py` (Single File)
```python
import sys, functools, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, DUR = 1280, 720, 30, 24
N_FRAMES = int(round(DUR * FPS)); rng = np.random.default_rng(7)
ease = lambda x: x * x * (3 - 2 * x); lerp = lambda a, b, u: a + (b - a) * u
@functools.lru_cache(None)
def font(sz): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', sz)
SHOTS = [(0, 4, draw_title), (4, 14, draw_act1), (14, 21, draw_act2), (21, 24, draw_end)]
def frame(t):
    im = Image.new('RGB', (W, H), (12, 14, 24)); d = ImageDraw.Draw(im)
    for t0, t1, fn in SHOTS:
        if t0 <= t < t1: fn(d, t, (t - t0) / (t1 - t0))
    return im
for i in range(N_FRAMES):
    sys.stdout.buffer.write(frame(i / FPS).tobytes())
    if (i + 1) % 180 == 0: print(f'frame {i+1}/{N_FRAMES}', file=sys.stderr)
```
- **Matplotlib / Manim**: Pre-create figure/artists once and update via `set_data` (never recreate subplots per frame); keep one Manim `Scene` iterating over a beat table.

| Verbose Pattern (Avoid) | Token-Compact Equivalent (Prefer) |
|---|---|
| `scene1.py`, `scene2.py`, `scene3.py` | One `render.py` + `SHOTS` table |
| `if args.preview: W, H = 480, 270` | `W, H = 1280, 720` |
| `def main(): parser = argparse.ArgumentParser()...` | Module-level literals and direct render loop |
