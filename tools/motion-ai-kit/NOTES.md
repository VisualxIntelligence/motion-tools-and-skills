# Motion AI Kit — notes

**Source:** [motiondivision/ai-kit](https://github.com/motiondivision/ai-kit) @ `293de53` (28 Nov 2026). The installer package `motion-ai` is MIT; the repo has no top-level licence file, so **nothing is copied**. Notes written 1 December 2026 from its README and the free skills in `skills/`.

## What it is

Animation tools for agents from the makers of **Motion** (formerly Framer Motion, also `motion` for vanilla JS and `motion-v` for Vue). `npx motion-ai` installs a `/motion` skill and configures Motion's **free hosted MCP server** for Claude Code; the skills are served by the server, so they stay current.

| Free | Motion+ (paid) |
|---|---|
| **Animation best practices** by Motion's author (`animate`): transforms and opacity first, no allocation in per-frame callbacks, CSS or Motion, React/Vue/vanilla rules | **MotionScore** audits: static and runtime analysis of an animation, graded S to F with fixes |
| **Searchable, current Motion docs** (`docs`) | Source of 450+ Motion examples and Motion UI components |
| **CSS spring and bounce generation** (`css-spring`): a spring sampled into a CSS `linear()` easing, from a perceptual duration and a bounce of 0–1 | An experimental visual editor for transitions |
| `add-component`, `transition-preview`, `upgrade` (Framer Motion → Motion) | |

## Why it is useful

- **`css-spring` gives real springs in plain CSS and HyperFrames pages**: no runtime, and the easing is a pure function of time, so it renders frame-exact. Note its warning: the returned duration includes the settle, so time sibling animations off the duration you asked for.
- **`docs`** stops the agent guessing at Motion's API, which changed when Framer Motion became Motion. Useful whenever we use the installed `framer-motion` skill or build a React product demo.
- Pairs with [`../../skills/motion-design-principles/`](../../skills/motion-design-principles/NOTES.md) (deciding the timing) and [`../../skills/motionmaxxing/`](../../skills/motionmaxxing/NOTES.md) (measured eases).

## Install

```bash
npx motion-ai           # adds /motion and the free MCP server for Claude Code; no API key
npx motion-ai --plus    # Motion+ members
```

## Not tested here

The installer writes to the user's Claude Code configuration, so it was not run in the sandbox.
