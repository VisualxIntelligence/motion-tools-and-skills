# cinematic-video — notes

**Source:** [mylxsw/cinematic-video-skill](https://github.com/mylxsw/cinematic-video-skill) @ `0fbcccc` (28 Sep 2026). MIT, © 2026 mylxsw ([LICENSE](LICENSE)). Copied 1 December 2026.

## What it is

**A fact-checked documentary or history film from a one-line brief** ("the story of company X, rising, in its brand colours, with original music"), rendered from Remotion with a score synthesised from the same timeline.

```
brief → research and a verified, sourced timeline → story (cold open, title, 4–6 acts, finale, outro)
      → timeline.json → scenes (Remotion) + score (numpy synth) → layout QA gate → render → mux → deliver
```

The rules that make it worth having:

- **Every on-screen date and number is checked against a source**, events after the model's cutoff are searched, a company's own claims are attributed in the copy, and what was left out is reported so the editor can reverse it. The delivery includes a timeline document with source URLs.
- **One `timeline.json` drives picture and music**: scene order, even-second durations (a bar at 120 BPM, so cuts land on downbeats), act cards, and an intensity level 0–8 that only rises, so the score and the picture build together.
- **Pacing measured from real revisions**: text fully revealed by 40–60 % of a scene, then a 3–5 s hold; content scenes 10–14 s, act cards 4 s.
- **A layout QA gate**: `qa.mjs` renders two stills per scene (mid-reveal and fully revealed) and an in-page probe reports any text that is `OUT` of frame, `CLIP`ped, `SPILL`ing or `OVERLAP`ping. It must read `FAILS 0 / N` before a render. Then a contact-sheet eye pass for what the probe cannot see.
- **Delivery:** a 1080p master, a 720p copy under 50 MB for chat apps, and the sourced timeline.

## Why it fits our work

- **Al Jazeera explainers and retrospectives** ("ten years of…", a company's rise, a conflict's timeline) need exactly this: sourced claims, attribution and a record of what was left out. The research rules match newsroom practice.
- **The layout probe** is the check our code films have lacked: it catches cropped or overlapping text automatically, including in Arabic once Arabic fonts are added to `tools/subset_fonts.sh`.
- `examples/openai-2015-2026/` is a whole 7.5-minute film (41 scenes) to copy patterns from.

## Needs and cautions

- Node 18+, ffmpeg, Python 3.10+ with [uv](https://github.com/astral-sh/uv), Chromium (Remotion downloads one). `tools/setup.sh` installs the rest.
- **Remotion needs a company licence for organisations of 4+ people.** For Al Jazeera or MAKEENA work, check that a licence is in place, or port the scenes to HyperFrames.
- **The synthesised score is generic** (120 BPM, I–V–vi–IV). For broadcast, replace it with an ElevenLabs track or a licensed one; keep `timeline.json` so the cuts still land on bars.
- The template's fonts are Noto Sans SC, Inter and JetBrains Mono, set for Chinese. Add an Arabic face (Noto Naskh or IBM Plex Sans Arabic) for Arabic copy.
- The tone default is "techno-optimism, build, never plateau". For news, set the tone in the brief.

## Installing

Copy the folder to `~/.claude/skills/cinematic-video/`; invoke with `/cinematic-video`.

## Not tested here

The sandbox does not run downloaded code. First run on the workstation: `tools/setup.sh`, a two-scene `timeline.json`, `node qa.mjs`, then `tools/build.sh`.

## Changes from upstream

None to the files. The README and its Chinese twin were left out (`SKILL.md` covers everything).
