#!/usr/bin/env python3
"""Universal JSON-driven 60fps true-3D-perspective 2.5D parallax MP4 renderer."""

from __future__ import annotations

import argparse
import json
import math
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw


def rotation_matrix_xy(yaw_rad: float, pitch_rad: float) -> np.ndarray:
    cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
    cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float64)
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]], dtype=np.float64)
    return Rx @ Ry


def compute_plane_homography(
    w: int,
    h: int,
    f: float,
    z_plane: float,
    cam_pos: tuple[float, float, float],
    yaw_rad: float,
    pitch_rad: float,
    base_zoom: float,
    extra_offset: tuple[float, float] = (0.0, 0.0),
    extra_rot_deg: float = 0.0,
    rot_pivot: tuple[float, float] | None = None,
) -> np.ndarray:
    cx, cy = w * 0.5, h * 0.5
    px, py = rot_pivot if rot_pivot is not None else (cx, cy)
    src_pts = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=np.float32)

    ox, oy = extra_offset
    ang = math.radians(extra_rot_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    s = z_plane / f
    world_pts = []
    for u, v in src_pts:
        du, dv = u - px, v - py
        ru = px + (du * ca - dv * sa) + ox
        rv = py + (du * sa + dv * ca) + oy
        world_pts.append([(ru - cx) * s, (rv - cy) * s, z_plane])
    world_pts = np.array(world_pts, dtype=np.float64)

    R = rotation_matrix_xy(yaw_rad, pitch_rad)
    p_cam = (world_pts - np.array(cam_pos, dtype=np.float64)) @ R

    f_eff = f * base_zoom
    dst_pts = [[cx + f_eff * (Xc / max(Zc, 10.0)), cy + f_eff * (Yc / max(Zc, 10.0))] for Xc, Yc, Zc in p_cam]
    return cv2.getPerspectiveTransform(src_pts, np.array(dst_pts, dtype=np.float32))


def alpha_blend_over(dst_rgb: np.ndarray, src_rgba: np.ndarray, alpha_mul: float = 1.0) -> None:
    a = np.clip(src_rgba[..., 3:4] * alpha_mul, 0.0, 1.0)
    dst_rgb[:] = src_rgba[..., :3] * a + dst_rgb * (1.0 - a)


def create_vignette(w: int, h: int, strength: float) -> np.ndarray:
    if strength <= 0:
        return np.ones((h, w, 1), dtype=np.float32)
    y = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    x = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    r2 = x * x * 0.85 + y * y
    vig = 1.0 - strength * np.clip((r2 - 0.38) / 1.12, 0.0, 1.0) ** 1.5
    return vig[..., None]


def init_particles(fx_type: str, w: int, h: int, count: int, seed: int) -> list[dict]:
    rng = np.random.default_rng(seed)
    items = []
    if fx_type == "rain":
        for _ in range(count):
            depth = rng.uniform(0.45, 1.6)
            items.append({
                "x0": rng.uniform(0.0, 1.0) * w,
                "y0": rng.uniform(0.0, 1.0) * h,
                "depth": depth,
                "speed_y": rng.choice([3, 4, 5, 6]) * h * 0.45,
                "len": rng.uniform(22.0, 56.0) * depth,
                "slant": -0.14,
                "bright": rng.uniform(0.22, 0.55) * min(depth, 1.15),
                "thick": 1 if depth < 1.15 else 2,
            })
    elif fx_type in ("embers", "fairy_motes", "stars"):
        for _ in range(count):
            items.append({
                "x0": rng.uniform(0.05, 0.95) * w,
                "y0": rng.uniform(0.04, 0.94) * h,
                "depth": rng.uniform(0.45, 1.55),
                "speed_y": 0.0 if fx_type == "stars" else rng.choice([1, 2]) * h * 0.11,
                "sway_amp": rng.uniform(12.0, 32.0),
                "sway_phase": rng.uniform(0.0, 2.0 * math.pi),
                "radius": rng.uniform(1.8, 4.8),
                "bright": rng.uniform(0.42, 0.95),
                "tw_phase": rng.uniform(0.0, 2.0 * math.pi),
                "tw_freq": int(rng.choice([1, 2, 3])),
                "alt": bool(rng.random() > 0.5),
            })
    return items


def apply_fx(frame: np.ndarray, fx_type: str, particles: list[dict], t: float, theta: float, cam_x: float, cam_y: float) -> np.ndarray:
    if fx_type == "none" or not particles:
        return frame
    h, w, _ = frame.shape
    layer = np.zeros((h, w, 3), dtype=np.float32)

    if fx_type == "rain":
        for p in particles:
            sy = (p["y0"] + p["speed_y"] * t - cam_y * p["depth"]) % h
            sx = (p["x0"] + sy * p["slant"] - cam_x * p["depth"]) % w
            ex = sx + p["len"] * p["slant"]
            ey = sy + p["len"]
            v = p["bright"]
            cv2.line(layer, (int(sx), int(sy)), (int(ex), int(ey)), (0.72 * v, 0.84 * v, 0.96 * v), p["thick"], cv2.LINE_AA)
        return np.clip(frame + layer, 0.0, 1.0)

    for p in particles:
        sx = (p["x0"] + p["sway_amp"] * math.sin(theta + p["sway_phase"]) - cam_x * p["depth"]) % w
        sy = (p["y0"] - p["speed_y"] * t - cam_y * p["depth"]) % h
        tw = 0.4 + 0.6 * math.sin(p["tw_freq"] * theta + p["tw_phase"])
        ef = 1.0 if p["speed_y"] == 0 else min(sy / 110.0, (h - sy) / 110.0, 1.0)
        v = p["bright"] * tw * max(ef, 0.0) * 0.72
        if fx_type == "embers":
            col = (1.0 * v, 0.74 * v, 0.34 * v)
        elif fx_type == "fairy_motes":
            col = (0.45 * v, 0.85 * v, 1.0 * v) if p["alt"] else (1.0 * v, 0.92 * v, 0.52 * v)
        else:  # stars
            col = (1.0 * v, 0.90 * v, 0.48 * v) if p["alt"] else (0.78 * v, 0.94 * v, 1.0 * v)
        cv2.circle(layer, (int(sx), int(sy)), max(2, int(p["radius"])), col, -1, cv2.LINE_AA)

    glow = cv2.GaussianBlur(layer, (0, 0), sigmaX=4.2)
    return np.clip(frame + layer * 0.42 + glow * 0.82, 0.0, 1.0)


def render_from_config(cfg_path: Path) -> None:
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    task_dir = cfg_path.parent
    layers_dir = task_dir / "layers"
    qa_dir = task_dir / "qa"
    out_dir = task_dir / "output"
    qa_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    W = int(cfg.get("width", 1080))
    H = int(cfg.get("height", 1920))
    FPS = int(cfg.get("fps", 60))
    DURATION = float(cfg.get("duration", 8.0))
    N_FRAMES = int(round(FPS * DURATION))
    F = float(cfg.get("focal_length", 1400.0))
    BASE_ZOOM = float(cfg.get("base_zoom", 1.13))
    VIGNETTE = create_vignette(W, H, float(cfg.get("vignette", 0.16)))

    cam_cfg = cfg.get("camera", {})
    amp_x = float(cam_cfg.get("amp_x", 44.0))
    amp_y = float(cam_cfg.get("amp_y", 14.0))
    dolly_z = float(cam_cfg.get("dolly_z", 68.0))
    yaw_deg = float(cam_cfg.get("yaw_deg", -1.55))
    pitch_deg = float(cam_cfg.get("pitch_deg", 0.55))

    fx_cfg = cfg.get("fx", {})
    fx_type = fx_cfg.get("type", "none")
    particles = init_particles(fx_type, W, H, int(fx_cfg.get("count", 30)), int(fx_cfg.get("seed", 42)))

    # Load layers in painter's order (back to front)
    loaded_layers = []
    for item in cfg["layers"]:
        p = Path(item["file"])
        if not p.is_absolute():
            p = layers_dir / p
        im = Image.open(p).convert("RGBA").resize((W, H), Image.LANCZOS)
        arr = np.asarray(im, dtype=np.float32) / 255.0
        blur = float(item.get("blur_sigma", 0.0))
        if blur > 0:
            arr[..., :3] = cv2.GaussianBlur(arr[..., :3], (0, 0), sigmaX=blur)
        loaded_layers.append((item, arr))

    out_name = cfg.get("output_name", "parallax_25d_60fps.mp4")
    out_mp4 = out_dir / out_name
    crf = str(cfg.get("crf", 16))
    preset = str(cfg.get("preset", "medium"))

    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", preset, "-crf", crf,
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    qa_indices = {0: "0.0s", int(N_FRAMES * 0.25): f"{DURATION*0.25:.1f}s", int(N_FRAMES * 0.5): f"{DURATION*0.5:.1f}s", int(N_FRAMES * 0.75): f"{DURATION*0.75:.1f}s"}
    qa_frames = {}

    for idx in range(N_FRAMES):
        t = idx / N_FRAMES
        theta = 2.0 * math.pi * t

        cam_x = amp_x * math.sin(theta)
        cam_y = amp_y * math.sin(2.0 * theta)
        cam_z = dolly_z * (1.0 - math.cos(theta))
        yaw = math.radians(yaw_deg * math.sin(theta))
        pitch = math.radians(pitch_deg * math.sin(2.0 * theta))
        cam_pos = (cam_x, cam_y, cam_z)

        frame = None
        for li, (meta, arr) in enumerate(loaded_layers):
            z = float(meta["z"])
            m = meta.get("motion", {})
            bx = float(m.get("bob_x", 0.0)) * math.cos(float(m.get("bob_x_freq", 1.0)) * theta + float(m.get("phase", 0.0)))
            by = float(m.get("bob_y", 0.0)) * math.sin(float(m.get("bob_y_freq", 2.0)) * theta + float(m.get("phase", 0.0)))
            rdeg = float(m.get("rot_deg", 0.0)) * math.sin(float(m.get("rot_freq", 1.0)) * theta + float(m.get("phase", 0.0)))
            rp = m.get("rot_pivot", None)
            pivot = (W * float(rp[0]), H * float(rp[1])) if rp else None
            a_pulse = float(m.get("alpha_pulse", 0.0))
            a_mul = (1.0 - a_pulse) + a_pulse * (0.5 + 0.5 * math.sin(float(m.get("pulse_freq", 3.0)) * theta))

            Hmat = compute_plane_homography(
                W, H, F, z, cam_pos, yaw, pitch, BASE_ZOOM,
                extra_offset=(bx, by), extra_rot_deg=rdeg, rot_pivot=pivot,
            )
            if li == 0:
                frame = cv2.warpPerspective(arr[..., :3], Hmat, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            else:
                warped = cv2.warpPerspective(arr, Hmat, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
                alpha_blend_over(frame, warped, alpha_mul=a_mul)

        frame = apply_fx(frame, fx_type, particles, t, theta, cam_x, cam_y)
        frame = np.clip(frame * VIGNETTE, 0.0, 1.0)
        u8 = (frame * 255.0).astype(np.uint8)
        proc.stdin.write(u8.tobytes())

        if idx in qa_indices:
            qa_frames[qa_indices[idx]] = u8.copy()

    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace")
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed: {err[-600:]}")

    # Save 4-frame QA contact sheet
    aspect = W / H
    ch = 640
    cw = max(240, int(round(ch * aspect)))
    pad, hdr = 18, 44
    sheet = Image.new("RGB", (pad + 4 * (cw + pad), pad + hdr + ch + pad), (12, 15, 24))
    draw = ImageDraw.Draw(sheet)
    for i, (lbl, arr_u8) in enumerate(qa_frames.items()):
        im = Image.fromarray(arr_u8, "RGB").resize((cw, ch), Image.LANCZOS)
        x, y = pad + i * (cw + pad), pad + hdr
        sheet.paste(im, (x, y))
        draw.rectangle([x - 2, y - 2, x + cw + 1, y + ch + 1], outline=(76, 94, 130), width=2)
        draw.text((x + 4, pad + 14), f"Frame @ {lbl}", fill=(235, 242, 255))
    qa_sheet = qa_dir / "qa_video_keyframes.png"
    sheet.save(qa_sheet)

    print(json.dumps({
        "ok": True,
        "output_mp4": str(out_mp4),
        "size_mb": round(out_mp4.stat().st_size / 1024 / 1024, 2),
        "qa_keyframes": str(qa_sheet),
    }, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 60fps 2.5D parallax MP4 from scene_config.json.")
    parser.add_argument("--config", required=True, help="Path to scene_config.json")
    args = parser.parse_args()
    render_from_config(Path(args.config).expanduser().resolve())


if __name__ == "__main__":
    main()
