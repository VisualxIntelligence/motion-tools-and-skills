# camera-shake — notes

**Data:** nine recorded shakes from [EatTheFuture/camera_shakify](https://github.com/EatTheFuture/camera_shakify) @ `a59d9f9` (7 February 2026), `shake_data.py`, **CC0** ([LICENSE-DATA.md](LICENSE-DATA.md)). Read 27 December 2026.
**Code:** ours (MIT). The add-on's own code is GPL-3.0, so none of it is copied.

## What it does

Adds the shake of a real camera to a clean move, in Blender, three.js, flat HTML (HyperFrames, GSAP, canvas) and, untested, Unreal. Until now the repo only had a made-up one: `handheld()` in [`motion-designer`](../../skills/motion-designer/reference/effects.md), which is a sum of waves.

| Shake | Loop | Aim, typical and peak | Camera moves | Picture moves at 1080p, 35 mm | Good for |
|---|---|---|---|---|---|
| `zeek` | 16.7 s | 0.1°, 0.2° | no | 3 px | A tripod that is only just alive |
| `wedding` | 6.7 s | 0.3°, 0.5° | 0.4 cm | 8 px | A careful operator; interviews |
| `closeup` | 18.2 s | 0.5°, 1.0° | 0.3 cm | 15 px | **Start here.** Observational documentary |
| `walk` | 5.1 s | 0.7°, 1.3° | 4 cm | 22 px | Following someone; a site visit |
| `spaceship` | 6.0 s | 0.8°, 1.7° | no | 25 px | Rumble, machinery, an engine |
| `car-window` | 6.7 s | 1.0°, 2.5° | 2 cm | 33 px | Shooting from a vehicle |
| `run` | 2.7 s | 2.2°, 4.6° | 3 cm | 70 px | Running; a very short loop, so it repeats visibly |
| `investigation` | 15.5 s | 3.2°, 5.7° | 14 cm | 103 px | Searching a room; the framing wanders |
| `bike-gravel` | 5.2 s | 5.7°, 14° | no | 187 px | Violent. A second at most |

## When to use it

- **To make a 3D or AI-looking move feel filmed:** construction and architecture walk-rounds, documentary reconstructions, war-room or control-room scenes.
- **To glue graphics to footage** that is itself handheld.
- **Not on bright interface promos** ([`video-shotcraft`](../../skills/video-shotcraft/NOTES.md) forbids it) **or slow premium product moves** ([`3d-product`](../../skills/3d-product/references/camera-motion.md) measured why).
- **Not on a real news photo or real footage** to suggest a camera that wasn't there.

Start at `strength` 0.4 to 0.6. Full strength is what the operator's hands did, and it reads as more on a big screen.

## Using it

Everywhere, the clean move stays on a parent and the camera under it carries only the shake. Delete the shake and the move is as it was.

**Blender** (5.2 and 5.3)

```python
import sys; sys.path.insert(0, r"C:\path\to\tools\camera-shake")
import blender_shake
blender_shake.add("ShotCam", "closeup", strength=0.6)      # adds ShotCam_shake and makes it the active camera
blender_shake.remove("ShotCam")
```

**three.js:** put the camera in a group, animate the group, and call `shake.three(camera, t)`.

**A flat stage** (HTML, SVG, canvas), from the film's own clock:

```js
import { loadShake } from "./shake.mjs";
const shake = loadShake(await (await fetch("shakes.json")).json(), "closeup", { strength: 0.6 });
stage.style.transform = shake.css(t);        // slides, turns and zooms the stage, already enlarged so no edge shows
```

`shake.overscan` says how much bigger the stage is drawn (1.03 for `closeup` at 0.5, 1.44 for `bike-gravel`). Pass `width` and `height` for 9:16. Keep captions, straps and logos outside the shaken stage.

**Anything else:** `python shake.py bake closeup --fps 25 --seconds 8 --strength 0.6 -o shake.csv` writes one row per frame.

**Unreal:** `unreal_shake.py` adds a Transform track to a Cine Camera that is attached to the actor carrying the move. The steps are at the top of the file.

| Option | Does |
|---|---|
| `strength` | Scales everything |
| `position` | Movement only; 0 leaves just the rotation, which is safer close to walls |
| `speed` | 0.7 feels heavier, 1.3 more nervous |
| `offset` | Seconds into the recording. Give each shot its own, or cuts will show the same wobble |
| `fade_in`, `fade_out` (Python), `gain` (JavaScript) | Start or stop shaking inside a shot |
| `centre` | On by default: the average framing stays where you put it. Off gives the raw recording |

## Traps

- **Rotation order.** The data turns about X, then Y, then Z. Blender calls that `XYZ`; three.js calls it `ZYX`. The players handle it; a hand-written one must too.
- **Loops are short.** Under `run` or `walk`, a shot longer than the loop repeats. Change `offset` at a cut.
- **Motion blur.** Turn it on in 3D for the four stronger shakes, or they strobe.

## Tested here

Linux, 27 December 2026.

- `node test.mjs`: all nine loop without a jump; the flat version stays within 1.5 px of a real 3D camera; no stage edge ever shows; JavaScript and Python agree.
- Blender 5.2.6 and 5.3.1: the shaken camera lands where the data says (within 0.000001), the original camera is untouched, timeline markers follow, centimetre scenes scale correctly, `remove` leaves nothing behind.
- three.js r188 gives the same rotation. The Unreal conversion was checked against Unreal's published rotation formula.
- Chrome: 60 frames of `walk` on a flat stage, no edge visible.

**Not tested:** `unreal_shake.py` inside Unreal, Windows, a finished film. Position is taken as metres because the add-on divides it by Blender's scene unit.
