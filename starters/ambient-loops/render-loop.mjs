#!/usr/bin/env node
// Render one ambient scene to a seamless, frame-exact MP4 loop.
//
//   node --experimental-strip-types render-loop.mjs <scene> [options]
//
//   <scene>            a scene function name (departureBoardSvg) or a path to an .svg file
//   --size 1920x1080   output size; the scene is cropped to fill it (xMidYMid slice), so 1080x1920 works too
//   --fps 30           frames per second
//   --seconds 20       loop length
//   --fade 2           seconds blended across the seam so the end runs into the start (0 = a straight cut)
//   --start 37         scene time, in seconds, of the first frame (pick a good-looking phase)
//   --crf 16           x264 quality
//   --out loop.mp4     output file
//   --list             print the scene names and exit
//
// How it works: the scenes animate only with CSS @keyframes. Every animation is paused and its
// currentTime set from the frame number, so each frame is a pure function of time and two renders
// are identical. The page never runs on the wall clock.
//
// Needs Node 22+ (type stripping for the .ts scenes), ffmpeg, and Chrome or Chromium:
// set CHROME=/path/to/chrome if it is not found. `npm install` here adds playwright-core.

import { spawn } from 'node:child_process'
import { readdirSync, readFileSync, existsSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url))

function parseArgs(argv) {
  const opts = { size: '1920x1080', fps: 30, seconds: 20, fade: 2, start: 0, crf: 16, out: 'loop.mp4' }
  const rest = []
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i]
    if (a === '--list') opts.list = true
    else if (a.startsWith('--')) opts[a.slice(2)] = argv[++i]
    else rest.push(a)
  }
  opts.scene = rest[0]
  for (const k of ['fps', 'seconds', 'fade', 'start', 'crf']) opts[k] = Number(opts[k])
  const [w, h] = String(opts.size).split('x').map(Number)
  Object.assign(opts, { width: w, height: h })
  if (!(w > 0 && h > 0 && w % 2 === 0 && h % 2 === 0)) throw new Error(`--size must be even WxH, got ${opts.size}`)
  if (!(opts.fade >= 0 && opts.fade < opts.seconds)) throw new Error('--fade must be at least 0 and shorter than --seconds')
  return opts
}

async function sceneFunctions() {
  const found = {}
  const dir = join(here, 'scenes')
  for (const file of readdirSync(dir).filter((f) => f.endsWith('.ts')).sort()) {
    const mod = await import(pathToFileURL(join(dir, file)).href)
    for (const [name, fn] of Object.entries(mod)) if (typeof fn === 'function' && name.endsWith('Svg')) found[name] = { fn, file }
  }
  return found
}

async function loadSvg(scene) {
  if (scene.endsWith('.svg')) return readFileSync(resolve(scene), 'utf8')
  const all = await sceneFunctions()
  if (!all[scene]) throw new Error(`no scene "${scene}"; try --list`)
  return all[scene].fn()
}

function chromePath() {
  const candidates = [
    process.env.CHROME,
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  ]
  return candidates.find((p) => p && existsSync(p))
}

function ffmpegArgs(o) {
  const total = o.seconds + o.fade
  const input = ['-f', 'image2pipe', '-framerate', String(o.fps), '-c:v', 'png', '-i', '-']
  const enc = ['-c:v', 'libx264', '-preset', 'slow', '-crf', String(o.crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-y', o.out]
  if (o.fade === 0) return [...input, '-frames:v', String(Math.round(o.seconds * o.fps)), ...enc]
  // Frames [seconds, seconds+fade) are blended over frames [0, fade): at the seam the picture
  // continues from the last frame into the first with no jump.
  const F = o.fade
  const filter =
    `[0:v]split=3[a][b][c];` +
    `[a]trim=start=0:end=${F},setpts=PTS-STARTPTS[head];` +
    `[b]trim=start=${o.seconds}:end=${total},setpts=PTS-STARTPTS[tail];` +
    `[c]trim=start=${F}:end=${o.seconds},setpts=PTS-STARTPTS[body];` +
    `[head][tail]blend=all_expr='A*(T/${F})+B*(1-T/${F})'[seam];` +
    `[seam][body]concat=n=2:v=1:a=0[v]`
  return [...input, '-filter_complex', filter, '-map', '[v]', ...enc]
}

async function main() {
  const o = parseArgs(process.argv.slice(2))
  if (o.list) {
    const all = await sceneFunctions()
    for (const [name, { file }] of Object.entries(all)) console.log(`${name.padEnd(22)} scenes/${file}`)
    return
  }
  if (!o.scene) throw new Error('name a scene (see --list) or an .svg file')
  const svg = await loadSvg(o.scene)

  const { chromium } = await import('playwright-core')
  const executablePath = chromePath()
  if (!executablePath) throw new Error('Chrome not found; set CHROME=/path/to/chrome')
  const browser = await chromium.launch({ executablePath, args: ['--force-color-profile=srgb', '--hide-scrollbars'] })
  const page = await browser.newPage({ viewport: { width: o.width, height: o.height }, deviceScaleFactor: 1, reducedMotion: 'no-preference' })
  await page.setContent(
    `<!doctype html><html><head><style>html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#000}` +
    `svg{display:block;width:100vw;height:100vh}</style></head><body>${svg}</body></html>`,
  )
  // Force-fill the frame whatever the scene's own sizing says.
  await page.evaluate(() => {
    const s = document.querySelector('svg')
    s.setAttribute('preserveAspectRatio', 'xMidYMid slice')
    s.setAttribute('width', '100%'); s.setAttribute('height', '100%')
  })

  const ff = spawn('ffmpeg', ['-loglevel', 'error', ...ffmpegArgs(o)], { stdio: ['pipe', 'inherit', 'inherit'] })
  const done = new Promise((res, rej) => ff.on('close', (c) => (c === 0 ? res() : rej(new Error(`ffmpeg exited ${c}`)))))

  const frames = Math.round((o.seconds + o.fade) * o.fps)
  for (let f = 0; f < frames; f++) {
    const ms = (o.start + f / o.fps) * 1000
    const count = await page.evaluate((t) => {
      const list = document.getAnimations()
      for (const a of list) { a.pause(); a.currentTime = t }
      return list.length
    }, ms)
    if (f === 0) console.error(`${o.scene}: ${count} animations, ${frames} frames at ${o.width}x${o.height}`)
    const png = await page.screenshot({ type: 'png', animations: 'allow' })
    if (!ff.stdin.write(png)) await new Promise((r) => ff.stdin.once('drain', r))
  }
  ff.stdin.end()
  await done
  await browser.close()
  console.error(`wrote ${o.out} (${o.seconds}s loop${o.fade ? `, ${o.fade}s seam blend` : ''})`)
}

main().catch((e) => { console.error(e.message); process.exit(1) })
