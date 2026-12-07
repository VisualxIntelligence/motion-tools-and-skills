# marketing-videos — notes

**Source:** [sub-level/marketing-videos](https://github.com/sub-level/marketing-videos) @ `696073f` (6 Oct 2026). MIT, © 2026 Sub Level ([LICENSE](LICENSE)). Copied 1 December 2026.

## What it is

**A working Remotion project for launch films that mix code with AI footage**, with five project skills in `.claude/skills/` that load only when Claude Code is opened in this folder:

| Skill | Does |
|---|---|
| `remotion-marketing-video` | Scene structure, timing maths, kinetic captions and typed lines, springs, dual 16:9/9:16 output, light/dark editions; **variants are props**, so one scene tree ships many editions |
| `motion-from-reference` | **Measure a reference film frame by frame instead of eyeballing it**: cap heights, per-letter arrival frames, hold lengths, the one continuous move. Copy the grammar, never the content |
| `ai-cinematic-broll` | Filmed-looking AI shots (characters, places, product worlds, a UGC presenter) through the **Higgsfield MCP** or any image-reference + image-to-video provider, with a **stills-first approval gate** before any video credits are spent |
| `device-3d-stage` | A real 3D phone, laptop or watch in the composition with actual product recordings on its screen; the camera tells the story |
| `video-audio-stack` | Three audio layers (music bed, transition impacts, tactile UI sounds), frame-keyed volume curves, music checks with ffmpeg |

Plus `docs/process.md` (brief → measured reference → look bible → what is code and what is footage → stills gate → build → score → review → render → variants), `docs/gotchas.md`, three case studies, and two brand-neutral example films in `src/`.

## Why it is here

- **The code-plus-AI-footage launch film**, which no other entry in the repo covers end to end. We already have the Higgsfield connector.
- **`motion-from-reference`** is the most concrete method we have for "make it feel like this video". It pairs with [`../../tools/film-analysis/`](../../tools/film-analysis/NOTES.md), and the same approach is in [`../../skills/awwwards-motion-study/`](../../skills/awwwards-motion-study/) for websites.
- **Kept as a starter, not a skill:** its skills are project skills, so they don't compete with the launch-film skills in `~/.claude/skills/` (see [`../../docs/choosing-a-skill.md`](../../docs/choosing-a-skill.md)).

## Needs and cautions

- Node 20+, `npm install`, `npm run dev` (Remotion 4.0.454). The two example films are pure code and need no provider.
- **Remotion needs a company licence for organisations of 4+ people.**
- **AI footage costs credits.** Keep the stills-first gate; check the cost with Higgsfield's estimate tools before each batch.
- **Music and SFX come from Epidemic Sound** (`.mcp.json.example`, a paid subscription). Use our ElevenLabs track or other licensed audio instead; the audio stack's rules still apply.
- No real people in AI footage for newsroom work.

## Not tested here

The sandbox does not run downloaded code. First run: `npm install && npm run dev`, then render one example film.

## Changes from upstream

- **Copied:** the project skills, docs, `src/`, `public/`, `scripts/`, the configuration files and `.mcp.json.example`.
- **Left out:** the lockfile, the GitHub workflow and `CONTRIBUTING.md`.
