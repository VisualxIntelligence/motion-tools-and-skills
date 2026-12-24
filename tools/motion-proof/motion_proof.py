#!/usr/bin/env python3
"""Prove a code-made film's motion with numbers, then make a contact sheet to look at.

  python motion_proof.py loop.html --margin 60                  a loop
  python motion_proof.py film.html --no-loop --cuts 2.5,7.0     a film with hard cuts at those times

The page must draw any moment on request: window.renderAt(t), t in seconds (or name another with --call seek).
It may expose DUR and FPS; --dur and --fps override them. Writes film.mp4, sheet.png and report.json to --out.
Exit code: 0 all pass, 1 a check failed, 2 the page could not be rendered.
"""
import argparse, base64, json, math, pathlib, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw


class Page:
    """One browser tab holding the film, with its own live loop switched off."""

    def __init__(self, a):
        from playwright.sync_api import sync_playwright
        self.a, self.pw = a, sync_playwright().start()
        self.browser = self.pw.chromium.launch(args=a["flags"], **({"executable_path": a["chrome"]} if a["chrome"] else {}))
        self.page = self.browser.new_page(viewport={"width": a["w"], "height": a["h"]})
        self.page.add_init_script("window.requestAnimationFrame=()=>0;window.setInterval=()=>0;")
        self.page.goto(a["url"])
        try:
            self.page.wait_for_function(f"typeof window.{a['call']}==='function' && window.ready!==false", timeout=20000)
        except Exception:
            raise RuntimeError(f"the page has no window.{a['call']}(t), or never became ready (use --call to name another function)") from None
        self.page.evaluate("document.fonts.ready.then(()=>1)")

    def frame(self, t):
        # renderAt may return a data URL (tools/headless-render's contract); else one canvas is read; else a screenshot.
        url = self.page.evaluate("""async ([f, t]) => { const r = await window[f](t);
            if (typeof r === 'string' && r.startsWith('data:image/')) return r;
            const c = document.querySelectorAll('canvas');
            return c.length === 1 && document.body.innerText.trim() === '' ? c[0].toDataURL('image/png') : null; }""", [self.a["call"], t])
        return base64.b64decode(url.split(",", 1)[1]) if url else self.page.screenshot()

    def close(self):
        self.browser.close(); self.pw.stop()


def render(a, frames, out):
    p = Page(a)
    try:
        for i in frames:
            pathlib.Path(out, f"{i:05d}.png").write_bytes(p.frame(i / a["fps"]))
    finally:
        p.close()


def load(path, half=True):
    im = Image.open(path).convert("RGB")
    return np.asarray(im.reduce(2) if half else im, dtype=np.int16)


