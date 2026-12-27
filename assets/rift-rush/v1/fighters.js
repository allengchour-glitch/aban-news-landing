/* Rift Rush • the stick figure rig. Coordinates are relative to the feet, facing right.
   A pose defines the hips, spine, head tilt and four IK targets. */
const fighterRig = (() => {
  const { sin, cos, PI, hypot, atan2, sqrt, max, min } = Math;
  const sat = n => min(1, max(0, n));
  const lerp = (a,b,x) => a + (b-a)*x;
  const ease = n => n*n*(3-2*n);
  const turning = (x,y,a,d) => [x+cos(a)*d, y+sin(a)*d];
  const eyes = 'M-5 -3 L6 1 L5 3 Q-1 4 -5 -3 M10 1 L14 -4 Q14 2 10 3 Z';
  const strokes = new Map();
  // Rigid details in local coordinates. Two texels per world unit keep the
  // outlines sharp at fighting distance. Each slot includes a clear gutter.
  // Rectangles store x, y, width, height and the local pivot within the slot.
  const parts = {
    head:[0,0,84,76,42,48], torso:[84,0,38,54,19,35],
    glove:[84,54,36,30,23,15], collar:[0,76,36,22,18,12],
    shin:[36,76,32,20,26,11], shoe:[36,96,24,18,8,10],
    glyph:[60,98,24,26,12,13], halo:[84,84,44,44,22,22]
  };
  const glowRadius=parts.halo[4]-1;
  const sheets=new Map(); // At most 12 × 256 KiB across matches and replays.

  // Drawing is synchronous. Reuse the points and closed outlines of the
  // animated strips across fighters instead of rebuilding arrays each tick.
  const strip=n=>Array.from({length:n},()=>[0,0]);
  const join=(a,b)=>a.concat(b.slice().reverse());
  const top=strip(15),bottom=strip(15),inset=strip(15),fold=strip(15);
  const fabric=join(top,bottom),shade=join(fold,bottom),piping=join(top,inset);
  const rim=strip(22),edge=strip(22),hot=strip(22),dust=strip(22);
  const bladeTrail=join(rim,edge),coreTrail=join(rim,hot);
  const tail=strip(24),locks=strip(9),spark=strip(5);
  const armed = new Set(['ryujin','ren','zero','wukong','athena','susanoo','arthur','loki',
    'hayate','shin','rei','tsubaki','kaede','aoi','rin']);
  const casters = new Set(['vex','yuki','nami','akari','anubis','medusa','hades','amaterasu','merlin','ra',
    'hikari','hotaru','shiro','yoru']);
  const egyptian = new Set(['anubis','ra']);
  const twins = new Set(['ren','loki','hayate','kaede']);
  const paleHair = new Set(['yuki','amaterasu','shin','rei']);
  const headArt = {
    kuro: [
      'M-11 8 L-21 12 L-16 5 L-28 4 L-17 -1 L-34 -10 L-18 -9 L-29 -24 L-11 -16 L-12 -27 L0 -18 L6 -24 L9 -16 L18 -13 L14 -9 L18 -3 L9 -6 L6 1 L1 -6 L-7 1 L-6 -6 Z',
      'M-28 -9 L-11 -8 L-6 -5 L-24 -9 M-24 -21 L-3 -11 L-12 -12 Z M-10 -22 L1 -14 L-5 -16 Z',
      'M-10 -2 L-13 5 L-2 1 L1 3 L-12 8 Z'
    ],
    ryujin: [
      'M-11 9 L-15 13 L-16 2 L-22 8 L-18 -6 L-24 -7 L-16 -11 L-21 -16 L-8 -16 Q3 -22 15 -14 L12 -12 Q19 -8 17 2 L11 -7 L6 5 L3 -7 L-4 0 L-2 -6 L-9 1 L-9 -4 Z',
      'M-20 -15 Q-8 -12 1 -16 L-7 -12 Z M-20 -7 L-10 -11 L-12 -8 Z',
      'M-8 -7 L-13 -6 L-8 -5 M-7 4 L-10 7 L-4 5 Z'
    ],
    sora: [
      'M-13 6 L-22 -5 L-17 -6 L-25 -17 L-14 -13 L-17 -25 L-6 -19 L-3 -28 L4 -19 L12 -24 L11 -17 L19 -18 L15 -10 L18 -5 L11 -8 L10 -5 L5 -10 L2 -3 L-4 -8 L-9 0 Z',
      'M-15 -22 L-4 -14 L-11 -16 M-2 -24 L2 -17 L-1 -18 M-19 -14 L-10 -9 L-13 -9 Z',
      'M-7 0 L-4 2 L-9 1 L-4 5 L-9 4 L-14 -1 Z'
    ],
    vex: [
      'M-15 13 L-24 16 L-25 -2 L-11 -20 L4 -26 L19 -12 L24 -2 L16 -6 L8 -13 L5 -8 L-1 -8 L-12 -3 L-10 4 L-2 13 Z',
      'M-18 -3 L-10 -17 L3 -21 L-7 -15 Z M-17 4 L-7 -11 L3 -16 L-10 -5 L-12 6 L-16 10 Z',
      'M3 -20 L9 -15 L3 -10 L-2 -14 Z'
    ],
    ren: [
      'M-11 9 L-21 8 L-16 2 L-24 -2 L-17 -7 L-22 -14 L-11 -13 L-14 -20 L-4 -16 Q10 -24 17 -9 L13 -10 L17 -2 L12 -5 L9 3 L7 -7 L0 -3 L3 -8 L-5 -3 L-9 -6 Z',
      'M-18 -12 L-11 -11 L-7 -9 M-9 -17 L-1 -14 L-5 -14 M-1 -14 L11 -14 L5 -16 Z',
      'M-12 1 L4 6 L13 4 L10 10 L5 13 L-4 10 Z'
    ],
    yuki: [
      'M-18 15 L-18 -6 Q-12 -24 8 -17 Q19 -13 17 11 L13 -4 L11 -6 L8 1 L6 -7 L3 -3 L-2 -7 L-6 5 L-7 15 L-12 10 L-12 16 L-15 11 Z',
      'M-15 -2 L-11 -7 L-13 10 L-16 7 M-9 -12 Q-3 -19 7 -14 L-3 -13 L-7 -9 Z',
      'M-8 -1 L-4 4 L-8 9 L-12 4 Z'
    ],
    onyx: [
      'M-12 -4 Q-28 -8 -17 -24 Q-21 -14 -4 -11 Z M8 -11 Q18 -15 14 -27 Q25 -13 13 -6 Z',
      'M-18 -19 L-19 -12 L-10 -8 L-14 -13 Z M16 -21 L16 -13 L11 -10 L17 -11 Z',
      'M-9 4 L-5 8 L0 7 L1 11 L-6 10 Z'
    ],
    mika: [
      'M-14 9 Q-23 -5 -12 -14 Q-7 -20 7 -17 Q18 -13 17 3 L12 -6 L8 -3 L5 -9 L4 0 L-3 -6 L-7 3 L-9 13 Z',
      'M-14 -7 Q-10 -17 2 -15 L-8 -12 Z M-14 0 L-9 -4 L-11 5 Z',
      'M-4 4 L1 5 L-2 8 Z'
    ],
    raiko: [
      'M-12 11 L-18 3 L-21 -10 L-16 -9 L-27 -23 L-13 -20 L-20 -31 L-2 -22 L5 -23 L14 -16 L17 -7 L10 1 L1 -4 L-12 4 Z',
      'M-16 -28 L-2 -20 L-9 -21 L5 -13 L-3 -12 L-22 -21 L-9 -18 Z M-15 -8 L-8 -6 L-16 -1 Z',
      'M-11 3 L-1 5 L13 2 L8 10 L3 13 L-6 8 Z'
    ],
    nami: [
      'M-12 11 L-22 14 L-17 6 L-26 9 L-17 1 L-18 -9 L7 -17 L15 -6 L14 2 L10 -6 L7 2 L5 -6 L0 -2 L-5 -8 L-7 7 Z',
      'M-13 -1 L-18 10 L-11 5 M-14 -8 L2 -13 L-9 -9 Z',
      'M-5 3 L3 7 L14 3 L12 9 L4 13 L-3 11 Z'
    ],
    akari: [
      'M-12 9 L-19 14 L-16 1 L-22 4 L-17 -6 L-18 -12 L-6 -16 Q7 -23 15 -11 L12 0 L2 -10 L-7 -1 L-9 4 Z',
      'M-17 2 L-13 -10 L-8 -13 L-12 -6 M-12 7 L-8 0 L-10 7 Z',
      'M-14 -4 L-8 0 L-14 4 L-17 0 Z'
    ],
    zero: [
      'M-10 13 L-15 10 L-20 -7 L-13 -15 L-2 -16 L-12 -29 L9 -17 L18 -9 L17 -4 L12 -6 L8 -1 L-5 -7 L-6 5 Z',
      'M-8 -25 L9 -15 L14 -9 L2 -16 Z M-17 -6 L-10 -13 L3 -12 L-11 -9 Z',
      'M-5 5 L2 6 L13 1 L11 10 L6 14 L0 11 Z'
    ],
    wukong: [
      'M-14 7 L-24 4 L-18 0 L-27 -5 L-21 -9 L-28 -16 L-13 -15 L-17 -23 L-2 -18 L3 -25 L9 -17 L17 -16 L14 -8 L10 -3 L5 -9 L-4 -6 L-11 1 Z',
      'M-23 -15 L-9 -13 L-9 -9 Z M-15 -19 L0 -15 L-2 -12 Z',
      'M-9 -3 L-7 4 L-1 8 L-7 6 Z'
    ],
    anubis: [
      'M-15 12 L-24 6 L-20 -5 L-22 -36 Q-10 -29 -8 -14 L4 -16 L14 -33 L17 -8 L12 -5 L4 -7 L-9 0 Z',
      'M-18 -29 L-10 -9 L-16 -12 Z M13 -27 L13 -14 L9 -13 Z',
      'M-10 1 L4 8 L11 3 L18 7 L12 12 L5 13 L-3 9 Z'
    ],
    thor: [
      'M-9 10 L-22 10 L-20 1 L-26 5 L-22 -9 L-26 -15 L-14 -14 L-12 -23 L-7 -19 L6 -21 L19 -9 L16 -4 L8 -8 L5 -4 L-4 -8 L-6 -4 Z',
      'M-20 -10 L-9 -16 L-12 -12 L1 -17 L-13 -7 L-16 3 Z',
      'M-6 -6 L6 -1 L-4 -1 Z M9 -2 L14 -7 L15 -4 Z'
    ],
    medusa: [
      'M-17 12 Q-24 -9 -11 -17 Q3 -28 17 -10 L11 -5 L6 -7 L-2 -7 L-9 -3 L-11 5 Z',
      'M-17 4 Q-18 -18 5 -18 L-4 -14 L-13 0 Z',
      'M-7 1 L-2 5 L-8 4 L-3 9 L-9 6 Z'
    ],
    hades: [
      'M-17 9 L-24 6 Q-16 1 -21 -10 Q-26 -15 -18 -25 Q-18 -19 -11 -19 Q-3 -21 -12 -34 Q7 -30 7 -16 L15 -27 Q20 -13 14 -8 L7 -5 L-9 -3 Z',
      'M-17 3 Q-13 -3 -18 -16 L-12 -10 L-4 -14 L-6 -24 Q4 -17 1 -10 L10 -15 L8 -9 Z',
      'M-9 0 L-5 5 L-9 4 L-7 9 L-12 5 Z'
    ],
    athena: [
      'M-16 12 L-18 -5 Q-18 -20 0 -20 Q15 -21 17 -5 L9 -8 L6 -3 L-6 -7 L-8 1 L-3 11 Z',
      'M-15 -6 Q-10 -20 6 -17 Q-9 -15 -10 -5 Z',
      'M-12 -6 L-9 -4 L-7 0 L0 8 L-8 14 L-13 10 Z'
    ],
    susanoo: [
      'M-13 10 L-23 11 L-18 4 L-24 4 L-21 -8 L-27 -9 L-17 -14 L-21 -20 L-12 -17 L-5 -21 L-1 -18 Q13 -18 17 -11 L14 -11 L18 -4 L10 -6 L7 1 L2 -9 L-4 -1 L-4 -8 L-9 -4 Z',
      'M-19 0 Q-16 -15 -1 -15 L-10 -11 L-8 -9 Z M-3 -16 L14 -10 L7 -10 Z',
      'M-7 -3 L-4 4 L-11 9 Z'
    ],
    amaterasu: [
      'M-15 15 L-20 9 Q-22 -22 0 -20 Q14 -20 17 -11 L18 8 L13 -6 L9 -8 L6 -4 L5 -10 L0 -7 L-4 -12 L-7 -5 L-7 12 Z',
      'M-18 6 Q-18 -14 -6 -15 L-12 -8 L-15 12 Z',
      'M-8 0 L-1 4 L-5 5 L0 9 L-6 7 Z M1 -8 L5 -6 L3 -2 Z'
    ],
    merlin: [
      'M-15 12 L-22 11 L-19 2 L-23 4 L-15 -12 L11 -13 L16 -5 L10 -7 L7 -4 L3 -9 L-7 -3 L-7 8 Z',
      'M-17 6 L-11 -2 L-14 6 Z',
      'M-10 -4 L7 -1 L2 -4 Z M10 -1 L15 -3 L16 -6 Z'
    ],
    arthur: [
      'M-9 10 L-20 11 L-16 4 L-23 2 L-16 -5 L-20 -10 L-10 -16 Q5 -21 15 -13 L17 -4 L11 -8 L6 -2 L4 -8 L-3 -3 L-4 -7 L-9 1 Z',
      'M-17 1 L-10 -8 L-13 1 L-10 5 Z',
      'M-8 3 L-3 6 L-8 6 Z'
    ],
    loki: [
      'M-13 15 L-26 17 L-21 7 L-29 10 L-21 -3 L-30 0 L-18 -13 L-26 -15 L-15 -16 L-16 -22 L-4 -19 L4 -25 L16 -15 L20 -5 L11 -8 L6 -4 L-4 -6 L-8 0 L-6 9 Z',
      'M-21 -14 L-11 -13 L-4 -10 L-13 -10 M-24 2 L-10 -7 L-15 -5 M-17 9 L-12 -2 L-8 -4 Z',
      'M-8 2 L3 6 L11 5 L4 10 L-6 8 Z'
    ],
    ra: [
      'M-13 12 L-24 8 L-18 3 L-26 3 L-17 -5 L-22 -8 L-11 -13 Q1 -21 15 -12 L17 -6 L6 -5 L-5 -6 L-12 4 Z',
      'M-20 -6 L-6 -10 L-12 -6 Z M-18 2 L-12 -2 L-16 3 L-12 9 L-19 6 Z',
      'M-9 1 L4 6 L-6 7 Z'
    ],
    hayate: [
      'M-12 12 L-22 14 L-20 5 L-29 5 L-17 -4 L-24 -8 L-15 -12 L-22 -18 L-9 -16 L-16 -29 L-7 -25 L-3 -29 L7 -19 L15 -21 L14 -14 L20 -13 L16 -3 L11 -7 L9 -5 L8 -9 L-1 -4 L1 -8 L-9 -2 Z',
      'M-21 9 L-12 -1 L-15 6 Z M-19 -6 L-5 -11 L-10 -7 Z M-9 -25 L0 -17 L-7 -19 Z',
      'M-7 0 L5 4 L12 2 L21 12 L10 9 L6 13 L-5 8 Z'
    ],
    hikari: [
      'M-11 12 Q-25 -1 -13 -14 Q-7 -22 6 -18 Q18 -16 17 8 L12 -5 L9 0 L6 -9 L4 -3 L0 -8 L-5 -4 L-7 11 Z',
      'M-12 -8 Q-8 -16 5 -16 L-2 -14 L-8 -6 Z',
      'M-10 -2 L-6 1 L-10 6 L-13 2 Z'
    ],
    shin: [
      'M-10 8 L-20 10 L-18 4 L-25 0 L-17 -4 L-30 -15 L-15 -13 L-23 -24 L-8 -18 L-9 -26 L1 -17 L7 -24 L11 -16 L19 -14 L16 -9 L20 -5 L13 -6 L9 0 L7 -9 L0 -2 L-1 -8 L-9 -1 Z',
      'M-19 -20 L-4 -13 L-11 -14 Z M-23 -13 L-8 -9 L-13 -8 Z M-8 -2 L-14 5 L-13 0 Z',
      'M-9 1 L3 6 L11 3 L15 5 L11 13 L3 15 L-5 11 Z'
    ],
    hotaru: [
      'M-11 12 L-16 8 L-14 -2 Q-18 -14 -5 -17 Q15 -22 16 6 L10 -7 L8 -3 L5 -8 L2 -4 L-2 -8 L-6 -5 L-8 4 L-7 14 Z',
      'M-13 -5 Q-7 -17 7 -14 Q-3 -14 -13 -5 Z',
      'M-8 -1 L-6 4 L-10 9 Z'
    ],
    rei: [
      'M-12 14 L-22 17 L-18 4 L-24 9 L-17 -9 L-18 -17 L-9 -16 L-3 -21 L5 -16 L12 -19 L11 -15 Q21 -11 18 4 L12 -6 L8 2 L6 -7 L0 -3 L1 -9 L-6 -6 L-8 9 Z',
      'M-17 3 L-13 -10 L-9 -11 L-14 0 Z M-8 -14 L3 -15 L-3 -12 Z',
      'M-6 2 L0 6 L-6 6 L-2 10 L-7 8 Z'
    ],
    daichi: [
      'M-12 7 Q-23 -11 -10 -15 L0 -18 Q15 -21 17 -6 L10 -7 L6 -10 L-5 -8 L-8 0 Z',
      'M-16 0 Q-15 -14 2 -15 L-8 -11 L-14 0 Z',
      'M-5 2 L0 7 L-7 5 Z'
    ],
    tsubaki: [
      'M-14 10 Q-19 2 -16 -6 Q-16 -18 -3 -18 Q16 -20 17 -6 L14 -9 L14 2 L10 -7 L6 -5 L3 -9 L0 -4 L-1 -7 L-7 -3 L-7 10 Z',
      'M-10 -3 Q-4 -13 8 -15 Q-4 -20 -10 -3 Z',
      'M-9 1 L-4 3 L-7 8 L-10 5 Z'
    ],
    riku: [
      'M-13 13 L-21 17 L-18 7 L-26 7 L-21 -3 L-26 -4 L-17 -12 L-23 -17 L-11 -15 L-12 -21 L1 -17 L4 -22 L10 -15 L20 -14 L14 -7 L19 -2 L11 -4 L6 -6 L1 -3 L2 -8 L-6 -4 L-10 2 Z',
      'M-16 9 L-16 -3 L-10 -10 L-12 -1 Z M-18 -13 L-7 -14 L-2 -11 Z',
      'M-8 -2 L-2 4 L-7 5 L-3 9 L-11 8 Z'
    ],
    kaede: [
      'M-9 11 L-11 7 L-14 12 L-18 5 L-22 9 L-19 2 L-21 -7 Q-16 -21 1 -19 Q16 -20 17 10 L12 4 L12 -6 L9 -1 L6 -8 L0 -4 L3 -8 L-3 -5 L-7 0 Z',
      'M-18 -3 Q-14 -14 -3 -15 L-11 -10 L-16 2 Z M-11 4 L-7 -8 L-3 -10 Z',
      'M-9 5 L-5 7 L-10 10 Z'
    ],
    shiro: [
      'M-13 -3 Q-10 -13 -1 -13 Q-7 -13 -13 -3 Z',
      'M-10 -8 L-3 -11 L-6 -9 Z',
      'M-9 4 L-7 6 L-9 9 Z'
    ],
    aoi: [
      'M-15 7 L-24 14 L-17 5 L-20 1 Q-18 -17 -3 -16 Q18 -12 15 2 L11 -6 L9 1 L6 -6 L0 -3 L0 -8 L-6 -3 L-9 11 Z',
      'M-18 7 L-17 -5 L-13 -8 L-14 2 Z',
      'M-8 4 L-3 8 L-9 7 Z'
    ],
    yoru: [
      'M-12 13 Q-29 10 -19 -9 Q-13 -14 -19 -24 Q-8 -22 -8 -15 Q-3 -18 -8 -33 Q4 -30 5 -16 L12 -25 L13 -19 L18 -21 Q21 -9 13 -6 L9 -7 L5 -3 L-6 -6 Z',
      'M-13 7 Q-9 2 -15 -17 Q-10 -12 -10 -8 L-2 -12 L-2 -23 L4 -9 L-7 -4 Z',
      'M-7 2 L3 7 L11 6 L7 10 L-4 9 Z'
    ]
  };

  // Position the elbow/knee on the perpendicular bisector. A small amount of
  // stretch (instead of locking the joint) keeps extreme action poses readable.
  function joint(a,b,length,bend) {
    const x=b[0]-a[0], y=b[1]-a[1], d=max(8,hypot(x,y));
    const h=bend*sqrt(max(0,length*length-.25*d*d))/d;
    return [a[0]+.5*x-h*y, a[1]+.5*y+h*x];
  }

  // Contact, toe-off, recovery, extension. The planted foot travels at a
  // nearly constant speed while the free foot traces a smooth loop.
  const stride = [[20,-4],[8,-4],[-5,-4],[-17,-4],[-31,-4],[-42,-10],
    [-39,-22],[-32,-28],[-25,-25],[-10,-15],[6,-18],[21,-14]];
  function footTarget(phase) {
    const k=(phase/(2*PI)%1+1)*12, i=Math.floor(k), t=k-i;
    const a=stride[(i+11)%12], b=stride[i%12];
    const c=stride[(i+1)%12], d=stride[(i+2)%12];
    const axis=j=>b[j]+.5*t*(c[j]-a[j]+t*(2*a[j]-5*b[j]+4*c[j]-d[j]+t*(3*(b[j]-c[j])+d[j]-a[j])));
    return [axis(0),min(-4,axis(1))];
  }

  // [hip x/y, lean, tilt, fore foot x/y, rear foot x/y, far hand x/y, near hand x/y]
  function posture(f,t,id,p,pose,phase,down=f.ground===false&&!f.action?.rush) {
    const blade=armed.has(id), mage=casters.has(id);
    const bob = sin(4.5*t*(f.hero.speed||1));
    const bend = .35 + sin(t*2.25)*.04;
    const base=[-5,-36+bob,bend,.12,24,-4,-25,-4,34,-62+2*bob,-6,-44+bob];
    if (mage) base.splice(0,12,-3,-39+bob,.04,-.13,16,-4,-17,-4,28,-57+3*bob,-24,-43-2*bob);
    if (blade) base.splice(8,4,34,-58+2*bob,-22,-39+bob);
    if (id==='onyx') base.splice(0,12,-7,-34+2*bob,.4,.18,25,-4,-28,-4,36,-47+bob,13,-51+2*bob);
    if (id==='mika') base.splice(0,12,-1,-39+1.8*bob,.08,-.15,18,-15+2*bob,-16,-4,29,-68+bob,-5,-43+bob);
    if (id==='raiko') base.splice(8,4,31,-60+bob,1,-66+2*bob);
    if (id==='kuro') base.splice(0,12,-6,-33+1.6*bob,.52,.16,28,-4,-27,-4,36,-54+bob,-28,-39+bob);
    if (id==='sora') base.splice(8,4,37,-66+2*bob,12,-54+bob);
    if (id==='vex') base.splice(8,4,30,-59+2*bob,-33,-57-bob);
    if (id==='yuki') base.splice(8,4,29,-69+bob,-19,-36-2*bob);
    if (id==='ren') base.splice(0,12,-6,-31+1.4*bob,.6,.26,30,-4,-34,-4,38,-50+bob,-26,-42+bob);
    if (id==='akari') base.splice(8,4,31,-61+2*bob,-13,-34-bob);
    if (id==='zero') base.splice(0,12,-7,-34+bob,.47,.1,30,-4,-27,-4,35,-56+bob,-17,-30+bob);
    if (id==='wukong') base.splice(0,12,-4,-30+2*bob,.55,.22,27,-4,-29,-4,39,-54+2*bob,-21,-43+bob);
    if (id==='anubis') base.splice(8,4,31,-68+2*bob,-12,-35-bob);
    if (id==='thor') base.splice(0,12,-6,-35+bob,.29,.1,28,-4,-28,-4,35,-60+bob,-12,-34+2*bob);
    if (id==='medusa') base.splice(8,4,30,-67+bob,-25,-39-bob);
    if (id==='hades') base.splice(8,4,29,-57+2*bob,-32,-55-bob);
    if (id==='athena') base.splice(0,12,-4,-38+bob,.2,.02,23,-4,-24,-4,35,-54+2*bob,-16,-35+bob);
    if (id==='susanoo') base.splice(8,4,36,-49+bob,-25,-40+bob);
    if (id==='amaterasu') base.splice(8,4,30,-59+2*bob,-9,-42-bob);
    if (id==='merlin') base.splice(8,4,33,-53+2*bob,-16,-34-bob);
    if (id==='arthur') base.splice(0,12,-6,-37+bob,.22,.1,26,-4,-20,-4,29,-65+bob,-19,-37+bob);
    if (id==='loki') base.splice(0,12,-8,-31+bob,.49,.19,27,-4,-30,-4,35,-59+bob,-24,-36+bob);
    if (id==='ra') base.splice(8,4,26,-72+2*bob,-24,-49-bob);
    if (id==='hayate') base.splice(0,12,-9,-31+1.6*bob,.61,.25,27,-4,-30,-4,35,-51+bob,-24,-42+bob);
    if (id==='hikari') base.splice(8,4,32,-58+2*bob,-11,-36-bob);
    if (id==='shin') base.splice(8,4,31,-54+bob,-25,-44+bob);
    if (id==='hotaru') base.splice(8,4,30,-69+2*bob,-27,-49-bob);
    if (id==='rei') base.splice(0,12,-5,-37+bob,.24,.1,24,-4,-22,-4,31,-67+bob,-21,-35+bob);
    if (id==='daichi') base.splice(0,12,-4,-31+1.6*bob,.32,.18,32,-4,-34,-4,39,-55+2*bob,12,-42+bob);
    if (id==='tsubaki') base.splice(0,12,-2,-39+bob,.1,-.1,17,-4,-19,-4,30,-58+2*bob,-15,-37+bob);
    if (id==='riku') base.splice(8,4,38,-57+bob,-11,-37+bob);
    if (id==='kaede') base.splice(0,12,-7,-34+bob,.38,.1,24,-4,-28,-4,32,-49+bob,-19,-33+bob);
    if (id==='shiro') base.splice(8,4,25,-70+2*bob,8,-49-bob);
    if (id==='aoi') base.splice(0,12,-5,-36+bob,.28,.1,23,-4,-22,-4,32,-56+bob,-17,-40+bob);
    if (id==='yoru') base.splice(8,4,31,-54+2*bob,-32,-62-bob);
    // A second rhythm for weight transfer keeps a stationary guard alive.
    const sway=sin(t*2.35+1.2), breath=cos(t*2.35);
    base[0]+=1.25*sway;
    base[2]+=.026*breath;
    base[3]+=.031*sway;
    base[8]+=1.7*breath;
    base[10]-=1.2*sway;
    const kick = pose==='kick', jab = pose==='jab', heavy = pose==='heavy';
    const jump = [-3,-44,.55,.19,24,-31,-33,-19,35,-83,-20,-45];
    const fall = [-4,-37,.23,.08,17,-7,-32,-26,34,-70,-25,-76];
    const rest = f.ground!==false ? base : f.vy<0 ? jump : fall;
    const between = (a,b,k) => a.map((v,i) => lerp(v,b[i],ease(sat(k))));
    if (pose==='run') {
      const ph=phase??t*17.5*(f.hero.speed||1), reach=cos(ph+.42), rise=cos(2*ph+.2);
      const swing=16*(1-reach*reach);
      let arm1 = [18-33*reach,-44+10*reach+swing];
      let arm2 = [18+33*reach,-44-10*reach+swing];
      if (blade || id==='kuro') {
        arm1 = [40-13*reach,-41+10*reach];
        arm2 = [-21+3*reach,-46+5*reach];
      }
      if (mage) arm2 = [-21+4*reach,-38+6*reach];
      return [-2,-36-2.2*rise,.74+.07*rise,.34,...footTarget(ph),...footTarget(ph+PI),...arm1,...arm2];
    }
    if (pose==='jump'||pose==='fall') return between(jump,fall,((f.vy??(pose==='jump'?-400:400))+340)/630);
    if (pose==='rush'||pose==='dash') {
      return [3,-27+2*bob,.97,.42,20,-5,-43,-10,pose==='rush'?65:4,-44,-12,-39+3*bob];
    }
    if (pose==='spin') return [1,-40,.5,.18,26,-8,-15,-23,41,-80,-19,-32];
    if (pose==='hurt') return between([-1,-31,-.86,-.71,31,-9,-18,-5,-3,-37,-41,-61],rest,p);
    if (pose==='guard') return [-9,-30+bob,.38,.3,25,-4,-28,-4,27,-67,20,-65];
    if (pose==='ko') return between([-3,-34,-.45,-.35,28,-8,-21,-7,7,-33,-33,-52],
      [-8,-37,.25,.05,-3,12,-6,8,1,-30,-8,-27],p*1.5);
    if (pose==='win') return between(base,[0,-42+bob,.035,-.32,23,-4,-19,-4,25,-42,
      -33+2*bob,-95+bob],p*3);
    if (pose==='charge') return [-7,-28+bob,.03,.09,27,-4,-31,-4,17,-40+2*bob,-19,-51-bob];
    let pre, impact;
    if (jab || pose==='punch') {
      pre = jab ? [-9,-30,.07,.04,23,-4,-23,-4,24,-52,-14,-35] :
        [-12,-29,-.17,.11,23,-4,-30,-4,15,-64,-40,-48];
      impact = jab ? [5,-35,.52,.17,37,-4,-26,-4,72,-57,-9,-39] :
        [13,-31,.8,.31,42,-4,-27,-6,7,-29,87,-50];
      if(blade) impact.splice(8,4,...(jab?[24,-48,35,-55]:[7,-29,53,-51]));
    } else if (kick) {
      pre = [-7,-34,.3,.18,18,-21,-10,-4,30,-60,-21,-53];
      impact = [7,-43,-.57,-.23,82,-54,-3,-4,12,-53,-44,-72];
    } else if (heavy) {
      pre = [-7,-23,.81,.32,30,-4,-31,-4,31,-27,-11,-19];
      impact = [8,-46,.24,-.35,34,-18,-16,-4,-8,-44,45,-111];
      if(blade) impact.splice(10,2,34,-91);
      if(down) {
        pre=[-8,-40,-.32,-.1,25,-15,-26,-18,18,-72,-16,-95];
        impact=[-3,-40,.92,.55,32,-18,-35,-24,-5,-54,blade?38:62,blade?-42:-15];
      }
    } else if (pose==='cast') {
      pre = [-8,-31,-.2,.09,27,-4,-26,-4,15,-44,-18,-46];
      impact = [6,-34,.53,.23,31,-4,-28,-4,55,-62,52,-45];
    } else if (pose==='ult') {
      pre = [-3,-29,.57,.52,24,-4,-26,-4,22,-50,27,-48];
      impact = [-1,-44,-.06,-.23,24,-4,-25,-4,38,-84+2*bob,-38,-84-2*bob];
    } else return rest;
    if (f.ground===false) {
      pre.splice(4,4,20,-19,-27,-27);
      if (!kick) impact.splice(4,2,20,-15);
      impact.splice(6,2,-31,-21);
    }
    // Slight follow-through at maximum extension, before the guard recovers.
    const drive=sin(PI*sat((p-.35)/.24));
    impact[0]+=2*drive;
    impact[2]+=.055*drive;
    impact[3]-=.035*drive;
    const windup=jab ? .12 : kick ? .135 : .17;
    if (p<windup) return between(rest,pre,p/windup);
    if (p<.39) return between(pre,impact,(p-windup)/(.39-windup));
    return between(impact,rest,(p-.55)/.45);
  }

  function grip(f,id,pose,p,near,down=f.ground===false&&!f.action?.rush) {
    let angle=id==='wukong'?-2.45:-2.82;
    if(twins.has(id)&&!near) angle=-.92;
    if(pose==='win'&&near) angle=-2.66;
    if(pose==='guard') angle=-1.18;
    if(pose==='dash'||pose==='rush') angle=near?2.88:.04;
    if(pose==='rush'&&id==='arthur') angle=.04;
    if(pose==='spin') angle=near?2.58:-.57;
    if(pose==='ko') angle=lerp(angle,-1.38,ease(sat(p*2.3)));
    if(pose==='jab'||pose==='kick'||pose==='punch'||pose==='heavy') {
      let goal=pose==='heavy'?(down ? .79 : -1.02):pose==='jab' ? .23 : .03;
      if(pose==='kick') goal=near?-2.95:1.5;
      const swing=ease(sat((p-.14)/.32))*(1-ease(sat((p-.57)/.38)));
      angle=lerp(angle,goal,swing);
    }
    if(pose==='cast'||pose==='charge') angle=-.2;
    if(pose==='ult') angle=-1.8;
    return angle;
  }
  function roll(f,pose,p) {
    if(pose==='dash'&&!f.ground&&f.vy) return .78*atan2(f.vy,Math.abs(f.vx||0));
    if(pose==='spin') return 4*PI*p;
    return 0;
  }
  const transitionTimes={
    idle:.102,run:.081,jump:.06,fall:.065,guard:.038,charge:.074,cast:.057,
    jab:.043,kick:.052,punch:.055,heavy:.061,spin:.042,dash:.033,rush:.034,
    hurt:0,ko:.045,win:.16,ult:.075
  };
  const angleMix=(a,b,k)=>a+atan2(sin(b-a),cos(b-a))*k;
  const flowTarget=(pose,vx)=>pose==='dash'||pose==='rush'?1:
    pose==='run' ? .72 : pose==='spin' ? .88 : sat(Math.abs(vx||0)/950);
  function poseProgress(f,pose,t) {
    // The match clock advances during the score display, but actions have stopped.
    if(pose==='ko'&&f.death>0) return sat(f.death/.61);
    if(pose==='win'&&f.rig&&f.rig.pose!=='win') return sat(t-f.rig.t);
    return sat(f.progress||0);
  }

  // Simulation-only animation state. Draws never advance movement or modify a
  // fighter. We replace these snapshots so every afterimage retains its pose.
  function step(f,t,dt) {
    const id=f.hero.id, pose=f.pose||'idle', p=poseProgress(f,pose,t), dir=f.dir||1;
    const old=f.rig?.id===id ? f.rig : null;
    const turningNow=old&&old.dir!==dir;
    const changed=old&&(old.pose!==pose||turningNow||old.ground!==f.ground||p<old.p-.3);
    const clock=t+(f.i||0)*.13;
    const target=flowTarget(pose,f.vx);
    const flow=lerp(old?.flow??target,target,1-Math.exp(-dt*29));
    const wave=((old?.wave??clock*6)+dt*(6+4*flow))%(200*PI);
    const wind=max(-20,min(25,(f.vy||0)*.035));
    const lift=lerp(old?.lift??wind,wind,1-Math.exp(-dt*19));
    // The planted foot tracks actual travel, including buffs and slowdowns.
    const phase=((old?.phase??0)+(pose==='run'?dt*Math.abs(f.vx||0)*2*PI/149:0))%(2*PI);
    // A descending heavy is still in its follow-through if it lands mid-swing.
    const down=pose==='heavy'&&(old?.pose==='heavy'&&p>=old.p?old.down:
      f.ground===false&&!f.action?.rush);
    const body=posture(f,clock,id,p,pose,phase,down);
    body.push(armed.has(id)?grip(f,id,pose,p,true,down):0,
      twins.has(id)?grip(f,id,pose,p,false,down):0,roll(f,pose,p));
    const landed=f.ground&&old&&!old.ground&&old.vy>180;
    const impact=landed?sat((old.vy-180)/880):old?.impact??0;
    const age=landed?0:(old?.age??1)+dt;
    if(f.ground&&age<.16&&(pose==='run'||pose==='idle'||pose==='guard')) {
      const k=sin(PI*age/.16)*impact;
      body[1]+=5*k;
      body[2]+=.1*k;
      body[3]+=.06*k;
      body[9]+=4*k;
      body[11]+=4*k;
    }
    const elapsed=changed?dt:(old?.elapsed??1)+dt;
    const span=changed?(transitionTimes[pose]??.06):(old?.span??0);
    let from=changed?old.body:old?.from;
    if(turningNow&&span) {
      // Swap the feet on a turn to keep the leading foot on the ground.
      const [x,y,a,b,u,v,w,z,r,s,l,m,c,d,e]=from;
      from=[-x,y,-a*.6,-b,-w,z,-u,v,-l,m,-r,s,c,d,-e];
    }
    if(from&&elapsed<span) {
      const k=ease(elapsed/span);
      for(let i=0;i<body.length;i++) {
        body[i]=i>=12?angleMix(from[i],body[i],k):lerp(from[i],body[i],k);
      }
    } else from=null;
    f.rig={id,t,pose,p,dir,flow,wave,lift,phase,body,impact,age,down,ground:f.ground,vy:f.vy,
      elapsed,span,from};
  }

  function render(ctx,f,t=0,ghost,headOnly=false,injury) {
    const id=f.hero.id || f.hero.name.toLowerCase();
    const pose=f.pose || 'idle', p=poseProgress(f,pose,t);
    const boosted=f.boost>0, flashed=!ghost&&f.flash>0;
    const blade=armed.has(id);
    const running=pose==='run', dash=pose==='rush'||pose==='dash';
    const strike=pose==='punch'||pose==='jab'||pose==='heavy'||pose==='kick';
    const cast=pose==='ult'||pose==='cast'||pose==='charge';
    const rig=f.rig?.pose===pose&&f.rig.id===id&&(ghost||Math.abs(t-f.rig.t)<.04)&&
      Math.abs(p-f.rig.p)<.08?f.rig:null;
    const flowing = rig?.flow??flowTarget(pose,f.vx);
    const pop = strike ? sin(PI*sat((p-.16)/.62)) : 0;
    const large = id==='onyx'||id==='thor'||id==='daichi';
    const scale = large ? 1.06 : id==='mika' ? .96 : 1;
    const legWidth=large?10.5:id==='mika'?8.8:8.3,armWidth=large?9.6:7.45;
    const body=rig?.body??posture(f,t,id,p,pose);
    const scan=injury&&pose==='hurt'&&injury.age<.34;
    const [hx,hy,lean,tilt,fx,fy,bx,by,ax,ay,cx,cy]=scan?FractureFX.recoil(body,injury):body;
    const hip=[hx,hy], shoulder=[hx+sin(lean)*26,hy-cos(lean)*26];
    const [sx,sy]=shoulder;
    const headX=sx+sin(.55*lean+.45*tilt)*17, headY=sy-cos(.55*lean+.45*tilt)*17;
    const primary=f.hero.color;
    const color=flashed?'#ffffff':primary;
    const ink=ghost?color:flashed?'#fff':'#070817';
    const light=ghost?color:flashed?'#fff':'#32344d';
    const border=ghost?color:flashed?'#fff':'#020415';
    const accent = boosted?'#fff':color;
    const white = ghost?color:'#fff';
    const gold=flashed||ghost?color:'#ffce4d';
    const red=flashed||ghost?color:'#f03236';
    const steel=flashed||ghost?color:'#b6d2ed';
    const rose = color+'a4';
    const translucent = color+'63';
    const onyx=id==='onyx', raiko=id==='raiko';
    ctx.save();
    if(headOnly) ctx.translate(-headX,-headY);
    else {
      ctx.translate(f.x,f.y);
      ctx.scale((f.dir||1)*scale,scale);
    }
    ctx.lineJoin='round';
    ctx.lineCap='round';
    const tumble=rig?.body[14]??roll(f,pose,p);
    if(tumble) {
      ctx.translate(0,-46);
      ctx.rotate(tumble);
      ctx.translate(0,46);
    }
    if (pose==='ko') {
      const k=ease(sat(p*1.5));
      ctx.translate(-7*k,-46+28*k);
      ctx.rotate(-k*PI*.5);
      ctx.translate(0,46);
    }
    function path(d,fill,stroke,width=1) {
      let v=strokes.get(d);
      if(!v) {
        v=new Path2D(d);
        strokes.set(d,v);
      }
      if(fill) { ctx.fillStyle=fill;ctx.fill(v); }
      if(stroke) { ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke(v); }
    }
    function poly(pts,fill,stroke,width=1) {
      ctx.beginPath();ctx.moveTo(pts[0][0],pts[0][1]);
      for(let i=1;i<pts.length;i++)ctx.lineTo(pts[i][0],pts[i][1]);
      if(fill) {ctx.closePath();ctx.fillStyle=fill;ctx.fill();}
      if(stroke) {ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke();}
    }
    function line(pts,stroke,width=1) {
      poly(pts,null,stroke,width);
    }
    function circle(x,y,r,fill,stroke,width=1) {
      ctx.beginPath(); ctx.arc(x,y,r,0,PI*2);
      if(fill){ ctx.fillStyle=fill;ctx.fill(); }
      if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke();}
    }
    // Only rigid decorations are baked. All attachment positions, angles,
    // cloth, eye streaks, flares and attack effects still update every draw.
    let sheet;
    function sprite(slot,paint) {
      if(!sheet) return paint();
      const [x,y,w,h,ox,oy]=slot;
      ctx.drawImage(sheet,x*2,y*2,w*2,h*2,-ox,-oy,w,h);
    }
    function costume() {
      const key=id+color+(boosted?'+':'');
      let image=sheets.get(key);
      if(image) return image;
      image=document.createElement('canvas');
      image.width=image.height=256;
      const target=image.getContext?.('2d');
      if(!target) return null;
      const main=ctx;
      ctx=target;
      ctx.lineJoin=ctx.lineCap='round';
      function bake([x,y,w,h,ox,oy],paint) {
        ctx.setTransform(2,0,0,2,(x+ox)*2,(y+oy)*2);
        paint();
      }
      try {
        bake(parts.head,head);
        bake(parts.torso,torso);
        bake(parts.glove,glove);
        bake(parts.collar,collar);
        bake(parts.shin,shin);
        bake(parts.shoe,shoe);
        bake(parts.glyph,glyph);
        bake(parts.halo,()=>glow(0,0,glowRadius));
      } finally { ctx=main; }
      if(sheets.size>=12) sheets.delete(sheets.keys().next().value);
      sheets.set(key,image);
      return image;
    }
    function glow(x,y,size) {
      if(ghost) return;
      if(sheet) {
        const [u,v,w,h,center]=parts.halo;
        const d=size*center/glowRadius;
        ctx.drawImage(sheet,u*2,v*2,w*2,h*2,x-d,y-d,d*2,d*2);
        return;
      }
      const glow=ctx.createRadialGradient(x,y,0,x,y,size);
      glow.addColorStop(0,color+'e8');
      glow.addColorStop(.35,color+'68');
      glow.addColorStop(1,color+'00');
      circle(x,y,size,glow);
    }
    function star(x,y,w,h) {
      ctx.save();ctx.translate(x,y);ctx.scale(w,h);
      path('M0 -1 L.09 -.15 L1 0 L.09 .15 L0 1 L-.09 .15 L-1 0 L-.09 -.15 Z',white);
      ctx.restore();
    }
    // Tapering, multi-layer trails. Each segment has a different radius and phase.
    function slash(x,y,r,from,to,width) {
      for(let i=0;i<=21;i++) {
        const k=i/21,a=lerp(from,to,k),w=width*k*sqrt(1-k)*2.59;
        const dx=cos(a),dy=sin(a),d=r+4+sin(a*11)*1.5;
        rim[i][0]=x+dx*r;rim[i][1]=y+dy*r;
        edge[i][0]=x+dx*(r-w);edge[i][1]=y+dy*(r-w);
        hot[i][0]=x+dx*(r-w*.39);hot[i][1]=y+dy*(r-w*.39);
        dust[i][0]=x+dx*d;dust[i][1]=y+dy*d;
      }
      poly(bladeTrail,color);
      poly(coreTrail,white);
      line(dust,rose,1.4);
      line(edge,rose,1.6);
      glow(rim[18][0],rim[18][1],width*1.6);
    }
    function attackEffects() {
      if (pose==='spin') {
        slash(0,-46,blade?92:68,-PI,0,13);
        slash(0,-46,76,.38,2.9,8);
      }
      if(pop>0) {
        ctx.save();ctx.globalAlpha*=sat(pop*1.6);
        const k=sat((p-.19)/.45);
        const pre=sat((p-.4)/.4);
        if(pose==='heavy'&&(rig?.down??(f.ground===false&&!f.action?.rush))) {
          slash(-3,-61,blade?103:76,-1.95+pre*2.2,-1.12+2.52*k,19);
          slash(-3,-61,blade?91:65,-1.85+pre*2.2,-1.23+2.52*k,5);
        } else if(pose==='heavy') {
          const to=.8-1.82*ease(sat((p-.18)/.27));
          slash(-7,-79,blade?101:81,(blade ? .91 : 2.02)-pre*2.2,to,20);
          slash(7,-76,blade?85:64,(blade ? .99 : 1.8)-pre*2,to+.1,6);
        } else if(pose==='kick') {
          slash(23,-54,65,1.56-1.53*pre,.64-2.01*k,16);
          slash(23,-54,72,1.26-1.4*pre,.47-1.7*k,3.8);
        } else if(blade) {
          const up=pose==='punch', r=(up?107:94)-(twins.has(id)?25:id==='zero'?9:id==='athena'?17:0);
          const from=up ? .55-1.8*pre : -1.42+1.75*pre;
          const to=up ? .42-1.43*k : -1.53+1.68*ease(sat((p-.21)/.25));
          slash(12,-54,r,from,to,17);
          slash(12,-54,r-13,from*.86,to,6);
        } else {
          const [x,y]=pose==='jab'?[ax,ay]:[cx,cy];
          glow(x,y,25);
          line([[x-37*pop,y],[x,y]],color,5);
          for(let i=0;i<6;i++) {
            const side=i%2===0?1:-1;
            const d=9+(i%3)*4, end=x-(i%3)*8;
            poly([[end+8,y+side*d],[end-60*pop,y+side*(d+i)],[end-12,y+side*(d+3)]],i<2?white:rose);
          }
          slash(x-8,y,22,-2+2*pre,-.18+2*k,6);
        }
        ctx.restore();
      }
      if (dash||running&&boosted) {
        for(let i=0;i<5;i++) {
          const y=sy-10+9*i;
          const x=sx-8-i*7;
          const trail=65+25*sin(t*35+i*5);
          poly([[x,y],[x-trail,y+8],[x-16,y+3]],i%2?rose:color);
        }
      }
    }
    // Flowing strips also drive the animated hair tails, with different drag.
    function ribbon(x,y,length,width,bias,wave,phase,fill,trim,snap=0) {
      if(ghost) {
        const mx=x-length*.55,my=y+bias*.5;
        ctx.beginPath();
        ctx.moveTo(x,y-width*.45);ctx.lineTo(mx,my-7);ctx.lineTo(x-length,y+bias);
        ctx.lineTo(mx,my-2);ctx.lineTo(x,y+width*.45);
        ctx.fillStyle=color;ctx.fill();
        return;
      }
      if(pose==='ko') {
        ctx.save();
        ctx.translate(x,y);ctx.rotate(1.65*ease(sat(p*2.2)));ctx.translate(-x,-y);
      }
      const gust=rig?.wave??t*(6+4*flowing);
      const rise=rig?.lift??max(-20,min(25,(f.vy||0)*.035));
      const drape=lerp(bias,-4,.7*flowing)-rise;
      for(let i=0;i<=14;i++) {
        const k=i/14;
        const u=x-length*k*(1+flowing*.32);
        const drift=sin(phase+gust-7*k)+.23*sin(phase+1.7*gust-13*k);
        const v=y+drape*k+wave*drift*k+snap*sin(PI*k);
        const w=width*(1-.58*k)*(i===14 ? .08 : 1);
        top[i][0]=bottom[i][0]=inset[i][0]=fold[i][0]=u;
        top[i][1]=v-w*.5;bottom[i][1]=v+w*.5;inset[i][1]=v-w*.34;
        if(width>=10) fold[i][1]=v+w*(.19+.13*sin(phase+gust-9*k));
      }
      poly(fabric,fill,border,1.55);
      if(width>=10) poly(shade,'#08052465');
      line(top,trim,1.25);
      poly(piping,trim);
      if(pose==='ko') ctx.restore();
    }
    // The second roster uses its own ornaments, without duplicating the rig.
    function mantle(fill,trim,size=1) {
      ribbon(sx-2,sy,47*size,20,41,9,1,fill,trim,1);
      ribbon(sx-3,sy+3,34*size,21,53,7,2.5,fill,trim,-1);
      ribbon(sx-3,sy-1,52*size,10,26,9,2.4,fill,trim,-4);
    }
    function butterfly(x,y,size,flutter) {
      ctx.save();ctx.translate(x,y);ctx.scale(size*flutter,size);
      path('M0 0 Q-3 -8 -10 -7 Q-11 -3 -6 1 Q-9 8 -4 7 L0 2 L4 7 Q9 8 6 1 Q11 -3 10 -7 Q3 -8 0 0 Z',color,border,1.5);
      path('M-8 -5 L-5 0 L-1 0 Z M7 -5 L1 0 L5 0 Z',white);
      line([[0,-3],[0,4]],border,1.7);
      ctx.restore();
    }
    function spiritBack() {
      const x=headX, y=headY;
      switch(id){
        case 'hayate': {
          ctx.save();ctx.translate(sx-3,sy);
          ctx.rotate(.08*sin(t*7)-.18*flowing);
          for(let i=0;i<5;i++) {
            const length=47+i*3+16*flowing,angle=3.78-i*.29+.08*sin(t*7+i);
            poly([[-5,0],turning(0,0,angle-.16,length*.73),
              turning(0,0,angle,length),turning(0,0,angle+.14,length*.72)],
              ink,color,1.1);
            line([[-4,0],turning(0,0,angle,length*.84)],rose,.85);
          }
          ctx.restore();
          break;
        }
        case 'hikari':
          ribbon(x-10,y-12,53,21,22,14,1,'#f48620',gold,-18);
          ribbon(x-11,y-11,41,13,34,12,1,'#e97c1b',gold,-12);
          ribbon(hx,hy,29,8,15,5,1,red,gold);
          break;
        case 'shin':
          ribbon(sx,sy,58,9,-7,9,1,color,red,-6);
          ribbon(sx,sy,40,4,0,9,3,color,red,-3);
          break;
        case 'hotaru':
          mantle('#352757',color,.77);
          if(!ghost&&pose!=='ko')for(let n=0;n<2;n++) {
            const k=t*2+n*PI;
            const x1=x+39*cos(k),y1=y-8+26*sin(k);
            glow(x1,y1,11);
            butterfly(x1,y1,.65,.74+.29*sin(t*17+n));
          }
          break;
        case 'rei':
          ribbon(x-12,y-9,44,22,12,13,1,white,color,-7);
          ribbon(x-9,y-2,47,16,22,12,1,white,color,-1);
          ribbon(sx,sy,59,9,7,11,2,'#3075ef',color,-5);
          break;
        case 'daichi':
          ribbon(hx,hy,26,10,17,8,1,color,gold,-4);
          break;
        case 'tsubaki':
          ribbon(hx,hy,43,6,5,8,1,color,white);
          break;
        case 'riku':
          ribbon(x-9,y-7,46,13,2,9,2,ink,color,-6);
          ribbon(x-13,y-5,42,15,17,10,3,ink,color,0);
          ribbon(x-10,y,33,7,21,9,3,ink,color,1);
          break;
        case 'kaede':
          ribbon(sx,sy,58,12,5,12,1,red,color,-7);
          ribbon(sx,sy,38,8,20,9,2,color,gold,-4);
          break;
        case 'shiro':
          ribbon(x-12,y,44,5,10,8,2,white,color,-6);
          ribbon(hx,hy,28,5,13,8,2,white,steel);
          break;
        case 'aoi':
          ribbon(x-10,y-6,39,16,24,10,2,ink,color,-9);
          ribbon(x-11,y-3,31,8,32,11,1,ink,rose,-6);
          ribbon(sx,sy,33,9,24,11,1,ink,color,-6);
          break;
        case 'yoru':
          ribbon(sx,sy,58,11,8,8,0,'#5d1aae',color,-7);
          ribbon(sx,sy,44,7,18,9,2,color,ink,-3);
          if(!ghost&&pose!=='ko')for(let n=0;n<3;n++) {
            const k=(t*1.4+n/3)%1;
            const a=x-18-19*sin(n*4+2*k),b=y-2-k*33;
            glow(a,b,10);
            poly([[a-3,b],[a,b-8],[a+4,b-2],[a+1,b+3]],color);
          }
          break;
      }
    }
    function legendBack() {
      const x=headX,y=headY;
      if(id==='wukong') {
        if(pose!=='ko') {
          // The tail curls upward around a moving center, countering the stride.
          const bx=hx-46-10*flowing,by=hy-4+8*sin(t*6);
          tail[0][0]=hx;tail[0][1]=hy;
          tail[1][0]=hx-9;tail[1][1]=hy+9;
          tail[2][0]=hx-19;tail[2][1]=hy+13;
          tail[3][0]=hx-29;tail[3][1]=hy+10;
          for(let n=0;n<20;n++) {
            const a=n*.29+.74,r=17-n*.59;
            tail[4+n][0]=bx+cos(a)*r;tail[4+n][1]=by+sin(a)*r;
          }
          line(tail,color,6);
          if(!ghost) {ctx.strokeStyle=ink;ctx.lineWidth=3.6;ctx.stroke();}
        }
        ribbon(x-5,y-14,57,6,-21,11,1,red,gold,-13);
        ribbon(x+2,y-12,43,7,-26,9,4,red,gold,-11);
        ribbon(sx,sy,48,8,-6,7,1,red,gold,-7);
      } else if(id==='thor') {
        ribbon(x-6,y-10,42,15,0,8,1,red,color,-4);
        ribbon(x-8,y-6,33,8,9,7,2,red,gold,-4);
      } else if(id==='medusa') {
        ctx.save();ctx.translate(x,y);
        if(ghost) ctx.beginPath();
        for(let i=0;i<6;i++) {
          const a=i*.67-3.65, length=27+4*cos(i+2*t);
          for(let n=0;n<9;n+=ghost?2:1) {
            const u=n/8,r=length*(.32+.68*u),b=a+.35*sin(u*6+3*t+i*1.2);
            locks[n][0]=cos(b)*r;locks[n][1]=-4+sin(b)*r;
          }
          if(ghost) {
            ctx.moveTo(locks[0][0],locks[0][1]);
            for(let n=2;n<9;n+=2) ctx.lineTo(locks[n][0],locks[n][1]);
          } else {
            line(locks,border,7.6);
            ctx.strokeStyle=color;ctx.lineWidth=6;ctx.stroke();
            ctx.strokeStyle='#08764d';ctx.lineWidth=3.75;ctx.stroke();
            circle(...locks[8],3.5,color,border,1.1);
            circle(...locks[8],1.1,ink);
          }
        }
        if(ghost) {
          ctx.strokeStyle=color;ctx.lineWidth=7.6;ctx.stroke();
          ctx.lineWidth=6;ctx.stroke();
        }
        ctx.restore();
      } else if(id==='hades') {
        mantle(ink,color);
        if(!ghost&&pose!=='ko'){
          for(let i=-2;i<=2;i++) {
            const px=x+i*7, h=29+7*sin(t*13+i);
            poly([[px-6,y-8],[px,y-23],[px-3+6*sin(8*t+i),y-h-3],
              [px+5,y-19],[px+7,y-8]],i%2?rose:color);
          }
        }
      } else if(id==='athena') {
        ribbon(x-9,y-16,28,12,17,6,1,gold,white,4);
        ribbon(x-10,y-23,34,12,9,6,3,red,gold,-4);
        ribbon(sx,sy,50,16,16,8,2,red,gold,-4);
      } else if(id==='susanoo') {
        ribbon(x-5,y-10,48,17,7,7,2,ink,color,-8);
        ribbon(x-6,y-5,39,14,19,9,1,ink,color,-2);
        ribbon(x-7,y-7,55,5,18,9,2,ink,steel,2);
      } else if(id==='amaterasu') {
        if(!ghost && pose!=='ko') {
          for(let n=0;n<16;n++) {
            const a=n*PI/8+.16*t;
            poly([turning(x,y,a-.16,21),turning(x,y,a,n%2?30:34),turning(x,y,a+.16,21)],n%2?gold:red);
          }
          circle(x,y,23,null,gold,3.5);
          circle(x,y,24,null,white);
        }
        ribbon(x-8,y-7,54,18,20,10,2,white,color,-2);
        ribbon(x-9,y-1,42,16,38,12,4,white,color,-6);
        ribbon(x-8,y,28,9,46,9,5,white,gold,1);
      } else if(id==='merlin') {
        mantle('#212277',color);
        if(!ghost&&pose!=='ko') for(let i=0;i<3;i++){
          const a=i*PI*2/3+1.5*t;
          const [u,v]=turning(x,y+4,a,31+2*sin(a*3));
          glow(u,v,11);
          star(u,v,4,7+sin(4*t+i));
        }
      } else if(id==='arthur') mantle('#133ba9',gold);
      else if(id==='loki') mantle('#0a503b',color,.86);
      else if(egyptian.has(id)) {
        if(id==='ra') {
          ribbon(x-4,y-2,34,8,13,5,1,ink,gold,-6);
          ribbon(x-9,y-5,33,6,5,4,4,ink,color,-4);
          if(!ghost&&pose!=='ko'){
            glow(x,y-24,24);
            circle(x,y-25,12,red,border,4);
            circle(x,y-25,12,null,gold,2.5);
            circle(x-3,y-28,8,null,rose,1);
          }
        }
        ribbon(sx,sy,29,12,32,6,1,ink,gold);
      }
    }
    // The enhanced form uses the fighter's affinity as a repeating glyph.
    function mote(x,y,r,phase) {
      glow(x,y,15);
      ctx.save();
      ctx.translate(x,y);ctx.scale(r*.2,r*.2);ctx.rotate(.24*sin(phase));
      sprite(parts.glyph,glyph);
      ctx.restore();
    }
    function hanging() {
      const x=sx-2,y=sy-3;
      if(id==='kuro'||id==='ryujin') {
        ribbon(x,y,72,12,-12,10,0,color,white,-8);
        ribbon(x-3,y+5,53,7,2,9.5,3,color,rose,-5);
        if(id==='ryujin') {
          ribbon(x-13,y+2,54,3,-2,9,1,color,rose,-5);
          ribbon(headX-8,headY-16,27,13,-9,6,1,ink,color,-9);
          circle(headX-10,headY-17,6,ink,color,1.5);
        }
      } else if(id==='ren') {
        ribbon(headX-7,headY,61,16,21,12,1.6,ink,color,-4);
        ribbon(headX-12,headY-5,40,5,-17,8,1,color,white,-4);
        ribbon(headX-12,headY-5,49,4,-9,9,3,color,white,-4);
      } else if(id==='zero') {
        ribbon(x,y,47,8,-4,5,2,color,white);
      } else if(id==='mika') {
        ribbon(headX+6,headY-11,53,14,-3,14,.7,ink,color,-22);
        ribbon(headX-9,headY-9,53,16,23,17,3,ink,color,-12);
        ribbon(hx-2,hy,53,5,7,10,.7,color,white,-8);
        ribbon(hx-2,hy,40,5,18,7,3,color,white,-6);
      } else if(id==='akari'||id==='tsubaki') {
        if(id==='tsubaki') spiritBack();
        const droop=pose==='ko'?ease(sat(p*2)):0;
        for(let i=0;i<=6;i++) {
          let k=i/6;
          let u=headX-12-36*k*(1-droop);
          let v=headY-1+k*(32+9*sin(t*6-i*.7)-39*flowing-72*droop);
          circle(u,v,6.4-1.95*k,ink,color,1);
          if(i===6) ribbon(u,v,14,8,8,4,1,color,white);
        }
      } else if(id==='nami'||id==='yuki'||id==='vex') {
        ribbon(x,y+4,42,21,42,7,2,ink,color,1);
        ribbon(x,y+8,29,18,52,6,1,ink,color,0);
        ribbon(x,y,39,4,22,8,1,color,white,1);
      } else if(id==='sora'||id==='onyx') {
        ribbon(hx,hy,34,7,12,5,0,color,rose,-5);
        ribbon(hx,hy,21,5,15,4,3,color,white,-3);
        if(id==='sora'&&!ghost&&pose!=='ko') {
          circle(headX,headY,27,null,translucent,4.5);
          circle(headX,headY,27,null,accent,1.25);
          star(headX+27*cos(t*2),headY+27*sin(t*2),4,6);
        }
      } else {
        legendBack();
        spiritBack();
      }
      if(!ghost && pose!=='ko' && (id==='vex'||id==='yuki'||id==='shiro'||boosted)) {
        const count=boosted?5:3;
        for(let i=0;i<count;i++) {
          const k=t*(boosted?4:2)+i*2*PI/count;
          const x=sx+cos(k)*(boosted?48:42),y=sy+sin(k)*36-14+5*sin(3*t);
          mote(x,y,4.5+sin(k),k);
        }
      }
      if(boosted&&!ghost&&pose!=='ko') {
        // Radiant, serrated mantle plus comet wisps at the shoulder.
        for(let i=-3;i<=3;i++) {
          const h=-65+10*sin(15*t+i)+Math.abs(i)*7;
          poly([[sx+i*6,sy],[sx+i*13-25*flowing,sy+h],[sx+i*6-10,sy-12]],translucent);
          line([[sx+i*7,sy],[sx+i*13-25*flowing,sy+h]],color,1);
        }
        glow(headX,headY,50);
      }
    }
    function limb(points,width,near) {
      line(points,border,width+3);
      ctx.strokeStyle=near?color:rose;ctx.lineWidth=width+1.4;ctx.stroke();
      ctx.strokeStyle=ink;ctx.lineWidth=width;ctx.stroke();
      if(!near) return;
      const [a,b,c]=points;
      line([[a[0],a[1]-2.8],[b[0],b[1]-2.85]],light,1.55);
      line([[b[0],b[1]-3],[c[0],c[1]-3]],light,1.25);
    }
    function kneeAt(foot) {
      const knee=joint(hip,foot,23.7,-1);
      if(f.ground&&pose!=='ko') knee[1]=min(knee[1],-7);
      return knee;
    }
    function leg(foot,near) {
      const knee=kneeAt(foot);
      limb([hip,knee,foot],legWidth,near);
      const a=atan2(foot[1]-knee[1],foot[0]-knee[0]);
      ctx.save();
      ctx.translate(...foot);ctx.rotate(a);
      sprite(parts.shin,shin);
      ctx.restore();
      ctx.save();
      ctx.translate(...foot);
      if (near&&pose==='kick') ctx.rotate(-.56*pop);
      else if(dash&&!near) ctx.rotate(.7);
      else if(foot[1]<-8) ctx.rotate(.42);
      sprite(parts.shoe,shoe);
      ctx.restore();
    }
    function chest() {
      ctx.save();
      ctx.translate(...hip);
      ctx.rotate(lean);
      const stretch=large?1.32:casters.has(id)?1.14:1;
      ctx.scale(stretch,1);
      sprite(parts.torso,torso);
      ctx.restore();
    }
    function sword(hand,near) {
      const angle=rig?.body[near?12:13]??grip(f,id,pose,p,near);
      const length=twins.has(id)?30:id==='zero'?54:id==='athena'?43:66;
      if(ghost) { line([hand,turning(...hand,angle,length)],color,6); return; }
      ctx.save();ctx.translate(...hand);ctx.rotate(angle);
      if(id==='tsubaki') {
        path('M0 1 L17 -23 Q35 -2 21 20 Z',steel,border,1.8);
        path('M7 0 L17 -17 L24 -5 L24 6 L18 12 Z',color);
        path('M0 0 L17 -22 M0 0 L22 -15 M0 0 L26 -6 M0 0 L25 4 M0 0 L21 15',null,ink,1.1);
        path('M16 -22 Q34 -2 21 19',null,white,2);
        ctx.restore();
        return;
      }
      if(id==='wukong') {
        line([[-42,0],[53,0]],border,8);
        line([[-42,0],[53,0]],gold,5.5);
        line([[-42,-1],[53,-1]],white,1.5);
        path('M-45 -4 L-34 -4 L-34 4 L-45 4 Z M46 -4 L56 -4 L56 4 L46 4 Z',gold,ink,1.2);
        path('M-31 -3 L-31 3 M43 -3 L43 3 M-28 -3 L-28 3 M40 -3 L40 3',null,red,2);
        star(49,-3,6,4);
        ctx.restore();
        return;
      }
      line([[-12,0],[7,0]],border,5);
      line([[-10,-1],[5,-1]],color,1.5);
      line([[7,-8],[7,8]],border,5);
      line([[7,-8],[7,8]],accent,2);
      ctx.scale(length/66,twins.has(id) ? .7 : 1);
      if(id==='zero') {
        path('M9 -4 L56 -4 L70 -10 L63 1 L47 5 L33 3 L27 6 L10 5 Z',ink,color,2);
        path('M9 1 L60 -2 L67 -6 L61 1 L24 3 Z',white);
      } else if(id==='arthur'||id==='athena'||id==='loki') {
        path('M6 -5 L52 -5 L71 0 L52 5 L6 5 Z',white,border,1.8);
        path('M10 0 L68 0 L51 4 L10 4 Z',color);
        path('M1 -10 L11 -8 L12 0 L11 8 L1 10 L5 4 L5 -4 Z',gold,border,1.1);
        path('M6 -4 L12 0 L6 4 L2 0 Z',id==='arthur'?'#2736ed':color,border);
      } else {
        path('M8 -2 Q46 -3 72 -10 Q69 -1 57 2 L8 4 Z',color,border,1.7);
        path('M8 1 Q46 1 72 -10 Q69 -1 57 2 L8 4 Z',white);
        path('M9 -3 Q46 -4 72 -10 Q45 1 9 -1 Z',rose);
      }
      if(id==='ryujin') {
        for(let i=0;i<8;i++) {
          const x=14+i*7;
          poly([[x,-2],[x+10,-8-5*sin(i+t*18)],[x+7,-1]],rose);
        }
      }
      star(63,-5,9+sin(17*t)*5,4);
      glow(60,-4,12);
      ctx.restore();
    }
    function elbowAt(anchor,hand,near) {
      const bend = near&&pose==='idle'&&(id==='vex'||id==='hades'||id==='yoru') ? -1
        : 1-2*ease(sat((anchor[0]-hand[0]-2)/11))*ease(sat((anchor[1]-hand[1]+7)/16));
      return joint(anchor,hand,18.3,bend);
    }
    function arm(hand,near) {
      const anchor=[sx+(near?-3:3),sy+2];
      const elbow=elbowAt(anchor,hand,near);
      limb([anchor,elbow,hand],armWidth,near);
      if (blade&&(near||twins.has(id))) sword(hand,near);
      if(near&&(id==='arthur'||id==='athena'||id==='thor')) {
        ctx.save();ctx.translate(...anchor);
        const trim=id==='arthur'?steel:id==='athena'?gold:'#6d6480';
        path('M-12 -1 L-11 -7 L-3 -9 L5 -6 L7 2 L0 1 L-9 6 L-14 9 Z',trim,border,1.35);
        path('M-13 6 L-5 0 L4 -2 L7 2 L-2 2 L-9 7 Z',ink,gold,1);
        ctx.restore();
      } else if(near) {
        ctx.save();
        ctx.translate(...anchor);
        ctx.rotate(atan2(elbow[1]-anchor[1],elbow[0]-anchor[0]));
        path('M-4 -1 Q-4 -6 1 -6 L8 -5 L6 5 L0 5 Z',light,border,1);
        path('M-3 -3 L1 -5 L6 -4 L1 -2 Z M4 5 L6 1 L6 5 Z',color);
        path('M9 -4 L10 -4 L9 4 L8 4 Z',rose);
        ctx.restore();
      }
      const a=atan2(hand[1]-elbow[1],hand[0]-elbow[0]);
      ctx.save();ctx.translate(...hand);ctx.rotate(a);
      sprite(parts.glove,glove);
      ctx.restore();
      if(!near&&id==='athena'&&(pose==='idle'||pose==='rush'||pose==='guard')) {
        ctx.save();
        ctx.translate(...hand);ctx.rotate(-.13);ctx.scale(.67,1);
        circle(0,0,18,ink,border,5);
        circle(0,0,18,ink,gold,3.5);
        path('M0 -14 L4 -4 L12 0 L4 4 L0 14 L-4 4 L-12 0 L-4 -4 Z',color);
        circle(0,0,4,red,gold,1.5);
        ctx.restore();
      }
      if(cast||boosted||pop>.55||raiko||id==='sora') {
        glow(...hand,cast?20:11);
        if(cast || boosted) {
          const [px,py]=hand;
          circle(px,py,6+sin(24*t),rose,white,1.25);
          star(px,py,9,7+sin(22*t)*4);
        }
      }
      if((id==='kuro'||id==='thor') && (pop>.2||running||dash||boosted||cast)) {
        const [px,py]=hand;
        spark[0][0]=px;spark[0][1]=py;
        for(let i=0;i<2;i++) {
          for(let n=1;n<=4;n++) {
            spark[n][0]=px-6*n+4*sin(t*45+n);
            spark[n][1]=py+8*sin(t*53+n*6.6+i*3)-6*sin(t*31+i*13+n*17);
          }
          line(spark,color,2.8);
          ctx.strokeStyle=white;ctx.lineWidth=1;ctx.stroke();
        }
      }
    }
    function legendHead() {
      if(id==='wukong') {
        circle(-14,2,6.2,ink,gold,1.65);
        path('M-13 -8 Q-7 -13 5 -10 L16 -12 L12 -8 L5 -6 L-12 -5 Z',gold,border,1);
        circle(3,-8,3.5,red,gold,2);
      } else if(egyptian.has(id)) {
        path('M-14 -8 L-8 -8 L-10 16 L-26 12 L-19 -4 Z',ink,gold,1.8);
        path('M-16 -5 L-11 -2 L-11 1 L-19 -1 Z M-20 4 L-11 6 L-11 10 L-22 7 Z',gold);
        path('M-14 -11 L-7 -15 L7 -12 L15 -14 L14 -8 L7 -4 Z',gold,ink,1);
        if(id==='ra'){
          path('M-12 -10 L-25 -21 L-20 -10 L-8 -6 L7 -4 L16 -12 L20 -21 L12 -14 L6 -8 Z',gold,border,1);
          path('M9 3 Q22 4 17 15 Q14 8 5 10 Z',gold,border,1.15);
          path('M8 7 L11 4 L15 7 Z',white);
        } else {
          circle(2,-16,4.5,ink,gold,1.7);
          path('M2 -12 L2 -5 M-2 -10 L6 -10',null,gold,2.5);
        }
      } else if(id==='thor') {
        path('M-10 2 L-2 5 L5 4 L12 5 L15 14 L11 13 L5 23 L2 17 L-4 13 L-5 17 L-9 10 Z',red,border,1.2);
        path('M-6 5 L4 11 L3 6 L11 10 M-2 11 L5 18 L10 11',null,'#ff9562',1.7);
        path('M-6 13 L1 11 L1 15 L-5 16 Z M9 12 L14 12 L13 16 L10 15 Z',gold);
      } else if(id==='medusa') {
        path('M-11 -7 Q-4 -11 3 -11 Q10 -11 14 -8 L7 -8 L2 -6 Z',gold);
        path('M-2 -9 L2 -16 L6 -9 L2 -5 Z',color,gold,1.55);
        circle(-11,4,2.6,gold,border);
      } else if(id==='hades') {
        path('M-14 -5 L-20 -21 L-10 -15 L-9 -23 L-2 -15 L3 -25 L8 -15 L17 -20 L13 -8 L5 -6 Z',ink,color,1.25);
        path('M-2 -11 L3 -17 L8 -11 L4 -5 Z',color,steel,1);
      } else if(id==='athena') {
        path('M-24 -14 Q-13 -39 10 -29 L12 -18 L4 -16 L-9 -17 Z',red,border,1.4);
        path('M-17 -7 Q-12 -26 13 -21 L17 -8 L8 -3 L3 -8 L-4 -8 L-9 1 L-8 12 L-13 14 Z',gold,ink,1.55);
        path('M-12 -10 Q-3 -20 11 -19 L4 -16 L7 -8 L-2 -15 Z',white);
        path('M6 -5 L11 -7 L8 5 Z',gold);
      } else if(id==='susanoo') {
        path('M-13 -5 L-24 -12 L-16 -10 L-4 -12 L7 -17 L0 -11 Z',steel);
        path('M-12 -2 L-17 8 L-14 13 L-7 5 Z',ink,color);
      } else if(id==='amaterasu') {
        path('M-18 -16 L-18 -27 L-9 -20 L-10 -28 L-4 -22 L0 -31 L4 -21 L10 -27 L9 -18 L17 -23 L13 -13 Z',gold,border,1.2);
        circle(1,-18,6,red,gold,2.5);
        star(1,-18,5,6);
      } else if(id==='merlin') {
        path('M-4 5 L5 4 L12 5 L15 14 L10 12 L6 23 L-1 13 L-8 12 Z',steel,border,1.5);
        path('M-30 -2 Q-23 -10 -14 -12 Q-12 -31 -30 -31 Q-2 -44 11 -15 L25 -7 L7 -6 Z',boosted?white:'#25296a',color,2);
        path('M-25 -5 Q-10 -10 19 -8 L7 -6 Z',gold);
        star(-8,-20,4,6);
        star(3,-14,3,4);
        star(-15,-29,2,3);
      } else if(id==='arthur') {
        path('M-13 -9 L-18 -25 L-9 -19 L-6 -28 L0 -20 L6 -30 L10 -18 L18 -23 L13 -9 Z',gold,ink,1.5);
        path('M-11 -12 L14 -13 L12 -10 L-12 -10 Z',white);
        path('M1 -15 L6 -20 L10 -14 L6 -10 Z','#334dea',ink);
        star(6,-25,6,4);
      } else if(id==='loki') {
        path('M-20 -1 L4 -20 L17 -7 M-14 -2 L-8 -8',null,gold,1.3);
        path('M4 -16 L8 -11 L4 -6 L1 -11 Z',ink,color,1.9);
      }
    }
    function spiritHead() {
      switch(id) {
        case 'hayate':
          path('M-4 4 L6 5 L14 2 L12 10 L6 16 L1 8 Z',light,border,1);
          path('M1 5 L7 6 L6 15 Z',steel);
          circle(-2,5,1,color);
          break;
        case 'hikari':
          path('M-24 -24 L-2 -24 L-4 -19 L-7 -19 L-7 -9 L-11 -9 L-11 -15 L-16 -15 L-16 -9 L-20 -9 L-20 -19 L-22 -19 Z',red,border,1.2);
          path('M-21 -16 L-5 -16 M-24 -23 L-2 -23',null,gold,1.8);
          circle(-17,-8,3,gold,ink);
          circle(-10,-7,3,gold,ink);
          break;
        case 'shin':
          path('M-9 2 L-2 6 L6 4 L13 3 L14 8 L7 14 L-3 12 Z',red,border,1);
          path('M-3 6 L1 13 L2 7 Z M9 7 L11 12 L13 6 Z',white);
          path('M-7 4 L2 7 L8 6 L14 5 M3 10 L7 9',null,ink,1.3);
          break;
        case 'hotaru':
          circle(-13,-14,8,ink,color,1.4);
          circle(9,-15,7,ink,color,1.3);
          butterfly(-13,-10,.87,1);
          butterfly(11,-12,.61,1);
          break;
        case 'rei':
          path('M-15 -10 L-18 -30 Q-8 -27 -4 -16 Z M3 -17 Q10 -27 18 -30 L15 -9 Z',white,border,1.55);
          path('M-13 -14 L-16 -26 L-8 -17 Z M8 -17 L15 -25 L13 -13 Z',color,steel);
          break;
        case 'daichi':
          circle(-7,-22,8,ink,color,1.5);
          path('M-15 -17 Q-8 -21 1 -18 L-2 -15 L-13 -14 Z',gold,border,1.3);
          break;
        case 'tsubaki':
          for(let i=0;i<6;i++) {
            const v=turning(-14,-12,i*PI/3,5.5);
            circle(...v,5,color,ink,.9);
          }
          circle(-14,-12,4,gold,white,1);
          break;
        case 'riku':
          path('M-9 -10 Q-13 -20 -24 -24 L-27 -30 L-21 -26 L-18 -26 L-23 -35 L-15 -27 L-12 -23 L-12 -31 L-9 -22 L-1 -16 Z M8 -16 L14 -25 L14 -34 L17 -27 L22 -32 L18 -24 L21 -25 L17 -20 L13 -13 Z',color,border,1.5);
          path('M-6 -13 L-14 -23 L-23 -25 M11 -16 L15 -23 L20 -29',null,steel,1.35);
          break;
        case 'kaede':
          path('M-17 -12 L-25 -17 L-19 -17 L-22 -24 L-15 -20 L-13 -28 L-10 -19 L-3 -23 L-6 -16 L-2 -15 L-9 -10 L-19 -9 Z',color,border,1.2);
          path('M-14 -9 L-13 -21 M-14 -12 L-8 -18 M-14 -12 L-18 -17',null,gold,1.2);
          circle(-14,-9,2.3,gold);
          break;
        case 'shiro':
          path('M-15 -6 Q-3 -2 14 -7 L15 -1 Q1 4 -14 1 Z',white,ink,1.2);
          path('M-13 -3 Q3 0 13 -5',null,steel,1.35);
          break;
        case 'aoi':
          path('M-32 -6 Q-22 -15 -5 -26 Q15 -18 31 -3 Z','#0a653b',border,2.7);
          path('M-31 -6 L30 -3 M-14 -10 L-7 -23 L-3 -20 L-8 -6 M1 -21 L6 -6 M10 -16 L21 -5',null,color,1.45);
          path('M-18 -6 L-5 -24 L13 -7 Z',translucent);
          path('M-21 -8 L-21 -4 M-8 -9 L-8 -4 M3 -8 L3 -3 M17 -7 L17 -2',null,gold,1.5);
          break;
        case 'yoru':
          path('M-10 -8 Q-32 -15 -17 -35 Q-20 -20 -1 -14 Z M7 -15 Q19 -20 17 -32 Q29 -17 13 -9 Z',ink,color,1.65);
          path('M-21 -24 L-17 -25 M-19 -17 L-15 -20 M-14 -12 L-9 -17 M20 -21 L24 -19 M16 -16 L20 -13',null,rose,1.55);
          break;
      }
    }
    function glyph() {
      if(id==='shiro') circle(0,0,5,white,color,1.8);
      else switch(f.hero.icon) {
        case 'bolt':
          path('M4 -10 L-5 0 L-1 0 L-4 9 L6 -2 L1 -2 Z',white,color,1.4);
          break;
        case 'flame':
          path('M-2 -9 Q3 -5 2 -1 L5 -3 Q8 6 0 7 Q-7 6 -5 -3 L-3 -1 Z',color,white);
          path('M-1 0 Q4 5 0 6 Q-3 5 -1 0 Z',white);
          break;
        case 'sun':
          circle(0,0,5,color,white);
          star(0,0,8,9);
          break;
        case 'orbit':
          circle(0,0,5,ink,color,1.8);
          if(boosted) path('M-8 4 Q4 1 8 -5',null,white,1.4);
          break;
        case 'wind':
          path('M-4 -7 Q10 -1 -5 8 Q3 0 -4 -7 M-7 -6 Q3 -1 -8 6 Q-2 -1 -7 -6',white,color,1);
          break;
        case 'mountain':
          path('M-5 -3 L1 -7 L6 -2 L3 5 L-4 5 Z',color,white,1.3);
          path('M-3 -2 L1 -6 L0 -2 Z',white);
          break;
        case 'flower':
          path('M0 0 C-8 -10 8 -10 0 0 C10 -8 10 8 0 0 C8 10 -8 10 0 0 C-10 8 -10 -8 0 0',color,white,1.2);
          break;
        case 'wave':
          path('M1 -8 Q9 7 0 7 Q-9 7 1 -8',color,white,1.35);
          circle(-2,3,1.6,white);
          break;
        case 'blade':
          path('M5 -9 L2 2 L-1 4 L-4 8 L-4 3 L-7 2 L-3 0 Z',white,color,1.3);
          break;
        default:
          path('M0 -10 L4 0 L0 10 L-4 0 Z',white,color,1.5);
      }
    }
    function shin() {
      path('M-16 -4 L-7 -5 L-4 5 L-14 5 Z',light);
      path('M-15 -5 L-13 -5 L-10 5 L-12 5 Z M-10 -5 L-8 -5 L-6 5 L-8 5 Z',id==='sora'?white:color);
      path('M-14 4 L-8 -4 M-12 -4 L-10 1',null,steel,.85);
      if(raiko||id==='zero'||id==='mika') {
        path('M-21 -4 L-17 -7 L-6 -6 L-15 -4 Z',accent);
      } else if(large||blade) {
        path('M-23 -4 L-21 -6 L-16 -4 L-20 0 Z',rose);
      }
    }
    function shoe() {
      path('M-5 -6 L4 -7 L6 -2 L12 0 L13 4 L-5 4 Z',ink,border,1.9);
      path('M-5 2 L13 2 L12 4 L-5 4 Z',accent);
      path('M2 -5 L4 -5 L8 0 L4 -1 Z',color);
      path('M8 0 L12 1 L8 2 Z M-3 -4 L0 -5 L-3 0 Z',steel);
    }
    function torso() {
      path('M-7 2 L-10 -26 L-5 -31 L7 -29 L10 -24 L6 -11 L6 1 Z',ink,border,2.5);
      path('M-7 1 L-10 -26 L-3 -31 L6 -29 L8 -26 L0 -28 L-7 -24 Z',color);
      path('M10 -24 L8 -14 L4 -9 L6 -23 L0 -26 Z',light);
      path('M-7 -6 L7 -4 L7 0 L-7 -2 Z',color);
      path('M-7 -3 L3 0 L-7 -1 Z',white);
      if(id==='zero'||raiko) {
        path('M-10 -24 L-4 -13 L5 -9 L10 -21 L4 -13 Z',color);
        path('M-9 -29 L-10 -17 L-14 -19 L-14 -27 Z',ink,color);
      } else if(casters.has(id)) {
        path('M-7 -2 L6 0 L9 14 L1 8 L-11 15 Z',ink,color,1.2);
        path('M-5 -26 L5 -8 L-1 -26 Z',rose);
      } else if(onyx||id==='sora') {
        path('M-7 -23 L1 -18 L8 -25 L3 -14 L3 -7 L1 -13 Z',rose);
      } else {
        path('M7 -27 L-6 -11 L7 -21 Z',rose);
      }
      path('M-7 -12 L1 -9 L5 -12 L3 -8 L-7 -10 Z',light);
      path('M0 -6 L5 -6 L4 0 L0 -1 Z',gold,border,.9);
      path('M1 -5 L4 -4 L2 -2 Z',white);
    }
    function glove() {
      if(onyx||raiko||id==='thor'||id==='riku') {
        if(!onyx) ctx.scale(.82,.82);
        path('M-20 -8 L-12 -12 L2 -10 L10 -5 L9 8 L-1 10 L-19 6 Z',ink,border,2);
        path('M-20 -8 L-12 -12 L2 -10 L10 -5 L9 8 L-1 10 L-19 6 Z',ink,color,1.45);
        path('M-19 -6 L0 -6 L6 -3 L-5 -1 L-13 -3 Z M-13 1 L3 2 L0 4 L-10 3 Z',color);
        path('M6 -4 L9 -2 L9 6 L5 5 Z',accent);
        if(id==='riku') path('M-14 -9 L-9 -1 L-15 6 M-6 -9 L0 -1 L-7 7 M1 -7 L6 -1 L2 7',null,steel,2);
      } else {
        if(id==='sora'||id==='daichi') {
          path('M-16 -4 L-3 -5 L4 -4 L5 4 L-15 4 Z',white,border,1);
          path('M-13 -4 L-9 4 M-7 -4 L-4 4 M-2 -4 L1 4',null,color,id==='daichi'?4:1.3);
        } else {
          path('M-16 -4 L-7 -5 L-5 4 L-14 4 Z',light);
          path('M-16 -4 L-14 -4 L-12 4 L-14 4 Z M-11 -4 L-7 -5 L-6 4 L-10 5 Z',color);
          path('M-15 4 L-8 -4 M-10 -3 L-8 3',null,steel,.85);
        }
        circle(0,0,5.6,ink,border,1.3);
        path('M-3 -5 L2 -6 L6 -3 L6 2 L2 -3 Z',accent);
        path('M0 -2 L4 -1 L4 1 L1 0 M0 2 L4 3 L2 4 Z',light);
      }
    }
    function head() {
      const [hair,detail,face]=headArt[id]||headArt.kuro;
      const crown=boosted||paleHair.has(id)?white:id==='thor'?red:id==='hikari'?'#ef7828':id==='kaede'?'#b31d2e':ink;
      circle(0,0,13.3,ink,border,3.5);
      circle(0,0,13.3,ink,color,1.25);
      path(hair,crown,border,3);
      path(hair,crown,color,1.35);
      path(detail,paleHair.has(id)||boosted?color:id==='thor'?'#ff804e':rose);
      path(face,id==='vex'?accent:color);
      legendHead();
      spiritHead();
      if(id==='onyx') {
        path('M-18 -16 L-21 -14 L-18 -12 L-15 -14 M-11 -7 L-9 -12 L-7 -11 Z M17 -17 L20 -16 L18 -14 Z',accent);
      }
      if(id==='nami') {
        path('M-32 -4 L-4 -25 L35 -1 Q1 1 -32 -4 Z',ink,border,3);
        path('M-32 -4 L-4 -25 L35 -1 Q1 1 -32 -4 Z',ink,color,1.6);
        path('M-24 -5 L-4 -21 L-16 -5 Z M-3 -21 L7 -4 L12 -4 Z',light);
        path('M-32 -4 L-15 -5 L35 -1 Q9 1 -32 -4 Z',accent);
      }
      if(id==='mika') {
        path('M-12 -11 Q-26 -4 -22 -16 L-13 -13 Q-13 -23 -7 -20 L-11 -11 Z M7 -15 L2 -23 Q8 -25 8 -16 L14 -22 L17 -16 Z',color,border,1);
        circle(-12,-11,4,color,ink,1.2);
        circle(7,-15,3.5,color,ink,1.2);
        star(-12,-11,3,3);
      }
      if(id==='ren') {
        path('M-16 -9 L13 -8 L14 -5 L-16 -5 Z',color);
        path('M0 -6 L5 -11 L10 -6 L5 -3 Z',white,ink);
      }
      if(id==='akari') {
        ctx.save();
        ctx.translate(-15,-11);ctx.rotate(-.58);ctx.scale(.69,.69);
        path('M-9 -17 L0 -10 L12 -11 L20 -19 L15 -6 L17 0 L9 13 L1 11 L-7 3 L-5 -3 Z',white,border,1.6);
        path('M-7 -14 L0 -8 L-4 -7 Z M17 -14 L12 -7 L14 -7 Z M2 -9 L6 -5 L9 -9 L7 -1 Z M-5 3 L2 4 L-1 5 L4 9 L-1 7 Z M12 4 L16 2 L12 6 Z',color);
        path('M-3 -3 L6 0 L5 3 L0 2 Z M10 0 L15 -4 L13 1 L10 2 Z M5 7 L10 7 L8 10 Z',border);
        ctx.restore();
      }
      if(id==='yuki') {
        path('M-11 -13 L-15 -26 L-7 -21 L-3 -32 L3 -20 L10 -26 L8 -14 L-3 -9 Z',color,border,1.5);
        path('M-11 -21 L-6 -17 L-3 -29 L1 -17 L7 -22 L5 -15 L-3 -12 Z',white);
      }
      if(raiko||id==='zero') {
        circle(-12,0,5.8,ink,color,1.25);
        circle(-12,0,3,color);
      }
      if(pose!=='ko') {
        glow(4,1,11);
        if(raiko){
          path('M-8 -6 L7 -1 L17 -5 L15 1 L7 4 L-6 1 Z',border,color,1.2);
          path('M-7 -4 L7 0 L16 -3 L13 1 L7 3 L-6 0 Z',color);
          path('M-4 -2 L7 1 L14 -1 L7 2 Z',white);
        } else path(eyes,white,color,.95);
      }
    }
    function collar() {
      const scarf=id==='kuro'||id==='ryujin'||id==='nami'||id==='zero'||id==='wukong'||id==='rei'||id==='kaede'||id==='yoru';
      if(id==='merlin'||id==='thor') return;
      path('M-13 -8 L-4 -4 L13 -3 L9 5 L-7 4 L-12 1 Z',scarf?color:ink,border,1.8);
      path('M-13 -8 L-4 -4 L13 -3 L9 -1 L-6 -2 Z',scarf?white:accent);
      path('M-10 -1 L8 3 L-1 3 Z',scarf?ink:rose);
      if(id==='yuki') path('M-14 -9 L-7 -5 L-7 -8 L2 -2 L13 -4 L9 1 L4 5 L-3 3 L-9 3 Z',white,color);
      if(id==='susanoo'||id==='daichi'||id==='shiro') {
        for(let i=-2;i<=2;i++) {
          const x=i*5.5,y=4-i*i*1.6;
          circle(x,y,3.4,id==='susanoo'?'#30efad':ink,id==='susanoo'?ink:color);
          circle(x+1,y-1,1,id==='susanoo'?ink:color);
        }
      }
      if(egyptian.has(id)) {
        path('M-11 -4 Q0 5 11 -3 L7 3 L2 7 L-10 1 Z',gold,border,1.3);
        circle(3,3,3,id==='ra'?red:color,ink);
      }
    }
    function portrait() {
      ctx.save();
      ctx.translate(headX,headY);
      ctx.rotate(tilt);
      sprite(parts.head,head);
      if(dash || boosted || strike&&pop>.55) {
        poly([[5,1],[-28-flowing*14,-6+sin(t*22)*4],[-5,2]],rose);
        star(3,1,boosted?18:10,4);
      } else if(pose!=='ko'&&!flashed) {
        const trail=running?21:9+sin(3*t)*3;
        poly([[5,2],[-trail,-3+sin(7*t)*2],[-3,0]],rose);
        star(2,1,5+2*sin(t*4),2);
      }
      ctx.restore();
      if(headOnly) return;
      // Raised collar overlaps the chin.
      ctx.save();ctx.translate(sx,sy-2);ctx.rotate(lean*.3);
      sprite(parts.collar,collar);
      ctx.restore();
    }

    // A fading trail or a clone needs only the silhouette. Trace both sides
    // in one pass per line width, using the same joints and grip as the hero.
    function silhouette() {
      const backKnee=kneeAt([bx,by]),frontKnee=kneeAt([fx,fy]);
      const far=[sx+3,sy+2],near=[sx-3,sy+2];
      const farElbow=elbowAt(far,[ax,ay],false),nearElbow=elbowAt(near,[cx,cy],true);
      ctx.strokeStyle=ctx.fillStyle=color;
      ctx.beginPath();
      ctx.moveTo(bx,by);ctx.lineTo(backKnee[0],backKnee[1]);ctx.lineTo(hx,hy);
      ctx.lineTo(frontKnee[0],frontKnee[1]);ctx.lineTo(fx,fy);
      ctx.lineWidth=legWidth+2;ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(bx,by);ctx.lineTo(bx+9,by+2);
      ctx.moveTo(fx,fy);ctx.lineTo(fx+9,fy+2);
      ctx.lineWidth=7;ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(hx,hy);ctx.lineTo(sx,sy);
      ctx.lineWidth=17;ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(ax,ay);ctx.lineTo(farElbow[0],farElbow[1]);ctx.lineTo(far[0],far[1]);
      ctx.moveTo(cx,cy);ctx.lineTo(nearElbow[0],nearElbow[1]);ctx.lineTo(near[0],near[1]);
      ctx.lineWidth=armWidth+2;ctx.stroke();
      if(blade) {
        if(twins.has(id)) sword([ax,ay],false);
        sword([cx,cy],true);
      }
      const r=onyx||raiko?9:5.6;
      ctx.beginPath();
      ctx.arc(ax,ay,r,0,PI*2);
      ctx.moveTo(cx+r,cy);ctx.arc(cx,cy,r,0,PI*2);
      ctx.moveTo(headX+14.4,headY);ctx.arc(headX,headY,14.4,0,PI*2);
      ctx.fill();
      ctx.translate(headX,headY);ctx.rotate(tilt);
      path((headArt[id]||headArt.kuro)[0],color);
      if(id==='nami') path('M-32 -4 L-4 -25 L35 -1 Z',color);
    }

    if(headOnly) {
      portrait();
      ctx.restore();
      return;
    }
    if(ghost) {
      hanging();
      silhouette();
      ctx.restore();
      return;
    }
    if(!flashed&&pose!=='ko'&&ctx.globalAlpha===1&&typeof document!=='undefined'&&document.createElement) {
      sheet=costume();
    }
    attackEffects();
    hanging();
    leg([bx,by],false);
    leg([fx,fy],true);
    arm([ax,ay],false);
    chest();
    portrait();
    arm([cx,cy],true);
    if(scan){
      const hand=[cx,cy],foot=[fx,fy],anchor=[sx-3,sy+2];
      FractureFX.skeleton(ctx,injury,hip,shoulder,[headX,headY],tilt,
        kneeAt(foot),foot,elbowAt(anchor,hand,true),hand)
    }
    if(pose==='guard') {
      const k=sin(t*14)*2;
      glow(30,-55,24);
      line([[22,-83],[36+k,-70],[37+k,-43],[24,-30]],rose,4);
      line([[22,-83],[36+k,-70],[37+k,-43],[24,-30]],white,1);
    }
    ctx.restore();
  }
  return {render,step};
})();
function drawFighter(ctx,f,t,ghost=false,injury) {
  fighterRig.render(ctx,f,t,ghost,false,injury);
}
function drawFighterHead(ctx,hero,t) {
  fighterRig.render(ctx,{hero,pose:'idle',ground:true},t,false,true);
}
function stepFighterPose(f,t,dt) {
  fighterRig.step(f,t,dt);
}
