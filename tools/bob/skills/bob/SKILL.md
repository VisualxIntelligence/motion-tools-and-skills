---
name: bob
description: Model 3D parts and scenes with Bob, a headless modeler and path tracer. Use to make solid parts for printing, GLB models for three.js or Blender, or rendered product shots, from a short script.
---

# Modeling with Bob

Run `bob spec` first. It is short and complete: the grammar, every shape and operation with its
arguments, materials, lights, the pitfalls and an example scene that runs as is. Read
`bob spec materials`, `scene`, `anim`, `sculta` or `cli` only when you need that part. Through MCP
the same steps are the tools `spec`, `eval`, `render` (it shows you the PNG) and `inspect`.

## The loop

1. Write the script (`.pipe`). Metres, Z up, degrees. Shapes are centred on the origin: use `z0=`.
2. `bob eval --json s.pipe` (milliseconds). Each part reports `watertight`, `components`, `genus`
   (holes through it: a mug with a handle has 1), `volume`, `bbox_min` and `bbox_max`, and a
   `warnings` list names likely mistakes: a cut that misses, an add that leaves pieces apart,
   parts that almost touch, an empty part, a material name that is no preset.
3. Fix until every part is watertight, in as many pieces as you meant, with no warnings. Check
   sizes, layout and contact from the boxes (a cup stands on a table when its `bbox_min` z equals
   the table's `bbox_max` z): no render needed for that.
4. Look once: `bob eval --preview --render s.png s.pipe` (400 px, 8 samples, under a second).
5. Final: `bob eval --render s.png --out s.glb s.pipe`. `--out` writes the last part; add
   `--scene` to write every part, with the lights and camera.

An error gives the line and column and what is wrong: fix exactly that and rerun.

## Two more examples

```
vase = revolve(spline([(0,0), (0.05,0), (0.09,0.06), (0.06,0.18), (0.035,0.24), (0.045,0.28)], 8), segs=64)
  | shell(0.003) | smooth() | mat("ceramic", color=(0.2,0.35,0.6))
render(size=(800,800), spp=64)
```

```
house = box(6, 4, 3, z0=0) | add(extrude2d([(-3.2,0), (3.2,0), (0,2)], 0, 4.4) | rot(90,0,0) | move(0,2.2,3))
  | cut(box(1, 1, 2, at=(0,-2,1)))
  | mat(color=(0.85,0.8,0.7), roughness=0.9)
lawn = box(40, 40, 0.1, z0=-0.1) | mat(color=(0.25,0.45,0.15), roughness=1)
world(physical=2, sun=(-0.5,-1,0.35))
camera((12,-14,4), (0,0,2), fov=40)
render(size=(1280,720), spp=64)
```

Light `power` is in watts and falls off with distance: about 10 W for an area light half a metre
from a small part, 300 W at 2 to 3 metres for a table, and a `world(sun=...)` for outdoors.

## Shapes worth knowing

- `revolve` a list of `(r, z)` points for anything round: vases, pawns, bottles. `spline(pts, n)`
  smooths a few control points first.
- `tube(path, [r0, r1])` tapers along a 3D path (a spout, a leg). `sweep(profile, path)` carries
  any 2D outline along a path; give a dense path for `twist=`. `loft` skins cross-sections, and
  `sheet(rows, t=)` thickens a grid of points (cloth, a leaf). See `bob spec sculta`.
- `bevel(vertical, w)` rounds vertical edges (`segs=1` chamfers); `shell(t)` hollows, open at the
  top by default; `subsurf(n)` smooths a coarse cage (each level quadruples the faces).
- `inst(_peg, at=[...], rot=, scale=)` copies a part as parts `peg_0`, `peg_1`, ...;
  `deform("bend"|"twist"|"taper", axis=z, angle=)` bends, twists or tapers a part, and
  `text3d("SN-042", size=, depth=)` makes block letters to add as a label or cut in to engrave.
- `at=` takes a list of points, so one `cut` drills a whole bolt pattern. Names starting with `_`
  are helpers. `def f(r, h=r * 2) = expr` and comprehensions keep repeated parts short.
- `gear(teeth, module=1, h=1, pressure_angle=20, bore=0)` is an involute spur gear centred on z=0
  with tooth 0 on +x; two gears of one module mesh at centre distance `module * (z1 + z2) / 2`, the
  second turned `180 / z2` degrees when `z2` is even.
- `thread(r_minor, r_major, pitch, turns)` is a screw thread from z=0 up to `pitch * turns` (not
  centred): `align_z0(z)` it onto a bolt head, overlapping the head a little, then `add`.
- `examples/` has a gear train, office chair, guitar, teapot, bicycle, lamp, sneaker and V8 engine.

## Other tools

Bob writes Y-up glTF with metallic-roughness materials, so three.js
(`new GLTFLoader().load('s.glb', g => scene.add(g.scene))`) and Blender read it directly. For
Blender, `tools/blender/bob_import.py` imports a `--scene` GLB or a `.pipe` with Bob's shaders
rebuilt as node materials.
