"""Does make_people.py still match MPFB? Run after an MPFB update. No Blender needed.

    git clone --depth 1 https://github.com/makehumancommunity/mpfb2
    python check_api.py mpfb2

Reads MPFB's source as text (it runs none of it) and checks that every MPFB function our script calls exists and
still takes those arguments. It can't tell whether the function still does the same thing. Code: MIT."""
import ast, json, re, sys
from pathlib import Path

HERE, repo = Path(__file__).resolve().parent, Path(sys.argv[1] if len(sys.argv) > 1 else "mpfb2")
src = repo / "src" / "mpfb"
if not src.is_dir():
    sys.exit(f"{repo} is not a clone of makehumancommunity/mpfb2")
ours = ast.parse((HERE / "make_people.py").read_text(encoding="utf-8"))
MODULE = {"Human": "HumanService", "Target": "TargetService", "Asset": "AssetService", "Export": "ExportService", "Objects": "ObjectService"}
bad = checked = 0

defs = {}
for cls in MODULE.values():
    tree = ast.parse((src / "services" / f"{cls.lower()}.py").read_text(encoding="utf-8"))
    body = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls)
    defs[cls] = {f.name: f.args for f in body.body if isinstance(f, ast.FunctionDef)}

for call in ast.walk(ours):
    if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name) and call.func.value.id in MODULE):
        continue
    cls, name = MODULE[call.func.value.id], call.func.attr
    args, checked = defs[cls].get(name), checked + 1
    if args is None:
        print(f"FAIL  {cls}.{name} is gone"); bad += 1
        continue
    known = [a.arg for a in args.posonlyargs + args.args]
    wrong = [k.arg for k in call.keywords if k.arg not in known + [a.arg for a in args.kwonlyargs]]
    given = known[:len(call.args)] + [k.arg for k in call.keywords]
    needed = [a for a in known[:len(known) - len(args.defaults)] if a not in given]
    ok = not wrong and not needed and len(call.args) <= len(known)
    bad += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {cls}.{name}" + (f": no such argument {wrong}" if wrong else "") + (f": now needs {needed}" if needed else ""))

rigs = {p.name[4:-5] for p in (src / "data" / "rigs" / "standard").glob("rig.*.json")}
asked = {p.get("rig", "game_engine") for p in json.loads((HERE / "people.example.json").read_text())["people"]}
bad += bool(asked - rigs)
print(f"{'FAIL' if asked - rigs else 'PASS'}  rigs {sorted(asked)} (MPFB has {', '.join(sorted(rigs))})")
macro = json.loads((src / "data" / "targets" / "macrodetails" / "macro.json").read_text(encoding="utf-8"))["macrotargets"]
g = macro["gender"]["parts"][0]
ok = (g["low"], g["high"]) == ("female", "male")
bad += not ok
print(f"{'PASS' if ok else 'FAIL'}  gender 0 = {g['low']}, 1 = {g['high']}")
version = re.search(r'^version = "(.+)"', (src / "blender_manifest.toml").read_text(), re.M)[1]
print(f"\nMPFB {version}: {checked} calls checked, {bad} problem(s)")
sys.exit(bool(bad))
