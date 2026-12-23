# Pure C++17 + `ffmpeg` Reference (Adapt, Do Not Expand)

Deliver `render.cpp`, `render.sh`. One `render.cpp` writes `build/audio.wav` first, then streams raw `rgb24` frames to `stdout` and prints one `stderr` progress line every 180 frames.

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")" && mkdir -p out build
g++ -O3 -std=c++17 render.cpp -o build/render
build/render | ffmpeg -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 30 -i - \
  -i build/audio.wav -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k out/final.mp4
rm -r build
```
Hard-code literals (`1280x720`, `-r 30`); no muxer stream-truncation flags (`N_FRAMES` and audio samples must match `DUR` exactly).
