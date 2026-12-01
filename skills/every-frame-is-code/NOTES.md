# every-frame-is-code (motion-kit) — notes

**Source:** [kiselas/every-frame-is-code](https://github.com/kiselas/every-frame-is-code) @ `603357f` (29 Sep 2026). MIT, © 2026 Aleksandr ([LICENSE](LICENSE)). Copied 1 December 2026. The skill's own name is **`motion-kit`**.

## What it is

A knowledge kit and a small runtime for **films drawn entirely in one HTML file**, where every frame is `draw(ctx, t)`: seek to any second, render frame by frame in headless Chrome with no stutter, change one easing and re-render with exactly one difference, and a Web Audio score that reads the same event list as the picture.

| File | For |
|---|---|
| `00-agent-brief.md` | The mandatory rules: no navy-and-neon screensaver, nothing moving linearly or all at once, no text over objects, no crossfade-only cutting |
| `01`–`13` | Pipeline, prompting, visual style, easing, transitions, montage, an effects cookbook, kinetic type, audio sync, game feel, Three.js, render QA, performance |
| **`14-long-form.md`** | **Films of 1–3 minutes**: what breaks after 60 s; a one-sentence thesis; a spine (pick a structure); a through-line that carries state; one idea per beat; chapters and tempo; callbacks to close; one visual system across 20–70 shots; the script as data (`SCRIPT.md`) |
| `15`–`17` | Pixel and retro (indexed palettes, Bayer dither, Mode 7, a GPU post pass that turns any canvas into pixel art), chiptune written as MML text, demoscene effects as formulas of x, y, t |
| `runtime/film.js` | The machinery a long film needs: a tempo map, shots and chapters, transitions, events shared by picture and sound |
| `runtime/pixel.js`, `pixel-fx.js`, `chip.js` | The pixel screen, demoscene effects and the chiptune player |
| `render/` | `render.mjs` (frame-exact MP4, `--draft`, `--from/--to`, `--shot`, `--voice`, `--music`, `--profile` for the slowest frames), `still.mjs`, `contact-sheet.sh`, `analyze.mjs` (shots, pace, tempo and cuts of a reference video), `beatmap.mjs` |
| `examples/` | *Four Clocks* (a 2-minute GPS explainer with its `SCRIPT.md`), *Sixteen Colors* (pixel film), the one-minute demo |

## Why it is here, and where it overlaps

- **`14-long-form.md` is the best method we have for the 1–3 minute LinkedIn explainers**: thesis, through-line and callbacks are what our post-mortems kept asking for. Read it even when building in HyperFrames or Remotion.
- **The pixel, chiptune and demoscene toolkit is new to the repo**: a deliberate retro look for a lighter story.
- **Overlaps:** the `draw(t)` architecture and Chrome capture are the same idea as [`../claude-motion/`](../claude-motion/NOTES.md) and [`../../tools/headless-render/`](../../tools/headless-render/NOTES.md); `analyze.mjs` overlaps [`../../tools/film-analysis/`](../../tools/film-analysis/NOTES.md). See [`../../docs/choosing-a-skill.md`](../../docs/choosing-a-skill.md) for which to use when.

## Needs

Node 18+, Google Chrome (`CHROME_PATH` if not in the default place), ffmpeg. `cd render && npm install`. The examples load Google Fonts and three.js from jsDelivr, so the first render needs a network connection; vendor them for offline work.

## Installing

Copy the folder to `~/.claude/skills/motion-kit/`.

## Not tested here

The sandbox does not run downloaded code. First run on the workstation: `node render/render.mjs examples/gps/film.html gps.mp4 --draft`.

## Changes from upstream

- **Copied:** `SKILL.md`, the 18 guides, `sources.md`, `runtime/`, `render/`, the GPS and pixel examples, and the demo page with its stills.
- **Left out:** the demo's 8 MB teaser GIF, the README (its content is in `SKILL.md` and the guides) and `scripts/pack-skill.sh`.
