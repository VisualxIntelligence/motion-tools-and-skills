# Claude Code workflow add-ons — notes

From the sixteenth survey (1 December 2026): a list of 25 "free GitHub repos for Claude Code". Most are general software tools; these are the few that make **our film work** cheaper, more accurate or easier to review. **Nothing is copied**; each installs from upstream. The rest of the list, and why it was left out, is in [`../../reference-only.md`](../../reference-only.md#23-sixteenth-survey-reviewed-not-copied).

## Worth installing on the workstation

| Tool | What it does for us | Install | Licence, version |
|---|---|---|---|
| [ccusage/ccusage](https://github.com/ccusage/ccusage) | **Where the credits go.** Reads Claude Code's local session logs and reports tokens and API-equivalent cost by day, month, session or 5-hour block; `--compact` for a screenshot. Run it after a film to know what each one cost | `npx ccusage@latest`, then `npx ccusage daily` / `session` / `blocks` | MIT, 20.1.2 |
| `session-report` plugin ([anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/session-report)) | The same question answered as an explorable HTML page: tokens, cache efficiency, subagents, skills, and **the most expensive prompts**. Shows which steps of a film pipeline to hand to Haiku or Sonnet | `/plugin install session-report@claude-plugins-official` | Apache-2.0 |
| [sirmalloc/ccstatusline](https://github.com/sirmalloc/ccstatusline) | A status line under the prompt: model, context used, session cost, git branch. Keeps cost visible while a long render loop runs | `npx ccstatusline@latest` (a TUI writes `statusLine` into Claude Code's settings) | MIT, 2.2.34 |
| [upstash/context7](https://github.com/upstash/context7) | **Current library docs on demand**: Remotion, GSAP, three.js, HyperFrames, Motion, Blender's Python API change faster than the model's training. Add "use context7" (or `use library /remotion-dev/remotion`) to a prompt, or let its skill trigger | `npx ctx7 setup --claude` (OAuth, makes a free key); Node 22.13+ | MIT, MCP 4.9.2 |
| [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | Lets Claude open and drive a browser from Claude Code: open a code film's preview page, step through it, take screenshots, read the console. Useful for checking an HTML film interactively; frame-exact renders still go through [`../../../tools/headless-render/`](../../../tools/headless-render/NOTES.md) | `claude mcp add playwright npx @playwright/mcp@latest` (add `--caps vision` for coordinate clicks) | Apache-2.0, 0.0.86 |
| `playground` plugin ([anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/playground)) | Single-file HTML explorers with controls, a live preview and a "copy prompt" button. Its design-playground template suits **look-dev**: sliders for easing, palette and type, then paste the chosen values back to Claude. The Tweakpane note in [`../../../tools/threejs-addons/`](../../../tools/threejs-addons/NOTES.md) is the in-film equivalent | `/plugin install playground@claude-plugins-official` | Apache-2.0 |
| [anthropics/claude-code-action](https://github.com/anthropics/claude-code-action) | Claude on GitHub: mention `@claude` on an issue or pull request in **this repo** and it reviews or makes the change in Actions. Useful for "check every NOTES.md link" or "add this survey row" without opening a session | `/install-github-app` inside Claude Code; needs an Anthropic API key or Claude subscription token as a repo secret | MIT |

## Cautions

- **context7 sends the library name and your question to Upstash's servers**, not your code. Fine for public libraries; don't paste newsroom copy into the query.
- **claude-code-action runs with repo write access** in GitHub Actions and bills the API key. Keep it to this public tools repo, not client projects.
- **ccusage and session-report read local logs only** and send nothing.

## Also seen in the same list (already in this repo)

- [agentnativeinc/v2](https://github.com/agentnativeinc/v2): [`../../../tools/v2/`](../../../tools/v2/NOTES.md) (fifteenth survey).
- [ScrapeCreators/social-media-research-skills](https://github.com/ScrapeCreators/social-media-research-skills): [`../../../skills/social-media-research/`](../../../skills/social-media-research/NOTES.md) (fourteenth survey).
