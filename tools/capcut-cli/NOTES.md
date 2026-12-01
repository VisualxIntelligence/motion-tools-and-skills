# capcut-cli — notes

**Source:** [renezander030/capcut-cli](https://github.com/renezander030/capcut-cli) @ `01010f3` (29 Nov 2026), version 0.38.0. MIT, © 2026 Rene Zander. Found through [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code). **Nothing is copied**; it installs from npm. Notes written 1 December 2026 from its README and command reference.

## What it is

**An agent edits a real CapCut (or JianYing) project, and the result opens in CapCut with every track still editable.** CapCut keeps each project as local JSON; capcut-cli reads that store, checks it against a version-aware schema, applies the edit and writes it back atomically with a `.bak`. No upload, no API, no MCP server.

| Group | Commands |
|---|---|
| Inspect | `info`, `tracks`, `materials`, `lint`, `describe --compact` (the agent's command list) |
| Create | `init`, `quickstart` (video + SRT → a captioned draft), `compile` (a whole draft from a JSON spec) |
| Edit and animate | trim, speed, volume, transitions, masks, text and image animations, easing curves, Ken Burns |
| Templates | apply and extract layouts (`caption-pop`, `lower-third`, `hook-question`, `end-card`, `gold-title`), `make-preset` for text styles |
| Captions and languages | `caption` (local Whisper), `import-srt`, `export-srt` (line or word timing), `dub` (one TTS clip per cue), `translate` (a draft per language) |
| Long-form to short | `cut`, `detect-scenes`, `detect-silence`, `detect-retakes` |
| Preview | `render` (a low-resolution ffmpeg proxy, not CapCut's final export) |

The repo also ships a `capcut-edit` agent skill (`skills/capcut-edit/`).

## Why it is useful

- **Handing a cut to a social editor.** Many social teams finish in CapCut. Claude can rough-cut an interview, add word-timed captions and a lower third, and hand over a draft the editor polishes, instead of a flat MP4 they cannot change.
- **Multi-language social versions:** `translate` clones a draft per language with the captions swapped, so the Arabic and English cuts stay in step.
- Pairs with [`../auto-editor/`](../auto-editor/NOTES.md) (the same idea for Resolve and Premiere timelines) and [`../../skills/ffmpeg-skill/`](../../skills/ffmpeg-skill/NOTES.md) (finished files).

## Install and cautions

```bash
npm install -g capcut-cli        # Node 18+, no native modules
capcut doctor
capcut quickstart my-first --video clip.mp4 --srt captions.srt
```

Portable archives with Node bundled exist for Windows x64, macOS and Linux. Optional: Whisper for `caption`, FFmpeg for `render`.

- **Close the project in CapCut before editing it**, and keep the `.bak` until the edit is checked in CapCut.
- **`caption --cloud` uploads the audio to ByteDance** for transcription. Never use it on newsroom or client material; the default local Whisper path sends nothing.
- Unofficial: CapCut can change its project format in any update. `lint` reports a draft the schema does not know.
- On Windows the project file is `draft_content.json`, on macOS `draft_info.json`; the CLI handles both.

## Not tested here

No CapCut in the sandbox.
