"""Builds a good shot, fourteen faulty ones and four round trips, and checks that usd_check.py says the right thing about each.
Run it after changing the checker:  python selftest.py"""
import subprocess, sys, tempfile
from pathlib import Path

from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade

HERE = Path(__file__).resolve().parent
ASK = ["--fps", "25", "--frames", "1-100", "--lens", "35", "--size", "20-60"]


def shot(path, unit=1.0, y_up=False, fault=""):
    """Three towers, a floor and a tracking camera, the same in any unit or axis."""
    st = Usd.Stage.CreateNew(str(path))
    k = 1 / unit                                     # metres to scene units
    def pos(x, y, z):
        return Gf.Vec3d(x * k, z * k, -y * k) if y_up else Gf.Vec3d(x * k, y * k, z * k)
    if fault != "no-units":
        UsdGeom.SetStageMetersPerUnit(st, 0.01 if fault == "wrong-units" else unit)
        UsdGeom.SetStageUpAxis(st, UsdGeom.Tokens.y if y_up else UsdGeom.Tokens.z)
    st.SetTimeCodesPerSecond(24 if fault == "fps" else 25)
    st.SetFramesPerSecond(24 if fault == "fps" else 25)
    if fault != "no-range":
        st.SetStartTimeCode(1), st.SetEndTimeCode(90 if fault == "range" else 100)
    root = UsdGeom.Xform.Define(st, "/shot")
    if fault != "no-default":
        st.SetDefaultPrim(root.GetPrim())
    mat = UsdShade.Material.Define(st, "/shot/mat/concrete")
    tex = UsdShade.Shader.Define(st, "/shot/mat/concrete/tex")
    tex.CreateIdAttr("UsdUVTexture")
    (path.parent / "wall.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    file = {"missing": "gone.png", "absolute": str((path.parent / "wall.png").resolve())}.get(fault, "./wall.png")
    tex.CreateInput("file", Sdf.ValueTypeNames.Asset).Set(Sdf.AssetPath(file))
    for i, (w, d, h) in enumerate(((40, 30, 0.2), (8, 8, 24), (8, 8, 30), (8, 8, 18))):
        m = UsdGeom.Mesh.Define(st, f"/shot/tower_{i}")
        x = (0, -12, 0, 12)[i]
        pts = [pos(x + sx * w / 2, sy * d / 2, z) for z in (0, h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if fault != "empty" or i != 2:
            m.CreatePointsAttr([Gf.Vec3f(p) for p in pts])
            m.CreateFaceVertexCountsAttr([4] * 6)
            m.CreateFaceVertexIndicesAttr([0, 3, 2, 1, 4, 5, 6, 7, 0, 1, 5, 4, 1, 2, 6, 5, 2, 3, 7, 6, 3, 0, 4, 7])
        if fault != "bare" or i != 1:
            UsdShade.MaterialBindingAPI.Apply(m.GetPrim()).Bind(mat)
    if fault != "no-camera":
        cam = UsdGeom.Camera.Define(st, "/shot/ShotCam")
        tenths = 0.01 / unit                         # millimetres to tenths of a scene unit
        cam.CreateFocalLengthAttr(35 if fault == "raw-mm" else 35 * tenths)
        cam.CreateHorizontalApertureAttr(36 * tenths)
        cam.CreateVerticalApertureAttr(20.25 * tenths)
        op = cam.AddTranslateOp()
        op.Set(pos(0, -60, 12), 1), op.Set(pos(6, -60, 12), 130 if fault == "late-keys" else 100)
    if fault == "broken-link":
        st.DefinePrim("/shot/crane").GetReferences().AddReference("./crane.usda")
    st.GetRootLayer().Save()


def run(*args):
    r = subprocess.run([sys.executable, str(HERE / "usd_check.py"), *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


CASES = [  # fault, exit code, words the report must hold
    ("", 0, "PASS: 0 problem(s), 0 warning(s)"),
    ("missing", 1, "missing file(s)"), ("broken-link", 1, "crane.usda"), ("absolute", 0, "full path(s)"),
    ("no-default", 1, "no default prim"), ("no-units", 1, "does not state"), ("wrong-units", 1, "the longest side should be"),
    ("fps", 1, "24 fps, expected 25"), ("range", 1, "expected 1-100"), ("no-range", 1, "no frame range"),
    ("late-keys", 0, "outside the frame range"), ("raw-mm", 1, "100 times off"), ("no-camera", 1, "no camera"),
    ("bare", 0, "without a material"), ("empty", 0, "empty mesh"),
]

failed = 0
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    for fault, code, words in CASES:
        f = tmp / f"{fault or 'good'}.usda"
        shot(f, fault=fault)
        got, text = run(f, *ASK)
        ok = got == code and words in text
        failed += not ok
        print(f"{'ok ' if ok else 'BAD'}  {fault or 'good shot'}" + ("" if ok else f": exit {got}\n{text}"))

    shot(tmp / "unreal.usda", unit=0.01)                       # the same shot in centimetres
    shot(tmp / "houdini.usda", y_up=True)                      # and lying the other way
    shot(tmp / "cm.usda", unit=0.01, fault="raw-mm")           # 35 is right in centimetres
    shot(tmp / "shrunk.usda", fault="wrong-units")
    for name, a, b, code in (("metres against centimetres", "good", "unreal", 0), ("Z up against Y up", "good", "houdini", 0),
                             ("35 in a centimetre file is 35 mm", "good", "cm", 0), ("mislabelled units", "good", "shrunk", 1)):
        got, text = run(tmp / f"{a}.usda", "--against", tmp / f"{b}.usda")
        failed += got != code
        print(f"{'ok ' if got == code else 'BAD'}  {name}" + ("" if got == code else f": exit {got}\n{text}"))
print("\nAll as expected" if not failed else f"\n{failed} wrong")
sys.exit(bool(failed))
