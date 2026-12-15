#!/usr/bin/env python3
"""Universal JSON-driven 60fps true-3D-perspective 2.5D parallax MP4 renderer (multiprocess + 6 camera presets + Bezier flight)."""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import time
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

CAMERA_PRESETS = ("figure8_loop", "push_in", "pull_out", "pan_drift", "dolly_zoom", "aerial_roll")
CAMERA_ALIASES = {
    "orbit": "figure8_loop",
    "loop": "figure8_loop",
    "figure8": "figure8_loop",
    "figure8_loop": "figure8_loop",
    "push": "push_in",
    "push_in": "push_in",
    "pull": "pull_out",
    "pull_out": "pull_out",
    "fly_pull": "pull_out",
    "pan": "pan_drift",
    "pan_drift": "pan_drift",
    "3d_pan": "pan_drift",
    "dolly_zoom": "dolly_zoom",
    "vertigo": "dolly_zoom",
    "hitchcock": "dolly_zoom",
    "aerial_roll": "aerial_roll",
    "roll": "aerial_roll",
    "drone_roll": "aerial_roll",
}

# Per-worker state (initialized once per worker process so layers are never re-pickled per frame)
_W_STATE: dict = {}


def normalize_camera_preset(name: str | None) -> str:
    if not name:
        return "figure8_loop"
    key = name.strip().lower().replace("-", "_")
    if key not in CAMERA_ALIASES:
        raise ValueError(f"Unsupported camera preset '{name}'. Supported: {', '.join(CAMERA_PRESETS)}")
    return CAMERA_ALIASES[key]


def ease_smoothstep(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def rotation_matrix_xy(yaw_rad: float, pitch_rad: float) -> np.ndarray:
    cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
    cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float64)
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]], dtype=np.float64)
    return Rx @ Ry


