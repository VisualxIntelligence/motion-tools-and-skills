# teardown — notes

**Source:** [elvarofficial/teardown](https://github.com/elvarofficial/teardown) @ `a91262a` (31 Oct 2026). MIT, © 2026 elvarofficial and © 2026 whaleyxbt ([LICENSE](LICENSE)). Copied 18 December 2026. The 12 recorded samples in `sfx/samples/` are CC0 1.0 (sources in [`sfx/samples/SOURCES.md`](sfx/samples/SOURCES.md)).

## What it makes

**An interactive 3D simulator of a real machine, as one offline HTML page, and a 60 fps film of the same machine with a synced procedural score.** The machine runs in the middle of a 1600 × 900 console. Every panel and chart around it reads numbers from the same model that poses the parts. A button per subsystem isolates, cuts away or x-rays the part doing the work. Left alone, the page tours itself with a cursor, and any click hands control to the viewer.

It is built on [`claude-motion`](../claude-motion/NOTES.md) (already in this repo): the runtime, frame capture, sound engine and review rules come from there. Teardown adds the machine layer on top: a math / geometry / stage / console / film / live split per machine, three complete examples, and three.js lessons learnt the hard way.

| Piece | What it does |
|---|---|
| `SKILL.md` | The method: reference first, real numbers from one source, one input drives everything, the working part opens up, light studio with one accent; the `render(t)` contract; the review loop with a checklist; three.js traps; taste with numbers |
| `sims/kit/` | Runtime (`runSim`), 3D stage, HUD, director, shader warm-up (`warm.js`, compiles every program before the first frame) |
| `sims/v8-*` | A cross-plane V8 with glass liners, exact slider-crank, firing order 1-8-4-3-6-5-7-2, a chamber-pressure model for the indicator diagram; cutaway modes (glass, section, solid) |
| `sims/cessna-*` | The Cessna 337 main landing gear folding on takeoff: one stroke input, a 201 mm rack turning a 32-tooth pinion through 180° |
| `sims/strandbeest-*` | Theo Jansen's Strandbeest, 20 legs on one crank, walking in wind; an exact linkage solver in 67 lines from Jansen's 11 link lengths |
| `sims/build.mjs` | Bundles a machine into one HTML file (three.js and fonts inlined, about 800 KB) |
| `sims/capture.mjs` | Renders the film frame by frame to a 60 fps MP4, or to labelled review sheets of stills (`--stills beats`, `--stills every:0.2`) |
| `sfx/`, `run_sfx.py` | Pure-Python sound synthesis on the film's `timeline.json`, mastered to −14 LUFS, true peak ≤ −2 dBFS; `score_kit.py` has chord beds and accents |
| `sheet.mjs`, `wave.mjs` | Contact sheet of the encoded video; waveform with the timeline's beats drawn on it |

Each example comes as three folders: `<name>-shared/` (the machine), `<name>-film/` (the scripted tour as a pure function of time) and `<name>-live/` (the page you drive).

## When to use it

- **"How does it work?" explainers where the subject is a machine:** an engine, a gearbox, a pump, a watch movement, landing gear, a robot arm. The live page is the interactive piece for LinkedIn or a portfolio; the film is the video cut.
- **MAKEENA and engineering pieces** that need a mechanism shown working: a building's lift drive, a façade louvre linkage, a crane. See also [`../../engineering/README.md`](../../engineering/README.md).
- **As rules** even when you build elsewhere: one input drives the parts, the panels and the score; "fix collisions with a number, never hide them with the camera"; the easing numbers; the three.js traps list.

**Not for:** abstract concepts (use [`anatomy`](../anatomy/NOTES.md), which invents a machine for an idea), diagrams (use [`seecode`](../seecode/NOTES.md) or [`animated-diagrams`](../animated-diagrams/NOTES.md)), or anything without real dimensions to build from. The skill says plainly that machines invented from one sentence come out generic.

## Requirements

- Node.js 20+, then once in the skill folder: `npm install && npx playwright install chromium` (pulls three.js 0.186.1, esbuild, Playwright and two Fontsource fonts).
- For video: `ffmpeg` on PATH. For the score: Python 3 (standard library only).
- A real GPU for capture. Capture prints the GPU it got; a software renderer means the GPU flags in `paths.mjs` did not take. On Windows, check those flags first.

## Using it

Install by copying the folder into `~/.claude/skills/teardown/`, or upstream's `npx skills add elvarofficial/teardown -g -a claude-code`. Then:

> Build me a simulator of a 4-stroke motorcycle engine I can take apart, and record a 20-second video of it.

The full film pipeline for one machine:

```bash
node sims/build.mjs v8-film
node sims/capture.mjs v8-film --size 1600x900 --dpr 1.2 --stills beats --cols 4 --out teardown-out/v8-beats.png
node sims/capture.mjs v8-film --size 1600x900 --dpr 1.2 --out teardown-out/v8-silent.mp4
python run_sfx.py sims/v8-shared/score.py
ffmpeg -y -i teardown-out/v8-silent.mp4 -i teardown-out/v8-score.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart teardown-out/v8.mp4
```

`--size 1600x900 --dpr 1.2` gives 1920 × 1080.

## Tested here

Not tested here. The files were read, not run (no build, capture or score was made in this survey).

## Changes from upstream

- **README** kept as `UPSTREAM-README.md`, with its three GIFs pointed at upstream's copies (pinned to the commit) instead of `docs/`.
- **Left out:** `docs/` (14 MB of demo GIFs) and `package-lock.json`. `npm install` resolves the pinned versions from `package.json`.
- No source file was changed.
