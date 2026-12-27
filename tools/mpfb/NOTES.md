# mpfb — notes

**Source:** [makehumancommunity/mpfb2](https://github.com/makehumancommunity/mpfb2) @ `30c159e` (20 December 2026), version 2.0.18. Read 27 December 2026. **Nothing copied.** MPFB's code is GPL-3.0-or-later, its bundled assets are CC0, and the MakeHuman team claims nothing over what you make with it.
**The scripts here** are ours (MIT) and call MPFB inside your Blender.

> **Not run with MPFB itself yet.** `make_people.py` was checked against MPFB's source and run in Blender with a stand-in. Make one person and look at them before relying on it.

## What it does

MPFB is MakeHuman as a Blender add-on: sliders for age, sex, height, weight and muscle, then a skeleton, skin, hair and clothes. `make_people.py` drives it from a short JSON list, so an agent can make a construction crew or hotel guests in one go: **one FBX per person for Unreal, and one `.blend` with everybody still editable**.

## When to use it

- **Middle-distance and background people** in Blender or Unreal: site crews, guests, passengers, a queue.
- **An anonymous figure** for an explainer, with nobody's likeness to clear.
- **Not close-ups.** MetaHuman in Unreal is far better for faces.
- **Not movement.** You get a skeleton, not a walk. Pick the `mixamo` rig to use Mixamo clips or [`mixamo-retarget`](../mixamo-retarget/NOTES.md); record your own with [`freemocap`](../freemocap/NOTES.md).

| | mpfb | [`gnm`](../gnm/NOTES.md) | MetaHuman |
|---|---|---|---|
| Hair and clothes | Yes, with the asset pack | No | Yes |
| Skeleton | Mixamo, game engine, Rigify and others | 64 joints | Unreal's own |
| Best at | Crowds and mid shots | Face motion from a video | Close-ups |

**Newsroom rule:** use invented people. Don't model a real person, and label a reconstruction as one.

## Setup

1. Blender 4.2 or newer. Edit → Preferences → Get Extensions → search **MPFB** → install and enable.
2. Install the [MakeHuman system assets](https://static.makehumancommunity.org/asset_packs/makehuman_system_assets.html) pack: download the ZIP, then MPFB's **Start here** panel → **Install pack from zip**. Without it people have no skin, hair or clothes.
3. See what you have, then make people:

```bash
blender -b -P make_people.py -- --list
blender -b -P make_people.py -- people.example.json --out people
```

| In the JSON | Means |
|---|---|
| `gender`, `age` | `woman`/`man`, `child`/`adult`/`older`/`old`, or a number from 0 to 1 |
| `height`, `weight`, `muscle`, `proportions` | 0 to 1, with 0.5 in the middle. **Not metres:** the report prints the real height |
| `count`, `vary`, `seed` | Several similar people, each slightly different; the same seed gives the same crowd |
| `rig` | `game_engine` for Unreal (default), `mixamo` for Mixamo clips |
| `skin`, `hair`, `clothes` | File names from `--list` |

Hard hats and hi-vis are not in the standard pack. Look through MakeHuman's community packs and **check each licence**, or model the hat once and parent it to the head bone.

## Traps

- **`gender` 0 is female, 1 is male** in MPFB's data. A comment in its first sample script has it the other way round.
- **MPFB's package name changes with where it was installed from,** so a plain `import mpfb` fails. `mpfb()` in our script finds it.
- **Materials in the FBX are a best effort,** as MPFB says itself. Expect to rebuild skin and cloth in Unreal.

## Tested here

Linux, 27 December 2026.

- `check_api.py`: all 12 MPFB functions the script calls exist in 2.0.18 and take those arguments; it fails, as it should, on a copy with two of them changed. Run it after an MPFB update.
- `make_people.py` in Blender 5.3.1 with a stand-in that has the same functions and makes boxes: seven people, seven FBX files that open again, a repeatable crowd, and clear refusals for a wrong word, a height in metres, two people with one name, a missing garment, and MPFB not installed.

**Not tested:** MPFB itself, how the people look, the asset pack, Unreal, Windows.
