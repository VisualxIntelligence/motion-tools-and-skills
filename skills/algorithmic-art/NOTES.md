# algorithmic-art — notes

**Source:** [anthropics/skills](https://github.com/anthropics/skills) @ `e4bb5d9` (16 Nov 2026), `skills/algorithmic-art/`. Apache-2.0 ([LICENSE.txt](LICENSE.txt)). Copied 1 December 2026.

## What it is

Anthropic's official generative-art skill, in two steps: first write a short **"algorithmic philosophy"** (a manifesto for the piece: what the system is, what forces act, what should emerge), then express it as a **seeded p5.js sketch** (flow fields, particles, noise, recursion) inside an interactive viewer with seed navigation and parameter sliders (`templates/viewer.html`, `templates/generator_template.js`).

## Why it is here

- **Backgrounds and textures with intent.** The philosophy step stops the usual "random particles" result: each piece starts from an idea, which suits title backgrounds, data-story textures and loop plates.
- **Seed and parameters are explicit**, so a look found in the viewer can be reproduced exactly.
- Pairs with [`../painted-animation/`](../painted-animation/NOTES.md) (also p5) and the installed `canvas-generative` skill.

## Using it in a film

- **The viewer runs on the wall clock** (p5's `draw()` loop). For a render, move the sketch's state into a function of frame number with the seed fixed, then capture it with [`../../tools/headless-render/`](../../tools/headless-render/NOTES.md). Never use `random()` without `randomSeed()`, and step particles by `1/fps`, not `deltaTime`.
- **The viewer carries Anthropic's brand** (its colours and the Poppins/Lora fonts). Swap the CSS variables at the top of `viewer.html` for ours (see [`../../design/`](../../design/README.md)) before sharing a viewer with anyone.

## Installing

Copy the folder to `~/.claude/skills/algorithmic-art/`.

## Changes from upstream

None. Copied whole.
