# blender-kiln — notes

**Source:** [elithril/blender-kiln](https://github.com/elithril/blender-kiln) @ `63c229f` (23 Nov 2026), version 3.0.0. MIT, © 2026 Nicolas Dolphens. Found through [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code). **Nothing is copied**; it installs as a Claude Code plugin. Notes written 1 December 2026 from its README and licence table.

## What it is

**Describe an object, or show a photo of it, and get a clean 3D asset back.** A Claude Code skill on top of a Blender MCP server (ahujasid's `mcp-for-blender` or the Blender Foundation's official Blender Lab MCP, which is the one behind Claude's Blender connector). It gives the agent a production method: source, model by script, clean up, texture from CC0 scans (Poly Haven first, procedural second), optimise, validate, export as GLB, FBX, USDZ or STL at real size.

| Command | Does |
|---|---|
| `/kiln <brief>` | A new asset from words ("a hanging iron lantern for a medieval inn, stylised, for the web") |
| `/kiln Rebuild the lamp in ./lamp.png` | Rebuilt from one photo by script; scored against the real object (0.72–0.95 on upstream's bench) |
| `/kiln optimize ./generated.glb` | Repairs and lightens a mesh from any generator (Tripo, TRELLIS, Hunyuan) with Draco and WebP, then runs the Khronos validator |
| `/kiln animate SK_Cat.glb walk, idle` | Cycles on a rigged character; scripted quadruped cycles |
| `/kiln texture` | Textures a white mesh from CC0 scans |
| `/kiln studio` | **Kiln Studio**: a browser viewer where you pin a note on the model and Claude fixes that spot |

Every asset gets a production log (`<name>_log.md`) with the source and licence of each part.

## Why it is useful

- **Props for our 3D films**: the Signature Heist environments, the landmark-assembly films, product shots. Kiln makes the individual objects; [`../../skills/blender-agent-skills/`](../../skills/blender-agent-skills/NOTES.md) and [`../../skills/blender-art-direction/`](../../skills/blender-art-direction/NOTES.md) build and light the shot.
- **`/kiln optimize`** is the step after [`../mesh-pipeline/`](../mesh-pipeline/NOTES.md)'s Tripo models when they go into a three.js film: smaller files, checked GLBs.
- **The licence log** answers "can we broadcast this?" per asset.

## Install and cautions

```
/plugin marketplace add elithril/blender-kiln
/plugin install blender-kiln@blender-kiln
/kiln setup
```

Needs Blender 4.4+ (5.2 tested), a Blender MCP server, Python 3, and `npm install -g @gltf-transform/cli`. No GPU needed on the default path (Claude scripts Blender).

- **Licences per source** (upstream's table, read 16 Oct 2026): scripted geometry and Poly Haven scans are clear for commercial use. **Avoid for client or newsroom work:** UniMate text-to-motion (checkpoints CC BY-NC), TRELLIS.2's background remover RMBG-2.0 (CC BY-NC; send a cut-out with alpha instead), Hunyuan3D (not licensed in the EU, UK or South Korea), and Sketchfab models under NC or ND licences.
- **Cost:** upstream measured about US$4–14 of API-equivalent usage per photo rebuild; review rounds roughly double it.
- Kiln Studio loads three.js from jsDelivr, so it needs a network connection.

## Not tested here

No Blender in the sandbox.
