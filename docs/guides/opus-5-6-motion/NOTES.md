# Motion graphics with Opus 5.6 — guide

**Our own writing (MIT), 25 December 2026.** Based on section 8 of seeco's X article "Claude Opus 5.6: The Full Breakdown" ([@seeconvm, 22 December 2026](https://x.com/seeconvm/status/2135124526451294633)), checked against Anthropic's documentation and against our own test. The article links to no repository. Its prompts are not copied here; read them in the original. Effort, cost, API and prompting changes are in the sibling repo's [Opus 5.6 guide](https://github.com/VisualxIntelligence/agentic-tools-and-skills/tree/main/docs/guides/claude-opus-5-6).

## What changed for code-made films

- **It places things better.** With tools, BenchCAD 2.1 (building parts in CAD) is 91.4, by Anthropic's own figures; the article's copy of the launch table gives Opus 5.5 as 65.3. Expect fewer floating, clipping or misplaced objects. That is a CAD test: Anthropic publishes no score for motion design.
- **It reads its own frames better**, so the render, look, fix loop finds more before you have to say it.
- **It keeps visuals plain unless asked.** Anthropic's documented fix is one line in the message that asks for the work: `Make visuals look better.` In their tests it improved most visuals, used 15–40% more output tokens and took considerably longer. Add it when the look matters, not on a timing fix.
- **Effort levels were recalibrated.** Medium is the default, and a level saved for 5.5 in Claude Code does not carry over. Advice written for 5.5, such as "xhigh for a new film" in [`../howseen-motion-design/`](../howseen-motion-design/NOTES.md), needs testing again.

## 1. Write the brief as eight decisions

Each line removes a way the film can go generic. The two that matter most are **Idea** and **Cause**.

| Line | Decides | Without it |
|---|---|---|
| **Idea** | the one thing that stays on screen and changes job | a slideshow of unrelated scenes |
| **Story** | the jobs, in order, as verbs | scenes with nothing happening |
| **Cause** | what physically makes each change happen | transitions that feel random |
| **Clock** | one table of times that every move reads | timing scattered through the code; no retiming |
| **Motion** | spring damping and stagger, as numbers | the same ease on everything |
| **Weight** | squash, wind-up and recoil, with area kept constant | shapes that slide instead of land |
| **Look** | background, ink, one accent, and what is banned | gradients and glow by default |
| **Contract** | `window.renderAt(t)` draws any moment, in any order | frames that can't be checked or rendered in parallel |

A filled-in example, for our [tested sample loop](../../../tools/motion-proof/example/loop.html):

```text
Build loop.html: a single file with one 1920x1080 canvas, 60 fps, a 6-second loop with no visible join.

Idea: one amber shape stands for a news signal. It is always on screen. No fades, no cuts.
Story: a drop falls and lands; it becomes sound bars; the bars become the lines of a page; the page becomes a map pin;
the pin becomes the drop again.
Cause: the impact splits the drop. The bars topple like dominoes. The page is pinched from both sides. The pin stabs the
ground, and the recoil throws the drop back to its starting height.
Clock: put every start time in one object at the top. No other line may contain a time.
Motion: springs written as formulas of t, never stepped frame by frame. Split: damping 0.5. Topple: damping 0.78.
Neighbouring pieces start 35 to 40 ms apart.
Weight: flatten on landing, lift a little before the stab. When height shrinks, width grows by the same factor.
Look: background #10202B, shape #F2A33A, second tone #C97B1C on alternate lines only. No text, gradients or glow.
Contract: window.renderAt(t) draws exactly the moment t from a clean canvas. Also set window.DUR and window.FPS.
Make visuals look better.
```

**For a news film,** keep Idea, Cause, Clock and Contract, and add the facts file from [`../../techniques.md`](../../techniques.md) §7. For music, write the clock as section and beat with [`tools/cue-clock`](../../../tools/cue-clock/NOTES.md).

## 2. Prove it with numbers, then look

Don't ask "does it look good?". Run [`tools/motion-proof`](../../../tools/motion-proof/NOTES.md), which reports freezes, pops, empty frames, edge distance, the loop seam and whether any frame depends on the one before it. Then have the agent open the contact sheet and **list what is wrong before it fixes anything**.

Do both. In our test the numbers found a jump at 0.68 s that the four-per-second sheet did not show, and the sheet found a badly shaped pin head that no number flagged. The article's author reports the same split: a leaked canvas setting found by numbers, a hairline gap found by eye.

Three traps to fix in advance:

- **Reset the canvas at the top of every frame** (`ctx.reset()`). One effect that changes line caps, alpha or a transform and never restores it alters every later frame.
- **Overlap neighbouring pieces by a few pixels.** Edges that only touch show a hairline when they move.
- **Give ffmpeg `-nostdin`** when an agent runs it. Without it, ffmpeg can wait for a keyboard for ever.

## 3. Spend effort where it can't be fixed later

The author's split, which matches how we work. It is a working rule, not a benchmark.

| Stage | Effort | Why |
|---|---|---|
| Idea, story, shot list | high | a weak idea survives every render |
| Building the film | medium | the default; go up only after it falls short |
| One named fix | low | fast and cheap; one change per message |
| A 3D scene or a bug that has beaten medium twice | xhigh | about 2.4× the cost per task of low on Artificial Analysis' index ($3.35 against $1.42) |
| Critic with a contact sheet | Sonnet | our October tests found it enough for critics |

## 4. Give notes with a place and a number

Name the time, the object, the change and the value.

| Say | Not |
|---|---|
| At 0.9 s the bars swing past too far. Damping 0.5 → 0.65. | Make it smoother. |
| Hold the page 0.3 s longer before the pinch. | It's too fast. |
| At 4.5 s the pin should sink 12 px into the ground before it recoils. | Add more impact. |
| Frame 0 is empty. Start with the drop already at the top. | Improve the opening. |

## What we checked

- **Confirmed in Anthropic's documentation or announcement:** the visual prompt and its token cost, medium as the default, levels not matching 5.5, BenchCAD 91.4.
- **Tested by us:** the brief above, the checker, the canvas-reset fault, the example film.
- **Changed from the article:** its loop test passes if the seam is smaller than the biggest step anywhere in the film, which a film with one fast move passes even when the loop jumps. Ours compares the seam with the steps on either side of it.
- **The author's opinion, not a finding:** that Opus 5.6 is the best motion designer available. No comparison is shown.
