# Browser / JS (`Three.js` WebGL) Reference (Adapt, Do Not Expand)

Deliver `render.sh`, `capture.cjs`, `scene.js`, `audio.py`. Import installed `three`/`playwright-core`; zero `node_modules/`, lockfiles, UI controls, or vendored `three.min.js`.
Setup probe (1 call): `node -e "require('playwright-core');require.resolve('three')" && which chromium google-chrome msedge ffmpeg; python3 -c "import numpy,scipy"`.

## `render.sh`
```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")" && mkdir -p out build
python3 audio.py   # writes build/audio.wav
node capture.cjs build/silent.mp4
ffmpeg -v error -y -i build/silent.mp4 -i build/audio.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -movflags +faststart out/final.mp4
rm -r build
```
No muxer stream-truncation flags: frames and `build/audio.wav` samples must match `DUR` exactly.

## `capture.cjs`: Copy It, Never Retype It
One call, from the folder that holds this skill's `SKILL.md` (if `cp` cannot reach it, read `assets/capture.cjs` through the skill and write it out unchanged):
`cp <skill folder>/assets/capture.cjs . && sed -i '4s/.*/const W=1920,H=1080,FPS=60,DUR=24,N=Math.round(FPS*DUR)/' capture.cjs` (the brief's numbers).
Line 4 is its only brief-dependent line. Keep the rest byte-identical and do not read it unless it fails; it is outside the dead-code and no-switch checks. What it does:
- Serves `scene.js`, `three` and `three/addons/` through an importmap on loopback; launches the first of `chromium`, `google-chrome`, `msedge` on `PATH` (else Playwright's own browser), headless with Vulkan ANGLE.
- Calls `window.initFilm(W,H)`, then per frame `draw(t)` + `gl.readPixels` and POSTs the frame as `new Blob([b])` from 2 ping-pong buffers, with `--js-flags=--expose-gc` and `gc()` every 16 frames (~25 ms/frame at 1080p on a GPU; raw `Uint8Array` bodies are ~12× slower, un-collected Blobs die with `ERR_BLOB_OUT_OF_MEMORY`).
- Pipes straight into `ffmpeg` (`libx264 -preset fast -crf 15`, BT.709) and prints one `stderr` line per 180 frames. A short frame, WebGL error, page or console error, or `ffmpeg` failure stops it at once with a non-zero exit.
- Full render: `node capture.cjs out.mp4`. Preview: `node capture.cjs DIR 1 7 13 19 23` writes half-size `DIR/f01.jpg ...` at those seconds (no `sed` patching).
- It needs a WebGL scene and installed `three`. A 2D-canvas film writes its own driver with the same transport (Blob bodies, `gc()`, straight `ffmpeg` pipe, timestamp preview).

## `scene.js`
- Export `window.initFilm = async (W, H) => ({ draw(t){...}, gl })` (`gl` = the renderer's `getContext()`). Size everything from the passed `W`, `H` (preview passes half size); `draw(t)` must depend on `t` alone (preview jumps between seconds), built from the `SHOTS` table.
- Idioms: `const {sin, cos, PI} = Math, S = {}`; struct-of-arrays fields `const L = (s, A = Float32Array) => s.split(' ').map(k => (S[k] = new A(N)))`.
- Always set `postQuad.frustumCulled = false` on fullscreen post-process planes (avoids black frames on camera turns).

## Contact-Sheet Commands
- Look-dev sheet (1 call): `T=$(mktemp -d) && node capture.cjs $T 1 5 9 13 19 23 && ffmpeg -v error -y -framerate 1 -i $T/f%02d.jpg -vf scale=480:-2,tile=3x2 -frames:v 1 -q:v 2 $T/sheet.jpg && echo $T/sheet.jpg`
- Final QA sheet (same call as `ffprobe`; frame numbers = second × `FPS`): `ffmpeg -v error -y -i out/final.mp4 -vf "select='eq(n,60)+eq(n,420)+eq(n,780)+eq(n,1140)+eq(n,1380)',scale=512:-2,tile=5x1" -vsync vfr -frames:v 1 -q:v 2 $T/qa.jpg`
