// "a battery cell gigafactory"
// One 4 GWh line of 4680 cylindrical cells (about 0.1 kWh each, so about 110,000 cells a day).
// One token = one tray of 96 cells (electrode steps are counted in tray equivalents).
// Ageing (days) is not modelled here: the line ends after formation and grading.
FactorySkill.define({
  id: 'battery-gigafactory',
  prompt: 'a battery cell gigafactory',
  title: 'Battery cell gigafactory',
  product: { name: 'cell', unit: 'cells', perToken: 96 },
  demand: { perDay: 110000 },
  calendar: { shifts: 3, hoursPerShift: 8, startHour: 6 },
  sizing: { targetUtil: 0.85 },
  release: 'capacity',
  seed: 9,
  stations: [
    { id: 'mix', name: 'Slurry mixing', machine: 'mixer', ct: 9000, cv: 0.04, batch: 48, buffer: 100, mtbf: 30 * 3600, mttr: 60 * 60, stage: 'slurry', input: 'powder', fill: '#2b2d31', note: 'NMC cathode slurry, 2.5 h per batch' },
    { id: 'coat', name: 'Coating + drying', machine: 'coater', ct: 62, cv: 0.03, buffer: 12, mtbf: 12 * 3600, mttr: 40 * 60, stage: 'roll', length: 16, note: 'slot die at 60 m/min, 40 m drying oven' },
    { id: 'calender', name: 'Calendering', machine: 'rollers', variant: 'calender', ct: 45, cv: 0.03, buffer: 10, mtbf: 16 * 3600, mttr: 30 * 60, stage: 'roll', length: 4.5 },
    { id: 'slit', name: 'Slitting', machine: 'rollers', variant: 'slitter', ct: 40, cv: 0.04, buffer: 10, mtbf: 10 * 3600, mttr: 20 * 60, stage: 'roll', length: 4.5, web: '#3a3c40' },
    { id: 'wind', name: 'Jelly roll winding', machine: 'stacker', ct: 192, cv: 0.06, buffer: 8, mtbf: 4 * 3600, mttr: 15 * 60, stage: 'jelly', note: '30 cells per minute per winder' },
    { id: 'weld', name: 'Can insert + tab weld', machine: 'robot', variant: 'weld', ct: 165, cv: 0.06, buffer: 8, mtbf: 6 * 3600, mttr: 15 * 60, stage: 'can' },
    { id: 'fill', name: 'Electrolyte fill (dry room)', machine: 'filler', ct: 120, cv: 0.05, buffer: 8, mtbf: 8 * 3600, mttr: 20 * 60, stage: 'cell' },
    { id: 'form', name: 'Formation', machine: 'formation', ct: 36000, cv: 0.02, perMachine: 160, buffer: 30, stage: 'cell', note: 'first charge, 10 h; each rack holds 160 trays' },
    { id: 'grade', name: 'OCV + grading', machine: 'tester', ct: 70, cv: 0.05, buffer: 10, yield: 0.985, mtbf: 12 * 3600, mttr: 15 * 60, stage: 'cell' },
    { id: 'pack', name: 'Tray + pallet', machine: 'packer', ct: 40, cv: 0.06, buffer: 12, stage: 'crate' },
  ],
  stages: {
    powder: { shape: 'bag', color: '#3a3c40' },
    slurry: { shape: 'tote', color: '#2b2d31' },
    roll: { shape: 'roll', color: '#3a3c40' },
    jelly: { shape: 'cell', color: '#2b2d31' },
    can: { shape: 'cell', color: '#b9bfc4' },
    cell: { shape: 'cell', color: '#d24a3a' },
    crate: { shape: 'crate', color: '#4a6b8a' },
  },
})
