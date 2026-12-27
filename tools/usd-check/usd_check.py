#!/usr/bin/env python3
"""Check a USD file before it goes from one 3D app to another (Blender, Unreal, Houdini, Infinigen).

    pip install usd-core
    python usd_check.py shot.usdc
    python usd_check.py shot.usdc --fps 25 --frames 1-200 --lens 35 --size 20-400
    python usd_check.py from_blender.usdc --against from_unreal.usda
    python usd_check.py shot.usdc --validators          # OpenUSD's own rules as well

Prints PASS, WARN or FAIL with the number behind each line, and exits 1 if anything fails. It never changes the file.
Python 3.9+. Code: MIT.
"""
import argparse, json, re, sys
from pathlib import Path

try:
    from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade, UsdUtils
except ImportError:
    sys.exit("This needs OpenUSD's Python package:  pip install usd-core")

lines = []


def say(level, text):
    lines.append((level, text))


def g(x):
    return f"{x:.4g}" if abs(x) < 1000 else f"{x:,.0f}"


def frames(text):
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)-(-?\d+(?:\.\d+)?)", text)
    if not m or float(m[1]) > float(m[2]):
        raise argparse.ArgumentTypeError(f"'{text}' should look like 1-200")
    return float(m[1]), float(m[2])


def read(path):
    """Everything worth comparing, in metres, millimetres and Z-up whatever the file uses."""
    try:
        stage = Usd.Stage.Open(str(path))
    except Exception as e:
        why = re.findall(r": '([^']+)'", str(e))
        sys.exit(f"FAIL  {path} does not open: {why[-1] if why else e}")
    unit = UsdGeom.GetStageMetersPerUnit(stage)
    y_up = UsdGeom.GetStageUpAxis(stage) == UsdGeom.Tokens.y
    start, end = stage.GetStartTimeCode(), stage.GetEndTimeCode()
    timed = stage.HasAuthoredTimeCodeRange()
    first = Usd.TimeCode(start) if timed else Usd.TimeCode.Default()

    def metres(v):
        x, y, z = (c * unit for c in v)
        return (x, -z, y) if y_up else (x, y, z)

    cams, meshes, bare, empty, lights = [], 0, [], [], 0
    keyed = [float("inf"), float("-inf")]
    everything = Usd.TraverseInstanceProxies(Usd.PrimDefaultPredicate)
    for prim in stage.Traverse(everything):
        for attr in prim.GetAttributes():
            times = attr.GetTimeSamples()
            if len(times) > 1:
                keyed = [min(keyed[0], times[0]), max(keyed[1], times[-1])]
        if prim.IsA(UsdGeom.Camera):
            cam = UsdGeom.Camera(prim)
            to_world = [UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(t).ExtractTranslation()
                        for t in ((Usd.TimeCode(start), Usd.TimeCode(end)) if timed else (first, first))]
            # USD keeps lens and sensor in tenths of a scene unit, not in millimetres
            cams.append({"path": str(prim.GetPath()),
                         "lens": cam.GetFocalLengthAttr().Get(first) * unit * 100,
                         "sensor": cam.GetHorizontalApertureAttr().Get(first) * unit * 100,
                         "from": metres(to_world[0]), "to": metres(to_world[1])})
        elif prim.IsA(UsdGeom.Mesh):
            meshes += 1
            pts = UsdGeom.Mesh(prim).GetPointsAttr().Get(first)
            if not pts:
                empty.append(str(prim.GetPath()))
            elif not UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()[0] and not any(
                    UsdShade.MaterialBindingAPI(s).ComputeBoundMaterial()[0] for s in UsdGeom.Subset.GetAllGeomSubsets(UsdGeom.Imageable(prim))):
                bare.append(str(prim.GetPath()))
        elif prim.HasAPI("LightAPI") or "Light" in prim.GetTypeName():
            lights += 1

    cache = UsdGeom.BBoxCache(first, [UsdGeom.Tokens.default_, UsdGeom.Tokens.render])
    box = cache.ComputeWorldBound(stage.GetPseudoRoot()).ComputeAlignedRange()
    size = None if box.IsEmpty() else tuple(abs(c) for c in metres(box.GetSize()))
    return {"stage": stage, "unit": unit, "up": "Y" if y_up else "Z", "fps": stage.GetTimeCodesPerSecond(),
            "start": start, "end": end, "timed": timed, "keyed": keyed if keyed[0] <= keyed[1] else None,
            "cams": cams, "meshes": meshes, "bare": bare, "empty": empty, "lights": lights, "size": size}


