# motion-proof — notes

**Our own script (MIT), written and tested 25 December 2026.** The idea of proving a loop with a handful of numbers comes from seeco's X article on Opus 5.6 ([@seeconvm, 22 December 2026](https://x.com/seeconvm/status/2135124526451294633)). The code, the sample film and three of the checks are ours; nothing is copied.

## What it does

An agent judges motion from still frames, and stills hide motion faults. This renders every frame of a code-made film, measures the motion, and prints PASS or FAIL with the number and the time to look at. Then it makes a contact sheet, because the numbers miss things too.

| Check | Fails when | Typical cause |
|---|---|---|
| Longest freeze | nothing changes for more than 0.4 s (`--holds` for planned ones) | a gap between two moves; a clamp in the wrong unit |
| Worst pop | one step is 4× the steps around it | a shape swapped for another that doesn't match; a one-frame glitch |
| Biggest step | never fails: it names the frame | the first place to look |
| Empty frames | a frame is only background | the film starts before its subject does |
| Picture to frame edge | closer than `--margin` pixels | an overshoot nobody planned |
| Seam | last frame to first is a bigger step than the steps beside it | a loop that doesn't close |
| Drawn cold vs in order | a frame drawn first on a fresh page differs by even one pixel | state leaking between frames (line caps, alpha, transforms) |

## Using it

```bash
pip install playwright numpy pillow && playwright install chromium      # ffmpeg on the PATH
python motion_proof.py loop.html --margin 60                            # a loop
python motion_proof.py film.html --no-loop --cuts 2.5,7.0 --holds 3-4.2 # a film with cuts and a planned hold
python motion_proof.py page.html --call seek --dur 12 --fps 30          # a GSAP or HyperFrames-style page
```

It writes `film.mp4`, `sheet.png` and `report.json` to `proof/`, and exits 1 if anything fails, so it can gate a build.

**The page contract:** `window.renderAt(t)` draws the moment `t`, in seconds. It is the same function [`../headless-render/`](../headless-render/NOTES.md) calls. `window.DUR` and `window.FPS` are optional. One-canvas pages are read straight from the canvas; pages with HTML are screenshotted.

- `--margin` compares each frame with the colour of its corners. Leave it off for films with a full-frame picture or a gradient background. The empty-frame check uses the same comparison.
- WebGL on a GPU: pass the browser flags, for example `--flags=--use-angle=d3d11` on Windows.
- Heavy 3D may not be pixel-identical between two GPU runs. Read the "cold" number: 1 or 2 is rounding, 40 is a leak.

## The sample

`example/loop.html` is a six-second loop with one amber shape and no cuts or fades: a drop lands, splits into sound bars, topples into lines of a page, is pinched into a map pin, stabs the ground and bounces back up. Open it in a browser to watch it. It is written the way the brief in [`docs/guides/opus-5-6-motion/`](../../docs/guides/opus-5-6-motion/NOTES.md) asks: one table of times, closed-form springs, a clean canvas at the top of each frame.

`selftest.py` breaks that loop six ways (`?fault=freeze`, `pop`, `empty`, `margin`, `seam`, `leak`) and checks that the right test catches each one. Run it after changing the checker.

## Tested here

Linux, 2 CPU cores, no GPU, 25 December 2026:

- The sample passes: 360 frames at 1080p60, checked and encoded in about 25 seconds.
- `selftest.py`: the clean loop passes and all six faults are caught.
- **It found real faults in our first draft.** The drop-to-bars swap was a 5.6× jump at 0.68 s. The contact sheet then showed that the pinched page was a rounded square, not a disc, which no number had flagged.
- **The first pop test missed a one-frame glitch**, because a glitch makes two big steps side by side and each hid the other. It now compares with the median of the six steps around it.
- An HTML page driven through `--call seek`, with and without `--cuts`.

Not tested: Windows, a GPU, WebGL pages, films longer than six seconds.

## Where it fits

| Tool | Checks |
|---|---|
| This tool | The motion itself, from pixels, on any page that can draw a given moment |
| [`motion-designer`](../../skills/motion-designer/NOTES.md)'s `check.mjs` | Seek order, and clocks or randomness in the source |
| [`opus-visual-motion-engine`](../../skills/opus-visual-motion-engine/NOTES.md)'s `qa.mjs` | On-screen text: collisions, clipping, contrast, size |
| [`saas-motion-video`](../../skills/saas-motion-video/NOTES.md)'s `loop_check.py` | The seam only, from a finished MP4 |
| [`sync-check`](../sync-check/NOTES.md) | Sound against picture |
