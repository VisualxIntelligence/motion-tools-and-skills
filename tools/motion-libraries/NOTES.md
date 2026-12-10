# Motion libraries: math, d3-interpolate, audiowaveform — notes

From the twentieth survey (10 December 2026): a list of 16 "brief → block out → animate → add effects → mix → deliver" repos. Twelve were already in the repo (see [`../../docs/reference-only.md`](../../docs/reference-only.md#27-twentieth-survey-reviewed-not-copied)). These three fill small gaps. **Nothing is copied**; each installs from upstream.

## pmndrs/math: seeded noise, springs and easing that a frame-exact film can trust

**Source:** [pmndrs/math](https://github.com/pmndrs/math) @ `14f5152` (3 Dec 2026); npm `math` 0.1.0. MIT, © 2026 Isaac Mason (Poimandres).

A small, allocation-free maths library for the web: vectors, quaternions and matrices as plain arrays, shape queries and geometric algorithms, plus the four modules that matter for motion:

| Import | Use in a film |
|---|---|
| `math/random` | **Seeded generators** (`mulberry32`, `isaac32`, `isaac64` and others): the same seed gives the same particles, scatter and jitter on every render. Never `Math.random()` in a film |
| `math/noise` | Perlin, simplex and Worley noise in 2-D and 3-D with fractal helpers: drift, wobble, terrain, flow fields as a function of `(x, y, t)` |
| `math/time` | Easing functions and **springs stepped by an explicit `delta`** (`spring.update(state, target, smoothTime, dampingRatio, delta)`, `spring.damp`, `dampAngle`, `spring2`/`spring3`). Step with `delta = 1/fps` from frame 0 and the result is the same every render |
| `math/ik` | FABRIK inverse kinematics in 2-D and 3-D: an arm, a crane, a cable or a tail that reaches for a target |

It ships an agent skill (`skills/math/SKILL.md`): `npx skills add pmndrs/math --skill math`. The skill is a coding style (plain data, `out`-first functions, no allocation in hot loops, how to cross into three.js), not motion direction, so install it only for projects that use the library.

**Cautions:** version 0.1.0 (Dec 2026), so pin the version. The npm name is just `math`, so check that `npm install math` gets the pmndrs package (its repository field should point to pmndrs/math). It overlaps three.js's own `MathUtils`/`Vector3`; use it for the seeded, noise and spring parts.

## d3-interpolate: colour and zoom transitions that look right

**Source:** [d3/d3-interpolate](https://github.com/d3/d3-interpolate) @ `2f4cba6` (2 Nov 2026); npm 3.0.2. ISC, © 2010–2026 Mike Bostock.

Interpolators that blend numbers, colours, strings, arrays and nested objects. It is already used in [`../../docs/guides/iart-motion-fundamentals/color-motion/`](../../docs/guides/iart-motion-fundamentals/color-motion/SKILL.md) for colour; two parts are worth knowing on their own:

- **Colour in a perceptual space:** `interpolateLab` and `interpolateHcl` (with `quantize` for steps) avoid the muddy midpoints of RGB fades, for a chart that changes colour or a map that heats up over a timeline.
- **`interpolateZoom`**: van Wijk and Nuij's "smooth and efficient zooming and panning". Given two views `[x, y, width]`, it returns a path that zooms out, travels and zooms in, with a recommended duration. **The best camera move for a map in a news film** (from a country to a city to a street), and it works with any renderer: feed the interpolated view to an SVG `viewBox`, a canvas transform or a three.js orthographic camera.

Pure functions of `t`, so frame-exact by construction.

## audiowaveform: waveform data and images from audio

**Source:** [bbc/audiowaveform](https://github.com/bbc/audiowaveform) @ `9edb233` (Aug 2025), version 1.10.3. **GPL-3.0**: fine to run as a command-line tool; don't copy its code into our repo. Windows binaries are on its releases page.

The BBC's C++ tool that reads WAV, MP3, FLAC, Ogg Vorbis or Opus and writes **waveform peak data** (binary `.dat` or `.json`, at a chosen samples-per-pixel zoom, optionally per channel) or a **PNG of the waveform** at a given time offset and zoom.

- **Audio on screen in a film:** a leaked call, an interview clip or a podcast quote drawn as a waveform that plays in sync. Load the JSON peaks into a canvas or SVG and reveal them by frame number. Exact and light, instead of computing peaks in the browser.
- **Audiograms:** together with [`../../skills/ffmpeg-skill/`](../../skills/ffmpeg-skill/NOTES.md)'s `waveform` and captions.
- `audiowaveform -i input.wav -o output.json --pixels-per-second 30` gives one peak pair per frame at 30 fps. (`awf` in the README is only a shell alias for its Docker image.)

## Not tested here

None of the three was installed or run in the sandbox.
