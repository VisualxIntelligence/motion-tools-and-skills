// Recorded camera shake for the web: three.js cameras, and flat HTML, SVG or canvas stages.
// Time-pure: the same t always gives the same shake, so it is safe in renderAt(t), seek(t) and GSAP onUpdate.
//
//   import { loadShake } from "./shake.mjs";
//   const shake = loadShake(await (await fetch("shakes.json")).json(), "closeup", { strength: 0.6 });
//   shake.three(camera, t);                       // camera is a child of the group that carries the move
//   stage.style.transform = shake.css(t);         // a 1920 x 1080 stage, already enlarged to hide its edges
//
// No dependencies. Data: shakes.json (CC0, see LICENSE-DATA.md). Code: MIT.
const AXES = ["x", "y", "z", "rx", "ry", "rz"];
const mod = (i, n) => ((i % n) + n) % n;

// Periodic Catmull-Rom through the recorded frames; the last frame repeats the first.
function at(v, f) {
  const n = v.length - 1, i = Math.floor(f), u = f - i;
  const [a, b, c, d] = [-1, 0, 1, 2].map((k) => v[mod(i + k, n)]);
  return b + 0.5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)));
}

export function loadShake(json, name, opts = {}) {
  const s = json.shakes[name];
  if (!s) throw new Error(`No shake called "${name}". Choose from: ${Object.keys(json.shakes).join(", ")}`);
  const { strength = 1, position = strength, speed = 1, offset = 0, centre = true } = opts;
  const { width = 1920, height = 1080, lens = 35, distance = 4 } = opts; // for css(): lens on a 36 mm sensor, metres to the picture
  const ch = [...(s.pos ?? [null, null, null]), ...s.rot];
  const mean = ch.map((v) => (v && centre ? v.slice(0, -1).reduce((p, q) => p + q, 0) / (v.length - 1) : 0));

  // Metres and radians in the camera's own axes: x right, y up, z backwards.
  // gain (0 to 1) fades the shake in or out.
  const sample = (t, gain = 1) => {
    const f = (t * speed + offset) * s.fps;
    return Object.fromEntries(AXES.map((k, i) => [k, ch[i] ? (at(ch[i], f) - mean[i]) * (i < 3 ? position : strength) * gain : 0]));
  };

  const px = (lens / 36) * width;
  const flat = (t, gain) => {
    const p = sample(t, gain);
    return {
      dx: px * (Math.tan(p.ry) - p.x / distance),  // aim left or step left: the picture slides right
      dy: px * (Math.tan(p.rx) + p.y / distance),  // aim up or step up: the picture slides down
      roll: p.rz,                                   // lean left: the picture turns clockwise
      zoom: distance / Math.max(0.1, distance + p.z),
    };
  };

  // How much bigger the stage must be so that no edge shows at any moment of the loop.
  let over = 1;
  const steps = (s.frames - 1) * 4;
  for (let i = 0; i < steps; i++) {
    const m = flat(i / (s.fps * 4 * speed)), c = Math.cos(m.roll), r = Math.sin(m.roll);
    for (const [cx, cy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      const X = (cx * width) / 2 - m.dx, Y = (cy * height) / 2 - m.dy;
      over = Math.max(over, Math.abs(c * X + r * Y) / m.zoom / (width / 2), Math.abs(c * Y - r * X) / m.zoom / (height / 2));
    }
  }
  over = Math.ceil(over * 1000 + 1) / 1000;

  return {
    name, loopSeconds: (s.frames - 1) / s.fps / speed, overscan: over, sample, flat,
    three(camera, t, gain) {
      const p = sample(t, gain);
      camera.position.set(p.x, p.y, p.z);
      camera.rotation.set(p.rx, p.ry, p.rz, "ZYX"); // three.js names the order the other way round from Blender's XYZ
    },
    // transform-origin must be the centre of the stage (the CSS default).
    css(t, gain) {
      const m = flat(t, gain);
      return `translate(${m.dx.toFixed(3)}px, ${m.dy.toFixed(3)}px) rotate(${m.roll.toFixed(6)}rad) scale(${(m.zoom * over).toFixed(6)})`;
    },
  };
}
