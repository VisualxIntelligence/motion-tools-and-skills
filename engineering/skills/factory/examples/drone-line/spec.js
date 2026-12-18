// "a drone assembly line"
// A 650 mm class quadcopter (carbon frame, 4 motors, flight controller), 400 a day on two shifts.
FactorySkill.define({
  id: 'drone-line',
  prompt: 'a drone assembly line',
  title: 'Drone assembly line',
  product: { name: 'drone', unit: 'drones', perToken: 1 },
  demand: { perDay: 400 },
  calendar: { shifts: 2, hoursPerShift: 8, startHour: 7 },
  sizing: { targetUtil: 0.85 },
  release: 'capacity',
  seed: 3,
  stations: [
    { id: 'kit', name: 'Frame kitting', machine: 'kitting', ct: 95, cv: 0.15, buffer: 6, stage: 'frame', input: 'tote', note: 'carbon plates, arms, standoffs, screws' },
    { id: 'arms', name: 'Arms + motor mount', machine: 'bench', ct: 310, cv: 0.15, buffer: 6, after: ['kit'], stage: 'motors', note: '16 screws, thread locker, 4 motors' },
    { id: 'smt', name: 'Flight controller SMT', machine: 'smt', ct: 48, cv: 0.04, buffer: 10, mtbf: 8 * 3600, mttr: 20 * 60, stage: 'pcb', input: 'pcbraw', length: 7 },
    { id: 'flash', name: 'Flash + board test', machine: 'tester', ct: 75, cv: 0.08, buffer: 8, after: ['smt'], yield: 0.98, stage: 'pcb' },
    { id: 'wire', name: 'Electronics + wiring', machine: 'bench', ct: 420, cv: 0.18, buffer: 6, after: ['arms', 'flash'], stage: 'wired', note: 'ESCs, power board, GPS mast, harness' },
    { id: 'props', name: 'Props + battery', machine: 'bench', ct: 130, cv: 0.12, buffer: 6, stage: 'drone' },
    { id: 'cal', name: 'IMU + compass calibration', machine: 'turntable', ct: 190, cv: 0.1, buffer: 6, mtbf: 20 * 3600, mttr: 10 * 60, stage: 'drone' },
    { id: 'fly', name: 'Flight test cage', machine: 'cage', ct: 260, cv: 0.15, buffer: 6, yield: 0.97, stage: 'drone', note: 'hover, yaw, failsafe, 4 minutes' },
    { id: 'pack', name: 'Pack', machine: 'packer', ct: 45, cv: 0.1, buffer: 8, stage: 'box' },
  ],
  stages: {
    tote: { shape: 'tote', color: '#3e6ea6' },
    frame: { shape: 'frame', color: '#2b2d31' },
    motors: { shape: 'frame', color: '#2b2d31', motors: true },
    pcbraw: { shape: 'pcb', color: '#2f6b3d' },
    pcb: { shape: 'pcb', color: '#2f6b3d' },
    wired: { shape: 'drone', color: '#2b2d31', props: false },
    drone: { shape: 'drone', color: '#2b2d31' },
    box: { shape: 'box', color: '#e9e4d8' },
  },
})
