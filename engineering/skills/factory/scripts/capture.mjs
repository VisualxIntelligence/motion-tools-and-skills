#!/usr/bin/env node
// node scripts/capture.mjs <page.html> <out.png> [--size 1600x900] [--wait 9] [--eval "js"] [--query "a=1&b=2"]
// Opens the page in headless Chrome with the GPU on, waits, optionally runs
// some JS, saves a screenshot and prints every console error. Exit 1 on errors.
// Needs Playwright: `npm i -g playwright && npx playwright install chromium`,
// or set PLAYWRIGHT=/path/to/playwright/index.mjs
import path from 'node:path'
import { pathToFileURL } from 'node:url'
const args = process.argv.slice(2)
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d }
const [page, out] = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')))
if (!page || !out) { console.error('usage: node scripts/capture.mjs <page.html> <out.png> [--size WxH] [--until app_seconds] [--wait s] [--eval js] [--query q]'); process.exit(2) }
let pw
try { pw = await import(process.env.PLAYWRIGHT || 'playwright') } catch { console.error('Playwright not found: npm i -g playwright, or set PLAYWRIGHT=/path/to/playwright/index.mjs'); process.exit(2) }
const [W, H] = opt('--size', '1600x900').split('x').map(Number)
const browser = await pw.chromium.launch({ headless: true, args: ['--use-angle=metal', '--ignore-gpu-blocklist', '--enable-gpu-rasterization'] })
const p = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: Number(opt('--dpr', 1)) })
const errors = []
p.on('pageerror', (e) => errors.push('pageerror: ' + e.message))
p.on('console', (m) => { if (m.type() === 'error') errors.push('console: ' + m.text()) })
const url = (page.startsWith('http') ? page : pathToFileURL(path.resolve(page)).href) + (opt('--query') ? '?' + opt('--query') : '')
await p.goto(url, { timeout: 240000, waitUntil: 'commit' })
await p.waitForFunction((n) => window.factory && window.factory.t > n, Number(opt('--until', 2)), { timeout: 240000, polling: 250 })
await p.waitForTimeout(Number(opt('--wait', 1)) * 1000)
if (opt('--eval')) { await p.evaluate(opt('--eval')); await p.waitForTimeout(Number(opt('--after', 3)) * 1000) }
await p.screenshot({ path: out })
await browser.close()
for (const e of errors) console.log(e)
console.log(errors.length ? `${errors.length} error(s)` : 'no console errors', '->', out)
process.exit(errors.length ? 1 : 0)
