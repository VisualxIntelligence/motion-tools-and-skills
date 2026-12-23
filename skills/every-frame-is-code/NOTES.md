# every-frame-is-code (motion-kit) — notes

**Source:** [kiselas/every-frame-is-code](https://github.com/kiselas/every-frame-is-code) @ `b69a65a` (version 1.3.0, 13 Dec 2026). MIT, © 2026 Aleksandr ([LICENSE](LICENSE)). Copied 1 December 2026, **updated to 1.3.0 on 23 December 2026**. The skill's own name is **`motion-kit`**.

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
| **`20`–`21`** | **New in 1.3.** Deciding what leads, what follows and what holds in a movement; how to review, simplify or speed up an existing animation (adapted from Emil Kowalski's skills, MIT) |
| **`22`–`27`** | **New in 1.3: six looks, each with a working study.** Exploded views (a camera lens), miniature worlds (a bamboo garden), watercolour and pencil (a botanical plate that paints itself), cut paper (a pop-up village), and one scene in five materials: wood, felt, clay and so on |
| `28` | **New in 1.3.** Motion blur, beat alignment, comparing a render with an approved frame, and **checking that bars, circles and angles match the numbers they show** |
| `29`–`33` | **New in 1.3.** Talking block characters: lip sync, speaker and listener gestures, automatic shot choice, local voices |
| `render/` | `render.mjs` (frame-exact MP4, `--draft`, `--from/--to`, `--shot`, `--voice`, `--music`, `--profile` for the slowest frames), `still.mjs`, `contact-sheet.sh`, `analyze.mjs` (shots, pace, tempo and cuts of a reference video), `beatmap.mjs` |
| `examples/` | *Four Clocks* (a 2-minute GPS explainer with its `SCRIPT.md`), *Sixteen Colors* (pixel film), the one-minute demo, and seven new studies: `anatomy`, `diorama`, `paint`, `craft`, `paper`, `dialogue`, `moon`. Open `examples/index.html` to browse them |

## Why it is here, and where it overlaps

- **`14-long-form.md` is the best method we have for the 1–3 minute LinkedIn explainers**: thesis, through-line and callbacks are what our post-mortems kept asking for. Read it even when building in HyperFrames or Remotion.
- **The pixel, chiptune and demoscene toolkit is new to the repo**: a deliberate retro look for a lighter story.
- **Version 1.3 adds the most finished 2D looks in the repo.** The exploded lens, the painted plate and the paper village are ready starting points for an explainer or a title sequence.
- **`28-studio.md`'s number check suits news graphics:** it measures bar lengths, circle areas and angles in the frame against the figures you supply.
- **Overlaps:** for a look, `24-anatomy.md` is an exploded *object*, where [`../anatomy/`](../anatomy/NOTES.md) is an isometric *idea*; `26-paint.md` is lighter than [`../painted-animation/`](../painted-animation/NOTES.md); `25-diorama.md` is a quick 2D-style miniature beside the fuller [`../../starters/dioramas/`](../../starters/dioramas/NOTES.md).
- **Other overlaps:** the `draw(t)` architecture and Chrome capture are the same idea as [`../claude-motion/`](../claude-motion/NOTES.md) and [`../../tools/headless-render/`](../../tools/headless-render/NOTES.md); `analyze.mjs` overlaps [`../../tools/film-analysis/`](../../tools/film-analysis/NOTES.md). See [`../../docs/choosing-a-skill.md`](../../docs/choosing-a-skill.md) for which to use when.

## Needs

Node 20+, Google Chrome (`CHROME_PATH` if not in the default place), ffmpeg. `cd render && npm install`. The examples load Google Fonts and three.js from jsDelivr, so the first render needs a network connection; vendor them for offline work.

## Installing

Copy the folder to `~/.claude/skills/motion-kit/`.

## Tested here 23 December 2026

- The 13 unit-test files for the runtime pass (124 tests), and so do the browser checks for the two talking-character studies.
- Stills from eight films, the seven new ones included, render cleanly in headless Chrome, and a 3-second draft of the diorama rendered to MP4 (90 frames in about 5 s, no GPU).
- **Not tested:** a full-length final render, new voices, Windows.

**Arabic and voices.** The two character studies speak and are captioned in **Russian**, and so is their editing panel. The mouth shapes are worked out from Russian text, so for Arabic or English use a recording plus your own captions, and check the lips. `voice-studio.py` drives local voice models (Qwen3-TTS, Piper, TeraTTSv2, Supertonic); check each model's own licence before paid work.

## Changes from upstream

- **Copied:** `SKILL.md`, the 32 guides, the changelog, `sources.md`, `runtime/` (with three.js 0.160.1, MIT, for offline use), `render/`, all the examples, and the demo page with its stills.
- **Left out:** the demo's 8 MB teaser GIF, the README and roadmap (their content is in `SKILL.md` and the guides), `scripts/pack-skill.sh`, the lockfile (so use `npm install`, not the `npm ci` in the guides), and two of the three voice recordings for `examples/moon/` (2.3 MB).
- **Changed:** `examples/moon/film.html` line 107 loads `voice-design.js`, the recording we kept, instead of `voice.js`. Its `AUDITION.md` still describes all three.
- **Keep the credit** in `examples/dialogue/CREDITS.md` if you reuse that example's voices (CC BY 4.0).
