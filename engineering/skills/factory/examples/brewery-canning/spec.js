// "a craft brewery canning 6,000 cans an hour"
// The canning hall, from bright beer tanks to pallets. Fermentation upstream is out of scope.
// One token = one case of 24 x 355 ml cans.
FactorySkill.define({
  id: 'brewery-canning',
  prompt: 'a craft brewery canning 6,000 cans an hour',
  title: 'Brewery canning hall',
  product: { name: 'can', unit: 'cans', perToken: 24 },
  demand: { perHour: 6000 },
  calendar: { shifts: 2, hoursPerShift: 8, startHour: 6 },
  sizing: { targetUtil: 0.85 },
  release: 'capacity',
  seed: 4,
  stations: [
    { id: 'depal', name: 'Can depalletizer', machine: 'robot', ct: 9.5, cv: 0.08, buffer: 12, mtbf: 10 * 3600, mttr: 10 * 60, stage: 'empty', input: 'canpallet' },
    { id: 'rinse', name: 'Twist rinser', machine: 'tunnel', variant: 'washer', ct: 30, cv: 0.02, perMachine: 6, buffer: 12, stage: 'empty', length: 4 },
    { id: 'tank', name: 'Bright beer tanks', machine: 'tank', ct: 9.2, cv: 0.02, buffer: 12, stage: 'empty', input: 'beer', radius: 1.2, height: 3.6, note: 'beer side of the filler: 4 x 60 hl bright tanks' },
    { id: 'fill', name: 'Filler + seamer', machine: 'filler', ct: 13.4, cv: 0.06, buffer: 14, after: ['rinse', 'tank'], mtbf: 3 * 3600, mttr: 12 * 60, stage: 'full', note: '24 valve rotary filler, 6,500 cans/h nominal' },
    { id: 'past', name: 'Tunnel pasteurizer', machine: 'tunnel', variant: 'pasteurizer', ct: 1200, cv: 0.01, perMachine: 110, buffer: 14, stage: 'full', length: 12, note: '20 min, 15 PU' },
    { id: 'code', name: 'Date coder + check', machine: 'vision', ct: 9, cv: 0.04, buffer: 12, yield: 0.995, stage: 'full' },
    { id: 'pack', name: 'Six pack + case packer', machine: 'packer', ct: 12.6, cv: 0.06, buffer: 14, mtbf: 4 * 3600, mttr: 10 * 60, stage: 'case' },
    { id: 'pal', name: 'Robot palletizer', machine: 'robot', ct: 10.5, cv: 0.05, buffer: 12, stage: 'case' },
  ],
  stages: {
    canpallet: { shape: 'crate', color: '#c9cdd1' },
    beer: { shape: 'puck', color: '#d9a43a' },
    empty: { shape: 'sixpack', color: '#c9cdd1' },
    full: { shape: 'sixpack', color: '#2e7d83' },
    case: { shape: 'box', color: '#c49a63' },
  },
})
