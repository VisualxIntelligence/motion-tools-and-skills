# hyperframes-seams — notes

**Source:** [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) @ `d37b3e2` (27 Dec 2026), `.claude/skills/`. Apache-2.0, © 2026 HeyGen, Inc. ([LICENSE](LICENSE)). First read 22 December 2026 at `83e7082`, updated 27 December 2026.

Five skills HeyGen's team uses for its own HyperFrames films. They are marked `internal: true`, so the normal HyperFrames skill install leaves them out. That is why they are copied here, while the published skills are only [linked](../../tools/hyperframes-skills/NOTES.md).

## What it makes

Cuts that read as one continuous camera move instead of a stack of slides, plus a script that measures whether each cut really does that.

| Skill | Gives you |
|---|---|
| [`motion-doctrine`](motion-doctrine/SKILL.md) | **The plan.** The way a scene leaves decides how the next one enters: same axis, same direction, matched speed, cut mid-move. One main direction per film. A `ledger.json` with one row per cut. No idle wobble. Two scripts: `seam-stamp.mjs` writes the GSAP for each cut from the ledger, `seam-gate.mjs` checks it |
| [`cut-the-curve`](cut-the-curve/SKILL.md) | **The numbers and code.** Five cuts (zoom-through, inverse zoom, cut-the-curve, word-by-word waterfall, blur cut), a staggered text entry and a slow-fast-slow group slide, with distances, eases, blur and GSAP templates |
| [`seam-craft`](seam-craft/SKILL.md) | **Render traps.** Why a dark film flashes white at a cut (the stage has no opaque background) and how overlapping scenes are placed on the timeline |
| [`captions-overlay`](captions-overlay/SKILL.md) | Which spoken phrases to drop, caption normally, or promote to one big word behind the subject |
| [`oversized-cursor`](oversized-cursor/SKILL.md) | A large cursor that enters from off-screen and whose click starts the next move |

## When to use it

- **Any HyperFrames or GSAP film with several scenes**, once the storyboard is agreed: fill in the ledger before building scenes.
- **To fix a film that feels like slides.** `seam-gate.mjs probe --t <cut>` lists what is moving around a cut.
- **Outside HyperFrames,** the numbers in `cut-the-curve` work in any GSAP or `renderAt(t)` film. The two scripts do not: they need a HyperFrames preview and `#el-…` scene wrappers.
- **Not** for a film meant as one unbroken morph: use [`product-launch-motion`](../product-launch-motion/NOTES.md).

## Needs

Node 22+, the HyperFrames CLI and Chrome. The scripts have no npm dependencies.

```bash
node <skills>/motion-doctrine/scripts/seam-stamp.mjs --ledger ledger.json --write index.html
node <skills>/motion-doctrine/scripts/seam-gate.mjs verify --ledger ledger.json --project .
```

**Security fix, 27 December 2026.** `seam-gate.mjs` now makes the preview server prove it is yours before sending it your Studio key (upstream `39d059e7`). The version we had before sent the key to whatever answered on that address. If you copied this folder anywhere before today, copy it again. "Is not a preview you started" means another program holds the port: use another port.

**On Windows (from reading the code):**

- `seam-gate.mjs` only looks for Chrome in macOS and Puppeteer cache paths that have no `.exe`. Set `CHROME_PATH` to `chrome.exe`.
- `--project` starts the preview through `sh`. Run it from Git Bash or WSL, or start `npx hyperframes preview` yourself and pass `--url`.
- Keep each cut on a frame boundary (a multiple of 1/fps) and set the ledger's `fps` to the film's.

## Using it for our work

- **Install all five folders together,** side by side in `.claude/skills/`: they point to each other by name.
- **Per project, not globally.** `motion-doctrine` describes itself as a gateway to load before any HyperFrames work and says its rules replace other motion guidance. Installed globally it would compete with `motion-director` and `cinetic`.
- **Arabic films: turn the current round.** The house default is LEFT, which follows left-to-right reading. Set the main direction to RIGHT and order the word cascade right to left. The waterfall cut moves whole words, so Arabic letters stay joined; do not use its tip of splitting the last word into fragments.
- **News films: keep your judgement on two rules.**
  - "Never a crossfade" suits launch films. A dissolve is still right for a passage of time or a solemn story.
  - "Do not reserve a caption band" clashes with straps, tickers and platform buttons. For broadcast and 9:16, keep title-safe and platform-safe areas.
- **Blur values assume 1920 × 1080** (10 px for text, 18–20 px for a full-frame surface). Scale them for 4K.

**Tested here (27 December 2026), the fix only.** Against a stand-in server that was not ours, with a made-up key, the old script sent the key and the new one refused and stopped.

**Not tested here:** the scripts on a real film. Both pass a syntax check (`node --check`) and were read; the HyperFrames CLI was not installed. First test: a three-scene film with one deliberately mismatched cut, which the gate should fail.

## Changes from upstream

- **Unchanged.** The five folders are exact copies. Between the two commits only `motion-doctrine`'s `seam-gate.mjs` and `seam-gate.md` changed.
- **Left out:** `changelog-video`, which is HeyGen's branded weekly video. It carries commercial fonts (TT Norms Pro, ABC Solar) and depends on a HeyGen voice.
- **Dangling names.** `motion-doctrine` mentions `text-beat-economics` and `brand-faithful`; neither is in the upstream repo.
