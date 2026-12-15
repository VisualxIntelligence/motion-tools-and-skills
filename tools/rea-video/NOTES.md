# rea-video — notes

**Source:** [JuneYaooo/rea-video](https://github.com/JuneYaooo/rea-video) @ `651aa44` (15 Dec 2026), version 0.1.0. Apache-2.0, © 2026 JuneYaooo. Read 15 December 2026. Found through [zhenbai123/GPT-code-video-skills](https://github.com/zhenbai123/GPT-code-video-skills), which bundles an adapted copy; use the original. **Nothing copied:** it installs as a Python CLI plus a Claude Code plugin. Nothing was run here.

## What it does

Give it a video and it answers, shot by shot, **how it was made and how to remake it**:

- **What each shot is:** live footage, film clip, AI video, avatar, 3D render, 2D animation, stop-motion, code or template render, screen recording, a pushed-in still, or a static frame. Mixed edits are judged one shot at a time.
- **What sits on top:** caption timings (exports SRT and ASS), styled text, stickers, picture-in-picture, where the cuts fall and whether they hit the beat.
- **Sound:** splits voice, music and effects into stems (local ONNX models, downloaded on first run); human or AI voice, music BPM and key, where each effect lands.
- **Live footage:** setups, camera positions, moves, lighting (12 setups with kit lists) and grade.
- **Remake plan:** for code-made shots, the text, layout and motion timing ready to rebuild; for AI shots, a prompt per shot batched to what the target video model can take; a list of real material you would have to supply yourself.

Everything is written as a **[VIDEO.md](https://videomd.github.io/videomd/)** folder (an open, layered format agents read) plus `report.html`, `storyboard.jpg`, per-shot key frames and the stems.

**How it decides:** hard evidence first (frame cadence, sensor noise, whether the whole image moves as one flat plane, AIGC tags in the metadata), then a visual check. Its published accuracy for the how-it-was-made call is about 98–99% on original files with tools alone; on recompressed platform downloads it drops to about 89% until a vision model or the agent's own visual review is added ([eval/RESULTS.md](https://github.com/JuneYaooo/rea-video/blob/main/eval/RESULTS.md)).

## Why it is useful here

- **Studying a reference:** a client sends a film they like; rea-video gives the shot list, the timing table and which parts were code, 3D or AI, so the brief for a code-made version is exact instead of guessed. Pair it with [`docs/choosing-a-skill.md`](../../docs/choosing-a-skill.md) to pick the engine for each part.
- **Learning from the best work:** break down a launch film or explainer we admire and keep the timing table beside the build.
- **A first look at suspicious footage:** it flags shots that look AI-made, with the evidence. It is a craft tool, not a verification service: anything that matters for publication still goes through the verification desk's own process.

## Installing (Windows workstation)

```powershell
winget install Gyan.FFmpeg                      # then open a new terminal
py -3.12 -m pip install "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video@651aa44"
claude plugin marketplace add JuneYaooo/rea-video
claude plugin install rea-video@rea-video       # adds the skill
rea-video --help
```

Optional local speech recognition (Chinese, English, Japanese, Korean, Cantonese; no Arabic): add the `asr` extra. The stem and speaker models (about 67 + 149 + 35 MB) download from GitHub releases on first use.

## Keep footage local

The tools run offline. The optional vision model is **Gemini or Doubao through their APIs, which upload the video clips**. For unpublished, client or newsroom footage, leave the VLM off and let Claude do the visual review in the session (the skill supports that: you act as the vision model). The skill's report language is Chinese by default; pass `--lang en`.
