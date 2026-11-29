# v2 — notes

**Source:** [agentnativeinc/v2](https://github.com/agentnativeinc/v2) @ `66a323b` (25 Nov 2026). MIT, © 2026 Agent Native Inc. A Go command-line program that installs from a signed release; **nothing is copied here**, these are notes from reading its source and design log on 29 November 2026.

## What it is

**Version control for video projects made with a coding agent.** Code and text (the Remotion or HyperFrames source, cut lists, prompts, transcripts) go through git; footage, music, voice, generated clips and renders go into v2's own store, named by their sha256 and kept once. Any version comes back exactly, byte for byte.

| Command | Does |
|---|---|
| `v2 init` | Starts tracking the folder, and **teaches the agent**: appends a marked v2 section to `AGENTS.md` and an `@AGENTS.md` line to `CLAUDE.md`, so Claude Code saves a version after each edit without being told |
| `v2 import <files>` | Brings footage in as `assets/imported/<name>`; refuses a name clash rather than swapping footage under the edit |
| `v2 save -m … --prompt … --change …` | Saves version *n* with the request that asked for it, the model id, and each change as a timed line: `0:04-0:09 video assets/generated/broll-city.mp4: new b-roll` or `cut 0:03.4 3.4s removed '…'`. Kinds: text, captions, graphics, video, voice, music, sfx |
| `v2 log` | Versions, newest first, with what changed in each |
| `v2 diff` | A local page to watch any version, **compare two side by side**, and leave timed comments with drawings on the frame |
| `v2 comments` | Lists those comments for the agent; `save --resolves c1` closes one |
| `v2 restore vN` | Brings version N back exactly and records that as a new version (history only moves forward); refuses while anything is unsaved |
| `v2 push` / `publish` / `clone` | Uploads every version to v2.video (private), makes it public, or downloads a project with its history |

Its expected layout: `assets/imported/`, `assets/generated/`, `assets/scratch/<tool>/` (never saved), `src/`, `scripts/`, `out/`, and `.v2/config.json` holding the render command (`assemble`) and the render file.

## Why it is useful

- **Our films go through many rounds of "make the intro punchier".** Git alone can't hold the renders, the ElevenLabs takes or the Higgsfield clips; v2 keeps every version's exact media without re-running paid generation (its design log is explicit: generated assets are stored, never regenerated).
- **`v2 diff` is a review room:** watch v3 against v5 side by side and leave frame comments the agent then reads and fixes. That is the review loop we now do by describing frames in chat.
- **The `--change` lines are a change log per version** written for a viewer, useful for a producer's sign-off.
- **Measured by upstream:** hashing 3 GB took about 1.2 s on a Mac; a re-scan of unchanged files is instant; Remotion renders rebuilt byte for byte from the recipe and footage on the same machine.

## Requirements and the Windows question

- **macOS and Linux only** (Linux since 12 Nov 2026). There is **no Windows build**. On the Windows workstations, run it inside **WSL2** with the project on the Linux side (for example `~/films/<name>`), where git, ffmpeg and Node run too. A project on `C:` or `G:` through `/mnt/c` works but is slow and gets no instant copies.
- git and ffmpeg on `PATH`. Install: `curl -fsSL https://v2.video/install.sh | sh`. Releases are signed (ed25519) and `v2 update` checks the signature. Or build from source: Go plus Node 24 (`cd web && npm ci && npm run build`, then `go build -o v2 ./cmd/v2`).
- Instant copies need a disk with clones (APFS on the Mac; btrfs or XFS on Linux). On ext4, the WSL default, every save copies the media into `.v2/objects`, so leave disk room for it.

## Things to know before using it on real work

- **`v2 init` edits `CLAUDE.md` and `AGENTS.md`** (adds, never rewrites). Run it in a new folder per film; it refuses home, Desktop, Documents and Downloads.
- **Everything in `--prompt`, `-m` and `--change` goes to v2.video on `push`**, and so does every git-tracked file as readable code. **Do not push newsroom or client projects** (Al Jazeera or MAKEENA work) to a third-party site without clearance: use v2 locally (`init`, `save`, `diff`, `restore`) and skip `push`/`publish`. `.env` is ignored by default; add any other key file to `.v2ignore`.
- **Its AGENTS.md text tells the agent** to push after every save once a project has a link, and to offer once to publish after a long session. Say "local only" in the project's CLAUDE.md if you never want that.
- **The CLI checks for updates once a day** (a 2 s call to v2.video before the command).
- **Young project:** its design log starts on 22 October 2026; Codex support and re-rendering a deleted preview are listed as still open.

## Not tested here

The sandbox refused to build and run the downloaded program. Try it on a throwaway Remotion or HyperFrames project in WSL2 first: `v2 init`, ask for two changes, `v2 diff`, `v2 restore v1`, and confirm the render matches v1.
