# procedural-film — notes

**Source:** [MengTo/Skills](https://github.com/MengTo/Skills) @ `ce62413` (7 Dec 2026), `agent-skills/procedural-film/`. MIT, © 2026 Meng To ([LICENSE](LICENSE)). Copied 7 December 2026.

## What it is

Eight short, dense skills written from *What the Hand Remembers*, Meng To's first-person short made in Three.js, about a pair of hands moving between human and mechanical bodies. The short restages scenes from a film by John Derham, who is credited. They are written guidance, about 3,000 words in all, with no code to install.

| Folder | Use it to |
|---|---|
| `direct-procedural-short-films/` | **Direct the film, not the shots.** Write the change the audience should notice; record each beat as verb, object, visible change and frame; cut cheap frames to the real soundtrack first; separate a shot's local time from its place in the cut; give each repeated image a new job; screen once with sound muted and once without picture |
| `design-motion-for-shot-transitions/` | Carry one shot into the next through a reflection, a matched shape, a gesture or a change of speed: mark the last clear outgoing pose and the first incoming one, try 6–12 frames at 24 fps for a snap, sub-frame motion blur averaged in linear light, chromatic aberration that tapers to zero as the camera settles; step through the seam |
| `block-first-person-camera-motion/` | Head turns, tabletop push-ins and precise landings for a first-person camera that never drifts or floats |
| `animate-human-and-robot-hands/` | Grip contact, thumb opposition, finger length and wrist-to-cuff continuity for human, gloved and mechanical hands |
| `render-eyewear-and-lens-distortion/` | Spectacles going on, with the scene refracted inside each lens |
| `design-spatial-ar-readouts/` | AR type, measurement brackets and reticles that stay attached to a real object and legible in moving shots |
| `project-surface-dot-grids/` | Perspective-correct dotted scans on windows, walls and floors that stay attached during camera moves |
| `light-photorealistic-threejs-sets/` | Scale, geometry, wear, grounding and light that stop a Three.js set looking synthetic |

## Why it is here

- **The first craft guidance in the repo for a 3D short made in Three.js**, as opposed to a motion-graphics piece. The direction and transition skills apply to any of our films; the "verb, object, visible change, frame" beat sheet is a better storyboard format than the shot lists in our build notes.
- **AR readouts and dot grids** are the look of tech explainers: a label locked to a chip on a board, a scan across a server hall.
- For a 3D short in Blender instead, see [`../../starters/escapement/`](../../starters/escapement/NOTES.md); for which to use when, [`../../docs/choosing-a-skill.md`](../../docs/choosing-a-skill.md).

## Installing

Each subfolder is a skill. Copy the ones you need to `~/.claude/skills/` (start with `direct-procedural-short-films` and `design-motion-for-shot-transitions`). They are short, so they cost little context.

## Changes from upstream

- **Copied:** all eight `SKILL.md` files and the folder's README; the repo's `LICENSE` added.
- **Left out:** the `agents/openai.yaml` files (Codex display metadata).
