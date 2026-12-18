#!/usr/bin/env node
// node scripts/build.mjs <spec.js> [out.html]
// Writes ONE self-contained HTML file: three.js, the runtime, the styles and
// the spec are all inlined, so the page opens from disk with no server and no
// network. Default output: <spec dir>/<spec id>.html
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { loadSpecFile } from './lib.mjs'

const here = path.dirname(fileURLToPath(import.meta.url))
const rootDir = path.join(here, '..')
const [specPath, outArg] = process.argv.slice(2)
if (!specPath) { console.error('usage: node scripts/build.mjs <spec.js> [out.html]'); process.exit(2) }
const specSrc = fs.readFileSync(specPath, 'utf8')
const { spec, plan } = loadSpecFile(path.resolve(specPath)) // validates the spec and sizes the line before writing anything
const out = outArg || path.join(path.dirname(specPath), `${spec.id || 'factory'}.html`)
const read = (p) => fs.readFileSync(path.join(rootDir, p), 'utf8')
const js = (s) => s.replace(/<\/script/gi, '<\\/script')
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
const desc = `${spec.prompt}: a live discrete event simulation of ${spec.title}, built with the Factory Skill.`
const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(spec.title)}</title>
<meta name="description" content="${esc(desc)}">
<meta name="generator" content="Factory Skill (MIT)">
<style>${read('runtime/hud.css')}</style>
</head>
<body>
<script>${js(read('vendor/three.bundle.js'))}</script>
<script>${js(read('runtime/des.js'))}</script>
<script>${js(read('runtime/look.js'))}</script>
<script>${js(read('runtime/kit.js'))}</script>
<script>${js(read('runtime/world.js'))}</script>
<script>${js(read('runtime/app.js'))}</script>
<script>
${js(specSrc)}
</script>
</body>
</html>
`
fs.writeFileSync(out, html)
console.log(`wrote ${out} (${(html.length / 1024).toFixed(0)} KB): ${plan.stations.length} stations, ${plan.stations.reduce((a, s) => a + s.servers, 0)} machines/slots, demand ${Math.round(plan.perDay)} ${spec.product?.unit || 'units'}/day`)
