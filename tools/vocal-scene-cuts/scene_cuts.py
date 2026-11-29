#!/usr/bin/env python
# Ported from Minimax-H3-lipsync-mv (Apache-2.0, Copyright 2026 YUZUKI): app/services/audio.py
# (analyze_boundaries, plan_scenes) and the spec in docs/vocal-scene-segmentation.md, by way of
# animede/h3-creator-studio @ 8105cfd, studio/mvtools/analyze.py (Apache-2.0, Copyright 2026 YUZUKI).
# Upstream changes: made a standalone script (settings and file output removed, one JSON line as the result).
# Changes in this copy (motion-tools-and-skills, 29 Nov 2026): comments, docstrings, help text and error
# messages translated from Japanese to English. The algorithm, constants and cost terms are unchanged.
# SPDX-License-Identifier: Apache-2.0
"""Split a song into 5-10 second scenes (for AI video clips cut to a song, such as a lip-sync music video).

No lyrics and no speech recognition: the cuts come only from acoustic features of the separated vocal
(vocals.wav) and the original song (song.wav). Dips in vocal loudness, breaths, bars and section changes
are scored as boundary candidates, and dynamic programming joins them into the best path through the song.

  python scene_cuts.py <song.wav> <vocals.wav> [--min 5] [--max 10] [--target 8] [--dump analysis.json]

Prints exactly one JSON line on stdout (on failure, the reason is on the last line of stderr and the exit code is 1):
  {"duration": 60.024, "bpm": 123.05, "has_vocals": true,
   "scenes": [{"index": 1, "start": 0.0, "end": 8.4, "duration": 8.4, "vocal_ratio": 0.0, "kind": "instrumental",
               "boundary_kind": "bar+silence", "boundary_score": 126.0}, ...]}
  vocal_ratio = the share of 100 ms windows in the scene where the vocal is sounding (RMS within -35 dB of the song's maximum)
  kind        = "vocal" if vocal_ratio is 0.35 or more, otherwise "instrumental"
  boundary_kind / boundary_score = why the boundary at the end of this scene was chosen, and its score (for explaining the cut)
  has_vocals  = whether the separated vocal contains singing. If false (an instrumental), every scene is "instrumental" with vocal_ratio 0
There is no verse/chorus labelling, so scenes have no "section" field.

The heavy imports (numpy, librosa) happen only inside analyze_boundaries. plan_scenes (the dynamic programme) needs only the standard library.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import traceback
import warnings
from dataclasses import asdict, dataclass
from pathlib import Path

SAMPLE_RATE = 16000
HOP_LENGTH = 1600                    # 100 ms
WINDOW_SECONDS = HOP_LENGTH / SAMPLE_RATE

# Boundary candidate scores (the table in docs/vocal-scene-segmentation.md, as is)
SILENCE_DB, SILENCE_SCORE = -38.0, 100.0           # a local minimum of vocal loudness at or below this: silence
VALLEY_DB, VALLEY_SCORE = -28.0, 68.0              #                                                     vocal_valley
SOFT_VALLEY_DB, SOFT_VALLEY_SCORE = -20.0, 36.0    #                                                     soft_valley
BREATH_SCORE = 42.0                                # broadband, unvoiced frames (breaths): a supporting cue
BAR_SCORE, BEAT_SCORE = 26.0, 10.0                 # bar starts (every 4 beats) and beats
SECTION_SCORE = 46.0                               # local peaks in the top 10% of chroma change
MERGE_TOLERANCE = 0.22                             # width (s) for merging nearby candidates; the merged time is a score-weighted mean
PLAN_MERGE_TOLERANCE = 0.08                        # width (s) for merging once more before planning; the song's two ends absorb candidates inside it and never move
FALLBACK_STEP = 0.25                               # zero-score candidates every 0.25 s, so a 5-10 s split always exists

# Scene cost (dynamic programming): value += boundary score - |length - target| * 5 - (extra below 7 s) - 18 (cost of adding a scene)
LENGTH_PENALTY = 5.0
COMFORT_SECONDS, SHORT_PENALTY = 7.0, 9.0
SCENE_COST = 18.0

VOCAL_ACTIVE_DB = -35.0              # a window counts as "singing" when the vocal RMS (0 dB = the song's maximum) is above this
VOCAL_SCENE_RATIO = 0.35             # scenes with at least this share of singing windows are vocal scenes (below it, instrumental)

# Instrumental detection (not in the original). The original's dB is relative to the vocal's own maximum, so separating a song
# with no singing makes the small leakage count as "singing" (measured on 2 cases: the vocal of an ACE-Step song with singing peaks
# around -15 dBFS; separating just its accompaniment gives a vocal peaking at -46 dBFS).
# The song is "no vocals" when the vocal's peak RMS is below NO_VOCAL_PEAK_DB in absolute terms, or NO_VOCAL_REL_DB or more below the mix's peak.
NO_VOCAL_PEAK_DB = -40.0
NO_VOCAL_REL_DB = -30.0
EPS = 1e-6


class AnalyzeError(Exception):
    """The song can't be split into scenes (a reason the user can act on)."""


