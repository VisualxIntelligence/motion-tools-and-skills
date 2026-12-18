# factory — notes

**Source:** [AirsupHQ/factory-skill](https://github.com/AirsupHQ/factory-skill) @ `9fde755` (13 Oct 2026). MIT, © 2026 Air Supply Technologies Inc. ([LICENSE](LICENSE)). The bundled three.js r185 is MIT ([`vendor/LICENSE-three.txt`](vendor/LICENSE-three.txt)). Copied 18 December 2026.

## What it makes

**A one-line description of a factory turned into one self-contained HTML page: a live 3D tilt-shift miniature of the line, driven by a real discrete event simulation.** "A line that makes 2,000 e-bike motors a day" becomes stations with real cycle times, batches, finite buffers, shifts, breakdowns (MTBF/MTTR) and scrap. Every number on screen comes out of the simulation: throughput against target, takt, WIP, lead time, utilisation split into busy, blocked, starved and down, and the bottleneck, outlined in pulsing red on the floor. Click a station to add a machine or change a cycle time, and the bottleneck moves.

| Piece | What it does |
|---|---|
| `SKILL.md` | The workflow: read the line, write the process route (6–10 stations), pick the token size, write `spec.js`, check it headless, build, look, answer with the finding. The rule: **the simulation is the explanation, so it has to be true**; never tune inputs to get a nicer result |
| `references/process.md` | Typical cycle times, batches and availability for common processes, and how to pick them |
| `references/kit.md`, `look.md`, `des.md` | The machine kit API; why the tilt-shift look is built as it is; the simulation engine |
| `runtime/des.js` | The discrete event simulation and the sizing rule `machines = CEIL(rate_in × cycle / (batch × availability × target utilisation))`, pure JS for Node and the browser |
| `runtime/kit.js` | 26 machines at real scale (CNC, press, winder, robot cell, ovens, tunnel oven, spiral cooler, coater, SMT line, vision arch, cleanroom bay, thermal vacuum chamber…) and 30 product shapes |
| `runtime/world.js`, `look.js`, `app.js` | Layout and hall; renderer with AO, bloom, tilt-shift blur, grade, grain; page, HUD and inspector |
| `scripts/check.mjs` | Sizes the line and runs 5 production days headless, printing per-station machines, capacity, busy/down/blocked/starved and the bottleneck |
| `scripts/build.mjs` | Writes one HTML file of about 1 MB (three.js, runtime and spec inlined), opens from disk |
| `scripts/capture.mjs`, `scripts/record.mjs` | Screenshot; **frame-by-frame MP4 recording** in film mode (`?film=1` stops the clock; a JSON schedule runs camera moves and selections at set times) |
| `examples/*/spec.js` | Six specs: e-bike motors, croissant bakery, battery gigafactory, drone line, brewery canning, satellite factory |

## When to use it

- **MAKEENA and industrial clients:** a plant, a warehouse line or a production process shown as a living miniature, with honest numbers. Good for a pitch film, a LinkedIn explainer ("where is the bottleneck in X?") or an interactive page handed to a client.
- **News explainers about manufacturing:** a chip fab step, a battery gigafactory, a car line. The record script gives a deterministic film with scheduled camera moves.
- **As a look reference:** the tilt-shift diorama treatment (narrow focus band, warm sun, cut-away hall on a table) transfers to Blender and three.js work.

**Not for:** real engineering sign-off. It is a planning-level model; say so on screen when you show numbers to a client. Not for buildings themselves (use [`brief-to-ifc`](../brief-to-ifc/NOTES.md) and [`build-sequence-film`](../build-sequence-film/NOTES.md)).

## Requirements

- Node.js 20+ for `check.mjs` and `build.mjs` (built-ins only, nothing to `npm install`). A WebGL2 browser for the page.
- For `capture.mjs` and `record.mjs`: Playwright (`npm i playwright && npx playwright install chromium`) and, for video, `ffmpeg` on PATH.
- **Windows:** `record.mjs` launches Chromium with `--use-angle=metal`, which is macOS only. On Windows change it to `--use-angle=d3d11` (or remove it) before recording.

## Using it

Copy the folder into `~/.claude/skills/factory/`, or upstream's `npx skills add AirsupHQ/factory-skill -g -a claude-code`. Then in Claude Code:

```text
/factory a line that makes 2,000 e-bike motors a day
```

By hand:

```bash
node scripts/check.mjs examples/ebike-motors/spec.js
node scripts/build.mjs examples/ebike-motors/spec.js out/ebike.html
node scripts/record.mjs out/ebike.html out/ebike.mp4 --secs 12 --size 1920x1080 --fps 30 --query "intro=1"
```

`?intro=1` types the prompt and assembles the factory station by station: a ready-made opening shot.

## Tested here

Not tested here. The files were read, not run.

## Changes from upstream

- **README** kept as `UPSTREAM-README.md`, with its images pointed at upstream's copies (pinned to the commit) instead of `.github/assets/`.
- **Left out:** the six built example pages (`examples/*/*.html`, about 1 MB each; `build.mjs` regenerates them from the specs), `.github/` (6.8 MB of GIFs and stills), `LAUNCH.md`, `CONTRIBUTING.md` and `.gitattributes`. `SKILL.md` still says each example has "its built page"; build it first.
- No source file was changed.
