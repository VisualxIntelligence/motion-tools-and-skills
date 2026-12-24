#!/usr/bin/env python3
"""Break the example loop one way at a time and check that motion_proof.py catches each break."""
import json, pathlib, subprocess, sys, tempfile
here = pathlib.Path(__file__).parent
CASES = {"": None, "freeze": "longest freeze", "pop": "worst pop", "empty": "empty frames",
         "margin": "picture to frame edge", "seam": "seam", "leak": "drawn cold"}
bad = 0
for fault, want in CASES.items():
    out = tempfile.mkdtemp()
    r = subprocess.run([sys.executable, here / "motion_proof.py", f"{here / 'example/loop.html'}?still&fault={fault}", "--margin", "60",
                        "--no-video", "--fps", "60", "--out", out, *sys.argv[1:]], capture_output=True, text=True)
    failed = [c["check"] for c in json.loads(pathlib.Path(out, "report.json").read_text())["checks"] if c["result"] == "FAIL"] if r.returncode < 2 else [r.stderr]
    ok = not failed if want is None else any(f.startswith(want) for f in failed)
    bad += not ok
    print("ok  " if ok else "MISS", f"{fault or 'clean':<8}", "failed:", failed or "nothing")
sys.exit(bool(bad))