@dataclass
class BoundaryCandidate:
    time: float
    score: float
    kind: str
    details: dict


def _local_minima(values, radius: int = 2):
    import numpy as np
    for index in range(radius, len(values) - radius):
        window = values[index - radius:index + radius + 1]
        if values[index] <= np.min(window):
            yield index


def _merge_candidates(candidates: list, tolerance: float = MERGE_TOLERANCE) -> list:
    if not candidates:
        return []
    merged: list = []
    for candidate in sorted(candidates, key=lambda item: item.time):
        if merged and candidate.time - merged[-1].time <= tolerance:
            previous = merged[-1]
            weight = max(previous.score, 1.0) + max(candidate.score, 1.0)
            previous.time = round(
                (previous.time * max(previous.score, 1.0) + candidate.time * max(candidate.score, 1.0))
                / weight, 3
            )
            previous.score += candidate.score
            kinds = set(previous.kind.split("+")) | set(candidate.kind.split("+"))
            previous.kind = "+".join(sorted(kinds))
            previous.details.update(candidate.details)
        else:
            merged.append(candidate)
    return merged


def analyze_boundaries(song: Path, vocals: Path) -> dict:
    """Boundary candidates, each with a reason, from the vocal and the original song (the original's analyze_boundaries, without writing boundary_analysis.json)."""
    import librosa
    import numpy as np
    sample_rate = SAMPLE_RATE
    hop_length = HOP_LENGTH
    vocal_wave, _ = librosa.load(str(vocals), sr=sample_rate, mono=True)
    song_wave, _ = librosa.load(str(song), sr=sample_rate, mono=True)
    duration = len(song_wave) / sample_rate

    rms = librosa.feature.rms(y=vocal_wave, frame_length=2048, hop_length=hop_length)[0]
    rms_db = librosa.amplitude_to_db(np.maximum(rms, 1e-8), ref=np.max)
    flatness = librosa.feature.spectral_flatness(
        y=vocal_wave, n_fft=2048, hop_length=hop_length
    )[0]
    zcr = librosa.feature.zero_crossing_rate(
        vocal_wave, frame_length=2048, hop_length=hop_length
    )[0]
    times = librosa.frames_to_time(np.arange(len(rms)), sr=sample_rate, hop_length=hop_length)

    mix_rms = librosa.feature.rms(y=song_wave, frame_length=2048, hop_length=hop_length)[0]
    vocal_peak_db, mix_peak_db = _peak_db(rms), _peak_db(mix_rms)
    has_voice = has_vocals(vocal_peak_db, mix_peak_db)

    candidates: list = []
    # In a song with no singing, candidates from vocal loudness (valleys, breaths) are only leakage noise, so skip them (beats, bars and section changes only)
    for index in (_local_minima(rms_db, radius=2) if has_voice else ()):
        second = float(times[index])
        if not 0.5 < second < duration - 0.5:
            continue
        db = float(rms_db[index])
        if db <= SILENCE_DB:
            score, kind = SILENCE_SCORE, "silence"
        elif db <= VALLEY_DB:
            score, kind = VALLEY_SCORE, "vocal_valley"
        elif db <= SOFT_VALLEY_DB:
            score, kind = SOFT_VALLEY_SCORE, "soft_valley"
        else:
            continue
        candidates.append(BoundaryCandidate(second, score, kind, {"vocal_db": round(db, 2)}))

    # Breaths are broadband and unvoiced. They are a supporting cue and never decide a boundary on their own
    flat_threshold = float(np.quantile(flatness, 0.72)) if len(flatness) else 1.0
    for index in (range(1, min(len(rms_db), len(flatness), len(zcr)) - 1) if has_voice else ()):
        db = float(rms_db[index])
        if -38 < db < -15 and flatness[index] >= flat_threshold and zcr[index] >= 0.08:
            second = float(times[index])
            candidates.append(BoundaryCandidate(
                second, BREATH_SCORE, "breath",
                {"vocal_db": round(db, 2), "flatness": round(float(flatness[index]), 3)},
            ))

    tempo, beat_frames = librosa.beat.beat_track(
        y=song_wave, sr=sample_rate, hop_length=hop_length, units="frames"
    )
    beat_times = librosa.frames_to_time(beat_frames, sr=sample_rate, hop_length=hop_length)
    for beat_index, second in enumerate(beat_times):
        if 0.5 < second < duration - 0.5:
            is_bar = beat_index % 4 == 0
            candidates.append(BoundaryCandidate(
                float(second), BAR_SCORE if is_bar else BEAT_SCORE,
                "bar" if is_bar else "beat", {},
            ))

    # Section changes seen as chroma change. A peak is a candidate, not a verse/chorus label
    chroma = librosa.feature.chroma_cqt(y=song_wave, sr=sample_rate, hop_length=hop_length)
    if chroma.shape[1] > 2:
        novelty = np.linalg.norm(np.diff(chroma, axis=1), axis=0)
        threshold = float(np.quantile(novelty, 0.9))
        for index in _local_minima(-novelty, radius=3):
            if novelty[index] >= threshold:
                second = float(times[min(index + 1, len(times) - 1)])
                candidates.append(BoundaryCandidate(
                    second, SECTION_SCORE, "section_change", {"novelty": round(float(novelty[index]), 3)}
                ))

    # A fine grid that guarantees a 5-10 s path. Its score is 0, so it loses to any natural candidate it competes with
    for second in np.arange(FALLBACK_STEP, duration, FALLBACK_STEP):
        candidates.append(BoundaryCandidate(float(second), 0.0, "fallback", {}))

    merged = _merge_candidates(candidates)
    return {
        "duration": round(duration, 3),
        "tempo": round(float(np.asarray(tempo).reshape(-1)[0]), 2),
        "window_seconds": hop_length / sample_rate,
        "rms_db": [round(float(value), 2) for value in rms_db],
        "vocal_peak_db": round(vocal_peak_db, 1),
        "mix_peak_db": round(mix_peak_db, 1),
        "has_vocals": has_voice,
        "candidates": [asdict(item) for item in merged],
    }


