#!/usr/bin/env python3
"""Verify layer RGBA alpha channels, sizes, and generate a visual composite QA sheet."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def natural_layer_key(path: Path) -> tuple[int, str]:
    m = re.search(r"(\d+)", path.stem)
    return (int(m.group(1)) if m else 999, path.name.lower())


def make_checkerboard(w: int, h: int, cell: int = 12) -> Image.Image:
    y, x = np.indices((h, w))
    b = ((x // cell) + (y // cell)) % 2
    dark = np.array([20, 24, 36], dtype=np.uint8)
    light = np.array([34, 40, 56], dtype=np.uint8)
    return Image.fromarray(np.where(b[..., None] == 0, dark, light), mode="RGB").convert("RGBA")


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify RGBA layers and build a composite QA contact sheet.")
    parser.add_argument("--task-dir", required=True, help="Path to YYYYMMDD_HHMMSS task directory")
    parser.add_argument("--order", nargs="*", default=None, help="Optional explicit ordered filenames in layers/")
    args = parser.parse_args()

    task_dir = Path(args.task_dir).expanduser().resolve()
    layers_dir = task_dir / "layers"
    qa_dir = task_dir / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)

    exts = {".png", ".jpg", ".jpeg", ".webp"}
    if args.order:
        files = [layers_dir / name for name in args.order]
    else:
        files = sorted(
            [p for p in layers_dir.iterdir() if p.is_file() and p.suffix.lower() in exts],
            key=natural_layer_key,
        )

    if not files:
        raise SystemExit(f"No layer image files found in {layers_dir}")

    report = []
    imgs = []
    base_size = None

    for idx, f in enumerate(files):
        im = Image.open(f)
        arr = np.asarray(im)
        if base_size is None:
            base_size = im.size
        has_alpha = im.mode in ("RGBA", "LA")
        alpha0_pct = float((arr[..., -1] == 0).mean() * 100.0) if has_alpha else 0.0
        semi_pct = float(((arr[..., -1] > 0) & (arr[..., -1] < 255)).mean() * 100.0) if has_alpha else 0.0
        warn = None
        if idx > 0 and (not has_alpha or alpha0_pct < 1.0):
            warn = "Non-transparent foreground/midground layer! Re-extract with true RGBA transparency."
        report.append({
            "file": f.name,
            "size": list(im.size),
            "mode": im.mode,
            "alpha0_pct": round(alpha0_pct, 2),
            "semi_pct": round(semi_pct, 2),
            "warning": warn,
        })
        rgba = im.convert("RGBA")
        if rgba.size != base_size:
            rgba = rgba.resize(base_size, Image.LANCZOS)
        imgs.append(rgba)

    comp = imgs[0].copy()
    for layer in imgs[1:]:
        comp = Image.alpha_composite(comp, layer)
    comp.convert("RGB").save(qa_dir / "recomposited.png")

    # Build visual contact sheet
    aspect = base_size[0] / base_size[1]
    ch = 540
    cw = max(240, int(round(ch * aspect)))
    pad, hdr = 18, 44
    cols = len(imgs) + 1
    sheet = Image.new("RGB", (pad + cols * (cw + pad), pad + hdr + ch + pad), (12, 15, 24))
    draw = ImageDraw.Draw(sheet)
    chk = make_checkerboard(cw, ch, cell=12)

    for i, im in enumerate(imgs + [comp]):
        thumb = im.resize((cw, ch), Image.LANCZOS)
        shown = Image.alpha_composite(chk.copy(), thumb).convert("RGB") if 0 < i < len(imgs) else thumb.convert("RGB")
        x, y = pad + i * (cw + pad), pad + hdr
        sheet.paste(shown, (x, y))
        is_comp = i == len(imgs)
        draw.rectangle([x - 2, y - 2, x + cw + 1, y + ch + 1], outline=(245, 200, 75) if is_comp else (70, 84, 114), width=2)
        title = "Re-Composited" if is_comp else f"{files[i].stem} ({report[i]['mode']})"
        draw.text((x + 4, pad + 14), title, fill=(235, 242, 255))

    sheet_path = qa_dir / "qa_layers_composite.png"
    sheet.save(sheet_path)

    result = {
        "ok": all(r["warning"] is None for r in report),
        "base_size": list(base_size),
        "layers": report,
        "qa_sheet": str(sheet_path),
        "recomposited": str(qa_dir / "recomposited.png"),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