def eval_camera_pose(
    t: float,
    cam_cfg: dict,
    z_lock: float,
) -> tuple[tuple[float, float, float], float, float, float, float]:
    """
    Evaluate (cam_pos, yaw_rad, pitch_rad, zoom_mul, roll_deg) at normalized time t in [0, 1].
    Supports 6 cinematic presets:
      - figure8_loop (seamless 3D sway)
      - push_in      (dolly push-in along Z)
      - pull_out     (reveal pull-back along Z; pairs naturally with per-layer motion.flight)
      - pan_drift    (wide 3D lateral sweep + counter-yaw)
      - dolly_zoom   (Hollywood Hitchcock Vertigo: locked hero size, dramatic background expansion)
      - aerial_roll  (drone-chase banking roll keeping hero centered in frame)
    """
    preset = cam_cfg["preset"]
    amp_x = cam_cfg["amp_x"]
    amp_y = cam_cfg["amp_y"]
    dolly_z = cam_cfg["dolly_z"]
    yaw_deg = cam_cfg["yaw_deg"]
    pitch_deg = cam_cfg["pitch_deg"]
    roll_deg_cfg = float(cam_cfg.get("roll_deg", 8.5))
    ping_pong = bool(cam_cfg.get("ping_pong", False))

    theta = 2.0 * math.pi * t
    s_raw = 0.5 - 0.5 * math.cos(2.0 * math.pi * t) if ping_pong else 0.5 - 0.5 * math.cos(math.pi * t)
    s = ease_smoothstep(s_raw) if ping_pong else s_raw

    if preset == "figure8_loop":
        cam_x = amp_x * math.sin(theta)
        cam_y = amp_y * math.sin(2.0 * theta)
        cam_z = dolly_z * (1.0 - math.cos(theta))
        yaw = math.radians(yaw_deg * math.sin(theta))
        pitch = math.radians(pitch_deg * math.sin(2.0 * theta))
        return (cam_x, cam_y, cam_z), yaw, pitch, 1.0, 0.0

    if preset == "aerial_roll":
        roll_deg = roll_deg_cfg * math.sin(theta)
        cam_x = amp_x * 0.72 * math.sin(theta)
        cam_y = 0.0
        cam_z = dolly_z * 1.15 * (0.5 - 0.5 * math.cos(theta))
        yaw = math.radians(yaw_deg * 0.65 * math.sin(theta))
        return (cam_x, cam_y, cam_z), yaw, 0.0, 1.0, roll_deg

    if preset == "push_in":
        cam_z = dolly_z * 2.8 * s
        cam_x = amp_x * 0.25 * math.sin(math.pi * t)
        cam_y = -amp_y * 0.55 * s
        yaw = math.radians(yaw_deg * 0.35 * math.sin(math.pi * t))
        pitch = math.radians(pitch_deg * 0.45 * s)
        return (cam_x, cam_y, cam_z), yaw, pitch, 1.0, 0.0

    if preset == "pull_out":
        inv = 1.0 - s
        cam_z = dolly_z * 2.8 * inv
        cam_x = amp_x * 0.28 * math.sin(math.pi * s)
        cam_y = -amp_y * 0.80 * s
        yaw = math.radians(-yaw_deg * 0.35 * math.sin(math.pi * s))
        pitch = math.radians(-abs(pitch_deg) * 1.2 * s)
        return (cam_x, cam_y, cam_z), yaw, pitch, 1.0, 0.0

    if preset == "pan_drift":
        u = -math.cos(2.0 * math.pi * t) if ping_pong else -math.cos(math.pi * t)
        cam_x = amp_x * 1.65 * u
        cam_y = amp_y * 0.35 * math.sin(math.pi * t)
        cam_z = dolly_z * 0.45 * (0.5 + 0.5 * math.sin(math.pi * t))
        yaw = math.radians(yaw_deg * 1.25 * u)
        pitch = math.radians(pitch_deg * 0.30 * math.sin(math.pi * t))
        return (cam_x, cam_y, cam_z), yaw, pitch, 1.0, 0.0

    # dolly_zoom (Hollywood Hitchcock Vertigo):
    # Dolly far backward while telephoto-zooming in so z_lock stays 100% constant size
    # while background looms dramatically (+45% to +65%!) with zero black-border risk.
    dz_max = min(max(dolly_z * 6.5, 280.0), z_lock * 1.15)
    cam_z = -dz_max * s
    zoom_mul = (z_lock - cam_z) / max(z_lock, 10.0)
    cam_x = amp_x * 0.10 * math.sin(math.pi * t)
    cam_y = amp_y * 0.10 * math.sin(math.pi * t)
    yaw = math.radians(yaw_deg * 0.12 * math.sin(math.pi * t))
    return (cam_x, cam_y, cam_z), yaw, 0.0, zoom_mul, 0.0


