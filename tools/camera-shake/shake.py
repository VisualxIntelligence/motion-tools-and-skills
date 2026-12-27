#!/usr/bin/env python3
"""Recorded camera shake as plain numbers: sample it, list it, or bake it to a table.

    python shake.py list
    python shake.py bake closeup --fps 25 --seconds 8 --strength 0.6 -o shake.csv
    python shake.py bake walk --fps 24 --seconds 10 --space unreal -o walk.json

Python 3.9+, standard library only. blender_shake.py and unreal_shake.py import it.
Data: shakes.json (CC0, see LICENSE-DATA.md). Code: MIT.
"""
import argparse, csv, json, math, sys
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parent / "shakes.json").read_text(encoding="utf-8"))["shakes"]
AXES = ("x", "y", "z", "rx", "ry", "rz")


def _channels(name):
    if name not in DATA:
        raise ValueError(f"No shake called '{name}'. Choose from: {', '.join(DATA)}")
    s = DATA[name]
    return s, (s["pos"] or [None] * 3) + s["rot"]


def _at(values, f):
    """Periodic cubic (Catmull-Rom) through the recorded frames. The last frame repeats the first."""
    n = len(values) - 1
    i, u = math.floor(f), f - math.floor(f)
    a, b, c, d = (values[(i + k) % n] for k in (-1, 0, 1, 2))
    return b + 0.5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))


def loop_seconds(name, speed=1.0):
    return (DATA[name]["frames"] - 1) / DATA[name]["fps"] / speed


def sample(name, t, strength=1.0, position=None, speed=1.0, offset=0.0, centre=True):
    """Shake at t seconds: x, y, z in metres and rx, ry, rz in radians, in the camera's own axes.

    strength scales everything; position overrides it for movement only (0 = rotation only).
    offset (seconds into the recording) stops two cameras from shaking together.
    centre keeps the average framing where you set it; False gives the recording as captured.
    """
    s, channels = _channels(name)
    f = (t * speed + offset) * s["fps"]
    position = strength if position is None else position
    out = {}
    for axis, values in zip(AXES, channels):
        if values is None:
            out[axis] = 0.0
            continue
        mean = sum(values[:-1]) / (len(values) - 1) if centre else 0.0
        out[axis] = (_at(values, f) - mean) * (strength if axis[0] == "r" else position)
    return out


def matrix(p):
    """3x3 rotation for a sample: X first, then Y, then Z (Blender's 'XYZ', three.js 'ZYX')."""
    (cx, sx), (cy, sy), (cz, sz) = ((math.cos(p[k]), math.sin(p[k])) for k in ("rx", "ry", "rz"))
    return [[cy * cz, sx * sy * cz - cx * sz, cx * sy * cz + sx * sz],
            [cy * sz, sx * sy * sz + cx * cz, cx * sy * sz - sx * cz],
            [-sy, sx * cy, cx * cy]]


def to_unreal(p):
    """The same shake for an Unreal camera (x forward, y right, z up): centimetres and degrees."""
    m = matrix(p)
    back, right, up = ([-m[2][c], m[0][c], m[1][c]] for c in (2, 0, 1))
    fwd = [-v for v in back]
    return {"x": -100 * p["z"], "y": 100 * p["x"], "z": 100 * p["y"],
            "roll": math.degrees(math.atan2(-right[2], up[2])),
            "pitch": math.degrees(math.asin(max(-1.0, min(1.0, fwd[2])))),
            "yaw": math.degrees(math.atan2(fwd[1], fwd[0]))}


def bake(name, fps, frames, fade_in=0.0, fade_out=0.0, space="camera", **kw):
    """One row per frame. The fades (seconds) let a locked-off shot start or stop shaking."""
    strength, position = kw.pop("strength", 1.0), kw.pop("position", None)
    position = strength if position is None else position
    rows, last = [], (frames - 1) / fps
    for i in range(frames):
        t = i / fps
        g = 1.0
        for d, length in ((t, fade_in), (last - t, fade_out)):
            if length > 0:
                u = max(0.0, min(1.0, d / length))
                g *= u * u * (3 - 2 * u)
        p = sample(name, t, strength=strength * g, position=position * g, **kw)
        rows.append({"frame": i, **(to_unreal(p) if space == "unreal" else p)})
    return rows


def stats(name):
    s = DATA[name]
    n = s["frames"] - 1
    rows = [sample(name, i / s["fps"]) for i in range(n)]
    angle = [math.degrees(math.hypot(r["rx"], r["ry"])) for r in rows]
    move = [100 * math.sqrt(r["x"] ** 2 + r["y"] ** 2 + r["z"] ** 2) for r in rows]
    rms = lambda v: math.sqrt(sum(x * x for x in v) / len(v))
    return {"loop_s": n / s["fps"], "aim_rms_deg": rms(angle), "aim_peak_deg": max(angle),
            "move_rms_cm": rms(move), "px_1080p_35mm": math.tan(math.radians(rms(angle))) * 35 / 36 * 1920}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="the recordings, with how strong each one is")
    b = sub.add_parser("bake", help="write one row per frame")
    b.add_argument("name", choices=list(DATA), metavar="name")
    b.add_argument("--fps", type=float, required=True)
    b.add_argument("--seconds", type=float, required=True)
    b.add_argument("--strength", type=float, default=1.0)
    b.add_argument("--position", type=float, help="movement only; 0 = rotation only (default: same as --strength)")
    b.add_argument("--speed", type=float, default=1.0)
    b.add_argument("--offset", type=float, default=0.0, help="start this many seconds into the recording")
    b.add_argument("--fade-in", type=float, default=0.0)
    b.add_argument("--fade-out", type=float, default=0.0)
    b.add_argument("--space", choices=("camera", "unreal"), default="camera")
    b.add_argument("-o", "--out", help=".csv or .json (default: CSV to the screen)")
    a = ap.parse_args()

    if a.cmd == "list":
        print(f"{'name':14}{'loop':>7}{'aim rms':>10}{'peak':>8}{'moves':>9}{'px at 1080p, 35 mm':>21}")
        for k in DATA:
            s = stats(k)
            print(f"{k:14}{s['loop_s']:6.1f}s{s['aim_rms_deg']:9.2f}°{s['aim_peak_deg']:7.1f}°"
                  f"{s['move_rms_cm']:7.1f}cm{s['px_1080p_35mm']:21.0f}")
        return
    if a.fps <= 0 or a.speed <= 0 or a.seconds <= 0:
        ap.error("--fps, --speed and --seconds must be above 0")
    rows = bake(a.name, a.fps, round(a.seconds * a.fps), a.fade_in, a.fade_out, a.space,
                strength=a.strength, position=a.position, speed=a.speed, offset=a.offset)
    if a.out and a.out.lower().endswith(".json"):
        Path(a.out).write_text(json.dumps({"name": a.name, "fps": a.fps, "space": a.space, "rows": rows}), encoding="utf-8")
    else:
        f = open(a.out, "w", newline="", encoding="utf-8") if a.out else sys.stdout
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows({k: v if k == "frame" else round(v, 6) for k, v in r.items()} for r in rows)
        if a.out:
            f.close()
    if a.out:
        print(f"{a.out}: {len(rows)} frames of '{a.name}' at {a.fps:g} fps ({a.space} axes)")


if __name__ == "__main__":
    main()
