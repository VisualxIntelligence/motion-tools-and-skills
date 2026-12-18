#!/usr/bin/env node
// node scripts/check.mjs <spec.js> [--days 5] [--release capacity|takt] [--seed 7] [--json]
// Runs the factory's discrete event simulation headless with the same engine
// the page uses and prints the sizing, the forecast and the bottleneck.
// Exit code 1 if the spec does not load or the model breaks.
import fs from 'node:fs'
import path from 'node:path'
import { loadSpecFile } from './lib.mjs'
import { fileURLToPath } from 'node:url'

const here = path.dirname(fileURLToPath(import.meta.url))
const args = process.argv.slice(2)
const file = args.find((a) => !a.startsWith('--'))
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d }
if (!file) { console.error('usage: node scripts/check.mjs <spec.js> [--days 5] [--release capacity|takt]'); process.exit(2) }

const { FS, spec, plan } = loadSpecFile(path.resolve(file))
const days = Number(opt('--days', 5))
const t0 = Date.now()
const res = FS.forecast(plan, {}, { days, release: opt('--release'), seed: opt('--seed') != null ? Number(opt('--seed')) : undefined })
const ms = Date.now() - t0
if (args.includes('--json')) { console.log(JSON.stringify({ plan: { perDay: plan.perDay, takt: plan.takt, daySec: plan.daySec }, res }, null, 2)); process.exit(0) }

const unit = spec.product?.unit || 'units'
const pad = (s, n) => String(s).padEnd(n)
const lpad = (s, n) => String(s).padStart(n)
console.log(`\n${spec.title}  ("${spec.prompt}")`)
console.log(`demand ${FS.fmt(plan.perDay)} ${unit}/day, ${plan.cal.shifts} x ${plan.cal.hoursPerShift} h, takt ${FS.fmt(plan.takt)} s per ${spec.product?.name || 'unit'}${plan.perToken > 1 ? `, 1 token = ${plan.perToken} ${unit}` : ''}, release ${opt('--release', plan.release)}\n`)
console.log(pad('station', 26) + lpad('ct s', 8) + lpad('batch', 6) + lpad('mach', 6) + lpad('cap/day', 10) + lpad('busy', 7) + lpad('down', 7) + lpad('block', 7) + lpad('starve', 7) + lpad('fails', 7))
for (const st of plan.stations) {
  const w = res.st[st.id]
  const cap = (st.servers * st.batch * st.A * plan.daySec / st.ct) * plan.perToken
  const pct = (v) => (v * 100).toFixed(0) + '%'
  console.log(pad((res.bottleneck === st.id ? '> ' : '  ') + st.name, 26) + lpad(FS.fmt(st.ct), 8) + lpad(st.batch, 6) + lpad(st.servers, 6) + lpad(FS.fmt(cap), 10) + lpad(pct(w.busy), 7) + lpad(pct(w.down), 7) + lpad(pct(w.blocked), 7) + lpad(pct(w.starved), 7) + lpad(res.failures[st.id], 7))
}
console.log(`\nsizing:`)
for (const st of plan.stations) console.log(`  ${pad(st.name, 24)} ${st.sizing}`)
const bn = plan.byId[res.bottleneck]
console.log(`\nforecast over ${days} production days: ${FS.fmt(res.perDay)} ${unit}/day (${((res.perDay / plan.perDay) * 100).toFixed(0)}% of target), scrap ${FS.fmt(res.scrapPerDay)}/day`)
console.log(`bottleneck: ${bn.name} (busy + down ${(res.st[bn.id].active * 100).toFixed(0)}%)   WIP at end ${res.wip} tokens   lead time ${FS.fmt(res.leadTime / 60)} min`)
console.log(`(${ms} ms)\n`)