def dims(size):
    return " x ".join(g(c) for c in size) + " m"


def some(paths, n=3):
    return ", ".join(paths[:n]) + (f" and {len(paths) - n} more" if len(paths) > n else "")


def check(path, a):
    f = read(path)
    stage = f["stage"]

    errors = stage.GetCompositionErrors()
    for e in errors[:5]:
        say("FAIL", "broken link inside the file: " + str(e).strip().splitlines()[0][:200])
    _, assets, missing = UsdUtils.ComputeAllDependencies(Sdf.AssetPath(str(path)))
    if missing:
        say("FAIL", f"{len(missing)} missing file(s): {some([str(m) for m in missing])}")
    else:
        say("PASS", f"no missing files ({len(assets)} textures or other assets found)")

    absolute = set()
    def look(p):
        if re.match(r"^([A-Za-z]:[\\/]|/|\\\\)", p):
            absolute.add(p)
        return p
    for layer in stage.GetUsedLayers():
        if not layer.anonymous and not layer.identifier.endswith(".usdz"):
            copy = Sdf.Layer.CreateAnonymous()
            copy.TransferContent(layer)
            UsdUtils.ModifyAssetPaths(copy, look)
    if absolute:
        say("WARN", f"{len(absolute)} full path(s) that only work on this computer: {some(sorted(absolute))}")

    default = stage.GetDefaultPrim()
    say("PASS" if default else "FAIL", f"default prim: {default.GetPath()}" if default
        else "no default prim: another file cannot reference this one without naming a path")

    units = UsdGeom.StageHasAuthoredMetersPerUnit(stage)
    up = stage.HasAuthoredMetadata("upAxis")
    say("PASS" if units and up else "WARN", f"1 unit = {g(f['unit'])} m, {f['up']} up" + ("" if units and up else
        f" is a guess: the file does not state {' or '.join(n for n, ok in (('its units', units), ('its up axis', up)) if not ok)}"))

    if f["size"] is None:
        say("WARN", "nothing with a size in the file")
    else:
        big = max(f["size"])
        if a.size:
            ok = a.size[0] <= big <= a.size[1]
            say("PASS" if ok else "FAIL", f"size {dims(f['size'])}" + ("" if ok else f": the longest side should be {g(a.size[0])} to {g(a.size[1])} m"))
        else:
            odd = big < 0.01 or big > 50000
            say("WARN" if odd else "PASS", f"size {dims(f['size'])}" + (": check the units" if odd else " (pass --size to test it)"))

    if f["timed"]:
        n = f["end"] - f["start"] + 1
        want = a.fps
        say("PASS" if not want or abs(f["fps"] - want) < 1e-3 else "FAIL",
            f"{g(f['fps'])} fps" + (f", expected {g(want)}" if want and abs(f["fps"] - want) >= 1e-3 else ""))
        real = (f["start"], f["end"])
        ok = not a.frames or real == a.frames
        say("PASS" if ok else "FAIL", f"frames {g(real[0])}-{g(real[1])} ({n / f['fps']:.2f} s)" + ("" if ok else f", expected {g(a.frames[0])}-{g(a.frames[1])}"))
        if f["keyed"] and (f["keyed"][0] < real[0] - 1e-6 or f["keyed"][1] > real[1] + 1e-6):
            say("WARN", f"animation runs {g(f['keyed'][0])}-{g(f['keyed'][1])}, outside the frame range")
        elif not f["keyed"]:
            say("WARN", "a frame range but nothing animated")
    elif a.fps or a.frames:
        say("FAIL", "no frame range in the file")
    elif f["keyed"]:
        say("WARN", f"animated ({g(f['keyed'][0])}-{g(f['keyed'][1])}) but the file states no frame range")
    else:
        say("PASS", "a still scene, no frame range")

    if not f["cams"]:
        say("FAIL" if a.lens else "WARN", "no camera")
    for c in f["cams"]:
        text = f"camera {c['path']}: {g(c['lens'])} mm on a {g(c['sensor'])} mm sensor"
        if a.lens and abs(c["lens"] - a.lens) > 0.01 * a.lens:
            hint = next((": 100 times off, so the exporter got the units wrong (USD stores lenses in tenths of a scene unit)"
                         for k in (100, 0.01) if abs(c["lens"] / k - a.lens) <= 0.01 * a.lens), "")
            say("FAIL", f"{text}, expected {g(a.lens)} mm{hint}")
        elif not 4 <= c["sensor"] <= 100:
            say("FAIL", f"{text}: no real camera has that sensor, so the exporter mixed up its units")
        else:
            say("PASS", text)

    say("PASS" if f["meshes"] else "WARN", f"{f['meshes']} mesh(es), {f['lights']} light(s)")
    if f["empty"]:
        say("WARN", f"{len(f['empty'])} empty mesh(es): {some(f['empty'])}")
    if f["bare"]:
        say("WARN", f"{len(f['bare'])} mesh(es) without a material: {some(f['bare'])}")

    if a.validators:
        from pxr import UsdValidation
        found = {}
        context = UsdValidation.ValidationContext(UsdValidation.ValidationRegistry().GetOrLoadAllValidators())
        for e in context.Validate(stage):
            found.setdefault((e.GetName(), e.GetMessage().strip().splitlines()[0][:160] if e.GetMessage() else ""), []).append(e)
        for (name, message), es in list(found.items())[:12]:
            say("WARN", f"OpenUSD rule {name}: {message}")
        if not found:
            say("PASS", "OpenUSD's own rules")
    return f


