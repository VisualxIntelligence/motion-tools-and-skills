// "a bakery that bakes 10,000 croissants an hour"
// Industrial laminated dough line. One token = one baking tray of 40 croissants.
// Times are typical for butter croissants: 90 min proof at 27 C, 18 min bake at 180 C, 30 min cooling.
FactorySkill.define({
  id: 'croissant-bakery',
  prompt: 'a bakery that bakes 10,000 croissants an hour',
  title: 'Croissant bakery',
  product: { name: 'croissant', unit: 'croissants', perToken: 40 },
  demand: { perHour: 10000 },
  calendar: { shifts: 2, hoursPerShift: 8, startHour: 4 },
  sizing: { targetUtil: 0.85 },
  release: 'capacity',
  seed: 5,
  stations: [
    { id: 'mix', name: 'Spiral dough mixers', machine: 'mixer', ct: 660, cv: 0.05, batch: 24, buffer: 60, mtbf: 20 * 3600, mttr: 20 * 60, stage: 'dough', input: 'flour', note: '60 kg dough per batch: 6 min mix, 5 min load and tip' },
    { id: 'laminate', name: 'Laminator', machine: 'rollers', variant: 'laminator', ct: 11.5, cv: 0.03, buffer: 30, mtbf: 8 * 3600, mttr: 15 * 60, stage: 'sheet', length: 6, web: '#f1dfae', note: 'butter sheet folded in, 27 layers' },
    { id: 'makeup', name: 'Cut + curl make-up line', machine: 'rollers', variant: 'slitter', ct: 11, cv: 0.04, buffer: 12, mtbf: 6 * 3600, mttr: 12 * 60, stage: 'raw', length: 5, web: '#f1dfae', note: 'triangles cut and curled, 40 per tray' },
    { id: 'proof', name: 'Proofer', machine: 'oven', variant: 'proofer', ct: 5400, cv: 0.02, perMachine: 120, buffer: 20, stage: 'proofed', note: '90 min at 27 C, 80 % RH; each chamber holds 120 trays' },
    { id: 'bake', name: 'Tunnel oven', machine: 'tunnel', ct: 1080, cv: 0.01, perMachine: 90, buffer: 12, mtbf: 40 * 3600, mttr: 45 * 60, stage: 'baked', length: 14, note: '18 min at 180 C, 90 trays on the belt at once' },
    { id: 'cool', name: 'Spiral cooler', machine: 'spiral', ct: 1800, cv: 0.01, perMachine: 150, buffer: 12, stage: 'baked', note: '30 min ambient cooling, 150 trays in the spiral' },
    { id: 'inspect', name: 'Vision check', machine: 'vision', ct: 7, cv: 0.05, buffer: 12, yield: 0.99, stage: 'baked' },
    { id: 'pack', name: 'Flow wrap + case', machine: 'packer', ct: 12, cv: 0.06, buffer: 16, mtbf: 5 * 3600, mttr: 10 * 60, stage: 'cased' },
  ],
  stages: {
    flour: { shape: 'bag', color: '#efe7d6' },
    dough: { shape: 'dough', color: '#f0dfb4' },
    sheet: { shape: 'sheet', color: '#f1dfae' },
    raw: { shape: 'tray', item: 'croissant', color: '#f1d9a2' },
    proofed: { shape: 'tray', item: 'croissant', color: '#ecc983', scale: 1.05 },
    baked: { shape: 'tray', item: 'croissant', color: '#c9822f' },
    cased: { shape: 'box', color: '#c49a63' },
  },
})
