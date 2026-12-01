# slack-gif-creator — notes

**Source:** [anthropics/skills](https://github.com/anthropics/skills) @ `e4bb5d9` (16 Nov 2026), `skills/slack-gif-creator/`. Apache-2.0 ([LICENSE.txt](LICENSE.txt)). Copied 1 December 2026.

## What it is

Anthropic's official skill for **small animated GIFs drawn in Python**: a `GIFBuilder` (frames in, an optimised GIF out with palette and frame-dedup control), validators for size and length, 20 easing functions (quad, cubic, bounce, elastic, back, plus squash-and-stretch and arc motion helpers), frame helpers, and recipes for shake, pulse, bounce, spin, fade, slide, zoom and particle bursts. Sized for Slack (128×128 emoji, 480×480 message GIFs, 10–30 fps, 48–128 colours), but nothing stops other sizes.

## Why it is here

- **Reaction GIFs and stickers** for LinkedIn comments, Slack and WhatsApp: a pulsing logo, a "breaking" stamp, a chart bar that bounces in. Faster than a full code film when the output is three seconds and a few hundred kilobytes.
- **`core/easing.py`** is a compact, dependency-free set of eases for any Python-drawn animation (Pillow frames, Blender keyframe scripts, matplotlib).
- **The optimisation notes** (fewer colours, fewer frames, dedup, a size check at the end) apply to every GIF we export, including ones cut from our MP4s.

## Needs

Python with Pillow, imageio, imageio-ffmpeg and numpy (`requirements.txt`).

## Installing

Copy the folder to `~/.claude/skills/slack-gif-creator/`. To turn one of our rendered MP4s into a GIF instead, use ffmpeg's two-pass `palettegen`/`paletteuse` and then this skill's validators.

## Not tested here

The sandbox does not run downloaded code; the Python parses.

## Changes from upstream

None. Copied whole.
