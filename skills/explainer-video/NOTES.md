# explainer-video — notes

**Source:** [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video) @ `94d8889` (15 Dec 2026), version 4.0.0. MIT, © 2026 Crazy Mei ([LICENSE](LICENSE)). Read 15 December 2026. **Copied:** the agent skill only (`skills/explainer-video/`: `SKILL.md`, five references, `quick-render.sh`), unchanged except for links (see the end). **Not copied:** the engine (runtime, 132 style templates, renderer, audio scripts, about 12 MB) and the 104 MB of demo pages; the skill fetches the engine itself. Nothing was run here.

## What it is

One topic, article, repo or voice-over in, a 1080p MP4 out, drawn entirely in code (Canvas, SVG, three.js), with **132 ready-made style templates** to start from. About 100 recreate the look of well-known explainer channels: Kurzgesagt-style flat science, Vox-style halftone maps, a 3Blue1Brown-style matrix, Johnny Harris-style globe dives, TED-Ed paper cut-outs, and so on. The other 32 cover SaaS launches, CLI demos and Shorts. Every template renders in 16:9 and 9:16.

```
pick a style + aspect → narration and shot plan (hook in 0–3.5 s, a new focal state every 3.5–5 s)
  → (optional) TTS first, so word timings drive scene times → author index.html on the engine
  → readcheck gate (both aspects) → mix audio at −14 LUFS → render MP4 + poster
```

## What is worth having

- **The style library.** For news, the useful ones are in the maps and investigations groups: `geopolitics-chokepoint` (globe → strait → tanker level), `spotlight-map-flyover`, `3d-globe-network` (cables and satellites), `naval-convoy-chart`, `eastory-frontline-map`, `rise-fall-map-essay`, `stat-chart-race`, `realdata-3d-columns`, `globaldata-3d-scale`, `vox-halftone`. Each has a `STYLE.md` (palette, type, camera, music cue) and a live demo on the [gallery page](https://doorlessai.github.io/explainer-video/).
- **`readcheck.mjs`, an automatic layout gate.** It renders sample frames in **both** aspects and fails the film on any script error, on any text box (alpha ≥ 0.45, projected through the camera) closer than 14 px to the edge, on two labels overlapping by more than 32%, or on blank or frozen frames (pixel spread and frame-to-frame change thresholds). Our other explainer skills check this by eye; this checks it by numbers. Worth copying as an idea even when you build elsewhere.
- **Safe areas for both aspects**, written down: 16:9 keeps text in 96–1824 × 72–988; 9:16 keeps it in 72–1008 × 140–1700, leaving the bottom 220 px for the Shorts interface (`references/dual-aspect-qa.md`).
- **14 procedural sound effects** (paper flip, marker, whoosh, pop, click, keystroke, riser, sub drop, chime, radar ping, data tick…) synthesised in NumPy and placed from an `events` list, then a −14 LUFS master. No sample libraries, no licences.
- **Frame-exact rendering.** Playwright calls `window.seekTo(t)` for every frame; scenes use the engine's seeded `createRng` and `noise2D`, never `Math.random` or `Date.now`. `requestAnimationFrame` is used only for the live preview.

## Before using it at work

- **Voice: `tts_align.py` uses edge-tts**, an unofficial client for Microsoft Edge's read-aloud service. The script text goes to Microsoft, the service has no published terms for this use, and it can stop working. Its offline fallback is macOS `say`, so on Windows there is none. For Al Jazeera or MAKEENA work, record or generate the voice elsewhere (ElevenLabs, or a local model) and feed the audio and a caption file in; the skill accepts an existing voice-over.
- **Channel looks are a starting grammar, not a costume.** Several templates carry another outlet's signature look. For broadcast use, keep the structure and camera language and swap in our own palette, type and logo; don't publish something that reads as Vox or Kurzgesagt.
- **The bootstrap clones the engine's latest commit** into `~/.cache/doorlessai/explainer-video`. To get what was reviewed here, check out `94d8889` after cloning, and `npm install` there (Playwright Core and three.js 0.170).
- **Real people and real places:** the templates draw maps and objects, not people, which suits our rules. Check every map border and figure against a source before it goes out.
- `core/repo-ingest.mjs` fetches a GitHub repo when you ask for a film about one; nothing else in the engine calls the network.

## How it sits beside what we have

| Need | Use |
|---|---|
| A one-minute explainer in our own look | [`html-explainer-video`](../html-explainer-video/NOTES.md) stays the default |
| An explainer that starts from a named, proven channel look, in 16:9 and 9:16 at once, with an automatic layout check | **explainer-video** |
| A Vox-style paper-collage film from generated posters | [`vox-director`](../vox-director/NOTES.md) |
| A narrated documentary | [`cinematic-video`](../cinematic-video/NOTES.md) |
| The grammar behind eight explainer families | [`docs/guides/explainer-grammar`](../../docs/guides/explainer-grammar/NOTES.md) |

## Changes from upstream

- `references/style-catalog.md`: its 132 relative links into the engine's `styles/` folder now point to the same files upstream at `94d8889`. Everything else is unchanged.
