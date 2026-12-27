"""Rigged, dressed people from a short JSON list, through the MPFB add-on for Blender.

    blender -b -P make_people.py -- --list                       # which clothes, hair and skins are installed
    blender -b -P make_people.py -- people.example.json --out people

Writes one FBX per person, people.blend with all of them in a row, and people.json with what was made.
Needs Blender 4.2+ with MPFB installed and enabled, and its "MakeHuman system assets" pack for skins, hair and clothes.
NOT RUN WITH MPFB YET: checked against MPFB 2.0.18's source with check_api.py, and run with a stand-in. Code: MIT.
"""
import argparse, importlib, json, random, sys
from pathlib import Path

import bpy

SLIDERS = ("gender", "age", "height", "weight", "muscle", "proportions")
WORDS = {"gender": {"woman": 0.0, "man": 1.0},              # MPFB: 0 is female, 1 is male
         "age": {"child": 0.19, "adult": 0.5, "older": 0.75, "old": 1.0}}
FACE = (("eyes", "low-poly.mhclo", "Eyes"), ("eyebrows", "eyebrow001.mhclo", "Eyebrows"),
        ("eyelashes", "eyelashes01.mhclo", "Eyelashes"), ("teeth", "teeth_base.mhclo", "Teeth"))


def mpfb(module, name):
    """MPFB is a Blender extension, so its package name depends on where it was installed from."""
    for loaded in list(sys.modules):
        if loaded.endswith("mpfb.services." + module):
            return getattr(importlib.import_module(loaded), name)
    sys.exit("MPFB is not enabled in this Blender. In Blender: Edit > Preferences > Get Extensions, search for MPFB, "
             "install and enable it, then run this again (without --factory-startup).")


def expand(people):
    """Turn 'count' and 'vary' into separate people. The same seed always gives the same crowd."""
    out = []
    for p in people:
        n, vary, rng = int(p.get("count", 1)), float(p.get("vary", 0)), random.Random(p.get("seed", p["name"]))
        for i in range(n):
            q = {k: v for k, v in p.items() if k not in ("count", "vary", "seed")}
            if n > 1:
                q["name"] = f"{p['name']}_{i + 1:02d}"
            for s in SLIDERS:
                v = p.get(s, 0.5)
                if isinstance(v, str):
                    if v not in WORDS.get(s, {}):
                        sys.exit(f"{p['name']}: {s} '{v}' should be a number from 0 to 1" + (f" or {', '.join(WORDS[s])}" if s in WORDS else ""))
                    v = WORDS[s][v]
                if not 0 <= v <= 1:
                    sys.exit(f"{p['name']}: {s} is {v}, but MPFB's sliders run from 0 to 1")
                if vary and s != "gender":
                    v = min(1.0, max(0.0, v + rng.uniform(-vary, vary)))
                q[s] = round(v, 3)
            out.append(q)
    names = [q["name"] for q in out]
    twice = {n for n in names if names.count(n) > 1}
    if twice:
        sys.exit(f"Two people share a name: {', '.join(sorted(twice))}")
    return out


def height(obj):
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = ev.to_mesh()
    z = [(ev.matrix_world @ v.co).z for v in mesh.vertices]
    ev.to_mesh_clear()
    return max(z) - min(z) if z else 0.0


def make(p, x):
    Human, Target, Asset = (mpfb(*a) for a in (("humanservice", "HumanService"), ("targetservice", "TargetService"), ("assetservice", "AssetService")))
    macro = Target.get_default_macro_info_dict()
    macro.update({s: p[s] for s in SLIDERS})
    if "race" in p:
        macro["race"] = {**dict.fromkeys(macro["race"], 0.0), **p["race"]}
    body = Human.create_human(macro_detail_dict=macro)
    body.name = p["name"]
    missing = []

    def find(kind, file):
        path = Asset.find_asset_absolute_path(file, asset_subdir=kind)
        if path is None:
            missing.append(f"{kind}/{file}")
        return path

    if p.get("skin") and (path := find("skins", p["skin"])):
        Human.set_character_skin(path, body, skin_type="GAMEENGINE")
    rig = Human.add_builtin_rig(body, p.get("rig", "game_engine"))
    wear = [*FACE, *(("clothes", c, "Clothes") for c in p.get("clothes", []))]
    if p.get("hair"):
        wear.append(("hair", p["hair"], "Hair"))
    for kind, file, label in wear:
        if path := find(kind, file):
            Human.add_mhclo_asset(path, body, asset_type=label, material_type="GAMEENGINE")
    bpy.context.view_layer.update()
    tall = height(body)
    rig.location.x = x
    return body, rig, {"name": p["name"], "height_m": round(tall, 2), "rig": p.get("rig", "game_engine"),
                       "bones": len(rig.data.bones), "missing": missing, "sliders": {s: p[s] for s in SLIDERS}}


def export(body, path):
    """FBX for Unreal: a baked copy, so the editable person stays in the .blend."""
    Export, Objects = mpfb("exportservice", "ExportService"), mpfb("objectservice", "ObjectService")
    root = Export.create_character_copy(body, name_suffix="_export")
    baked = Objects.find_object_of_type_amongst_nearest_relatives(root, "Basemesh")
    Export.bake_modifiers_remove_helpers(baked, bake_masks=True, bake_subdiv=True, remove_helpers=True, also_proxy=True)
    root.location = (0, 0, 0)
    family = [root, *Objects.get_list_of_children(root)]
    bpy.ops.object.select_all(action="DESELECT")
    for o in family:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, add_leaf_bones=False, bake_anim=False)
    for o in family:
        bpy.data.objects.remove(o)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser(prog="make_people.py")
    ap.add_argument("people", nargs="?", type=Path)
    ap.add_argument("--out", type=Path, default=Path("people"))
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)

    if a.list:
        Asset = mpfb("assetservice", "AssetService")
        for kind, ext in (("clothes", "mhclo"), ("hair", "mhclo"), ("skins", "mhmat")):
            Asset.update_asset_list(asset_subdir=kind, asset_type=ext)
            found = sorted(i["basename"] for i in Asset.get_asset_list(asset_subdir=kind, asset_type=ext).values())
            print(f"{kind} ({len(found)}): {', '.join(found) or 'none: install the MakeHuman system assets pack'}")
        return
    if not a.people:
        ap.error("give a JSON file of people, or --list")
    people = expand(json.loads(a.people.read_text(encoding="utf-8"))["people"])
    mpfb("humanservice", "HumanService")                     # stop here, before clearing the scene, if MPFB is not there
    a.out.mkdir(parents=True, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)

    report = []
    for i, p in enumerate(people):
        body, _, info = make(p, i * 1.2)
        export(body, a.out / f"{p['name']}.fbx")
        report.append(info)
        odd = "" if 0.4 < info["height_m"] < 2.3 else "  CHECK THE SCALE"
        print(f"{info['name']}: {info['height_m']:.2f} m, {info['rig']} rig, {info['bones']} bones{odd}"
              + (f"  MISSING {', '.join(info['missing'])}" if info["missing"] else ""))
    bpy.ops.wm.save_as_mainfile(filepath=str((a.out / "people.blend").resolve()))
    (a.out / "people.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    lost = sorted({m for r in report for m in r["missing"]})
    print(f"{len(report)} people in {a.out}" + (f". Not found: {', '.join(lost)} (try --list)" if lost else ""))
    if lost:
        sys.exit(1)


if __name__ == "__main__":
    main()
