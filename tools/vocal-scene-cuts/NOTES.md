# vocal-scene-cuts — notes

**Source:** [animede/h3-creator-studio](https://github.com/animede/h3-creator-studio) @ `8105cfd` (29 Nov 2026, v1.4.1), `studio/mvtools/analyze.py` and `separate.py`. Apache-2.0, © 2026 YUZUKI ([LICENSE](LICENSE), [NOTICE](NOTICE)). Copied and translated into English 29 November 2026. The rest of the studio is an app you install; it is described below, not copied.

## What it does

**Cuts a song into scenes of 5–10 seconds, at places where a cut feels right**, so each scene can be one AI video clip. AI video models make short clips (Seedance 2.5: 4–30 s; MiniMax H3: 4–15 s; Kling and others similar), so a music video built from them needs the song split first. Cutting every 8 s lands cuts mid-word; this lands them in a breath or a gap in the singing, on a bar line, or at a change of chords.

| Script | Does |
|---|---|
| `separate.py` | Song → `vocals.wav` + `accompaniment.wav` with Demucs `htdemucs` (fixed seed, so the same song gives the same stems). One JSON line on stdout. |
| `scene_cuts.py` | Song + vocal stem → a scene list. No lyrics or speech recognition. |

How `scene_cuts.py` chooses (all constants are upstream's, unchanged):

| Candidate cut | Score |
|---|---|
| Silence in the vocal (≤ −38 dB below its peak) | 100 |
| Deep dip in the vocal (≤ −28 dB) | 68 |
| Section change (top 10% of chroma change) | 46 |
| Breath (broadband, unvoiced) | 42 |
| Soft dip (≤ −20 dB) | 36 |
| Bar line / beat | 26 / 10 |

Candidates within 0.22 s are merged and their scores added (so "bar + silence" beats either alone, and several silent frames in one gap add up: the first cut in the test scored 400). Dynamic programming then picks the path through the whole song with the best total: each cut earns its score, each scene costs 18, and each second away from the target length costs 5 (more below 7 s). If no path fits, it splits evenly. Songs with no singing are detected and cut on bars and chord changes only.

```json
{"duration": 45.0, "bpm": 75.0, "has_vocals": true,
 "scenes": [{"index": 1, "start": 0.0, "end": 7.35, "duration": 7.35, "vocal_ratio": 0.797,
             "kind": "vocal", "boundary_kind": "fallback+silence", "boundary_score": 400.0}, ...]}
```

`kind` is `vocal` (lip-sync or a singer on screen) or `instrumental` (b-roll, scenery, graphics): use it to decide what each shot shows.

## When to use it

- **Music videos from AI clips**: a Higgsfield/Seedance or H3 music video, or the AI shots in a mixed piece like OVERLOAD or the landmark films. Run it before writing the shot list, then write one prompt per scene with that scene's exact `duration`.
- **Lip-sync scenes**: cutting in a breath means no clip starts or ends mid-word, which is where lip-sync looks worst.
- **Not needed for code-rendered films**, which cut on any frame; use [`../song-analysis/`](../song-analysis/NOTES.md) for beats, downbeats, stems and word timing there. The two work well together: `song-analysis` gives the beat grid and words, this gives the clip boundaries.

## Requirements and use

```bash
pip install librosa soundfile                 # scene_cuts.py
pip install demucs soundfile                  # separate.py (pulls in torch; CUDA torch on the RTX 4090 is much faster)
ffmpeg -i song.mp3 -ar 44100 -ac 2 song.wav
python separate.py song.wav stems/            # stems/vocals.wav, stems/accompaniment.wav
python scene_cuts.py song.wav stems/vocals.wav --min 5 --max 10 --target 8 --dump stems/analysis.json
```

- `--min/--max/--target` set the clip lengths. For Seedance 2.5 you could allow `--max 15`; keep `--min` at 4 or more, since most models' shortest clip is 4–5 s.
- `--dump` writes every candidate with its reason and the vocal loudness, for checking a cut you don't like.
- Any vocal stem works, including one from `song-analysis`'s Demucs or roformer run.
- **Frame-snap the times** to your frame rate before building the edit, and trim each AI clip to its scene's exact length (models often return a few frames more or less).

## Tested here (29 Nov 2026, Linux, Python 3, librosa 1.0.1)

- **On a synthetic 45 s song** (kick at 120 BPM, chord changes at 16 s and 32 s, a sung tone with five 0.8 s gaps): six scenes of 7.0–8.1 s, and **every cut landed inside a gap** (7.35 s in 6.8–7.6, 15.45 in 14.9–15.8, 22.84 in 22.6–23.4, 30.75 in 30.2–31.0, 37.74 in 37.5–38.3).
- **The same song without the voice** (instrumental, a near-silent vocal stem): `has_vocals` false, all scenes `instrumental`, and cuts on the two chord changes (16.0 s and 32.07 s).
- **A missing file** gives `error: the vocal audio file doesn't exist: …` and exit code 1.
- **The reported `bpm` was wrong** on the synthetic kick track (75 instead of 120). It comes from librosa's beat tracker and is only a label here; take tempo from `song-analysis`.
- **Not tested here:** `separate.py` (the Demucs weights download from Meta's servers, which this sandbox can't reach). It is the same Demucs call `song-analysis` already uses. Run both on a real song on the workstation before relying on them.

## The rest of YUZU Creator Studio (not copied)

A local app (Windows or Linux, NVIDIA, 6 GB VRAM minimum, 12 GB+ recommended, 32 GB RAM, about 175 GB of models) that puts MiniMax-H3 video with sound, MiniMax-H3-Image, ACE-Step 1.5 music, AivisSpeech TTS and a Gemma 4 helper in one browser tab, with a **Music Video** tab (one character image + one song → a lip-synced MV, scene by scene, using the cutter above) and a **Short Video** tab (story → narrated video). It swaps the engines in and out of VRAM so they fit one card, and has an Edit tab and upscaling (Real-ESRGAN, RTX Video Super Resolution, SeedVR2).

- **MCP server and skill** in `agent/`: `create_music_video`, `preview_scenes` (four frames per scene, for the agent to look at), `retry_scene` with a new direction, take comparison, `generate_video` (t2va / first-last frame / ref2va with `vocal_lock` for lip-sync). Register with `claude mcp add -s user yuzu-studio -- <studio>\.venv\Scripts\python.exe <studio>\agent\mcp_server.py`. The studio binds to 127.0.0.1 only.
- **Worth reading even without installing:** the skill's rules for an H3 scene direction (120–180 words of concrete English, in the order composition → place and light → action → camera move; one continuous shot; no cuts, timestamps, on-screen text or lyrics), and MiniMax's own `h3-prompt-writing` skill (`npx skills add https://github.com/MiniMax-AI/MiniMax-H3 --skill h3-prompt-writing`).
- **Licence caution before client or newsroom work.** The studio code is Apache-2.0, but the **MiniMax-H3 weights are under the MiniMax Community License**: free commercial use only for organisations under US$20 million annual revenue, with the model named prominently, and the US, UK, EU and South Korea excluded unless MiniMax approves. Local commercial use otherwise needs a licence from Comfy, MiniMax's reseller. **Al Jazeera is far over the threshold**; MAKEENA may not be, but check. The bundled Gemma 4 has Google's terms, and AivisSpeech is LGPL-3.0 with per-voice terms.
- **On the RTX 4090** it would run H3 in its 32 GB tier with engine swapping; the first setup downloads for hours. Not installed or tested here.