def _peak_db(rms) -> float:
    """The maximum of the 100 ms RMS values (absolute dBFS)."""
    import numpy as np
    return float(20 * np.log10(max(float(np.max(rms)), 1e-8))) if len(rms) else -160.0


def has_vocals(vocal_peak_db: float, mix_peak_db: float) -> bool:
    """Whether the separated vocal contains singing (see NO_VOCAL_PEAK_DB / NO_VOCAL_REL_DB)."""
    return vocal_peak_db >= NO_VOCAL_PEAK_DB and vocal_peak_db - mix_peak_db >= NO_VOCAL_REL_DB


def _boundary_penalty(duration: float, target: float) -> float:
    # 7-10 s is a comfortable length. 5 s is allowed but deliberately costs more
    penalty = abs(duration - target) * LENGTH_PENALTY
    if duration < COMFORT_SECONDS:
        penalty += (COMFORT_SECONDS - duration) * SHORT_PENALTY
    return penalty


def _vocal_ratio(rms_db: list, window: float, start: float, end: float, has_voice: bool = True) -> float:
    if not has_voice:
        return 0.0
    lo = max(0, int(start / window))
    hi = min(len(rms_db), max(lo + 1, math.ceil(end / window)))
    if hi <= lo:
        return 0.0
    return sum(float(value) > VOCAL_ACTIVE_DB for value in rms_db[lo:hi]) / (hi - lo)


