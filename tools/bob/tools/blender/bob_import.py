# Bob scene importer for Blender.
#
# Opens a Bob scene (`bob eval --scene --out scene.glb script.pipe`) in Blender with
# editable node materials that approximate Bob's procedural shaders, Bob's camera and
# lights, and (when the .pipe source is known) Bob's world and ground plane.
#
# Install: Edit > Preferences > Add-ons > Install..., pick this file, tick "Import-Export:
# Bob scene importer". Then File > Import > Bob scene (.glb/.pipe).
# Script use: blender --python tools/blender/bob_import.py -- scene.glb [--bob /path/to/bob]

bl_info = {
    "name": "Bob scene importer",
    "author": "Bob",
    "version": (1, 1, 0),
    "blender": (4, 0, 0),
    "location": "File > Import > Bob scene (.glb/.pipe)",
    "description": "Import Bob scenes with node materials that match Bob's shaders",
    "category": "Import-Export",
}

import ast
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

import bpy
from bpy.props import BoolProperty, EnumProperty, StringProperty
from bpy_extras.io_utils import ImportHelper
from mathutils import Matrix, Vector

# ---------------------------------------------------------------------------
# Bob's material presets (src/lang.rt `preset`): what a material's name adds that the
# GLB does not carry (bump, brushed anisotropy, metal edge tint).


def preset_extras(name):
    n = (name or "").lower()
    out = {}
    if any(k in n for k in ("steel", "chrome", "aluminum", "aluminium", "metal")):
        al = "aluminum" in n or "aluminium" in n
        out["edge"] = (0.97, 0.979, 0.988) if al else (0.571, 0.556, 0.688) if "chrome" in n else (0.577, 0.54, 0.579)
        if "brushed" in n:
            out["aniso"] = 0.8
    elif "gold" in n or "brass" in n:
        out["edge"] = (0.988, 0.976, 0.843) if "brass" in n else (0.998, 0.981, 0.751)
    elif "copper" in n:
        out["edge"] = (0.996, 0.957, 0.823)
    elif "water" in n:
        out["depth"] = 1.0
    elif "concrete" in n or "stone" in n:
        out["bump"] = 0.3
    elif "alpine" in n:
        out["bump"] = 0.4
    return out


# ---------------------------------------------------------------------------
# A tolerant reader for the parts of a .pipe source the GLB leaves out: mat() arguments
# per part (bump, wear, dirt, plank, aniso, edge, lit, snow, round, photo textures),
# world(), ground() and render(). Anything it cannot evaluate is skipped.

_MATH = {
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan, "asin": math.asin,
    "acos": math.acos, "atan": math.atan, "atan2": math.atan2, "abs": abs, "floor": math.floor,
    "ceil": math.ceil, "round": round, "min": min, "max": max, "len": len, "sum": sum,
    "radians": math.radians, "degrees": math.degrees, "pi": math.pi,
    "lerp": lambda a, b, x: a + (b - a) * x, "clamp": lambda x, lo, hi: max(lo, min(hi, x)),
    "true": True, "false": False, "True": True, "False": False,
}


def _ev(node, env):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, (ast.Tuple, ast.List)):
        return tuple(_ev(e, env) for e in node.elts)
    if isinstance(node, ast.Name):
        if node.id in env:
            return env[node.id]
        if node.id in _MATH:
            return _MATH[node.id]
        return node.id  # bare words such as shader=wood
    if isinstance(node, ast.UnaryOp):
        v = _ev(node.operand, env)
        return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.BinOp):
        a, b = _ev(node.left, env), _ev(node.right, env)
        ops = {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b,
               ast.Div: lambda: a / b, ast.FloorDiv: lambda: a // b, ast.Mod: lambda: a % b,
               ast.Pow: lambda: a ** b}
        return ops[type(node.op)]()
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and callable(_MATH.get(node.func.id)):
        return _MATH[node.func.id](*[_ev(a, env) for a in node.args])
    raise ValueError("unsupported")


def _split_top(s, sep):
    out, depth, cur, q = [], 0, [], None
    for c in s:
        if q:
            cur.append(c)
            if c == q:
                q = None
            continue
        if c in "\"'":
            q = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if c == sep and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(c)
    out.append("".join(cur))
    return out


def _call(seg, env):
    """'name(args)' -> (name, [positional], {kw}) with what could be evaluated."""
    m = re.match(r"\s*([A-Za-z_]\w*)\s*\((.*)\)\s*$", seg, re.S)
    if not m:
        return None
    args, kw = [], {}
    for a in _split_top(m.group(2), ","):
        if not a.strip():
            continue
        km = re.match(r"\s*([A-Za-z_]\w*)\s*=(?!=)(.*)$", a, re.S)
        try:
            if km:
                kw[km.group(1)] = _ev(ast.parse(km.group(2).strip(), mode="eval").body, env)
            else:
                args.append(_ev(ast.parse(a.strip(), mode="eval").body, env))
        except Exception:
            pass
    return m.group(1), args, kw


def read_pipe(path):
    """Hints from a .pipe source: {'mats': {part: kw}, 'world': kw, 'ground': kw|None,
    'render': kw, 'lights': [kw], 'dir': folder}."""
    hints = {"mats": {}, "world": None, "ground": None, "render": {}, "lights": [], "camera": {}, "dir": os.path.dirname(os.path.abspath(path))}
    try:
        with open(path, encoding="utf-8") as source:
            text = source.read()
    except OSError:
        return hints
    stmts = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].rstrip() if '"' not in line.split("#", 1)[0] else line.rstrip()
        if not line.strip():
            continue
        if line.lstrip().startswith("|") and stmts:
            stmts[-1] += " " + line.strip()
        else:
            stmts.append(line)
    env = {"W": 640, "H": 480, "SPP": 32, "t": 0, "frame": 0, "frames": 1, "fps": 30}
    for s in stmts:
        if s.lstrip().startswith("def "):
            continue
        am = re.match(r"\s*([A-Za-z_]\w*)\s*=(?!=)(.*)$", s, re.S)
        name, rhs = (am.group(1), am.group(2)) if am else (None, s)
        segs = _split_top(rhs, "|")
        if name and len(segs) == 1:
            try:
                env[name] = _ev(ast.parse(rhs.strip(), mode="eval").body, env)
                continue
            except Exception:
                pass
        for seg in segs:
            c = _call(seg, env)
            if not c:
                continue
            fn, args, kw = c
            if fn == "mat" and name:
                d = dict(kw)
                if args and isinstance(args[0], str):
                    d["_preset"] = args[0]
                hints["mats"][name] = d
            elif fn in ("world", "sky") and not name:
                hints["world"] = dict(hints["world"] or {}, **kw)
            elif fn in ("ground", "floor") and not name:
                d = dict(kw)
                if args and isinstance(args[0], str):
                    d["_preset"] = args[0]
                hints["ground"] = d
            elif fn == "camera" and not name:
                hints["camera"] = dict(kw)
                if len(args) > 1 and "look" not in kw:
                    hints["camera"]["look"] = args[1]
            elif fn in ("render", "settings") and not name:
                hints["render"].update(kw)
            elif fn in ("light", "sun") and not name:
                d = dict(kw)
                d["_kind"] = args[0] if fn == "light" and args else "sun"
                hints["lights"].append(d)
    return hints


# ---------------------------------------------------------------------------
# GLB reading (the importer drops some of what we need, such as light kinds).


def read_glb_json(path):
    with open(path, "rb") as f:
        head = f.read(12)
        if head[:4] != b"glTF":
            return json.loads(head + f.read())
        n, kind = struct.unpack("<II", f.read(8))
        return json.loads(f.read(n))


# ---------------------------------------------------------------------------
# Node building helpers.


