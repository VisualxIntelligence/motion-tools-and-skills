# Flue — notes

**Source:** [SFKislev/Flue](https://github.com/SFKislev/Flue) @ `840bb1a` (18 Oct 2026), version 1.0.31. MIT, © 2026 SFKislev. Found through [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code). **Nothing is copied**; it installs with pip. Notes written 1 December 2026 from its README, setup and known-issues documents.

## What it is

**A small bridge from Claude Code's shell into a desktop app's own scripting engine**: the agent writes a script (ExtendScript for Adobe apps, Python for Blender and Houdini, C# for Unity…), pipes it to a bridge command, the script runs inside the app, and JSON comes back.

```
agent shell → bridge command → the app's scripting runtime → JSON result
```

No MCP schemas and no screenshots: whatever the app's scripting API can do, the agent can do. Each adapter has an `APP.md` with the runtime, a context script and an `APP.local.md` the agent keeps with quirks it has verified on this machine.

Apps: **Premiere Pro, After Effects, Audition, Photoshop, Illustrator, InDesign**, Blender, Houdini, 3ds Max, Unity, Word, Excel, PowerPoint, Figma (desktop plus a one-time plugin import). Windows and macOS.

## Why it is useful

- **Premiere Pro, Photoshop, Illustrator and Audition have no MCP on our workstation.** Flue covers them: build a Premiere sequence from a cut list, place a rendered master and its captions, batch-export Photoshop layers as plates for a code film, or clean dialogue in Audition.
- **After Effects and Blender already have MCP servers here** (the AfterEffectsMCP and Blender connectors). Use those first; Flue is a fallback when a job needs a scripting call the MCP does not expose.
- Pairs with [`../auto-editor/`](../auto-editor/NOTES.md) (an edit as a Premiere timeline file) when the edit should land in an open Premiere project instead.

## Install and cautions

```bash
pip install flue
flue setup            # finds Claude Code and tells it Flue is available
```

- **Adobe apps need a CEP panel** ("Creative Adapter Bridge", `Window > Extensions`) running in the app. It writes a session file with a local URL and a random token; if the agent gets "endpoint unreachable", reopen the panel or start a new Claude session.
- **Premiere Pro 26+ on macOS dropped CEP panels**; Windows still has them, so our Windows workstation is fine.
- **Claude Code only**: `flue setup` does not support the Claude desktop chat.
- **The agent runs arbitrary scripts inside the app.** Work on a copy of the project, save first, and keep auto-save on.

## Not tested here

No desktop apps in the sandbox.