def _scene(index: int, start: float, end: float, ratio: float, kind: str, score: float) -> dict:
    return {
        "index": index,
        "start": round(start, 3),
        "end": round(end, 3),
        "duration": round(end - start, 3),
        "vocal_ratio": round(ratio, 3),
        "kind": "vocal" if ratio >= VOCAL_SCENE_RATIO else "instrumental",
        "boundary_kind": kind,
        "boundary_score": round(score, 2),
    }


def plan_scenes(analysis: dict, *, min_seconds: float = 5.0, target_seconds: float = 9.0,
                max_seconds: float = 10.0) -> list:
    """Find, by dynamic programming, the best path that splits the whole song into scenes of [min, max] seconds.

    Differences from the original (the algorithm, constants and cost terms are the same):
      - The song's two ends (0 s and the end) never move. The original merges the ends with nearby candidates in the same pass,
        so a candidate within 0.08 s of the end shifts the end time and the scenes no longer cover [0, song length] exactly.
        Here, candidates near an end are absorbed into the end.
      - Times are rounded to 1 ms before planning (so the reported scene lengths match the lengths the programme checked).
      - The inner loop stops as soon as a scene would exceed max (same result, just faster).
      - When no path exists (for example when merging shifted times and the song length falls in a narrow range such as 10-10.5 s),
        the original raises an error; this switches to an even split (boundary_kind = even_split). If even that doesn't fit the range, it's an error.
      - Each scene gets a kind (vocal / instrumental). For a song with no singing (analysis["has_vocals"] false), every vocal_ratio is 0.
    """
    total = round(float(analysis["duration"]), 3)
    rms_db = analysis.get("rms_db", [])
    window = float(analysis.get("window_seconds", WINDOW_SECONDS))
    voiced = bool(analysis.get("has_vocals", True))
    if total <= min_seconds:
        return [_scene(1, 0.0, total, _vocal_ratio(rms_db, window, 0.0, total, voiced), "song_end", 0.0)]

    inner = [BoundaryCandidate(round(float(item["time"]), 3), float(item.get("score", 0.0)), str(item.get("kind", "")),
                               dict(item.get("details") or {}))
             for item in analysis.get("candidates", []) if 0 < float(item["time"]) < total]
    inner = [c for c in _merge_candidates(inner, tolerance=PLAN_MERGE_TOLERANCE)
             if PLAN_MERGE_TOLERANCE < c.time < total - PLAN_MERGE_TOLERANCE]
    points = [BoundaryCandidate(0.0, 0.0, "song_start", {})] + inner + [BoundaryCandidate(total, 0.0, "song_end", {})]

    best = [-math.inf] * len(points)
    previous = [-1] * len(points)
    best[0] = 0.0
    for end_index in range(1, len(points)):
        for start_index in range(end_index - 1, -1, -1):
            duration = points[end_index].time - points[start_index].time
            if duration > max_seconds + EPS:
                break
            if duration < min_seconds - EPS:
                continue
            value = best[start_index]
            if not math.isfinite(value):
                continue
            boundary_reward = 0.0 if end_index == len(points) - 1 else points[end_index].score
            value += boundary_reward - _boundary_penalty(duration, target_seconds) - SCENE_COST
            if value > best[end_index]:
                best[end_index] = value
                previous[end_index] = start_index

    if previous[-1] < 0:
        return _even_split(total, rms_db, window, voiced, min_seconds, max_seconds)

    path: list = []
    cursor = len(points) - 1
    while cursor >= 0:
        path.append(cursor)
        if cursor == 0:
            break
        cursor = previous[cursor]
    path.reverse()

    return [
        _scene(index, points[left].time, points[right].time,
               _vocal_ratio(rms_db, window, points[left].time, points[right].time, voiced),
               points[right].kind, points[right].score)
        for index, (left, right) in enumerate(zip(path, path[1:]), start=1)
    ]


