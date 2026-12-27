"""Add recorded shake to a Blender camera without touching the camera.

In Blender's Text Editor or through Blender MCP:

    import sys; sys.path.insert(0, r"C:\\path\\to\\tools\\camera-shake")
    import blender_shake
    blender_shake.add("ShotCam", "closeup", strength=0.6)
    blender_shake.remove("ShotCam")

From a terminal (saves a copy, never the original):

    blender -b film.blend -P blender_shake.py -- ShotCam closeup --strength 0.6 --save film_shaky.blend

It makes a child camera, "<name>_shake", that shares the original's lens and focus and carries only the
shake. Your camera keeps its own keys, so the clean move is always there: remove() goes back to it.
Tested in Blender 5.2 and 5.3. Code: MIT.
"""
import argparse, sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shake  # noqa: E402


def _swap(scene, old, new):
    """Point the scene and any camera-switching timeline markers at the other camera."""
    if scene.camera == old:
        scene.camera = new
    for m in scene.timeline_markers:
        if m.camera == old:
            m.camera = new


def remove(camera, scene=None):
    scene = scene or bpy.context.scene
    cam = bpy.data.objects[camera] if isinstance(camera, str) else camera
    old = bpy.data.objects.get(cam.name + "_shake")
    if old is None:
        return False
    _swap(scene, old, cam)
    action = old.animation_data.action if old.animation_data else None
    bpy.data.objects.remove(old)
    if action and action.users == 0:
        bpy.data.actions.remove(action)
    return True


def add(camera, name, strength=1.0, position=None, speed=1.0, offset=0.0, fade_in=0.0, fade_out=0.0,
        start=None, end=None, scene=None):
    scene = scene or bpy.context.scene
    cam = bpy.data.objects[camera] if isinstance(camera, str) else camera
    if cam.type != "CAMERA":
        raise TypeError(f"{cam.name} is a {cam.type}, not a camera")
    if cam.name.endswith("_shake"):
        raise ValueError(f"{cam.name} is already a shake camera: pass the original")
    fps = scene.render.fps / scene.render.fps_base
    start = scene.frame_start if start is None else start
    end = scene.frame_end if end is None else end
    rows = shake.bake(name, fps, end - start + 1, fade_in, fade_out,
                      strength=strength, position=position, speed=speed, offset=offset)
    remove(cam, scene)  # only once the new shake is ready

    child = bpy.data.objects.new(cam.name + "_shake", cam.data)
    for coll in cam.users_collection:
        coll.objects.link(child)
    child.parent = cam
    child.rotation_mode = "XYZ"
    unit = scene.unit_settings.scale_length or 1.0
    for r in rows:
        f = start + r["frame"]
        child.location = [r[k] / unit for k in ("x", "y", "z")]
        child.rotation_euler = [r[k] for k in ("rx", "ry", "rz")]
        child.keyframe_insert("location", frame=f)
        child.keyframe_insert("rotation_euler", frame=f)
    _swap(scene, cam, child)

    if any(abs(s - 1) > 1e-4 for s in cam.matrix_world.to_scale()):
        print(f"WARN  {cam.name} is scaled, so the shake's movement is scaled with it. Apply the camera's scale.")
    print(f"{child.name}: '{name}' x{strength:g}, frames {start}-{end} at {fps:g} fps")
    return child


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser(prog="blender_shake.py")
    ap.add_argument("camera")
    ap.add_argument("shake", choices=list(shake.DATA))
    ap.add_argument("--strength", type=float, default=1.0)
    ap.add_argument("--position", type=float)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--offset", type=float, default=0.0)
    ap.add_argument("--fade-in", type=float, default=0.0)
    ap.add_argument("--fade-out", type=float, default=0.0)
    ap.add_argument("--save", required=True, help="the .blend to write")
    a = ap.parse_args(argv)
    if a.camera not in bpy.data.objects:
        raise SystemExit(f"No camera called '{a.camera}'. Cameras: "
                         + ", ".join(o.name for o in bpy.data.objects if o.type == "CAMERA"))
    target = Path(a.save).resolve()
    if bpy.data.filepath and target == Path(bpy.data.filepath).resolve():
        raise SystemExit("--save points at the open file. Choose another name.")
    add(a.camera, a.shake, a.strength, a.position, a.speed, a.offset, a.fade_in, a.fade_out)
    bpy.ops.wm.save_as_mainfile(filepath=str(target), copy=True)


if __name__ == "__main__":
    main()
