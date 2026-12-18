#!/usr/bin/env node
// node scripts/record.mjs <page.html> <out.mp4> [--secs 12] [--size 1920x1080] [--fps 30] [--query "a=1"]
//        [--schedule shots.json] [--frames dir] [--crf 16]
// Records a factory page frame by frame in film mode (?film=1): the page clock only moves when this
// script steps it, so every frame is complete however slow the machine is. A schedule is a JSON list
// of { "t": seconds, "js": "factory.select('wind')" } run when the film clock reaches t.
// With --frames the PNGs are kept and a restarted run resumes from the first missing frame.
import fs from 'node:fs'
import path from 'node:path'
import { spawn } from 'node:child_process'
import { pathToFileURL } from 'node:url'
const args = process.argv.slice(2)
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d }
const pos = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')))
const [page, out] = pos
if (!page || !out) { console.error('usage: node scripts/record.mjs <page.html> <out.mp4> [--secs s] [--size WxH] [--fps n] [--query q] [--schedule file]'); process.exit(2) }
const pw = await import(process.env.PLAYWRIGHT || 'playwright')
const [W, H] = opt('--size', '1920x1080').split('x').map(Number)
const FPS = Number(opt('--fps', 30)), SECS = Number(opt('--secs', 12))
const sched = opt('--schedule') ? JSON.parse(fs.readFileSync(opt('--schedule'), 'utf8')).sort((a, b) => a.t - b.t) : []
const FR = opt('--frames')
if (FR) fs.mkdirSync(FR, { recursive: true })
const browser = await pw.chromium.launch({ headless: true, args: ['--use-angle=metal', '--ignore-gpu-blocklist'] })
const p = await browser.newPage({ viewport: { width: W, height: H } })
p.on('pageerror', (e) => console.log('pageerror', e.message))
p.on('console', (m) => { if (m.type() === 'error') console.log('console', m.text().slice(0, 200)) })
const url = (page.startsWith('http') ? page : pathToFileURL(path.resolve(page)).href) + '?film=1' + (opt('--query') ? '&' + opt('--query') : '')
await p.goto(url, { timeout: 300000, waitUntil: 'commit' })
await p.waitForFunction(() => window.__film && window.__film.ready, null, { timeout: 300000 })
// warm shaders and shadow maps without advancing the clock
for (let i = 0; i < 3; i++) await p.evaluate(() => window.__film.step(0))
let ff = null
if (!FR) ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', 'pipe:0', '-c:v', 'libx264', '-preset', 'slow', '-crf', opt('--crf', '16'), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] })
const N = Math.round(SECS * FPS)
let si = 0
const t0 = Date.now()
for (let i = 0; i < N; i++) {
  const t = i / FPS
  while (si < sched.length && sched[si].t <= t + 1e-6) { await p.evaluate(sched[si].js); si++ }
  if (i > 0) await p.evaluate((dt) => window.__film.step(dt), 1 / FPS)
  const f = FR && `${FR}/f${String(i).padStart(5, '0')}.png`
  if (f && fs.existsSync(f)) continue
  const png = await p.screenshot({ type: 'png', timeout: 300000 })
  if (f) { fs.writeFileSync(f + '.tmp', png); fs.renameSync(f + '.tmp', f) }
  else if (!ff.stdin.write(png)) await new Promise((r) => ff.stdin.once('drain', r))
  if (i % 60 === 0) console.log(`frame ${i}/${N} ${((Date.now() - t0) / 1000).toFixed(0)} s`)
}
if (ff) { ff.stdin.end(); await new Promise((r) => ff.on('close', r)) }
else await new Promise((r) => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', `${FR}/f%05d.png`, '-c:v', 'libx264', '-preset', 'slow', '-crf', opt('--crf', '16'), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: 'inherit' }).on('close', r))
await browser.close()
console.log('wrote', out)
