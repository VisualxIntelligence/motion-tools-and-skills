# cue-clock — notes

**Source:** `timing.js` from [sarpstar/cinecode](https://github.com/sarpstar/cinecode) @ `610a850` (8 Dec 2026), `starter/timing.js`. MIT, © 2026 Sarp Yıldız ([LICENSE](LICENSE)). Copied 23 December 2026. The converter, `cues-from-audio-json.mjs`, is ours (MIT).

## What it does

**Swap the music without re-timing the film.** The choreography is written as section and beat, `at('chorus', 2)`, never as seconds. Where each section and bar falls lives in one small file per take, `cues.json`. A new ElevenLabs or Suno take means a new `cues.json`; the film's code does not change.

- **`timing.js`**: `createClock(cues)` gives `bar(n)`, `beat(n)`, `section(name)`, `at(section, beat)`, `sectionAt(t)` and `lineTime(line)`. No dependencies; works in a page or in Node.
- **Leads are built in.** Every time it returns is 45 ms ahead of the beat, because a hit placed exactly on the beat reads late. Lyric lines appear 130 ms early. Both can be changed per take in the file.
- **Uneven tempo:** with a `bars` list of measured bar starts, beats are spread inside each real bar.
- **`cues-from-audio-json.mjs`**: turns the `audio.json` from [`../song-analysis/`](../song-analysis/NOTES.md) into a `cues.json`.

## Using it

```bash
node cues-from-audio-json.mjs audio.json cues.json --from 12.4
# → start the music at 12.5 s; 24 bars of 4, 3 sections
```

```js
const clock = createClock(cues);
if (t >= clock.at('chorus', 0)) { /* the drop */ }
```

- Cut the music at the time it prints: film time 0 has to be a downbeat.
- Sections that repeat are numbered: `chorus`, then `chorus-2`.
- Check a new take has the same section names and at least as many bars. The clock stops with an error on an unknown section, but it cannot know that a chorus became shorter.
- The lead is in the clock, so **don't also add one in the film**, and allow for it when reading [`../sync-check/`](../sync-check/NOTES.md)'s offsets.

**Tested here 23 December 2026:** upstream's cases (`node timing.test.cjs`) and our five converter tests (`node --test cues-from-audio-json.test.mjs`) pass. Not yet used on a real song.

## Changes from upstream

- `timing.js`: one comment now points to this file.
- `timing.test.cjs`: upstream's test cases, taken out of their Python wrapper.
- **Added:** the converter, its tests and this file. The rest of cinecode stays reference only ([`docs/reference-only.md`](../../docs/reference-only.md#24-seventeenth-survey-reviewed-not-copied) §24).
