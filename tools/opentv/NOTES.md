# OpenTV — notes

**Source:** [nexu-io/opentv](https://github.com/nexu-io/opentv) @ `aa81059` (23 Dec 2026). Code Apache-2.0. Read 23 December 2026. **Nothing copied:** it is a desktop app and MCP server, and its templates belong to other people (see *Rights*).

## What it does

An open-source canvas for **AI-generated films**, pitched as an alternative to Higgsfield: script → characters → keyframes → video shots → voices → a stitched MP4 with subtitles. You use it by hand, or Claude Code drives it through MCP (upstream counts 49 tools).

- **You bring the model keys** (Atlas Cloud, Fal, OpenRouter and others), or buy the maker's own credits. There is no charge for the app.
- **Projects are plain folders** on your disk, with the takes, prompts and wiring.
- **20 production skills**, most of them tied to its own tools. Several only plan and spend nothing: shot design, storyboard with a runtime check, a check of the canvas before you pay.
- **White-box sets:** it can build a simple 3D room or street and feed the rendered angles to the video model, so doors and windows stay put between shots.

## When to use it

- **A test against Higgsfield on cost**, for a film with 10+ AI shots and recurring characters, now that MAGI-2, MiniMax H3 and Kling are all reachable from one canvas.
- **Not as a general motion tool.** It makes AI footage, not graphics.
- **Overlap:** [`../waoowaoo/`](../waoowaoo/NOTES.md) is the same idea, less finished and with a stricter licence, so try OpenTV first. For one AI shot with a planned camera, stay with [`ai-camera-control`](../../skills/ai-camera-control/NOTES.md).

**On the "1/10 the cost" claim:** it compares *cheap* models here with *flagship* models elsewhere. Their own table puts the same class of model (Seedance 2.5) at $0.125 a second. The saving comes mostly from choosing MiniMax H3 at a listed $0.015 a second. Prices are theirs, read 23 December 2026.

## Setup

Desktop app for Windows and macOS from the [releases page](https://github.com/nexu-io/opentv/releases), or from source with Node 22.19+ and FFmpeg:

```bash
git clone https://github.com/nexu-io/opentv.git && cd opentv
npm ci && npm run build
npm run setup -- --host claude --dry-run   # look first: it edits ~/.claude.json and installs skills
npm run setup -- --host claude
```

- **Turn off tracking before the first start:** set `OPENTV_TELEMETRY=0` (or `DO_NOT_TRACK=1`). Usage reports to `tracert-analytics.com` are **on by default**, tied to a one-way hash of your machine's ID. The desktop app has a second switch for crash reports (Sentry).
- **Tools that spend money:** `opentv_run_node`, `opentv_run_workflow`, and the adaptation tools that call a model. Keep them on "ask".
- **Unpublished newsroom material:** every generated shot goes to whichever provider's key you use.

## Rights

- **The 194+ templates are not covered by the Apache licence.** Upstream's `docs/TEMPLATE_CREDITS.md` says videos, artwork, prompts and workflows stay with their creators. Study them; don't remix them for client work.
- **The desktop app bundles other programs:** a closed-source sign-in connector (not needed with your own keys), and Sculta (the white-box builder) and yt-dlp under GPL-3.0. Using them is fine; don't copy them into our projects.

## Two rules worth taking (in our words)

- **Check the seconds against the words.** A spoken English line needs about one second for every 2.2–2.8 words, so 14 words need at least 5 seconds. Add up each act and the whole film, leave out alternates, and fix a gap of more than 2 seconds before generating anything.
- **One camera move per five-second AI shot.** Say what the face or hands do, not what the character feels.

**Not tested here.** Read only: README, MCP docs, tracking and credits documents, and the skills.
