// Shared by the scripts: load a spec file and the DES engine in a sandbox.
import fs from 'node:fs'
import path from 'node:path'
import vm from 'node:vm'
import { fileURLToPath } from 'node:url'
const here = path.dirname(fileURLToPath(import.meta.url))
export function loadSpecFile(specPath) {
  const ctx = { console }
  ctx.globalThis = ctx
  vm.createContext(ctx)
  vm.runInContext(fs.readFileSync(path.join(here, '../runtime/des.js'), 'utf8'), ctx)
  let spec = null
  ctx.FactorySkill.define = (s) => { spec = s }
  vm.runInContext(fs.readFileSync(specPath, 'utf8'), ctx, { filename: specPath })
  if (!spec) throw new Error('the spec file must call FactorySkill.define({...})')
  const plan = ctx.FactorySkill.plan(spec)
  return { FS: ctx.FactorySkill, spec, plan }
}
