# seecode — notes

**Source:** [Aryanutkarsh/SeeCode](https://github.com/Aryanutkarsh/SeeCode) @ `99252b4` (24 Nov 2026, version 0.6.5). MIT, © 2026 Aryanutkarsh ([LICENSE](LICENSE)). Bundled encoders gifenc, mp4-muxer and webm-muxer are MIT ([`scripts/vendor/LICENSES.md`](scripts/vendor/LICENSES.md)); fonts load from Google Fonts under the OFL ([`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md)). Copied 18 December 2026.

## What it makes

**Animated, explorable editorial diagrams in 45 types from a short JSON spec**, as one HTML file you can hover, click and walk through, and exported as SVG, PNG, JPEG, WebP, GIF, MP4 or WebM. The agent writes only the spec; Node scripts do layout, styling, motion, checks and export. Zero npm dependencies.

Types include architecture, high-level, deployment, dependency graph, architecture delta, flowchart, sequence, state machine, swimlane, process, data flow, user journey, timeline, gantt, kanban, story map, loop/flywheel, tree, org chart, nested, layer stack, venn, pyramid, quadrant, fishbone, Wardley map, bar, line, scatter, sankey, treemap, heatmap, waterfall, radar, slopegraph, beeswarm, and **3D isometric objects, floor plans and exploded views**.

| Piece | What it does |
|---|---|
| `SKILL.md` | Six steps: settings and brand once per project; where will it live, then pick the type; write the spec (≤ 9 nodes / 12 edges, 1–2 focal nodes); render, apply each `fix` as a patch, stop after 3 rounds; export for the destination; special inputs |
| `scripts/seecode.mjs` | The CLI: `config`, `brand <url>`, `render`, `export --for pdf\|docs\|readme\|slides\|social\|video`, `scan <dir>`, `import <file>`, `doctor` |
| `schemas/` | JSON schema per type plus `common.schema.json` |
| `references/types/` | One guide per type; `motion.md` (auto, reveal, trace, step, loop), `isometric.md`, `export.md`, `import.md`, `repo-evidence.md`, `style-guide.md` |
| `scripts/lib/brand/` | Reads a website's colours and fonts into a reusable profile |

Animated exports step the page's own CSS animations frame by frame, so a GIF or MP4 is identical on every run. MP4 goes up to 3840 × 2160.

## When to use it

- **Quick explainer diagrams for the news series and LinkedIn:** a flow, a timeline, a sankey of where money goes, a quadrant, as a clean MP4 or GIF in minutes. Charts read their numbers from a CSV or JSON file, so data never passes through the model.
- **Converting what you already have:** Mermaid, Graphviz/DOT, PlantUML, D2, draw.io, Excalidraw, SQL, OpenAPI or CSV into a consistent house style (`SC import`).
- **Brand-matched diagrams for client decks:** `SC brand <client-url>` once, then every diagram uses their palette.
- **Codebase maps:** `SC scan <dir>` maps modules and imports with file:line evidence (also useful for agentic-tools-and-skills work).

**Pick another skill when:** the diagram must be a choreographed film with camera moves, voice-over sync or Arabic RTL ([`animated-diagrams`](../animated-diagrams/NOTES.md)); the idea should become an invented machine ([`anatomy`](../anatomy/NOTES.md)); or a real machine should work in 3D ([`teardown`](../teardown/NOTES.md)). See [`../../docs/choosing-a-skill.md`](../../docs/choosing-a-skill.md).

## Requirements

- Node.js 20+. SVG export works in plain Node with no browser.
- PNG, JPEG, WebP, GIF, MP4 and WebM export need Chrome, Edge or Chromium already installed (or Playwright if you install it). System ffmpeg is used only if the browser lacks H.264.
- Network: Google Fonts when a diagram opens or exports; jsDelivr only when exporting GIF/MP4 from the HTML's own menu. No telemetry ([`PRIVACY.md`](PRIVACY.md)).

## Using it

Copy the folder into `~/.claude/skills/seecode/`, or install upstream's plugin (`/plugin marketplace add Aryanutkarsh/seecode`, then `/plugin install seecode@seecode`). Then ask:

> Use SeeCode to show how an AI agent answers a question: the user asks, the agent plans, calls two tools, checks the result and replies. Export it as an MP4 for a 9:16 video.

By hand: `node scripts/seecode.mjs render my.json`, then `node scripts/seecode.mjs export my.html --for video`.

**Watermark:** diagrams carry the SeeCode logo by default. For client work run `node scripts/seecode.mjs config set watermark false`, or put `"watermark": false` in the spec.

## Tested here

Not tested here. The files were read, not run.

## Changes from upstream

- Copied the skill folder (`skills/seecode/` upstream) only, plus the root `THIRD_PARTY_LICENSES.md` and `PRIVACY.md`.
- **Left out:** the README (36 KB, almost all images), the Chinese README, `docs/` (19 MB of screenshots and GIFs), `examples/` (2.9 MB), `branding/` (3.1 MB), `test/`, `tools/`, the plugin manifests and `commands/` (upstream's Claude Code plugin; install that from upstream if you want slash commands).
- No source file was changed.
