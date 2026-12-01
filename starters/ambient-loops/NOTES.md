# ambient-loops — notes

**Source:** the `theme-examples` plugin in [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) @ `d9e78ca` (30 Nov 2026), `plugins/theme-examples/hooks/scenes/`. Apache-2.0 ([LICENSE](LICENSE)). Copied 1 December 2026. `render-loop.mjs` and `package.json` are ours.

## What it is

**Twenty slow, animated backdrops as code**, made for the Claude desktop window and reusable as video plates. Each scene is a TypeScript function that returns one SVG; all motion is CSS `@keyframes`, with no random calls and no clock, so every frame is a pure function of time.

| File | Scene functions |
|---|---|
| `honu-lagoon.ts` | `honuLagoonSvg`: a lagoon from above on a tile grid, a turtle in clear water |
| `night-reef.ts` | `nightReefSvg`: the lagoon after dark, a turtle and a manta ray gliding over halos of light |
| `koi-mosaic.ts` | `koiMosaicSvg`: tile-mosaic koi stepping round a pond, with stepped shadows |
| `halftone-dawn.ts` | `halftoneDawnSvg`, `halftoneDuskSvg`: a two-ink risograph sunrise on cream or night-blue stock |
| `plotter-tide.ts` | `plotterTideSvg`, `plotterTideNightSvg`: a pen plotter drawing a chart coast, tide lines in slate |
| `dither-dunes.ts` | `ditherDunesSvg`, `ditherDunesNightSvg`: an ordered-dither desert with a terracotta sun |
| `paper-garden.ts` | `paperGardenSvg`, `paperGardenKraftSvg`: cut-paper plants |
| `snow-pines.ts` | `snowPinesSvg`: an ASCII forest in falling snow at dusk |
| `braille-stars.ts` | `brailleStarsSvg`: a starfield in braille dots |
| `teletext-clouds.ts` | `teletextCloudsSvg`: teletext block clouds drifting across a night weather page |
| `vector-range.ts` | `vectorRangeSvg`: green phosphor wireframe mountains and a ground grid creeping forward |
| `departure-board.ts` | `departureBoardSvg`: an LED dot-matrix board that re-letters one row every 16 s |
| `blueprint.ts` | `blueprintSvg`: a cyanotype sheet with a comet going round its plotted orbit |
| `classic.ts` | `deepWaterSvg`, `auroraSvg`, `emberSvg`: simple gradients in motion |

`sounds.reference.ts` is the plugin's synthesised ambience for two shader scenes (pink-noise washes, pentatonic drips, all numbers, no recordings). It is not wired to anything here; read it as a recipe for quiet procedural beds (`tools/sound-sheet/` or Tone.js can play the same layers).

## Why it is here

- **Plates behind text.** A slow, quiet loop under a quote card, a lower third, a podcast audiogram, a LinkedIn carousel video or a studio screen. The scenes were designed to sit behind reading for hours, so they never fight the words.
- **Cheap to render.** They are built to play in a desktop window without a GPU; the departure board, for example, uses no masks or group opacity and steps its slow fades about once a second.
- **Good code to learn from.** Each file opens with a comment that says exactly what moves and why, and uses a small deterministic hash instead of `Math.random()`: the same discipline our render gates ask for.

## Rendering a loop

```bash
cd starters/ambient-loops && npm install                              # playwright-core
node --experimental-strip-types render-loop.mjs --list
node --experimental-strip-types render-loop.mjs departureBoardSvg --size 1920x1080 --seconds 20 --fade 2 --out board.mp4
node --experimental-strip-types render-loop.mjs paperGardenSvg --size 1080x1920 --start 40 --out garden-9x16.mp4
```

- Every CSS animation is paused and seeked from the frame number, so two renders match frame for frame.
- **Seamless loops:** most scenes run on long cycles (the departure board 320 s, the blueprint comet 180 s), so a 20 s loop would jump. `--fade` renders `seconds + fade` and blends the extra tail over the head, so the last frame runs into the first. Use `--fade 0` when `--seconds` is a whole number of the scene's cycles.
- `--size` crops to fill (the scenes are 16:10), so 16:9, 1:1 and 9:16 all work; `--start` picks the phase of the first frame.
- Needs Node 22.6+ (type stripping), ffmpeg and Chrome (`CHROME=/path/to/chrome` if it is not found). On Windows, `CHROME="C:\Program Files\Google\Chrome\Application\chrome.exe"`.

## Tested here (1 Dec 2026)

- **`render-loop.mjs` on a test SVG of our own** (two CSS animations, 640×360): two renders were identical (same frame MD5 list), 120 frames for 4 s at 30 fps; with `--seconds 3 --fade 1` the difference across the seam (last frame to first) was the same as an ordinary frame-to-frame step.
- **The upstream scenes were not rendered here:** the sandbox does not run downloaded code. Render one on the workstation (`--list`, then `departureBoardSvg`) before using them in a film.

## Changes from upstream

- **Copied:** the 14 SVG scene files unchanged, the sound definitions (renamed `sounds.reference.ts`) and the licence.
- **Left out:** the nine interactive scenes (Koi Pond, Falling Sand, Ripple Tank…), which are shaders written in the Claude Code mod shader language and only run inside the desktop app, and the plugin's hooks, commands and fireworks.