def compare(x, y):
    """Is this still the same shot after a round trip?"""
    def same(label, p, q, tol, unit=""):
        ok = abs(p - q) <= tol
        say("PASS" if ok else "FAIL", f"{label}: {g(p)}{unit} and {g(q)}{unit}" + ("" if ok else ", not the same"))

    if x["size"] and y["size"]:
        ok = all(abs(p - q) <= 0.01 * max(p, q, 0.01) for p, q in zip(x["size"], y["size"]))
        ratio = max(x["size"]) / max(max(y["size"]), 1e-12)
        say("PASS" if ok else "FAIL", f"size: {dims(x['size'])} and {dims(y['size'])}" + ("" if ok else f", {g(ratio)} times different on the longest side"))
    same("frame rate", x["fps"], y["fps"], 1e-3, " fps")
    same("length", x["end"] - x["start"] + 1, y["end"] - y["start"] + 1, 0.5, " frames")
    same("meshes", x["meshes"], y["meshes"], 0)
    same("cameras", len(x["cams"]), len(y["cams"]), 0)
    others = {c["path"].rsplit("/", 1)[-1].lower(): c for c in y["cams"]}
    for i, c in enumerate(x["cams"]):
        d = others.get(c["path"].rsplit("/", 1)[-1].lower()) or (y["cams"][i] if len(x["cams"]) == len(y["cams"]) else None)
        if d is None:
            say("FAIL", f"camera {c['path']} has no partner in the other file")
            continue
        name = c["path"].rsplit("/", 1)[-1]
        same(f"{name} lens", c["lens"], d["lens"], 0.01 * c["lens"], " mm")
        same(f"{name} sensor", c["sensor"], d["sensor"], 0.01 * c["sensor"], " mm")
        for when in ("from", "to"):
            gap = Gf.Vec3d(*c[when]) - Gf.Vec3d(*d[when])
            say("PASS" if gap.GetLength() < 0.02 else "FAIL", f"{name} at the {'first' if when == 'from' else 'last'} frame: {gap.GetLength() * 100:.1f} cm apart")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("--fps", type=float)
    ap.add_argument("--frames", type=frames, metavar="1-200")
    ap.add_argument("--lens", type=float, metavar="MM")
    ap.add_argument("--size", type=frames, metavar="20-400", help="longest side of the whole scene, in metres")
    ap.add_argument("--against", type=Path, help="a second file that should hold the same shot")
    ap.add_argument("--validators", action="store_true", help="also run the rules that ship with OpenUSD")
    ap.add_argument("--json", type=Path, help="write the result here as well")
    a = ap.parse_args()
    for p in filter(None, (a.file, a.against)):
        if not p.is_file():
            sys.exit(f"FAIL  no such file: {p}")
    one = check(a.file, a)
    if a.against:
        compare(one, read(a.against))
    for level, text in lines:
        print(f"{level}  {text}")
    fails = sum(level == "FAIL" for level, _ in lines)
    warns = sum(level == "WARN" for level, _ in lines)
    print(f"\n{'FAIL' if fails else 'PASS'}: {fails} problem(s), {warns} warning(s)")
    if a.json:
        a.json.write_text(json.dumps({"file": str(a.file), "ok": not fails, "lines": lines}, indent=1), encoding="utf-8")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
