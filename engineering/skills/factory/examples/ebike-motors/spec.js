// "a line that makes 2,000 e-bike motors a day"
// 250 W rear hub motor (BLDC, 51 slot stator, 46 magnet outer rotor, cast aluminium shell).
// Cycle times are typical published figures for this class of line; see the notes per station.
FactorySkill.define({
  id: 'ebike-motors',
  prompt: 'a line that makes 2,000 e-bike motors a day',
  title: 'E-bike hub motor line',
  product: { name: 'motor', unit: 'motors', perToken: 1 },
  demand: { perDay: 2000 },
  calendar: { shifts: 2, hoursPerShift: 8, startHour: 6 },
  sizing: { targetUtil: 0.85 },
  release: 'capacity',
  seed: 11,
  stations: [
    // stator branch
    { id: 'stamp', name: 'Lamination press', machine: 'press', ct: 22, cv: 0.04, buffer: 8, mtbf: 6 * 3600, mttr: 25 * 60, stage: 'stack', input: 'coil', note: '0.35 mm steel, 64 laminations per stack at 180 strokes/min' },
    { id: 'wind', name: 'Needle winding', machine: 'winder', ct: 150, cv: 0.08, buffer: 6, mtbf: 3 * 3600, mttr: 15 * 60, after: ['stamp'], stage: 'wound', note: '51 slots, 3 phase, 3 needle head' },
    { id: 'varnish', name: 'Varnish + cure oven', machine: 'oven', ct: 2400, cv: 0.02, batch: 40, buffer: 50, mtbf: 30 * 3600, mttr: 40 * 60, after: ['wind'], stage: 'cured', note: 'trickle impregnation, 40 min cure at 150 C' },
    // rotor branch
    { id: 'magnet', name: 'Magnet bonding robot', machine: 'robot', ct: 70, cv: 0.06, buffer: 6, mtbf: 5 * 3600, mttr: 12 * 60, stage: 'rotor', input: 'ring', note: '46 NdFeB magnets per rotor ring' },
    { id: 'magnetize', name: 'Magnetizer', machine: 'press', ct: 24, cv: 0.05, buffer: 6, mtbf: 12 * 3600, mttr: 20 * 60, after: ['magnet'], stage: 'rotor', variant: 'magnetizer' },
    // housing branch
    { id: 'shell', name: 'Hub shell turning', machine: 'cnc', ct: 180, cv: 0.05, buffer: 6, mtbf: 8 * 3600, mttr: 30 * 60, stage: 'shell', input: 'billet', note: 'cast A356 shell, bearing seats and spoke flanges' },
    // join and finish
    { id: 'assy', name: 'Motor assembly', machine: 'bench', ct: 95, cv: 0.15, buffer: 6, after: ['varnish', 'magnetize', 'shell'], stage: 'motor', operators: 1, note: 'shaft, bearings, hall sensors, cable, axle seal' },
    { id: 'eol', name: 'End of line test', machine: 'tester', ct: 62, cv: 0.06, buffer: 8, mtbf: 10 * 3600, mttr: 15 * 60, after: ['assy'], stage: 'motor', yield: 0.985, note: 'back EMF, hipot, hall timing, noise' },
    { id: 'pack', name: 'Box + palletize', machine: 'packer', ct: 18, cv: 0.08, buffer: 10, after: ['eol'], stage: 'boxed' },
  ],
  stages: {
    coil: { shape: 'coil', color: '#8d949b' },
    stack: { shape: 'ring', color: '#6f7780' },
    wound: { shape: 'wound', color: '#c27a3a' },
    cured: { shape: 'wound', color: '#a65a26' },
    ring: { shape: 'ring', color: '#3c3f44', scale: 1.15 },
    rotor: { shape: 'rotor', color: '#33363b' },
    billet: { shape: 'disc', color: '#c9cdd1' },
    shell: { shape: 'hub', color: '#d7dadd' },
    motor: { shape: 'hub', color: '#2b2e33' },
    boxed: { shape: 'box', color: '#c49a63' },
  },
})
