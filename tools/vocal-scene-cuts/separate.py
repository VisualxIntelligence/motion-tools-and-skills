#!/usr/bin/env python
# Ported from Minimax-H3-lipsync-mv (Apache-2.0, Copyright 2026 YUZUKI): app/services/audio.py
# (_DEMUCS_SCRIPT, separate_vocals), by way of animede/h3-creator-studio @ 8105cfd,
# studio/mvtools/separate.py (Apache-2.0, Copyright 2026 YUZUKI).
# Upstream changes: made a standalone script; also writes the accompaniment; progress lines; one JSON line as the result;
# exit code 1 on failure.
# Changes in this copy (motion-tools-and-skills, 29 Nov 2026): comments, docstrings, help text and messages translated
# from Japanese to English; the install hint names pip instead of the studio's setup. The processing is unchanged.
# SPDX-License-Identifier: Apache-2.0
"""Split a song into vocal and accompaniment with Demucs (htdemucs).

Standalone: imports nothing from the studio. Run it with a Python that has demucs, torch and soundfile installed.

  python separate.py <input_audio> <out_dir> [--device auto|cpu|cuda] [--model htdemucs]

The input is expected to be a 44.1 kHz stereo WAV (convert with ffmpeg first). Writes vocals.wav and
accompaniment.wav (the sum of every stem except the vocal) to out_dir as PCM_16. Progress goes to stderr one line at a
time as "progress done/total", and finally exactly one JSON line goes to stdout:
  {"vocals": "...", "accompaniment": "...", "seconds": 41.2, "device": "cpu"}
On failure, the reason is on the last line of stderr ("error: ...") and the exit code is 1.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
import traceback
import warnings
from pathlib import Path

DEFAULT_MODEL = "htdemucs"
OVERLAP = 0.25            # same as lipsync-mv (split=True, overlap=0.25)


class UserError(Exception):
    """A failure whose cause the user can understand (no traceback, just the reason on stderr)."""


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def pick_device(want: str, torch) -> str:
    cuda = bool(torch.cuda.is_available())
    if want == "cuda" and not cuda:
        log("warning: CUDA isn't available, so running on the CPU (this torch may be a CPU build)")
    return "cuda" if cuda and want in ("auto", "cuda") else "cpu"


def load_audio(path: Path, samplerate: int):
    """A float32 tensor of shape (2, frames). Mono is duplicated to 2 channels; with 3 or more channels the first 2 are used."""
    import numpy as np
    import soundfile as sf
    import torch
    try:
        data, sr = sf.read(str(path), dtype="float32", always_2d=True)       # (frames, channels)
    except Exception as e:  # noqa: BLE001
        raise UserError(f"can't read the audio (convert it to a 44.1 kHz WAV first): {e}") from e
    if data.shape[1] == 1:
        data = np.repeat(data, 2, axis=1)
    elif data.shape[1] > 2:
        data = data[:, :2]
    wav = torch.from_numpy(np.ascontiguousarray(data.T))
    if sr != samplerate:                                                     # the studio passes 44.1 kHz; a safety net for standalone use
        import julius
        wav = julius.resample_frac(wav, sr, samplerate)
    return wav


def write_wav(path: Path, stem, samplerate: int) -> None:
    """Write a (channels, frames) tensor to a PCM_16 WAV. Replaces the file only when fully written (a stop midway leaves no broken file)."""
    import numpy as np
    import soundfile as sf
    data = stem.detach().cpu().numpy().T
    peak = float(np.abs(data).max()) if data.size else 0.0
    data = data / max(1.01 * peak, 1.0)                  # scale the whole stem down only when it exceeds 1.0 (same as Demucs clip_mode=rescale)
    tmp = path.with_name(path.name + ".part")
    sf.write(str(tmp), data, samplerate, subtype="PCM_16", format="WAV")
    os.replace(tmp, path)


def load_model(name: str):
    """Load the Demucs model. The first weight download's progress bar rewrites itself with \\r, which doesn't suit line-based
    stderr, so it is turned off (torch still prints one "Downloading: ..." line when the download starts)."""
    import torch
    from demucs.pretrained import get_model
    original = torch.hub.load_state_dict_from_url
    torch.hub.load_state_dict_from_url = lambda *a, **kw: original(*a, **{**kw, "progress": False})
    try:
        return get_model(name)
    finally:
        torch.hub.load_state_dict_from_url = original


def report_progress_by_line() -> bool:
    """Replace the tqdm bar (rewritten with \\r) that demucs's chunked processing uses with one "progress done/total" line per chunk."""
    try:
        import demucs.apply as da
    except ImportError:
        return False

    class _Lines:
        @staticmethod
        def tqdm(iterable, **_kw):
            items = list(iterable)
            total = len(items)
            log(f"progress 0/{total}")
            for done, item in enumerate(items, start=1):
                yield item                               # when the caller asks for the next item, this one has finished
                log(f"progress {done}/{total}")

    if not hasattr(da, "tqdm"):
        return False
    da.tqdm = _Lines
    return True


