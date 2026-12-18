// "a factory that builds 4 satellites a day"
// Flat panel broadband satellites (about 800 kg class), cleanroom integration, two shifts.
FactorySkill.define({
  id: 'satellite-factory',
  prompt: 'a factory that builds 4 satellites a day',
  title: 'Satellite factory',
  product: { name: 'satellite', unit: 'satellites', perToken: 1 },
  demand: { perDay: 4 },
  calendar: { shifts: 2, hoursPerShift: 8, startHour: 7 },
  sizing: { targetUtil: 0.85 },
  release: 'capacity',
  seed: 8,
  stations: [
    { id: 'panel', name: 'Bus panel machining', machine: 'cnc', ct: 3 * 3600, cv: 0.06, buffer: 3, mtbf: 40 * 3600, mttr: 2 * 3600, stage: 'bus', input: 'billet' },
    { id: 'array', name: 'Solar array layup', machine: 'bay', variant: 'cleanroom', ct: 6 * 3600, cv: 0.1, buffer: 3, stage: 'array', input: 'cells' },
    { id: 'avionics', name: 'Avionics + payload', machine: 'bay', variant: 'cleanroom', ct: 7.5 * 3600, cv: 0.12, buffer: 3, after: ['panel'], stage: 'bus' },
    { id: 'prop', name: 'Thruster install', machine: 'bench', ct: 2.5 * 3600, cv: 0.1, buffer: 3, stage: 'bus' },
    { id: 'integ', name: 'Integration + harness', machine: 'bay', variant: 'cleanroom', ct: 9 * 3600, cv: 0.12, buffer: 3, after: ['prop', 'array'], stage: 'sat' },
    { id: 'tvac', name: 'Thermal vacuum', machine: 'chamber', ct: 14 * 3600, cv: 0.05, batch: 4, buffer: 6, mtbf: 300 * 3600, mttr: 6 * 3600, stage: 'sat', note: '4 satellites per 14 h cycle' },
    { id: 'vib', name: 'Vibration test', machine: 'cell', ct: 2 * 3600, cv: 0.1, buffer: 3, yield: 0.98, stage: 'sat', glow: '#9fd0ff' },
    { id: 'ship', name: 'Final inspect + crate', machine: 'bay', ct: 2.5 * 3600, cv: 0.1, buffer: 3, stage: 'crated' },
  ],
  stages: {
    billet: { shape: 'disc', color: '#c9cdd1', scale: 1.4 },
    cells: { shape: 'sheet', color: '#1c2b4a', scale: 1.6 },
    bus: { shape: 'bus', color: '#d9dcdf', scale: 1.6 },
    array: { shape: 'sheet', color: '#1c2b4a', scale: 1.7 },
    sat: { shape: 'satellite', color: '#e3e5e7', scale: 1.9 },
    crated: { shape: 'crate', color: '#b9895a', scale: 2.2 },
  },
})