class Graph:
    def __init__(self, nt):
        self.nt = nt
        self.x = -1600

    def node(self, kind, label=None, **inputs):
        n = self.nt.nodes.new(kind)
        n.location = (self.x, 300 - 40 * (len(self.nt.nodes) % 30))
        self.x += 30
        if label:
            n.label = label
        for k, v in inputs.items():
            self.set(n.inputs[k], v)
        return n

    def set(self, sock, v):
        if hasattr(v, "is_output") or hasattr(v, "links"):
            self.nt.links.new(v, sock)
            return
        for l in list(sock.links):
            self.nt.links.remove(l)
        if isinstance(v, (tuple, list)) and len(v) == 3 and sock.type == "RGBA":
            sock.default_value = (v[0], v[1], v[2], 1.0)
        else:
            sock.default_value = v

    def math(self, op, a, b=0.0, c=None, clamp=False):
        n = self.node("ShaderNodeMath")
        n.operation = op
        n.use_clamp = clamp
        self.set(n.inputs[0], a)
        self.set(n.inputs[1], b)
        if c is not None:
            self.set(n.inputs[2], c)
        return n.outputs[0]

    def vmath(self, op, a, b=(0, 0, 0), c=None, scale=None):
        n = self.node("ShaderNodeVectorMath")
        n.operation = op
        self.set(n.inputs[0], a)
        self.set(n.inputs[1], b)
        if c is not None:
            self.set(n.inputs[2], c)
        if scale is not None:
            self.set(n.inputs[3], scale)
        return n.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else n.outputs["Vector"]

    def xyz(self, v):
        n = self.node("ShaderNodeSeparateXYZ")
        self.set(n.inputs[0], v)
        return n.outputs[0], n.outputs[1], n.outputs[2]

    def combine(self, x, y, z):
        n = self.node("ShaderNodeCombineXYZ")
        self.set(n.inputs[0], x)
        self.set(n.inputs[1], y)
        self.set(n.inputs[2], z)
        return n.outputs[0]

    def fbm(self, v, octaves, label=None):
        """Bob's fractal value noise in [0, 1]: Blender's Perlin noise, octave count matched."""
        n = self.node("ShaderNodeTexNoise", label or "fbm")
        n.noise_dimensions = "3D"
        self.set(n.inputs["Vector"], v)
        n.inputs["Scale"].default_value = 1.0
        n.inputs["Detail"].default_value = max(0.0, octaves - 1.0)
        n.inputs["Roughness"].default_value = 0.5
        if "Lacunarity" in n.inputs:
            n.inputs["Lacunarity"].default_value = 2.03
        # Perlin fBm hugs 0.5 more than value noise does: widen it to Bob's spread.
        m = self.node("ShaderNodeMapRange")
        m.clamp = True
        self.set(m.inputs["Value"], n.outputs["Fac"])
        m.inputs["From Min"].default_value = 0.2
        m.inputs["From Max"].default_value = 0.8
        return m.outputs["Result"]

    def frac(self, a):
        return self.math("FRACT", a)

    def mod2(self, a):
        # floor(a) mod 2 as 0/1 for any sign
        return self.math("FLOORED_MODULO", self.math("FLOOR", a), 2.0)

    def mix_rgb(self, fac, a, b, label=None):
        n = self.node("ShaderNodeMix", label)
        n.data_type = "RGBA"
        n.clamp_factor = True
        self.set(n.inputs["Factor"], fac)
        self.set(n.inputs[6], a)
        self.set(n.inputs[7], b)
        return n.outputs[2]

    def smoothstep(self, e0, e1, x):
        n = self.node("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        n.clamp = True
        if e0 > e1:
            # Bob's smooth_step with falling edges: the same curve on -x.
            x = self.math("MULTIPLY", x, -1.0)
            e0, e1 = -e0, -e1
        self.set(n.inputs["Value"], x)
        n.inputs["From Min"].default_value = e0
        n.inputs["From Max"].default_value = e1
        return n.outputs["Result"]


def _rgb(v, d=(0.8, 0.8, 0.8)):
    if isinstance(v, (tuple, list)) and len(v) >= 3:
        return (float(v[0]), float(v[1]), float(v[2]))
    return d


def _find_file(rel, hints):
    if not rel:
        return None
    cands = [rel]
    d = hints.get("dir") if hints else None
    while d:
        cands.append(os.path.join(d, rel))
        nd = os.path.dirname(d)
        if nd == d:
            break
        d = nd
    for c in cands:
        if os.path.isfile(c):
            return os.path.abspath(c)
    return None


def build_material(mat, info, centre, half_h, hints=None, origin=None):
    """Rebuild `mat` as a Principled BSDF tree approximating Bob's shader.

    info: {'shader', 'color', 'color2', 'scale', 'metallic', 'roughness', 'alpha',
    'emissive', 'emission', 'transmission', 'ior', 'clearcoat', 'sheen', plus hint keys
    'bump', 'wear', 'dirt', 'plank', 'aniso', 'edge', 'lit', 'snow', 'round', 'texture',
    'rough_tex', 'bump_tex', 'tscale'}; centre/half_h: the part's bounding box centre (object
    space) and half height, which Bob's patterns are relative to."""
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    g = Graph(nt)
    k = info.get("shader", "") or ""
    c1 = _rgb(info.get("color"))
    c2 = _rgb(info.get("color2"), c1)
    scale = float(info.get("scale", 1.0) or 1.0)
    rough0 = float(info.get("roughness", 0.5))
    metallic0 = float(info.get("metallic", 0.0))
    bump = float(info.get("bump", 0.0) or 0.0)

    out = g.node("ShaderNodeOutputMaterial")
    bsdf = g.node("ShaderNodeBsdfPrincipled", "Bob material")
    out.location = (600, 300)
    bsdf.location = (300, 300)
    nt.links.new(bsdf.outputs[0], out.inputs[0])

    tc = g.node("ShaderNodeTexCoord")
    # Bob's patterns live in the part's own space, centred on its bounding box.
    coords = tc.outputs["Object"]
    if origin is not None:
        # Photo projections and snow height still use the original Bob coordinates.
        coords = g.vmath("ADD", coords, tuple(origin))
        centre = centre + origin
    p = g.vmath("SUBTRACT", coords, tuple(centre))
    p.node.label = "p (part space)"
    q = g.vmath("MULTIPLY_ADD", p, (scale, scale, scale), (1.234e-4,) * 3)
    q.node.label = "q = p * scale"
    geo = g.node("ShaderNodeNewGeometry")

    s = None          # pattern value in [0, 1]
    height = None     # what the bump node reads
    base = None
    rough = None
    metal = None
    emit_col = None
    gap = None
    tone = None

    plank = float(info.get("plank", 0.0) or 0.0)
    if plank > 0 and k == "wood":
        # Floor boards `plank` wide along x, 7x as long, staggered rows, dark joints.
        px, py, pz = g.xyz(p)
        L = plank * 7.0
        j = g.math("FLOOR", g.math("DIVIDE", py, plank))
        wn = g.node("ShaderNodeTexWhiteNoise", "board hash")
        wn.noise_dimensions = "2D"
        g.set(wn.inputs["Vector"], g.combine(j, 3.0, 0.0))
        u = g.math("ADD", g.math("DIVIDE", px, L), wn.outputs["Value"])
        ub = g.math("FLOOR", u)
        wn2 = g.node("ShaderNodeTexWhiteNoise", "plank hash")
        wn2.noise_dimensions = "2D"
        g.set(wn2.inputs["Vector"], g.combine(ub, j, 0.0))
        h = wn2.outputs["Value"]
        fy = g.math("MULTIPLY", g.math("SUBTRACT", g.math("DIVIDE", py, plank), j), plank)
        fx = g.math("MULTIPLY", g.frac(u), L)
        e = g.math("MINIMUM", g.math("MINIMUM", fy, g.math("SUBTRACT", plank, fy)),
                   g.math("MINIMUM", fx, g.math("SUBTRACT", L, fx)))
        gap = g.math("SUBTRACT", 1.0, g.smoothstep(0.0008, 0.0008 + plank * 0.04, e))
        tone = g.math("MULTIPLY_ADD", h, 0.35, 0.8)
        off = g.combine(g.math("MULTIPLY", h, 40.0), g.math("MULTIPLY", g.frac(g.math("MULTIPLY", h, 7.0)), 4.0), h)
        p = g.vmath("ADD", p, off)
        q = g.vmath("MULTIPLY_ADD", p, (scale,) * 3, (1.234e-4,) * 3)

    if k == "checker":
        qx, qy, qz = g.xyz(q)
        sm = g.math("ADD", g.math("ADD", g.math("FLOOR", qx), g.math("FLOOR", qy)), g.math("FLOOR", qz))
        s = g.math("FLOORED_MODULO", sm, 2.0)
    elif k == "stripes":
        qx, qy, qz = g.xyz(q)
        s = g.mod2(qz)
    elif k in ("noise", "alpine"):
        s = g.fbm(q, 5)
    elif k == "marble":
        qx, qy, qz = g.xyz(q)
        t = g.math("ADD", g.math("ADD", g.math("MULTIPLY", qx, 0.6), g.math("MULTIPLY", qz, 0.4)),
                   g.math("MULTIPLY", g.fbm(g.vmath("SCALE", q, scale=0.8), 6, "turbulence"), 6.0))
        v = g.math("POWER", g.math("SUBTRACT", 1.0, g.math("ABSOLUTE", g.math("SINE", t))), 6.0)
        s = g.math("MULTIPLY_ADD", v, 0.85, g.math("MULTIPLY", g.fbm(g.vmath("SCALE", q, scale=3.0), 3), 0.15))
    elif k == "wood":
        qx, qy, qz = g.xyz(q)
        a = g.math("ADD", qy, 3.7)
        b = g.math("MULTIPLY_ADD", qz, 1.6, 2.3)
        r = g.math("SQRT", g.math("ADD", g.math("MULTIPLY", a, a), g.math("MULTIPLY", b, b)))
        r = g.math("ADD", r, g.math("MULTIPLY", g.fbm(g.vmath("MULTIPLY", q, (0.15, 0.8, 0.8)), 4, "ring wobble"), 0.5))
        r = g.math("ADD", r, g.math("MULTIPLY", g.fbm(g.vmath("SCALE", q, scale=0.6), 2), 0.1))
        ring = g.frac(g.math("MULTIPLY", r, 3.0))
        late = g.math("SUBTRACT", 1.0, g.math("DIVIDE", g.math("ABSOLUTE", g.math("SUBTRACT", ring, 0.82)), 0.1), clamp=True)
        streak = g.fbm(g.vmath("MULTIPLY", q, (0.4, 12.0, 12.0)), 3, "grain streaks")
        s = g.math("MULTIPLY_ADD", g.math("MULTIPLY", late, late), 0.75, g.math("MULTIPLY", streak, 0.25))
    elif k == "brick":
        qx, qy, qz = g.xyz(q)
        row = g.math("FLOOR", qz)
        off = g.math("MULTIPLY", g.math("FLOORED_MODULO", row, 2.0), 0.5)
        bx = g.frac(g.math("MULTIPLY_ADD", qx, 0.5, off))
        by = g.frac(g.math("MULTIPLY_ADD", qy, 0.5, off))
        mx = g.math("LESS_THAN", bx, 0.06)
        my = g.math("LESS_THAN", by, 0.06)
        mz = g.math("LESS_THAN", g.math("SUBTRACT", qz, row), 0.12)
        mortar = g.math("MAXIMUM", g.math("MAXIMUM", mx, my), mz)
        mortar.node.label = "mortar"
        stone = g.math("MULTIPLY", g.fbm(g.vmath("SCALE", q, scale=3.0), 3), 0.15)
        s = g.math("MAXIMUM", mortar, stone)
    elif k == "voronoi":
        vn = g.node("ShaderNodeTexVoronoi")
        vn.voronoi_dimensions = "3D"
        vn.feature = "F1"
        vn.distance = "EUCLIDEAN"
        g.set(vn.inputs["Vector"], q)
        vn.inputs["Scale"].default_value = 1.0
        s = g.math("MINIMUM", vn.outputs["Distance"], 1.0)
    elif k == "wave":
        qx, qy, qz = g.xyz(q)
        t = g.math("ADD", g.math("MULTIPLY", qx, 2.0), g.math("MULTIPLY", g.fbm(g.vmath("SCALE", q, scale=0.5), 3), 2.0))
        s = g.math("MULTIPLY_ADD", g.math("SINE", t), 0.5, 0.5)
    elif k == "gradient":
        px, py, pz = g.xyz(p)
        s = g.math("MULTIPLY_ADD", g.math("DIVIDE", pz, max(half_h, 1e-9)), 0.5, 0.5, clamp=True)
    elif k == "ripple":
        # Bob tilts the normal along the view so reflections stretch; here: fine waves
        # stretched along y, a fixed direction.
        s = g.fbm(g.vmath("MULTIPLY", q, (1.0, 0.25, 1.0)), 4, "ripple")
        height = s
        s = None
        if bump <= 0:
            bump = 8.0
    elif k == "windows":
        pass
    if s is not None:
        s.node.label = s.node.label or "pattern"
        base = g.mix_rgb(s, c1, c2, "Bob colors (color, color2)")
        height = s if height is None else height
    else:
        base = g.mix_rgb(0.0, c1, c2, "Bob colors (color, color2)")
    if tone is not None:
        base = g.vmath("SCALE", base, scale=g.math("MULTIPLY", tone, g.math("SUBTRACT", 1.0, g.math("MULTIPLY", gap, 0.8))))
    rough = rough0
    if gap is not None:
        rough = g.math("MULTIPLY_ADD", gap, 0.9 - rough0, rough0)

    if k in ("marble", "wood") and s is not None:
        rough = g.math("MULTIPLY_ADD", g.math("SUBTRACT", s, 0.5), 0.1, rough, clamp=True)

    if k == "alpine":
        n_z = g.xyz(geo.outputs["Normal"])[2]
        ds = g.math("SUBTRACT", s, 0.5)
        snow_z = float(info.get("snow", 0.0) or 0.0)
        line = snow_z if snow_z != 0 else centre[2] + half_h * 0.35
        rock = g.smoothstep(0.8, 0.62, g.math("MULTIPLY_ADD", ds, 0.3, n_z))
        wz = g.xyz(geo.outputs["Position"])[2]
        sn1 = g.smoothstep(-0.03, 0.03, g.math("MULTIPLY_ADD", ds, 0.2, g.math("DIVIDE", g.math("SUBTRACT", wz, line), max(half_h, 1e-9))))
        sn2 = g.smoothstep(0.45, 0.65, g.math("MULTIPLY_ADD", ds, 0.2, n_z))
        snow = g.math("MULTIPLY", sn1, sn2)
        grain = g.fbm(g.vmath("SCALE", q, scale=5.0), 3)
        grass = g.vmath("SCALE", c1, scale=g.math("MULTIPLY_ADD", s, 0.6, 0.7))
        rockc = g.vmath("SCALE", c2, scale=g.math("MULTIPLY_ADD", grain, 0.8, 0.6))
        base = g.mix_rgb(snow, g.mix_rgb(rock, grass, rockc, "grass / rock"), (0.9, 0.92, 0.96), "snow")
        rough = g.math("MULTIPLY_ADD", snow, -0.45, 0.9)

    emis = _rgb(info.get("emissive"), (0, 0, 0))
    estr = float(info.get("emission", 1.0))
    lit = float(info.get("lit", 0.0) or 0.0)
    if k == "windows":
        # Floors of curtain glass over slabs on the walls; runs of offices lit together.
        n_x, n_y, n_z = g.xyz(geo.outputs["Normal"])
        wall = g.math("LESS_THAN", g.math("ABSOLUTE", n_z), 0.5)
        side = g.math("GREATER_THAN", g.math("ABSOLUTE", n_x), g.math("ABSOLUTE", n_y))
        px, py, pz = g.xyz(p)
        u = g.math("MULTIPLY", _mixf(g, side, px, py), scale)
        v = g.math("MULTIPLY", pz, scale)
        fu, fv = g.frac(u), g.frac(v)
        iv = g.math("FLOOR", v)
        face = _mixf(g, side, g.math("SIGN", n_y), g.math("MULTIPLY", g.math("SIGN", n_x), 3.0))
        runlen = g.node("ShaderNodeTexWhiteNoise", "run length")
        runlen.noise_dimensions = "2D"
        g.set(runlen.inputs["Vector"], g.combine(iv, face, 0.0))
        run = g.math("FLOOR", g.math("DIVIDE", u, g.math("FLOOR", g.math("MULTIPLY_ADD", runlen.outputs["Value"], 7.0, 2.0))))
        h_on = g.node("ShaderNodeTexWhiteNoise", "office lit?")
        h_on.noise_dimensions = "3D"
        g.set(h_on.inputs["Vector"], g.combine(run, iv, face))
        litv = lit if lit > 0 else 0.5
        on = g.math("LESS_THAN", h_on.outputs["Value"], litv)
        hb = g.node("ShaderNodeTexWhiteNoise", "office brightness")
        hb.noise_dimensions = "3D"
        g.set(hb.inputs["Vector"], g.combine(run, iv, g.math("ADD", face, 11.0)))
        bright = g.math("MULTIPLY_ADD", g.math("POWER", hb.outputs["Value"], 3.0), 0.85, 0.15)
        glass = g.math("MULTIPLY", g.math("MULTIPLY", g.math("GREATER_THAN", fu, 0.1), g.math("LESS_THAN", fu, 0.9)), g.math("GREATER_THAN", fv, 0.3))
        glass = g.math("MULTIPLY", glass, wall)
        e = g.math("MULTIPLY", g.math("MULTIPLY", on, glass), g.math("MULTIPLY", bright, g.math("MULTIPLY_ADD", fv, 0.35, 0.75)))
        tint_r = g.node("ShaderNodeTexWhiteNoise", "office tint")
        tint_r.noise_dimensions = "3D"
        g.set(tint_r.inputs["Vector"], g.combine(run, iv, g.math("ADD", face, 23.0)))
        tint_f = g.node("ShaderNodeTexWhiteNoise", "facade tint")
        tint_f.noise_dimensions = "1D"
        g.set(tint_f.inputs["W"], face)
        tf = g.math("MULTIPLY_ADD", tint_f.outputs["Value"], 0.7, g.math("MULTIPLY", tint_r.outputs["Value"], 0.3))
        tint = g.mix_rgb(tf, (1.0, 0.72, 0.45), (0.82, 0.92, 1.0), "office tint")
        emit_col = g.vmath("SCALE", g.vmath("MULTIPLY", tint, emis), scale=g.math("MULTIPLY", e, estr))
        base = g.mix_rgb(glass, c1, c2, "Bob colors (slab, glass)")
        metal = g.math("MULTIPLY_ADD", glass, 0.6 - metallic0, metallic0)
        rough = g.math("MULTIPLY_ADD", glass, 0.05 - rough0, rough0)

    # Use marks: smudges dull gloss and tone in patches (~4 cm).
    wear = float(info.get("wear", 0.0) or 0.0)
    if wear > 0:
        sm = g.fbm(g.vmath("MULTIPLY_ADD", p, (25.0,) * 3, (3.1, 7.7, 1.3)), 4, "wear smudges")
        base = g.vmath("SCALE", base, scale=g.math("SUBTRACT", 1.0, g.math("MULTIPLY", sm, 0.12 * wear)))
        rough = g.math("MULTIPLY_ADD", g.smoothstep(0.4, 0.8, sm), wear * 0.25, rough)
    dirt = float(info.get("dirt", 0.0) or 0.0)
    if dirt > 0:
        ao = g.node("ShaderNodeAmbientOcclusion", "dirt (crevices)")
        ao.inputs["Distance"].default_value = 0.15
        ao.samples = 8
        grime = g.math("MULTIPLY", g.math("SUBTRACT", 1.0, ao.outputs["AO"]), dirt)
        base = g.vmath("SCALE", base, scale=g.math("SUBTRACT", 1.0, g.math("MULTIPLY", grime, 0.7)))
        rough = g.math("MULTIPLY_ADD", grime, 0.4, rough)

    # Photo textures, boxed onto the mesh in world space, tscale metres a tile.
    tscale = max(float(info.get("tscale", 1.0) or 1.0), 1e-3)
    tex_vec = None
    bump_tex_h = None
    bump_tex_dist = 0.0

    def photo(key, colour):
        nonlocal tex_vec
        f = _find_file(info.get(key), hints)
        if not f:
            return None
        if tex_vec is None:
            tex_vec = g.vmath("SCALE", coords, scale=1.0 / tscale)
            tex_vec.node.label = "world / tscale"
        img = bpy.data.images.load(f, check_existing=True)
        if not colour:
            img.colorspace_settings.is_data = True
        n = g.node("ShaderNodeTexImage", key)
        n.image = img
        n.projection = "BOX"
        n.projection_blend = 0.25
        g.set(n.inputs["Vector"], tex_vec)
        return n

    if info.get("texture"):
        n = photo("texture", True)
        if n:
            base = g.vmath("MULTIPLY", n.outputs["Color"], c1)
    if info.get("rough_tex"):
        n = photo("rough_tex", False)
        if n:
            bw = g.node("ShaderNodeRGBToBW")
            g.set(bw.inputs[0], n.outputs["Color"])
            rough = bw.outputs[0]
    if info.get("bump_tex"):
        n = photo("bump_tex", False)
        if n:
            bw = g.node("ShaderNodeRGBToBW")
            g.set(bw.inputs[0], n.outputs["Color"])
            bump_tex_h = bw.outputs[0]
            w = n.image.size[0] or 1024
            bump_tex_dist = max(bump, 0.0) * tscale / w * 40.0

    # Normal: rounded edges, then Bob's bump.
    normal = None
    rnd = float(info.get("round", 0.0) or 0.0)
    if rnd > 0:
        bev = g.node("ShaderNodeBevel", "round=")
        bev.inputs["Radius"].default_value = rnd
        bev.samples = 8
        normal = bev.outputs["Normal"]
    if bump_tex_h is not None:
        bn = g.node("ShaderNodeBump", "bump_tex")
        bn.inputs["Strength"].default_value = 1.0
        bn.inputs["Distance"].default_value = bump_tex_dist
        g.set(bn.inputs["Height"], bump_tex_h)
        if normal is not None:
            g.set(bn.inputs["Normal"], normal)
        normal = bn.outputs["Normal"]
    elif bump > 0 and height is not None:
        bn = g.node("ShaderNodeBump", "bump=")
        bn.inputs["Strength"].default_value = 1.0
        bn.inputs["Distance"].default_value = 0.02 * bump
        g.set(bn.inputs["Height"], height)
        if normal is not None:
            g.set(bn.inputs["Normal"], normal)
        normal = bn.outputs["Normal"]
    if wear > 0:
        # Fine grain that dulls reflections, as a light bump.
        gn = g.node("ShaderNodeTexNoise", "wear grain")
        g.set(gn.inputs["Vector"], p)
        gn.inputs["Scale"].default_value = 700.0
        gn.inputs["Detail"].default_value = 0.0
        bn = g.node("ShaderNodeBump", "wear grain bump")
        bn.inputs["Strength"].default_value = min(1.0, 0.25 * wear)
        bn.inputs["Distance"].default_value = 0.0002
        g.set(bn.inputs["Height"], gn.outputs["Fac"])
        if normal is not None:
            g.set(bn.inputs["Normal"], normal)
        normal = bn.outputs["Normal"]

    # The BSDF.
    I = bsdf.inputs
    g.set(I["Base Color"], base)
    g.set(I["Roughness"], rough)
    g.set(I["Metallic"], metal if metal is not None else metallic0)
    if normal is not None:
        g.set(I["Normal"], normal)
    edge = info.get("edge")
    if edge and metallic0 > 0:
        # Principled v2 tints a metal's grazing reflection with Specular Tint (F82).
        g.set(I["Specular Tint"], _rgb(edge))
    aniso = float(info.get("aniso", 0.0) or 0.0)
    if aniso > 0:
        I["Anisotropic"].default_value = aniso
        tg = g.node("ShaderNodeTangent", "brush direction")
        tg.direction_type = "RADIAL"
        tg.axis = "Z"
        g.set(I["Tangent"], tg.outputs[0])
    I["IOR"].default_value = float(info.get("ior", 1.5))
    tr = float(info.get("transmission", 0.0))
    if tr > 0:
        I["Transmission Weight"].default_value = tr
        depth = float(info.get("depth", 0.0) or 0.0)
        if depth > 0 and not info.get("texture"):
            # Bob's depth=: light keeps `color` after `depth` metres inside (Beer's law), which
            # a Volume Absorption node does exactly: absorption = (1 - color) * density.
            sig = [-math.log(max(min(c, 1.0), 1e-4)) / depth for c in c1]
            smax = max(max(sig), 1e-6)
            va = g.node("ShaderNodeVolumeAbsorption", "depth= absorption")
            va.inputs["Color"].default_value = (*(1.0 - x / smax for x in sig), 1.0)
            va.inputs["Density"].default_value = smax
            nt.links.new(va.outputs[0], out.inputs["Volume"])
            g.set(I["Base Color"], (1.0, 1.0, 1.0))
        elif k == "" and not info.get("texture"):
            # Bob tints light once, on the way in; Blender tints on the way in and out.
            g.set(I["Base Color"], tuple(math.sqrt(max(c, 0.0)) for c in c1))
    cc = float(info.get("clearcoat", 0.0))
    if cc > 0:
        I["Coat Weight"].default_value = cc
        I["Coat Roughness"].default_value = 0.05
        if normal is not None:
            g.set(I["Coat Normal"], normal if rnd <= 0 else bev.outputs["Normal"])
    sh = float(info.get("sheen", 0.0))
    if sh > 0:
        I["Sheen Weight"].default_value = sh
        I["Sheen Roughness"].default_value = 0.5
        g.set(I["Sheen Tint"], c1)
    if emit_col is not None:
        g.set(I["Emission Color"], emit_col)
        I["Emission Strength"].default_value = 1.0
    elif max(emis) > 0:
        if lit > 0 and s is not None:
            g.set(I["Emission Color"], g.vmath("SCALE", emis, scale=s))
        else:
            g.set(I["Emission Color"], emis)
        I["Emission Strength"].default_value = estr
    alpha = float(info.get("alpha", 1.0))
    if alpha < 1.0:
        I["Alpha"].default_value = alpha
        mat.blend_method = "BLEND"
    mat.diffuse_color = (*(c1 if not k else tuple((a + b) / 2 for a, b in zip(c1, c2))), 1.0)
    mat["bob_rebuilt"] = True
    return mat


def _mixf(g, fac, a, b):
    n = g.node("ShaderNodeMix")
    n.data_type = "FLOAT"
    g.set(n.inputs["Factor"], fac)
    g.set(n.inputs[2], a)
    g.set(n.inputs[3], b)
    return n.outputs[0]


# ---------------------------------------------------------------------------
# World and ground from .pipe hints.


def setup_world(scene, w, hints):
    world = scene.world or bpy.data.worlds.new("Bob world")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    g = Graph(nt)
    out = g.node("ShaderNodeOutputWorld")
    bg = g.node("ShaderNodeBackground", "Bob sky")
    nt.links.new(bg.outputs[0], out.inputs[0])
    w = w or {}
    strength = float(w.get("strength", 1.0))
    hdri = _find_file(w.get("hdri"), hints) if w.get("hdri") else None
    if hdri:
        tc = g.node("ShaderNodeTexCoord")
        mp = g.node("ShaderNodeMapping")
        # Bob turns the image the other way round from Blender's Mapping node.
        mp.inputs["Rotation"].default_value = (0, 0, -math.radians(float(w.get("rotation", 0.0))))
        g.set(mp.inputs["Vector"], tc.outputs["Generated"])
        env = g.node("ShaderNodeTexEnvironment", "HDRI")
        env.image = bpy.data.images.load(hdri, check_existing=True)
        g.set(env.inputs["Vector"], mp.outputs[0])
        g.set(bg.inputs["Color"], env.outputs["Color"])
        bg.inputs["Strength"].default_value = strength
        return "hdri"
    if float(w.get("physical", 0.0) or 0.0) > 0:
        sky = g.node("ShaderNodeTexSky", "physical sky")
        sky.sky_type = "NISHITA"
        sd = Vector(_rgb(w.get("sun"), (0.4, -0.5, 0.75))).normalized()
        sky.sun_elevation = math.asin(max(-1.0, min(1.0, sd.z)))
        sky.sun_rotation = math.atan2(sd.y, sd.x) - math.pi / 2
        sky.sun_disc = False
        sky.air_density = 1.0
        sky.dust_density = float(w.get("physical", 2.0)) / 2.0
        g.set(bg.inputs["Color"], sky.outputs["Color"])
        # Nishita is in real units (sun ~ 1e5 lux); Bob's sky sits near 1.
        bg.inputs["Strength"].default_value = strength * 0.3
        return "physical"
    top = _rgb(w.get("top", w.get("color")), (0.35, 0.5, 0.85))
    hor = _rgb(w.get("horizon", w.get("color")), (0.85, 0.88, 0.95))
    bot = _rgb(w.get("bottom", w.get("color")), (0.25, 0.23, 0.22))
    tc = g.node("ShaderNodeTexCoord")
    z = g.xyz(g.vmath("NORMALIZE", tc.outputs["Generated"]))[2]
    up = g.math("POWER", g.math("MAXIMUM", z, 0.0), 0.6)
    dn = g.math("POWER", g.math("MAXIMUM", g.math("MULTIPLY", z, -1.0), 0.0), 0.4)
    c_up = g.mix_rgb(up, hor, top, "horizon -> top")
    c = g.mix_rgb(dn, c_up, bot, "-> bottom")
    glow = _rgb(w.get("glow"), (0, 0, 0))
    if max(glow) > 0:
        gh = float(w.get("glow_height", 0.12))
        f = g.math("EXPONENT", g.math("MULTIPLY", g.math("ABSOLUTE", z), -1.0 / max(gh, 1e-3)))
        c = g.vmath("ADD", g.vmath("SCALE", c, scale=strength), g.vmath("SCALE", glow, scale=f))
        strength = 1.0
    g.set(bg.inputs["Color"], c)
    bg.inputs["Strength"].default_value = strength
    return "gradient"


def add_ground(context, z, gkw, hints, coll):
    info = {"shader": "", "color": (0.6, 0.6, 0.62), "color2": (0.6, 0.6, 0.62), "scale": 1.0, "roughness": 0.6, "metallic": 0.0}
    gkw = dict(gkw or {})
    pre = gkw.pop("_preset", None)
    if pre:
        info.update(PRESETS.get(_preset_key(pre), {}))
        info.update(preset_extras(pre))
    shader = gkw.get("shader")
    if shader in ("alpine", "windows"):
        info.update(PRESETS.get(shader, {}))
    if "color" in gkw and info["shader"] in ("wood", "noise", "marble") and "color2" not in gkw:
        o = info["color"]
        c = _rgb(gkw["color"])
        info["color2"] = tuple(info["color2"][i] * c[i] / max(o[i], 1e-3) for i in range(3))
    info.update({kk: vv for kk, vv in gkw.items() if not kk.startswith("_")})
    if "emission" in gkw and max(_rgb(info.get("emissive"), (0, 0, 0))) == 0:
        info["emissive"] = info["color"]
    me = bpy.data.meshes.new("bob_ground")
    s = 500.0
    me.from_pydata([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new("ground", me)
    coll.objects.link(ob)
    m = bpy.data.materials.new("ground")
    me.materials.append(m)
    build_material(m, info, (0.0, 0.0, 0.0), 1.0, hints)
    return ob


def _preset_key(n):
    n = n.lower()
    for key in ("brushed_steel", "steel", "chrome", "aluminum", "gold", "brass", "copper", "glass", "water",
                "plastic", "rubber", "ceramic", "walnut", "wood", "marble", "concrete", "stone", "fabric",
                "alpine", "windows", "neon"):
        if key.replace("_", "") in n.replace("_", ""):
            return key
    return n


# Bob's presets as values (src/lang.rt `preset`), for the ground, which the GLB leaves out.
PRESETS = {
    "steel": {"metallic": 1.0, "roughness": 0.2, "color": (0.75, 0.76, 0.78)},
    "brushed_steel": {"metallic": 1.0, "roughness": 0.35, "color": (0.75, 0.76, 0.78), "aniso": 0.8},
    "chrome": {"metallic": 1.0, "roughness": 0.05, "color": (0.75, 0.76, 0.78)},
    "aluminum": {"metallic": 1.0, "roughness": 0.2, "color": (0.91, 0.92, 0.92)},
    "gold": {"metallic": 1.0, "roughness": 0.2, "color": (1.0, 0.78, 0.34)},
    "brass": {"metallic": 1.0, "roughness": 0.2, "color": (0.89, 0.72, 0.42)},
    "copper": {"metallic": 1.0, "roughness": 0.25, "color": (0.95, 0.64, 0.54)},
    "glass": {"transmission": 1.0, "roughness": 0.0, "ior": 1.5, "color": (0.98, 0.99, 1.0)},
    "water": {"transmission": 1.0, "roughness": 0.0, "ior": 1.33, "color": (0.45, 0.8, 0.85)},
    "plastic": {"roughness": 0.35, "clearcoat": 0.3},
    "rubber": {"roughness": 0.9, "color": (0.05, 0.05, 0.05)},
    "ceramic": {"roughness": 0.15, "clearcoat": 0.8, "color": (0.92, 0.91, 0.88)},
    "wood": {"shader": "wood", "roughness": 0.55, "color": (0.62, 0.43, 0.25), "color2": (0.372, 0.258, 0.15), "scale": 6.0},
    "walnut": {"shader": "wood", "roughness": 0.55, "color": (0.33, 0.2, 0.12), "color2": (0.198, 0.12, 0.072), "scale": 6.0},
    "marble": {"shader": "marble", "roughness": 0.12, "clearcoat": 0.6, "color": (0.93, 0.92, 0.9), "color2": (0.35, 0.36, 0.4)},
    "concrete": {"shader": "noise", "roughness": 0.85, "color": (0.55, 0.54, 0.52), "color2": (0.42, 0.41, 0.4), "bump": 0.3},
    "stone": {"shader": "noise", "roughness": 0.85, "color": (0.55, 0.54, 0.52), "color2": (0.42, 0.41, 0.4), "bump": 0.3},
    "fabric": {"roughness": 0.95, "sheen": 1.0},
    "alpine": {"shader": "alpine", "roughness": 0.9, "color": (0.14, 0.19, 0.07), "color2": (0.34, 0.31, 0.28), "scale": 0.5, "bump": 0.4},
    "windows": {"shader": "windows", "roughness": 0.8, "color": (0.42, 0.41, 0.4), "color2": (0.1, 0.13, 0.17),
                "emissive": (1.0, 0.85, 0.62), "emission": 2.5, "scale": 0.3},
}


def studio_rig(lo, hi):
    """Bob's default three area lights (src/render.rt `studio_rig`), used when a scene has
    no lights and no world() call."""
    c = (lo + hi) * 0.5
    r = max((hi - lo).length * 0.5, 0.1)
    s = r * r
    rig = [((-2.2, -2.6, 2.8), 100.0 * s, r * 1.6, (1.0, 0.96, 0.9)),
           ((3.0, -1.6, 1.2), 25.0 * s, r * 2.0, (0.85, 0.9, 1.0)),
           ((0.6, 3.0, 2.4), 60.0 * s, r * 1.2, (1.0, 1.0, 1.0))]
    return [(c + Vector(o) * r, c, p, sz, col) for o, p, sz, col in rig]


# ---------------------------------------------------------------------------
# Lights.

# Bob writes KHR_lights_punctual intensities as P/(4 pi) W/sr for point and spot lights,
# P/(2 pi) for area lights (exported as 90 degree spots) and W/m2 for the sun. Blender's
# watts follow the same convention as Bob's (a spot has the intensity of a point light of
# the same power), so energy = P. Area lights come back as square area lights; their size
# is not in the GLB, so it is read from the .pipe when known (1 m otherwise).
AREA_POWER_SCALE = 1.0


def fix_lights(objs, gl, hints):
    lights = (gl.get("extensions", {}).get("KHR_lights_punctual", {}) or {}).get("lights", [])
    by_name = {l.get("name"): l for l in lights}
    hint_lights = [h for h in (hints or {}).get("lights", [])]
    hint_area = [h for h in hint_lights if h.get("_kind") == "area"]
    ai = 0
    for ob in sorted([o for o in objs if o.type == "LIGHT"], key=lambda o: o.name):
        L = ob.data
        src = by_name.get(L.name.split(".")[0]) or by_name.get(L.name)
        if not src:
            continue
        kind = src["name"].rsplit("_", 1)[0]
        col = tuple(src.get("color", (1, 1, 1)))
        inten = float(src.get("intensity", 1.0))
        if kind == "area":
            size = 1.0
            if ai < len(hint_area):
                size = float(hint_area[ai].get("size", 1.0))
            ai += 1
            nl = bpy.data.lights.new(src["name"], "AREA")
            nl.shape = "SQUARE"
            nl.size = size
            nl.energy = inten * 2.0 * math.pi * AREA_POWER_SCALE
            nl.color = col
            ob.data = nl
        elif L.type == "SUN":
            L.energy = inten
            L.color = col
            L.angle = math.radians(0.5 if kind == "sun" else 2.0)
        else:
            L.energy = inten * 4.0 * math.pi
            L.color = col
            if L.type == "SPOT" and "spot" in src:
                outer = float(src["spot"].get("outerConeAngle", math.pi / 4))
                inner = float(src["spot"].get("innerConeAngle", 0.0))
                L.spot_size = 2.0 * outer
                L.spot_blend = 1.0 - inner / outer if outer > 0 else 0.0
        if hasattr(L, "shadow_soft_size") and ob.data.type in ("POINT", "SPOT"):
            ob.data.shadow_soft_size = 0.0
    # Sun angle and point radius from the .pipe, matched in order.
    suns = [o for o in objs if o.type == "LIGHT" and o.name in bpy.data.objects and o.data.type == "SUN"]
    hs = [h for h in hint_lights if h.get("_kind") == "sun"]
    w = (hints or {}).get("world") or {}
    for o, h in zip(suns, hs):
        if "angle" in h:
            o.data.angle = math.radians(float(h["angle"]))
    if suns and len(suns) > len(hs) and "sun_size" in w:
        suns[-1].data.angle = math.radians(float(w["sun_size"]))
    pts = [o for o in objs if o.type == "LIGHT" and o.name in bpy.data.objects and o.data.type in ("POINT", "SPOT")]
    hp = [h for h in hint_lights if h.get("_kind") in ("point", "spot")]
    for o, h in zip(pts, hp):
        if "radius" in h:
            o.data.shadow_soft_size = float(h["radius"])


# ---------------------------------------------------------------------------
# The import.


def run_bob(binary, pipe, out_glb):
    cmd = [binary, "eval", "--scene", "--out", out_glb, pipe]
    try:
        r = subprocess.run(cmd, cwd=os.path.dirname(os.path.abspath(pipe)) or None,
                           capture_output=True, text=True, timeout=120, check=False)
    except (subprocess.TimeoutExpired, OSError) as exc:
        raise RuntimeError(f"Bob could not finish the import: {exc}") from exc
    if r.returncode != 0 or not os.path.isfile(out_glb):
        raise RuntimeError("bob eval failed:\n" + (r.stderr or r.stdout)[-2000:])
    return out_glb


def place_origins(objs, pivot):
    """Move a static mesh's local origin while keeping its vertices in world space."""
    if pivot == "origin":
        return {}
    if pivot not in ("center", "base"):
        raise ValueError("Expected pivot origin, center or base")
    parents = {ob.parent for ob in objs}
    users = {}
    for ob in objs:
        if ob.type == "MESH":
            users.setdefault(ob.data, []).append(ob)
    offsets = {}
    for mesh, instances in users.items():
        # An animated transform or a child depends on the original frame.
        # Never modify a mesh used by an object outside this import.
        if (mesh.users != len(instances) or mesh.shape_keys or mesh.animation_data or not mesh.vertices or
                any(ob in parents or ob.animation_data or ob.modifiers or ob.constraints for ob in instances)):
            continue
        corners = instances[0].bound_box
        lo = Vector(map(min, *corners))
        hi = Vector(map(max, *corners))
        offset = (lo + hi) * 0.5
        if pivot == "base":
            offset.z = lo.z
        if offset.length_squared == 0:
            continue
        mesh.transform(Matrix.Translation(-offset))
        for ob in instances:
            ob.location += ob.matrix_basis.to_3x3() @ offset
        offsets[mesh] = offset
    if offsets:
        bpy.context.view_layer.update()
    return offsets


def load_objects(glb):
    gl = read_glb_json(glb)
    before = set(bpy.data.objects)
    try:
        status = bpy.ops.import_scene.gltf(filepath=glb, export_import_convert_lighting_mode="RAW")
    except TypeError:
        status = bpy.ops.import_scene.gltf(filepath=glb)
    if "FINISHED" not in status:
        raise RuntimeError("Blender could not import the scene")
    return gl, [o for o in bpy.data.objects if o not in before]


def import_bob(context, filepath, rebuild_materials=True, use_camera=True, import_lights=True,
               bob_world=True, bob_ground=True, bob_binary="", pipe_hints=True, report=print, pivot="origin"):
    filepath = os.path.abspath(filepath)
    hints = None
    if filepath.lower().endswith(".pipe"):
        binary = bob_binary or shutil.which("bob") or ""
        if not binary or not os.path.isfile(binary):
            raise RuntimeError("Set the Bob binary in the add-on preferences to import .pipe files")
        hints = read_pipe(filepath)
        with tempfile.TemporaryDirectory(prefix="bob_") as folder:
            glb = run_bob(os.path.abspath(binary), filepath, os.path.join(folder, "scene.glb"))
            gl, objs = load_objects(glb)
    else:
        glb = filepath
        side = os.path.splitext(filepath)[0] + ".pipe"
        if pipe_hints and os.path.isfile(side):
            hints = read_pipe(side)
        gl, objs = load_objects(glb)
    scene = context.scene
    # Removing a Blender object invalidates its Python handle immediately.
    # Keep only live objects for the origin, light and camera passes.
    skip = set()
    if not import_lights:
        skip.add("LIGHT")
    if not use_camera:
        skip.add("CAMERA")
    if skip:
        omitted = [ob for ob in objs if ob.type in skip]
        objs = [ob for ob in objs if ob.type not in skip]
        for ob in omitted:
            bpy.data.objects.remove(ob, do_unlink=True)
    offsets = place_origins(objs, pivot)
    coll = objs[0].users_collection[0] if objs else scene.collection

    # Material extras by glTF mesh name.
    mats = gl.get("materials", [])
    mesh_mat = {}
    for m in gl.get("meshes", []):
        prims = m.get("primitives", [])
        if prims and "material" in prims[0]:
            mesh_mat[m.get("name")] = prims[0]["material"]
    node_mesh = {n.get("name"): n["mesh"] for n in gl.get("nodes", []) if "mesh" in n}
    lo = Vector((1e30,) * 3)
    hi = Vector((-1e30,) * 3)
    n_rebuilt = 0
    for ob in objs:
        if ob.type != "MESH":
            continue
        for c in ob.bound_box:
            wc = ob.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, wc))
            hi = Vector(map(max, hi, wc))
        if not rebuild_materials or not ob.data.materials:
            continue
        mi = None
        base = ob.name.split(".")[0]
        if base in node_mesh:
            mi = gl["meshes"][node_mesh[base]]["primitives"][0].get("material")
        elif ob.data.name.split(".")[0] in mesh_mat:
            mi = mesh_mat[ob.data.name.split(".")[0]]
        if mi is None or mi >= len(mats):
            continue
        gm = mats[mi]
        info = material_info(gm)
        hk = hints["mats"].get(base, {}) if hints else {}
        for kk, vv in hk.items():
            if kk in ("bump", "wear", "dirt", "plank", "aniso", "edge", "lit", "snow", "round", "depth",
                      "texture", "rough_tex", "bump_tex", "tscale"):
                info[kk] = vv
        if hints and "round" not in info and "round" in hints["render"]:
            info["round"] = hints["render"]["round"]
        if not info.get("shader") and info["transmission"] <= 0 and not any(kk in info for kk in ("bump", "wear", "dirt", "aniso", "edge", "texture", "round", "depth")):
            continue
        bmin = Vector(map(min, *[Vector(c) for c in ob.bound_box]))
        bmax = Vector(map(max, *[Vector(c) for c in ob.bound_box]))
        centre = (bmin + bmax) * 0.5
        mat = ob.data.materials[0].copy() if ob.data.materials[0].users > 1 else ob.data.materials[0]
        ob.data.materials[0] = mat
        build_material(mat, info, centre, (bmax.z - bmin.z) * 0.5, hints, offsets.get(ob.data))
        n_rebuilt += 1

    if import_lights:
        fix_lights(objs, gl, hints)
    cams = [o for o in objs if o.type == "CAMERA"]
    if cams:
        scene.camera = cams[0]
        cams[0].data.lens_unit = "FOV"
        cams[0].data.sensor_fit = "VERTICAL"
        yfov = (gl.get("cameras") or [{}])[0].get("perspective", {}).get("yfov")
        if yfov:
            cams[0].data.angle_y = yfov
        cam_h = (hints or {}).get("camera", {})
        ap = cam_h.get("aperture", 0)
        if isinstance(ap, (int, float)) and ap > 0:
            # Bob's aperture is the lens diameter in metres.
            cd = cams[0].data
            cd.dof.use_dof = True
            cd.dof.aperture_fstop = cd.lens / 1000.0 / ap
            fo = cam_h.get("focus", 0)
            if not (isinstance(fo, (int, float)) and fo > 0) and isinstance(cam_h.get("look"), tuple):
                fo = (Vector(cam_h["look"]) - cams[0].location).length
            if isinstance(fo, (int, float)) and fo > 0:
                cd.dof.focus_distance = fo
        ar = (gl.get("cameras") or [{}])[0].get("perspective", {}).get("aspectRatio")
        size = (hints or {}).get("render", {}).get("size")
        if isinstance(size, tuple) and len(size) == 2 and all(isinstance(v, (int, float)) for v in size):
            scene.render.resolution_x, scene.render.resolution_y = int(size[0]), int(size[1])
        elif ar:
            scene.render.resolution_y = 1080
            scene.render.resolution_x = round(1080 * ar)

    if hints is not None:
        if bob_world:
            setup_world(scene, hints.get("world"), hints)
            if hints.get("world") is None and not hints.get("lights") and import_lights and lo.x < 1e29:
                # No world() and no lights: Bob lights the part with its studio rig and a dimmer sky.
                scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value *= 0.3
                for i, (pos, tgt, pw, sz, col) in enumerate(studio_rig(lo, hi)):
                    ld = bpy.data.lights.new("bob_studio_%d" % i, "AREA")
                    ld.size, ld.energy, ld.color = sz, pw * AREA_POWER_SCALE, col
                    lob = bpy.data.objects.new("bob_studio_%d" % i, ld)
                    lob.location = pos
                    lob.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
                    coll.objects.link(lob)
        r = hints.get("render", {})
        if bob_ground and r.get("ground", True) not in (False, 0) and lo.x < 1e29:
            # A hair below the lowest part, so faces resting on it do not fight with it.
            add_ground(context, lo.z - max(1e-4, 1e-5 * (hi - lo).length), hints.get("ground"), hints, coll)
        if hasattr(scene, "cycles"):
            # Bob clamps indirect light at 10 by default and bounces 6 times.
            cl = r.get("clamp", 10.0)
            bn = r.get("bounces", 6)
            if isinstance(cl, (int, float)):
                scene.cycles.sample_clamp_indirect = float(cl)
            if isinstance(bn, (int, float)):
                scene.cycles.max_bounces = int(bn)
                scene.cycles.diffuse_bounces = scene.cycles.glossy_bounces = int(bn)
        tm = r.get("tonemap", "aces")
        try:
            scene.view_settings.view_transform = "AgX" if tm == "agx" else "Standard" if tm in ("none", "linear", "standard") else "Filmic"
        except TypeError:
            pass
        scene.view_settings.exposure = float(r.get("exposure", 0.0))
    report({"INFO"}, "Bob: %d objects, %d materials rebuilt%s" % (len(objs), n_rebuilt, " (with .pipe hints)" if hints else ""))
    return objs


def material_info(gm):
    pbr = gm.get("pbrMetallicRoughness", {})
    ext = gm.get("extensions", {})
    ex = gm.get("extras", {}) or {}
    bc = pbr.get("baseColorFactor", [0.8, 0.8, 0.8, 1.0])
    info = {
        "name": gm.get("name", ""),
        "shader": ex.get("bob_shader", ""),
        "color": tuple(ex.get("bob_color", bc[:3])),
        "color2": tuple(ex.get("bob_color2", bc[:3])),
        "scale": float(ex.get("bob_scale", 1.0)),
        "metallic": float(pbr.get("metallicFactor", 1.0)),
        "roughness": float(pbr.get("roughnessFactor", 1.0)),
        "alpha": float(bc[3]) if len(bc) > 3 else 1.0,
        "emissive": tuple(gm.get("emissiveFactor", (0, 0, 0))),
        "emission": float(ext.get("KHR_materials_emissive_strength", {}).get("emissiveStrength", 1.0)),
        "transmission": float(ext.get("KHR_materials_transmission", {}).get("transmissionFactor", 0.0)),
        "ior": float(ext.get("KHR_materials_ior", {}).get("ior", 1.5)),
        "clearcoat": float(ext.get("KHR_materials_clearcoat", {}).get("clearcoatFactor", 0.0)),
        "sheen": 0.0,
    }
    sc = ext.get("KHR_materials_sheen", {}).get("sheenColorFactor")
    if sc:
        c = info["color"]
        info["sheen"] = max(sc[i] / c[i] for i in range(3) if c[i] > 1e-4) if max(c) > 1e-4 else 1.0
    for kk, vv in ex.items():
        if kk.startswith("bob_") and kk[4:] not in info:
            info[kk[4:]] = vv
    info.update({kk: vv for kk, vv in preset_extras(info["name"]).items() if kk not in info})
    if info["shader"] == "windows" and max(info["emissive"]) == 0:
        info["emissive"], info["emission"] = (1.0, 0.85, 0.62), 2.5
    return info


# ---------------------------------------------------------------------------
# Blender UI.


class BobImportPreferences(bpy.types.AddonPreferences):
    bl_idname = __name__

    bob_binary: StringProperty(
        name="Bob binary",
        description="Path to the bob executable, used to import .pipe scripts directly",
        subtype="FILE_PATH",
        default="",
    )

    def draw(self, context):
        self.layout.prop(self, "bob_binary")


def _prefs(context):
    a = context.preferences.addons.get(__name__)
    return a.preferences if a else None


class IMPORT_SCENE_OT_bob(bpy.types.Operator, ImportHelper):
    """Import a Bob scene (GLB from `bob eval --scene --out`, or a .pipe script)"""

    bl_idname = "import_scene.bob"
    bl_label = "Import Bob scene"
    bl_options = {"REGISTER", "UNDO", "PRESET"}

    filename_ext = ".glb"
    filter_glob: StringProperty(default="*.glb;*.gltf;*.pipe", options={"HIDDEN"})

    pivot: EnumProperty(name="Part origins", default="origin", items=[
        ("origin", "As exported", "Keep the original mesh origins"),
        ("center", "Center", "Use each static mesh's bounding box center"),
        ("base", "Base", "Use the center of the bottom of each static mesh"),
    ])
    rebuild_materials: BoolProperty(name="Rebuild Bob materials", default=True,
                                    description="Rebuild Bob's procedural shaders as node trees")
    use_camera: BoolProperty(name="Use Bob camera", default=True,
                             description="Make Bob's camera the active scene camera")
    import_lights: BoolProperty(name="Import lights", default=True)
    bob_world: BoolProperty(name="Bob world (from .pipe)", default=True,
                            description="Set up Bob's sky or HDRI when the .pipe source is known")
    bob_ground: BoolProperty(name="Bob ground (from .pipe)", default=True,
                             description="Add Bob's ground plane when the .pipe source is known")
    pipe_hints: BoolProperty(name="Read a .pipe next to the .glb", default=True,
                             description="Use scene.pipe beside scene.glb for what the GLB leaves out")
    bob_binary: StringProperty(name="Bob binary", subtype="FILE_PATH", default="",
                               description="Overrides the add-on preference for .pipe files")

    def execute(self, context):
        p = _prefs(context)
        binary = self.bob_binary or (p.bob_binary if p else "")
        try:
            import_bob(context, self.filepath, self.rebuild_materials, self.use_camera, self.import_lights,
                       self.bob_world, self.bob_ground, bpy.path.abspath(binary) if binary else "",
                       self.pipe_hints, self.report, self.pivot)
        except RuntimeError as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        return {"FINISHED"}


def menu_func_import(self, context):
    self.layout.operator(IMPORT_SCENE_OT_bob.bl_idname, text="Bob scene (.glb/.pipe)")


classes = (BobImportPreferences, IMPORT_SCENE_OT_bob)


def register():
    for c in classes:
        bpy.utils.register_class(c)
    bpy.types.TOPBAR_MT_file_import.append(menu_func_import)


def unregister():
    bpy.types.TOPBAR_MT_file_import.remove(menu_func_import)
    for c in reversed(classes):
        bpy.utils.unregister_class(c)


def save_scene(output):
    if "FINISHED" not in bpy.ops.file.pack_all():
        raise RuntimeError("Blender could not pack the scene resources")
    # Publish the completed file in one step. A link fails if another process
    # created the destination during conversion, even after our initial check.
    with tempfile.TemporaryDirectory(dir=os.path.dirname(output)) as folder:
        temporary = os.path.join(folder, "scene.blend")
        status = bpy.ops.wm.save_as_mainfile(filepath=temporary, copy=True, relative_remap=False)
        if "FINISHED" not in status:
            raise RuntimeError("Blender could not save the scene")
        try:
            os.link(temporary, output)
        except FileExistsError as exc:
            raise RuntimeError("Output already exists. Choose a new .blend file for --save") from exc
        except OSError as exc:
            raise RuntimeError(f"Choose a new .blend path on a filesystem supporting hard links: {exc}") from exc


def main(argv):
    import argparse

    parser = argparse.ArgumentParser(description="Import a Bob scene into Blender")
    parser.add_argument("scene", help="Bob .pipe script or glTF scene")
    parser.add_argument("--bob", default="", help="Path to Bob for .pipe scripts")
    parser.add_argument("--pivot", choices=("origin", "center", "base"), default="origin")
    parser.add_argument("--save", help="Save a new, packed .blend file in background mode")
    for name in ("materials", "camera", "lights", "world", "ground"):
        parser.add_argument("--no-" + name, action="store_true")
    args = parser.parse_args(argv)
    if args.save is not None:
        if not bpy.app.background or bpy.data.filepath:
            raise RuntimeError("--save requires a fresh background Blender process")
        output = os.path.abspath(args.save)
        if not output.lower().endswith(".blend") or os.path.lexists(output):
            raise RuntimeError("Choose a new .blend file for --save")
        if not os.path.isdir(os.path.dirname(output)):
            raise RuntimeError("Create the destination directory before running --save")
        if "FINISHED" not in bpy.ops.wm.read_factory_settings(use_empty=True):
            raise RuntimeError("Blender could not start an empty scene")
    import_bob(bpy.context, args.scene, not args.no_materials, not args.no_camera, not args.no_lights,
               not args.no_world, not args.no_ground, args.bob, report=lambda lvl, msg: print(msg),
               pivot=args.pivot)
    if args.save is not None:
        save_scene(output)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if argv:
        main(argv)
    else:
        try:
            register()
        except ValueError:
            pass