def separate(src: Path, out_dir: Path, device: str = "auto", model_name: str = DEFAULT_MODEL) -> dict:
    t0 = time.monotonic()
    if not src.is_file():
        raise UserError(f"the input audio doesn't exist: {src}")
    try:
        import torch
        from demucs.apply import apply_model
    except ImportError as e:
        raise UserError(f"a required package is missing ({e.name}): install Demucs and torch into this Python "
                        "(pip install demucs soundfile)") from e
    dev = pick_device(device, torch)
    log(f"device: {dev}")
    log(f"model: loading {model_name} (the first run downloads the weights)")
    try:
        model = load_model(model_name)
    except Exception as e:  # noqa: BLE001
        raise UserError(f"can't load the Demucs model {model_name} (the first run needs the network): {e}") from e
    model.to(dev).eval()
    sr = int(model.samplerate)
    names = list(model.sources)
    if "vocals" not in names:
        raise UserError(f"this model has no vocal stem: {names}")

    wav = load_audio(src, sr)
    log(f"audio: {wav.shape[1] / sr:.1f} s")
    wav = wav.to(dev)
    ref = wav.mean(0)                                        # the mono mix: the reference for Demucs's standard normalisation (mean 0, std 1)
    mean, std = ref.mean(), ref.std() + 1e-8
    x = (wav - mean) / std
    progress = report_progress_by_line()
    random.seed(0)                                           # fix the shift's random numbers (apply_model shifts=1) so the same input gives the same result
    log("separating")
    with torch.no_grad():
        sources = apply_model(model, x[None], device=dev, split=True, overlap=OVERLAP, progress=progress)[0]
    sources = sources * std + mean
    vocals = sources[names.index("vocals")]
    accompaniment = sum(s for n, s in zip(names, sources) if n != "vocals")

    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    vocals_path, accompaniment_path = out_dir / "vocals.wav", out_dir / "accompaniment.wav"
    write_wav(vocals_path, vocals, sr)
    write_wav(accompaniment_path, accompaniment, sr)
    return {"vocals": str(vocals_path), "accompaniment": str(accompaniment_path),
            "seconds": round(time.monotonic() - t0, 1), "device": dev}


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError):
            pass
    p = argparse.ArgumentParser(description="Split vocal and accompaniment with Demucs (one JSON line on stdout)")
    p.add_argument("input", help="the input audio (a 44.1 kHz stereo WAV is expected)")
    p.add_argument("out_dir", help="folder to write vocals.wav and accompaniment.wav into")
    p.add_argument("--device", default="auto", choices=("auto", "cpu", "cuda"))
    p.add_argument("--model", default=DEFAULT_MODEL, help="Demucs model name (default htdemucs)")
    args = p.parse_args(argv)
    warnings.filterwarnings("ignore")
    real_stdout, sys.stdout = sys.stdout, sys.stderr         # while working, send stdout to stderr so library prints never mix into the result line
    try:
        result = separate(Path(args.input), Path(args.out_dir), args.device, args.model)
    except UserError as e:
        log(f"error: {e}")
        return 1
    except KeyboardInterrupt:
        log("error: interrupted")
        return 130
    except Exception as e:  # noqa: BLE001
        traceback.print_exc(file=sys.stderr)
        log(f"error: {type(e).__name__}: {e}")
        return 1
    finally:
        sys.stdout = real_stdout
    print(json.dumps(result, ensure_ascii=True), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
