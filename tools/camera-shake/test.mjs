// node test.mjs   (Node 18+; Python 3 on the PATH for the cross-check)
import { readFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { loadShake } from "./shake.mjs";

const here = new URL(".", import.meta.url);
const json = JSON.parse(readFileSync(new URL("shakes.json", here)));
let failed = 0;
const check = (ok, text) => { console.log(`${ok ? "PASS" : "FAIL"}  ${text}`); if (!ok) failed++; };
const names = Object.keys(json.shakes);
const deg = 180 / Math.PI;

// 1. A loop closes: the step across the join is no bigger than the biggest step inside it.
for (const n of names) {
  const s = loadShake(json, n), d = 1 / json.shakes[n].fps, L = s.loopSeconds;
  const step = (t) => { const a = s.sample(t), b = s.sample(t + d); return Math.hypot(a.rx - b.rx, a.ry - b.ry, a.rz - b.rz); };
  let inside = 0;
  for (let t = 0; t < L - d * 1.5; t += d) inside = Math.max(inside, step(t));
  const same = Math.abs(s.sample(0.37).rx - s.sample(0.37 + 3 * L).rx) < 1e-9;
  check(same && step(L - d) <= inside, `${n}: loops, ${(step(L - d) * deg).toFixed(3)}° across the join, up to ${(inside * deg).toFixed(3)}° inside`);
}

// 2. The flat version moves the picture the way a real camera would, seen through a 35 mm lens at 4 m.
{
  let worst = 0;
  const W = 1920, H = 1080, D = 4, f = (35 / 36) * W;
  for (const n of ["closeup", "wedding", "walk"]) {
    const s = loadShake(json, n, { strength: 0.6 });
    for (let t = 0; t < s.loopSeconds; t += 0.11) {
      const p = s.sample(t), m = s.flat(t);
      const [cx, sx, cy, sy, cz, sz] = [Math.cos(p.rx), Math.sin(p.rx), Math.cos(p.ry), Math.sin(p.ry), Math.cos(p.rz), Math.sin(p.rz)];
      const R = [[cy * cz, sx * sy * cz - cx * sz, cx * sy * cz + sx * sz], [cy * sz, sx * sy * sz + cx * cz, cx * sy * sz - sx * cz], [-sy, sx * cy, cx * cy]];
      for (const [a, b] of [[0, 0], [500, 250], [-500, 250]]) {                    // points on the picture, px from its centre
        const w = [(a / f) * D - p.x, (-b / f) * D - p.y, -D - p.z];             // the same points, from the camera
        const v = [0, 1, 2].map((c) => R[0][c] * w[0] + R[1][c] * w[1] + R[2][c] * w[2]);
        const c = Math.cos(m.roll), r = Math.sin(m.roll);
        worst = Math.max(worst, Math.hypot((f * v[0]) / -v[2] - (m.dx + m.zoom * (c * a - r * b)), (-f * v[1]) / -v[2] - (m.dy + m.zoom * (r * a + c * b))));
      }
    }
  }
  check(worst < 4, `flat stage follows a real 3D camera (move, turn and zoom), worst ${worst.toFixed(2)} px at 1080p`);
}

// 3. The enlarged stage always covers the frame.
for (const [n, size] of [["walk", {}], ["run", {}], ["closeup", { width: 1080, height: 1920 }]]) {
  const s = loadShake(json, n, size), W = size.width ?? 1920, H = size.height ?? 1080;
  let gap = Infinity;
  for (let t = 0; t < s.loopSeconds; t += 0.0131) {
    const [, dx, dy, roll, sc] = s.css(t).match(/translate\((.+)px, (.+)px\) rotate\((.+)rad\) scale\((.+)\)/).map(Number);
    for (const [cx, cy] of [[-W / 2, -H / 2], [W / 2, -H / 2], [W / 2, H / 2], [-W / 2, H / 2]]) {
      const X = cx - dx, Y = cy - dy, c = Math.cos(roll), r = Math.sin(roll);
      gap = Math.min(gap, W / 2 - Math.abs(c * X + r * Y) / sc, H / 2 - Math.abs(c * Y - r * X) / sc);
    }
  }
  check(gap >= 0, `${n} at ${W} x ${H}: no edge shows (overscan ${s.overscan}, ${gap.toFixed(1)} px to spare)`);
}

// 4. gain 0 is perfectly still, and two offsets differ.
{
  const a = loadShake(json, "closeup"), b = loadShake(json, "closeup", { offset: 5 });
  check(Object.values(a.sample(1, 0)).every((v) => v === 0 || Object.is(v, -0)), "gain 0 is still");
  check(Math.abs(a.sample(1).ry - b.sample(1).ry) > 1e-4, "an offset gives a different shake");
}

// 5. JavaScript and Python give the same numbers.
{
  const py = `import sys,json;sys.path.insert(0,sys.argv[1]);import shake
print(json.dumps([shake.sample(n,t,strength=.7,position=.3,speed=1.2,offset=.9) for n in shake.DATA for t in (0,.313,2.5,40.07)]))`;
  let r;
  for (const cmd of ["python3", "python"]) { r = spawnSync(cmd, ["-c", py, decodeURIComponent(here.pathname).replace(/^\/([A-Za-z]:)/, "$1")], { encoding: "utf8" }); if (r.status === 0) break; }
  if (r.status !== 0) console.log("SKIP  no Python found for the cross-check");
  else {
    const rows = JSON.parse(r.stdout); let worst = 0, i = 0;
    for (const n of names) for (const t of [0, 0.313, 2.5, 40.07]) {
      const j = loadShake(json, n, { strength: 0.7, position: 0.3, speed: 1.2, offset: 0.9 }).sample(t), p = rows[i++];
      for (const k in j) worst = Math.max(worst, Math.abs(j[k] - p[k]));
    }
    check(worst < 1e-9, `JavaScript and Python agree (worst difference ${worst.toExponential(1)})`);
  }
}
console.log(failed ? `\n${failed} failed` : "\nAll passed");
process.exit(failed ? 1 : 0);
