# blender-art-direction — notes

**Source:** [arjun988/blender-skills](https://github.com/arjun988/blender-skills) @ `904f095` (6 Nov 2026, v1.3.0): 37 of its 94 skills and its shared `references/`, from `.claude/skills/`. MIT, © 2026 blender-skills contributors ([LICENSE](LICENSE)). Copied 29 November 2026.

## What it is

**Art direction and shot craft for Blender, as written rules for the agent.** Where [`../blender-agent-skills/`](../blender-agent-skills/NOTES.md) (EL4CTEO) tells Claude *how* to drive Blender 5.x, with tested scripts, this pack tells it *what the shot should look like*: a reference-matching loop, camera and lens language, compositing, archviz, and 26 named looks and moods with their shape, palette, light and material rules. It is all Markdown (about 4,400 lines); there are no scripts, so it executes through Blender MCP or EL4CTEO's scripts.

| Group | Skills (folder names in `skills/`) |
|---|---|
| Router | `blender-director`: analyse → plan → brief → delegate → execute → validate → deliver |
| Shared method (`references/`) | **`reference-image-match.md`** (a written reference analysis, then camera → silhouette → panel breaks → detail → materials → light → grade, with a screenshot-and-gap-list loop of at most 3 passes), `visual-match-checklist.md` (rate 10 categories Match/Close/Miss; pass at 8 of 10), `reference-analysis-template.md`, `validation-checklist.md`, `asset-pipeline.md`, `naming-conventions.md`, `mcp-tools.md`, `mcp-integration.md`, `polycount-budgets.md` |
| Shot craft | `camera-cinematography` (lens by feel, composition checklist, move library, DoF), `lighting`, `lookdev`, `rendering`, `compositing` (passes, beauty stack, grade rules), `archviz` (scale, corrected verticals, HDRI + practicals), `set-dressing`, `environment-artist`, `materials` |
| Effects | `vfx-fx` (smoke, fire, particles, trails), `physics-sim` (rigid bodies, **pre-cut destruction triggered on a frame**, baking) |
| Looks | `realistic-style`, `stylized-style`, `anime-style`, `isometric-style`, `cartoon-style`, `comic-book-style`, `manga-style`, `painterly-style`, `hand-painted-style`, `stop-motion-craft-style`, `noir-style`, `minimalist-style`, `vector-style`, `frutiger-aero-style`, `analog-found-footage-horror` (VHS, CRT, handheld) |
| Moods | `cozy-wholesome-mood`, `dark-gritty-mood`, `dream-surreal-mood`, `neon-retrofuturism`, `brutalist-mood` |
| Worlds | `sci-fi-punk-worlds`, `historical-worlds`, `fantasy-worlds`, `biome-worlds`, `apocalypse-worlds` |

## When to use it

- **Matching a reference:** rebuilding a frame from a photo or a concept still, such as a Signature Heist environment or a landmark from a photograph. `reference-image-match.md` is the best part of the pack: camera first, a written gap list after each pass, and an honest report of what still differs.
- **Choosing and holding a look** for a Blender film: give the agent one look plus one mood (for example `noir-style` + `dark-gritty-mood`, or `isometric-style` + `cozy-wholesome-mood`) and it gets concrete rules for shapes, palette, lighting and materials.
- **Landmark and assembly films:** `physics-sim`'s pre-cut, frame-triggered destruction for collapses, `archviz` for clean architectural frames, `camera-cinematography` for motivated moves.
- **Pair with execution skills:** these say what to do; EL4CTEO's `blender-core`, `blender-rendering`, `blender-time-of-day` and `blender-asset-qa` (in `../blender-agent-skills/`) say how in Blender 5.x and check the result with numbers. Where the two disagree on an API detail, trust EL4CTEO's (tested on 5.3).

## Installing

Copy **everything in `skills/`, including the `references/` folder**, into `~/.claude/skills/`: the skills read the shared method as `../references/…`, so it must sit beside them. That puts a folder named `references` in your skills folder; it has no SKILL.md and is not loaded as a skill. Live execution needs [Blender MCP](../../tools/blender-mcp/NOTES.md) (the same `ahujasid/blender-mcp` server this pack expects).

```bash
cp -r skills/* ~/.claude/skills/                          # macOS / Linux / WSL
Copy-Item -Recurse -Force skills\* $HOME\.claude\skills\   # Windows PowerShell
```

The general names (`lighting`, `rendering`, `materials`, `compositing`) can collide with skills from other packs; check `~/.claude/skills/` first and rename a folder (and its `name:`) if needed.

## Things to know

- **Written for games first.** The director's brief asks about platform and polycount; for a film answer "Cinematic" and skip the budgets. Its routing tables also name skills not copied here (modelling disciplines, retopology, UVs, rigging, game export, genre packs, horror packs); for those, use EL4CTEO's equivalents or install upstream.
- **Thin in places.** The look, mood and world skills are 16–40 lines each: useful direction, not recipes. The shot-craft skills run 70–240 lines with their references.
- **Not tested here.** Nothing to run; the pack is guidance only. The settings it quotes (AgX, EEVEE preview, pass names) match Blender 4.x/5.x, but check against `blender-core`'s 5.x API table.

## Changes from upstream

- **Copied unchanged:** 37 skill folders and the shared `references/` from `.claude/skills/`, and the licence. Upstream keeps an identical copy in `.cursor/skills/`; only one is here.
- **Left out (scope):**
  - Modelling and asset-production skills that overlap `blender-agent-skills`: `blender-modeler`, `hard-surface`, `prop-artist`, `vehicle-artist`, `vegetation-artist`, `character-artist`, `creature-artist`, `character-archetypes`, `sculpting`, `retopology`, `uv-workflow`, `texture-workflow`, `hair-groom`, `cloth-sim`, `rigging`, `animation`, `geometry-nodes`, `procedural-modeling`, `scene-assembly`, `qa-review`.
  - Game delivery: `asset-optimization`, `lod-pipeline`, `collision-proxy`, `export-pipeline`, `unity-export`, `unreal-export`, `godot-export`.
  - The 13 game-genre skills and `visual-console-eras`.
  - Styles built around imitating specific games: `horror-style`, `indie-horror-aesthetics`, `psx-horror-style`, `lowpoly-style`, `voxel-style`, `hd-2d-style`, `pixel-art-style`, `retro-8bit-style`, `retro-16bit-style`, `chibi-style`, `liminal-space-style`, and the horror sub-packs (`cosmic-eldritch-horror`, `body-horror-style`, `folk-horror-style`, `mascot-puppet-horror`, `dream-weirdcore-style`).
  - The Next.js docs site, README images, Cursor and MCP config files, and the plugin manifests.
