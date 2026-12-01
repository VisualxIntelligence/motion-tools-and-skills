# ffmpeg-skill — notes

**Source:** [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) @ `3d17e37` (1 Dec 2026), version 4.38.2. MIT, © 2026 kajisho5 (Shogo Kajiyama) ([LICENSE](LICENSE)). Found through [davila7/claude-code-templates](https://github.com/davila7/claude-code-templates), which pins an older commit (`1ae1bdf`); we took upstream's head. Copied 1 December 2026.

## What it is

**Every everyday edit as one checked command.** 41 Python scripts over local FFmpeg, each of which reads its input, refuses what it can't do, writes, then verifies its own output and reports the real numbers (length, size, fps, loudness) as JSON. The agent never writes raw `ffmpeg` lines.

| Job | Scripts |
|---|---|
| Cut and join | `cut` (lossless where possible, word-accurate cuts from a transcript, `--snap beats`), `join`, `insert`, `sequence`, `silence` (pauses, ums and uhs, `--speech-aware`), `scenes` (cuts, `--highlights`, `--find "words"`, `--beats`) |
| Shape | `fit` (9:16, 1:1, 4:5 by crop, pad or blurred fill; duration by trim or speed; optical-flow slow motion), `crop`, `pad`, `straighten`, `stabilize`, `speedramp`, `reverse`, `freeze`, `loop` |
| Text and graphics | `caption` (SRT/VTT/plain text, burned or muxed, word pop and karaoke styles, Whisper transcription), `graphics` (lower third, title, end card), `overlay` (logo, picture-in-picture), `redact`, `waveform` (audiograms) |
| Sound | `audio`, `loudness` (two-pass EBU R128 to a target), `sync` (align two takes by audio), `multicam` |
| Colour | `color` (LUT, HDR/Dolby Vision to SDR), `denoise`, `deinterlace` |
| Deliver and check | `export` and `render --template` with **10 platform templates** (LinkedIn, Reels, Shorts, TikTok, X, YouTube, Facebook, podcast, audiogram), `check --platform` (format, length, loudness, safe area), `verify`, `probe`, `report`, `look` (a contact sheet for the agent's eyes), `proxy`, `metadata` |

## Why it fits our work

- **The finishing step after every code film.** Our skills render a master; this turns it into the LinkedIn 1:1 and 4:5, the 9:16 Reel and the X cut, each loudness-normalised and checked against the platform's limits, in one call per platform. `templates/linkedin.json` already has a lower third and captions slots.
- **Captions on the spoken word.** `caption.py --transcribe` with word timings, or our own SRT from `tools/whisperx/`. It never rewrites caption text, which suits newsroom copy.
- **Cutting long interviews down.** `silence.py --speech-aware` and `scenes.py --find "phrase" --words words.json` cut by words, like `tools/auto-editor/` but inside one finishing chain.
- **The report format** (`Done:` / `Steps:` / `Check:` / `Look:` with measured numbers) is a good template for any delivery message to a producer.

**When to use which:** `auto-editor` exports an editable Resolve/Premiere timeline; this skill makes finished files. Use `lower-thirds` for alpha-channel graphics, and this for burning simple ones into a social cut.

## Needs

Python 3.10+ (standard library only), FFmpeg and ffprobe 6+ on `PATH`. Whisper (faster-whisper or whisper.cpp) only for `--transcribe`; English works with any engine, Arabic needs a multilingual model (`--language ar`). `scripts/_contract.py doctor` reports what is missing.

## Installing

Copy the folder to `~/.claude/skills/ffmpeg-skill/` (see [`../README.md`](../README.md#installing-a-skill)). Scripts run as `python3 <skill-dir>/scripts/<name>.py … --json-brief`. Upstream also ships an MCP server (`mcp/server.py`) and a Gemini extension; the skill alone is enough for Claude Code.

## Not tested here

The sandbox refused to run the downloaded scripts. They were checked statically (every `.py` parses). Before relying on it, run `probe`, `fit --aspect 9:16`, `caption --srt` and `check --platform linkedin` on one of our renders on the workstation.

## Changes from upstream

- **Copied:** `SKILL.md`, `LICENSE`, `scripts/`, `templates/`, `references/`, `mcp/` and `docs/contract.md` (the set claude-code-templates installs, plus the whole `references/` folder that `SKILL.md` links to).
- **Left out:** benchmarks, demos, evals, fuzz tests, the site, brand assets, the defect ledger and the rest of `docs/` (16 MB).
