# VoiceStudio — notes

**Source:** [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio) @ `a9855fc` (13 Dec 2026). **AGPL-3.0-only**, © 2024–present Palash Debnath and VoiceStudio contributors (see its `LICENSE-NOTICE.md`). Read 13 December 2026. **Nothing copied:** it installs from a release or Homebrew; its two agent skills install with `npx skills add`.

## What it does

A local, open-source alternative to ElevenLabs: a desktop app with a local backend for **voice cloning, voice design from a description, text to speech, dubbing videos with speech timed to the original, dictation and transcription**, in 646 languages. Engines and models are chosen and downloaded in a Model Manager; the default engine is VoiceStudio's own (built on k2-fsa/OmniVoice).

**MCP server**, mounted on the running backend at `/mcp` (nothing extra to start once the app is open):

| Tool | Does |
|---|---|
| `generate_speech` | Text → WAV in the voice bound to the agent, or a chosen profile |
| `clone_voice` | Reference audio → a new voice profile |
| `describe_voice`, `design_voice` | Map a description to voice attributes; save it as a profile |
| `transcribe` | Audio → text |
| `start_dub_prep`, `list_jobs`, `get_job_status`, `list_dub_history` | Start a dub in the background and poll it; the dub itself is finished in the app |
| `list_voices`, `list_personalities`, `list_languages`, `list_engines`, `search_gallery_voices`, `check_health`, projects and history readers | Read-only lookups |

Every tool carries MCP read-only and destructive hints; none is destructive and all stay on the local machine. File inputs are confined to `OMNIVOICE_MCP_BASE_PATH`. There is no MCP translate tool, because translation would go online. Prompts `narrate_script`, `dub_video` and `clone_voice_from_sample` package the common jobs.

**Agent skills:** `npx skills add debpalash/VoiceStudio` installs `voicestudio` (audio work) and `voicestudio-maintainer` (working on the repo; skip it).

## When to use it

- **Voice-over drafts and scratch reads** in a cloned or designed voice, without sending scripts to a cloud service.
- **Dubbing** finished films into other languages with the timing kept (the vault that listed it sells a "Spanish channel in a box").
- Local transcription as an alternative to [`../whisperx/`](../whisperx/NOTES.md) when the app is already running.
- Compare with the Chatterbox voice-over route in [`skills/motion-designer`](../../skills/motion-designer/NOTES.md) (Arabic and 22 other languages).

## Setup

Download the installer from [Releases](https://github.com/debpalash/VoiceStudio/releases/latest) (Windows guide: upstream `docs/install/windows.md`; macOS: `brew install --cask debpalash/tap/voicestudio`). Open the app, download a model, then connect the MCP server as upstream `docs/mcp.md` describes.

## Cautions

- **Model weights have their own licences.** The default OmniVoice weights are **non-commercial (CC-BY-NC)**. The app licence (AGPL or Pro) does not cover them. Check each model's licence in the Model Manager before client or broadcast work.
- **Consent.** Clone only voices you have written permission to use. For Al Jazeera, a cloned presenter voice needs editorial and legal sign-off and on-air disclosure rules.
- **AGPL.** Free for commercial use as is; a modified version offered to others over a network must ship its source. VoiceStudio Pro (paid, closed-source) adds a commercial code licence for client work.

**Not tested here.** README, licence notice and MCP doc read; nothing installed.
