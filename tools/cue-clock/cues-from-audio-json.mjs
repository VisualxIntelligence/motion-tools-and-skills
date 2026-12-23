// Turn tools/song-analysis' audio.json into a cue file for timing.js.
//
//   node cues-from-audio-json.mjs audio.json cues.json [--from <song seconds>]
//
// --from is the song time where the film starts. It snaps to the nearest downbeat,
// because film time 0 has to be a downbeat. Default: the first downbeat.
// Cut the music at the printed "start the music at" time.
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const round = (x) => Math.round(x * 1000) / 1000;

export function toCues(song, from) {
  const { bpm, downbeats, sections = [] } = song;
  if (!(bpm > 0)) throw new Error('audio.json has no bpm');
  if (!Array.isArray(downbeats) || downbeats.length < 2) throw new Error('audio.json needs at least two downbeats');
  const nearest = (t) => downbeats.reduce((best, d, i) => (Math.abs(d - t) < Math.abs(downbeats[best] - t) ? i : best), 0);
  const first = from === undefined ? 0 : nearest(from);
  const start = downbeats[first];
  const bars = downbeats.slice(first).map((d) => round(d - start));
  if (bars.length < 2) throw new Error('fewer than two bars after --from');

  // The beats in a bar, from the median bar length. Not a guess at the metre: a wrong bpm shows up here.
  const lengths = bars.slice(1).map((b, i) => b - bars[i]).sort((a, b) => a - b);
  const beatsPerBar = Math.round((lengths[Math.floor(lengths.length / 2)] * bpm) / 60);
  if (beatsPerBar < 1) throw new Error('bpm and downbeats disagree');

  // Section names must be unique for at('chorus-2', 0), so repeats are numbered.
  const seen = new Map();
  const out = [];
  for (const s of sections) {
    const bar = nearest(s.start) - first;
    if (s.end <= start + 1e-6) continue; // over before the film starts
    const n = (seen.get(s.name) ?? 0) + 1;
    seen.set(s.name, n);
    out.push({ name: n === 1 ? s.name : `${s.name}-${n}`, bar: Math.max(0, bar) });
  }
  return { start, cues: { bpm, beatsPerBar, beat0: 0, sections: out, bars } };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const args = process.argv.slice(2);
  const i = args.indexOf('--from');
  const from = i >= 0 ? Number(args.splice(i, 2)[1]) : undefined;
  const [input, output] = args;
  if (!input || !output || (from !== undefined && !Number.isFinite(from))) {
    console.error('Usage: node cues-from-audio-json.mjs audio.json cues.json [--from <song seconds>]');
    process.exit(2);
  }
  const { start, cues } = toCues(JSON.parse(readFileSync(input, 'utf8')), from);
  writeFileSync(output, JSON.stringify(cues, null, 2) + '\n');
  console.log(`start the music at ${round(start)} s; ${cues.bars.length} bars of ${cues.beatsPerBar}, ${cues.sections.length} sections`);
}
