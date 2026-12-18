# treg-skills — notes

> **Licence caution.** Apache-2.0 **with Additional Terms** ([LICENSE](LICENSE)): you may use and change these files freely, including commercially inside your own organisation, but you may not use the software "to provide a hosted, managed, or embedded service to third parties" without written permission from Superdesign (dev@treg.to). Making films for yourself or a client is fine. Selling a product or service built on these skills needs permission first.

**Source:** [superdesigndev/treg](https://github.com/superdesigndev/treg) @ `3e9d080` (16 December 2026), the `skills/` folder. Apache-2.0 with Additional Terms, © 2026 Superdesign Dev Pty Ltd ([LICENSE](LICENSE)). No `NOTICE` file upstream. Copied 16 December 2026.

## What it does

Four skills that run through **treg**, a pay-per-call gateway to image, video, voice and music models and to social-platform data. See [`../../tools/treg/`](../../tools/treg/NOTES.md) for the model map and prices.

| Skill | Makes |
|---|---|
| [`ai-ugc-video`](ai-ugc-video/SKILL.md) | **AI talking-head ads and AIGC short films in six stages:** research and decode viral references, locked assets (cast sheets, plates), voices, shoot plan, video, finish. You approve each cheap stage before the next, more expensive one starts. Written-down model rules: Seedance reference images between 0.4:1 and 2.5:1 (pad wide cast sheets), audio references 2–30 s, hosted files must return raw bytes. Two routes: **A**, Seedance 2.5 with audio references (best motion and live lip sync, voices drift); **B**, HeyGen Avatar IV from a locked still plus the exact MP3 ($0.05/s, locked camera). Voices are cloned in Fish Audio (free) as a dubbing fallback. Captions come from word timestamps (MiniMax Speech 2.8 HD or Fish). Music and on-screen text are added in the edit, never generated. |
| [`make-ugc`](make-ugc/SKILL.md) | **Creator-style short video ads:** pulls trending TikTok and Instagram videos in a vertical, extracts the hook patterns, builds a presenter character, generates 5–10 talking-head hook clips on Seedance 2.5, adds a voiced demo clip, burns captions and reports the cost per clip. Uses `treg host` to give local reference frames a public URL. |
| [`doomscroll`](doomscroll/SKILL.md) | **What people are posting about a topic right now**, or since a point in time: scrolls X, TikTok, YouTube, Reddit, Hacker News and Product Hunt, keeps only what is new since the last scroll (a `--seen` file per topic), and merges the platforms with an embedded Python script (`doomscroll.py`, with `--selftest`). A fast way to pick the story and the clips for a daily AI-news explainer. |
| [`rea-growth`](rea-growth/SKILL.md) | **How a company gets its users, and how its content is made:** a 13-step teardown (site, stack, when it grew, search and AI answers, ads, who talks about it, its own content channel by channel, links and loops, a playbook). The **content mode** reads titles, thumbnails, covers, captions and graphics on YouTube, TikTok, Instagram, X, LinkedIn and Reddit. Each step lists its rough cost (about $0.005–$0.16). |

## When to use it

- AI presenter or UGC-style ads for a product, and short AIGC dramas with recurring characters: `ai-ugc-video` for the full method, `make-ugc` for fast hook variants.
- Research before a news explainer (`doomscroll`) or before designing a client's social content (`rea-growth` in content mode).
- **Not for** code-rendered motion graphics: use the HyperFrames/HTML skills. **Not for** graphics over real presenter footage: [`talking-head-b-roll`](../talking-head-b-roll/NOTES.md). **Not for** outlier-post and comment research where you have a ScrapeCreators key: [`social-media-research`](../social-media-research/NOTES.md) does that without treg.
- **Avoid the "Less Restriction" Seedance routes** (`reapi…unrestricted`, `piapi…less-restriction`) that `ai-ugc-video` and `make-ugc` name. They are reseller routes with relaxed content filters. For client and broadcast work, use the standard Seedance route, or Seedance through Higgsfield.
- Don't generate a real person's likeness or voice without their consent. The skills ask for a voice sample per character, so collect the consent before the sample.

## Requirements

- A treg account and a prepaid balance. A new account gets $1.00 once, and video generation costs **dollars, not cents**: Seedance 2.5 about $0.12/s at 480p and $0.27/s at 720p (a job with automatic length reserves 30 s, up to $8 at 720p, until it settles), Avatar IV $0.05/s. Agree a total before any generation run; the skills say to.
- The `treg` CLI for `make-ugc` (for `treg host`) and for `doomscroll`'s merge step; the treg MCP server is enough for the rest. Python 3 for `doomscroll.py`.
- ffmpeg for the finish stage (captions and assembly).

## Using it

Install one skill by copying its folder to `~/.claude/skills/`, or from upstream: `npx skills add superdesigndev/treg --skill ai-ugc-video`. Then, for example: "Make three 9:16 UGC hook clips for our app with a calm presenter in her thirties; budget $25."

**Not tested here.** Files copied and read; no treg account was used. `doomscroll.py --selftest` was not run: running the downloaded script was blocked in this session.

## Changes from upstream

- **Copied.** `skills/ai-ugc-video`, `make-ugc`, `doomscroll`, `rea-growth` (one `SKILL.md` each), unchanged; the repo's `LICENSE`.
- **Left out.** The gateway skill `treg` and five research skills went to [agentic-tools-and-skills](https://github.com/VisualxIntelligence/agentic-tools-and-skills) (`skills/treg-skills/`). `lead-signals`, `recruit` and `follower-analysis` were not copied (they compile personal data).
- **Added.** This `NOTES.md`.
