# nano-code2video — notes

**Source:** [NVlabs/nanolize](https://github.com/NVlabs/nanolize) @ `b184db3` (21 Dec 2026), the `nano-skill/nano-code2video/` folder. Apache-2.0, © 2026 NVIDIA CORPORATION & AFFILIATES ([LICENSE](LICENSE)). Copied 23 December 2026.

## What it does

A short rulebook for writing the code behind a film with **much less code and fewer agent turns**: one shot table, one render path, one to four files, one contact sheet to look at, one full render. It covers three.js, Blender, GLSL (`moderngl`), Python 2D, C++ and synthesised sound, and Claude reads only the reference for the stack in use.

- **`assets/capture.cjs`**: a ready three.js capture script. It streams frames straight from the browser into ffmpeg, stops on the first WebGL or console error, and makes half-size preview stills at the seconds you name. Only line 4 (size, frame rate, length) changes per film.
- **The insight worth keeping:** in a long session most of the cost is *turns × context*, not the code written. So: one setup check, one or two contact sheets, one render, long waits between polls.

## What it saves

NVIDIA's authors publish [23 films made with and without it](https://nanolize.github.io/nanolize-code2video-page/) and [the source of all 46](https://github.com/nanolize/code2video-nano). Their headline averages are 51% less code, 69% fewer session tokens and 53% lower cost. **Split by model, from their own figures:**

| Model | Films | Code | Session tokens | Cost |
|---|---|---|---|---|
| GPT-6.3 Astra | 17 | −43% | −77% | −58% |
| **Claude Fable 5.2** | 6 | −76% | −46% | **−40%** (from −15% to −74%) |

- We measured the published source ourselves: 54% smaller in bytes on average, so the code claim holds. The token and cost figures are theirs, and some costs are marked as estimates.
- No Claude Opus or Sonnet run is published.
- They publish no quality score. Watch a few pairs before trusting "the same result".

## When to use it

- **One-off code films where cost matters**: daily explainers, tests, many variants, long Blender or GLSL sessions.
- **Not for a film you will keep changing by hand.** The code is deliberately dense: short names, no comments, no preview switches, no README.
- **Not together with a skill that wants the opposite.** `motion-kit`, `claude-motion`, `cinetic` and `motion-director` ask for review tools, plan files or draft modes that this one bans. Install it in the film's project only, and use one or the other.
- It says little about taste. For direction, read [`../motion-design-principles/`](../motion-design-principles/NOTES.md) or [`../procedural-film/`](../procedural-film/NOTES.md) first, then build with this.

## Requirements

Python 3 with numpy and scipy, ffmpeg, bash, plus the stack: Node with `three` and `playwright-core`, Blender, `moderngl`, or a C++ compiler.

**Windows:** the render scripts are bash, so run them from WSL2 or Git Bash. `capture.cjs` looks for Chrome with `which`; where that fails it uses Playwright's own browser, so run `npx playwright install chromium` once.

## Installing

Copy the folder to `<project>/.claude/skills/nano-code2video/`.

**Tested here 23 December 2026:** `capture.cjs`, unchanged but for line 4, on a small three.js scene in headless Chrome with no GPU. 60 of 60 frames at 1280×720 in 3.5 s, BT.709, and the two-still preview worked. Not tested: the other stacks, a GPU, Windows, or the savings in a real session.

**First test worth doing:** one 20–30 s explainer from the same brief, with and without the skill, comparing the session cost and the two films side by side.

## Changes from upstream

- **Copied** unchanged: `SKILL.md`, six references, `assets/capture.cjs`, and the repo's `LICENSE`.
- **Left out:** the `nanolize` rewriting tool. It and the sister skill `nano-coding` are in the agentic repo ([`plugins/nanolize`](https://github.com/VisualxIntelligence/agentic-tools-and-skills/tree/main/plugins/nanolize), [`skills/nano-coding`](https://github.com/VisualxIntelligence/agentic-tools-and-skills/tree/main/skills/nano-coding)).
- **Added:** this file.
