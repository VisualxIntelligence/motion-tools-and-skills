# OpenShorts — notes

**Source:** [mutonby/openshorts](https://github.com/mutonby/openshorts) @ `ad33e28` (6 Dec 2026). MIT, © 2024 OpenShorts, **except `cloud/`**, which is under its own commercial licence (see the repo's `NOTICE`). **Nothing is copied**; it runs as a Docker app. Notes written 8 December 2026 from its README, `NOTICE` and agent skill.

## What it is

**An open-source OpusClip: a long video in, finished 9:16 clips out.** Paste a YouTube link or upload a file; it returns 3–15 clips of 15–60 s, each reframed, captioned, with a hook line, a virality score and titles. It also has AI Shorts (UGC-style ads with AI actors) and a YouTube Studio (titles and thumbnails).

```
ingest (yt-dlp or upload) → transcribe (faster-whisper or Parakeet, word timings) → scene cuts (PySceneDetect)
  → pick the moments (an LLM) → cut (ffmpeg) → reframe with subject tracking → captions, hook, effects → publish (optional)
```

The reframe is the strong part: when two people are on camera it **stacks them** instead of shrinking the wide shot, puts the captions on the seam where they cover nobody, and switches back to a face-tracked crop when the cut goes to one person.

It has an MCP server (`/mcp`, eight tools: `process_video`, `create_upload`, `get_job_status`, `list_clips`, `get_quota`, `add_subtitles`, `recut_clip`, `publish_clip`), a REST API with webhooks, a CLI, and an agent skill (`skills/openshorts/`).

## Why it is useful

- **Social cut-downs of long-form interviews, panels and podcasts**: the job no other entry in the repo does end to end. It picks the moments and reframes speakers; [`../../skills/ffmpeg-skill/`](../../skills/ffmpeg-skill/NOTES.md) cuts what you choose; [`../auto-editor/`](../auto-editor/NOTES.md) and [`../capcut-cli/`](../capcut-cli/NOTES.md) make editable timelines.
- **Multi-speaker reframing** is the hard part of vertical cut-downs, and it is solved here.

## Install and cautions

```bash
git clone https://github.com/mutonby/openshorts && cd openshorts
docker compose up --build     # dashboard on http://localhost:5175, API on :8000
```

Docker, 8 GB+ RAM. On the workstation, enable the NVIDIA path in the README's GPU section (NVENC encode, whisper on CUDA, `large-v3-turbo`).

- **Keep newsroom material local.** By default the moment picker sends the transcript to **Google Gemini**. Set `LLM_BASE_URL` to a local Ollama or LM Studio model instead (run Ollama with `OLLAMA_CONTEXT_LENGTH=16384`, or long transcripts are cut silently). Transcription is already local.
- **Leave out the rest for newsroom work:** AI Shorts (fal.ai actors and lip-sync), dubbing (ElevenLabs voice cloning), auto-posting (Upload-Post) and the hosted cloud at openshorts.app (your video is processed on their servers).
- **Arabic:** faster-whisper handles it. The Parakeet backend covers 25 European languages only, so keep `TRANSCRIBE_BACKEND` on whisper. Check that the caption fonts render Arabic before burning in.
- **Licence:** the self-hosted app is MIT; don't copy anything from `cloud/`.
- "Virality scores" are the model's guess. An editor still picks the clips.

## Not tested here

No Docker or GPU in the sandbox.
