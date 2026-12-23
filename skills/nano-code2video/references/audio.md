# Procedural Audio (`numpy` / `scipy`) Reference (Adapt, Do Not Expand)

Where it lives: Python main script (2D, `moderngl`) → inline section, `audio.py` only if `> ~120` lines; browser/JS and Blender → `audio.py` (runs in <1 s, decoupled from scene edits, with its own cue table); C++ → synthesized inside `render.cpp`. Vectorized, written to `build/audio.wav` (`render.sh` creates `build/`):

```python
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
DUR = 24; SR = 44100; TAU = 2 * np.pi; N_SAMPLES = int(round(DUR * SR))
span = lambda d: np.arange(int(round(d * SR))) / SR
def filt(x, fc, btype='low'): return lfilter(*butter(2, fc / (0.5 * SR), btype=btype), x)
def note(m, d): t = span(d); return np.sin(TAU * 440 * 2 ** ((m - 69) / 12) * t) * np.exp(-5 * t)
mix = np.zeros((2, N_SAMPLES), dtype=np.float64)
def put(x, t0, g=1, pan=0.5):
    i = max(0, int(round(t0 * SR))); n = max(0, min(len(x), N_SAMPLES - i))
    if n: mix[0, i:i+n] += x[:n] * g * (1 - pan); mix[1, i:i+n] += x[:n] * g * pan
# cues: for t0, m, g, pan in [(0, 57, .5, .3), ...]: put(note(m, 3), t0, g, pan)
peak = float(np.max(np.abs(mix)))
assert np.isfinite(peak) and peak > 1e-3 and mix.shape == (2, N_SAMPLES)
wavfile.write('build/audio.wav', SR, (mix.T / max(peak, 1.0) * 0.88 * 32767).astype(np.int16))
```
The `assert` fails loudly on `NaN`/`Inf`, silent audio, or a length other than `N_SAMPLES` (cut reverb tails with `[:N_SAMPLES]`); `put()` keeps every write inside `[0, N_SAMPLES)`; no muxer stream-truncation flags.

| Verbose Pattern (Avoid) | Token-Compact Equivalent (Prefer) |
|---|---|
| `def lp(x,f): ...; def hp(x,f): ...; def bp(x,f): ...` | `def filt(x, fc, btype='low'): ...` |
| `n = int(d*SR); t = np.arange(n)/SR` repeated | `t = span(d)` |
| `NOTES = {'D2': 38, 'E2': 40}` + per-bar dicts | MIDI integers + `CHORDS[bar % len(CHORDS)]` |
| Muxer truncation flags hiding A/V length drift | Exact `N_FRAMES = round(DUR*FPS)` & `N_SAMPLES = round(DUR*SR)` |
