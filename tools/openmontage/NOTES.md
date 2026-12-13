# OpenMontage — notes

**Source:** [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) @ `816c0f8` (11 Dec 2026). **AGPL-3.0**. Read 13 December 2026. **Nothing copied:** the repo is the workspace (you clone it and open it in Claude Code), and its skill folders mix its own files with copies of other projects' skills.

## What it does

An agentic video production system: you open the repo in a coding agent, describe a film, and the agent runs a fixed pipeline, **research → proposal → script → scene plan → assets → edit → compose**, with a "director" skill file for each stage.

- **11 pipelines:** animated explainer, animation (motion graphics, kinetic type), avatar spokesperson, cinematic (trailers, teasers), clip factory (ranked shorts from one long source), documentary montage (cut from a searchable index of free stock and open archives: Pexels, Archive.org, NASA, Wikimedia, Unsplash), hybrid (your footage plus generated support), localisation and dub, podcast repurpose, screen demo, talking head.
- **Start from a reference video:** paste a YouTube video, Short, Reel, TikTok or local clip. The agent analyses its transcript, pacing, scenes and style, and returns 2–3 concepts with cost estimates and a sample before full production.
- **Backlot:** a local board that fills in as the pipeline runs (`python -m backlot open`). Asset generation stops at a scene-by-scene contact sheet (takes, prompts, cost per asset, quality scores) until you approve it.
- **Renderers:** Remotion or HyperFrames, chosen at proposal time (`render_runtime`). Remotion is its default for data-driven explainers.
- **Providers:** runs with no paid keys (Piper narration, free stock, Remotion/HyperFrames); each added key (video, image, voice, music models) unlocks more tools. Upstream quotes about $0.15–$1.50 a film with one image or video provider, and $1–$3 with a full setup.

## When to use it

- **Documentary montages from real, free footage**, the part no other stack here does as well: a corpus built from open archives, ranked by meaning, cut to narration.
- **Clip factory** and **localisation and dub** for repurposing long interviews and translating finished films.
- Studying how a whole production pipeline is split into director skills with approval gates.
- **Overlap:** for single launch films, explainers or reels, the skills in [`../../skills/`](../../skills/README.md) are tighter; see [`../../docs/choosing-a-skill.md`](../../docs/choosing-a-skill.md). Don't open OpenMontage inside a project that already has those skills installed: its own `.agents/skills/` and `.claude/skills/` load with it (about 141 skill folders, including its own copies of the GSAP, three.js, Remotion and HyperFrames skills).

## Setup

Python 3.10+, FFmpeg, Node 22.23.4+ (or 24.22.1+ / 26.12.1+), a coding agent.

```bash
git clone https://github.com/OpenMontageInc/OpenMontage.git
cd OpenMontage
make setup
```

Then open the folder in Claude Code and describe the film. API keys go in `.env` (see upstream `docs/PROVIDERS.md`).

## Cautions

- **Remotion licence.** Pipelines that render with Remotion need a Remotion company licence for organisations of 4+ people. For Al Jazeera or MAKEENA work, ask for HyperFrames at the proposal stage.
- **AGPL.** Free to use for client films. If you modify OpenMontage and offer it to others as a service, you must share your modified source.
- **Rights.** "Free stock and open archives" still have terms: check each clip's licence and credit line (see [`../openverse/`](../openverse/NOTES.md) for the rules). Generated footage is illustration, never evidence, in news work.
- The upstream README still gives the old clone address (`calesthio/OpenMontage`); the repo now lives under `OpenMontageInc`.

**Not tested here.** README and repo tree read; nothing installed or rendered.