def _even_split(total: float, rms_db: list, window: float, voiced: bool, min_seconds: float, max_seconds: float) -> list:
    count = max(1, math.ceil(total / max_seconds - 1e-9))
    if total / count < min_seconds - EPS:
        raise AnalyzeError(f"couldn't split the whole song ({total:g} s) into scenes of {min_seconds:g}-{max_seconds:g} s")
    edges = [round(total * i / count, 3) for i in range(count)] + [total]
    return [_scene(i, a, b, _vocal_ratio(rms_db, window, a, b, voiced), "song_end" if i == count else "even_split", 0.0)
            for i, (a, b) in enumerate(zip(edges, edges[1:]), start=1)]


def analyze(song: Path, vocals: Path, min_s: float = 5.0, max_s: float = 10.0, target_s: float = 8.0,
            dump: str = "") -> dict:
    for label, path in (("song", song), ("vocal", vocals)):
        if not Path(path).is_file():
            raise AnalyzeError(f"the {label} audio file doesn't exist: {path}")
    if not 0 < min_s <= max_s:
        raise AnalyzeError(f"the scene length range is not valid: --min {min_s:g} --max {max_s:g}")
    try:
        analysis = analyze_boundaries(Path(song), Path(vocals))
    except ImportError as e:
        raise AnalyzeError(f"a required package is missing ({e.name}): install librosa into this Python "
                           "(pip install librosa soundfile)") from e
    if dump:
        Path(dump).write_text(json.dumps(analysis, ensure_ascii=False, indent=2), encoding="utf-8")
    scenes = plan_scenes(analysis, min_seconds=min_s, target_seconds=target_s, max_seconds=max_s)
    return {"duration": analysis["duration"], "bpm": analysis["tempo"], "has_vocals": analysis["has_vocals"], "scenes": scenes}


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError):
            pass
    p = argparse.ArgumentParser(description="Split a song into 5-10 s scenes (one JSON line on stdout)")
    p.add_argument("song", help="the song's audio (a 44.1 kHz stereo WAV is expected)")
    p.add_argument("vocals", help="the separated vocal (vocals.wav from separate.py)")
    p.add_argument("--min", dest="min_s", type=float, default=5.0, help="shortest scene in seconds (default 5)")
    p.add_argument("--max", dest="max_s", type=float, default=10.0, help="longest scene in seconds (default 10)")
    p.add_argument("--target", dest="target_s", type=float, default=8.0, help="target scene length in seconds (default 8)")
    p.add_argument("--dump", default="", help="write the boundary candidates and the vocal loudness series to this JSON file (for checking)")
    args = p.parse_args(argv)
    warnings.filterwarnings("ignore")
    real_stdout, sys.stdout = sys.stdout, sys.stderr         # while working, send stdout to stderr so library prints never mix into the result line
    try:
        result = analyze(Path(args.song), Path(args.vocals), args.min_s, args.max_s, args.target_s, args.dump)
    except AnalyzeError as e:
        print(f"error: {e}", file=sys.stderr, flush=True)
        return 1
    except KeyboardInterrupt:
        print("error: interrupted", file=sys.stderr, flush=True)
        return 130
    except Exception as e:  # noqa: BLE001
        traceback.print_exc(file=sys.stderr)
        print(f"error: {type(e).__name__}: {e}", file=sys.stderr, flush=True)
        return 1
    finally:
        sys.stdout = real_stdout
    print(json.dumps(result, ensure_ascii=True), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
