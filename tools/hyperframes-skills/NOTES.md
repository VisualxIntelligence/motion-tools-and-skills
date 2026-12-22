# HyperFrames official skills — notes

**Source:** [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) @ `83e7082` (22 Dec 2026), CLI and packages 0.10.63. Apache-2.0. First read 26 November 2026 at 0.9.99, updated 22 December 2026. **Nothing is copied**: the skills move with each CLI release and must match the CLI that runs them, so install them rather than vendor them.

Several skills here build on HyperFrames (`hyperframes-motion-reel`, `cinetic`, `animated-diagrams`, `saas-motion-video`, `starters/hyperframes-motion-library/`, `starters/herk-edit-kit/`), but until now nothing said which official skill to reach for. This table does.

## The nine skills

| Skill | Use it when | Notes |
|---|---|---|
| `hyperframes` | Any HyperFrames video: read first | The render contract (time-pure page, one paused timeline), the work loop, and what each kind of video needs. **Core** |
| `hyperframes-cli` | Scaffolding, `check`, timeline edits, preview, render, share, project history, recovering from a failed run | **Core** |
| `hyperframes-registry` | **Before hand-building any named visual**: about 450 ready blocks installed as editable source (transitions, overlays, titles, kinetic type, captions, charts, map overlays, 3D, camera moves) | `npx hyperframes add <block>`. Check it before writing a CRT pass, a glitch or a bar chart from scratch. **Core** |
| `media-use` | Getting music, SFX, images, icons, logos, voice-over, transcripts, cutouts, grades and looks, and mixing placed audio | Free with a HeyGen sign-in (music catalogue, asset search, 3 min/month of voice); or local tools: Kokoro TTS (`npx hyperframes tts`), MusicGen, FLUX. It also offers paid HeyGen generation. **Core** |
| `reverse-any-video` | Rebuilding a video file as an editable project that matches the original frame for frame (`npx hyperframes measure cuts`, `diff`) | **A HyperFrames Pro feature.** People on screen are re-shot as HeyGen avatars. Only reverse videos you have the rights to; for studying a reference, [`tools/film-analysis/`](../film-analysis/NOTES.md) and [`skills/awwwards-motion-study/`](../../skills/awwwards-motion-study/NOTES.md) need no licence |
| `style-sampling` | A new episode in a proven explainer style on your topic: Collage, Finance, Animated Science, 3D Brand, 3D True Crime | Compare with the eight grammars in [`docs/guides/explainer-grammar/`](../../docs/guides/explainer-grammar/NOTES.md); one video to copy is `reverse-any-video` |
| `remotion-to-hyperframes` | Porting Remotion, Motion Canvas, Lottie, three.js, p5 or canvas work (or Manim, After Effects or Blender renders) into HyperFrames, checked frame by frame | The way out of Remotion's company-licence limit for a piece already built in Remotion. Install on demand |
| `figma` | Using a Figma design, frame, logo or brand in a video (assets, tokens, components, storyboard frames read as states) | Pairs with the connected Figma MCP. Install on demand |
| `slideshow` | A deck to present live (`hyperframes present`) rather than a rendered video | Install on demand |

## New since our first read (22 December 2026)

- **The nine skills are the same.** A tenth, `agent-wrapped` (a "year in review" film made from your own agent history), sits under `skills/community/` and installs by name. It reads local chat history, so decide what it may see first.
- **The registry** holds 213 blocks and 239 components. Seven newer 3D and title blocks carry their own `SKILL.md`: `glass-shard-title`, `wireframe-portal-title`, `canopy-part-title`, `code-slice-hero`, `cuboid-carousel`, `orbit-card`, `frost-sequence-camera-orbit`.
- **Five in-house skills on cuts between scenes** are not in the normal install. We keep a copy in [`skills/hyperframes-seams/`](../../skills/hyperframes-seams/NOTES.md).
- **A separate community repo**, [hyperframes-community-skills](https://github.com/heygen-com/hyperframes-community-skills) @ `ba7a0bb`: eight skills, reviewed less strictly. Worth a later look: `camera-3d-captions` (captions in depth around a speaker) and `vox-explainer` (compare with [`vox-director`](../../skills/vox-director/NOTES.md)).

## Install

```bash
npx skills add heygen-com/hyperframes        # pick "Core Skills" in the picker
npx hyperframes skills update                # or: install the core set matching your CLI version
```

`skills add` reads a registry copy that can lag `main` by hours; `npx hyperframes skills update` installs from the release tag that matches the CLI, which is safer. As a Claude Code plugin: `claude plugin install hyperframes@hyperframes`, then turn on auto-update under `/plugin` → Marketplaces. Run project-local installs from the video project's folder.

## Cautions

- **Usage notes.** Some skills (`reverse-any-video` among them) send HeyGen a usage event at the start, tied to your account if signed in, after telling you once. Say no to skip it.
- **Never run `npx skills add … --all` inside a HyperFrames checkout.** Upstream warns that it deletes uncommitted work under `skills/`.
- **Credits.** `media-use` is written to plan for the best result rather than the cheapest. If cost matters, say so up front or give a credit limit.
- **Cloud render.** `reverse-any-video` ends with `npx hyperframes cloud render`. For client footage, render locally with `npx hyperframes render` instead.
- **Arabic.** The skills say nothing specific about right-to-left text. Follow the RTL rules in [`docs/techniques.md`](../../docs/techniques.md#arabic-and-right-to-left-text) and test shaping in a still before rendering.
- **Not tested here.** Installing and running the skills needs the CLI and, for some, a HeyGen sign-in.