def measure(job):
    """Step from the frame before, and the box around everything that is not background."""
    prev, cur = (load(p) for p in job)
    d = np.abs(cur - prev)
    corners = np.stack([cur[0, 0], cur[0, -1], cur[-1, 0], cur[-1, -1]])
    ink = np.abs(cur - np.median(corners, axis=0)).max(axis=2) > 24
    box = None
    if ink.any():
        ys, xs = np.where(ink.any(axis=1))[0], np.where(ink.any(axis=0))[0]
        box = 2 * int(min(xs[0], ys[0], ink.shape[1] - 1 - xs[-1], ink.shape[0] - 1 - ys[-1]))
    return float(d.mean()), int(d.max()), box


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page")
    ap.add_argument("--out", default="proof")
    ap.add_argument("--call", default="renderAt")
    ap.add_argument("--dur", type=float); ap.add_argument("--fps", type=float)
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--freeze", type=float, default=0.4, help="longest still stretch allowed, seconds")
    ap.add_argument("--holds", default="", help="planned holds, e.g. 3.0-4.2,8-9.5")
    ap.add_argument("--pop", type=float, default=4.0, help="a step this many times the steps around it is a pop")
    ap.add_argument("--cuts", default="", help="times of planned hard cuts, e.g. 2.5,7.0")
    ap.add_argument("--margin", type=int, default=0, help="least distance from picture to frame edge, px (0 = skip)")
    ap.add_argument("--no-loop", action="store_true"); ap.add_argument("--no-video", action="store_true")
    ap.add_argument("--sheet-fps", type=float, default=4)
    ap.add_argument("--chrome", default=""); ap.add_argument("--flags", default="", help="extra browser flags, comma separated")
    o = ap.parse_args()
    w, h = map(int, o.size.split("x"))
    f, _, q = o.page.partition("?")
    url = o.page if "://" in o.page else pathlib.Path(f).resolve().as_uri() + ("?" + q if q else "")
    a = dict(url=url, call=o.call, w=w, h=h, chrome=o.chrome, flags=[x for x in o.flags.split(",") if x], fps=o.fps)
    out = pathlib.Path(o.out); out.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="proof-")); (tmp / "cold").mkdir()
    try:
        try:
            p = Page(a)
            dur, a["fps"] = o.dur or p.page.evaluate("window.DUR"), o.fps or p.page.evaluate("window.FPS") or 60
            p.close()
            if not dur: raise ValueError("no length: set window.DUR in the page or pass --dur")
            fps, n = a["fps"], round(dur * a["fps"])
            k = min(o.workers, n)
            cold = sorted({n // 3, 5 * n // 9, 4 * n // 5}); random.Random(1).shuffle(cold)
            with ProcessPoolExecutor(k) as ex:
                # Contiguous blocks, so state that leaks from one frame to the next shows up as it would in a real render.
                jobs = [ex.submit(render, a, range(n * i // k, n * (i + 1) // k), tmp) for i in range(k)]
                [j.result() for j in jobs]
                [j.result() for j in [ex.submit(render, a, [i], tmp / "cold") for i in cold]]
                P = [tmp / f"{i:05d}.png" for i in range(n)]
                M = list(ex.map(measure, [(P[i - 1], P[i]) for i in range(n)], chunksize=16))
        except Exception as e:
            print(f"ERROR could not render: {str(e).splitlines()[0]}", file=sys.stderr); return 2

        step = [m[0] for m in M]                     # step[i] is frame i-1 to i; step[0] is last frame to first
        holds = [tuple(map(float, x.split("-"))) for x in o.holds.split(",") if x]
        cuts = {round(float(x) * fps) for x in o.cuts.split(",") if x}
        rows = []
        def row(ok, name, value, note=""): rows.append(dict(result="PASS" if ok else "FAIL", check=name, value=value, note=note))

        run = best = at = 0
        for i in range(1, n):
            still = M[i][1] <= 6 and not any(s <= i / fps <= e for s, e in holds)
            run = run + 1 if still else 0
            if run > best: best, at = run, i
        row(best / fps <= o.freeze, "longest freeze, s", round(best / fps, 2), f"ends at {at / fps:.2f} s" if best else "")

        floor = max(0.15, float(np.median(step[1:])) * 0.5)
        # Against the median of the steps around it: a one-frame glitch makes two big steps (there and back) and still stands out.
        near = lambda i: [step[j] for j in range(max(1, i - 3), min(n, i + 4)) if j != i]
        pops = [(step[i] / max(float(np.median(near(i))), floor), i) for i in range(1, n) if not cuts & {i - 1, i, i + 1}] if n > 4 else []
        r, i = max(pops, default=(0, 0))
        row(r < o.pop, "worst pop, times the steps around it", round(r, 1), f"frame {i}, {i / fps:.2f} s")
        i = max(range(1, n), key=step.__getitem__)
        rows.append(dict(result="LOOK", check="biggest step", value=round(step[i], 2), note=f"frame {i}, {i / fps:.2f} s"))

        empty = [i for i, m in enumerate(M) if m[2] is None]
        row(not empty, "empty frames", len(empty), f"first at {empty[0] / fps:.2f} s" if empty else "")
        if o.margin:
            v, i = min(((m[2], i) for i, m in enumerate(M) if m[2] is not None), default=(0, 0))
            row(v >= o.margin, "picture to frame edge, px", v, f"frame {i}, {i / fps:.2f} s")
        if not o.no_loop:
            side = max(step[1], step[n - 1])
            row(step[0] <= 1.5 * side + 0.15, "seam, last frame to first", round(step[0], 2), f"steps beside it: {side:.2f}")
        diff = {i: int(np.abs(load(P[i], False) - load(tmp / "cold" / P[i].name, False)).max()) for i in cold}
        bad = max(diff, key=diff.get)
        row(diff[bad] == 0, "drawn cold vs in order, max pixel difference", diff[bad], f"frames {sorted(cold)}")

        if not o.no_video:                           # -nostdin: without it ffmpeg can wait for a keyboard when an agent runs it
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", str(fps), "-i", str(tmp / "%05d.png"), "-vf",
                            "scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(out / "film.mp4")], check=True)
        pick = [min(n - 1, round(i * fps / o.sheet_fps)) for i in range(max(1, math.ceil(dur * o.sheet_fps)))]
        tw, cols = 384, 6
        th = round(tw * h / w)
        sheet = Image.new("RGB", (cols * tw, math.ceil(len(pick) / cols) * (th + 22)), "white")
        for j, i in enumerate(pick):
            x, y = j % cols * tw, j // cols * (th + 22)
            sheet.paste(Image.open(P[i]).convert("RGB").resize((tw, th)), (x, y))
            ImageDraw.Draw(sheet).text((x + 6, y + th + 5), f"{i / fps:.2f} s  frame {i}", fill="black")
        sheet.save(out / "sheet.png")
        (out / "report.json").write_text(json.dumps(dict(page=o.page, frames=n, fps=fps, checks=rows), indent=1))
        for r in rows: print(f"{r['result']}  {r['check']:<46}{r['value']!s:<8}{r['note']}")
        print(f"\nNow look at {out / 'sheet.png'}: numbers miss gaps, bad shapes and ugly poses.")
        return int(any(r["result"] == "FAIL" for r in rows))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