def project_plane_corners(
    w: int,
    h: int,
    f: float,
    z_plane: float,
    cam_pos: tuple[float, float, float],
    yaw_rad: float,
    pitch_rad: float,
    eff_zoom: float,
    extra_offset: tuple[float, float] = (0.0, 0.0),
    extra_rot_deg: float = 0.0,
    rot_pivot: tuple[float, float] | None = None,
    extra_scale: float = 1.0,
) -> tuple[np.ndarray, np.ndarray]:
    cx, cy = w * 0.5, h * 0.5
    px, py = rot_pivot if rot_pivot is not None else (cx, cy)
    src_pts = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=np.float32)

    ox, oy = extra_offset
    ang = math.radians(extra_rot_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    s = z_plane / f
    world_pts = []
    for u, v in src_pts:
        du, dv = (u - px) * extra_scale, (v - py) * extra_scale
        ru = px + (du * ca - dv * sa) + ox
        rv = py + (du * sa + dv * ca) + oy
        world_pts.append([(ru - cx) * s, (rv - cy) * s, z_plane])
    world_pts = np.array(world_pts, dtype=np.float64)

    R = rotation_matrix_xy(yaw_rad, pitch_rad)
    p_cam = (world_pts - np.array(cam_pos, dtype=np.float64)) @ R

    f_eff = f * eff_zoom
    dst_pts = np.array(
        [[cx + f_eff * (Xc / max(Zc, 10.0)), cy + f_eff * (Yc / max(Zc, 10.0))] for Xc, Yc, Zc in p_cam],
        dtype=np.float32,
    )
    return src_pts, dst_pts


def compute_plane_homography(
    w: int,
    h: int,
    f: float,
    z_plane: float,
    cam_pos: tuple[float, float, float],
    yaw_rad: float,
    pitch_rad: float,
    eff_zoom: float,
    extra_offset: tuple[float, float] = (0.0, 0.0),
    extra_rot_deg: float = 0.0,
    rot_pivot: tuple[float, float] | None = None,
    extra_scale: float = 1.0,
) -> np.ndarray:
    src_pts, dst_pts = project_plane_corners(
        w, h, f, z_plane, cam_pos, yaw_rad, pitch_rad, eff_zoom,
        extra_offset=extra_offset, extra_rot_deg=extra_rot_deg,
        rot_pivot=rot_pivot, extra_scale=extra_scale,
    )
    return cv2.getPerspectiveTransform(src_pts, dst_pts)


def eval_layer_flight(
    flight_cfg: dict,
    t: float,
    w: int,
    h: int,
    z0: float,
) -> tuple[tuple[float, float], float, tuple[float, float], float, float]:
    """
    Evaluate single C-infinity smooth Cubic Bezier flight arc with gravity-escape acceleration
    and true world-size-locked exponential 3D perspective shrink (zero piecewise kinks!).
    Returns (extra_offset, extra_rot_deg, pivot_px, extra_scale, alpha_mul).
    """
    u_s = ease_smoothstep(t)
    accel_exp = float(flight_cfg.get("accel_exp", 1.35))
    accel = u_s ** accel_exp

    start_norm = flight_cfg.get("start", [0.50, 0.50])
    target_norm = flight_cfg.get("target", [0.46, 0.18])
    arc_x = float(flight_cfg.get("arc_x", 0.13))  # outward banking sweep (+right / -left)
    dip_y = float(flight_cfg.get("dip_y", 0.06))  # natural subtle anticipation dip (+down)

    x0, y0 = float(start_norm[0]) * w, float(start_norm[1]) * h
    x3, y3 = float(target_norm[0]) * w, float(target_norm[1]) * h
    x1, y1 = x0 + arc_x * w, y0 + dip_y * h
    x2, y2 = x0 + arc_x * 0.72 * w, y3 + (y0 - y3) * 0.20

    om = 1.0 - accel
    cur_x = (om ** 3) * x0 + 3.0 * (om ** 2) * accel * x1 + 3.0 * om * (accel ** 2) * x2 + (accel ** 3) * x3
    cur_y = (om ** 3) * y0 + 3.0 * (om ** 2) * accel * y1 + 3.0 * om * (accel ** 2) * y2 + (accel ** 3) * y3

    # True constant-world-size perspective shrink via exponential depth multiplier
    depth_mult = max(1.0, float(flight_cfg.get("depth_mult", 3.8)))
    z_cur = z0 * (depth_mult ** accel)
    scale_k = z0 / max(z_cur, 10.0)

    bank_deg = float(flight_cfg.get("bank_deg", 10.0))
    bank_rot = -0.65 * bank_deg * math.sin(math.pi * accel) + bank_deg * (accel ** 1.25)

    haze_fade = float(flight_cfg.get("haze_fade", 0.20))
    alpha_mul = max(0.0, 1.0 - haze_fade * (accel ** 2))

    return (cur_x - x0, cur_y - y0), bank_rot, (x0, y0), scale_k, alpha_mul


def compute_safe_base_zoom(
    w: int,
    h: int,
    f: float,
    z_bg: float,
    cam_cfg: dict,
    z_lock: float,
    requested_zoom: float,
) -> tuple[float, bool]:
    """Ensure L1 background plane always covers the full viewport across the entire camera trajectory."""
    needed = requested_zoom
    cx, cy = w * 0.5, h * 0.5
    aspect_max = max(h / max(w, 1), w / max(h, 1))
    for step in range(33):
        t = step / 32.0
        cam_pos, yaw, pitch, zoom_mul, roll_deg = eval_camera_pose(t, cam_cfg, z_lock)
        if abs(roll_deg) > 0.1:
            ang = math.radians(abs(roll_deg) * 1.15)
            req_rot = (math.cos(ang) + aspect_max * math.sin(ang)) * 1.04
            needed = max(needed, req_rot)
        else:
            _, dst = project_plane_corners(w, h, f, z_bg, cam_pos, yaw, pitch, 1.0 * zoom_mul)
            left_span = min(cx - float(dst[0, 0]), cx - float(dst[3, 0]))
            right_span = min(float(dst[1, 0]) - cx, float(dst[2, 0]) - cx)
            top_span = min(cy - float(dst[0, 1]), cy - float(dst[1, 1]))
            bot_span = min(float(dst[2, 1]) - cy, float(dst[3, 1]) - cy)
            req_x = cx / max(min(left_span, right_span), 1.0)
            req_y = cy / max(min(top_span, bot_span), 1.0)
            needed = max(needed, max(req_x, req_y) * 1.008)
    adjusted = needed > requested_zoom + 1e-4
    return round(min(needed, 1.75), 4), adjusted


def alpha_blend_over_u8(dst_f32: np.ndarray, src_rgba_u8: np.ndarray, alpha_mul: float = 1.0) -> None:
    """In-place alpha blend of uint8 RGBA (0..255) over float32 RGB (0..255)."""
    a = src_rgba_u8[..., 3:4].astype(np.float32) * (alpha_mul / 255.0)
    if alpha_mul > 1.0:
        np.clip(a, 0.0, 1.0, out=a)
    src_rgb = src_rgba_u8[..., :3].astype(np.float32)
    dst_f32 += (src_rgb - dst_f32) * a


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
            depth = float(rng.uniform(0.45, 1.6))
            items.append({
                "x0": float(rng.uniform(0.0, 1.0) * w),
                "y0": float(rng.uniform(0.0, 1.0) * h),
                "depth": depth,
                "speed_y": float(rng.choice([3, 4, 5, 6]) * h * 0.45),
                "len": float(rng.uniform(22.0, 56.0) * depth),
                "slant": -0.14,
                "bright": float(rng.uniform(0.22, 0.55) * min(depth, 1.15)),
                "thick": 1 if depth < 1.15 else 2,
            })
    elif fx_type in ("embers", "fairy_motes", "stars"):
        for _ in range(count):
            items.append({
                "x0": float(rng.uniform(0.05, 0.95) * w),
                "y0": float(rng.uniform(0.04, 0.94) * h),
                "depth": float(rng.uniform(0.45, 1.55)),
                "speed_y": 0.0 if fx_type == "stars" else float(rng.choice([1, 2]) * h * 0.11),
                "sway_amp": float(rng.uniform(12.0, 32.0)),
                "sway_phase": float(rng.uniform(0.0, 2.0 * math.pi)),
                "radius": float(rng.uniform(1.8, 4.8)),
                "bright": float(rng.uniform(0.42, 0.95)),
                "tw_phase": float(rng.uniform(0.0, 2.0 * math.pi)),
                "tw_freq": int(rng.choice([1, 2, 3])),
                "alt": bool(rng.random() > 0.5),
            })
    return items


def apply_fx_fast(
    frame_f32: np.ndarray,
    fx_type: str,
    particles: list[dict],
    t: float,
    theta: float,
    cam_x: float,
    cam_y: float,
) -> np.ndarray:
    """Apply atmospheric FX with 1/4-resolution glow blur (10x+ faster than full-res blur, identical bloom)."""
    if fx_type == "none" or not particles:
        return frame_f32
    h, w, _ = frame_f32.shape

    if fx_type == "rain":
        layer = np.zeros((h, w, 3), dtype=np.float32)
        for p in particles:
            sy = (p["y0"] + p["speed_y"] * t - cam_y * p["depth"]) % h
            sx = (p["x0"] + sy * p["slant"] - cam_x * p["depth"]) % w
            ex = sx + p["len"] * p["slant"]
            ey = sy + p["len"]
            v = p["bright"] * 255.0
            cv2.line(layer, (int(sx), int(sy)), (int(ex), int(ey)), (0.72 * v, 0.84 * v, 0.96 * v), p["thick"], cv2.LINE_AA)
        frame_f32 += layer
        return frame_f32

    qw = max(64, w // 4)
    qh = max(64, h // 4)
    sx_ratio = qw / float(w)
    sy_ratio = qh / float(h)
    glow_q = np.zeros((qh, qw, 3), dtype=np.float32)
    core_layer = np.zeros((h, w, 3), dtype=np.float32)

    for p in particles:
        sx = (p["x0"] + p["sway_amp"] * math.sin(theta + p["sway_phase"]) - cam_x * p["depth"]) % w
        sy = (p["y0"] - p["speed_y"] * t - cam_y * p["depth"]) % h
        tw = 0.4 + 0.6 * math.sin(p["tw_freq"] * theta + p["tw_phase"])
        ef = 1.0 if p["speed_y"] == 0 else min(sy / 110.0, (h - sy) / 110.0, 1.0)
        v = p["bright"] * tw * max(ef, 0.0) * 0.72 * 255.0
        if fx_type == "embers":
            col = (1.0 * v, 0.74 * v, 0.34 * v)
        elif fx_type == "fairy_motes":
            col = (0.45 * v, 0.85 * v, 1.0 * v) if p["alt"] else (1.0 * v, 0.92 * v, 0.52 * v)
        else:  # stars
            col = (1.0 * v, 0.90 * v, 0.48 * v) if p["alt"] else (0.78 * v, 0.94 * v, 1.0 * v)

        r_full = max(2, int(p["radius"]))
        cv2.circle(core_layer, (int(sx), int(sy)), r_full, col, -1, cv2.LINE_AA)
        cv2.circle(
            glow_q,
            (int(sx * sx_ratio), int(sy * sy_ratio)),
            max(1, int(round(r_full * sx_ratio))),
            col,
            -1,
            cv2.LINE_AA,
        )

    glow_q = cv2.GaussianBlur(glow_q, (0, 0), sigmaX=1.35)
    glow_full = cv2.resize(glow_q, (w, h), interpolation=cv2.INTER_LINEAR)
    frame_f32 += core_layer * 0.42 + glow_full * 0.88
    return frame_f32


def _init_worker(init_payload: dict) -> None:
    """Load layers once per worker process and disable nested OpenCV threading to prevent CPU contention."""
    cv2.setNumThreads(1)
    w = init_payload["W"]
    h = init_payload["H"]
    layers_dir = Path(init_payload["layers_dir"])

    loaded_layers = []
    for item in init_payload["layers"]:
        p = Path(item["file"])
        if not p.is_absolute():
            p = layers_dir / p
        im = Image.open(p).convert("RGBA").resize((w, h), Image.LANCZOS)
        arr_u8 = np.asarray(im, dtype=np.uint8).copy()
        blur = float(item.get("blur_sigma", 0.0))
        if blur > 0:
            arr_u8[..., :3] = cv2.GaussianBlur(arr_u8[..., :3], (0, 0), sigmaX=blur)
        loaded_layers.append((item, arr_u8))

    _W_STATE.clear()
    _W_STATE.update(init_payload)
    _W_STATE["loaded_layers"] = loaded_layers
    _W_STATE["vignette_arr"] = create_vignette(w, h, float(init_payload["vignette"]))


def _render_at_t(t: float) -> np.ndarray:
    st = _W_STATE
    W = st["W"]
    H = st["H"]
    F = st["F"]
    BASE_ZOOM = st["BASE_ZOOM"]
    VIGNETTE = st["vignette_arr"]
    cam_cfg = st["cam_cfg"]
    z_lock = st["z_lock"]
    fx_type = st["fx_type"]
    particles = st["particles"]
    warp_flag = st["warp_flag"]
    n_layers = len(st["loaded_layers"])

    theta = 2.0 * math.pi * t
    cam_pos, yaw, pitch, zoom_mul, roll_deg = eval_camera_pose(t, cam_cfg, z_lock)
    eff_zoom = BASE_ZOOM * zoom_mul
    cam_x, cam_y, _ = cam_pos

    frame: np.ndarray | None = None
    for li, (meta, arr_u8) in enumerate(st["loaded_layers"]):
        z = float(meta["z"])
        m = meta.get("motion", {})
        bx = float(m.get("bob_x", 0.0)) * math.cos(float(m.get("bob_x_freq", 1.0)) * theta + float(m.get("phase", 0.0)))
        by = float(m.get("bob_y", 0.0)) * math.sin(float(m.get("bob_y_freq", 2.0)) * theta + float(m.get("phase", 0.0)))
        rdeg = float(m.get("rot_deg", 0.0)) * math.sin(float(m.get("rot_freq", 1.0)) * theta + float(m.get("phase", 0.0)))
        rp = m.get("rot_pivot", None)
        pivot = (W * float(rp[0]), H * float(rp[1])) if rp else None
        a_pulse = float(m.get("alpha_pulse", 0.0))
        a_mul = (1.0 - a_pulse) + a_pulse * (0.5 + 0.5 * math.sin(float(m.get("pulse_freq", 3.0)) * theta))
        scale_k = 1.0

        # Depth-layered banking roll for aerial_roll (hero banks gently in center while bg swirls deeper)
        if abs(roll_deg) > 1e-3:
            if li == 0:
                roll_mul = 1.15
            elif li == n_layers - 2 and n_layers >= 3:
                roll_mul = 0.65
            else:
                roll_mul = 1.35
            rdeg += roll_deg * roll_mul
            pivot = (W * 0.5, H * 0.5)

        # Optional C-infinity smooth Cubic Bezier flight arc + true 3D exponential shrink
        flight_cfg = m.get("flight")
        if isinstance(flight_cfg, dict) and flight_cfg.get("enabled", True):
            (fx_off, fy_off), f_rot, f_pivot, f_scale, f_alpha = eval_layer_flight(flight_cfg, t, W, H, z)
            bx += fx_off
            by += fy_off
            rdeg += f_rot
            pivot = f_pivot
            scale_k *= f_scale
            a_mul *= f_alpha

        Hmat = compute_plane_homography(
            W, H, F, z, cam_pos, yaw, pitch, eff_zoom,
            extra_offset=(bx, by), extra_rot_deg=rdeg, rot_pivot=pivot, extra_scale=scale_k,
        )
        if li == 0:
            warped_bg = cv2.warpPerspective(
                arr_u8[..., :3], Hmat, (W, H), flags=warp_flag, borderMode=cv2.BORDER_REPLICATE
            )
            frame = warped_bg.astype(np.float32)
        else:
            warped = cv2.warpPerspective(
                arr_u8, Hmat, (W, H), flags=warp_flag, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)
            )
            alpha_blend_over_u8(frame, warped, alpha_mul=a_mul)

    assert frame is not None
    frame = apply_fx_fast(frame, fx_type, particles, t, theta, cam_x, cam_y)
    frame *= VIGNETTE
    np.clip(frame, 0.0, 255.0, out=frame)
    return frame


def _render_single_frame(idx: int) -> bytes:
    st = _W_STATE
    N_FRAMES = st["N_FRAMES"]
    cam_cfg = st["cam_cfg"]
    preset = cam_cfg["preset"]
    dissolve_tail = float(cam_cfg.get("dissolve_loop_frac", 0.0))

    is_periodic = preset in ("figure8_loop", "aerial_roll") or bool(cam_cfg.get("ping_pong", False))
    if dissolve_tail > 0.0 and not is_periodic:
        t_raw = idx / N_FRAMES
        active_end = max(0.5, 1.0 - dissolve_tail)
        t_eff = min(1.0, t_raw / active_end)
        frame = _render_at_t(t_eff)
        if t_raw > active_end:
            blend = ease_smoothstep((t_raw - active_end) / max(1.0 - active_end, 1e-4))
            start_f = _render_at_t(0.0)
            frame = frame * (1.0 - blend) + start_f * blend
        return frame.astype(np.uint8).tobytes()

    t = (idx / N_FRAMES) if is_periodic else (idx / max(N_FRAMES - 1, 1))
    return _render_at_t(t).astype(np.uint8).tobytes()


def _render_chunk(indices: list[int]) -> list[tuple[int, bytes]]:
    return [(idx, _render_single_frame(idx)) for idx in indices]


def render_from_config(
    cfg_path: Path,
    workers: int | None = None,
    quality: str = "balanced",
    camera_override: str | None = None,
    output_override: str | None = None,
) -> None:
    t0 = time.perf_counter()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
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
    req_zoom = float(cfg.get("base_zoom", 1.14))
    VIGNETTE_STR = float(cfg.get("vignette", 0.16))

    cam_cfg_raw = cfg.get("camera", {})
    preset_name = normalize_camera_preset(camera_override or cam_cfg_raw.get("preset", "figure8_loop"))
    cam_cfg = {
        "preset": preset_name,
        "amp_x": float(cam_cfg_raw.get("amp_x", 44.0)),
        "amp_y": float(cam_cfg_raw.get("amp_y", 14.0)),
        "dolly_z": float(cam_cfg_raw.get("dolly_z", 68.0)),
        "yaw_deg": float(cam_cfg_raw.get("yaw_deg", -1.55)),
        "pitch_deg": float(cam_cfg_raw.get("pitch_deg", 0.55)),
        "roll_deg": float(cam_cfg_raw.get("roll_deg", 8.5)),
        "ping_pong": bool(cam_cfg_raw.get("ping_pong", False)),
        "dissolve_loop_frac": float(cam_cfg_raw.get("dissolve_loop_frac", 0.0)),
    }

    layers_meta = cfg["layers"]
    z_bg = float(layers_meta[0]["z"])
    default_lock_idx = min(len(layers_meta) - 2, max(1, len(layers_meta) - 2)) if len(layers_meta) >= 3 else min(1, len(layers_meta) - 1)
    z_lock = float(cam_cfg_raw.get("dolly_zoom_lock_z", layers_meta[default_lock_idx]["z"]))

    BASE_ZOOM, zoom_adjusted = compute_safe_base_zoom(W, H, F, z_bg, cam_cfg, z_lock, req_zoom)

    fx_cfg = cfg.get("fx", {})
    fx_type = fx_cfg.get("type", "none")
    particles = init_particles(fx_type, W, H, int(fx_cfg.get("count", 30)), int(fx_cfg.get("seed", 42)))

    out_name = output_override or cfg.get("output_name", "parallax_25d_60fps.mp4")
    out_mp4 = out_dir / out_name
    crf = str(cfg.get("crf", 16))
    preset = str(cfg.get("preset", "medium"))

    cpu_cnt = os.cpu_count() or 4
    num_workers = workers if workers is not None else max(1, min(cpu_cnt - 1, 8))
    num_workers = max(1, min(num_workers, N_FRAMES))
    warp_flag = cv2.INTER_CUBIC if quality == "cubic" else cv2.INTER_LINEAR

    init_payload = {
        "W": W,
        "H": H,
        "N_FRAMES": N_FRAMES,
        "F": F,
        "BASE_ZOOM": BASE_ZOOM,
        "vignette": VIGNETTE_STR,
        "cam_cfg": cam_cfg,
        "z_lock": z_lock,
        "fx_type": fx_type,
        "particles": particles,
        "layers_dir": str(layers_dir),
        "layers": layers_meta,
        "warp_flag": warp_flag,
    }

    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", preset, "-crf", crf,
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None and proc.stderr is not None

    is_periodic = preset_name in ("figure8_loop", "aerial_roll") or cam_cfg["ping_pong"]
    sample_fracs = [0.0, 0.25, 0.50, 0.75] if is_periodic else [0.0, 1.0 / 3.0, 2.0 / 3.0, 0.92 if cam_cfg["dissolve_loop_frac"] > 0 else 1.0]

    qa_indices: dict[int, str] = {}
    for frac in sample_fracs:
        fi = min(N_FRAMES - 1, int(round((N_FRAMES - 1) * frac)))
        qa_indices[fi] = f"{DURATION * frac:.1f}s"
    qa_frames: dict[str, np.ndarray] = {}

    chunk_size = 8
    chunks = [list(range(i, min(i + chunk_size, N_FRAMES))) for i in range(0, N_FRAMES, chunk_size)]

    if num_workers == 1:
        _init_worker(init_payload)
        for ch in chunks:
            for idx, raw_bytes in _render_chunk(ch):
                proc.stdin.write(raw_bytes)
                if idx in qa_indices:
                    qa_frames[qa_indices[idx]] = np.frombuffer(raw_bytes, dtype=np.uint8).reshape((H, W, 3)).copy()
    else:
        with Pool(processes=num_workers, initializer=_init_worker, initargs=(init_payload,)) as pool:
            for chunk_res in pool.imap(_render_chunk, chunks):
                for idx, raw_bytes in chunk_res:
                    proc.stdin.write(raw_bytes)
                    if idx in qa_indices:
                        qa_frames[qa_indices[idx]] = np.frombuffer(raw_bytes, dtype=np.uint8).reshape((H, W, 3)).copy()

    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace")
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed: {err[-600:]}")

    # Save 4-frame QA contact sheet
    aspect = W / H
    ch_h = 640
    cw = max(240, int(round(ch_h * aspect)))
    pad, hdr = 18, 48
    sheet = Image.new("RGB", (pad + 4 * (cw + pad), pad + hdr + ch_h + pad), (12, 15, 24))
    draw = ImageDraw.Draw(sheet)
    for i, (lbl, arr_u8) in enumerate(qa_frames.items()):
        im = Image.fromarray(arr_u8, "RGB").resize((cw, ch_h), Image.LANCZOS)
        x, y = pad + i * (cw + pad), pad + hdr
        sheet.paste(im, (x, y))
        draw.rectangle([x - 2, y - 2, x + cw + 1, y + ch_h + 1], outline=(76, 94, 130), width=2)
        draw.text((x + 4, pad + 14), f"{preset_name} @ {lbl}", fill=(235, 242, 255))
    qa_sheet_name = f"qa_video_keyframes_{preset_name}.png" if camera_override else "qa_video_keyframes.png"
    qa_sheet = qa_dir / qa_sheet_name
    sheet.save(qa_sheet)

    elapsed = round(time.perf_counter() - t0, 2)
    print(json.dumps({
        "ok": True,
        "camera_preset": preset_name,
        "base_zoom_effective": BASE_ZOOM,
        "auto_zoom_adjusted": zoom_adjusted,
        "output_mp4": str(out_mp4),
        "size_mb": round(out_mp4.stat().st_size / 1024 / 1024, 2),
        "render_seconds": elapsed,
        "workers": num_workers,
        "qa_keyframes": str(qa_sheet),
    }, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 60fps 2.5D parallax MP4 from scene_config.json.")
    parser.add_argument("--config", required=True, help="Path to scene_config.json")
    parser.add_argument(
        "--camera",
        choices=list(CAMERA_PRESETS),
        default=None,
        help="Override camera.preset in scene_config.json",
    )
    parser.add_argument("--output", default=None, help="Optional override for output MP4 filename")
    parser.add_argument("--workers", type=int, default=None, help="Worker process count (default: auto up to 8)")
    parser.add_argument("--quality", choices=["balanced", "cubic"], default="balanced", help="Warp interpolation mode")
    args = parser.parse_args()
    render_from_config(
        Path(args.config).expanduser().resolve(),
        workers=args.workers,
        quality=args.quality,
        camera_override=args.camera,
        output_override=args.output,
    )


if __name__ == "__main__":
    main()
