// node --test cues-from-audio-json.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { toCues } from './cues-from-audio-json.mjs';

const { createClock } = createRequire(import.meta.url)('./timing.js');
// 120 bpm, 4/4, first downbeat at 0.5 s, and a chorus that comes twice.
const song = {
  bpm: 120,
  downbeats: Array.from({ length: 16 }, (_, i) => 0.5 + i * 2),
  sections: [
    { name: 'verse', start: 0.5, end: 8.5 },
    { name: 'chorus', start: 8.5, end: 16.5 },
    { name: 'verse', start: 16.5, end: 24.5 },
    { name: 'chorus', start: 24.5, end: 32.5 },
  ],
};

test('a whole song', () => {
  const { start, cues } = toCues(song);
  assert.equal(start, 0.5);
  assert.equal(cues.beatsPerBar, 4);
  assert.deepEqual(cues.sections.map((s) => [s.name, s.bar]), [['verse', 0], ['chorus', 4], ['verse-2', 8], ['chorus-2', 12]]);
  const clock = createClock({ ...cues, pictureLeadMs: 0 });
  assert.equal(clock.at('chorus-2', 2), 25); // song time 25.5 s, film starts at 0.5 s
});

test('--from snaps to a downbeat and drops sections already over', () => {
  const { start, cues } = toCues(song, 8.9);
  assert.equal(start, 8.5);
  assert.deepEqual(cues.sections.map((s) => [s.name, s.bar]), [['chorus', 0], ['verse', 4], ['chorus-2', 8]]);
  assert.doesNotThrow(() => createClock(cues));
});

test('a film that starts inside a section keeps it, at bar 0', () => {
  const { cues } = toCues(song, 4.5);
  assert.deepEqual(cues.sections[0], { name: 'verse', bar: 0 });
});

test('a waltz reads as three beats a bar', () => {
  assert.equal(toCues({ bpm: 180, downbeats: [0, 1, 2, 3] }).cues.beatsPerBar, 3);
});

test('unusable input fails plainly', () => {
  assert.throws(() => toCues({ downbeats: [0, 2] }), /bpm/);
  assert.throws(() => toCues({ bpm: 120, downbeats: [1] }), /two downbeats/);
});
