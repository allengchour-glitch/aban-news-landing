(() => {
  'use strict';
  // Physik in Metern und Sekunden. Der Gastgeber berechnet die verbindliche Reihenfolge.
  const $ = (id) => document.getElementById(id),
    put = (id, t) => ($(id).textContent = t);
  const { sin, cos, abs, min, max, floor, PI, exp } = Math,
    TAU = 2 * PI;
  const eight = (f) => Array.from({ length: 8 }, (_, i) => f(i));
  const names = ['Korallenbucht', 'Glutpass', 'Neonhafen', 'Inselmarathon', 'Skyloop', 'Sturmkap GP'],
    colors = ['#16dcef', '#ff4771', '#ffb825', '#a486ff', '#83e346', '#ff783b', '#f584df', '#e7ffff'];
  const extras = ['', 'TURBO', 'SCHILD', 'WELLE', 'KOMET', 'MAGNET', 'PHANTOM', 'WIRBEL', 'ÖL', 'RAKETE'],
    tones = [
      '#9cb6d6',
      '#61f29d',
      '#41e6ff',
      '#499bff',
      '#ffb840',
      '#ff6192',
      '#ba91ff',
      '#ff7058',
      '#55ffdb',
      '#ff5c9c',
    ],
    hints = [
      '',
      'Beschleunigt für knapp zwei Sekunden auf bis zu 176 km/h.',
      'Behebt 25 Schadenspunkte, hebt Bremswirkungen auf und schützt fünf Sekunden.',
      'Bremst ungeschützte Karts bis zu 48 Meter vor dir.',
      'Bis zu 216 km/h. Mit Turbo innerhalb von 1,5 Sekunden kommst du auf 250 km/h.',
      'Zieht Extras und Turbofelder zehn Sekunden lang aus allen Spuren an.',
      'Vier Sekunden Schutz. Überhole dicht neben dem Gegner für einen Schub.',
      'Hinterlässt einen Strudel, der das nächste Fahrzeug auf deiner Spur bremst.',
      'Hinterlässt 12 Sekunden lang eine rutschige Ölspur hinter dir. Nur im Chaosrennen.',
      'Jagt Platz 1. Wenn du führst, behältst du die Rakete. Schild oder Phantom wehren sie ab.',
    ],
    // Eine Silhouette pro Extra für Auswahl, Anzeige und schwebende Kristalle.
    symbols = [
      'M5 14H27V18H5Z',
      'M2 5H10L18 16 10 27H2L10 16ZM15 5H23L31 16 23 27H15L23 16Z',
      'M16 1L29 6V14Q29 25 16 31Q3 25 3 14V6ZM16 6V25Q24 21 24 14V10Z',
      'M1 12Q8 4 16 10T31 9V15Q24 22 16 16T1 17ZM1 21Q8 13 16 19T31 18V24Q24 31 16 25T1 26Z',
      'M1 12L12 16 10 7 17 11 18 1Q29 13 29 20A10 10 0 0 1 12 27ZM20 15L18 20 13 20 17 23 16 28 20 25 24 28 23 23 27 20 22 20Z',
      'M3 3H11V17A5 5 0 1 0 21 17V3H29V17A13 13 0 1 1 3 17ZM5 9V12H9V9ZM23 9V12H27V9Z',
      'M3 29V15A13 13 0 0 1 29 15V29L22 25 16 30 10 25ZM7 13Q7 20 14 19L13 16ZM25 13Q25 20 18 19L19 16Z',
      'M1 7Q15 0 31 7L28 12Q16 8 4 12ZM5 15Q15 11 27 15L23 20Q16 18 9 21ZM10 24Q16 21 22 23L14 31Z',
      'M16 1 Q14 6 8 14 C-5 33 37 38 24 14 Q18 6 16 1Z M9 18 Q12 24 17 25 Q9 28 9 18Z',
      'M29 2 Q16 1 10 13 L3 14 1 21 8 20 12 24 11 31 18 29 19 22 Q31 15 29 2Z M17 11 A3.5 3.5 0 1 0 24 11 A3.5 3.5 0 1 0 17 11 M6 22 10 26 2 30Z',
    ],
    glyphs = symbols.map((path) => new Path2D(path)),
    timers = [
      'shove',
      'ringOut',
      'recover',
      'ramFlash',
      'slipTime',
      'oilSlip',
      'hop',
      'flare',
      'impact',
      'service',
      'surge',
      'chainTime',
      'pulse',
      'halo',
      'duck',
      'dash',
      'cool',
      'b',
      'z',
      'h',
      'j',
      'comet',
      'phase',
      'magnet',
      'wave',
      'vortex',
      'grace',
      'hyper',
    ],
    slotsAt = [-5.35, 0, 5.35],
    points = [15, 12, 10, 8, 6, 4, 2, 1];
  const mod = (v, l) => ((v % l) + l) % l,
    clip = (x, a, b) => max(a, min(x, b)),
    now = () => performance.now() / 1000;
  let S,
    L,
    finish,
    step,
    long,
    sky,
    gp,
    me = 0,
    live = false,
    keys = 0,
    edge = 0,
    mode = 0,
    seq = 0,
    clock = 0,
    physicsStamp = now(),
    starter = 4;
  // Startfeld und Effektstärke bleiben lokal. Online gelten immer acht Plätze.
  function remember(el, fallback) {
    const key = 'coast4-' + el.id;
    let value;
    try {
      value = localStorage.getItem(key);
    } catch {}
    el.value = Array.from(el.options).some((o) => o.value === value) ? value : String(fallback);
    el.addEventListener('change', () => {
      try {
        localStorage.setItem(key, el.value);
      } catch {}
    });
  }
  const bots = $('bots'),
    effectSelect = $('effects');
  remember(bots, 7);
  remember(effectSelect, matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 2);
  let effects = Number(effectSelect.value);
  effectSelect.onchange = () => (effects = Number(effectSelect.value));
  function chooseBots() {
    $('fewer').disabled = bots.value === '0';
    $('more').disabled = bots.value === '7';
    put('solo', bots.value === '0' ? 'Zeitfahren' : 'Solo starten');
  }
  for (const id of ['fewer', 'more'])
    $(id).onclick = () => {
      bots.selectedIndex = clip(bots.selectedIndex + (id === 'more' ? 1 : -1), 0, 7);
      bots.dispatchEvent(new Event('change'));
    };
  bots.onchange = chooseBots;
  chooseBots();
  function icon(id) {
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg'),
      path = document.createElementNS(ns, 'path');
    svg.setAttribute('viewBox', '0 0 32 32');
    svg.setAttribute('aria-hidden', 'true');
    path.setAttribute('d', symbols[id]);
    path.setAttribute('fill', 'currentColor');
    path.setAttribute('fill-rule', 'evenodd');
    svg.append(path);
    return svg;
  }
  function loadout(id) {
    starter = id;
    const title = $('chosen');
    title.textContent = extras[id];
    title.style.color = tones[id];
    put('hint', hints[id]);
    for (const [i, b] of Array.from($('powers').children).entries())
      b.setAttribute('aria-pressed', String(i + 1 === id));
  }
  for (let i = 1; i < extras.length; i++) {
    const button = document.createElement('button');
    button.type = 'button';
    button.style.setProperty('--item', tones[i]);
    button.title = extras[i] + ' · ' + hints[i];
    button.setAttribute('aria-label', extras[i]);
    button.append(icon(i));
    if (i >= 8) button.append(document.createTextNode(extras[i]));
    button.onclick = () => loadout(i);
    $('powers').append(button);
  }
  loadout(starter);
  // Nur bei einem Wechsel der beiden Plätze neue Symbole anlegen.
  function inventory(c) {
    if ($('inventory').hidden !== !!c.w) $('inventory').hidden = !!c.w;
    for (const key of ['useItem', 'swapItem']) {
      const swap = key === 'swapItem',
        id = swap ? c.reserve : c.e,
        button = $(key);
      if (button.dataset.item === String(id)) continue;
      button.dataset.item = id;
      button.style.setProperty('--item', tones[id]);
      button.querySelector('.symbol').replaceChildren(icon(id));
      button.querySelector('b').textContent = extras[id] || 'LEER';
      button.title = id ? hints[id] : 'Fahre durch einen Kristall.';
      button.setAttribute('aria-label', id ? extras[id] + (swap ? ' tauschen' : ' einsetzen') : 'Platz leer');
      button.setAttribute('aria-disabled', String(!id));
      if (!swap) {
        $('extraKey').classList.toggle('ready', !!id);
        $('extraKey').setAttribute('aria-disabled', String(!id));
        $('extraKey').setAttribute('aria-label', id ? extras[id] + ' einsetzen' : 'Kein Extra');
        $('extraKey').style.setProperty('--item', tones[id]);
      }
    }
  }
  // Skyloop besteht aus zwei 900-m-Abschnitten. Distanz entlang der Fahrbahn,
  // unabhängig vom Kamerawinkel, ist auch im Looping das Maß für die Platzierung.
  const skyThemes = [1, 3, 0, 2, 4, 5],
    skyLength = 1800,
    launchTime = 1.64;
  const sectorSize = () => (gp ? 1500 : 900);
  const sectorAt = (d) => floor(d / sectorSize());
  const partAt = (d) => mod(d, sectorSize());
  const hasLoop = (d) => !gp || sectorAt(d) % 2 === 0;
  const loopAt = (d) => (hasLoop(d) ? partAt(d) - 450 : 400);
  const splitIndex = (n) => mod(n, 20) - (gp ? 6 : 0);
  // Die Kurven werden einmal pro Meter abgetastet. Durch die flachen
  // Übergänge stimmen die Tangenten an den Sektorgrenzen überein.
  const gpRoutes = Array.from({ length: 6 }, (_, i) => {
    const sign = [1, -1, -1, 1, 1, -1][i];
    const lap = floor(i / 2);
    const points = [
      [8, 56, 0.94],
      [53, 113, -1.3 - lap * 0.11],
      [108, 173, 0.76 + lap * 0.13],
      [743, 813, 1.63],
      [812, 868, -0.89],
      [937, 1010, 0.62],
      [1028, 1148, -1.34],
      [1196, 1279, -1.65],
      [1275, 1335, 1.02],
      [1338, 1442, 2.45],
      [1438, 1496, -0.92],
    ];
    if (i % 2)
      points.push(
        [320, 392, -1.25],
        [389, 474, 1.48],
        [496, 570, -1.53],
        [575, 681, 2.19],
        [672, 740, -1.19],
      );
    const angle = new Float32Array(1501);
    for (const [a, b, turn] of points)
      for (let x = a + 1; x <= 1500; x++) angle[x] += sign * turn * ease((x - a) / (b - a));
    return angle;
  });
  const headings = [0];
  for (const row of gpRoutes) headings.push(headings.at(-1) + row[1500]);
  function gpHeading(d) {
    const sector = sectorAt(d),
      idx = mod(sector, 6);
    const part = partAt(d),
      n = floor(part),
      row = gpRoutes[idx];
    return headings[6] * floor(sector / 6) + headings[idx] + row[n] + (row[n + 1] - row[n]) * (part - n);
  }
  const gpTurns = gpRoutes.map((a) =>
    Float32Array.from(a, (_, i) => (a[min(i + 1, 1500)] - a[max(0, i - 1)]) * 0.5),
  );
  function gpCurve(d) {
    const road = gpTurns[mod(sectorAt(d), 6)],
      x = partAt(d),
      n = floor(x);
    return road[n] + (road[n + 1] - road[n]) * (x - n);
  }
  function ridge(d) {
    const m = partAt(d);
    return (
      3.8 * (ease((m - 747) / 104) - ease((m - 868) / 90)) +
      5.6 * (ease((m - 1110) / 133) - ease((m - 1243) / 132)) -
      (hasLoop(d) ? 0 : 3.8 * (ease((m - 315) / 90) - ease((m - 625) / 100)))
    );
  }
  // Ein Gezeitentor pro Weggabelung, drei weitere im Glastunnel.
  // Die Krabben bewegen sich auf allen Geräten nach der Rennuhr.
  const offshore = [998, 1320],
    lagoon = [430, 538, 672, ...offshore];
  const obstacles = (d) => (hasLoop(d) ? offshore : lagoon);
  function crabLane(d, mark, time) {
    const leg = sectorAt(d);
    if (mark === 998) return side(d) * 4.35;
    const bias = mark === 430 ? 2 : mark === 538 ? -2 : 0;
    return bias + 4.85 * sin(time * (0.79 + 0.08 * floor(leg / 2)) + mark * 0.37 + leg);
  }
  function crossCrab(c, d, dt) {
    if (protectedKart(c) || c.w) return;
    const x = partAt(d),
      dist = c.d - d;
    for (const mark of obstacles(d)) {
      if (x >= mark || x + dist < mark) continue;
      const diff = abs(c.x - crabLane(d, mark, S.t + (dt * (mark - x)) / dist));
      if (diff < 2.62) {
        impact(c, c.v * 0.32);
        c.v *= 0.68;
        slow(c);
      } else if (diff < 3.48) {
        stunt(c, 3);
        c.b = max(c.b, 0.75);
      }
    }
  }
  function progressRatio(c) {
    if (!gp || !c.path || c.path !== side(c.d)) return 1;
    const mark = partAt(c.d);
    return 1 - ease(min(mark - 900, 1200 - mark) / 30) / 6;
  }
  function gpAim(c, aim) {
    const x = partAt(c.d);
    if (x >= 837 && x < 1182) {
      const risk = mod(sectorAt(c.d) + c.i * 2, 5) < (c.i >= 4 ? 4 : 2);
      return 4.35 * (c.path || side(c.d) * (risk ? 1 : -1));
    }
    if (!protectedKart(c)) {
      for (const m of obstacles(c.d)) {
        const gap = m - x;
        if (gap <= 0 || gap > 40 || m === 998) continue;
        const dest = crabLane(c.d, m, S.t + gap / max(20, c.v));
        if (abs(aim - dest) < 3.75 || abs(c.x - dest) < 3.2)
          return clip(dest + (dest > 1 ? -4.65 : dest < -1 ? 4.65 : c.x < dest ? -4.65 : 4.65), -6.2, 6.2);
      }
    }
    return aim;
  }
  const airtime = (c) => c.flight || (sky && partAt(c.d) >= 225 && partAt(c.d) < 375 ? launchTime : 0.84);
  const jumpFraction = (c) => clip(c.j / airtime(c), 0, 1);
  const onRamp = (n) => sky && mod(n, gp ? 20 : 12) === 3;
  const reserved = (n) => sky && hasLoop(n * step) && mod(n, gp ? 20 : 12) >= 5 && mod(n, gp ? 20 : 12) <= 9;
  const skyRingAt = (d) => [0, -3.65, 3.65, 0, -3.65, 3.65][mod(sectorAt(d), 6)];
  const loopMax = 95,
    apexWindow = 28;
  const summitOpen = (c) => sky && abs(loopAt(c.d) - 90) < apexWindow && !c.pulse;
  const raceLimit = (a) => (a === 3 ? 1800 : a === 5 ? 660 : a === 4 ? 360 : 210);
  const courseDistance = (a) => (a === 3 ? 24000 : a === 5 ? 9000 : a === 4 ? 3 * skyLength : 2880 + 360 * a);
  function skyHeading(d) {
    const bend = floor((d + 155) / 900),
      p = ease((d + 155 - bend * 900) / 310);
    return (bend + p) * PI + (bend % 2 ? -0.44 : 0.4) * sin(TAU * p);
  }
  function skyAim(c, aim) {
    const section = partAt(c.d);
    if (section >= 166 && section <= 259) return skyRingAt(c.d) + (c.i === 0 ? 0 : 1.4 * sin(c.i * 11));
    if (hasLoop(c.d) && section > 385 && section < 725) return ((c.i % 4) - 1.5) * 3;
    return gp ? gpAim(c, aim) : aim;
  }
  function skyVelocity(c, tap, dt, v, top, brake) {
    const s = loopAt(c.d);
    const ramp = partAt(c.d) - 187;
    if (!S.sport && ramp >= 0 && ramp < rampSpan && !c.j) c.v = max(c.v, 7 + 27 * ease(ramp / rampSpan));
    if (S.sport && c.j) return;
    if (c.j && airtime(c) > 1) c.v = max(c.v, 28);
    if (s >= -70 && s < 180) {
      if (tap & 8 && summitOpen(c)) {
        c.pulse = 2;
        c.apex++;
        c.b = max(c.b, 2.3);
        stunt(c, 2);
      }
      // Die Schiene übernimmt den Vortrieb auf der Geraden. Die normale
      // Verzögerung würde sonst in jedem Schritt den Schub wieder aufzehren.
      const grade = sin((max(0, s) * TAU) / 180);
      const launch = c.z ? 42 : c.pulse ? loopMax : 72 + (top - 34) * 0.39;
      const target = launch + (32 - launch) * brake;
      const rate = c.pulse && !c.z ? 5.2 - brake * 3 : s < 0 ? 2.9 : 2.2;
      c.v = clip(v + (target - v) * (1 - exp(-dt * rate)) - 9.81 * grade * dt, s < 0 ? 0 : 30, loopMax);
    } else if (s >= 180 && s < 275 && v > top && !(c.k & 4) && !c.z) {
      // Ausrollen, bis vor der ersten Kurve wieder die normale Haftung gilt.
      const drag = 0.48 + 2.42 * ease((s - 182) / 78);
      c.v = top + (v - top) * exp(-dt * drag);
    }
  }
  function ringCrossing(c, d) {
    const meter = partAt(d);
    if (meter < 257 && meter + c.d - d >= 257 && c.j && abs(c.x - skyRingAt(d)) < 2.6) {
      if (S.sport && Math.hypot(c.x - skyRingAt(d), flyingHeight(c) + 0.65 - 8.38) > 2.86) return;
      c.rings++;
      c.halo = 1.2;
      c.b = max(c.b, 2.75);
      stunt(c, 4);
    }
  }
  const rampRise = 4.6,
    rampSpan = 38;
  function rampHeight(m) {
    return rampRise * clip(m / rampSpan, 0, 1) ** (S.sport ? 2 : 3);
  }
  function rampGradient(m) {
    const power = S.sport ? 2 : 3;
    return ((power * rampRise) / rampSpan) * clip(m / rampSpan, 0, 1) ** (power - 1);
  }
  function jumpTime(v) {
    // Freier Fall von der Schanzenhöhe. Die Vertikalkomponente folgt der
    // Tangente, bei Turbo begrenzt sie die Reichweite vor dem Looping.
    const vz = min(9.1, v * rampGradient(rampSpan));
    return (vz + Math.sqrt(vz * vz + 2 * gravity * rampRise)) / gravity;
  }
  function launchHeight(d) {
    const x = partAt(d);
    return x >= 187 && x < 225 ? rampHeight(x - 187) : 0;
  }
  function flyingHeight(c) {
    const j = jumpFraction(c),
      elapsed = 1 - j;
    if (S.sport) {
      const duration = airtime(c);
      return (duration > 0.9 ? rampRise * j : 0) + 0.5 * gravity * duration * duration * j * elapsed;
    }
    if (airtime(c) < 1) return 4 * 2.65 * j * elapsed;
    // Am Absprung entspricht die Steigung der Rampentangente. Der
    // Geschwindigkeitseinfluss klingt bis zur Landung weich ab.
    const tangent = ((partAt(c.d) - 225) * 3 * rampRise) / rampSpan;
    return j * (rampRise + 25 * elapsed) + j ** 3 * (tangent - (25 - rampRise) * elapsed);
  }
  function kartLift(c) {
    if (!c.j) return 0;
    return flyingHeight(c) * (airtime(c) > 1 ? 0.43 : 1);
  }
  function track() {
    gp = S.a === 5;
    sky = gp || S.a === 4;
    long = S.a === 3;
    L = long ? 24000 : gp ? 3000 : sky ? skyLength : 960 + S.a * 120;
    finish = long ? L : 3 * L;
    step = long ? 100 : sky ? 75 : L / 12;
  }
  // d = Weg, x = Spur, v/u = Längs- und Quergeschwindigkeit, w = Zielzeit.
  // b/h/j/z sind Restzeiten für Turbo, Schild, Sprung und Welle.
  function fresh(a = mode === 0 ? 3 : mode >= 5 ? mode - 1 : max(0, mode - 2), p, size = 8) {
    S = {
      sport: $('handling').value === 'sport',
      oil: [],
      rocket: null,
      rocketSeq: 0,
      rocketReady: 0,
      a,
      p: p || Array(size).fill(0),
      id: ++seq,
      m: mode,
      starter,
      t: -3,
      end: raceLimit(a),
      done: false,
      pause: false,
      c: Array.from({ length: size }, (_, i) => ({
        i,
        d: -3 - floor(i / 2) * 4.98,
        x: i % 2 ? 2 : -2,
        v: 0,
        u: 0,
        b: 0,
        h: 0,
        j: 0,
        r: 0,
        slide: 0,
        hop: 0,
        tier: 0,
        flare: 0,
        rack: 0,
        yaw: 0,
        spin: 0,
        hitSide: 0,
        hitEnd: 0,
        hitPower: 0,
        hitKind: 0,
        hitSeq: 0,
        hitDelta: 0,
        back: 0,
        shove: 0,
        ramBy: 0,
        ramSide: 0,
        ramSpeed: 0,
        ringOut: 0,
        recover: 0,
        ramFlash: 0,
        knockouts: 0,
        slipTime: 0,
        loadLong: 0,
        loadSide: 0,
        flight: 0,
        oilSlip: 0,
        oily: 0,
        noseL: 0,
        noseR: 0,
        doorL: 0,
        doorR: 0,
        tailL: 0,
        tailR: 0,
        scrape: 0,
        damage: 0,
        impact: 0,
        service: 0,
        f: 0,
        e: starter,
        reserve: 0,
        used: 0,
        usedAt: -10,
        comet: 0,
        hyper: 0,
        phase: 0,
        magnet: 0,
        wave: 0,
        grace: 0,
        vortex: 0,
        vd: 0,
        vx: 0,
        k: 0,
        w: 0,
        z: 0,
        s: 0,
        split: 0,
        last: 0,
        path: 0,
        pro: 0,
        flash: 0,
        roll: 0,
        dash: 0,
        cool: 0,
        dir: 1,
        axis: 0,
        surge: 0,
        chain: 0,
        chainTime: 0,
        chainMove: 0,
        duck: 0,
        quacks: 0,
        rings: 0,
        apex: 0,
        pulse: 0,
        halo: 0,
      })),
    };
    track();
  }
  function yaw(d) {
    const t = (d * TAU) / L,
      a = S.a;
    if (gp) return gpHeading(d);
    if (sky) return skyHeading(d);
    if (long) return t + 2.3 * sin(8 * t) + 0.94 * sin(34 * t) + 0.33 * cos(122 * t) + 0.12 * sin(246 * t);
    return (
      t -
      (L / TAU) *
        (0.006 * cos(2 * t) +
          ((0.009 + a * 0.003) * cos((6 + a * 2) * t + a)) / (6 + a * 2) -
          0.00125 * sin(4 * t))
    );
  }
  function curve(d) {
    return gp ? gpCurve(d) : (yaw(d + 1) - yaw(d - 1)) * 0.5;
  }
  function arch(n) {
    return n % (long || gp ? 20 : 12) === 0;
  }
  function order(cars = S.c) {
    return cars.slice().sort((a, b) => (a.w && b.w ? a.w - b.w : b.d - a.d || a.i - b.i));
  }
  function standings() {
    if (!me || !live || !target) return order();
    return target.ranking ? target.ranking.map((i) => target.c[i]) : order(target.c);
  }
  function side(d) {
    if (gp) return [1, -1, -1, 1, -1, 1][mod(sectorAt(d), 6)];
    return floor(d / 2000) % 2 === 0 ? 1 : -1;
  }
  function divider(d) {
    if (gp) return 1.6 * ease(min(partAt(d) - 900, 1200 - partAt(d)) / 18);
    const x = mod(d, 2000);
    return 1.4 * ease(min(x - 600, 1000 - x) / 18);
  }
  function ease(x) {
    x = clip(x, 0, 1);
    return x * x * (3 - 2 * x);
  }
  function splitPad(n) {
    return (long || gp) && n > 0 && n * step < finish && splitIndex(n) >= 6 && splitIndex(n) <= 9;
  }
  function gate(n) {
    if (onRamp(n)) return 0;
    if (splitPad(n)) return side(step * n) * 4.35;
    if (gp) return arch(n) ? 0 : 4.7 * sin(n * 2.38 + sectorAt(n * step));
    if (long) return arch(n) ? 0 : 5 * sin(n * 2.61 + 0.75 * cos(n * 0.4));
    return [0, -4, 3.6, -2.5, 4, -4, 1.5, 4, -3, 4, -1, -4][mod(n, 12)] * (S.a === 1 ? -1 : 1);
  }
  function gap(a, b) {
    return long ? b.d - a.d : mod(b.d - a.d + L / 2, L) - L / 2;
  }
  // In jeder Runde liegen dieselben sichtbaren Extras auf den drei Spuren.
  function prize(n, lane) {
    const gateNo = long || gp ? n : mod(n, 12);
    if (S.chaos) {
      const group = floor((gateNo - 1) / 3);
      if (lane === mod(group + 1, 3) && group % 2 === 0) return 8;
      if (lane === mod(group + 2, 3) && group % 3 === 0) return 9;
    }
    return 1 + mod(floor(gateNo / 3) * 3 + lane * 2 + S.a * 2 + 6, 7);
  }
  function pickUp(c, item) {
    if (!c.e) c.e = item;
    else if (!c.reserve) c.reserve = item;
  }
  function collect(c, n) {
    const lane = c.x < -2.675 ? 0 : c.x > 2.675 ? 2 : 1;
    if (!c.magnet && abs(c.x - slotsAt[lane]) > 2.3) return;
    pickUp(c, prize(n, lane));
    if (c.magnet) pickUp(c, prize(n, (lane + 1) % 3));
    // Im hinteren Feld legt die Ente einen zweiten Kristall dazu.
    if (S.chaos && !c.reserve && n % 2 === 0) {
      let ahead = 0;
      for (const rival of S.c) if (rival.d > c.d) ahead++;
      if (ahead * 2 >= S.c.length) pickUp(c, c.e === 4 ? 1 : 4);
    }
  }
  // Nur der Gastgeber zieht die Streiche und legt die beiden Ziele fest.
  // Zeitpunkt und Ergebnis reisen mit dem Rennen, auch bei einer Pause.
  const pranks = ['', 'KLAUENTE', 'LENKCHAOS', 'FLUMMIREIFEN'];
  const prankSeconds = [0, 1.25, 1.85, 2.72];
  function chaosRace() {
    return {
      round: 0,
      kind: 0,
      previous: 0,
      victim: -1,
      thief: -1,
      at: 0,
      next: 3,
      outcome: 0,
      jumps: 0,
      stolen: 0,
    };
  }
  function validChaos(z, size) {
    if (z == null) return true;
    if (
      size < 2 ||
      !integer(z.round, 160) ||
      !integer(z.kind, 3) ||
      !integer(z.previous, 3) ||
      !integer(z.outcome, 4) ||
      !integer(z.stolen, 9) ||
      !integer(z.jumps, 3) ||
      ![z.at, z.next].every((n) => Number.isFinite(n) && n >= 0 && n < 1850)
    )
      return false;
    if (!z.round) return z.kind === 0 && z.victim === -1 && z.thief === -1 && !z.outcome && !z.jumps;
    return (
      z.kind > 0 &&
      integer(z.victim, size - 1) &&
      integer(z.thief, size - 1) &&
      z.victim !== z.thief &&
      z.at >= 2 &&
      z.next >= z.at + 10
    );
  }
  const racing = (c) => !c.w && !c.ringOut && !c.recover;
  function wrongWay(c) {
    const z = S.chaos;
    return z?.kind === 2 && z.victim === c.i && z.outcome === 1 && S.t < z.at + prankSeconds[2] && racing(c);
  }
  // Im Flug und auf der Anfahrt zur Schanze bleiben die Räder ruhig.
  function canBounce(d, v) {
    if (!sky) return true;
    const section = partAt(d);
    return section + 0.84 * v < 185 || section >= (hasLoop(d) ? 735 : 375);
  }
  function chaosStep() {
    const z = S.chaos;
    if (!z) return;
    if (S.t + 1e-7 >= z.next) {
      const group = order().filter(racing);
      if (group.length < 2) {
        z.next += 1;
        return;
      }
      z.victim = group[0].i;
      z.thief = group[group.length - 1].i;
      // Pro Dreiergruppe kommt jeder Streich einmal vor. Auch an der
      // Grenze zweier Gruppen gibt es keine direkte Wiederholung.
      const choices = [1, 2, 3].filter((k) => k !== z.kind && (z.round % 3 !== 2 || k !== z.previous));
      const front = group[0];
      // Wo möglich einen anderen Streich für Schanze und Looping ziehen.
      if (choices.length > 1 && choices.includes(3) && !canBounce(front.d + front.v * 2, front.v))
        choices.pop();
      z.previous = z.kind;
      z.kind = choices[floor(Math.random() * choices.length)];
      z.round++;
      z.at = S.t + 2;
      z.next = z.at + 14 + floor(Math.random() * 5);
      z.jumps = z.outcome = z.stolen = 0;
    }
    const age = S.t - z.at;
    if (!z.round || age < -1e-7 || age > 3) return;
    const first = S.c[z.victim],
      last = S.c[z.thief];
    if (!z.outcome) {
      if (!racing(first) || !racing(last)) {
        z.outcome = 3;
        return;
      }
      // Schild oder Phantom dreht den Spieß um. Dann bekommt die Spitze den Schub.
      const block = first.h || first.phase;
      z.outcome = block ? 2 : 1;
      const lucky = block ? first : last;
      lucky.comet = lucky.hyper = 2.25;
      lucky.z = 0;
      lucky.magnet = max(lucky.magnet, 5);
      if (block) return;
      if (z.kind === 1) {
        // Ist die Tasche voll, wird das geklaute Extra sofort gezündet.
        if (first.e) {
          const item = first.e;
          z.stolen = item;
          first.e = first.reserve;
          first.reserve = 0;
          if (last.reserve) {
            const held = last.e,
              spare = last.reserve;
            last.e = item;
            // Bei vollem Inventar und gesperrtem Extra den Turbo verlängern.
            if (activate(last) === false) last.magnet = 10;
            last.e = held;
            last.reserve = spare;
          } else pickUp(last, item);
        }
        first.b = first.comet = first.hyper = first.surge = first.duck = 0;
        slow(first);
      }
    }
    // Kein zweiter Absprung mitten in einem Flug oder im Looping.
    if (z.kind !== 3 || z.outcome !== 1 || z.jumps === 3 || age + 1e-7 < z.jumps * 0.94) return;
    if (!racing(first) || first.j || first.f || first.phase || first.h || !canBounce(first.d, first.v)) {
      // Schon in der Luft? Diesmal hat die Ente das Nachsehen.
      if (!z.jumps) z.outcome = 4;
      else z.jumps = 3;
      return;
    }
    z.jumps++;
    first.flight = first.r = first.slide = first.hop = first.dash = 0;
    first.j = 0.84;
  }

  // Fahrbahn und Spielzeit gelten für alle. Nur der Host erzeugt neue Spuren.
  function spill(c, life) {
    const d = c.d - 6.7;
    if (!S.chaos || c.j || c.ringOut || c.recover || d < 4 || (sky && !canBounce(d, 10))) return false;
    const x = clip(c.x, -roadEdge + 1.2, roadEdge - 1.2);
    for (const patch of S.oil) {
      if (patch.path === c.path && abs(gap(patch, { d })) < 5 && abs(patch.x - x) < 1.8) {
        patch.until = max(patch.until, S.t + life);
        return true;
      }
    }
    if (S.oil.length >= 10) S.oil.shift();
    S.oil.push({ d, x, path: c.path, born: S.t, until: S.t + life });
    return true;
  }
  // Vorn links, vorn rechts, hinten links, hinten rechts. Die Spur kann
  // nur die beiden Räder einer Seite treffen, etwa beim Anbremsen.
  function oilContact(c) {
    if (c.h || c.phase || c.recover || c.ringOut || c.w) {
      c.oily = c.oilSlip = 0;
      return;
    }
    if (!c.oilSlip) c.oily = 0;
    if (c.j || !S.oil?.length) return;
    let mask = 0;
    for (const patch of S.oil) {
      if (patch.path * c.path < 0 || S.t >= patch.until) continue;
      const y = gap(patch, c),
        x = c.x - patch.x;
      if (abs(y) > 6 || abs(x) > 3.5) continue;
      const sa = sin(c.yaw),
        ca = cos(c.yaw);
      for (let i = 0; i < 4; i++) {
        const arm = i < 2 ? frontArm : -rearArm;
        const side = i % 2 ? halfTrack : -halfTrack;
        const a = (y + ca * arm - sa * side) / 4,
          b = (x + sa * arm + ca * side) / 1.65;
        if (a * a + b * b < 1) mask |= 1 << i;
      }
    }
    if (mask) {
      // Der letzte Film auf den Reifen verschwindet allmählich.
      c.oily = c.oilSlip > 0.62 ? c.oily | mask : mask;
      c.oilSlip = 1.32;
      c.dash = c.r = c.slide = c.hop = 0;
    }
  }
  function slick(c) {
    return c.oilSlip && !c.j && !c.phase && !c.h ? ease(c.oilSlip / 1.08) : 0;
  }
  function film(c) {
    const m = c.oily;
    return slick(c) * ((m & 1) + ((m >> 1) & 1) + ((m >> 2) & 1) + ((m >> 3) & 1)) * 0.25;
  }
  // Die Position bei der Ansage zählt, auch wenn danach jemand überholt.
  function rocketTarget(c) {
    if (!S.chaos || S.rocket || S.t < S.rocketReady || !racing(c)) return null;
    const first = order().find(racing);
    return first !== c ? first : null;
  }
  function launchRocket(c) {
    const first = rocketTarget(c);
    if (!first) return false;
    S.rocket = { id: ++S.rocketSeq, owner: c.i, victim: first.i, at: S.t + 2, outcome: 0 };
    S.rocketReady = S.t + 12;
    return true;
  }
  function roadEvents() {
    for (let i = S.oil.length - 1; i >= 0; i--) if (S.oil[i].until <= S.t) S.oil.splice(i, 1);
    const r = S.rocket;
    if (!r) return;
    const age = S.t - r.at;
    if (age >= 1.35) {
      S.rocket = null;
      return;
    }
    if (r.outcome || age < -1e-7) return;
    const c = S.c[r.victim];
    if (!racing(c)) {
      r.outcome = 3;
      return;
    }
    if (c.h || c.phase) {
      r.outcome = 2;
      return;
    }
    r.outcome = 1;
    // Der Treffer kostet Tempo. Im Flug bleibt die Sprungbahn intakt.
    c.b = c.comet = c.hyper = c.surge = c.duck = 0;
    c.grace = max(c.grace, 2.6);
    if (c.j) {
      c.z = max(c.z, 1.25);
      return;
    }
    const dir = c.u ? Math.sign(c.u) : c.x ? -Math.sign(c.x) : r.id % 2 ? 1 : -1;
    const speed = c.v;
    const shove = min(6.5, speed * 0.26);
    impact(c, min(16, 10 + speed * 0.16), -dir, -1, 0);
    c.v = max(0, speed - min(13, speed * 0.48));
    c.u = clip(c.u + dir * shove, -19, 19);
    c.spin = clip(c.spin - dir * shove * 0.48, -4, 4);
    c.slipTime = max(c.slipTime, 0.64);
    spill(c, 10);
  }
  function validRoadEvents(s) {
    // Spielstände vor Nitro haben weder Öl noch Raketen.
    const r = s.rocket;
    const okTime = (x) => Number.isFinite(x) && x >= 0 && x < 1860;
    if (!Array.isArray(s.oil) || s.oil.length > 10 || !integer(s.rocketSeq, 200) || !okTime(s.rocketReady))
      return false;
    if (!s.chaos && (r || s.oil.length)) return false;
    if (
      !s.oil.every(
        (p) =>
          p &&
          Number.isFinite(p.d) &&
          p.d >= 0 &&
          p.d <= 24000 &&
          Number.isFinite(p.x) &&
          abs(p.x) <= roadEdge &&
          [-1, 0, 1].includes(p.path) &&
          okTime(p.born) &&
          okTime(p.until) &&
          p.until >= p.born &&
          p.until <= s.t + 17,
      )
    )
      return false;
    return (
      r == null ||
      (r.id === s.rocketSeq &&
        r.id > 0 &&
        integer(r.owner, s.c.length - 1) &&
        integer(r.victim, s.c.length - 1) &&
        r.owner !== r.victim &&
        okTime(r.at) &&
        r.at >= s.t - 1.4 &&
        r.at <= s.t + 2.01 &&
        integer(r.outcome, 3))
    );
  }

  function protectedKart(c) {
    return c.h || c.j || c.phase || c.grace || c.ringOut;
  }
  function slow(c) {
    c.z = 1.25;
    // Eine Serie von Treffern soll niemanden dauerhaft ausbremsen.
    c.grace = 3.2;
  }
  // Nur gezielt gezündete Extras kombinieren, keine zufälligen Turbofelder.
  function canCombine(c) {
    return S.t - c.usedAt < 1.5 && ((c.used === 1 && c.e === 4) || (c.used === 4 && c.e === 1));
  }
  function activate(c) {
    const item = c.e,
      hyper = canCombine(c);
    if (item === 8 && !spill(c, 12)) return false;
    if (item === 9 && !launchRocket(c)) return false;
    c.e = c.reserve;
    c.reserve = 0;
    c.used = item;
    c.usedAt = S.t;
    switch (item) {
      case 1:
        c.b = max(c.b, 1.85);
        break;
      case 2:
        repair(c, 25);
        c.h = max(c.h, 5);
        c.z = 0;
        break;
      case 3:
        c.wave = 0.78;
        break;
      case 4:
        c.comet = 2.25;
        break;
      case 5:
        c.magnet = 10;
        break;
      case 6:
        c.phase = 4;
        c.z = 0;
        break;
      case 7:
        c.vortex = 7;
        c.vd = c.d;
        c.vx = c.x;
        break;
    }
    if (hyper) {
      c.comet = c.hyper = 2.25;
      c.b = 0;
    }
  }
  // Erst nach der Bewegung aller Karts auflösen, damit der Schild im selben
  // Simulationsschritt für alle Startplätze gleich reagiert.
  function resolveExtras(dt) {
    for (const c of S.c) {
      if (c.w || c.ringOut || !(c.wave || c.vortex || c.phase)) continue;
      for (const q of S.c) {
        if (q === c || q.w || q.ringOut) continue;
        const distance = gap(c, q);
        const sameRoute = c.path * q.path >= 0;
        if (
          sameRoute &&
          c.phase &&
          !c.recover &&
          !q.recover &&
          distance <= 0 &&
          distance + (c.v - q.v) * dt > 0 &&
          abs(c.x - q.x) < 3.5
        )
          c.b = max(c.b, 1.3);
        if (protectedKart(q)) continue;
        if (sameRoute && c.wave && distance > 0 && distance < 48 && distance <= (0.78 - c.wave) * 95 + 1.2)
          slow(q);
        if (c.vortex && abs(q.x - c.vx) < 2.15 && (!q.path || q.path * c.vx > 0)) {
          const behind = long ? c.vd - q.d : mod(c.vd - q.d + L / 2, L) - L / 2;
          if (behind <= 0 && behind + q.v * dt > 0) {
            slow(q);
            c.vortex = 0;
          }
        }
      }
    }
  }
  function bot(c) {
    // Ein Bot kann erst nach einer kurzen Reaktion gegenlenken.
    if (c.shove > 0.42 + 0.035 * c.i) return 0;
    const skill = c.i + (8 - S.c.length) * 0.5;
    const n = floor(c.d / step) + 1,
      dist = n * step - c.d;
    const line =
      dist < 38 && !arch(n) && (n * 13 + c.i * 7) % 17 < 4 + skill
        ? gate(n)
        : curve(c.d + 20) * 117 + 2.4 * sin(c.i * 5 + c.d * 0.041);
    let aim = line;
    const seg = mod(c.d, 2000),
      sector = floor(c.d / 2000);
    if (long && seg >= 533 && seg < 930) {
      aim = 4.35 * (c.path || side(c.d) * ((sector + c.i) % 3 === 0 ? -1 : 1));
    }
    if (sky) aim = skyAim(c, aim);
    // Nicht erst am Heck ins Ausweichmanöver gehen. Bots wählen eine
    // freie Spur auf der Anfahrt und halten diese bis nach dem Passieren.
    if (!c.path && !c.j && !c.z && dist > 15 && (!sky || partAt(c.d) < 120 || partAt(c.d) > 743)) {
      let nearest = 16;
      for (const q of S.c) {
        if (q === c || q.w || q.ringOut || airborneGap(c, q) || q.path || q.v > c.v + 0.6) continue;
        const z = gap(c, q);
        if (z <= 0 || z >= nearest || abs(q.x - aim) > 2.8 || abs(q.x - c.x) > 3.4) continue;
        const side =
          abs(q.x) > 6 ? -Math.sign(q.x) : abs(c.x - q.x) > 0.35 ? Math.sign(c.x - q.x) : c.i % 2 ? 1 : -1;
        for (const dir of [side, -side]) {
          const lane = q.x + dir * 3.35;
          if (
            abs(lane) > 9.7 ||
            S.c.some((v) => v !== c && v !== q && !v.w && abs(v.x - lane) < 2.5 && abs(gap(c, v)) < 6)
          )
            continue;
          aim = lane;
          nearest = z;
          break;
        }
      }
    }
    const dx = aim - c.x - c.u * (S.sport ? 0.095 + abs(c.u) / 31 : 0.153);
    let k = dx > 0.32 ? 2 : dx < -0.32 ? 1 : 0;
    if (
      (sky && skill > 2 && abs(loopAt(c.d) - 90) < 5 + skill && !c.pulse) ||
      (skill > 3 && c.j > 0.08 && jumpFraction(c) < 0.65) ||
      (!c.j && abs(curve(c.d + 6)) > 0.026 - skill * 0.0015 && c.r < 0.88 && k)
    )
      k |= 8;
    if (c.i > 0 && !c.cool && !c.j && !c.h && !c.phase && !c.path) {
      for (const hazard of S.c)
        if (hazard.vortex && hazard.i !== c.i && abs(hazard.vx - c.x) < 1.6) {
          const distance = gap(c, { d: hazard.vd });
          if (distance > 8 && distance < 14 && (c.i + hazard.i) % 3 !== 0) {
            k |= c.x > 0 ? 64 : 128;
            break;
          }
        }
    }
    // Bots sparen die Welle für Gegner vor ihnen und den Schild für Gefahr auf.
    if (c.e && !(c.k & 16) && S.t > 0.75 + c.i * 0.23 && S.t - c.usedAt > 1.4) {
      const enemy = (ahead) =>
        S.c.some(
          (q) =>
            q !== c &&
            !q.w &&
            c.path * q.path >= 0 &&
            (ahead ? gap(c, q) > 0 && gap(c, q) < 40 && !protectedKart(q) : gap(c, q) < 0 && gap(c, q) > -95),
        );
      const alert = S.rocket?.victim === c.i && !S.rocket.outcome && S.rocket.at - S.t < 0.65;
      if (alert && (c.e === 2 || c.e === 6)) return k | 16;
      if (c.e === 9) {
        if (S.t > 8 + c.i * 0.35 && rocketTarget(c) && !(S.chaos?.round && abs(S.t - S.chaos.at) < 3))
          return k | 16;
        return c.reserve && !(c.k & 32) && c.reserve !== 9 && S.rocketReady - S.t > 2 ? k | 32 : k;
      }
      if (c.e === 8) return c.d > 26 && !c.j && (enemy(false) || c.reserve || S.t > 8) ? k | 16 : k;
      const ready =
        c.e === 3
          ? enemy(true)
          : c.e === 7
            ? enemy(false)
            : c.e === 2
              ? !c.h && (c.z || c.reserve || enemy(false))
              : c.e === 5
                ? !c.magnet
                : c.e === 6
                  ? !c.phase
                  : !c.b && !c.comet;
      if (ready || (c.reserve && !c.comet)) k |= 16;
    }
    return k;
  }
  let personal = null,
    recording = null,
    recordKey = '',
    report = '',
    delta = null;
  // Die Bestfahrt wird an festen 5-Meter-Marken aufgezeichnet.
  function beginRecord(enabled) {
    recording = null;
    personal = null;
    delta = null;
    report = '';
    if (!enabled) return;
    recordKey = (S.sport ? 'coast-v4-sport-' : 'coast-v4-solo-') + S.a;
    recording = [];
    try {
      const r = JSON.parse(localStorage.getItem(recordKey));
      if (
        Array.isArray(r) &&
        r.length === finish / 5 + 1 &&
        r.every(
          (p, i) =>
            Array.isArray(p) &&
            p.length === 3 &&
            p.every(Number.isFinite) &&
            p[0] > 0 &&
            p[0] < 1801000 &&
            (!i || p[0] > r[i - 1][0]) &&
            abs(p[1]) <= roadEdge * 100 &&
            p[2] >= 0 &&
            p[2] <= (sky ? 2400 : 840),
        )
      )
        personal = r;
    } catch {}
  }
  function sample(c, d, x, dt) {
    const n = floor(c.d / 5);
    if (n < 0 || d >= 5 * n || n !== recording.length) return;
    const f = (n * 5 - d) / (c.d - d);
    const m = Math.round((S.t + dt * f) * 1000);
    recording.push([m, Math.round((x + (c.x - x) * f) * 100), Math.round(c.j * 1000)]);
    if (personal) delta = (m - personal[n][0]) / 1000;
  }
  function finishRecord() {
    if (!recording) return;
    if (recording.length === finish / 5 + 1 && S.c[0].w) {
      if (delta === null || delta < 0) {
        try {
          localStorage.setItem(recordKey, JSON.stringify(recording));
          report =
            delta === null
              ? 'Bestfahrt gespeichert'
              : 'Neue Bestfahrt · ' + (-delta).toFixed(3) + ' s schneller';
        } catch {
          report = 'Lokaler Speicher nicht verfügbar';
        }
      } else report = delta === 0 ? 'Bestzeit eingestellt' : 'Noch ' + delta.toFixed(3) + ' s zur Bestfahrt';
    }
    recording = null;
    personal = null;
    delta = null;
  }
  function replay(t) {
    if (!personal || t < 0) return null;
    const m = t * 1000;
    let l = 0,
      r = personal.length - 1;
    if (m < personal[0][0] || m >= personal[r][0]) return null;
    while (r - l > 1) {
      const mid = (l + r) >> 1;
      if (personal[mid][0] > m) r = mid;
      else l = mid;
    }
    const a = personal[l],
      b = personal[r],
      f = (m - a[0]) / (b[0] - a[0]);
    const d = 5 * (l + f),
      x = (a[1] + (b[1] - a[1]) * f) / 100;
    // Die persönliche Bestfahrt ist eine Aufzeichnung. Blende sie
    // aus, sobald sie einen echten Wagen verdecken würde.
    if (S.c.some((q) => !q.w && !q.ringOut && abs(gap(q, { d })) < 6.5 && abs(q.x - x) < 4.1)) return null;
    const j = a[2] + (b[2] - a[2]) * f;
    return {
      i: 0,
      d,
      x,
      j: (b[2] - a[2] > 350 && f < 0.9 ? 0 : j) / 1000,
      u: clip(((b[1] - a[1]) * 10) / (b[0] - a[0]), -18, 18),
      ghost: true,
    };
  }
  const chainMoves = ['', 'DRIFT', 'TRICK', 'KNAPP!', 'TURBOFELD'];
  // Der Gastgeber wertet die Manöver im Physikschritt aus, auch für die Bots.
  function stunt(c, action) {
    if (c.duck || c.w || (c.chainMove === action && c.chainTime > 7.1)) return;
    c.chainMove = action;
    c.chainTime = 8;
    if (++c.chain < 3) return;
    c.chain = c.chainTime = 0;
    c.duck = 2.4;
    c.quacks++;
  }
  function turboPad(c, seconds) {
    c.b = max(c.b, seconds);
    stunt(c, 4);
  }
  // Ein / Aus bewegt die Lenkung mit definierter Geschwindigkeit. Die
  // Stellung des Sticks ist bereits proportional, auch beim Gegenlenken.
  function steeringAngle(c, k, dt, axis, setting) {
    const flip = wrongWay(c) ? -1 : 1;
    const sign = direction(k) * flip;
    if (!sign) return axis * flip;
    if (setting === 2) return sign * min(1, max(0.4, c.axis * sign) + dt * 7.2);
    const fine = setting === 1,
      high = ease((c.v - 30) / 50);
    const travel = max(0, c.axis * sign);
    const start = fine ? 0.105 : 0.24;
    return sign * min(1, max(start, travel) + dt * (fine ? 3.7 : 5.25) * (1 - 0.23 * high));
  }
  const roadEdge = 12,
    shoulderEdge = 10.55,
    dashTime = 0.3,
    dashWidth = 3.55;
  // Integral einer Kosinusrampe. Anfangs- und Endgeschwindigkeit sind null.
  function dashTravel(c, dt) {
    if (!c.dash || dt <= 0) return 0;
    const w = TAU / dashTime,
      t = min(c.dash, dt);
    return (dashWidth / dashTime) * c.dir * (t - (sin(w * c.dash) - sin(w * (c.dash - t))) / w);
  }
  function roadHeight(d) {
    return gp ? ridge(d) : long ? 1.6 * sin((TAU * d) / 600) + 0.5 * sin((TAU * d) / 160) : 0;
  }

  // Nur die Geschwindigkeit senkrecht zur Kontaktfläche geht in den
  // Energieverlust ein. Das Zeitfenster entprellt dauernden Wandkontakt.
  const panels = ['noseL', 'noseR', 'doorL', 'doorR', 'tailL', 'tailR'];
  function dentPanel(c, loss, side, end) {
    const start = end > 0 ? 0 : end < 0 ? 4 : 2;
    const amount = side ? loss : loss * 0.5;
    for (let i = 0; i < 2; i++) {
      if (side && side !== (i ? 1 : -1)) continue;
      const key = panels[start + i];
      c[key] = Math.min(100, (c[key] || 0) + amount);
    }
  }
  // Eine Leitplanke und ein anderer Wagen können im selben Schritt treffen.
  // Nur der Gastgeber rechnet die Physik. Der kurze Kontaktspeicher ist lokal.
  const contacts = new WeakMap();
  function impact(c, speed, side = 0, end = 1, kind = 0, rival = 0) {
    if (c.h || c.phase || c.j || c.w || c.ringOut) return;
    const threshold = kind === 2 ? 2.1 : 3.8;
    const loss = clip((speed * speed - threshold ** 2) * 0.124, 0, 38);
    if (loss < 0.5) return;
    const source = kind === 2 ? rival : kind === 1 ? 9 + side : 9;
    let recent = contacts.get(c);
    if (!recent) contacts.set(c, (recent = []));
    if (c.impact && S.t - recent[source] < 0.32) return;
    recent[source] = S.t;
    dentPanel(c, loss, side, end);
    c.hitKind = kind;
    c.hitSeq = ((c.hitSeq || 0) % 9999) + 1;
    c.hitDelta = min(150, speed);
    c.damage = min(100, (c.damage || 0) + loss);
    c.impact = 0.35;
    c.hitPower = min(1, speed / 17.5);
    // Der seitliche Kraftschluss bricht beim Unfall ein. Bei einem
    // versetzten Treffer verstärkt der Drehimpuls den Schlupf.
    if (speed > 4.6) c.slipTime = max(c.slipTime, clip((speed - 4.6) * 0.046 + abs(c.spin) * 0.042, 0, 0.8));
    c.hitSide = side;
    c.hitEnd = end;
    if (S.sport) {
      // Lastspitze direkt nach dem Stoß, bis sich die Federung beruhigt.
      const shock = min(speed * 1.3, 16);
      c.loadLong = clip(c.loadLong - end * shock, -12, 10);
      c.loadSide = clip(c.loadSide - side * shock, -16, 16);
    }
    if (loss > 7) {
      c.b = c.dash = c.surge = c.comet = c.hyper = c.duck = 0;
    }
    // Nur schwere Blechschäden setzen Öl frei.
    if (kind && loss > 12 && c.damage >= 18) spill(c, 8);
    c.service = 0;
    if (loss > 6) c.r = c.slide = c.hop = 0;
  }
  function repair(c, amount) {
    if (!c.damage) return;
    const remaining = max(0, c.damage - amount);
    for (const key of panels) c[key] = ((c[key] || 0) * remaining) / c.damage;
    c.damage = remaining;
    c.service = 1.25;
  }

  // Sport. Alle Kräfte sind durch die Fahrzeugmasse geteilt und in m/s².
  // Gleicher Kurvenradius wie in der 3D-Straße, auch bei der automatischen Anfahrt.
  const gravity = 9.81,
    halfTrack = 0.81,
    cgHeight = 0.49;
  const turnRate = (d) => 0.64 * curve(d);
  function sportPace(c, maxSpeed, parts) {
    // v² = vZiel² + 2as. Vor einer engen Kurve Gas wegnehmen oder bremsen.
    // Die Linie bestimmt weiterhin der Fahrer. Keine zusätzliche Seitenkraft.
    let square = maxSpeed * maxSpeed;
    const grip = (10.8 + 0.22 * parts[2]) * (1 - 0.0016 * c.damage);
    for (let m = 0; m <= min(88, 20 + 2 * c.v); m += 8) {
      const k = abs(turnRate(c.d + m));
      if (k > 0.002) square = min(square, grip / k + max(0, m - 4) * 13.8);
    }
    return Math.sqrt(square);
  }
  function airDrag(c) {
    return (0.00039 + 0.0000028 * min(75, c.doorL + c.doorR)) * c.v * c.v;
  }
  function sportGrade(d) {
    const x = partAt(d) - 187;
    return (
      (sky && x >= 0 && x < rampSpan ? rampGradient(x) : 0) +
      (long || gp ? (roadHeight(d + 1) - roadHeight(d - 1)) * 0.5 : 0)
    );
  }
  function dirtAt(x) {
    return ease((abs(x) - shoulderEdge + 0.18) / 0.48);
  }
  function shoulderShare(c) {
    if (c.h || c.phase || abs(c.x) < shoulderEdge - 2) return 0;
    const sa = sin(c.yaw),
      half = halfTrack * cos(c.yaw);
    const front = c.x + frontArm * sa,
      rear = c.x - rearArm * sa;
    return (dirtAt(front - half) + dirtAt(front + half) + dirtAt(rear - half) + dirtAt(rear + half)) * 0.25;
  }
  function sportResistance(c) {
    const slope = sportGrade(c.d);
    return 0.16 + airDrag(c) + (gravity * slope) / Math.sqrt(1 + slope * slope) + 0.95 * shoulderShare(c);
  }
  function motorRequest(c, top, parts, pedal, brake, automatic) {
    if (c.j) return 0;
    const v = c.v,
      wear = c.damage * 0.01;
    const coast = 0.39 + 0.012 * v;
    const braking = coast + (10.65 - coast) * brake;
    const drive =
      min(8.15, 163 / max(v, 1)) *
      (1 + 0.05 * parts[1]) *
      (1 - 0.34 * wear) *
      (1 - c.impact * 2.2 * c.hitPower);
    const target = top * (1 - wear * 0.125) * (1 - 0.48 * shoulderShare(c));
    const control = automatic ? sportPace(c, target, parts) : target;
    // Beim Überschreiten der Nenngeschwindigkeit ausrollen. Nur der
    // Kurvenassistent und Hindernisse können aktiv verzögern.
    const assist = c.z || (automatic && control < target - 0.05) ? clip((v - control) * 1.9, 0, 8.6) : 0;
    if (brake || !pedal) return -max(braking, assist);
    if (assist) return -assist;
    const torque = clip((control - v) * 1.55 + 0.16 + airDrag(c), -coast, drive);
    return torque * pedal - coast * (1 - pedal);
  }
  function sportSpeed(c, top, dt, wheels, brake) {
    if (c.j) return c.v - dt * airDrag(c);
    let a = wheels - sportResistance(c);
    if (!brake && !c.z && (c.comet || c.duck || c.surge || c.b)) {
      // Der Extraschub wirkt zusätzlich zum Antrieb, unabhängig vom Reifengrip.
      a +=
        clip((top * (1 - c.damage * 0.00045) - c.v) * 3.9 - a, 0, 32) *
        (1 - shoulderShare(c)) *
        (1 - ease((-wheels - 1.5) / 3.5));
    }
    return c.v + dt * a;
  }

  // Längsdynamik in m/s. Begrenzter Antrieb bei niedriger Geschwindigkeit,
  // Leistungsgrenze bei hohem Tempo. Das Gas kann zum Rollen gelöst werden.
  function traction(c, top, dt, parts, pedal = 1, brake = c.k & 4 ? 1 : 0, wheels = null) {
    if (S.sport)
      return sportSpeed(c, top, dt, wheels ?? motorRequest(c, top, parts, pedal, brake, false), brake);
    const powered = c.comet || c.duck || c.surge || c.b;
    const v = c.v;
    if (c.j) {
      if (powered && top > v && !brake) return v + (top - v) * (1 - exp(-2.9 * dt));
      return v * exp(-0.029 * dt);
    }
    const wear = c.damage * 0.01;
    const slope = long || gp ? (roadHeight(c.d + 1) - roadHeight(c.d - 1)) * 0.5 : 0;
    const gravel = abs(c.x) > shoulderEdge && !c.phase && !c.h;
    const grip = (1 - 0.79 * film(c)) * (1 - 0.16 * wear) * (gravel ? 0.71 : 1) * (1 - 0.52 * driftHeight(c));
    // Verzogenes Seitenblech erhöht den Luftwiderstand. Die Front
    // beeinflusst das Einlenken und das Heck den Halt beim Lastwechsel.
    const drag = 0.24 + (0.00086 + 0.0000028 * min(75, c.doorL + c.doorR)) * v * v + (gravel ? 0.89 : 0);
    const rolling = (0.65 + 0.026 * v) * (1 - pedal);
    const target = top * (1 - wear * (powered ? 0.045 : 0.125));
    const recovery = 1 - c.impact * 2.2 * c.hitPower;
    const motor = (1 + 0.05 * parts[1]) * (1 - 0.34 * wear) * recovery;
    const torque = min(11.9 * grip, motor * min(10.5, 206 / max(1, v)));
    const brakeLimit = 13.1 * grip + min(13, 0.0009 * v * v);
    let driveForce;
    if (brake) driveForce = -brake * brakeLimit;
    else if (c.z || gravel) driveForce = clip((target - v) * 2.4 + drag, -19, torque * pedal);
    else if (powered) driveForce = clip((target - v) * 3.9 + drag, -24, 39);
    else {
      const push = min(torque, max(0, (target - v) * 1.38 + drag)) * pedal;
      // Motorbremse nach einem Turbo, beim Ausrollen nur Fahrwiderstände.
      driveForce = push - min(18, max(0, v - target) * 2.45) * pedal;
    }
    const scrub = c.slide ? 0.87 + 0.49 * abs(c.axis) : (0.32 * abs(c.u)) / 15;
    const next = v + dt * (driveForce - drag - rolling - scrub - 9.81 * slope);
    return clip(next, 0, sky ? loopMax : 70);
  }

  // Kurvendrift. Der kurze Anstellhüpfer entlastet die Reifen, ist aber
  // kein Schanzensprung, der ein Hindernis oder ein anderes Auto überspringt.
  const hopTime = 0.2;
  const driftStage = (r) => (r > 1.57 ? 3 : r > 0.99 ? 2 : r > 0.42 ? 1 : 0);
  const driftColors = ['#cee5ff', '#4bffff', '#ffb729', '#fe6cff'];
  const driftHeight = (c) => {
    const f = c.hop / hopTime;
    return f > 0 && !c.j ? 4 * f * (1 - f) : 0;
  };
  function releaseDrift(c, stage, parts) {
    if (stage) {
      c.b = max(c.b, [0, 0.88, 1.65, 2.42][stage] + parts[3] * 0.08);
      c.flare = 0.56;
      c.tier = stage;
      stunt(c, 1);
    }
    c.r = c.slide = 0;
  }
  function cornerDrift(c, turn, dt, parts) {
    const s = sky ? loopAt(c.d) : -500;
    const blocked =
      c.j ||
      c.z ||
      c.oilSlip > 0.6 ||
      c.dash ||
      c.k & 4 ||
      c.v < 13 ||
      abs(c.x) >= shoulderEdge ||
      (s >= -70 && s < 200);
    if (blocked) {
      c.hop = c.slide = c.r = 0;
      return;
    }
    if (!(c.k & 8)) {
      releaseDrift(c, driftStage(c.r), parts);
      return;
    }
    // Die erste Lenkbewegung bestimmt die Seite. Gegenlenken öffnet
    // den Radius, ohne den aufgebauten Schub sofort zu verwerfen.
    if (!c.slide && abs(turn) >= 0.12 && !c.hop) {
      c.slide = Math.sign(turn);
      c.hop = S.sport ? 0 : hopTime;
    }
    if (!c.slide) return;
    const into = turn * c.slide;
    const bend = (curve(c.d) * 0.72 + curve(c.d + min(9, c.v * 0.19)) * 0.28) * c.slide;
    const corner = ease((bend - 0.0015) / 0.0105);
    // Die Querlast in der Kurve lädt den Turbo. Auf der Geraden kann
    // man ihn kurz halten, aber nicht durch Schlangenlinien aufladen.
    if (corner > 0.01 && c.v > 16 && c.hop < 0.08) {
      c.r = min(1.8, c.r + dt * (0.97 + 0.39 * into + 0.2 * corner) * corner);
    } else c.r = max(0, c.r - dt * (bend < -0.004 ? 1.6 : 0.32));
  }
  // Vier Radaufstandspunkte in Bahnkoordinaten. x und u liegen quer zur Fahrbahn.
  // yaw ist der Winkel zur Tangente, spin die relative Gierrate in rad/s.
  // Gleiche Fahrzeugmasse für alle. Trägheitsmoment pro kg in m².
  const inertia = 1.52,
    frontArm = 1.18,
    rearArm = 1.42;
  // Vereinfachtes Bürstenmodell. Am Kraftmaximum beginnt der Reifen zu
  // gleiten. Darüber fällt die übertragbare Seitenkraft allmählich ab.
  function tireResponse(demand) {
    const x = abs(demand);
    if (x < 0.68) return demand;
    return Math.sign(demand) * (1 - 0.32 * exp(-3.125 * (x - 0.68)) - 0.12 * ease((x - 1.42) / 2.7));
  }
  function sportSteer(c) {
    const speed = max(6, c.v);
    const target = c.rack * min(0.46, 10.8 / speed) * (1 - 0.19 * ease((c.v - 11) / 50));
    return clip(1.16 * (target - c.yaw) - 0.124 * c.spin, -0.54, 0.54);
  }
  function sportTires(c, request, dt, grip, longitudinal, corner, drift, parts = zeroParts, wheels = 0) {
    const v = max(0, c.v),
      u = c.u;
    const high = ease((v - 11) / 50);
    const rate = (c.rack * request < 0 ? 10 : request ? 7.6 : 8.7) * (1 - 0.24 * high);
    c.rack += clip(request - c.rack, -dt * rate, dt * rate);
    if (c.j) {
      c.spin *= exp(-dt * 2);
      c.yaw = clip(c.yaw + c.spin * dt, -1.1, 1.1);
      return;
    }
    const wheelbase = frontArm + rearArm,
      staticFront = rearArm / wheelbase;
    const speed = max(6, v),
      road = ease(v / 8);
    const steer = sportSteer(c);
    const slip = Math.atan2(u, speed) - c.yaw;
    // Verformte Aufhängung zieht zu der stärker beschädigten Ecke.
    // Nach einer Reparatur richtet sich die Spur wieder aus.
    const toe = (c.noseR - c.noseL) * 0.00025 * road;
    const frontSlip = steer + toe - slip - (frontArm * c.spin) / speed;
    const rearSlip = -slip + (rearArm * c.spin) / speed + (c.tailR - c.tailL) * 0.00015 * road;
    const oil = slick(c);
    // Das Chassis folgt dem Lastwechsel mit kurzer Verzögerung.
    // Die Längs- und Querkräfte teilen sich an jedem Rad dieselbe Haftgrenze.
    const aero = min(5.4, 0.00118 * v * v);
    const normal = gravity + aero;
    const ax = clip(0.55 * c.loadLong + 0.45 * longitudinal, -11, 9);
    const frontShare = clip(staticFront - (ax * cgHeight) / (normal * wheelbase), 0.34, 0.76);
    const loadSide = clip(
      ((0.73 * c.loadSide + 0.27 * (corner + 10 * c.rack)) * cgHeight) / (normal * halfTrack),
      -0.78,
      0.78,
    );
    const brake = wheels < 0;
    const bias = brake ? clip(0.07 + 0.91 * frontShare, 0.58, 0.75) : 0.39;
    const friction = 1.11 * grip * (1 + 0.021 * parts[2]) * (1 - 0.0011 * c.damage);
    const assist = (drift ? 0.65 : 0.79) * corner;
    const ca = cos(c.yaw),
      sa = sin(c.yaw);
    let fa = 0,
      ra = 0,
      drive = 0,
      moment = 0,
      drag = 0;
    for (let i = 0; i < 4; i++) {
      const front = i < 2,
        side = i % 2 ? 1 : -1;
      const share = front ? frontShare : 1 - frontShare;
      const split = 0.5 * (1 - side * loadSide);
      const load = normal * share * split;
      const x = c.x + sa * (front ? frontArm : -rearArm) + ca * halfTrack * side;
      const dirt = c.h || c.phase ? 0 : dirtAt(x);
      const damage = front ? (side < 0 ? c.noseL : c.noseR) : side < 0 ? c.tailL : c.tailR;
      const wet = c.oily & (1 << i) ? oil : 0;
      const mu =
        friction *
        (1 - wet * (front ? 0.84 : 0.91)) *
        (1 - 0.41 * dirt) *
        (1 - min(0.34, damage * 0.0042)) *
        (1 - 0.085 * ((4 * load) / normal - 1));
      const capacity = max(0.02, mu * load);
      const lateral =
        ((front ? 92 * frontSlip : 100 * rearSlip) + assist * (front ? staticFront : 1 - staticFront)) *
        split;
      const radial = tireResponse(lateral / capacity);
      // Elektronische Bremskraftverteilung und Traktionskontrolle lassen
      // beim Einlenken eine Reserve für die Seitenführung.
      const target = wheels * (front ? bias : 1 - bias) * split;
      const use = min(abs(target) / capacity, Math.sqrt(1 - (brake ? 0.46 : 0.62) * radial * radial));
      const fx = Math.sign(wheels) * capacity * use;
      const fy = capacity * radial * Math.sqrt(max(0, 1 - use * use)) * (drift && !front ? 0.7 : 1);
      if (front) fa += fy;
      else ra += fy;
      drive += fx;
      moment -= side * halfTrack * fx;
      // Die zähe Spur bremst die betroffene Radseite. Beim Bremsen
      // mit ungleicher Haftung zieht der Wagen stärker zur trockenen Seite.
      const dragOil = wet * load * 0.1 * road;
      moment += side * halfTrack * dragOil;
      drag += dirt * load * 0.064 + dragOil;
    }
    const delivered = (longitudinal + drive - wheels) * ease(v / 0.85);
    c.loadLong += (clip(delivered, -12, 10) - c.loadLong) * (1 - exp(-dt * 13));
    c.loadSide += (clip(fa + ra, -16, 16) - c.loadSide) * (1 - exp(-dt * 11));
    const turn = (fa * frontArm - ra * rearArm + moment) / inertia;
    const target = c.rack * min(0.46, 10.8 / speed) * (1 - 0.19 * high);
    const align = (target * road - c.yaw) * (14 - 10 * road) * (1 - 0.78 * oil);
    c.spin = clip(c.spin + (turn * road + align - (3.8 - 1.35 * road) * c.spin) * dt, -4, 4);
    c.yaw = clip(c.yaw + c.spin * dt, -1.1, 1.1);
    const slow = clip((v * sin(c.yaw) - u) * 8, -normal, normal);
    const accel = (fa + ra - corner) * road + slow * (1 - road);
    const nextU = clip(u + dt * accel, -19, 19);
    const slipLoss = min(10, (abs(fa * frontSlip) + abs(ra * rearSlip)) * 0.48);
    const forward = max(0, c.v + dt * (drive - wheels - drag - slipLoss * road));
    const transfer = max(0, nextU * nextU - u * u);
    c.v = clip(Math.sqrt(max(0, forward * forward - transfer)), 0, sky ? loopMax : 70);
    c.u = nextU;
  }

  function tireStep(c, turn, dt, parts, ai, dash, direct, longitudinal = 0, wheels = 0) {
    const v = c.v,
      u = c.u,
      x = c.x;
    const drift = c.slide !== 0;
    const sliding = ease(max(c.slipTime / 0.56, c.shove / 0.57));
    const catchSlide = u * turn < -0.15 ? abs(turn) : 0;
    const contact = 1 - sliding * (0.82 - 0.4 * catchSlide);
    // Ein Dash ersetzt den normalen Lenkimpuls. Gegenlenken kann ihn vor
    // dem Ende abbrechen, ohne ein zweites Mal seitlich zu beschleunigen.
    if (dash && turn * c.dir < -0.14) {
      c.u = clip(u + (dash / dt) * 0.35, -15, 15);
      c.dash = 0;
      dash = 0;
    }
    // Beim Driften hält das Heck seinen Schräglauf auch bei neutralem
    // Stick. Die Gegenrichtung steuert die Außenseite der Kurve an.
    const angle = drift ? c.slide * 0.232 + turn * (turn * c.slide > 0 ? 0.48 : 0.62) : turn;
    const old = c.u;
    c.scrape = max(0, (c.scrape || 0) - dt * 3.6);
    if (S.sport) {
      const corner = clip(turnRate(c.d) * v * v, -34, 34);
      sportTires(c, angle, dt, contact, longitudinal, corner, drift, parts, wheels);
    } else {
      const high = ease((v - 28) / 54);
      const rough = c.j || c.phase || c.h ? 0 : ease((abs(x) - shoulderEdge + 0.25) / 1.6);
      // Der Radius folgt der Krümmung der Leitlinie. Höhere Geschwindigkeit
      // verlangt mehr Querführung, die Haftung begrenzt diese Korrektur.
      const bend = curve(c.d),
        lateralG = clip((bend * v * v) / 9.81, -7.4, 7.4);
      const steer = (drift ? 14.2 : 15.2) * min(1, v / 13) * (1 - 0.23 * high);
      // Reibellipse. Was die Reifen für den Längskraftanteil aufbringen,
      // steht für die seitliche Führung nur noch teilweise zur Verfügung.
      const wear = c.damage * 0.01;
      const oil = film(c);
      const surface = (1 - 0.3 * rough) * (1 - 0.16 * wear) * (1 - 0.93 * oil);
      const used = clip(longitudinal / (15.8 * surface), -0.89, 0.72);
      const grip = surface * Math.sqrt(1 - used * used) * (1 - 0.52 * driftHeight(c)) * contact;
      const outward = lateralG * (drift ? 1.02 : 1.29) * (1 - parts[2] * 0.035);
      const counter = u * turn < -0.05;
      const response = c.j
        ? 2.9
        : drift
          ? counter
            ? 14
            : 8.4
          : ai
            ? 14
            : counter
              ? 28
              : abs(turn) > 0.001
                ? 21
                : 24;
      const demand = angle * steer * (c.j ? 0.54 : 1 - rough * 0.15 - wear * 0.08 - 0.29 * used * used);
      const force = dash ? 0 : c.j ? demand : clip(demand - outward * (1 + 0.48 * (1 - grip)), -18.6, 18.6);
      const responseLimit = c.j ? 23 : drift ? 108 : counter ? (direct ? 280 : 198) : 154;
      const limit = dt * min(responseLimit * grip, responseLimit * (1 - sliding) + 3.4 + catchSlide * 8.2);
      c.rack = turn;
      const aim = clip(c.u * 0.018 + c.slide * 0.19, -0.55, 0.55);
      const sideLoad = (c.oily & 10 ? 1 : 0) - (c.oily & 5 ? 1 : 0);
      c.spin = clip(
        c.spin + ((-12 * c.spin + 49 * (aim - c.yaw)) * (1 - 0.84 * oil) + sideLoad * oil * 4) * dt,
        -4,
        4,
      );
      c.yaw = clip(c.yaw + c.spin * dt, -1.1, 1.1);
      const control = 1 - c.impact * c.hitPower * 2.15;
      c.u = clip(
        old +
          clip((force - old) * (1 - exp(-response * dt * grip * control)), -limit * control, limit * control),
        -19,
        19,
      );
    }
    if (c.shove && !c.j && !c.phase && !c.h) {
      // Wenn sich die Räder seitlich verhaken, lenkt der Kontakt
      // Vorwärtsbewegung um. Gegenlenken und Bremsen lösen ihn früher.
      const side = c.ramSide;
      const escape = max(0, -turn * side);
      const brake = c.k & 4 ? (S.sport ? clip(-wheels / 10.65, 0, 1) : 1) : 0;
      const slide = ease((c.shove - 0.18) / 0.35);
      const speed = Math.hypot(c.v, c.u);
      const bound = min(13, c.ramSpeed * 0.89, speed * 0.48);
      const inward = c.u * side;
      if (inward > 0 && inward < bound && slide) {
        const du = min(
          bound - inward,
          dt * min(c.ramSpeed * 2.65, 20) * slide * (1 - 0.8 * escape) * (1 - 0.63 * brake),
        );
        c.v = Math.sqrt(max(0, c.v * c.v - du * (2 * inward + du)));
        c.u += side * du;
      }
      c.shove = max(0, c.shove - dt * (escape * 1.22 + brake * 0.52));
    }
    c.x = x + (old + c.u) * 0.5 * dt + dash;
    if (abs(c.x) >= roadEdge) railContact(c, Math.sign(c.x), roadEdge, dash / dt, dt);
  }
  // Die Querbewegung muss vom anderen Auto stammen. Ein eigenes
  // Lenkmanöver in die Leitplanke zählt nie als Rammstoß.
  function rememberShove(target, source, impulse, approach, sideSpeed, closing) {
    const direction = Math.sign(impulse);
    if (!direction || abs(impulse) < 1.7 || approach < 4.8 || target.u * direction < 1.6) return;
    if (sideSpeed * direction < 2.6 && closing < 7.5) return;
    if (target.h || target.phase || target.j || target.recover) return;
    if (target.x * direction < 1 || target.d < 18 || source.d < 18 || target.v < 8) return;
    if (target.shove && abs(impulse) < target.ramSpeed * 0.6 && target.ramSide === direction) return;
    target.shove = clip(0.34 + approach * 0.06, 0.49, 0.94);
    target.ramSide = direction;
    target.ramBy = source.i + 1;
    target.ramSpeed = min(31, approach);
  }
  function offTrack(c, normal, approach) {
    if (!c.shove || c.ramSide !== normal || c.ringOut || c.w || c.h || c.phase || c.j) return false;
    const other = S.c[c.ramBy - 1];
    // Keine Ausfahrt durch Tunnelwände. Der Stoß an der Innenkante
    // der Streckenteilung wird wie ein normales Abprallen behandelt.
    if (!other || other === c || (gp && !hasLoop(c.d) && partAt(c.d) >= 300 && partAt(c.d) < 725))
      return false;
    if (approach < 3.6 || c.v < 7 || c.d >= finish - 2) return false;
    c.ramSpeed = min(25, approach);
    c.ringOut = 1.5;
    c.shove =
      c.scrape =
      c.slipTime =
      c.dash =
      c.b =
      c.surge =
      c.comet =
      c.hyper =
      c.duck =
      c.z =
      c.magnet =
        0;
    c.roll = c.f = c.pro = c.axis = c.rack = c.u = c.s = c.r = c.slide = c.hop = 0;
    c.spin = 0;
    c.v = min(33, c.v * 0.9);
    c.k = 0;
    other.knockouts++;
    other.ramFlash = 1.48;
    return true;
  }
  function returnLane(c) {
    // Beim Wiedereinstieg die belegten Spuren in der gleichen
    // Fahrtrichtung berücksichtigen, auch auf einer Abkürzung.
    let best = 0,
      score = -Infinity;
    for (const x of [-7.4, -4, -1.95, 0, 1.95, 4, 7.4]) {
      if (c.path && x * c.path < max(1.95, divider(c.d))) continue;
      let room = 8;
      for (const q of S.c) {
        if (q === c || q.w || q.ringOut || q.path * c.path < 0) continue;
        const dz = gap(c, q);
        if (abs(dz) < 8 || abs(dz + (q.v - c.v) * 0.47) < 7) room = min(room, abs(q.x - x));
      }
      const value = room - abs(x - c.ramSide * 6) * 0.13;
      if (value > score) {
        score = value;
        best = x;
      }
    }
    return best;
  }
  function coastOut(c, dt) {
    // Der Wagen behält beim Abflug Vorwärtsimpuls. Keine Abkürzung,
    // kein Einsammeln und kein Zielübertritt während des Ausfalls.
    const old = c.d;
    const line = (floor(old / step) + 1) * step;
    const travel = min(c.v * dt, max(0, line - 0.04 - old), max(0, finish - 0.04 - old));
    c.d += travel;
    if (!c.i && recording) sample(c, old, c.x, dt);
    c.v = travel < c.v * dt ? 0 : c.v * exp(-dt * (0.48 + 4.2 * ease((0.98 - c.ringOut) / 0.55)));
    // Synchron zum auf Millisekunden gerundeten Netzpaket zurücksetzen.
    if (c.ringOut > 1e-8) return;
    c.ringOut = 0;
    c.v = 12;
    c.x = returnLane(c);
    c.u = c.yaw = c.spin = c.ramSide = c.ramBy = c.ramSpeed = 0;
    c.phase = c.recover = 1.4;
  }
  function railContact(c, normal, edge, impulse = 0, dt = 1 / 120) {
    if (c.ringOut) return;
    c.x = normal * edge;
    c.r = c.slide = c.hop = 0;
    const approach = normal * (c.u + impulse);
    if (c.dash && c.dir === normal) c.dash = 0;
    if (approach <= 0) return;
    const fresh = !c.scrape;
    const speed = c.v;
    // Die Front trifft zuerst, wenn die Lenkung zum Rand zeigt. Gleitreibung
    // bremst parallel zur Leitplanke, ein Streifer bleibt kontrollierbar.
    const end = abs(c.yaw) < 0.06 ? 0 : Math.sign(normal * c.yaw);
    const force = min(1, approach / 16);
    impact(c, approach, normal, approach > 6 ? end : 0, 1);
    if (edge === roadEdge && offTrack(c, normal, approach)) return;
    c.shove = 0;
    if (!c.h && !c.phase && !c.j && !c.w) {
      if (fresh && !c.damage) c.hitSide = normal;
      c.scrape = max(c.scrape || 0, min(1, speed / 30) * (0.26 + 0.74 * force));
    }
    if (S.sport) {
      // Schräger Stoß an der Ecke. Der wirksame Hebelarm wird bei
      // flächigem Kontakt kleiner. Nur der Normalanteil federt zurück.
      const arm = normal * 1.12 * sin(2 * c.yaw);
      const incoming = normal * (c.u + arm * c.spin);
      const restitution = 0.07 + 0.16 * exp(-approach / 5);
      const push = ((1 + restitution) * max(0, incoming)) / (1 + (arm * arm) / inertia);
      c.u = normal * clip(normal * c.u - push, -4, 0);
      const spin = c.spin - (normal * arm * push) / inertia;
      // Reibung am Blech bremst entlang der Planke. Die Gierbewegung
      // bestimmt mit, wie schnell sich der Kontaktpunkt vorbeibewegt.
      const lever = normal * 0.48;
      const slide = max(0, speed - spin * lever);
      const drag = min(
        speed,
        slide / (1 + (lever * lever) / inertia),
        push * (0.19 + force * 0.11) + speed * 0.046 * dt,
      );
      c.v -= drag;
      c.spin = clip(spin + (lever * drag) / inertia, -4, 4);
      return;
    }
    const rebound = min(4, max(0, approach - 1.4) * (0.24 - 0.1 * force));
    c.u = -normal * rebound;
    const friction = min(speed, (approach + rebound) * (0.14 + force * 0.14) + min(2.5, speed * 0.07) * dt);
    c.v -= friction;
    if (!c.j && approach > 1.4) {
      const twist = min(2.7, (approach - 1.4) * 0.18);
      c.spin = clip((c.spin || 0) * 0.38 - normal * end * twist, -4, 4);
    }
  }

  // Der Trefferpunkt liegt in Straßenkoordinaten. Erst die Drehung
  // ins lokale System ordnet ihn der richtigen Karosseriezone zu.
  function bodyContact(c, other, hit, x, z, sa, ca) {
    const across = x * ca - z * sa;
    const along = x * sa + z * ca;
    const side = abs(across) > 0.21 ? Math.sign(across) : 0;
    const end = abs(along) > 1 ? Math.sign(along) : 0;
    impact(c, hit, side, end, 2, other.i);
  }

  // Die Fahrzeugwahl ist auch online rein optisch. Beide Modelle verwenden
  // die Außenmaße des größeren GT, einschließlich Spiegel und Federweg.
  const bodyWidth = 1.24,
    bodyLength = 2.28; // halbe Ausdehnung in Metern
  const altitude = (c) => (c.j ? flyingHeight(c) : sky ? launchHeight(c.d) : 0);
  const airborneGap = (a, b) => (a.j || b.j) && abs(altitude(a) - altitude(b)) > 2.18;
  // Trennachsensatz für zwei gedrehte Rechtecke. Auf der Kurveninnenseite
  // liegen die Mitten näher beieinander als der Abstand auf der Leitlinie.
  // In der Gabelung zählen die wirklichen Spurabstände beider Straßen.
  function carPatch(a, b) {
    if (a.w || b.w || a.ringOut || b.ringOut) return null;
    const dz = gap(b, a);
    if (abs(dz) > 8.5 || abs(a.x - b.x) > 7.5 || airborneGap(a, b)) return null;
    const x1 = a.x + Math.sign(a.x) * spread(a.d),
      x2 = b.x + Math.sign(b.x) * spread(b.d);
    const bend = 0.32 * (yaw(a.d) - yaw(a.d - dz));
    const dx = (x1 - x2) * cos(bend);
    const z = dz * (1 - (bend * bend) / 6) - (x1 + x2) * sin(bend);
    if (abs(dx) > 5.6 || abs(z) > 5.6) return null;
    const headingA = (a.yaw || 0) + bend,
      headingB = (b.yaw || 0) - bend;
    const ax = sin(headingA),
      az = cos(headingA),
      bx = sin(headingB),
      bz = cos(headingB);
    const parallel = abs(ax * bx + az * bz),
      crossed = abs(ax * bz - az * bx);
    const wide = bodyWidth * (1 + parallel) + bodyLength * crossed;
    const longAxis = bodyLength * (1 + parallel) + bodyWidth * crossed;
    let depth = Infinity,
      nx = 0,
      nz = 0;
    for (let i = 0; i < 4; i++) {
      const sx = i < 2 ? ax : bx,
        sz = i < 2 ? az : bz,
        along = i & 1;
      const x = along ? sx : sz,
        y = along ? sz : -sx,
        projected = x * dx + y * z;
      const amount = (along ? longAxis : wide) - abs(projected);
      if (amount <= 0) return null;
      if (amount < depth) {
        depth = amount;
        const sign = Math.sign(projected) || (a.i < b.i ? -1 : 1);
        nx = sign * x;
        nz = sign * y;
      }
    }
    // Mittelpunkt der gemeinsamen Kontaktfläche, jeweils bezogen auf
    // den Schwerpunkt. Ein schräger Treffer erzeugt einen Hebelarm.
    const across = dx * nz - z * nx;
    const reachA = bodyLength * abs(ax * nz - az * nx) + bodyWidth * abs(az * nz + ax * nx);
    const reachB = bodyLength * abs(bx * nz - bz * nx) + bodyWidth * abs(bz * nz + bx * nx);
    const line = 0.5 * (max(across - reachA, -reachB) + min(across + reachA, reachB));
    const armA = across - line,
      armB = -line;
    const normalA = bodyLength * abs(ax * nx + az * nz) + bodyWidth * abs(az * nx - ax * nz);
    const normalB = bodyLength * abs(bx * nx + bz * nz) + bodyWidth * abs(bz * nx - bx * nz);
    const xA = -normalA * nx - armA * nz,
      zA = -normalA * nz + armA * nx;
    const xB = normalB * nx - armB * nz,
      zB = normalB * nz + armB * nx;
    return { nx, nz, depth, ax, az, bx, bz, armA, armB, xA, zA, xB, zB };
  }
  function solidOverlap(a, b) {
    return carPatch(a, b)?.depth || 0;
  }
  function moveAcross(c, delta) {
    const before = c.x,
      inside = c.path ? divider(c.d) : 0;
    c.x = clip(c.x + delta, c.path > 0 ? inside : -roadEdge, c.path < 0 ? -inside : roadEdge);
    return c.x - before;
  }
  function separatePair(a, b, hit, physical, dt) {
    const { nx, nz, depth } = hit;
    let left = depth + 0.002;
    // Neben der Planke übernimmt der freie Wagen den restlichen Weg.
    // Beim Auffahren wird die Bewegung des hinteren Wagens begrenzt.
    // So schiebt die Korrektur niemanden über eine Zeitmesslinie.
    if (abs(nx) >= 0.6) {
      const want = left / nx;
      let got = moveAcross(a, want * 0.5);
      got -= moveAcross(b, got - want);
      got += moveAcross(a, want - got);
      left -= got * nx;
    }
    if (left > 0.00001) {
      const diff = gap(b, a);
      const trailing = diff < 0 || (!diff && a.i > b.i) ? a : b;
      const amount = min(left / max(0.55, abs(nz)), max(0, trailing.d + 20));
      if (physical && amount) trailing.back = max(trailing.back || 0, trailing.d);
      trailing.d -= amount;
    }
    if (physical)
      for (const q of [a, b]) {
        if (abs(q.x) >= roadEdge && q.x * q.u > 0) railContact(q, Math.sign(q.x), roadEdge, 0, dt);
      }
  }
  function kartContact(a, b, dx, dt) {
    const hitArea = carPatch(a, b);
    if (!hitArea) return false;
    const { nx, nz, ax, az, bx, bz, armA, armB, xA, zA, xB, zB } = hitArea;
    const wa = a.spin || 0,
      wb = b.spin || 0;
    const speedA = a.u + dashTravel(a, dt) / dt,
      speedB = b.u + dashTravel(b, dt) / dt;
    const du = speedB + wb * zB - speedA - wa * zA;
    const dv = b.v - wb * xB - a.v + wa * xA;
    const approach = du * nx + dv * nz;
    if (approach > 0) {
      // Mit steigender Aufprallgeschwindigkeit wird weniger Energie elastisch
      // zurückgegeben. Auch ein versetzter Treffer muss Impuls übertragen.
      const bounce = 0.07 + 0.18 * exp(-approach / 6);
      const j = ((1 + bounce) * approach) / (2 + (armA ** 2 + armB ** 2) / inertia);
      const tA = zA * nz + xA * nx,
        tB = zB * nz + xB * nx;
      const slip = du * nz - dv * nx - (j * (armA * tA + armB * tB)) / inertia;
      const friction = clip(slip / (2 + (tA ** 2 + tB ** 2) / inertia), -j * 0.27, j * 0.27);
      const vmax = sky ? loopMax : 70;
      const side = nx * j + nz * friction,
        push = nz * j - nx * friction;
      // Eine gesättigte Querbewegung darf den Längsstoß nicht aufheben.
      // Die Komponenten paarweise begrenzen und die verbleibende Arbeit
      // einschließlich der Drehung gegen die Aufprallenergie prüfen.
      let fx = clip(side, max(-19 - a.u, b.u - 19), min(19 - a.u, b.u + 19)),
        fz = clip(push, max(-a.v, b.v - vmax), min(vmax - a.v, b.v));
      if (fx !== side || fz !== push) {
        const work = du * fx + dv * fz;
        const cost =
          2 * (fx * fx + fz * fz) + ((zA * fx - xA * fz) ** 2 + (zB * fx - xB * fz) ** 2) / inertia;
        const scale = cost ? clip(((1 + bounce) * work) / cost, 0, 1) : 0;
        fx *= scale;
        fz *= scale;
      }
      a.v += fz;
      b.v -= fz;
      a.u += fx;
      b.u -= fx;
      a.spin = clip(wa + (zA * fx - xA * fz) / inertia, -4, 4);
      b.spin = clip(wb - (zB * fx - xB * fz) / inertia, -4, 4);
      // Nur der tatsächlich übertragene Querimpuls löst einen
      // Rammstoß aus. Ein reiner Hecktreffer bleibt ein Auffahrunfall.
      if (abs(nx) > 0.43 && fx * nx > 0) {
        rememberShove(a, b, fx, approach, speedB, dv);
        rememberShove(b, a, -fx, approach, speedA, -dv);
      }
      const hit = Math.hypot(fx, fz);
      bodyContact(a, b, hit, xA, zA, ax, az);
      bodyContact(b, a, hit, xB, zB, bx, bz);
      if (a.dash && a.dir * nx < -0.4) a.dash = 0;
      if (b.dash && b.dir * nx > 0.4) b.dash = 0;
    }
    separatePair(a, b, hitArea, true, dt);
    return true;
  }
  // Nach einer Kollision kann die verschobene Karosserie einen dritten
  // Wagen berühren. Mehrere Durchgänge lösen auch eingeklemmte Gruppen.
  // Die Ansicht korrigiert nur Positionen, nie Tempo, Schaden oder Punkte.
  function settle(cars, dt = 0) {
    if (cars.length < 2) return;
    for (let pass = 0; pass < 72; pass++) {
      let active = false;
      for (let i = 0; i < cars.length - 1; i++)
        for (let j = i + 1; j < cars.length; j++) {
          const a = cars[i],
            b = cars[j];
          if (dt && pass < 3) {
            if (kartContact(a, b, a.x - b.x, dt)) active = true;
          } else {
            const hit = carPatch(a, b);
            if (!hit) continue;
            // Dichte Gruppen drücken sich gegenseitig zurück. Nur den Restfehler
            // etwas stärker korrigieren, ohne zusätzliche Energie einzuspeisen.
            if (pass >= 3) hit.depth += min(0.36, hit.depth * 0.57);
            separatePair(a, b, hit, dt > 0, dt);
            active = true;
          }
        }
      if (!active) return;
    }
  }
  function canSurf(c) {
    return c.s >= 0.82 && !c.surge && !c.cool && !c.j && !c.z && c.v >= 12.5;
  }
  function drive(c, k, dt, ai = false, axis = 0, setting = 0, throttle = 1, brake = 1, automatic = false) {
    if (c.w) return;
    const parts = !peer && !c.i && !ai && !bench ? activeParts : zeroParts;
    const { i, d, x, v } = c,
      turn = ai ? direction(k) * (wrongWay(c) ? -1 : 1) : steeringAngle(c, k, dt, axis, setting),
      tap = k & ~c.k;
    c.k = k;
    c.axis = turn;
    let dash = dashTravel(c, dt);
    const outside = c.ringOut;
    // Während der Bergung den Loop-Turbo anhalten. So bleibt der
    // Scheitelpunkt nach der Rückkehr für eine zweite Wertung gesperrt.
    for (const key of timers) if (c[key] && !(outside && key === 'pulse')) c[key] = max(0, c[key] - dt);
    if (outside) {
      c.axis = c.loadLong = c.loadSide = 0;
      coastOut(c, dt);
      return;
    }
    if (!c.j) c.flight = 0;
    if (!c.shove || c.h || c.phase || c.j || c.u * c.ramSide < -0.4) {
      c.shove = c.ramSide = c.ramBy = c.ramSpeed = 0;
    }
    oilContact(c);
    if (!c.chainTime) c.chain = 0;
    // Der Host prüft das Tempo, die Abklingzeit und die Fahrbahngrenzen.
    const dodge = tap & 192;
    if (!S.sport && !c.oilSlip && (dodge === 64 || dodge === 128) && !c.cool && !c.j && !c.z && v >= 12.5) {
      const dir = (dodge === 64 ? -1 : 1) * (wrongWay(c) ? -1 : 1);
      if (x * dir < roadEdge - 0.4 && (!c.path || c.path === dir || abs(x) > divider(d) + 0.4)) {
        c.dir = dir;
        if (canSurf(c)) {
          c.surge = 1.2;
          c.s = 0;
        }
        c.dash = dashTime;
        dash = dashTravel(c, dt);
        c.dash -= dt;
        c.cool = 2.5;
      }
    }
    if (tap & 32 && c.reserve) [c.e, c.reserve] = [c.reserve, c.e];
    if (tap & 16 && c.e) {
      activate(c);
      if (c.h || c.phase) c.oily = c.oilSlip = 0;
    }
    c.flash = max(0, c.flash - dt);
    if (c.j && tap & 8 && !c.f) {
      c.f = 1;
      c.dir = Math.sign(turn) || Math.sign(c.u) || 1;
      c.roll = c.j > 0.16 ? c.j : 0;
      if (jumpFraction(c) > 0.32 && jumpFraction(c) < 0.69) c.pro = 1;
    }
    if (!c.j && c.pro) {
      c.b = max(c.b, c.path ? 3.25 : 1.95);
      c.pro = 0;
      c.flash = 0.85;
    }
    if (!c.j && c.f) {
      stunt(c, 2);
      c.f = 0;
      c.roll = 0;
      c.b = max(c.b, 1.25);
    }
    cornerDrift(c, turn, dt, parts);
    // Nur Fahrzeuge auf derselben Straße geben Windschatten. Die kleine
    // Hysterese lässt Zeit zum Ausscheren. Ein Spurwechsel neben einen
    // anderen Wagen oder in den Randstreifen löst keinen Schub aus.
    let tow = 0,
      along = false,
      blocked = false;
    const sign = Math.sign(turn);
    for (const q of S.c) {
      if (q === c || q.w || q.ringOut || q.j || q.phase || c.path * q.path < 0) continue;
      const z = gap(c, q),
        dx = x - q.x;
      if (abs(z) < 4 && abs(dx) < 2.15) blocked = true;
      if (z < 2 || z > 20) continue;
      const width = 1.75 + z * 0.03;
      tow = max(tow, 1 - ease((abs(dx) - width * 0.62) / (width * 0.38)));
      if (dx * sign >= 2.26 && dx * sign < 3.75 && z < 15) along = true;
    }
    const draft = tow > 0 && !c.z && !c.j && !c.phase && !(k & 4);
    if (
      !ai &&
      canSurf(c) &&
      !blocked &&
      along &&
      !c.dash &&
      !c.phase &&
      abs(turn) > 0.14 &&
      !(k & 4) &&
      abs(x) < shoulderEdge - 1 &&
      v > 16
    ) {
      c.surge = 0.98;
      c.s = 0;
    }
    c.s = c.surge ? 0 : clip(c.s + dt * (draft ? 1.85 * tow : c.s >= 0.82 ? -0.27 : -1.16), 0, 1);
    const dirt = abs(x) > shoulderEdge && !c.h && !c.j && !c.phase;
    const top =
      dirt && !S.sport
        ? 17
        : c.z
          ? 22
          : c.hyper
            ? 250 / 3.6
            : c.comet
              ? 60
              : c.duck
                ? 55
                : c.surge
                  ? 52.5
                  : c.b
                    ? 49
                    : (ai ? 26.5 + (i + (8 - S.c.length) * 0.5) * 0.77 : 34 + (parts[0] * 2.5) / 3.6) +
                      c.s * 5;
    const wheels = S.sport ? motorRequest(c, top, parts, throttle, k & 4 ? brake : 0, automatic) : 0;
    c.v = traction(c, top, dt, parts, throttle, k & 4 ? brake : 0, wheels);
    if (sky) skyVelocity(c, tap, dt, v, top, k & 4 ? brake : 0);
    tireStep(c, turn, dt, parts, ai, dash, setting === 2 && !!(k & 3), (c.v - v) / dt, wheels);
    if (c.ringOut) return;
    // Die violette Innenlinie ist 45 m kürzer. d misst den normierten
    // Rennfortschritt und bleibt für die Platzierung auf beiden Wegen vergleichbar.
    c.d += (c.v * dt) / progressRatio(c);
    if (gp && (!c.back || c.d > c.back)) crossCrab(c, max(d, c.back || d), dt);
    if (!i && recording && !sky) sample(c, d, x, dt);
    const n = floor(c.d / step);
    // Bei einer Kantenquerung zählt der Rest des Schritts bereits als Flug.
    const flightAge = d < n * step ? (dt * (c.d - n * step)) / (c.d - d) : 0;
    // Ein Rückstoß vor die zuletzt passierte Linie darf kein Extra,
    // keine Reparatur und keine Zwischenzeit ein zweites Mal auslösen.
    const crossing = max(d, c.back || d);
    if (c.d >= c.back) c.back = 0;
    if (sky && crossing < c.d) ringCrossing(c, crossing);
    if (crossing < n * step && n > 0 && arch(n)) {
      if (c.d < finish) repair(c, 20);
      const t = S.t + dt - flightAge;
      c.last = t - c.split;
      c.split = t;
    }
    if (splitPad(n)) {
      if (!c.path) c.path = Math.sign(c.x) || -side(n * step);
      const margin = divider(c.d);
      if (c.x * c.path < margin) {
        railContact(c, -c.path, -margin, dash / dt, dt);
      }
    } else c.path = 0;
    if (crossing < n * step && splitPad(n)) {
      if (c.path !== side(n * step)) {
        if (splitIndex(n) === 6) {
          c.z = 0;
          repair(c, 35);
          c.h = 7;
        }
        if (splitIndex(n) === 8) turboPad(c, 1.1);
      } else if (abs(c.x - gate(n)) < 1.85) {
        if (splitIndex(n) === 7) {
          c.j = 0.84 - flightAge;
          if (gp && !S.sport) c.v = max(c.v, 38);
        }
        if (splitIndex(n) === 9) turboPad(c, 1.65);
      }
    } else if (crossing < n * step && onRamp(n)) {
      if (S.sport) {
        c.v /= Math.hypot(1, rampGradient(rampSpan));
        c.flight = jumpTime(c.v);
        c.j = c.flight - flightAge;
        c.loadLong = c.loadSide = 0;
      } else {
        c.j = launchTime - flightAge;
        c.v = max(c.v, 34);
        c.u *= 0.88;
      }
    } else if (crossing < n * step && !arch(n) && !reserved(n)) {
      const onPad = abs(c.x - gate(n)) < 2.15;
      if (n % 3 === 1) collect(c, n);
      if (!c.j && n % 3 === 0 && onPad) c.j = 0.84 - flightAge;
      if (n % 3 === 2 && (onPad || c.magnet)) turboPad(c, 1.1);
    }
    if (!i && recording && sky) sample(c, d, x, dt);
    if (c.j) c.dash = c.hop = c.slide = c.r = 0;
    if (c.d >= finish) {
      c.w = S.t + (dt * (finish - d)) / (c.d - d);
      c.d = finish;
      c.r = c.slide = c.v = c.u = c.j = c.f = c.roll = c.axis = c.rack = c.yaw = c.spin = c.scrape = 0;
      for (const key of timers) c[key] = 0;
      S.end = min(S.end, c.w + (long ? 180 : gp ? 115 : sky ? 70 : 25));
    }
  }
  function tick(dt) {
    if (S.pause || S.done) return;
    if (S.t < 0) {
      S.t = min(0, S.t + dt);
      return;
    }
    for (const c of S.c) {
      const m = slots[c.i],
        ai = c.i > 0 && (!peers[c.i] || !m || now() - m.t > 1);
      if (ai && crashTrial) drive(c, crashTrial.id === 1 && !c.hitSeq ? 1 : 0, dt, true, 0, 0, 0);
      else if (ai) drive(c, bot(c), dt, true, 0, 0, 1, 1, true);
      else if (c.i) drive(c, m.k | m.edge, dt, false, m.axis, m.profile, m.gas, m.brake || 1, m.automatic);
      else
        drive(
          c,
          keys | edge,
          dt,
          !!bench,
          localAxis,
          profile,
          bench ? 1 : throttle,
          braking || 1,
          !crashTrial && (!!bench || !manual()),
        );
      if (m) m.edge = 0;
    }
    edge = 0;
    resolveExtras(dt);
    chaosStep();
    roadEvents();
    for (const a of S.c)
      for (const b of S.c) {
        if (
          a.i >= b.i ||
          a.path * b.path < 0 ||
          a.w ||
          b.w ||
          a.ringOut ||
          b.ringOut ||
          a.recover ||
          b.recover
        )
          continue;
        const dx = a.x - b.x;
        // Nur echte Positionswechsel auf derselben Route. Die Startaufstellung
        // und Überrundungen dürfen keine Serien auslösen.
        if (abs(dx) < 4.55 && abs(dx) > 1.88 && a.d > 18 && b.d > 18 && abs(a.v - b.v) > 2) {
          const lead = a.d - b.d,
            previous = lead - (a.v - b.v) * dt;
          if (previous < 0 && lead >= 0) stunt(a, 3);
          if (previous > 0 && lead <= 0) stunt(b, 3);
        }
      }
    settle(S.c, dt);
    S.t += dt;
    if (crashTrial) return endTrial();
    if (S.t >= S.end || S.c.every((c) => c.w)) {
      S.done = true;
      finishRecord();
      order().forEach((c, j) => {
        if (c.w && S.c.length > 1) S.p[c.i] += points[j];
      });
      lobby();
    }
  }
  const cv = $('view');
  let bench = null,
    perfFrames = [],
    lastStats = null,
    showPerf = false;
  let g = cv.getContext('2d', { alpha: false }),
    W,
    D,
    zoom = 0,
    detail = 2,
    elapsed = 0,
    fast = 0;
  const stageNames = [
    'Palmenstrand',
    'Westkap',
    'Himmelsbrücke',
    'Kap der Winde',
    'Rote Felsen',
    'Sandmeer',
    'Sonnenbogen',
    'Glutpass',
    'Lichterkai',
    'Hochstadt',
    'Orbitbrücke',
    'Neonhafen',
  ];
  function spread(d) {
    if (gp) return 7.45 * ease(min(partAt(d) - 900, 1200 - partAt(d)) / 70);
    return long ? 5.4 * ease(min(mod(d, 2000) - 600, 1000 - mod(d, 2000)) / 70) : 0;
  }
  const rand = (n) => mod(sin(n * 16.387) * 48575.37, 1);
  const hudInset = { top: 0, left: 0, right: 0 };
  // Die Aussparung für die Frontkamera nur bei Layoutwechseln abfragen.
  function placeManeuver() {
    const style = getComputedStyle(cv);
    for (const key of ['top', 'left', 'right'])
      hudInset[key] = parseFloat(style.getPropertyValue('--hud-' + key)) || 0;
  }
  function resize() {
    W = (720 * max(1, innerWidth)) / max(1, innerHeight);
    const level = detail;
    const native = max(1, innerHeight) * min(2, devicePixelRatio || 1);
    // Auch bei 720p muss die mittlere Stufe merklich weniger Pixel zeichnen.
    const ratio = native >= 675 ? [0.78, 0.9, 1, 1][level] : 1;
    // Die Instrumente behalten in 3D auch bei reduzierter Auflösung
    // ihre Lesbarkeit. Der WebGL-Puffer erhält ein eigenes Pixelbudget.
    const flat = $('gfx').selectedIndex === 1 || !window.WebGL2RenderingContext;
    D = flat
      ? min([0.9, 1, 1.5, 2][level], (native * ratio) / 720, [1152, 1536, 2048, 2304][level] / W)
      : min(native / 720, Math.sqrt(1650000 / (720 * W)), 2304 / W, 2.6);
    cv.width = max(1, Math.round(W * D));
    cv.height = max(1, Math.round(720 * D));
    g.setTransform(cv.width / W, 0, 0, cv.height / 720, 0, 0);
    elapsed = fast = 0;
    perfFrames = [];
    placeManeuver();
  }
  $('gfx').onchange = () => {
    detail = [2, 0, 3, 3][$('gfx').selectedIndex];
    useStudio();
    setupDriver();
    resize();
  };
  window.onresize = resize;
  resize();

  function measure(values) {
    const samples = values.slice().sort((a, b) => a - b);
    return {
      fps: values.length / values.reduce((sum, v) => sum + v, 0),
      p95: 1000 * samples[Math.ceil(0.95 * samples.length) - 1],
      slow: values.filter((x) => x > 0.05).length,
    };
  }
  function adapt(dt) {
    if (!live || S.pause || dt <= 0 || document.hidden) return;
    if (bench) {
      const previous = bench.age;
      bench.age += dt;
      if (previous >= 1) bench.samples.push(dt);
      const left = Math.max(0, Math.ceil(12 - 4 * bench.i - bench.age));
      if (left !== bench.left) {
        put('meter', 'TEST  ' + (bench.i + 1) + '/3  ·  ' + left + ' s');
        bench.left = left;
      }
      if (bench.age >= 4 && bench.samples.length) {
        bench.stats.push(measure(bench.samples));
        if (bench.i === 2) finishBench(true);
        else benchScene(bench.i + 1);
      }
      return;
    }
    elapsed += dt;
    perfFrames.push(dt);
    if (elapsed < 2) return;
    const { fps, p95, slow } = (lastStats = measure(perfFrames));
    perfFrames = [];
    elapsed = 0;
    if (showPerf)
      put(
        'meter',
        (orbitEnabled() ? '3D · ' : renderLabel ? renderLabel + ' · ' : '') +
          Math.round(fps) +
          ' FPS · P95 ' +
          Math.round(p95) +
          ' ms',
      );
    roadPass?.adapt(fps, p95);
    if (driver && !orbitEnabled() && fps < 34 && (!$('gfx').selectedIndex || $('gfx').selectedIndex === 3))
      driverSlow = true;
    if ($('gfx').selectedIndex) return;
    if ((fps < 47 || p95 > 29 || slow >= 3) && detail > 0) {
      detail--;
      resize();
    } else if (fps >= 57 && p95 < 20 && slow === 0 && detail < 2) {
      if (++fast >= 5) {
        detail++;
        resize();
      }
    } else fast = 0;
  }
  function rect(c, x, y, w, h) {
    g.fillStyle = c;
    g.fillRect(x, y, w, h);
  }
  function poly(c, ...v) {
    g.fillStyle = c;
    g.beginPath();
    g.moveTo(v[0], v[1]);
    for (let i = 2; i < v.length; i += 2) g.lineTo(v[i], v[i + 1]);
    g.closePath();
    g.fill();
  }
  function oval(c, x, y, w, h = w) {
    g.fillStyle = c;
    g.beginPath();
    g.ellipse(x, y, w, h, 0, 0, TAU);
    g.fill();
  }
  function grad(y, h, ...c) {
    const l = g.createLinearGradient(0, y, 0, y + h);
    c.forEach((a, i) => l.addColorStop(i / (c.length - 1), a));
    return l;
  }
  function glow(x, y, r, col, k = 1) {
    const l = g.createRadialGradient(x, y, 0, x, y, r);
    l.addColorStop(0, col);
    l.addColorStop(1, col.slice(0, 7) + '00');
    oval(l, x, y, r, r * k);
  }
  function label(t, x, y, h, c = 'white', align = 'center', line = true) {
    g.font = 'italic 900 ' + h + 'px system-ui';
    g.textAlign = align;
    if (line) {
      g.lineWidth = h * 0.14;
      g.strokeStyle = '#091738';
      g.strokeText(t, x, y);
    }
    g.fillStyle = c;
    g.fillText(t, x, y);
  }
  const cache = new Map();
  // Fertige Hintergründe, Palmen und Karts für die Ferne wiederverwenden.
  function layer(id, w, h, x, y, sw, sh, paintLayer) {
    let v = cache.get(id);
    if (!v) {
      v = document.createElement('canvas');
      v.width = w;
      v.height = h;
      const old = g;
      g = v.getContext('2d');
      try {
        paintLayer();
      } finally {
        g = old;
      }
      cache.set(id, v);
    }
    g.drawImage(v, x, y, sw, sh);
  }
  function bonus(z, l, safe) {
    const sign = side(l * step);
    const offset = (safe ? -1 : 1) * sign * 4.35;
    return [z, safe ? 'safe' : 'jump', offset, splitIndex(l)];
  }
  // Je drei Landschaften in einem Bild. Drei Pixel Abstand zu benachbarten Zeilen
  // verhindern Farbsäume beim Verkleinern. Die Wasserlinien variieren je nach Motiv.
  const panoramas = [$('bay'), $('bridge')];
  const shores = [
    [224, 249, 216],
    [254, 251, 239],
  ];
  const vistas = [0, 1, 1, 0, 2, 3, 2, 3, 4, 4, 5, 4];
  const focusPoints = [0.137, 0.24, 0.66, 0.76, 0.89, 0.228];

  function vistaAt(n) {
    if (sky) return skyThemes[clip(n, 0, 5)];
    return long ? vistas[clip(n, 0, 11)] : 2 * S.a + (live && n === 1 ? 1 : 0);
  }

  // Nur zwei Panoramen in Bildschirmauflösung halten. Das reicht zum Überblenden,
  // und der Bildausschnitt lässt sich ohne erneute Skalierung verschieben.
  let currentView, otherView;
  function prepareView(kind, img) {
    const valid = (v) => v && v.kind === kind && v.w === cv.width && v.h === cv.height;
    if (valid(currentView)) return currentView;
    if (valid(otherView)) {
      [currentView, otherView] = [otherView, currentView];
      return currentView;
    }
    const a = floor(kind / 2);
    const row = img.naturalHeight / 3;
    const line = shores[kind % 2][a];
    const scaleY = 278 / (line - 3);
    const width = max(W * 1.16, min(1470, W + 975));
    const bitmap = otherView?.bitmap || document.createElement('canvas');
    bitmap.width = Math.max(cv.width, Math.round((width * cv.width) / W));
    bitmap.height = cv.height;
    const brush = bitmap.getContext('2d', { alpha: false });
    brush.setTransform(1, 0, 0, bitmap.height / 720, 0, 0);
    const sy = a * row + 3;
    const h = row - 6;
    brush.drawImage(img, 0, sy, img.naturalWidth, h, 0, 0, bitmap.width, h * scaleY);
    // Die Wassertextur bis unter die Kamera führen. An einer Gabelung ist
    // auch am unteren Bildschirmrand Wasser zwischen den Fahrbahnen sichtbar.
    const top = h * scaleY - 46;
    const cut = top / scaleY;
    brush.drawImage(img, 0, sy + cut, img.naturalWidth, h - cut, 0, top, bitmap.width, 720 - top);
    // Kleine, waagerechte Wellen geben den Spiegelungen auch direkt neben der
    // Fahrbahn Struktur. Die Oberfläche wird einmal pro Kulisse gezeichnet.
    const rippleHeight = 720 - top;
    for (let i = 0; i < 152; i++) {
      const depth = i / 152;
      const offset = 2 + floor(rand(i * 71 + 3) * 6);
      const size = 1 + rand(57 * i + 5) * 5;
      const u = 1 + min(40, depth * 230) * rand(i * 19);
      const band = sy + cut + min(h - cut - 2, depth * 33 + u * 0.31);
      brush.globalAlpha = min(0.82, depth * 6) * (0.34 + rand(i * 5) * 0.66);
      brush.drawImage(
        img,
        offset,
        band,
        img.naturalWidth - offset * 2,
        1.7,
        0,
        top + depth * rippleHeight,
        bitmap.width,
        size,
      );
    }
    brush.globalAlpha = 1;
    const deep = ['#046c9f', '#401b42', '#090d31'][a];
    const fog = brush.createLinearGradient(0, top, 0, 715);
    fog.addColorStop(0, deep + '00');
    fog.addColorStop(0.58, deep + '8a');
    fog.addColorStop(1, deep + 'e9');
    brush.fillStyle = fog;
    brush.fillRect(0, top, bitmap.width, 720 - top);
    const glints = ['#bbffff45', '#ffd6843d', '#ca96ff48'];
    for (let i = 0; i < 500; i++) {
      const v = rand(13 * i),
        cx = rand(19 * i) * bitmap.width;
      brush.fillStyle = i % 3 ? glints[a] : '#110a3a36';
      brush.fillRect(
        cx,
        top - 18 + v * (rippleHeight + 18),
        ((6 + v * rand(i) * 77) * bitmap.width) / 1470,
        0.65 + v * 1.5,
      );
    }
    otherView = currentView;
    currentView = { kind, bitmap, w: cv.width, h: cv.height, scaleY };
    return currentView;
  }

  // Das Panorama folgt dem Kurvenverlauf, die näheren Objekte der Lenkbewegung.
  function panorama(id, t, cam, angle) {
    const a = floor(id / 2);
    const ready = (img) => img.complete && img.naturalWidth > 0;
    const plate = ready(panoramas[id % 2]) ? id % 2 : 1 - (id % 2);
    const img = panoramas[plate];
    if (!ready(img)) {
      const sky = ['#168ceb', '#c44564', '#181252'][a],
        water = ['#1cbac5', '#823552', '#122353'][a];
      rect(grad(0, 440, sky, sky, '#f4daae', water), 0, 0, W, 720);
      return;
    }
    const kind = 2 * a + plate;
    const { bitmap, scaleY } = prepareView(kind, img);
    const unit = W / cv.width;
    const width = bitmap.width * unit;
    const room = width - W;
    // Auf schmalen Geräten den markanten Bildteil im sichtbaren Ausschnitt halten.
    const narrow = ease((1080 - W) / 690);
    const focus = clip(focusPoints[kind] * width - W * 0.5, 0, room);
    const wide = room * (kind === 0 ? 0.35 : kind === 4 ? 0.6 : 0.5);
    const base = wide + (focus - wide) * narrow;
    const sway = angle * min(115, room * 0.46) + cam * 1.15;
    // Bei kleiner Bildfläche fallen einzelne Pixelschritte besonders auf.
    const offset = clip(base + sway, 0, room) / unit;
    const source = cv.width <= 1024 ? offset : Math.round(offset);
    g.save();
    g.resetTransform();
    g.drawImage(bitmap, -source, 0);
    g.restore();
    const x = (px) => px * (width / img.naturalWidth) - source * unit;
    const y = (py) => (py - 3) * scaleY;
    landscapeLife(kind, x, y, effects ? t : 0, cam, angle);
  }
  function world(d, t, cam) {
    const unit = long ? 2000 : sky ? sectorSize() : L;
    const border = Math.round(d / unit);
    const offset = d - unit * border;
    const range = long ? 64 : sky ? 52 : 31;
    const heading = yaw(d) - yaw(d - 82);
    const angle = Math.tanh(heading * 0.78 + 0.34 * sin(d * 0.0042));
    const before = vistaAt(border - 1),
      after = vistaAt(border);
    if (before === after || abs(offset) >= range) {
      panorama(vistaAt(floor(d / unit)), t, cam, angle);
      return;
    }
    const blend = ease((offset + range) / (2 * range));
    panorama(before, t, cam, angle);
    g.save();
    g.globalAlpha = blend;
    panorama(after, t, cam, angle);
    g.restore();
  }
  // Segel und Ballons werden einmal gezeichnet. Nur Position, Drehung und Kielwasser ändern sich.
  function sail() {
    poly('#123358', -37, -9, 33, -8, 26, -2, 5, 0, -25, -1);
    poly('#fffded', -38, -11, 36, -11, 32, -7, -34, -7);
    poly('#e34547', -32, -7, 30, -7, 27, -5, -30, -5);
    rect('#205476', -4, -79, 1.8, 70);
    poly('#ff435a', -3, -80, 13, -78, -3, -74);
    poly('#fff9dc', -6, -71, -6, -14, -31, -14);
    poly('#32b5b8', -7, -53, -7, -36, -21, -36);
    poly('#eb414a', -1, -73, 5, -68, 17, -52, 23, -37, 26, -15, 0, -15);
    poly('#ffc34c', -1, -73, 13, -51, 19, -33, 20, -15, 0, -15);
    poly('#fffee9', 0, -53, 18, -34, 20, -19, 0, -36);
    poly('#fff9e7', -15, -11, -12, -18, 2, -18, 9, -11);
    rect('#245179', -10, -16, 11, 3);
  }
  function balloon() {
    rect('#62233b', -6, -14, 12, 10);
    poly('#fd973e', -5, -13, 2, -13, 1, -6, -4, -6);
    for (const sign of [-1, 1]) poly('#673146', sign * 6, -13, sign * 10, -27, sign * 8, -26, sign * 5, -14);
    g.save();
    g.clip(new Path2D('M-8 -24 Q-34 -51 -34 -71 C-34 -120 34 -120 34 -71 Q34 -51 8 -24Z'));
    rect(grad(-106, 85, '#842453', '#ff4947', '#932040'), -36, -110, 72, 90);
    const panel = new Path2D(
      'M-2 -107 Q-46 -99 -14 -41 L-6 -23 L-1 -23 Q-21 -97 -2 -107 M3 -107 Q46 -99 14 -41 L6 -23 L1 -23 Q21 -97 3 -107',
    );
    g.fillStyle = '#ffda6d';
    g.fill(panel);
    rect('#fff1c0', -36, -64, 72, 7);
    rect('#fff1c0', -34, -48, 68, 2);
    rect('#43134065', -34, -38, 68, 12);
    rect(grad(-110, 95, '#ffee974c', '#ffea6100', '#41124b7d'), -36, -110, 72, 90);
    g.restore();
  }
  function waterfall(x, y, t) {
    // Gischt steigt aus dem Becken unter dem Wasserfall auf.
    if (x(155) > -60 && x(155) < W + 60) {
      for (let i = 0; i < 11; i++) {
        const v = mod(i * 0.34 + t * 0.94, 1);
        const sx = x(116 + rand(i + 21) * 67 + 14 * sin(v * 1.85));
        const sy = y(89 + v * 102);
        poly('#ffffff8a', sx, sy, sx + 1.6, sy, sx + 4 * (1 - v), sy + 10 + (i % 5) * 4);
      }
      for (let i = 0; i < 4; i++) {
        const u = mod(i * 0.25 + t * 0.37, 1);
        aura('#fcffff50', x(175 + i * 11 + 32 * u), y(208 - u * 29), 27 + 16 * u, 11 + u * 17);
      }
    }
  }
  function landscapeLife(kind, x, y, t, cam, angle) {
    const mix = g.globalAlpha;
    const a = floor(kind / 2);
    const drift = angle * 180 + cam * 4;
    const wake = kind < 2 ? '#dfffffd4' : kind < 4 ? '#ffd68aaf' : '#e4b6ffb0';
    // Kleine Lichtreflexe bleiben an der Wasseroberfläche.
    if (detail && effects) {
      g.save();
      for (let i = 0; i < 42; i++) {
        const k = mod(t * 0.48 + i * 0.381966, 1);
        const sx = mod(rand(5 * i + 27) * W - drift * 0.6 + t * (2 + (i % 4)), W);
        const sy = 288 + 96 * rand(i + 72) + 2 * sin(t * 1.4 + i);
        const pulse = sin(PI * k);
        g.globalAlpha = mix * pulse * pulse * 0.83;
        rect(wake, sx, sy, (4 + 24 * rand(i * 7)) * pulse, 1.7);
        if (i % 7 === 2) star(sx + 3, sy, 5 * pulse, wake);
      }
      g.restore();
      if (!kind) waterfall(x, y, t);
    }
    if (a === 0) {
      for (let i = 0; i < (detail ? 2 : 1); i++) {
        const dx = mod((i ? 0.28 : 0.78) * W + 126 - t * (12 + i * 6) - drift * (i ? 1.2 : 1), W + 200) - 100;
        const dy = 298 + 32 * i + 1.45 * sin(t * 1.88 + i);
        const size = i ? 1.02 : 0.57;
        g.save();
        g.translate(dx, dy);
        g.scale(size, size);
        for (let j = 0; j < 7; j++) {
          const p = mod(j * 0.155 + t * 0.35, 1);
          rect('#d5ffffbb', -28 + 86 * p, 2 + (j % 3) * 2, 45 * (1 - p), 1.6);
        }
        g.rotate(0.042 * sin(t * 1.8 + i));
        layer('sail', 86, 90, -43, -84, 86, 90, () => {
          g.translate(43, 84);
          sail();
        });
        g.restore();
      }
    }
    if (a === 1 && kind === 2) {
      for (let j = 0; j < (detail ? 3 : 1); j++) {
        const sx = mod(W * [0.7, 0.78, 0.16][j] + (t - 5) * (4 + j) - drift * 0.57 + 82, W + 164) - 82;
        const sy = [141, 115, 170][j] + 8 * sin(0.56 * t + j * 6);
        const s = [0.62, 0.36, 0.27][j];
        layer('bal', 86, 120, sx - 43 * s, sy - 115 * s, 86 * s, 120 * s, () => {
          g.translate(43, 115);
          balloon();
        });
      }
    }
    if (a !== 2 && kind !== 3 && effects && detail) {
      const flock = mod((t - 5) * 29 + W * 0.29 - drift * 0.42 + 150, W + 300) - 150;
      for (let i = 0; i < 5; i++) {
        const dx = flock - i * 26,
          dy = 103 + abs(i - 2) * 11 + 11 * sin(i + t * 0.85);
        const beat = sin(t * 5 + i * 2);
        const s = 10 - i * 0.68;
        g.beginPath();
        g.moveTo(dx - s, dy + beat * 6);
        g.quadraticCurveTo(dx - 3, dy - 4, dx, dy + 2);
        g.quadraticCurveTo(dx + 3, dy - 4, dx + s, dy + beat * 6);
        g.lineWidth = 1.7;
        g.strokeStyle = a ? '#4f2047' : '#0a3f65';
        g.stroke();
      }
    }
    if (!effects || !detail) return;
    if (kind === 3) {
      const cone = x(1084),
        rim = y(82);
      if (cone > -90 && cone < W + 90) {
        aura('#ffb53183', cone, rim, 70 + 6 * sin(t * 5), 44);
        for (let n = 0; n < 30; n++) {
          const u = mod(n * 0.61 + t * (0.44 + 0.8 * rand(n)), 1);
          const px = cone + u * (rand(n * 12) - 0.5) * 113;
          const py = rim - u * (83 + 48 * rand(n * 7));
          poly('#ffe58d', px, py, px + 2, py, px - 3 * u, py + 4 + u * 6);
        }
      }
    }
    if (a === 2) {
      if (kind === 4) {
        const wx = x(1281),
          wy = y(145);
        const rx = x(1346) - wx,
          ry = y(209) - wy;
        if (wx < W + rx + 10 && wx > -90) {
          for (let i = 0; i < 16; i++) {
            const a = t * 0.18 + (i * PI) / 8;
            const px = wx + rx * cos(a),
              py = wy + ry * sin(a);
            oval(i % 2 ? '#feffff' : '#ffde47', px, py, 2.6);
            if (i % 2) aura('#ff80faea', px, py, 10, 10);
          }
        }
      }
      for (let i = 0; i < 3; i++) {
        const dir = i % 2 ? 1 : -1;
        const u = mod(t * 61 * (1 + i * 0.32) * dir + rand(i + 20) * W - drift + 138, W + 276) - 138;
        const v = 95 + i * 31 + 14 * sin(t * 0.54 + i);
        g.save();
        g.translate(u, v);
        g.scale(dir, 1);
        const neon = i === 0 ? '#ff8ae8' : '#67fbff';
        poly(neon + 'b3', -118, 1, 0, -2, 0, 2);
        poly('#242253', -15, -6, 3, -5, 16, 0, 8, 4, -11, 4);
        poly('#d3fdff', -3, -6, 4, -5, 12, -1, -4, -2);
        rect(neon, -14, 1, 22, 1.5);
        aura(neon + 'd7', -14, 0, 18, 8);
        g.restore();
      }
    }
  }
  // Die Motive am Straßenrand sind in 40 Pixeln pro Meter gezeichnet.
  function vergeLeaves(x, y, r, desert = false) {
    const dark = desert ? '#322540' : '#063e51',
      mid = desert ? '#226068' : '#02785f',
      sun = desert ? '#ecad64' : '#81d543';
    for (let k = 0; k < 13; k++) {
      const angle = (((k * 5) % 13) - 6) * 0.21;
      const u = sin(angle) * r * (0.58 + rand(k) * 0.42),
        v = cos(angle) * r * (0.93 + rand(k * 27) * 0.48);
      const w = r * (desert ? 0.07 : 0.14),
        dx = w * cos(angle),
        dy = w * sin(angle);
      poly(
        k % 3 ? dark : mid,
        x - r * 0.17,
        y,
        x + u * 0.58 - dx,
        y - v * 0.56 - dy,
        x + u,
        y - v,
        x + u * 0.55 + dx,
        y - v * 0.53 + dy,
        x + r * 0.15,
        y,
      );
      poly(k % 3 ? mid : sun, x, y, x + u * 0.58 - dx, y - v * 0.56 - dy, x + u, y - v);
    }
  }
  function hibiscus(x, y, r) {
    for (let k = 0; k < 5; k++) {
      const a = (k * TAU) / 5;
      oval(k % 2 ? '#ff4961' : '#ff7042', x + r * 0.53 * cos(a), y + r * 0.53 * sin(a), r * 0.55);
    }
    oval('#b51d55', x, y, r * 0.45);
    poly('#ffd842', x - 1, y, x + r * 0.85, y - r * 0.8, x + 2, y);
    oval('#fff5a0', x + r * 0.85, y - r * 0.8, r * 0.23);
  }
  function beachPalm(kind) {
    // Gebogener, nach oben schmaler werdender Stamm mit Blattnarben.
    const trunk = (u) => (kind ? 1 : -1) * sin(PI * u) * 14 + 23 * u * u;
    const h = kind ? 214 : 247;
    for (let k = 0; k < 15; k++) {
      const x = trunk(k / 15),
        u = trunk((k + 1) / 15),
        y = (-k * h) / 15,
        v = y - h / 15 - 1,
        w = 12 - k * 0.4;
      poly('#452443', x - w, y, x + w, y, u + w, v, u - w, v);
      poly('#a94e3f', x - w, y, x + w * 0.4, y - 3, u + w * 0.56, v, u - w, v);
      poly('#ffab60', x - w, y - 1, x - w * 0.54, y - 5, u - w * 0.3, v, u - w, v);
      poly('#53263d', x - w, y, x + w, y, x - w * 0.1, y - 6);
    }
    // Geschwungene Wedel mit unterschiedlich tief eingeschnittenen Blättern.
    const green = ['#003d45', '#01795f', '#0eb167', '#77da45', '#d3ef69'];
    for (let i = 0; i < 10; i++) {
      const sign = i % 2 ? 1 : -1,
        n = floor(i / 2),
        seed = i * 7 + kind * 41;
      const len = [83, 121, 88, 117, 51][n] * (0.76 + rand(seed) * 0.3);
      const rise = [17, 32, 46, 53, 78][n] + rand(seed + 3) * 30;
      const drop = [69, 25, -28, 3, -37][n] + rand(seed + 6) * 41 + (kind ? sign * 24 : 0);
      const blade = (u, q = 0) => [
        23 + sign * (len * u + q * (0.4 - 0.63 * u)),
        -h + drop * u * u - rise * 3.2 * u * (1 - u) + q,
      ];
      const shade = [0, 1, 1, 2, 2][n];
      for (const side of [-1, 1]) {
        const pts = [];
        for (let j = 0; j <= 16; j++) {
          const u = j / 16;
          const width = side * (side > 0 ? 23 : 9) * sin(u * PI) ** 0.65;
          if (j > 0 && j < 16) pts.push(...blade(u - 0.016, width * (rand(j + seed) > 0.74 ? 0.16 : 0.78)));
          pts.push(...blade(u, width));
        }
        for (let j = 16; j >= 0; j--) pts.push(...blade(j / 16, -side));
        poly(green[shade + (side < 0 ? 1 : 0)], ...pts);
      }
      g.beginPath();
      g.moveTo(...blade(0));
      g.quadraticCurveTo(23 + sign * len * 0.5, -h - rise * 1.6, ...blade(1));
      g.strokeStyle = green[shade + 2];
      g.lineWidth = 1.2;
      g.stroke();
    }
    for (let j = 0; j < 3; j++) {
      const x = 14 + j * 9,
        y = -h + 7 + (j % 2) * 8;
      oval('#552745', x, y, 8, 10);
      oval('#be6630', x - 2, y - 2, 5.7, 7.4);
      oval('#ffbe55', x - 4, y - 4, 2);
    }
    vergeLeaves(-6, 1, 33);
    if (kind) hibiscus(-19, -17, 8);
  }
  function beachShade() {
    rect('#844041', -4, -117, 8, 117);
    rect('#ffe2a3', -4, -117, 3, 117);
    oval('#ffb929', 0, -116, 5, 7);
    oval('#ad3445', 0, -75, 87, 11);
    const edge = [-89, -73, -40, 0, 40, 73, 89];
    for (let k = 0; k < 6; k++) {
      const x = edge[k],
        u = edge[k + 1],
        y = -67 - x * x * 0.001,
        v = -67 - u * u * 0.001;
      g.fillStyle = k % 2 ? '#ff4453' : '#fff6db';
      g.beginPath();
      g.moveTo(0, -117);
      g.quadraticCurveTo(x * 0.8, -112, x, y);
      g.lineTo(u, v);
      g.quadraticCurveTo(u * 0.8, -112, 0, -117);
      g.fill();
      g.fillStyle = k % 2 ? '#bd2543' : '#ffbf4d';
      g.beginPath();
      g.moveTo(x, y - 1);
      g.lineTo(u, v - 1);
      g.quadraticCurveTo((u + x) / 2, y + 20, x, y - 1);
      g.fill();
    }
    oval('#ff4360', -29, -17, 17);
    poly('#fff7ca', -33, -31, -41, -9, -25, 0, -32, -11);
    oval('#ffce72', -35, -22, 5);
    vergeLeaves(18, 0, 41);
    hibiscus(23, -27, 10);
    hibiscus(0, -18, 8);
  }
  function mesa(kind) {
    function rock(x, h, r) {
      g.save();
      g.translate(x, 0);
      g.scale(r / 40, h / 200);
      const path = new Path2D(
        'M-42 0 L-37 -49 -28 -68 -24 -119 -27 -122 -24 -164 -30 -171 -22 -196 8 -202 23 -194 30 -162 24 -152 26 -93 33 -84 34 -42 44 -23 48 0Z',
      );
      g.clip(path);
      rect(grad(-197, 197, '#ff9343', '#bc3d43', '#552849'), -49, -208, 98, 211);
      poly('#7b244695', -10, -202, 49, -208, 49, 0, -3, 0, 7, -67, -6, -74, 2, -137, -6, -146);
      poly('#fa614e95', 6, -196, 40, -203, 48, -13, 26, -35, 15, -161);
      for (const y of [-174, -164, -126, -96, -87, -50, -22]) {
        const h = 2 + rand(y) * 8;
        poly('#5816377f', -46, y, 6, y - 5, 50, y + 4, 50, y + h + 9, 6, y + h, -46, y + h + 4);
        poly('#ffce6da3', -46, y, -3, y - 4, 26, y + 1, -2, y, -46, y + 5);
      }
      poly('#ffef91', -26, -201, 20, -203, -19, -192, -29, -158);
      g.restore();
    }
    rock(38, kind ? 183 : 104, 26);
    rock(-12, kind ? 132 : 268, kind ? 49 : 41);
    rock(14, 53, 40);
    vergeLeaves(-40, 0, 37, true);
  }
  function saguaro() {
    g.lineCap = 'round';
    for (const [x, w, col] of [
      [0, 21, '#183443'],
      [-3, 12, '#19786f'],
      [-6, 4, '#ffa853'],
    ]) {
      g.strokeStyle = col;
      g.lineWidth = w;
      g.save();
      g.translate(x, 0);
      g.stroke(new Path2D('M0 -12L0 -131M0 -54Q-32 -54 -32 -77L-32 -91M0 -36Q34 -36 34 -60L34 -73'));
      g.restore();
    }
    hibiscus(-3, -139, 9);
    hibiscus(-34, -95, 6);
    vergeLeaves(11, 0, 45, true);
  }
  function harborLight(kind) {
    const hue = kind % 2 ? '#ff48c5' : '#23eaff';
    poly('#100e35', -19, 0, -11, -38, -7, -185, 10, -190, 11, -43, 21, 0);
    poly('#564081', -13, 0, -7, -38, -4, -185, 2, -185, 0, 0);
    rect(hue, -7, -129, 2, 84);
    if (kind < 2) {
      poly('#201842', -13, -111, -21, -275, -13, -289, 9, -274, 17, -171, 7, -112);
      poly('#6960aa', -21, -275, -13, -289, -6, -274, 0, -146, -8, -162);
      glow(-5, -207, 72, hue + 'aa');
      poly(hue, -15, -272, 2, -261, 7, -187, -3, -147);
      poly('#e9ffff', -12, -264, -4, -256, 1, -191, -4, -166);
      for (let j = 0; j < 3; j++) rect(hue, -8, -141 + 9 * j, 16, 4);
    } else {
      poly('#150c37', -18, -92, -33, -229, -8, -222, 23, -200, 15, -109);
      poly(hue + '72', -29, -223, 18, -198, 11, -110, -16, -104);
      poly(hue, -33, -229, -8, -222, 24, -200, -25, -217, -17, -99);
      glow(-7, -159, 61, hue + '66');
      for (let j = 0; j < 3; j++) {
        const y = -198 + j * 26;
        poly(j === 0 ? '#ffffff' : hue, -22, y + 16, -6, y, 10, y + 16, -6, y + 10);
      }
    }
    rect('#070b23', -19, -26, 37, 26);
    rect(hue, -16, -23, 31, 5);
  }
  // Aus jeder Richtung dasselbe Motiv am selben Ort. Auf Brücken bleibt der Blick frei.
  const roadside = [
    [326, 392, () => beachPalm(0)],
    [326, 392, () => beachPalm(1)],
    [194, 136, beachShade],
    [
      152,
      94,
      () => {
        vergeLeaves(0, 0, 61);
        hibiscus(-21, -32, 14);
        hibiscus(12, -19, 12);
        hibiscus(31, -44, 10);
      },
    ],
    [160, 286, () => mesa(0)],
    [160, 286, () => mesa(1)],
    [128, 156, saguaro],
    ...[0, 1, 2, 3].map((n) => [164, 300, () => harborLight(n)]),
  ];
  function landmark(a, i, side, t) {
    const seed = 17 * i + side * 3;
    const u = rand(seed),
      v = rand(seed + 7);
    const part = long ? mod(floor((i * 18) / 2000), 4) : 0;
    if (u < (part === 2 ? 0.52 : 0.19)) return;
    let kind;
    if (a === 0) kind = v < [0.55, 0.42, 0.28, 0.48][part] ? i & 1 : v < 0.73 && part !== 2 ? 2 : 3;
    else if (a === 1) kind = v < [0.29, 0.63, 0.41, 0.25][part] ? 6 : 4 + (i & 1);
    else kind = 7 + (v < 0.72 ? 0 : 2) + (i & 1);
    const [w, h, draw] = roadside[kind];
    const scale = 0.78 + 0.31 * rand(seed + 2);
    g.save();
    g.scale(scale * side, scale);
    oval('#13152e6b', 0, 0, kind < 7 ? 1.4 : 0.8, 0.24);
    if (a === 0 && kind < 2 && effects && detail) g.transform(1, 0, 0.009 * sin(t * 1.6 + i), 1, 0, 0);
    layer('verge' + kind, w, h, -w / 80, (3 - h) / 40, w / 40, h / 40, () => {
      g.translate(w / 2, h - 3);
      draw();
    });
    g.restore();
  }
  // Fuchspilot von hinten. Die freien Flächen an der Helmkuppe bleiben für Hüte erhalten.
  function pilotHead(i) {
    const ink = '#070a19',
      paint = colors[i],
      trim = ['#ff902a', '#ffb64c', '#dd5020', '#fa8131'][i % 4];
    function shape(color, path, edge = 0) {
      const p = new Path2D(path);
      if (edge) {
        g.strokeStyle = ink;
        g.lineWidth = edge;
        g.stroke(p);
      }
      g.fillStyle = color;
      g.fill(p);
    }
    function pair(draw) {
      for (const side of [1, -1]) {
        g.save();
        g.scale(side, 1);
        draw(side);
        g.restore();
      }
    }
    g.save();
    g.scale(0.96, 1);
    g.lineJoin = 'round';
    // Kragenfell, Ohren mit dunkler Spitze und heller Innenkante.
    shape(
      grad(27, 20, '#e56b25', '#ffb044', '#fff0c4'),
      'M-32 17H32L25 35 30 37 15 41 17 45 0 47 -17 45 -15 41 -30 37 -25 35Z',
      4,
    );
    pair(() => {
      const ear = 'M13 -36Q23 -51 44 -59Q50 -59 48 -23L42 -7Z';
      shape(grad(-58, 41, '#ffce72', trim, '#cb3922'), ear, 5);
      shape(ink, 'M31 -53Q38 -58 45 -60Q49 -60 49 -38L45 -45 43 -42 39 -51 35 -49 36 -52Z');
      shape('#5b485a', 'M32 -54Q37 -59 44 -59L47 -54Q42 -56 32 -54Z');
      shape('#a53326', 'M23 -37Q30 -45 41 -50Q46 -39 42 -18Z');
      shape('#ffedc4', 'M25 -36Q32 -44 40 -47L39 -39 43 -42 41 -33 44 -34 40 -19Z');
      poly('#fffdf3', 24, -45, 35, -52, 29, -46, 24, -42);
    });
    // Lack mit weicher Lichtkante und über die Kuppe laufendem Sportstreifen.
    const shell = new Path2D('M-49 3C-51 -32 -25 -49 0 -49S51 -32 49 3Q48 37 0 38Q-48 37 -49 3Z');
    const finish = g.createRadialGradient(-15, -34, 3, -7, -17, 59);
    for (const [p, c] of [
      [0, '#f4ffff'],
      [0.29, paint],
      [0.57, paint],
      [0.91, '#172957'],
      [1, ink],
    ])
      finish.addColorStop(p, c);
    g.strokeStyle = ink;
    g.lineWidth = 5;
    g.stroke(shell);
    g.fillStyle = finish;
    g.fill(shell);
    g.save();
    g.clip(shell);
    shape('#fffdf5', 'M-7 -50Q-12 -23 -9 11H9Q12 -23 7 -50Z');
    shape('#101935', 'M-3 -50Q-6 -26 -4 9H4Q6 -26 3 -50Z');
    if (!(i % 2)) poly(paint, -1, -49, 1, -49, 1.7, 10, -1.7, 10);
    pair(() => {
      shape('#040e3555', 'M9 -49L14 -41 13 -25 11 0H9Q10 -26 9 -49Z');
      shape('#09132c', 'M52 -12L23 -2 32 -12 11 -8 22 -13 45 -21 35 -10 48 -16Z');
      shape('#faffff', 'M49 -17L27 -5 40 -19 13 -11 45 -27Z');
      shape('#ffffff72', 'M12 -42Q32 -40 42 -22Q27 -34 12 -31Z');
    });
    shape('#fffffff0', 'M-40 -21Q-32 -39 -11 -42L-12 -35Q-29 -34 -40 -21Z');
    oval('#fff', -35, -19, 2.6, 1.6);
    shape('#ffffff45', 'M-10 -45Q-4 -49 7 -47L8 -41Q-4 -42 -10 -38Z');
    g.restore();
    pair(() => {
      shape(
        grad(7, 36, trim, '#ff942c', '#fff4dd'),
        'M31 7L48 4 47 13 54 10Q52 18 47 22L54 22Q51 28 42 32L47 33Q39 40 19 42Z',
        4,
      );
      shape('#fff3cc', 'M23 38Q30 28 45 20L40 27 50 24 36 34 42 34 29 40Z');
      poly('#bf4923', 37, 20, 49, 14, 43, 20);
      poly('#fffef3', 23, 39, 42, 29, 33, 36, 38, 36);
      // Gelenke des Visiers liegen seitlich, die Lüftung hinten.
      oval(ink, 43, 2, 10, 16);
      oval('#546384', 43, 0, 8, 12);
      oval('#172139', 44, 1, 7, 11);
      oval(paint, 46, 0, 3.4, 6.8);
      oval('#fff', 45, -2, 1.3, 3.1);
    });
    shape(
      grad(-3, 42, '#547394', '#18233e', '#06091c'),
      'M-42 -4Q0 5 42 -4L36 26Q27 37 0 39Q-27 37 -36 26Z',
      4,
    );
    shape(paint, 'M-39 -2Q0 7 39 -2L37 1Q0 10 -37 1Z');
    pair(() => {
      shape(ink, 'M10 8L34 4 30 21 12 25Z');
      for (let k = 0; k < 3; k++) {
        const y = 7 + k * 4.6;
        poly('#606f8a', 13, y + 3, 32 - k, y, 31 - k, y + 1, 13, y + 4.1);
      }
      shape(paint, 'M34 20Q25 27 8 28L8 32 27 28Z');
      shape('#fff', 'M31 23L18 27 26 26Z');
    });
    // Zweifarbiger Fuchskopf als Teamzeichen.
    poly(ink, -12, 6, 0, 9, 12, 6, 10, 25, 0, 32, -10, 25);
    pair(() => {
      poly(trim, 0, 14, 9, 9, 7, 20, 0, 26);
      poly('#fff6d9', 0, 24, 7, 18, 9, 21, 0, 28);
      poly('#fff6d9', 5, 14, 7, 11, 6, 16);
    });
    poly(ink, -2, 24, 2, 24, 0, 27);
    g.restore();
  }

  // Unveränderliche Bauteile einmal zeichnen. Achsen und Sitz sind in Fahrtrichtung versetzt.
  function component(key, w, h, scale, x, y, draw, i) {
    layer('gt:' + key + ':' + scale + ':' + i + colors[i], w * scale, h * scale, x, y, w, h, () => {
      g.scale(scale, scale);
      g.translate(-x, -y);
      draw(i);
    });
  }
  function boot() {
    const shade = g.createLinearGradient(-29, 0, 29, 0);
    ['#080f20', '#394860', '#1d2639', '#313a50', '#131a2f', '#060a17'].forEach((color, i) =>
      shade.addColorStop(i / 5, color),
    );
    g.beginPath();
    g.roundRect(-28, -43, 56, 86, 12);
    g.fillStyle = shade;
    g.fill();
    g.strokeStyle = '#070918';
    g.lineWidth = 3;
    g.stroke();
    for (const x of [-15, 0, 15]) {
      rect('#000515', x - 2, -42, 4, 84);
      rect('#8998a25c', x + 2, -41, 1.5, 80);
    }
    for (const side of [-1, 1]) {
      for (let j = -3; j <= 3; j++) {
        const y = j * 10;
        poly('#080b18b5', side * 2, y + 2, side * 24, y - 5, side * 24, y - 2, side * 2, y + 4);
      }
    }
    g.fillStyle = grad(-41, 82, '#c7eaff58', '#c7eaff00', '#00031488');
    g.fillRect(-24, -41, 48, 82);
  }
  function hub(i) {
    oval('#11162c', 0, 0, 39);
    ring('#516076', 0, 0, 37, 37, 2);
    ring(colors[i], 0, 0, 30, 30, 2.5);
    oval(grad(-28, 56, '#fff', '#64718f', '#eef6ff'), 0, 0, 27);
    oval('#0c1627', 0, 0, 23);
    for (let j = 0; j < 6; j++) {
      g.rotate(PI / 3);
      poly('#b5c2cb', 3, -5, 24, -2, 25, 3, 5, 2);
      poly('#526888', 5, 2, 25, 3, 23, 5, 6, 5);
    }
    oval('#040c21', 0, 0, 12);
    oval(colors[i], 0, 0, 8);
    oval('#f3faff', 0, 0, 4);
  }
  function movingHub(i) {
    hub(i);
    ring('#647998', 0, 0, 17.6, 17.6, 10.8);
    ring('#a8c4df', 0, 0, 20, 20, 1.5);
    ring('#294264', 0, 0, 15, 15, 1.8);
  }
  function rollingAxle(i, x, y, z, yaw, spin, scale, fastWheel) {
    const a = cos(yaw),
      b = sin(yaw),
      side = Math.sign(x);
    const depth = z * a - x * b,
      perspective = 900 / (900 + depth);
    g.save();
    g.translate((x * a + z * b) * perspective, (-y - depth * 0.31) * perspective);
    g.scale(perspective, perspective);
    const visible = Math.max(0.05, side * b + 0.16);
    g.save();
    g.transform(a, 0.24 * b, 0, 1, 0, 0);
    component('tread', 64, 92, scale, -32, -46, boot, 0);
    g.restore();
    if (visible > 0.06) {
      g.translate(side * 24 * a, side * b * 5);
      g.scale(visible, 1);
      if (fastWheel) component('alloy', 82, 82, scale, -41, -41, movingHub, i);
      else {
        g.rotate(spin * side);
        component('hub', 82, 82, scale, -41, -41, hub, i);
      }
    }
    g.restore();
  }
  function fairing(i) {
    const col = colors[i];
    const enamel = grad(-135, 91, '#f3ffff', col, col, '#173654', '#020717');
    poly(
      '#040e1e',
      -112,
      -50,
      -131,
      -74,
      -115,
      -111,
      -78,
      -119,
      -57,
      -139,
      57,
      -139,
      78,
      -119,
      115,
      -111,
      131,
      -74,
      112,
      -50,
    );
    poly(
      enamel,
      -117,
      -54,
      -128,
      -75,
      -114,
      -108,
      -75,
      -115,
      -54,
      -135,
      54,
      -135,
      75,
      -115,
      114,
      -108,
      128,
      -75,
      117,
      -54,
    );
    for (const j of [-1, 1]) {
      g.save();
      g.scale(j, 1);
      poly('#e6fffe', 68, -82, 93, -112, 116, -109, 124, -78, 107, -98, 78, -82);
      poly('#17273b', 82, -65, 99, -102, 110, -101, 121, -76);
      poly('#050820', 98, -86, 105, -96, 113, -80);
      poly('#000c2795', 77, -113, 57, -76, 71, -75, 86, -111);
      poly('#f7fbff', 44, -126, 65, -137, 86, -133, 80, -120, 64, -117, 52, -96, 40, -102);
      poly('#102335', 46, -121, 58, -128, 65, -121, 61, -117, 52, -113);
      oval('#0a1226', 82, -133, 13, 12);
      oval(grad(-142, 17, '#fff', col, '#182738'), 82, -133, 11, 9);
      rect('#101827', 74, -132, 17, 3);
      g.restore();
    }
    oval('#071227', 0, -109, 63, 36);
    oval(grad(-144, 58, '#4f627d', '#142744', '#03081c'), 0, -112, 57, 31);
    for (const j of [-1, 1]) {
      g.save();
      g.scale(j, 1);
      poly('#091426', 17, -132, 52, -138, 66, -130, 70, -112, 50, -102, 24, -112);
      poly(enamel, 24, -131, 50, -134, 62, -129, 66, -114, 53, -108, 34, -112);
      poly('#e8fbff', 48, -134, 55, -133, 54, -107, 46, -108);
      poly('#0a1835', 33, -128, 39, -129, 43, -110, 37, -108);
      g.restore();
    }
  }
  function tail(i) {
    const col = colors[i],
      accent = ['#ff9744', '#ffe354', '#45eaff', '#ff88d4', '#ffe477', '#77edfa', '#ffe66d', '#7eeffe'][i];
    const carbon = grad(-104, 101, '#485b7d', '#0d192e', '#111f3f', '#030819');
    const shine = grad(-102, 67, '#fbffff', col, col, '#184275');
    const alloy = grad(-40, 37, '#e8fdff', '#3d5277', '#16213a', '#8babc4');
    poly('#05091b', -104, -70, -83, -91, 83, -91, 104, -70, 96, -12, 79, -2, -79, -2, -96, -12);
    poly(carbon, -103, -68, -82, -87, 82, -87, 103, -68, 95, -17, 75, -8, -75, -8, -95, -17);
    poly(shine, -101, -68, -76, -92, 76, -92, 101, -68, 64, -52, -64, -52);
    poly('#102034', -77, -89, 77, -89, 38, -64, -38, -64);
    for (let y = -84; y <= -70; y += 5) {
      rect('#000519', -45, y, 90, 3);
      rect('#486184', -45, y, 90, 1);
    }
    poly('#050b19', -96, -24, 96, -24, 101, -10, 79, -1, -79, -1, -101, -10);
    poly('#6e8199', -98, -13, -84, -17, 84, -17, 98, -13, 79, -11, -79, -11);
    for (const j of [-1, 1]) {
      g.save();
      g.scale(j, 1);
      poly('#091524', 33, -77, 46, -78, 63, -109, 45, -109);
      poly('#536884', 39, -80, 44, -79, 58, -102, 52, -104);
      poly('#08142c', 15, -57, 54, -68, 100, -73, 96, -38, 85, -27, 50, -40, 16, -41);
      poly('#481935', 18, -55, 53, -66, 97, -70, 89, -41, 68, -38, 26, -42);
      poly('#ff0944', 20, -54, 54, -65, 95, -69, 86, -46, 68, -43, 27, -46);
      poly('#fff4e1', 24, -53, 53, -62, 93, -67, 91, -62, 53, -57, 24, -49);
      for (let x = 45; x < 83; x += 13) {
        poly('#ff8796', x, -53, x + 6, -53, x + 3, -46, x - 3, -46);
      }
      glow(65, -54, 48, '#ff315c80', 0.5);
      poly(col, 52, -34, 91, -38, 92, -34, 55, -30);
      for (let x = 53; x < 90; x += 12) {
        poly('#020719', x, -25, x + 6, -24, x + 11, -3, x + 3, -3);
        poly('#465572', x, -25, x + 3, -25, x + 4, -4);
      }
      poly(shine, 54, -84, 65, -84, 88, -66, 72, -64);
      rect('#f9fcff', 19, -90, 9, 21);
      rect(accent, 13, -90, 4, 21);
      const x = 35,
        y = -24;
      oval('#050a1b', x, y, 18, 17);
      oval(alloy, x, y, 16, 15);
      oval('#090e26', x, y, 13, 12);
      oval('#291935', x, y, 10, 9);
      ring('#b17553', x, y, 8, 7, 1.5);
      oval('#020b1b', x, y, 5, 5);
      g.restore();
    }
    poly('#05152a', -24, -59, 0, -65, 24, -59, 16, -34, 0, -30, -16, -34);
    label(String(i + 1).padStart(2, '0'), 0, -39, 20, '#fff', 'center', false);
    rect('#2d4761', -11, -18, 22, 7);
    for (let x = -8; x <= 8; x += 4) rect('#ff5263', x, -17, 3, 5);
    // Spoiler mit Carbonkante und lackierten Endplatten
    poly('#020918', -128, -114, 128, -114, 123, -89, 70, -88, 45, -94, -45, -94, -70, -88, -123, -89);
    poly(grad(-112, 15, '#92b7c8', '#15243b', '#0c132b'), -123, -112, 123, -112, 114, -99, -114, -99);
    poly(col, -121, -103, 121, -103, 118, -94, 67, -92, 44, -97, -44, -97, -67, -92, -118, -94);
    rect('#defcff', -117, -112, 234, 2);
    rect('#06182c', -36, -111, 72, 15);
    label('RUSH', 0, -98, 14, '#ecffff', 'center', false);
    for (const j of [-1, 1]) {
      g.save();
      g.scale(j, 1);
      for (let x = 41; x < 63; x += 8) poly(accent, x, -109, x + 5, -109, x + 1, -98, x - 4, -98);
      poly('#041323', 111, -127, 132, -120, 138, -85, 112, -94);
      poly(shine, 114, -124, 129, -118, 135, -88, 115, -94);
      poly('#f6ffff', 114, -124, 129, -118, 130, -113, 115, -118);
      poly(accent, 117, -106, 133, -101, 133, -96, 117, -101);
      g.restore();
    }
  }
  function pilotScarf(c, t, lean) {
    const flow = effects ? clip(c.v / 38, 0, 1) : 0;
    const wave = flow * sin(t * 14 + c.i);
    g.save();
    g.translate(-20, 38);
    g.rotate(0.08 * wave - lean * 0.22);
    const x = -38 - 38 * flow,
      y = 14 - 25 * flow + 10 * wave;
    poly(
      '#591832',
      10,
      -7,
      -22,
      -4,
      x * 0.6,
      y - 6,
      x,
      y - 10,
      x + 8,
      y,
      x - 4,
      y + 9,
      x * 0.6,
      y + 5,
      -20,
      12,
      10,
      8,
    );
    poly(
      '#fc482b',
      9,
      -6,
      -20,
      -3,
      x * 0.6,
      y - 4,
      x + 3,
      y - 8,
      x + 11,
      y,
      x + 2,
      y + 6,
      x * 0.6,
      y + 2,
      -20,
      9,
      10,
      4,
    );
    poly('#ffde73', -4, -4, x * 0.64, y - 3, x + 5, y - 7, x * 0.6, y, -19, 3);
    oval('#d32138', 18, 2, 34, 7);
    oval('#ff7b3d', 18, 0, 33, 5);
    g.restore();
  }
  // Dieselbe Überblendung wie im Panorama, auch im 24-km-Rennen.
  function kartLight(c) {
    const d = c.d,
      unit = sky ? sectorSize() : long ? 2000 : L,
      n = Math.round(d / unit);
    const before = floor(vistaAt(n - 1) / 2),
      after = floor(vistaAt(n) / 2);
    const mix = ease(0.5 + (d - n * unit) / (sky ? 104 : long ? 128 : 62));
    const dusk = (before === 1 ? 1 - mix : 0) + (after === 1 ? mix : 0);
    const night = (before === 2 ? 1 - mix : 0) + (after === 2 ? mix : 0);
    const b = live ? sin(motion.yaw) : 0;
    // Der Glanz wandert mit der Lenkung und den Leuchten am Fahrbahnrand.
    const glance = effects ? sin(d * 0.058) * 0.33 + sin(d * 0.174) * night * 0.33 + b * 1.48 : 0;
    return { b, dusk: street ? 0 : dusk, night: street ? 1 : night, glance: clip(glance, -1, 1) };
  }

  // Aufgeraute Spiegelung eines einzelnen Rücklichts, für beide Seiten wiederverwendet.
  function lampPool() {
    g.save();
    g.scale(1, 1.22);
    glow(64, 58, 57, '#ff063887');
    glow(64, 48, 43, '#ff284588');
    g.scale(1, 1.68);
    glow(64, 25, 23, '#ff725db1');
    g.restore();
    for (let i = 0; i < 39; i++) {
      const y = i * 3.4,
        k = sin((PI * i) / 39),
        x = 58 + (rand(i + 4) - 0.5) * 29;
      g.globalAlpha = k * 0.66;
      rect(i % 3 ? '#ff406e8a' : '#ffb78788', x, y, 4 + rand(i * 3) * 17, 0.75 + rand(i * 4) * 2);
    }
  }

  function kartGround(c, lift, { b, night, dusk }) {
    const contact = clip(1 - lift * 0.92, 0, 1),
      footprint = max(0.47, 1 - lift * 0.105);
    g.save();
    g.globalAlpha *= c.phase ? 0.5 : 1;
    aura(
      '#02061ae8',
      (12 + dusk * 22) * (1 - night) - b * 7,
      -9,
      218 * footprint,
      (54 + dusk * 15) * footprint,
    );
    if (contact) {
      g.globalAlpha *= contact;
      // Die hinteren Reifen und der tiefste Teil des Diffusors berühren den Asphalt.
      oval('#0103188a', 0, -7, 140, 21);
      for (const j of [-1, 1]) {
        const x = j * 116 * (1 + b * j * 0.11);
        aura('#00010aff', x, 4 + 36 * j * b, 45, 15);
        oval('#01021285', x, 3 + 36 * j * b, 29, 5);
      }
      if (effects) aura(colors[c.i] + '85', -b * 32, 1, 114, 23);
      if (effects && detail && !c.comet && !c.duck && !c.surge) {
        const brake = c.k & 4 ? 1 : 0;
        const length = 70 + night * 46 + dusk * 26 + brake * 29;
        g.globalAlpha *= min(1, 0.23 + 0.53 * night + 0.23 * dusk + 0.4 * brake) * (c.b ? 0.52 : 1);
        for (const j of [-1, 1]) {
          g.save();
          g.transform(j, 0, j * 0.19 - b * 0.52, 1, carGT ? j * 103 - 225 * b : j * 60 - 35 * b, 14 * b * j);
          layer('lampPool', 128, 150, -64, -4, 128, length, lampPool);
          g.restore();
        }
      }
    }
    g.restore();
  }
  function helmetGlint({ dusk, night, glance }) {
    g.save();
    g.globalAlpha *= 0.48 + 0.28 * dusk + 0.2 * night;
    ring('#ffde9d', 0, -3, 48, 45, 2.5, 3.15, 0.83);
    const x = glance * 19 - 17;
    const y = -41 + x * x * 0.01;
    aura('#fffbdd9c', x, y, 18, 12);
    oval('#ffffffd0', x, y, 4.5, 1.7);
    g.globalAlpha *= night;
    if (night) ring('#ff85fb', 0, -4, 48, 43, 3, -0.92, 0.79);
    g.restore();
  }
  function lacquer(c, { glance, night, dusk }) {
    g.save();
    // Der Flügel wirft einen schmalen Schatten auf das Gitter. Der Chromrand bleibt hell.
    poly('#01051a79', -78, -89, 78, -89, 64, -78, -65, -78);
    poly('#02041663', -97, -32, 0, -26, 97, -32, 93, -12, -95, -12);
    const alpha = g.globalAlpha;
    for (const j of [-1, 1]) {
      g.save();
      g.scale(j, 1);
      const light = 0.58 + 0.35 * glance * j;
      g.globalAlpha *= light;
      const hue = j < 0 ? '#9afaff' : '#ff75fc';
      poly('#fff', 68, -102, 96, -102, 82, -93, 58, -94);
      poly('#fff', 115, -120, 123, -116, 127, -103, 116, -107);
      for (let pass = 0; pass < 2; pass++) {
        const intensity = pass ? night : dusk;
        if (!intensity) continue;
        const color = pass ? hue : '#ffb360';
        g.globalAlpha = alpha * light * intensity;
        poly(color, 112, -127, 132, -120, 138, -85, 132, -90, 127, -117);
        poly(color, 103, -68, 97, -12, 93, -16, 100, -70);
      }
      g.globalAlpha = alpha * (0.34 + 0.42 * night + 0.22 * dusk);
      aura('#ff255f9e', 67, -54, 62, 35);
      aura('#ff216493', 66, -55, 80, 7);
      if (c.k & 4) poly('#fff1cf', 29, -52, 89, -64, 86, -58, 34, -49);
      g.restore();
    }
    if (effects && detail) {
      const x = glance * 98;
      g.globalAlpha *= 0.85;
      aura('#fff5e599', x, -111, 46, 12);
      oval('#ffffffda', x, -111, 10, 1.5);
    }
    g.restore();
  }

  function machine(c, angle, lean, scale, t, size, light) {
    const i = c.i,
      b = sin(angle),
      a = cos(angle);
    // Bei hohem Tempo die Speichen als Ring zeichnen, damit sie nicht flimmern.
    const spin = effects ? c.d / 0.42 : 0;
    const compress = effects && !c.j ? sin(c.d * 1.3) * min(1, c.v / 38) + (c.k & 4 ? -2 : 0) : 0;
    const first = b > 0 ? -1 : 1;
    for (const side of [first, -first]) {
      rollingAxle(i, side * 104, 39, 139, angle, spin, scale, effects && c.v > 11);
    }
    g.save();
    g.transform(a, 0.24 * b, 0, 1, b * 69, compress);
    component('nose', 280, 168, scale, -140, -152, fairing, i);
    g.restore();
    for (const side of [first, -first]) {
      rollingAxle(i, side * 116, 40, 6, angle, spin, scale, effects && c.v > 11);
    }
    g.save();
    g.translate(b * 77 + lean * 9, -166 + compress + (effects ? sin(t * 4 + i) * 1.25 : 0));
    g.rotate(lean * 0.17);
    if (size >= 32) pilotScarf(c, t, lean);
    g.scale(1 - abs(b) * 0.12, 1);
    component('fox', 128, 120, scale, -64, -67, pilotHead, i);
    if (light) helmetGlint(light);
    duckHelmet(c, t, size, angle);
    g.restore();
    g.save();
    g.transform(a, 0.28 * b, 0, 1, -34 * b, compress);
    component('tail', 284, 144, scale, -142, -134, tail, i);
    if (light) lacquer(c, light);
    if (size > 25 && c.k & 4) {
      for (const side of [-1, 1]) {
        aura('#ff1546bf', side * 61, -54, 57, 27);
        oval('#ffefde', side * 61, -50, 18, 3);
      }
    }
    g.restore();
  }
  function distantKart(i) {
    layer('body' + i + colors[i], 160, 132, -160, -236, 320, 264, () => {
      g.scale(0.5, 0.5);
      g.translate(160, 236);
      machine({ i, d: 0, v: 0 }, 0, 0, 1, 0, 0);
    });
  }
  function ring(color, x, y, rx, ry, width, angle = 0, span = TAU, rotation = 0) {
    g.strokeStyle = color;
    g.lineWidth = width;
    g.beginPath();
    g.ellipse(x, y, rx, ry, rotation, angle, angle + span);
    g.stroke();
  }
  // Geschliffene Kanten und das Relief des Symbols pro Farbe einmal zeichnen.
  // Nur der seitliche Schliff, die Reflexe und der Schatten bewegen sich.
  const prismCorners = [-62, -99, 62, -99, 99, -62, 99, 62, 62, 99, -62, 99, -99, 62, -99, -62];
  function prizeFace(id) {
    const hue = tones[id];
    const enamel = [
      '',
      '#00856d',
      '#0276c2',
      '#2248cc',
      '#d65d05',
      '#bf1165',
      '#6c32d9',
      '#cb2518',
      '#05766a',
      '#d3114c',
    ][id];
    g.translate(112, 112);
    const facet = (scale, color) => poly(color, ...prismCorners.map((x) => x * scale));
    facet(1, '#ffffff');
    facet(0.974, grad(-101, 202, hue, '#ffffff', hue, enamel, hue));
    for (let i = 0; i < 16; i += 2) {
      const [x, y, u, v] = prismCorners.slice(i, i + 4).concat(prismCorners.slice(0, 2));
      poly(
        [
          '#ffffff42',
          '#eeffff32',
          '#000c4144',
          '#ffffff41',
          '#010d4355',
          '#ffffff87',
          '#ffffff29',
          '#ffffffc2',
        ][i / 2],
        x,
        y,
        u,
        v,
        u * 0.79,
        v * 0.79,
        x * 0.79,
        y * 0.79,
      );
      poly(i === 0 ? '#ffffffc2' : '#f2ffff60', x, y, u, v, x * 0.81, y * 0.81);
    }
    facet(0.844, '#ffffffca');
    facet(0.806, '#061539');
    const glass = g.createRadialGradient(-11, 72, 1, 2, 5, 119);
    glass.addColorStop(0, hue);
    glass.addColorStop(0.36, enamel);
    glass.addColorStop(1, '#08133a');
    facet(0.771, glass);
    g.save();
    g.clip();
    oval(grad(-85, 92, hue + 'b5', '#ffffff14'), -43, -85, 164, 80);
    poly('#ffffff29', -80, -28, -16, -88, 15, -88, -80, -3);
    poly('#ffffff29', 16, -88, 27, -88, -80, 12, -80, 4);
    g.restore();
    g.save();
    g.scale(3.89, 3.89);
    g.translate(-16, -16);
    g.lineJoin = 'round';
    g.lineWidth = 1.45;
    g.strokeStyle = '#00183f8a';
    g.translate(0, 1.2);
    g.stroke(glyphs[id]);
    g.fillStyle = '#092047';
    g.fill(glyphs[id], 'evenodd');
    g.translate(0, -0.65);
    g.fillStyle = hue;
    g.fill(glyphs[id], 'evenodd');
    g.translate(0, -0.65);
    g.fillStyle = grad(9, 22, '#ffffff', '#f5ffff', hue);
    g.fill(glyphs[id], 'evenodd');
    g.restore();
    poly('#ffffffdc', -95, -55, -57, -96, 22, -96, -58, -91);
    poly('#ffffffd6', 93, 55, 56, 94, 29, 94, 58, 90);
  }
  function crystal(id, t, s) {
    const hue = tones[id],
      p = effects ? t * 2.54 + id * 1.47 : 0;
    const near = ease((s - (detail ? 8 : 17)) / 18);
    const h = effects ? -1.58 + 0.11 * sin(p * 1.29) : -1.58;
    const angle = 0.32 + (effects ? 0.28 * sin(p) : 0);
    const yaw = cos(angle),
      edge = -43 * sin(angle);
    const rotation = effects ? 0.066 * cos(p * 0.83) : 0;
    const shine = effects && detail && near,
      alpha = g.globalAlpha;
    oval('#0613298a', 0, 0.06, 1.03, 0.23);
    ring(hue, 0, 0.04, 0.83, 0.17, 0.045);
    if (shine) {
      g.globalAlpha = alpha * near;
      aura(hue + '99', 0, 0.04, 1.68, 0.48);
      aura(hue + '55', 0, -0.55, 0.74, 0.9);
      aura(hue + '88', 0, h, 1.7, 1.68);
      for (let j = 0; j < 2; j++) {
        const a = t * 3 + id + j * PI;
        ring('#ffffffc7', 0, 0.04, 0.836, 0.17, 0.037, a, 0.8);
        const u = mod(t * 0.88 + id * 0.7 + j * 0.44, 1);
        const spark = sin(PI * u);
        const x = (j ? 1 : -1) * (0.79 + 0.41 * spark),
          y = -0.13 - u * 2.12;
        star(x, y, 0.075 * spark, '#ffffff');
        oval(hue, x + (j ? 0.1 : -0.1), y - 0.15, 0.035 * spark);
      }
      g.globalAlpha = alpha;
    }
    g.save();
    g.translate(0, h);
    g.rotate(rotation);
    g.scale(0.00925, 0.00925);
    g.translate(-edge * 0.5 * near, 0);
    g.scale(yaw, 1);
    if (near) {
      g.save();
      g.scale(-1, 1);
      g.globalAlpha *= near;
      const w = -edge / yaw;
      poly(
        '#0b1439',
        60,
        -99,
        w + 62,
        -94,
        w + 99,
        -57,
        w + 99,
        67,
        w + 62,
        104,
        62,
        104,
        -62,
        104,
        -99,
        67,
        -99,
        59,
        0,
        -36,
      );
      poly(hue, 61, -98, w + 61, -93, w + 98, -57, 98, -61);
      poly(hue + 'bc', 97, -62, w + 98, -58, w + 98, 65, 97, 61);
      poly(hue + '64', 98, 61, w + 98, 65, w + 61, 102, 61, 98);
      poly('#ffffff85', 97, -62, w + 98, -58, w + 98, -53, 97, -57);
      poly('#ffffff88', 97, 50, w + 98, 54, w + 98, 61, 97, 57);
      g.restore();
    }
    g.imageSmoothingQuality = 'medium';
    layer('prism' + id, 224, 224, -112, -112, 224, 224, () => prizeFace(id));
    if (shine) {
      const k = (1 + cos(p * 1.3)) * 0.5;
      aura('#ffffffad', -60 + 92 * k, -98, 44 * (0.01 + k) * near, 39 * (0.01 + k) * near);
      star(-60 + 92 * k, -97, (6 + 18 * k) * near, '#ffffff');
      star(87, 69, (12 - 9 * k) * near, '#e1ffff');
    }
    g.restore();
  }
  function whirl(t, lifetime) {
    const k = sin(5 * t);
    g.globalAlpha *= min(1, lifetime * 3);
    oval('#13082ec9', 0, 0, 2.18, 0.63);
    ring('#ff6a41', 0, 0, 2.11, 0.55, 0.12);
    if (detail) glow(0, -0.48, 2.4, '#ff5425b0', 0.58);
    for (let j = 0; j < 5; j++) {
      const y = 0.17 + j * 0.23,
        r = 0.58 + j * 0.33;
      ring(j % 2 ? '#fff096' : '#ff714f', 0, -y, r, 0.15 + r * 0.12, 0.21, t * 9 + j, 4.8, 0.09 * k);
    }
    label('!', 0, -1.55, 1.12, '#fff5aa');
  }
  function kartEffects(c, t, close) {
    if (!carGT && c.comet && !c.z) {
      const flame = 1 + 0.08 * sin(t * 34);
      if (detail && close) glow(0, -32, 225, c.hyper ? '#5ff7ff9e' : '#ff922a73', 0.75);
      for (const j of [-1, 1]) {
        const u = j * 67;
        poly(c.hyper ? '#6736fdd0' : '#ff4829b3', u, -40, j * 119, -32, j * 186, 300, j * 85, 300);
        poly(
          c.hyper ? '#1bb9ff' : '#ff9f19',
          u,
          -34,
          j * 115,
          -32,
          j * 138,
          flame * 151,
          j * 105,
          116,
          j * 98,
          217,
        );
        poly(c.hyper ? '#ddffff' : '#fffaad', j * 87, -17, j * 105, -31, j * 115, flame * 90);
        if (detail && close)
          for (let n = 0; n < 14; n++) {
            const p = mod(t * 1.8 + rand(n * 22), 1);
            const x = j * (122 + rand(12 * n) * 82 + p * 47),
              y = -125 + rand(n) * 67 + p * 241;
            poly(
              c.hyper ? (n % 3 ? '#4af7ff' : '#ff86f5') : n % 3 ? '#ffbc33' : '#fffee7',
              x,
              y,
              x + j * 6,
              y + 9,
              x + j * (4 + p * 13),
              y + 32 + p * 14,
            );
          }
      }
    }
    if (effects && c.hyper && !c.z && close) {
      for (let n = 0; n < (detail ? 4 : 2); n++) {
        const r = mod(0.94 * t + n * 0.25, 1);
        ring(
          n % 2 ? '#80ffffae' : '#e89bff99',
          0,
          -96 + 103 * r,
          152 + 98 * r,
          103 + 23 * r,
          5 - r * 3,
          t * 3 + n * 2.6,
          PI * 1.38,
        );
      }
    }
    if (c.phase) {
      oval('#8a54ff54', 0, -84, 170, 109);
      for (let j = 0; j < 3; j++) {
        const u = mod(t * 1.7 + j / 3, 1);
        ring('#c79effac', 0, -96 + u * 154, 150 + u * 24, 26, 5 - u * 3, t * 3 + j, PI * 1.55);
      }
    }
    if (c.h) {
      oval('#27f6ff33', 0, -80, 167, 148);
      ring('#54f2ffb8', 0, -80, 167, 148, 3);
      ring('#d7fffd', 0, -80, 159, 140, 5, -2.75 + 0.09 * sin(t * 3), 0.85);
      if (detail && close)
        for (let n = 0; n < 6; n++) {
          const a = t * 0.52 + (n * TAU) / 6;
          ring('#75ffff94', 0, -80, 172, 153, 5, a, 0.32);
        }
    }
    if (c.magnet) {
      for (let j = 0; j < 2; j++) {
        const r = mod(t * 1.6 + j * 0.5, 1);
        ring('#ff6298', 0, -67, 202 - r * 49, 54 - r * 15, 5 + r * 2, t * 4 + j * PI, PI * 1.25, -0.29);
      }
    }
    if (c.z) {
      for (let i = 0; i < 3; i++) ring('#ff8057', 0, -25 - i * 50, 154, 29, 7, t * 11 + i, 4.52, 0.09);
    }
  }
  function boostTails(c, a, t) {
    const hot = c.comet > 0;
    for (const j of [-1, 1]) {
      const len = (hot ? 125 : 78) + 11 * sin(t * 27 + j);
      const u = j * 35 * cos(a) - sin(a) * 34;
      const r = hot ? 65 : 50;
      aura(c.hyper ? '#3ca3ffae' : '#ff7014ae', u, -10, r, r);
      poly(c.hyper ? '#4cfbff' : hot ? '#ff8619' : '#ff5418', u - 13, -10, u + 13, -10, u + j * 16, len);
      poly(c.hyper ? '#fff' : hot ? '#fffd99' : '#ffcb41', u - 11, -12, u + 11, -12, u + j * 12, len * 0.75);
      oval('#fffced', u, -7, 9, 13);
    }
  }
  function effectMessage(car) {
    if (manual() && !throttle && car.v < 1 && S.t > 0.8) return 'GAS';
    if (car.z) return 'GEBREMST';
    if (car.duck && (car.duck > 1.2 || !car.hyper)) return 'QUAK-TURBO!';
    if (car.hyper) return 'HYPER';
    if (car.surge && !car.comet) return 'ÜBERHOLBOOST!';
    if (car.flare) return ['', 'DRIFT-TURBO', 'DOPPEL-TURBO', 'ULTRA-DRIFT!'][car.tier];
    if (car.slide) return '';
    if (canSurf(car)) return 'AUSSCHEREN';
    if (canCombine(car)) return 'EXTRA → HYPER';
    if (car.used && S.t - car.usedAt < 0.92) return extras[car.used];
    if (car.comet) return 'KOMET';
    if (car.phase) return car.b ? 'PHANTOM + TURBO' : 'PHANTOM';
    if (car.b) return 'TURBO';
    if ((car.e === 1 && car.reserve === 4) || (car.e === 4 && car.reserve === 1)) return '2× EXTRA → HYPER';
    if (car.s > 0.46 && !car.cool) return 'WINDSCHATTEN';
    if (abs(car.x) > shoulderEdge && !car.h && !car.ringOut && !car.recover) return 'ZURÜCK!';
    return '';
  }
  const rainbow = ['#ff4274', '#ff9637', '#ffe94c', '#49f892', '#42dbff', '#ac75ff'];
  // Dieselbe kleine Badeente für Helme und Serienanzeige.
  function duckIcon() {
    layer('ente', 256, 232, -64, -90, 128, 116, () => {
      g.scale(2, 2);
      g.translate(64, 90);
      const edge = '#2d1c41';
      poly(edge, -54, -39, -28, -31, -2, 8, -40, 6, -51, -17);
      poly('#ffc028', -50, -34, -23, -27, -7, 3, -39, 2, -47, -18);
      oval(edge, -3, -8, 49, 28);
      oval(grad(-35, 49, '#ffee59', '#ffcc17', '#fa8621'), -3, -9, 46, 26);
      oval('#f28a13', -22, -7, 23, 16);
      oval('#ffee52', -23, -10, 21, 14);
      oval('#fffaba', -28, -16, 9, 3);
      oval(edge, 10, -42, 39, 36);
      oval(grad(-75, 64, '#fff582', '#ffda1e', '#ffa816'), 10, -42, 36, 33);
      poly('#ffdb2f', -7, -69, -19, -86, 1, -79, 7, -86, 13, -70);
      oval('#fff9b4', -1, -65, 11, 4);
      oval('#ff7b36', -17, -28, 6, 4);
      oval('#953126', 29, -25, 21, 10);
      oval('#ff6642', 29, -22, 17, 5);
      oval('#c54613', 32, -32, 23, 8);
      oval('#ff8331', 32, -34, 22, 7);
      oval('#ffe9a0', 39, -36, 9, 2);
      // Sonnenbrille mit türkisfarbenen Reflexen.
      rect('#111632', -28, -54, 76, 6);
      for (const cx of [-3, 30]) {
        oval('#111633', cx, -46, 16, 13);
        oval(grad(-55, 18, '#56649a', '#0a1833'), cx, -46, 13, 10);
        poly('#9efaff', cx - 10, -47, cx - 3, -54, cx + 3, -54, cx - 7, -44);
        poly('#fff', cx - 5, -43, cx + 6, -53, cx + 8, -52, cx - 3, -43);
      }
    });
  }
  function duckHelmet(c, t, s, angle) {
    if (!c.duck || s < 15) return;
    const u = 2.4 - c.duck;
    const size = effects ? min(1, u * 9, c.duck * 7) * (1 + 0.23 * sin(u * 22) * exp(-4 * u)) : 1;
    g.save();
    g.translate(0, -48 + (effects ? 2 * sin(12 * t) : 0));
    g.rotate(effects ? 0.11 * sin(t * 9) - angle * 0.35 : 0);
    g.scale(size, size);
    if (effects && s > 52) aura('#ffde526c', 0, -32, 105, 84);
    duckIcon();
    g.restore();
  }
  function rainbowWake(c, t, own, s) {
    if (!effects || !c.duck || c.z || s < 17) return;
    g.save();
    g.globalAlpha *= min(1, c.duck * 4, (2.4 - c.duck) * 10) * (own ? 0.94 : 0.68);
    const bend = -c.u * 5 + sin(t * 8) * 10;
    for (const side of [-1, 1]) {
      const length = own ? 230 : 136;
      for (let i = 0; i < rainbow.length; i++) {
        const x = side * (45 + i * 10);
        const tail = side * (58 + i * 22) + bend;
        poly(rainbow[i], x, -9, x + side * 11, -9, tail + side * 23, length, tail, length);
      }
      if (!own || !detail || effects !== 2) continue;
      for (let i = 0; i < 14; i++) {
        const k = mod(t * (0.87 + rand(i) * 0.57) + i * 0.3819, 1);
        const x = side * (102 + rand(i + 1) * 212 * k) + bend * k;
        const y = 16 + 143 * k - 251 * rand(i * 31) * sin(PI * k);
        const r = 4 + 14 * sin(PI * k);
        const tint = rainbow[i % rainbow.length];
        if (i % 3) star(x, y, r * 0.64, tint);
        else {
          oval(tint + '50', x, y, r);
          ring('#ffffffbb', x, y, r, r, 2);
          oval('#fff', x - r * 0.34, y - r * 0.53, r * 0.28, r * 0.17);
        }
      }
    }
    g.restore();
  }
  // Die Gischt bleibt seitlich vom Kart. Die Ideallinie ist immer frei.
  function waveCrest(c, t, own) {
    const progress = 1.2 - c.surge;
    const height = ease(progress / 0.19) * ease(c.surge / 0.36);
    g.save();
    g.globalAlpha *= height * (own ? 1 : 0.72);
    for (const side of [-1, 1]) {
      g.save();
      g.scale(side, 1);
      const crest = height * (side === -c.dir ? 1 : 0.74) * (1 + 0.045 * sin(24 * t + side));
      const high = -208 * crest;
      const left = 168 + crest * 23;
      g.beginPath();
      g.moveTo(40, 320);
      g.bezierCurveTo(126, 120, 91, high - 26, left, high);
      g.quadraticCurveTo(247, high + 5, 223, high + 66);
      g.bezierCurveTo(201, high + 5, 151, high + 83, 240, 86);
      g.lineTo(308, 320);
      g.closePath();
      const wash = g.createLinearGradient(0, high, 0, 280);
      wash.addColorStop(0, '#edffff');
      wash.addColorStop(0.14, '#6ffff5');
      wash.addColorStop(0.49, '#128af8d4');
      wash.addColorStop(1, '#3c4dff00');
      g.fillStyle = wash;
      g.fill();
      g.lineCap = 'round';
      for (let j = 0; j < 3; j++) {
        g.strokeStyle = j === 0 ? '#fff' : '#89fffbad';
        g.lineWidth = 7 - j * 2;
        g.beginPath();
        g.moveTo(111 + 25 * j, 104 + 22 * j);
        g.bezierCurveTo(145 + 11 * j, high - 18 + 31 * j, 202, high - 9 + j * 20, 225, high + 43);
        g.stroke();
      }
      if (effects === 2 && own && detail)
        for (let i = 0; i < 14; i++) {
          const n = mod(rand(i + 17) * 2 + t * 1.7, 1);
          const x = left + 21 + 148 * n * rand(i);
          const y = high + 12 - (58 + 92 * rand(i + 31)) * sin(PI * n) + n * n * 189;
          oval(i % 3 ? '#ecffff' : '#64fff6', x, y, 2 + (1 - n) * 4, 4 + 3 * n);
        }
      g.restore();
    }
    g.restore();
  }
  // Das Kart wurde in 36 Kamerawinkeln gerendert. Für Lackierungen nur
  // die verwendeten Ansichten einfärben, mit kleinerer Auflösung für Rivalen.
  const gt = $('streetGT'),
    hero = $('gtHero'),
    cityImage = $('skyline'),
    appearance = $('appearance');
  remember(appearance, 'island');
  let carGT = appearance.value !== 'kart';
  let street = appearance.value === 'street';
  document.body.classList.toggle('gt', street);
  appearance.onchange = () => {
    carGT = appearance.value !== 'kart';
    street = appearance.value === 'street';
    document.body.classList.toggle('gt', street);
    skins.clear();
    setupDriver();
    if (!peer && !live) select();
    if ($('garage').open) paintPreview();
  };
  gt.addEventListener('load', paintPreview);

  // Orthografische GT-Kamera, dieselben 200 Pixel/m und 9° wie im 808-Atlas.
  function makeDriverGL(data) {
    const header = new DataView(data).getUint32(0, true);
    const model = JSON.parse(new TextDecoder().decode(new Uint8Array(data, 4, header)));
    const { vertexCount, indexCount, materials, parts } = model;
    if (!vertexCount || !indexCount || materials.length > 24 || parts.length !== 5) throw Error('GT mesh');
    const vertices = new Uint8Array(data, header + 4, vertexCount * 12);
    const indices = new Uint16Array(data, vertices.byteOffset + vertices.byteLength, indexCount);
    const canvas = document.createElement('canvas');
    canvas.width = 960;
    canvas.height = 570;
    const gl = canvas.getContext('webgl2', {
      alpha: true,
      antialias: true,
      premultipliedAlpha: true,
    });
    if (!gl) throw Error('GT WebGL 2');
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    const software =
      ext &&
      /swiftshader|llvmpipe|softpipe|software|basic render|lavapipe|swrast/i.test(
        gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),
      );
    const program = gl.createProgram();
    const vao = gl.createVertexArray();
    const vbo = gl.createBuffer();
    const ibo = gl.createBuffer();
    const sky = gl.createTexture();
    const tyre = gl.createTexture();
    let disposed = false;
    function dispose() {
      if (disposed) return;
      disposed = true;
      gl.deleteProgram(program);
      gl.deleteVertexArray(vao);
      gl.deleteBuffer(vbo);
      gl.deleteBuffer(ibo);
      gl.deleteTexture(sky);
      gl.deleteTexture(tyre);
      gl.getExtension('WEBGL_lose_context')?.loseContext();
    }
    function stage(type, source) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      gl.attachShader(program, shader);
      gl.deleteShader(shader);
      return shader;
    }
    const vert = stage(
      gl.VERTEX_SHADER,
      `#version 300 es
precision highp float;
layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
layout(location=2) in vec2 ids;
uniform mat3 pose;
uniform bool orbit;
uniform mat4 projection;
uniform vec3 origin, suspension;
uniform vec4 hub[5], spin[5], base[24], surface[24];
uniform vec3 paint, leftDent, rightDent;
out vec3 P, N;
out vec3 rubberUV, body;
flat out vec4 tint, finish;
// Koordinaten des 808 in Metern. Der Stoß knickt das getroffene Ende
// vor dem Radkasten ein. Ein seitlicher Treffer drückt nur die Tür ein.
vec3 crush(vec3 p) {
  float end=abs(p.y)<1.?0.:sign(p.y);
  float side=sign(p.x);
  vec3 zone=mix(leftDent,rightDent,smoothstep(-.48,.48,p.x));
  float dent=end==0.?zone.y:end>0.?zone.x:zone.z;
  if(dent==0.)return p;
  float depth=end*p.y;
  float sideX=side*p.x;
  float metal=1.-smoothstep(.78,1.05,p.z);
  if(end==0.){
    float box=smoothstep(.5,.92,sideX)*(1.-smoothstep(.27,.91,abs(p.y+.04)));
    float crease=1.-smoothstep(.0,.21,abs(p.z-.50-.13*p.y));
    p.x-=side*dent*metal*box*(.07+.145*crease);
    p.z-=dent*metal*box*(.02+.04*crease);
  }else{
    // Der Stoßfänger staucht sich vor dem Radhaus, die äußere
    // Blechkante senkt sich. Das mittlere Kennzeichen bleibt lesbar.
    float buckling=dent*metal*smoothstep(1.56,2.095,depth);
    float shoulder=smoothstep(.21,.99,sideX);
    float ridge=1.-smoothstep(0.,.28,abs(p.z-.49-.17*sideX));
    p.y-=end*buckling*(.17+shoulder*(.096+.043*ridge));
    p.x-=clamp(p.x,-1.,1.)*buckling*(.099+.056*ridge);
    p.z+=buckling*(.015-.054*smoothstep(.34,.84,p.z)+shoulder*(.078-.224*ridge));
    float pleat=1.-smoothstep(.04,.245,abs(depth-1.83));
    p.z+=dent*pleat*metal*smoothstep(.6,.83,p.z)*(.079-.074*shoulder);
  }
  return p;
}
void main() {
  int m=int(ids.x), part=int(ids.y);
  tint=base[m]; finish=surface[m];
  if(tint.a==1.) tint.rgb=paint;
  vec3 p=position*.0001;
  vec3 n=normal;
  body=part==0?p:vec3(0.);
  rubberUV=vec3(0.);
  if(part!=0){
    vec4 h=hub[part], a=spin[part];
    p-=h.xyz;
    rubberUV=vec3(.5+.5*p.yz*vec2(sign(h.x),-1.)/h.w,abs(n.x));
    // Bremssättel folgen der Lenkachse, drehen aber nicht mit der Felge.
    if(tint.a!=4.){
      mat2 w=mat2(a.x,-a.y,a.y,a.x);
      p.yz=w*p.yz; n.yz=w*n.yz;
    }
    mat2 s=mat2(a.z,-a.w,a.w,a.z);
    p.xy=s*p.xy; n.xy=s*n.xy;
    p+=h.xyz;
  }else if(any(greaterThan(leftDent+rightDent,vec3(0.)))){
    // Lokale Tangenten mitverformen, damit die Spiegelungen der Falte folgen.
    vec3 q=crush(p);
    if(dot(q-p,q-p)>1e-12){
      vec3 u=normalize(cross(n,abs(n.z)<.9?vec3(0,0,1):vec3(0,1,0)));
      vec3 v=cross(n,u);
      vec3 face=cross(crush(p+.006*u)-q,crush(p+.006*v)-q);
      if(dot(face,face)>1e-15)n=normalize(face);
      p=q;
    }
  }
  if(orbit && part==0){
    // Kleine Nick- und Wankwinkel um den Schwerpunkt des Aufbaus,
    // einschließlich des quadratischen Terms. Die Räder bleiben auf der Straße.
    vec3 angle=vec3(suspension.xy,0.);
    vec3 dp=cross(angle,p-vec3(0.,0.,.39));
    vec3 dn=cross(angle,n);
    p+=dp+.5*cross(angle,dp);
    p.z+=suspension.z;
    n+=dn+.5*cross(angle,dn);
  }
  N=pose*n;
  if(orbit){
    // Die drei Achsen enthalten bereits Neigung und Drehung der Karosserie.
    // Die Position des Modells liegt zwischen den Radaufstandspunkten.
    P=pose*p;
    gl_Position=projection*vec4(P+origin,1.);
    return;
  }
  vec3 pivot=vec3(0,0,.52);
  P=pose*(p-pivot)+pivot;
  vec2 yz=mat2(.15643447,.98768834,.98768834,-.15643447)*vec2(P.y,P.z-.62);
  gl_Position=vec4(P.x*(200./480.), yz.x*(200./285.), yz.y*.18, 1.);
}`,
    );
    const frag = stage(
      gl.FRAGMENT_SHADER,
      `#version 300 es
precision highp float;
in vec3 P, N;
in vec3 rubberUV, body;
uniform mat3 pose;
uniform vec3 leftDent, rightDent;
flat in vec4 tint, finish;
uniform vec4 light;
uniform vec2 coast;
uniform sampler2D city, lettering;
out vec4 result;
uniform bool orbit;
uniform vec3 observer;
uniform vec4 fogFade;
vec3 eye;
float sq(float x){return x*x;}
float pow5(float x){return x*sq(sq(x));}
// Glanz der metallischen Grundierung und getrennte Klarlackschicht.
vec3 lamp(vec3 n,vec3 l,vec3 f0,float a,float coat) {
  vec3 h=normalize(eye+l);
  float nl=max(0.,dot(n,l)), nv=max(.06,dot(n,eye)), nh=max(0.,dot(n,h));
  vec3 f=mix(f0,vec3(1.),pow5(1.-max(0.,dot(eye,h))));
  float d=1.-nh*nh;
  float ggx=a/sq(d+a*nh*nh);
  float clear=.012/sq(d+.012*nh*nh);
  return (f*ggx+coat*.048*clear)*nl/(12.566*(nl*nv+.085));
}
// Der Lack haftet an der ursprünglichen Oberfläche. Eine Falte
// besteht aus eingezogenem Blech und einer aufgeworfenen Kante.
float foldLine(vec2 p, vec2 axis, float width, float slope, inout vec2 tilt) {
  float t=dot(p,axis)/width;
  float d=max(0.,1.-t*t);
  tilt-=axis*(slope*d*t);
  return d*d;
}
void main(){
  // Blickrichtung je Bildpunkt für den Klarlack und die Spiegelungen.
  eye=orbit?normalize(observer-P):vec3(0.,-.98768834,.15643447);
  vec3 n=normalize(N);
  if(dot(n,eye)<0.) n=-n;
  float stress=0., scar=0., glint=0., socket=0., dent=0.;
  if(any(greaterThan(leftDent+rightDent,vec3(0.)))){
    float x=abs(body.x), y=abs(body.y), side=sign(body.x);
    vec3 zone=body.x<0.?leftDent:rightDent;
    bool door=y<1.;
    float d=door?zone.y:(body.y>0.?zone.x:zone.z);
    if(d>0. && (door?x>.7:y>1.55)){
      float exposed=door?smoothstep(.7,.88,x):smoothstep(1.55,1.93,y);
      // Über die Stoßfängerecke entlang der Seitenwand abwickeln.
      vec2 q=door?vec2(body.y*.57,body.z-.505):
        vec2(x-.75+.75*(2.18-y),body.z-(body.y>0.?.49:.64));
      q.y+=.015*side;
      float area=length(q*vec2(1.,1.34));
      dent=d*exposed*(1.-smoothstep(.105,.55,area));
      vec2 tilt=vec2(0.);
      float fold=foldLine(q,vec2(.22*side,.98),.091,1.73,tilt);
      fold+=.6*foldLine(q+vec2(.047,-.065),vec2(.69,-.72),.056,1.41,tilt);
      fold+=.5*foldLine(q+vec2(-.073,.022),vec2(.90,.41),.037,1.18,tilt);
      vec3 ripple=door?vec3(0.,tilt):vec3(tilt.x*side,0.,tilt.y);
      n=normalize(n+pose*ripple*dent*.72);
      stress=clamp(dent*fold,0.,1.);
      socket=smoothstep(.22,.63,dent);
      // Unregelmäßige Schrammen ohne laufendes Zufallsrauschen.
      float chip=abs(fract(dot(q,vec2(-18.9,29.4)))-.5);
      vec2 m=abs(fract(vec2(q.x+q.y*.52,q.y-.23*q.x)*vec2(15.9,21.8)+chip*.54+area*18.)-.5);
      vec2 scratch=q+vec2(m.y-.25,m.x-.25)*(door?.01:.026);
      float axis=door?scratch.y+.095*scratch.x:
        scratch.y+(.105*side+.12)*scratch.x-.18*abs(scratch.x-.08);
      float split=door?abs(scratch.y+.078+.136*scratch.x):
        abs(scratch.y-.105+scratch.x*1.26-.49*abs(scratch.x-.04));
      float second=axis-.047-(door?.024:.18)*q.x;
      float cut=min(abs(axis),min(abs(second),split));
      float lip=min(abs(axis+.011),min(abs(second+.006),abs(split-.009)));
      float abrasion=smoothstep(.07,.46,dent-.24*area);
      float grit=m.x+m.y+.47*chip;
      scar=abrasion*max(.69*smoothstep(.67,1.03,grit),1.-smoothstep(.002,.019,cut));
      glint=smoothstep(.13,.56,dent)*(1.-smoothstep(.002,.011,lip))*(.87-chip);
      glint+=smoothstep(.19,.76,dent)*smoothstep(.77,1.07,grit)*(1.-smoothstep(.0,.048,cut));
    }
  }
  vec3 r=reflect(-eye,n);
  float nv=max(0., dot(n,eye));
  float edge=pow5(1.-nv);
  float metal=finish.x, rough=finish.y, coat=finish.z;
  vec3 albedo=tint.rgb;
  rough=min(1.,rough+.23*stress);
  coat*=1.-.76*stress;
  bool glass=tint.a==2.;
  if(tint.a==3.){
    float text=texture(lettering,rubberUV.xy).r;
    albedo+=vec3(.78)*text*smoothstep(.48,.76,rubberUV.z)*light.w;
  }
  vec3 f0=mix(vec3(.038),albedo,metal);
  float a=max(.009,sq(sq(rough)));
  // Spiegelung der Skyline und der vorbeiziehenden Lichtbänder.
  float u=atan(r.x,r.y+.00001)*.31831+light.x+.06*P.x;
  float v=clamp(.54-.48*r.z,.015,.97);
  vec3 image=textureLod(city,vec2(u,v),rough*4.3+1.63+1.45*edge).rgb;
  image=image*image*(1.-smoothstep(.84,.997,abs(r.z)));
  float high=smoothstep(-.12,.53,r.z);
  vec3 env=mix(vec3(.018,.024,.048),vec3(.19,.33,.56),high);
  env+=image*mix(.92,2.5,high);
  float span=abs(r.z-.33+.12*abs(r.x)+.014*light.y);
  env+=vec3(.67,.91,1.)*1.8*(1.-smoothstep(.022,.05+.19*rough,span));
  float ribbon=abs(.85*abs(r.x)-.71+.12*r.z+.08*P.x);
  env+=mix(vec3(.25,.78,1.),vec3(1.,.18,.085),step(0.,r.x))
    *1.75*(1.-smoothstep(.012,.042+.15*rough,ribbon));
  vec3 l=normalize(vec3(2.1,light.y-P.y,4.4-P.z));
  vec3 key=vec3(-.45,-.72,.5283);
  vec3 fill=vec3(.12,.21,.4)+vec3(.57,.78,.93)*max(0.,dot(n,key));
  fill+=vec3(1.,.70,.52)*max(0.,dot(n,l))*.68;
  vec3 rgb=albedo*fill*(1.-metal*.55);
  rgb+=env*(mix(f0,vec3(1.),edge)+coat*(.045+.33*edge))*(1.-rough*.85);
  rgb+=lamp(n,key,f0,a,coat)*vec3(.55,.74,.91);
  rgb+=lamp(n,l,f0,a,coat)*vec3(2.1,1.4,.93);
  if(glass){
    vec2 uv=vec2(.225+P.x*.214+light.x*.35+r.x*.17,.225+.60*(1.2-P.z)+.045*r.z);
    vec3 skyline=textureLod(city,uv,2.22).rgb;
    float rim=smoothstep(.92,1.24,P.z);
    rgb=.21*rgb+skyline*skyline*vec3(.24,.40,.60)+vec3(.075,.21,.35)*rim*rim;
  }
  // An der Küste gibt der Himmel die Farbe der Glanzlichter vor.
  // In Schatten und im Rifftunnel bleibt ein kühles Streulicht.
  if(coast.x>0.) {
    vec3 sun=normalize(vec3(-.65,-.48,.92));
    vec3 sky=vec3(.12,.29,.55)*high+image*vec3(.48,.57,.66);
    vec3 clear=albedo*(vec3(.40,.53,.69)+max(dot(n,sun),0.)*vec3(.95,.84,.63)*coast.y);
    clear+=sky*(.09+edge*.78+f0*.27)*(1.-rough*.67);
    clear+=lamp(n,sun,f0,a,coat)*vec3(1.,.94,.78)*coast.y;
    if(glass) clear=vec3(.013,.051,.099)+image*vec3(.13,.20,.24)+high*vec3(.025,.057,.081);
    rgb=mix(rgb,clear,coast.x);
  }
  // Unterboden und Rücklichter folgen dem Wagen, auch im Looping.
  vec3 local=orbit ? transpose(pose)*P : P;
  float ao=smoothstep(.02,.67,local.z);
  float up=orbit ? dot(pose[2],n) : n.z;
  rgb*=mix(.18,1.,ao)*(.49+.51*smoothstep(-.69,.12,up));
  if(tint.a==5.) rgb+=vec3(.76,.001,.007)*(1.+light.z*1.35);
  else if(tint.a==6.) rgb+=vec3(4.,.092,.096)+light.z*vec3(4.,.41,.31);
  else rgb+=albedo*finish.w;
  vec3 rear=orbit?body:local;
  if(rear.y < -1.92){
    float z=rear.z-.644-.077*abs(rear.x);
    rgb+=vec3(.65,.001,.003)*(1.+light.z*1.8)*exp(-abs(z)*29.)*smoothstep(.07,.56,abs(rear.x));
  }
  // Die Front hat schmale Lichtbänder, eingelassene Projektoren und
  // Kühllamellen. Alle Details folgen beim Eindrücken dem Blech.
  float pitchWidth=fwidth(body.z)*31.;
  if(orbit && body.y>1.24){
    float x=abs(body.x), z=body.z;
    float h=(2.16-body.y)*.45+(z-.48)*.75;
    float wing=smoothstep(.38,.98,x);
    if(h>.0 && z>.43 && x>.32){
      float y=h-.025-.107*wing;
      float span=smoothstep(.385,.50,x)*(1.-smoothstep(.885,.968,x-.37*y));
      float border=abs(y-.042)-(.018+.054*wing);
      float pane=1.-smoothstep(-.006,.002,border);
      vec3 lens=vec3(.006,.015,.032)+.13*rgb;
      float strip=abs(y+.005+.015*wing);
      float tube=1.-smoothstep(.009,.024,strip);
      float bar=(1.-smoothstep(.007,.013,abs(y-.074-.016*wing)))*smoothstep(.55,.65,x);
      vec2 module=vec2((fract((x+.04-.2*y)/.093)-.5)*.093,y-.038);
      float bulb=length(module*vec2(1.,1.28));
      float ring=smoothstep(.56,.62,x)*(1.-smoothstep(.827,.89,x))*(1.-smoothstep(.023,.034,bulb));
      lens+=vec3(.42,.85,1.)*(.22+4.5*max(tube,bar)+ring*(.53+1.55*(1.-smoothstep(.0,.014,bulb))));
      float frame=smoothstep(.0,.018,-border);
      rgb=mix(rgb,lens*(.17+.83*frame),span*pane);
      rgb+=span*vec3(.23,.61,1.)*exp(-24.*strip);
    }
    if(z>.51 && x<.72){
      // Zwei nach innen gezogene Luftauslässe mit versenkten Streben.
      float arc=x+.27*body.y-.85;
      float slot=max(abs(arc)-.063,abs(body.y-1.58)-.135);
      float ribs=smoothstep(.02,.98,sin(body.y*86.+x*14.));
      rgb+=vec3(.16,.2,.26)*(1.-smoothstep(.003,.011,abs(slot)));
      rgb=mix(rgb,vec3(.005,.018,.031)+vec3(.019,.026,.032)*ribs,1.-smoothstep(-.017,.0,slot));
    }
    if(body.y>2.07 && z>.16 && z<.455){
      float f=x+.38*(z-.22);
      float rim=abs(z-.304)-.124;
      float mask=1.-smoothstep(-.017,.0,max(f-.628,rim));
      float band=z*31.;
      float fins=pow(.5+.5*cos(band*6.283),3.)*(1.-smoothstep(.34,.7,pitchWidth));
      vec3 metal=vec3(.072,.119,.148);
      rgb=mix(rgb,vec3(.005,.008,.017)+metal*fins*.64,mask);
      float crest=max(abs(x*.46+.311-z)-.011,x-.084);
      rgb+=vec3(.73,.96,1.)*(1.-smoothstep(.0,.007,crest));
      float duct=smoothstep(.64,.68,f)*(1.-smoothstep(.838,.87,x))*(1.-smoothstep(-.013,.0,rim));
      rgb=mix(rgb,vec3(.003,.008,.011)+metal*fins*.55,duct);
      rgb+=metal*(1.-smoothstep(.004,.018,abs(f-.645)))*(1.-smoothstep(-.02,.0,rim));
    }
  }
  // Die zersplitterte Leuchte verliert nur am Einschlag ihr Licht.
  if(dent>0.){
    float lens=(finish.w>0.||tint.a>=5.)?1.:0.;
    rgb*=1.-.985*socket*lens;
    rgb*=(1.-.76*stress)*(1.-.4*dent);
    rgb=mix(rgb,vec3(.007,.011,.02),scar);
    rgb+=vec3(.93,1.07,1.21)*glint;
  }
  vec3 color=pow(1.-exp(-max(rgb,vec3(0.))*1.04),vec3(.45455));
  if(orbit){
    color=mix(color,fogFade.rgb,smoothstep(42.,159.,length(observer-P)));
    result=vec4(color*fogFade.a,fogFade.a);
  }else result=vec4(color,1.);
}`,
    );
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      const message = gl.getShaderInfoLog(vert) || gl.getShaderInfoLog(frag) || gl.getProgramInfoLog(program);
      dispose();
      throw Error(message);
    }
    gl.useProgram(program);
    gl.enable(gl.DEPTH_TEST);
    gl.enable(gl.CULL_FACE);
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
    gl.bufferData(gl.ARRAY_BUFFER, vertices, gl.STATIC_DRAW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, indices, gl.STATIC_DRAW);
    gl.vertexAttribPointer(0, 3, gl.SHORT, false, 12, 0);
    gl.vertexAttribPointer(1, 3, gl.BYTE, true, 12, 6);
    gl.vertexAttribPointer(2, 2, gl.UNSIGNED_BYTE, false, 12, 9);
    for (let i = 0; i < 3; i++) gl.enableVertexAttribArray(i);
    gl.bindVertexArray(null);
    const loc = (name) => gl.getUniformLocation(program, name);
    const types = {
      'Arc teal metal': 1,
      Smoke: 2,
      'Race rubber': 3,
      'Soft compound': 3,
      Amber: 4,
      Lens: 5,
      'Brake LED': 6,
    };
    gl.uniform4fv(
      loc('base[0]'),
      materials.flatMap((m) => [...m.color, types[m.name] || 0]),
    );
    gl.uniform4fv(
      loc('surface[0]'),
      materials.flatMap((m) => [m.metallic, m.roughness, m.coat, m.emission]),
    );
    gl.uniform4fv(
      loc('hub[0]'),
      parts.flatMap((p) => [...p.center, p.radius]),
    );
    gl.uniform1i(loc('city'), 0);
    gl.uniform1i(loc('lettering'), 1);
    const rubber = document.createElement('canvas');
    rubber.width = rubber.height = 384;
    const ctx = rubber.getContext('2d');
    ctx.translate(192, 192);
    ctx.textAlign = 'center';
    ctx.font = 'italic 900 20px sans-serif';
    ctx.fillStyle = 'white';
    for (const text of ['MICHELIN', 'PILOT SPORT']) {
      for (let i = 0; i < text.length; i++) {
        ctx.save();
        ctx.rotate((i - (text.length - 1) / 2) * 0.086);
        ctx.fillText(text[i], 0, -162);
        ctx.restore();
      }
      ctx.rotate(Math.PI);
    }
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D, tyre);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, rubber);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, sky);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.MIRRORED_REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texImage2D(
      gl.TEXTURE_2D,
      0,
      gl.RGBA,
      1,
      1,
      0,
      gl.RGBA,
      gl.UNSIGNED_BYTE,
      new Uint8Array([58, 79, 107, 255]),
    );
    const matrix = new Float32Array(9);
    const wheels = new Float32Array(20);
    const pose = loc('pose'),
      orbit = loc('orbit'),
      projection = loc('projection'),
      origin = loc('origin'),
      suspension = loc('suspension'),
      observer = loc('observer'),
      fogFade = loc('fogFade'),
      leftDent = loc('leftDent'),
      rightDent = loc('rightDent'),
      spin = loc('spin[0]'),
      color = loc('paint'),
      coast = loc('coast'),
      light = loc('light');
    let loaded = false,
      previous,
      last = 0,
      finish;
    const linear = (x) => Math.pow(((x & 255) / 255 + 0.055) / 1.055, 2.4);
    function legacyPose(yaw, pitch, roll) {
      const ca = Math.cos(yaw),
        sa = Math.sin(yaw),
        cp = Math.cos(pitch),
        sp = Math.sin(pitch);
      const cr = Math.cos(roll),
        sr = Math.sin(roll);
      matrix[0] = ca * cr + sa * sp * sr;
      matrix[1] = -sa * cr + ca * sp * sr;
      matrix[2] = -cp * sr;
      matrix[3] = sa * cp;
      matrix[4] = ca * cp;
      matrix[5] = sp;
      matrix[6] = ca * sr - sa * sp * cr;
      matrix[7] = -sa * sr - ca * sp * cr;
      matrix[8] = cp * cr;
      return matrix;
    }
    function draw(yaw, pitch, roll, steer, distance, paint, brake, clock, car, still = false, view = null) {
      if (disposed || gl.isContextLost()) return null;
      // Der Rundumblick teilt sich den Tiefenpuffer mit Fahrbahn und Gegnern.
      // Die Einzelansicht hat ihre eigene feste Größe und transparenten Grund.
      if (!view) {
        if (canvas.width !== 960) canvas.width = 960;
        if (canvas.height !== 570) canvas.height = 570;
        gl.viewport(0, 0, 960, 570);
        gl.clearColor(0, 0, 0, 0);
        gl.clearDepth(1);
      }
      gl.useProgram(program);
      gl.bindVertexArray(vao);
      gl.enable(gl.DEPTH_TEST);
      gl.depthFunc(gl.LESS);
      gl.depthMask(true);
      gl.enable(gl.CULL_FACE);
      gl.frontFace(gl.CCW);
      gl.cullFace(gl.BACK);
      gl.disable(gl.POLYGON_OFFSET_FILL);
      gl.disable(gl.SCISSOR_TEST);
      gl.colorMask(true, true, true, true);
      gl.activeTexture(gl.TEXTURE1);
      gl.bindTexture(gl.TEXTURE_2D, tyre);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, sky);
      gl.uniform1i(orbit, view ? 1 : 0);
      const opacity = view?.fade ?? 1;
      if (view) {
        const { matrix, origin: at, eye, fog } = view;
        gl.uniformMatrix4fv(projection, false, matrix);
        gl.uniform3fv(origin, at);
        if (view.suspension) gl.uniform3fv(suspension, view.suspension);
        else gl.uniform3f(suspension, 0, 0, 0);
        gl.uniform3f(observer, eye[0] - at[0], eye[1] - at[1], eye[2] - at[2]);
        gl.uniform4f(fogFade, fog[0], fog[1], fog[2], opacity);
      }
      if (opacity < 1) {
        gl.enable(gl.BLEND);
        gl.blendEquation(gl.FUNC_ADD);
        gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      } else gl.disable(gl.BLEND);
      const sceneMap = street ? cityImage : $('bridge');
      if (!loaded && sceneMap.naturalWidth) {
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, sceneMap);
        gl.generateMipmap(gl.TEXTURE_2D);
        loaded = true;
      }
      if (finish !== paint) {
        finish = paint;
        const value = parseInt(paint.slice(1), 16);
        gl.uniform3f(color, linear(value >> 16), linear(value >> 8), linear(value));
      }
      gl.uniformMatrix3fv(pose, false, view ? view.basis : legacyPose(yaw, pitch, roll));
      gl.uniform3f(leftDent, dentDepth(car?.noseL), dentDepth(car?.doorL), dentDepth(car?.tailL));
      gl.uniform3f(rightDent, dentDepth(car?.noseR), dentDepth(car?.doorR), dentDepth(car?.tailR));
      for (let i = 1; i < 5; i++) {
        const angle = distance / parts[i].radius;
        wheels[i * 4] = Math.cos(angle);
        wheels[i * 4 + 1] = Math.sin(angle);
        wheels[i * 4 + 2] = i > 2 ? Math.cos(steer) : 1;
        wheels[i * 4 + 3] = i > 2 ? Math.sin(steer) : 0;
      }
      gl.uniform4fv(spin, wheels);
      if (!street) {
        const sector = long ? floor(distance / 8000) : sky ? floor(vistaAt(sectorAt(distance)) / 2) : S.a;
        const sun = sector === 0 ? 1 : sector === 1 ? 0.53 : 0.13;
        const shade = gp ? reefFade(distance) : 0;
        gl.uniform2f(coast, (0.56 + 0.44 * sun) * (1 - 0.48 * shade), sun * (1 - 0.91 * shade));
      }
      const speed = still
        ? 0
        : view
          ? Math.abs(car?.v || 0)
          : previous === undefined
            ? 0
            : Math.abs(distance - previous) / Math.max(0.001, clock - last);
      const phase = distance * (Math.PI / 18) + clock * 0.12;
      gl.uniform4f(
        light,
        distance * 0.002 + clock * 0.004,
        7 * Math.sin(phase),
        brake ? 1 : 0,
        1 / (1 + speed * 0.11),
      );
      // Beim Fahrzeugwechsel im Stand die Radunschärfe der Rennkamera nicht verändern.
      if (!still && !view) {
        previous = distance;
        last = clock;
      }
      if (!view) gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.drawElements(gl.TRIANGLES, indexCount, gl.UNSIGNED_SHORT, 0);
      gl.bindVertexArray(null);
      if (opacity < 1) gl.disable(gl.BLEND);
      return canvas;
    }
    return { draw, dispose, gl, canvas, software };
  }

  function dentDepth(loss) {
    return 1 - Math.exp(-0.047 * (loss || 0));
  }
  // Die HTML-Einzeldatei bringt dasselbe Modell mit wie die Website.
  // Der 2D-Ersatz steht beim Laden und bei Kontextverlust sofort bereit.
  let driver = null,
    driverRequest = 0,
    driverSlow = false;
  // 3D-Bahn mit rechtshändigem Koordinatensystem. Eine Einheit ist ein Meter.
  function orbitCoordinates() {
    const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
    const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
    const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    const norm = (a) => mul(a, 1 / (Math.hypot(...a) || 1));
    const point = ({ p, r, f, u }, x = 0, y = 0, z = 0) => [
      p[0] + r[0] * x + f[0] * y + u[0] * z,
      p[1] + r[1] * x + f[1] * y + u[1] * z,
      p[2] + r[2] * x + f[2] * y + u[2] * z,
    ];
    const rotate = (o, turn, pitch = 0, roll = 0) => {
      const r = add(mul(o.r, cos(turn)), o.f, -sin(turn));
      const along = add(mul(o.f, cos(turn)), o.r, sin(turn));
      const f = add(mul(along, cos(pitch)), o.u, sin(pitch));
      const up = cross(r, f);
      return {
        p: o.p,
        r: add(mul(r, cos(roll)), up, -sin(roll)),
        f,
        u: add(mul(up, cos(roll)), r, sin(roll)),
      };
    };
    return { add, mul, dot, cross, norm, point, rotate };
  }
  const orbitMath = orbitCoordinates();
  function orbitRoute() {
    const { add, mul, cross, norm } = orbitMath;
    // Bahnrahmen kontinuierlich um den Looping führen. Die Ausfahrt
    // verläuft neben der Einfahrt. Am Scheitel zeigt oben zur Straße.
    const centers = new Map([[0, [0, 0, roadHeight(0)]]]);
    let lo = 0,
      hi = 0;
    function frame(d) {
      const flat = yaw(d) * 0.64;
      const s = sky ? clip(loopAt(d), 0, 180) : 0;
      const phase = (s * TAU) / 180;
      const right = [cos(flat), -sin(flat), 0];
      const forward = [sin(flat), cos(flat), 0];
      const slope = (roadHeight(d + 0.25) - roadHeight(d - 0.25)) * 2;
      const up = [0, 0, 1];
      const bend = 0.205 * (1 - cos(phase));
      const v = add(add(mul(forward, cos(phase)), up, sin(phase) + slope), right, bend);
      const f = norm(v);
      const normal = norm(cross(right, f)),
        r = cross(f, normal);
      return { r, f, u: normal, v };
    }
    function center(n) {
      while (hi < n) {
        const next = add(centers.get(hi), frame(hi + 0.5).v);
        centers.set(++hi, next);
      }
      while (lo > n) {
        const next = add(centers.get(lo), frame(lo - 0.5).v, -1);
        centers.set(--lo, next);
      }
      return centers.get(n);
    }
    return (d) => {
      const i = floor(d),
        s = d - i,
        p = center(i),
        a = frame(d);
      a.p = s ? add(mul(p, 1 - s), center(i + 1), s) : p;
      return a;
    };
  }
  function orbitProgram(gl, vert, frag) {
    const p = gl.createProgram();
    for (const [type, source] of [
      [gl.VERTEX_SHADER, vert],
      [gl.FRAGMENT_SHADER, frag],
    ]) {
      const sh = gl.createShader(type);
      gl.shaderSource(sh, '#version 300 es\nprecision highp float;\n' + source);
      gl.compileShader(sh);
      gl.attachShader(p, sh);
      gl.deleteShader(sh);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
    return p;
  }
  function orbitSurfaces(gl) {
    const { point, cross, norm, add, mul } = orbitMath;
    const program = orbitProgram(
      gl,
      `
layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
layout(location=2) in vec4 tint;
layout(location=3) in vec2 coords;
uniform mat4 camera;
uniform vec3 eye;
out vec3 P,N;
out vec4 color;
out vec2 uv;
void main(){
  P=position-eye;
  N=normal;
  color=tint;
  uv=coords;
  gl_Position=camera*vec4(position,1.);
}`,
      `
in vec3 P,N;
in vec4 color;
in vec2 uv;
uniform vec3 haze;
uniform bool night;
uniform sampler2D asphalt;
out vec4 outColor;
float stripe(float d,float w){
 float k=max(.005,fwidth(d)*.54);
 return 1.-smoothstep(w-k,w+k,abs(d));
}
void main(){
  float range=length(P);
  if(range>256.)discard;
  vec3 n=N;
  if(dot(n,P)>0.)n=-n;
  vec3 v=normalize(-P);
  float facing=clamp(dot(n,v),0.,1.);
  float rim=pow(1.-facing,4.);
  vec3 sun=normalize(vec3(.5,.32,.83));
  float diff=max(dot(n,sun),0.);
  float highlight=pow(max(dot(reflect(-sun,n),v),0.),32.);
  vec3 rgb=color.rgb;
  float lit=color.a;
  if(lit< -2.5){
    // Tragprofil, Laufrichtung und Lichtband unter der Schleife.
    float x=abs(uv.x),t=uv.y;
    float seam=stripe(mod(t,4.)-2.,.11);
    vec3 edge=night?vec3(.95,.19,.56):vec3(1.,.33,.04);
    vec3 led=vec3(.09,.91,1.);
    vec3 metal=night?vec3(.056,.11,.23):vec3(.14,.23,.36);
    rgb=metal*(.85+.28*seam+.41*stripe(x-6.,.23));
    rgb=mix(rgb,led,stripe(x-10.27,.52));
    rgb=mix(rgb,edge,stripe(x-12.35,.61));
    float arrows=stripe(mod(t+x*.56,12.)-6.,1.62)*(1.-smoothstep(4.44,4.64,x));
    rgb=mix(rgb,edge,arrows);
  }else if(lit<-.5){
    // Straßengeometrie und Markierungen teilen sich Tiefe und Texturkoordinaten.
    float x=abs(uv.x);
    float t=uv.y;
    float grain=texture(asphalt,uv*vec2(.297,.24)).r-.5;
    float cloud=texture(asphalt,uv*vec2(.016,.008)).r-.5;
    float tire=texture(asphalt,uv*vec2(.051,.002)).r-.5;
    float lane=abs(mod(uv.x+3.5,7.)-3.5);
    float groove=1.-smoothstep(.12,.89,abs(lane-.84+tire*.28));
    float spec=clamp(.58+cloud*1.6+tire*.9,0.,1.);
    vec3 road=night?vec3(.075,.109,.177):vec3(.27,.316,.377);
    road+=(.12*grain+.064*cloud+.054*tire-.036*groove);
    road+=rim*(night?vec3(.055,.15,.21):vec3(.23,.25,.28))*(.45+spec);
    road+=highlight*vec3(.67,.61,.47)*(.57+cloud);
    if(night){
      float lamp=.46+.54*cos(t*.52);
      road+=vec3(.04,.25,.35)*exp(-abs(x-10.)*.94)*(.2+.8*spec);
      road+=vec3(.45,.125,.26)*pow(spec,4.)*(.2+.8*lamp)*smoothstep(3.,12.,x);
    }
    float edge=smoothstep(10.52,10.57,x);
    road=mix(road,night?vec3(.06,.16,.22):vec3(.13,.32,.38),edge*.7);
    float dash=1.-smoothstep(1.55,1.7,abs(mod(t+6.,12.)-6.));
    float line=max(stripe(x-10.46,.095),dash*stripe(x-3.5,.082));
    if(lit< -1.5)line=max(line,stripe(x-.13,.13));
    road=mix(road,vec3(.93,.974,1.)*(.95+.18*grain),line*(1.-smoothstep(51.,126.,range)));
    if(x>11.6){
      float part=step(1.,mod(t*.48,2.));
      vec3 curb=mix(night?vec3(.08,.78,.93):vec3(.98,.18,.135),vec3(.93,.95,1.),part);
      road=mix(road,curb*(.85+grain*.25),.93-.37*smoothstep(45.,110.,range));
    }
    rgb=road*mix(1.,.76,smoothstep(12.,13.,x));
    if(!night)rgb*=.88+.14*diff;
  }else{
    float light=night?.48+.19*diff:.72+.38*diff;
    rgb=mix(rgb*light+vec3(.1,.13,.18)*rim*.45+highlight*.16,rgb*1.09,lit);
  }
  float mist=(lit< -2.5?.8:1.)*smoothstep(64.,262.,range);
  outColor=vec4(mix(rgb,haze,mist*.97),1.);
}`,
    );
    const loc = (k) => gl.getUniformLocation(program, k);
    const camera = loc('camera'),
      eye = loc('eye'),
      haze = loc('haze'),
      night = loc('night');
    gl.useProgram(program);
    const tex = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0 + 3);
    gl.bindTexture(gl.TEXTURE_2D, tex);
    const grain = new Uint8Array(256 * 256);
    let seed = 1451;
    for (let i = 0; i < grain.length; i++) {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      grain[i] = seed >>> 24;
    }
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 256, 256, 0, gl.RED, gl.UNSIGNED_BYTE, grain);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.uniform1i(loc('asphalt'), 3);
    gl.activeTexture(gl.TEXTURE0);
    const palette = new Map();
    function mesh(dynamic = false) {
      const vao = gl.createVertexArray(),
        data = gl.createBuffer();
      gl.bindVertexArray(vao);
      gl.bindBuffer(gl.ARRAY_BUFFER, data);
      for (const [i, n, offset] of [
        [0, 3, 0],
        [1, 3, 12],
        [2, 4, 24],
        [3, 2, 40],
      ]) {
        gl.enableVertexAttribArray(i);
        gl.vertexAttribPointer(i, n, gl.FLOAT, false, 48, offset);
      }
      gl.bindVertexArray(null);
      let buf = new Float32Array(dynamic ? 32768 : 196608),
        cursor = 0,
        count = 0;
      const flares = [];
      function face(a, b, c, d, color, glow, uv) {
        let rgb = palette.get(color);
        if (!rgb) {
          const i = Number.parseInt(color.slice(1), 16);
          rgb = [(i >> 16) / 255, ((i >> 8) & 255) / 255, (i & 255) / 255];
          palette.set(color, rgb);
        }
        if (cursor + 72 > buf.length) {
          const next = new Float32Array(2 * buf.length);
          next.set(buf);
          buf = next;
        }
        const n = norm(cross(add(b, a, -1), add(c, a, -1)));
        function vertex(v, i) {
          buf[cursor++] = v[0];
          buf[cursor++] = v[1];
          buf[cursor++] = v[2];
          buf[cursor++] = n[0];
          buf[cursor++] = n[1];
          buf[cursor++] = n[2];
          buf[cursor++] = rgb[0];
          buf[cursor++] = rgb[1];
          buf[cursor++] = rgb[2];
          buf[cursor++] = glow;
          buf[cursor++] = uv ? uv[i] : 0;
          buf[cursor++] = uv ? uv[i + 1] : 0;
        }
        vertex(a, 0);
        vertex(b, 2);
        vertex(c, 4);
        if (d) {
          vertex(c, 4);
          vertex(d, 6);
          vertex(a, 0);
        }
      }
      function quad(a, b, c, d, color, glow = 0, uv) {
        face(a, b, c, d, color, glow, uv);
      }
      function tri(a, b, c, color, glow = 0) {
        face(a, b, c, null, color, glow);
      }
      function box(o, x, y, z, w, l, h, color, glow = 0) {
        const p = point(o, x - 0.5 * w, y - 0.5 * l, z - 0.5 * h),
          q = add(p, o.r, w);
        const s = add(q, o.f, l),
          v = add(p, o.f, l);
        const a = add(p, o.u, h),
          b = add(q, o.u, h),
          c = add(s, o.u, h),
          d = add(v, o.u, h);
        quad(p, q, s, v, color, glow);
        quad(a, b, c, d, color, glow);
        quad(p, q, b, a, color, glow);
        quad(q, s, c, b, color, glow);
        quad(s, v, d, c, color, glow);
        quad(v, p, a, d, color, glow);
      }
      function beam(a, b, w, color, glow = 0) {
        const dir = add(b, a, -1),
          f = norm(dir),
          r = norm(cross(f, abs(f[2]) > 0.9 ? [0, 1, 0] : [0, 0, 1]));
        box({ p: mul(add(a, b), 0.5), r, f, u: cross(r, f) }, 0, 0, 0, w, Math.hypot(...dir), w, color, glow);
      }
      return {
        tri,
        quad,
        point,
        box,
        beam,
        flares,
        flare(p, radius, color, amount = 1) {
          flares.push([p, radius, color, amount]);
        },
        upload() {
          gl.bindBuffer(gl.ARRAY_BUFFER, data);
          gl.bufferData(gl.ARRAY_BUFFER, buf.subarray(0, cursor), dynamic ? gl.DYNAMIC_DRAW : gl.STATIC_DRAW);
          count = cursor / 12;
          if (!dynamic) buf = null;
        },
        clear() {
          cursor = 0;
          flares.length = 0;
        },
        draw() {
          gl.bindVertexArray(vao);
          gl.drawArrays(gl.TRIANGLES, 0, count);
        },
        dispose() {
          gl.deleteVertexArray(vao);
          gl.deleteBuffer(data);
        },
      };
    }
    function use(view) {
      gl.enable(gl.DEPTH_TEST);
      gl.depthMask(true);
      gl.disable(gl.CULL_FACE);
      gl.disable(gl.BLEND);
      gl.useProgram(program);
      gl.activeTexture(gl.TEXTURE3);
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.activeTexture(gl.TEXTURE0);
      gl.uniformMatrix4fv(camera, false, view.matrix);
      gl.uniform3fv(eye, view.eye);
      gl.uniform3fv(haze, view.fog);
      gl.uniform1i(night, view.night ? 1 : 0);
    }
    return {
      mesh,
      use,
      dispose() {
        gl.deleteProgram(program);
        gl.deleteTexture(tex);
      },
    };
  }

  function orbitPavement(mesh, at, from, to, night) {
    const { quad, point, box, beam } = mesh;
    const metal = night ? '#252746' : '#364760',
      white = night ? '#5c7eae' : '#c9dbe4',
      signal = night ? '#ff4191' : '#ff5425';
    const cyan = night ? '#45efff' : '#16c3da';
    for (let d = from; d < to; ) {
      const length = sky && partAt(d) >= 182 && partAt(d) < 690 ? 1 : 2;
      const a = at(d),
        b = at(d + length),
        s = spread(d),
        e = spread(d + length),
        fork = s + e > 0;
      function ribbon(x, y, h, h2, c, glow = 0) {
        quad(point(a, x, 0, h), point(a, y, 0, h2), point(b, y, 0, h2), point(b, x, 0, h), c, glow);
      }
      function strip(x, y, h, h2, c, glow = 0, sign = 1) {
        const x1 = (x + s) * sign,
          y1 = (y + s) * sign,
          x2 = (x + e) * sign,
          y2 = (y + e) * sign;
        quad(point(a, x1, 0, h), point(a, y1, 0, h2), point(b, y2, 0, h2), point(b, x2, 0, h), c, glow, [
          x,
          d,
          y,
          d,
          y,
          d + length,
          x,
          d + length,
        ]);
      }
      if (!fork) strip(-13, 13, 0, 0, '#586583', -1);
      const loop = sky && hasLoop(d) && partAt(d) >= 450 && partAt(d) < 630;
      for (const j of [-1, 1]) {
        if (fork) {
          strip(0, 13, 0, 0, '#546779', -2, j);
          strip(0, 0, 0.01, 0.61, metal, 0, j);
          strip(0, 0.22, 0.62, 0.62, side(d) === j ? '#bd77ff' : '#23ffc2', 1, j);
        }
        strip(12.98, 12.98, -0.92, 0.72, metal, 0, j);
        strip(12.94, 12.94, 0.17, 0.52, white, 0, j);
        strip(12.95, 12.95, 0.55, 0.7, loop || d % 12 < 6 ? signal : cyan, 0.9, j);
        strip(12.89, 13.23, 0.73, 0.73, white, 0.17, j);
        if (mod(d, 12) === 0) {
          box(a, j * (13.15 + s), 0, 0.36, 0.33, 0.4, 1.28, metal);
          box(a, j * (13.15 + s), 0, 0.98, 0.44, 0.44, 0.13, cyan, 1);
        }
        if (!loop && mod(d, 42) === 0) {
          box(a, j * (10.9 + s), 0, -6.7, 1.5, 2.3, 12.7, metal);
        }
        strip(0, 13, -0.91, -0.91, metal, loop ? -3 : 0, j);
      }
      if (sky && partAt(d) >= 187 && partAt(d) < 225) {
        const z = launchHeight(d),
          z2 = rampHeight(partAt(d + length) - 187);
        for (const [x, y, tint] of [
          [-13, -12.4, '#fff0a5'],
          [-12.4, 12.4, '#6847c3'],
          [12.4, 13, '#fff0a5'],
        ]) {
          quad(
            point(a, x, 0, z + 0.025),
            point(a, y, 0, z + 0.025),
            point(b, y, 0, z2 + 0.025),
            point(b, x, 0, z2 + 0.025),
            tint,
            0.48,
          );
        }
        if (d % 5 === 0)
          for (const j of [-9, -3, 3, 9]) {
            for (const k of [-1, 1])
              quad(
                point(a, j, 0, z + 0.06),
                point(a, j + 2 * k, -1, z + 0.06 - (z2 - z)),
                point(a, j + 2 * k, -0.44, z + 0.06 - (z2 - z) * 0.44),
                point(a, j, 0.56, z + 0.06 + (z2 - z) * 0.56),
                '#faffff',
                1,
              );
          }
        for (const j of [-13, 13])
          quad(point(a, j, 0, 0), point(a, j, 0, z), point(b, j, 0, z2), point(b, j, 0, 0), metal);
        if (partAt(d) === 224) {
          box(b, 0, 0, rampRise / 2, 26, 0.16, rampRise, '#482797', 0.69);
          for (const h of [0.2, 4.42]) box(b, 0, 0.092, h, 26, 0.08, 0.22, cyan, 1);
          for (let i = -4; i <= 4; i++) {
            const x = i * 2.9;
            for (const h of [1.46, 2.83])
              for (const k of [-1, 1]) {
                const color = i % 2 === 0 ? '#f3fbff' : '#ffa833';
                quad(
                  point(b, x, 0.12, h),
                  point(b, x + 1.18 * k, 0.12, h - 0.93),
                  point(b, x + 1.18 * k, 0.12, h - 0.21),
                  point(b, x, 0.12, h + 0.72),
                  color,
                  1,
                );
              }
          }
        }
      }
      if (gp && !hasLoop(d) && partAt(d) >= 348 && partAt(d) < 720) {
        const light = night ? '#fd5a93' : '#60fcff';
        for (const j of [-1, 1]) {
          ribbon(j * 13.4, j * 10, 0.4, 7.8, '#173858');
          ribbon(j * 10, j * 6.4, 7.8, 9.9, '#215479');
          ribbon(j * 6.4, 0, 9.9, 10.4, '#0a1c35');
          ribbon(j * 5.2, j * 4.86, 9.93, 9.95, cyan, 1);
          ribbon(j * 11.33, j * 11.16, 4.4, 4.68, light, 1);
          if (d % 12 === 0) {
            beam(point(a, j * 13, 0, 0.7), point(a, j * 9.6, 0, 7.7), 0.36, cyan, 0.77);
            beam(point(a, j * 9.6, 0, 7.7), point(a, j * 6.3, 0, 9.61), 0.26, light, 1);
            beam(point(a, j * 6.3, 0, 9.61), point(a, 0, 0, 10.1), 0.27, white, 0.65);
          }
        }
      }
      d += length;
    }
    for (let n = Math.ceil(from / step); n * step < to; n++) {
      const d = n * step,
        o = at(d);
      if (n < 0 || onRamp(n) || reserved(n)) continue;
      if (arch(n)) {
        for (const j of [-1, 1]) {
          box(o, j * 12.85, 0, 3.9, 0.7, 1.4, 7.8, metal);
          box(o, j * 12.45, 0, 3.95, 0.15, 1.32, 6.6, cyan, 1);
        }
        box(o, 0, 0, 7.65, 26.4, 1.28, 1.98, '#0a182e');
        box(o, 0, 0, 8.7, 26.5, 1.35, 0.16, signal, 1);
        for (let i = -12; i < 12; i++) {
          if (abs(i + 0.5) > 5)
            box(o, i + 0.5, 0, 7.65 + (i % 2 ? 0.46 : -0.46), 0.95, 1.32, 0.87, '#fffdf3', 0.95);
          box(o, i + 0.5, i % 2 ? 0.45 : -0.45, 0.045, 0.98, 0.88, 0.023, '#f9ffff', 0.86);
        }
      } else if (n % 3 !== 1 || splitPad(n)) {
        const fork = splitPad(n),
          safe = fork && [6, 8].includes(splitIndex(n));
        const jump = fork ? !safe && splitIndex(n) === 7 : n % 3 === 0;
        const x = fork ? side(d) * (safe ? -1 : 1) * (4.35 + spread(d)) : gate(n);
        const tone = safe ? '#14e7b4' : jump ? '#ac62ff' : '#ff7024';
        box(o, x, 0, 0.057, 4.3, 4.78, 0.105, tone, 0.9);
        for (let k = -1; k <= 1; k++)
          for (const j of [-1, 1]) {
            const y = k * 1.34;
            quad(
              point(o, x, y + 0.16, 0.121),
              point(o, x + 1.72 * j, y - 0.69, 0.121),
              point(o, x + 1.72 * j, y - 0.13, 0.121),
              point(o, x, y + 0.72, 0.121),
              '#fffed4',
              1,
            );
          }
      }
    }
    orbitScenery(mesh, at, from, to - 0.001, night);
  }

  function orbitCourseItems(mesh, at, d, t, follow) {
    const { box, beam, quad, tri, point } = mesh;
    const { rotate } = orbitMath;
    for (let n = max(1, Math.ceil((d - 115) / step)); n * step < d + 155; n++) {
      if (splitPad(n) || arch(n) || reserved(n) || onRamp(n) || n % 3 !== 1) continue;
      const o = at(n * step);
      for (let j = 0; j < slotsAt.length; j++) {
        const slot = slotsAt[j],
          pull = follow.magnet ? ease((42 - abs(d - n * step)) / 34) : 0;
        const x = slot + (follow.x - slot) * pull;
        const color = tones[prize(n, j)];
        const k = rotate(o, t * 2.1 + j, 0, 0.22);
        k.p = point(o, x, 0, 1.38 + 0.21 * sin(t * 3.5 + j));
        const top = point(k, 0, 0, 1.04),
          bottom = point(k, 0, 0, -1.04);
        for (let v = 0; v < 5; v++) {
          const c = (TAU * v) / 5,
            e = c + TAU / 5;
          const a = point(k, 0.74 * cos(c), 0.74 * sin(c)),
            b = point(k, 0.74 * cos(e), 0.74 * sin(e));
          tri(top, a, b, color, v % 2 ? 0.9 : 0.4);
          tri(bottom, a, b, color, 0.02);
          beam(top, a, 0.04, '#fffde3', 1);
          beam(a, b, 0.036, '#fffde3', 1);
        }
        mesh.flare(top, 1.27, color, 0.54);
      }
    }
    if (sky)
      for (let i = max(0, sectorAt(d) - 1); i <= sectorAt(d) + 1; i++) {
        const origin = i * sectorSize(),
          ringAt = origin + 257;
        if (abs(ringAt - d) < 176) {
          const a = at(ringAt),
            x = skyRingAt(ringAt);
          const pt = (q) => point(a, x + 3.36 * cos(q), 0, 8.38 + 3.36 * sin(q));
          for (let j = 0; j < 40; j++) {
            const q = (TAU * j) / 40;
            beam(pt(q), pt(q + TAU / 40), 0.42, j % 4 ? '#ffbc17' : '#fff5a4', 1);
            if (j % 5 === 0) mesh.flare(pt(q), 1.18, '#ffb716', 0.75);
          }
        }
        if (gp)
          for (const mark of obstacles(origin)) {
            const meter = origin + mark;
            if (abs(meter - d) > 129) continue;
            const o = at(meter),
              z = 1.1 + 0.11 * sin(7 * t),
              lane = crabLane(origin, mark, S.t);
            const x = lane + Math.sign(lane) * spread(meter);
            box(o, x, 0, z, 2.57, 1.04, 1.15, '#ef3f34');
            box(o, x, 0, z + 0.22, 2.37, 1.13, 0.32, '#250f26');
            for (const j of [-1, 1]) {
              box(o, x + j * 0.69, 0, z + 0.27, 0.36, 1.2, 0.25, '#ffee75', 1);
              box(o, x + j * 1.48, 0, z + 0.41, 0.56, 0.97, 0.65, '#df2525');
              for (const k of [-1, 1]) {
                beam(
                  point(o, x + j * 0.82, k * 0.34, z - 0.24),
                  point(o, x + j * 1.63, k * 0.91, 0.18 + 0.13 * sin(t * 11 + j + k)),
                  0.22,
                  '#8c2229',
                );
              }
            }
          }
      }
  }

  // Derselbe Ölfilm für alle Kameras. Die Randwellen sind fest im
  // Straßenbelag verankert, damit die dünnen Farbsäume nicht flimmern.
  const oilRim = Array.from({ length: 48 }, (_, i) => {
    const a = (i * TAU) / 48;
    const r = 0.958 + 0.046 * sin(3 * a) + 0.043 * cos(5 * a) - 0.023 * sin(9 * a);
    return [1.65 * r * cos(a), 4 * r * sin(a)];
  });
  const oilDrops = [
    [-1.72, 1.9, 0.18],
    [1.54, -2.1, 0.21],
    [1.86, -2.62, 0.076],
    [-0.86, -3.82, 0.14],
    [0.57, 4.2, 0.16],
    [-1.84, -0.78, 0.09],
    [1.43, 2.34, 0.1],
  ];
  function oilFilm(ctx, project, spacing = 1) {
    const a = project(-1.64, -0.38),
      b = project(1.64, 0.41);
    function spectrum(...tones) {
      const color = ctx.createLinearGradient(a.x, a.y, b.x, b.y);
      tones.forEach((t, i) => color.addColorStop(i / (tones.length - 1), t));
      return color;
    }
    function pool(tint, rx, ry, x = 0, y = 0, stride = spacing) {
      ctx.beginPath();
      for (let i = 0; i < oilRim.length; i += stride) {
        const v = oilRim[i],
          p = project(x + v[0] * rx, y + v[1] * ry);
        ctx.lineTo(p.x, p.y);
      }
      ctx.closePath();
      ctx.fillStyle = tint;
      ctx.fill();
    }
    const pearl = spectrum('#77cfff', '#c6fff5', '#38a9c3', '#8453c4', '#ff9b96', '#ffdb77');
    pool('#030819ba', 1.045, 1.043);
    pool(pearl, 1, 1);
    pool('#040817', 0.953, 0.93);
    if (spacing > 2) return;
    const film = spectrum('#071130', '#215b95', '#4552a5', '#ca5f94', '#98736c', '#208496', '#252042');
    pool(film, 0.83, 0.82, -0.03, 0.1);
    pool(spectrum('#050b1c', '#0e132a', '#01040b', '#141d37', '#020516'), 0.76, 0.74, 0.035, -0.02);
    pool('#3d72b880', 0.5, 0.49, -0.18, 0.56);
    pool(spectrum('#060c18', '#162341', '#020617', '#030511'), 0.47, 0.435, -0.09, 0.52);
    pool('#c3f8ffae', 0.27, 0.021, -0.38, 2.24, 4);
    pool('#81bdf89f', 0.23, 0.009, -0.24, 2.08, 4);
    for (const [x, y, r] of oilDrops) {
      pool('#05071c', r * 0.6, r * 0.33, x, y, 4);
      pool('#b8ffff', r * 0.34, r * 0.09, x - 0.15 * r, y - 0.57 * r, 6);
    }
    pool('#e5fdff', 0.19, 0.026, -0.29, 3.48, 4);
    pool('#a4f5ff', 0.086, 0.021, 0.54, -2.94, 4);
  }
  function oilAlpha(o, dz) {
    if (S.t < o.born || S.t >= o.until || dz < -9 || dz >= 106) return 0;
    return ease((106 - dz) / 36) * ease((dz + 9) / 3.5) * (0.47 + 0.53 * ease((o.until - S.t) * 2.8));
  }
  // Die flachen Ansichten teilen die Projektion von Fahrbahn und Reifen.
  function oilRoad(follow, project, end) {
    for (const o of S.oil ?? []) {
      const dz = gap(follow, o),
        alpha = oilAlpha(o, dz);
      if (!alpha || dz > end) continue;
      // Nur elf Querprofile projizieren, dazwischen den Umriss interpolieren.
      const side = o.path || Math.sign(o.x);
      const rows = [];
      for (let i = -5; i <= 5; i++) {
        const z = max(-5.9, dz + i);
        const fork = spread(follow.d + z);
        const l = max(fork && side > 0 ? 0.01 : -12.11, o.x - 2.25);
        const r = min(fork && side < 0 ? -0.01 : 12.11, o.x + 2.25);
        const a = project(z, l),
          b = project(z, r);
        rows.push({
          x: a.x,
          y: a.y,
          l: l - o.x,
          r: r - o.x,
          dx: (b.x - a.x) / (r - l),
          dy: (b.y - a.y) / (r - l),
        });
      }
      const mirror = floor(o.d) % 2 ? 1 : -1;
      const savedAlpha = g.globalAlpha;
      g.globalAlpha *= alpha;
      oilFilm(
        g,
        (x, z) => {
          const j = floor(z),
            k = z - j;
          const a = rows[j + 5],
            b = rows[j + 6];
          const u = clip(x * mirror, a.l, a.r) - a.l,
            v = clip(x * mirror, b.l, b.r) - b.l;
          return {
            x: (a.x + u * a.dx) * (1 - k) + (b.x + v * b.dx) * k,
            y: (a.y + u * a.dy) * (1 - k) + (b.y + v * b.dy) * k,
          };
        },
        dz > 47 ? 3 : 2,
      );
      g.globalAlpha = savedAlpha;
    }
  }

  // Ein einziger Durchgang für Kontaktschatten, Lichtkränze und Bogen-Schilder.
  function orbitLights(gl) {
    const { point, add, mul } = orbitMath;
    const program = orbitProgram(
      gl,
      `
layout(location=0)in vec3 pos;
layout(location=1)in vec2 st;
layout(location=2)in vec4 color;
uniform mat4 camera;
out vec4 ink;
out vec2 uv;
void main(){ink=color;uv=st;gl_Position=camera*vec4(pos,1.);}`,
      `
in vec4 ink;
in vec2 uv;
out vec4 rgba;
uniform sampler2D logo, oil;
void main(){
 float r=dot(uv,uv);
 if(ink.a>2.5)rgba=texture(oil,uv,-.65)*ink.r;
 else if(ink.a>1.5)rgba=texture(logo,uv*.5+.5);
 else if(ink.a>0. && ink.r>0.){
   // Weiche, halbtransparente Staubwolke mit vormultiplizierter Farbe.
   float w=1.-smoothstep(.01,1.,r);
   float alpha=ink.a*w*w;
   rgba=vec4(ink.rgb*alpha,alpha);
 }
 else if(ink.a>=0.)rgba=vec4(0.,0.,0.,ink.a*(1.-smoothstep(.29,1.,r)));
 else rgba=vec4(ink.rgb*(-ink.a)*max(0.,.97-r)*(.15+.85*exp(-8.*r)),0.);
}`,
    );
    const matrix = gl.getUniformLocation(program, 'camera');
    const vao = gl.createVertexArray(),
      vbo = gl.createBuffer();
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
    for (const [i, n, o] of [
      [0, 3, 0],
      [1, 2, 12],
      [2, 4, 20],
    ]) {
      gl.vertexAttribPointer(i, n, gl.FLOAT, false, 36, o);
      gl.enableVertexAttribArray(i);
    }
    gl.bindVertexArray(null);
    const sign = document.createElement('canvas');
    sign.width = 1024;
    sign.height = 192;
    const pen = sign.getContext('2d');
    pen.fillStyle = '#09182c';
    pen.fillRect(0, 0, 1024, 192);
    pen.textAlign = 'center';
    pen.font = 'italic 1000 128px system-ui';
    pen.fillStyle = '#f7fdff';
    pen.fillText('COAST', 258, 141);
    pen.fillStyle = '#ffcf37';
    pen.fillText('RUSH', 704, 141);
    pen.fillStyle = '#58fff7';
    pen.fillText('4', 956, 141);
    const tex = gl.createTexture();
    gl.activeTexture(gl.TEXTURE4);
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, sign);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.useProgram(program);
    gl.uniform1i(gl.getUniformLocation(program, 'logo'), 4);
    // Einmalig vorbereiten. Mipmaps halten auch flache Blickwinkel ruhig.
    const oil = gl.createTexture();
    const tile = document.createElement('canvas');
    tile.width = 256;
    tile.height = 512;
    oilFilm(tile.getContext('2d'), (x, z) => ({ x: 128 + x * 56, y: 256 + z * 51.2 }));
    gl.activeTexture(gl.TEXTURE7);
    gl.bindTexture(gl.TEXTURE_2D, oil);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, tile);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.uniform1i(gl.getUniformLocation(program, 'oil'), 7);
    gl.activeTexture(gl.TEXTURE0);
    const buf = new Float32Array(54 * (176 + 10 * 6));
    let count = 0;
    function card(o, x, y, color, alpha) {
      if (count + 54 > buf.length) return;
      const n = Number.parseInt(color.slice(1), 16);
      function vertex(s, t) {
        for (let i = 0; i < 3; i++) buf[count++] = o[i] + x[i] * s - y[i] * t;
        buf[count++] = s;
        buf[count++] = t;
        buf[count++] = (n >> 16) / 255;
        buf[count++] = ((n >> 8) & 255) / 255;
        buf[count++] = (n & 255) / 255;
        buf[count++] = alpha;
      }
      vertex(-1, -1);
      vertex(1, -1);
      vertex(1, 1);
      vertex(1, 1);
      vertex(-1, 1);
      vertex(-1, -1);
    }
    // Sechs kurze Streifen pro Lache folgen Kurven und Höhenprofil.
    // Ohne zusätzlichen Zeichenaufruf vor Lichtkegeln und Schatten einfügen.
    function slick(view, at, o) {
      const dz = gap(view, o),
        alpha = oilAlpha(o, dz);
      if (!alpha || count + 6 * 54 > buf.length) return;
      const d = view.d + dz,
        side = o.path || Math.sign(o.x);
      const n = Math.round(d / step),
        mirror = floor(o.d) % 2 ? 1 : -1;
      const pad = !arch(n) && (n % 3 !== 1 || splitPad(n)) && abs(o.x - gate(n)) < 4;
      function vertex(p, u, v) {
        buf[count++] = p[0];
        buf[count++] = p[1];
        buf[count++] = p[2];
        buf[count++] = 0.5 + (u - 0.5) * mirror;
        buf[count++] = v;
        buf[count++] = alpha;
        buf[count++] = 0;
        buf[count++] = 0;
        buf[count++] = 3;
      }
      let a, b, ua, ub;
      for (let i = 0; i <= 6; i++) {
        const m = d - 5 + (i * 10) / 6,
          frame = at(m),
          fork = spread(m);
        const x = max(fork && side > 0 ? 0 : -12.94, o.x - 128 / 56),
          y = min(fork && side < 0 ? 0 : 12.94, o.x + 128 / 56);
        // Zielflaggen und Pads stehen etwas über dem Asphalt.
        const distance = abs(m - n * step);
        const up =
          0.036 + (pad ? 0.12 * ease((4.75 - distance) / 1.34) : arch(n) ? 0.046 * ease(3 - distance) : 0);
        const l = point(frame, x + fork * side, 0, up),
          r = point(frame, y + fork * side, 0, up);
        const u = 0.5 + ((x - o.x) * 56) / 256,
          v = 0.5 + ((y - o.x) * 56) / 256;
        if (i) {
          vertex(a, ua, (i - 1) / 6);
          vertex(b, ub, (i - 1) / 6);
          vertex(l, u, i / 6);
          vertex(l, u, i / 6);
          vertex(b, ub, (i - 1) / 6);
          vertex(r, v, i / 6);
        }
        a = l;
        b = r;
        ua = u;
        ub = v;
      }
    }
    function draw(view, at, vehicles, flares) {
      count = 0;
      for (const o of S.oil ?? []) slick(view, at, o);
      const period = step * (gp || long ? 20 : 12);
      for (let m = max(0, Math.ceil((view.d - 120) / period)) * period; m < view.d + 120; m += period) {
        const o = at(m);
        for (const sign of [-1, 1])
          card(point(o, 0, sign * 0.675, 7.65), mul(o.r, -sign * 4.92), mul(o.u, 0.91), '#ffffff', 2);
      }
      for (const { base, c, lift, visibility } of vehicles) {
        if (c.ghost || c.ringOut || visibility < 0.025) continue;
        const o = orbitMath.rotate(base, c.yaw || 0);
        card(
          point(o, 0, 0, 0.054),
          mul(o.r, 1.53),
          mul(o.f, carGT ? 2.92 : 1.82),
          '#000000',
          (0.84 * visibility) / (1 + lift * 0.57),
        );
        if (view.night && effects && lift < 0.03 && visibility > 0.6) {
          card(point(o, 0, -2.64, 0.07), mul(o.r, 1.95), mul(o.f, 2.4), '#ff1749', -0.39);
          for (const j of [-1, 1])
            card(point(o, j * 1.19, 5.41, 0.07), mul(o.r, 2.72), mul(o.f, 5.88), '#8fddff', -0.48);
        }
      }
      for (const [p, r, color, amount] of flares) {
        if (amount > 0)
          card(add(p, view.forward, -0.11), mul(view.right, r), mul(view.up, r), color, -amount);
        else if (amount < 0) {
          // Beim Durchfahren der Wolke die Sicht kurz vor der Kamera freigeben.
          const distance = orbitMath.dot(view.forward, add(p, view.eye, -1));
          const alpha = -amount * ease((distance - 0.88) / 2.75);
          if (alpha > 0.005) card(p, mul(view.right, r), mul(view.up, r * 0.69), color, alpha);
        }
      }
      gl.enable(gl.DEPTH_TEST);
      gl.disable(gl.CULL_FACE);
      gl.depthMask(false);
      gl.enable(gl.BLEND);
      gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.useProgram(program);
      gl.bindVertexArray(vao);
      gl.activeTexture(gl.TEXTURE7);
      gl.bindTexture(gl.TEXTURE_2D, oil);
      gl.activeTexture(gl.TEXTURE4);
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.activeTexture(gl.TEXTURE0);
      gl.uniformMatrix4fv(matrix, false, view.matrix);
      gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
      gl.bufferData(gl.ARRAY_BUFFER, buf.subarray(0, count), gl.DYNAMIC_DRAW);
      gl.drawArrays(gl.TRIANGLES, 0, count / 9);
      gl.depthMask(true);
      gl.disable(gl.BLEND);
      gl.bindVertexArray(null);
    }
    return {
      draw,
      dispose() {
        gl.deleteProgram(program);
        gl.deleteBuffer(vbo);
        gl.deleteVertexArray(vao);
        gl.deleteTexture(oil);
        gl.deleteTexture(tex);
      },
    };
  }

  // Gedämpfte Bewegung des Aufbaus. Nur der sichtbare Aufbau federt,
  // der Kontaktpunkt der Reifen folgt unverändert der Rennphysik.
  function orbitMotion() {
    // Der Aufbau hat drei gedämpfte Freiheitsgrade. Exakte Lösung für
    // konstante Last zwischen zwei Bildern, unabhängig von der Bildrate.
    function damper(body, key, rest, omega, ratio, dt) {
      const rate = 'v' + key;
      const x = body[key] - rest,
        v = body[rate];
      const decay = ratio * omega,
        oscillation = Math.sqrt(omega * omega - decay * decay);
      const gain = exp(-decay * dt),
        a = gain * cos(oscillation * dt),
        b = (gain * sin(oscillation * dt)) / oscillation;
      body[key] = rest + a * x + b * (v + decay * x);
      body[rate] = a * v - b * (decay * v + omega * omega * x);
    }
    function sportBody(s, c, d, dt) {
      // Nur die sichtbare Karosserie bewegt sich. Achsen, Kamerafeder
      // und die verbindlichen Fahrdaten bleiben davon unabhängig.
      if (!effects || !S.sport || c.ringOut || c.w) {
        s.body = null;
        return null;
      }
      if (!s.body) s.body = { pitch: 0, vpitch: 0, roll: 0, vroll: 0, h: 0, vh: 0 };
      const body = s.body;
      if (dt > 0) {
        // Längs- und Querbeschleunigung aus dem mitdrehenden Bahnrahmen
        // auf die Fahrzeugachsen projizieren. Rechtskurve belastet links.
        const v = 0.5 * (c.v + s.v),
          u = 0.5 * (c.u + s.u);
        const omega = 0.64 * curve(d) * v;
        const forward = (c.v - s.v) / dt - omega * u;
        const across = (c.u - s.u) / dt + omega * v;
        const gain = c.j || s.off ? 0 : 1 - driftHeight(c);
        const longitudinal = gain * clip(forward * cos(c.yaw) + across * sin(c.yaw), -17, 14);
        const lateral = gain * clip(across * cos(c.yaw) - forward * sin(c.yaw), -20, 20);
        const rough = ease((abs(c.x) - shoulderEdge + 0.5) / 1.5);
        const bump = gain * ease(v / 8) * (0.002 * sin(d * 0.81) + rough * 0.009 * sin(d * 1.36));
        if (s.j && !c.j) {
          body.vh -= airtime(c) > 1 ? 1.67 : 1.13;
          body.vpitch -= 0.15;
        }
        if (c.impact && s.seq !== c.hitSeq) {
          body.vpitch -= c.hitEnd * c.hitPower * 0.68;
          body.vroll += c.hitSide * c.hitPower * 0.91;
          body.vh -= c.hitPower * 0.32;
        }
        damper(body, 'pitch', 0.00185 * longitudinal, 12.1, 0.64, dt);
        damper(body, 'roll', -0.00225 * lateral, 10.5, 0.68, dt);
        damper(body, 'h', c.j ? 0.011 : bump, 15.4, 0.54, dt);
      }
      // Aus den halben Modellmaßen die maximale Absenkung einer Ecke
      // bestimmen. Die Anschläge begrenzen gleichzeitiges Nicken, Wanken
      // und Einfedern, bevor die Frontschürze den lokalen Boden berührt.
      const pitch = clip(body.pitch, -0.032, 0.029),
        roll = clip(body.roll, -0.047, 0.047);
      const h = clip(body.h, -0.055, 0.023);
      const drop = (carGT ? 2.23 : 1.27) * abs(pitch) + (carGT ? 1.2 : 0.82) * abs(roll) - h;
      const scale = min(1, (carGT ? 0.069 : 0.041) / max(0.001, drop));
      return [pitch * scale, roll * scale, h * scale];
    }
    const states = new Map();
    const { rotate, point, add } = orbitMath;
    function spring(s, key, target, w, dt) {
      const v = 'v' + key,
        x = s[key] - target;
      const k = (s[v] + w * x) * dt,
        decay = exp(-w * dt);
      s[key] = target + (x + k) * decay;
      s[v] = (s[v] - w * k) * decay;
    }
    return (at, c, d, t, own) => {
      const old = states.get(c.i);
      if (!old || old.id !== S.id || t < old.t || t - old.t > 0.45)
        states.set(c.i, {
          t,
          id: S.id,
          v: c.v,
          u: c.u,
          j: c.j,
          seq: c.hitSeq,
          pitch: 0,
          vpitch: 0,
          roll: 0,
          vroll: 0,
          h: 0,
          vh: 0,
          rack: 0,
          vrack: 0,
        });
      const s = states.get(c.i);
      const dt = clip(t - s.t, 0, 0.12);
      const bodyMotion = own && c.i === me ? sportBody(s, c, d, dt) : null;
      if (dt > 0) {
        const ax = clip((c.v - s.v) / dt, -22, 16);
        const ay = clip((c.u - s.u) / dt + curve(d) * c.v * c.v * 0.46, -24, 24);
        if (s.j && !c.j) s.vh -= 0.94;
        if (c.impact && s.seq !== c.hitSeq) {
          s.vpitch -= c.hitEnd * c.hitPower * 0.88;
          s.vroll += c.hitSide * c.hitPower * 1.35;
          s.vh -= 0.36 * c.hitPower;
        }
        const bump = c.j ? 0 : sin(d * 2.4) * 0.002 + sin(d * 0.81) * 0.004;
        spring(s, 'pitch', c.j ? 0 : clip(ax * 0.00185, -0.024, 0.022), 13, dt);
        spring(s, 'roll', c.j ? 0 : clip(-ay * 0.00155, -0.033, 0.033), 11, dt);
        spring(s, 'h', bump, 17, dt);
        // Gleicher Sollwinkel wie bei der Lenkhilfe der Vorderachse.
        const speed = max(6, c.v);
        const steering = S.sport ? sportSteer(c) : c.axis * min(0.4, 14 / speed) - c.slide * 0.26;
        const turning = c.j ? 0 : Math.atan((frontArm + rearArm) * curve(d) * 0.64);
        spring(s, 'rack', clip(steering + turning, -0.54, 0.54), 26, dt);
        Object.assign(s, { t, v: c.v, u: c.u, j: c.j, seq: c.hitSeq });
      }
      const road = at(d);
      const x = c.x + spread(d) * Math.sign(c.x);
      const ramp = sky && !c.j ? launchHeight(d) : 0;
      const lift = c.j ? flyingHeight(c) : driftHeight(c) * 0.11;
      const grade = ramp ? Math.atan(rampGradient(partAt(d) - 187)) : 0;
      // Beim Abheben der Rampentangente folgen. Vor dem Bodenkontakt
      // richten sich die Achsen wieder parallel zur Fahrbahn aus.
      const flight = c.j
        ? S.sport
          ? Math.atan2(
              gravity * (c.j - airtime(c) * 0.5) - (airtime(c) > 0.9 ? rampRise / airtime(c) : 0),
              max(12, c.v),
            ) * ease(lift / 1.45)
          : (jumpFraction(c) * 2 - 1) *
            (airtime(c) > 1 ? Math.atan((3 * rampRise) / rampSpan) : 0.22) *
            ease(lift / 1.42)
        : grade;
      const base = rotate(road, 0, grade);
      base.p = point(road, x, 0, ramp);
      // Die sichtbare Karosserie folgt derselben Drehung wie die Kollisionsform.
      const heading = c.yaw || 0;
      const trick = effects && c.roll && c.j > 0 ? c.dir * TAU * ease(1 - c.j / c.roll) : 0;
      // Beim perfekt getroffenen Schanzentrick dreht der Wagen um
      // die Hochachse. Die Kamera bleibt entlang der Flugbahn stabil.
      const flatSpin = c.pro && airtime(c) > 1;
      const frame = flatSpin
        ? rotate(road, heading + trick, flight, 0.16 * sin(trick))
        : rotate(road, heading, flight, trick);
      const center = point(road, x, 0, lift + ramp + 0.54);
      frame.p = add(center, frame.u, -0.54);
      // Lokales Flugbild über der Außenplanke. Der Bezugspunkt der
      // Kamera bleibt auf der Fahrbahn, auch im gedrehten Looping.
      let exitTime = 0,
        railSide = 0;
      if (c.ringOut > 0) {
        exitTime = clip(1.5 - c.ringOut, 0, 1.5);
        railSide = c.ramSide || Math.sign(c.x) || 1;
        const age = min(1.18, exitTime);
        const force = clip(((c.ramSpeed || 10) - 10) / 6, -1, 1);
        const spin = effects ? age * (1 - 0.14 * age) * (1 + force * 0.12) : age * 0.14;
        // Die Leitplanke lenkt einen Teil der Geschwindigkeit nach oben.
        // Nach dem Abheben folgt der Schwerpunkt einer Wurfparabel.
        const launch = clip(3.82 + 0.235 * c.ramSpeed, 4.76, 6.3);
        const up = age * (launch - 0.5 * 9.81 * age);
        const out = age * (10.1 + 0.85 * force - 2.5 * age);
        const tumble = rotate(
          road,
          heading + railSide * spin * 3.75,
          sin(age * PI * 2) * (effects ? 0.43 : 0.12),
          railSide * spin * 5.69,
        );
        const axis = point(base, railSide * out, 0, up + 0.62);
        tumble.p = add(axis, tumble.u, -0.62);
        Object.assign(frame, tumble);
        if (own) {
          // In der letzten Drittelsekunde zurück über die freie Spur.
          s.cameraX = x - railSide * (1.18 * ease(age / 0.29) + 3.26 * ease((exitTime - 1.02) / 0.48));
          s.off = true;
        }
      } else if (own && s.cameraX !== undefined) {
        if (s.off) {
          s.slideBack = s.cameraX - x;
          s.off = false;
        }
        s.slideBack *= exp(-dt * 9);
        if (abs(s.slideBack) < 0.005) delete s.cameraX;
        else s.cameraX = x + s.slideBack;
      }
      return {
        c,
        road,
        exitTime,
        railSide,
        cameraX: s.cameraX,
        frame,
        base,
        lift,
        own,
        steer: s.rack,
        bodyMotion,
        suspension: effects
          ? [clip(s.pitch, -0.029, 0.029), clip(s.roll, -0.046, 0.046), clip(s.h, -0.024, 0.028)]
          : [0, 0, 0],
      };
    };
  }
  function orbitProject(eye, aim, upGuide, tanH, tanV) {
    const { add, dot, norm, cross } = orbitMath;
    const forward = norm(add(aim, eye, -1)),
      right = norm(cross(forward, upGuide)),
      up = cross(right, forward);
    const near = 0.12,
      far = 540,
      k = (far + near) / (far - near);
    const matrix = new Float32Array(16);
    for (let i = 0; i < 3; i++) {
      matrix[i * 4] = right[i] / tanH;
      matrix[i * 4 + 1] = up[i] / tanV;
      matrix[i * 4 + 2] = forward[i] * k;
      matrix[i * 4 + 3] = forward[i];
    }
    matrix[12] = -dot(eye, right) / tanH;
    matrix[13] = -dot(eye, up) / tanV;
    matrix[15] = -dot(eye, forward);
    matrix[14] = matrix[15] * k - (2 * far * near) / (far - near);
    return { matrix, right, up, forward, eye, tanH, tanV };
  }
  // Die Fahrbahn gibt Blickrichtung und Horizont vor. Beim Einlenken
  // folgt der Blick sanft der Kurve, auch wenn das Heck ausbricht.
  function orbitCamera(ride, a) {
    const { c, road, lift } = ride;
    const { point, rotate, add } = orbitMath;
    const dynamic = effects ? 1 : 0;
    const own = c.i === me;
    const yaw = own ? motion.yaw : c.yaw;
    const turn = dynamic * clip(yaw * 0.22 + (own ? motion.tilt * 0.072 : 0), -0.19, 0.19);
    const line = rotate(road, turn);
    const boosted = dynamic * zoom;
    const th = 0.53 + dynamic * ease((c.v - 12) / 45) * 0.032 + boosted * 0.036;
    const ratio = W / 720;
    const tanV = Math.max(th, 0.62 / ratio),
      tanH = tanV * ratio;
    const side = abs(sin(turn));
    const tunnel = gp && reefFade(c.d) > 0.06;
    const accel = own ? dynamic * motion.pitch : 0;
    const dist = 7.36 + 0.7 * ease((ratio - 1) / 0.65) + side * 1.35 + boosted * 0.29;
    const tilt = 0.327 + 0.012 * accel;
    const bump = effects ? clip(ride.suspension[2] * 2, -0.04, 0.04) : 0;
    const shock = dynamic * c.hitPower * (c.impact / 0.35) ** 2;
    const x = c.x + spread(c.d) * Math.sign(c.x);
    const crosswind = dynamic * clip(c.u * 0.029, -0.5, 0.5);
    const height = lift + (sky && !c.j ? launchHeight(c.d) : 0);
    const flight = ride.exitTime;
    const pan = ride.railSide * ease(flight / 0.55) * (1 - ease((flight - 0.82) / 0.5));
    const pivot = point(road, ride.cameraX ?? x, 0, height + 0.72);
    line.p = pivot;
    let rise = dist * sin(tilt) + bump;
    rise += abs(pan) * 1.24;
    if (tunnel) rise = min(rise, 5.7);
    if (sky && loopAt(c.d) > -15 && loopAt(c.d) < 195) rise = max(rise, 1.5 + (dist * dist) / 54);
    if (sky && partAt(c.d) > 225 && partAt(c.d) < 240 && !c.j) rise = max(rise, 4.8);
    // An der Leitplanke bleibt die Kamera innerhalb der Tunnelwand.
    const eye = point(
      line,
      -crosswind + shock * 0.084 * sin(c.impact * 79),
      -dist * cos(tilt),
      rise + shock * 0.13 * sin(c.impact * 91),
    );
    if (tunnel || ride.railSide) {
      const lateral = orbitMath.dot(add(eye, road.p, -1), road.r);
      const edge = tunnel ? 12.4 - 0.44 * rise : 11.42 + spread(c.d);
      const fix = clip(lateral, -edge, edge) - lateral;
      if (fix) {
        for (let i = 0; i < 3; i++) eye[i] += road.r[i] * fix;
        if (tunnel) eye[2] += min(1, abs(fix) * 0.52);
      }
    }
    const lead = 0.92 * min(1, c.v / 27);
    const gaze = abs(pan) * (0.36 - ease((flight - 0.55) / 0.4) * 0.9);
    const targetHeight = 1.16 - 0.34 * ease((ratio - 1) / 0.53);
    const aim = point(
      line,
      pan * 3.77,
      lead,
      (targetHeight - side * 0.91) * cos(tilt) - min(1, lift * 0.13) + gaze,
    );
    const up = rotate(line, 0, 0, dynamic * clip(ride.suspension[1] * 0.62, -0.028, 0.028)).u;
    return {
      ...orbitProject(eye, aim, up, tanH, tanV),
      d: c.d,
      a,
      night: street,
      offset: [0, 0],
      sea: -9.5,
      fog: street ? [0.08, 0.135, 0.235] : [0.71, 0.886, 1],
    };
  }

  function orbitBodyView(view, o) {
    return {
      ...view,
      origin: o.frame.p,
      basis: new Float32Array([...o.frame.r, ...o.frame.f, ...o.frame.u]),
      suspension: o.bodyMotion || o.suspension,
      fade: (o.visibility ?? 1) * (o.c.ghost ? 0.33 : o.c.phase ? 0.57 : 1),
    };
  }
  function orbitDriverDraw(scene, o, view, t) {
    const { c, steer } = o;
    const params = orbitBodyView(view, o);
    const paint = c.ghost ? '#93faff' : colors[c.i];
    if (carGT) {
      return scene.renderer.draw(0, 0, 0, steer, c.d, paint, !!(c.k & 4), t, c, false, params);
    }
    const { gl } = scene.renderer;
    if (params.fade < 1) {
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    } else gl.disable(gl.BLEND);
    scene.kart.draw(params, { ...c, rack: steer / 0.41, axis: steer / 0.41 }, paint, t);
    gl.disable(gl.BLEND);
  }

  // Die Kulissen hängen von festen Meterpositionen ab. So bleiben die
  // Objekte beim Drehen der Kamera und beim Wechsel eines Abschnitts gleich.
  function orbitScenery(mesh, at, from, to, night) {
    const sea = -9.5,
      steel = night ? '#162441' : '#354c6a',
      chrome = night ? '#44638b' : '#bddeef';
    const aqua = night ? '#37e8ff' : '#0dcac8',
      sun = night ? '#fc53ba' : '#ff921d';
    const white = night ? '#b7deff' : '#fffaf1',
      dark = '#101b35',
      neon = night ? 1 : 0.58;
    const shirts = night
      ? ['#ff56c8', '#75ddff', '#5470dc', '#ffab4f', '#956eff', '#265697']
      : ['#47c2e7', '#ff5b48', '#fff4bc', '#ffc327', '#304297', '#18728b'];
    // Horizontale Rahmen halten Masten und Türme auch am Hang senkrecht.
    function frame(q, x, base, a = 0) {
      const p = mesh.point(q, x, 0, 0),
        len = Math.hypot(q.r[0], q.r[1]) || 1;
      const c = (q.r[0] * cos(a) - q.r[1] * sin(a)) / len,
        s = (q.r[0] * sin(a) + q.r[1] * cos(a)) / len;
      return { p: [p[0], p[1], base], r: [c, s, 0], f: [-s, c, 0], u: [0, 0, 1] };
    }
    const closed = (d) =>
      sky && (hasLoop(d) ? partAt(d) > 399 && partAt(d) < 682 : partAt(d) > 329 && partAt(d) < 752);
    // Auf Haarnadeln und an der Ausfahrt des Loopings kann dieselbe
    // Straße dicht hinter den Aufbauten vorbeiführen.
    const samples = new Map();
    function sample(d) {
      if (!samples.has(d)) samples.set(d, at(d));
      return samples.get(d);
    }
    function room(p, d, radius) {
      for (let offset = -128; offset <= 128; offset += 8) {
        const q = sample(d + offset).p;
        if (q[2] > p[2] + 49) continue;
        const gap = radius + 13.9 + spread(d + offset);
        if ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 < gap * gap) return false;
      }
      return true;
    }
    function chevrons(o, sign) {
      const c = night ? '#55ffff' : '#ffc227';
      for (const j of [-1, 1]) mesh.box(o, j * 1.55, 0, -9.6, 0.17, 0.18, 23.6, steel);
      mesh.box(o, 0, 0, 2.69, 4.44, 0.28, 2.52, dark);
      mesh.box(o, 0, -0.148, 3.89, 4.44, 0.075, 0.095, c, neon);
      mesh.box(o, 0, -0.148, 1.49, 4.44, 0.075, 0.095, c, neon);
      // Im Rückblick kennzeichnet das Streckenlogo die Rückwand.
      const back = (x, z) => mesh.point(o, x, 0.2, 2.69 + z);
      mesh.quad(back(-2.18, -1.22), back(2.18, -1.22), back(2.18, 1.22), back(-2.18, 1.22), steel, 0.33);
      for (const k of [-1, 0, 1]) {
        const m = (x, z) => mesh.point(o, 0.96 * k + x, 0.255, 2.69 + z);
        mesh.quad(m(-0.77, -0.76), m(-0.12, -0.76), m(0.77, 0.76), m(0.12, 0.76), k ? aqua : white, 0.83);
      }
      for (const x of [-0.98, 0.98]) {
        const p = (z, f) => mesh.point(o, x + sign * (0.86 - abs(z) * 0.88 - 0.9 * f), -0.22, 2.69 + z);
        for (const j of [-1, 1]) mesh.quad(p(0, 0), p(j, 0), p(j, 1), p(0, 1), c, neon);
      }
    }
    function pennant(o, sign, color, h = 6.7) {
      mesh.box(o, 0, 0, h / 2 - 11, 0.085, 0.085, h + 22, steel);
      const p = (x, z) => mesh.point(o, sign * x, 0.48 * x, h + z);
      // Direkt zusammenhängende Stoffbahnen bleiben beidseitig lesbar.
      const stripes = [
        [0, -0.19],
        [-1.84, -1.14],
        [-2.28, -1.58],
        [-2.88, -2.18],
        [-3.32, -2.62],
        [-4.66, -3.93],
      ];
      for (let i = 0; i < 5; i++) {
        const [a, b] = stripes[i],
          [c, d] = stripes[i + 1];
        mesh.quad(p(0.04, a), p(1.15, b), p(1.15, d), p(0.04, c), i % 2 ? white : color, i % 2 ? 0.68 : 0.32);
      }
    }
    function terrace(o, sign, n) {
      const p = (x, y, z) => mesh.point(o, x * sign, y, z),
        box = (x, y, z, w, l, h, c, g) => mesh.box(o, x * sign, y, z, w, l, h, c, g);
      const accent = n % 2 ? sun : aqua;
      box(0, 0, -0.9, 10, 27, 3.1, steel);
      box(-4.92, 0, 1.24, 0.3, 27, 1.2, dark);
      box(-5.09, 0, 1.72, 0.07, 27, 0.14, accent, neon);
      // Leichte, gespannte Zeltdächer mit einzeln aufgehängten Spitzen.
      for (let j = 0; j < 4; j++) {
        const y = j * 9 - 13.5;
        for (const x of [-3.9, 3.9]) box(x, y, -12.3, 0.69, 0.7, 21.4, steel);
        box(4.3, y, 4.64, 0.32, 0.3, 10, chrome);
        mesh.beam(p(4.3, y, 4.4), p(-5.7, y, 8.25), 0.22, steel);
        mesh.beam(p(4.3, y, 9.56), p(-5.7, y, 8.25), 0.12, chrome);
        if (j === 3) continue;
        const peak = p(1.1, y + 4.5, 11.3);
        const a = p(-5.7, y, 8.3),
          b = p(4.7, y, 8.85),
          c = p(4.7, y + 9, 8.85),
          d = p(-5.7, y + 9, 8.3);
        mesh.tri(a, b, peak, chrome, 0.17);
        mesh.tri(b, c, peak, accent, 0.25);
        mesh.tri(c, d, peak, white, 0.28);
        mesh.tri(d, a, peak, j === 1 ? accent : white, 0.34);
        box(-5.7, y + 4.5, 8.12, 0.16, 9, 0.36, j === 1 ? white : accent, 0.6);
        box(-5.8, y + 4.5, 7.95, 0.14, 8.9, 0.065, white, 1);
      }
      for (let i = 0; i < 5; i++) {
        const z = 0.96 + i * 0.78,
          x = -3.6 + i * 1.68;
        box(x, 0, z - 0.25, 1.68, 26.8, 0.77, night ? '#192853' : '#4777a4');
        for (let j = 0; j < 32; j++) {
          if (mod(j, 11) === 10) continue;
          const seed = n * 977 + 32 * i + j;
          if (rand(seed) < 0.12) continue;
          const y = -12.53 + j * 0.806,
            h = 0.69 + 0.42 * rand(seed + 490);
          const color = shirts[floor(6 * rand(seed + 7))];
          // Flache Farbfelder für die Zuschauer in den einzelnen Reihen.
          const a = p(x - 0.48, y - 0.32, z + 0.08),
            b = p(x - 0.48, y + 0.32, z + 0.08);
          const c = p(x - 0.1, y + 0.26, z + h),
            d = p(x - 0.1, y - 0.26, z + h);
          mesh.quad(a, b, c, d, color, night ? 0.38 : 0.18);
          mesh.tri(
            p(x - 0.13, y - 0.26, z + h - 0.16),
            p(x - 0.13, y + 0.26, z + h - 0.16),
            p(x + 0.035, y, z + h + 0.34),
            j % 2 ? '#e9a474' : '#774941',
            0.2,
          );
        }
      }
      for (const y of [-10.8, -5.4, 0, 5.4, 10.8]) {
        for (const k of [-1, 0, 1]) {
          const l = y + sign * k * 0.97;
          mesh.quad(
            p(-5.13, l - 0.63, 0.84),
            p(-5.13, l - 0.04, 0.84),
            p(-5.13, l + 0.63, 1.53),
            p(-5.13, l + 0.04, 1.53),
            k ? accent : white,
            0.77,
          );
        }
      }
    }
    function palm(o, seed) {
      const p = (x, y, z) => mesh.point(o, x, y, z);
      const h = 6.9 + rand(seed) * 5.3,
        wind = rand(seed + 8) * 2.7 - 1.35;
      // Sandbank und schmale Basaltschicht bis ins Wasser.
      const ring = (i, r, z) => p(r * cos((i * TAU) / 8), r * sin((i * TAU) / 8), z);
      const shore = sea - o.p[2] - 0.4;
      for (let i = 0; i < 8; i++) {
        const rim = (j) => ring(j, 4.1 + 0.76 * rand(seed + mod(j, 8)), -1.15);
        const top = (j) => ring(j, 2.7, -0.35);
        mesh.quad(
          ring(i, 5.25, shore),
          ring(i + 1, 5.25, shore),
          rim(i + 1),
          rim(i),
          i % 2 ? '#956552' : '#bd8360',
        );
        mesh.quad(rim(i), rim(i + 1), top(i + 1), top(i), '#ffcf82');
        mesh.tri(top(i), top(i + 1), o.p, '#a9bc4e');
      }
      const trunk = (i, j) => {
        const u = i * 0.2,
          r = 0.34 - 0.14 * u;
        return p(r * cos((j * TAU) / 5) + wind * u * u, r * sin((j * TAU) / 5) + u * u * 0.77, h * u - 0.17);
      };
      for (let i = 0; i < 5; i++)
        for (let j = 0; j < 5; j++)
          mesh.quad(
            trunk(i, j),
            trunk(i + 1, j),
            trunk(i + 1, j + 1),
            trunk(i, j + 1),
            i % 2 ? '#925035' : '#ad6941',
          );
      // Zwei versetzte Blattkränze. Die Mittelrippe knickt im Wind ein,
      // die schmaleren unteren Wedel hängen bis unter die Krone.
      for (let j = 0; j < 11; j++) {
        const angle = j * 2.4 + seed,
          x = cos(angle),
          y = sin(angle);
        const len = 3.45 + rand(seed + j) * 1.5,
          rise = j % 2 ? 5.7 : 3.3,
          drop = j % 2 ? 4.33 : 5.7;
        const leaf = (i, k) => {
          const u = i * 0.25,
            v = len * u,
            w = k * 0.73 * sin(PI * u);
          return p(
            wind + x * v - y * w,
            0.77 + y * v + x * w,
            h - 0.23 + u * (rise - u * drop) - abs(w) * 0.55,
          );
        };
        for (const side of [-1, 1]) {
          const color = side === 1 ? (j % 2 ? '#65b950' : '#21966a') : j % 2 ? '#27a064' : '#19785b';
          mesh.tri(leaf(0, 0), leaf(1, side), leaf(1, 0), color, 0.15);
          for (let i = 1; i < 3; i++)
            mesh.quad(leaf(i, 0), leaf(i, side), leaf(i + 1, side), leaf(i + 1, 0), color, 0.14);
          mesh.tri(leaf(3, 0), leaf(3, side), leaf(4, 0), color, 0.15);
        }
      }
    }
    function beacon(o, sign, accent) {
      mesh.box(o, 0, 0, -7, 0.21, 0.21, 33.8, steel);
      const a = mesh.point(o, 0, 0, 9.84),
        b = mesh.point(o, -2.36 * sign, 0, 11.08);
      mesh.beam(a, b, 0.21, chrome);
      mesh.box(o, -3.11 * sign, 0, 11.08, 1.75, 0.61, 0.2, steel);
      mesh.box(o, -3.11 * sign, 0, 10.96, 1.73, 0.55, 0.08, '#dcffff', 1);
      mesh.box(o, 0, 0, 7.06, 0.237, 0.237, 3.36, accent, 1);
    }
    function tower(o, seed, accent) {
      const h = 26 + floor(rand(seed) * 16) * 3,
        w = 10 + rand(seed + 9) * 7;
      const hull = seed % 2 ? '#151e40' : '#142b4e';
      mesh.box(o, 0, 0, h / 2, w, w, h, hull);
      mesh.box(o, 0, 0, h + 0.73, w * 0.77, w * 0.77, 1.5, steel);
      mesh.box(o, 0, 0, h - 0.5, w + 0.08, w + 0.08, 0.32, accent, 0.87);
      for (const j of [-1, 1]) {
        mesh.box(o, j * (w * 0.5 - 0.24), j * (w * 0.5 - 0.24), h * 0.5, 0.55, 0.55, h, accent, 0.72);
        const p = (i, u, z) => mesh.point(o, i ? u : j * (w * 0.5 + 0.085), i ? j * (w * 0.5 + 0.085) : u, z);
        for (let i = 0; i < 2; i++)
          for (let z = 3; z < h - 2; z += 3) {
            const r = rand(seed * 71 + z + j * 17 + i * 31);
            if (r < 0.19) continue;
            const x = (r < 0.5 ? -0.44 : -0.03) * w,
              end = (r > 0.37 ? 0.44 : 0.09) * w;
            mesh.quad(
              p(i, x, z),
              p(i, end, z),
              p(i, end, z + 0.72),
              p(i, x, z + 0.72),
              r > 0.85 ? '#ffb271' : r > 0.55 ? '#5ea2de' : '#385385',
              0.8,
            );
          }
      }
    }
    function yacht(o, seed) {
      const p = (x, y, z) => mesh.point(o, x, y, z),
        col = seed % 2 ? '#fa5534' : '#118eba';
      for (const side of [-1, 1]) {
        mesh.quad(p(0, 8, 0.95), p(0, 5, -0.48), p(2 * side, -5, -0.48), p(2.17 * side, -6, 1), white, 0.39);
        mesh.tri(p(0, 8, 0.95), p(2.17 * side, -6, 1), p(0, -6, 1), chrome, 0.39);
      }
      mesh.box(o, 0, 0, 8, 0.11, 0.11, 15, chrome);
      mesh.box(o, 0, -2, 1.22, 2, 3, 1, white, 0.4);
      mesh.tri(p(0, 0, 15.4), p(0, 0.3, 2.45), p(0.6, 7, 2.12), white, 0.37);
      const l = (v) => p(-1.46 * v, -5.9 * v, 15.4 - 13.28 * v),
        r = (v) => p(0, -0.27 * v, 15.4 - 12.94 * v);
      mesh.tri(l(0), l(0.32), r(0.32), col, 0.45);
      mesh.quad(r(0.32), l(0.32), l(0.42), r(0.42), white, 0.6);
      mesh.quad(r(0.42), l(0.42), l(1), r(1), col, 0.45);
      mesh.quad(p(-2.17, -6, 1), p(2.17, -6, 1), p(2, -5, -0.48), p(-2, -5, -0.48), steel, 0.29);
    }
    for (let i = Math.ceil(from / 18); i <= floor(to / 18); i++) {
      const d = i * 18;
      if (closed(d)) continue;
      const q = sample(d),
        z = q.p[2],
        edge = 13 + spread(d);
      const turn = curve(d),
        outside = turn > 0.013 ? -1 : turn < -0.013 ? 1 : 0;
      const k = mod(i - 1, 14),
        stand = d + (k > 7 ? 14 - k : -k) * 18;
      const standSide = Math.sign(-curve(stand + 10)) || -1;
      const space = abs(d - stand) < 19 && !closed(stand) && !spread(stand);
      for (const j of [-1, 1]) {
        const n = i * 3 + j,
          tone = mod(i + (j + 1), 4) < 2 ? aqua : sun;
        let taken = false;
        if (j === standSide && space) {
          const o = frame(sample(stand), j * 23.5, sample(stand).p[2]);
          if (
            room(o.p, stand, 8.8) &&
            room(mesh.point(o, 0, -13, 0), stand, 5.9) &&
            room(mesh.point(o, 0, 13, 0), stand, 5.9)
          ) {
            if (k === 0) terrace(o, j, n);
            taken = true;
          }
        }
        if (!taken && outside === j) {
          chevrons(frame(q, j * (edge + 1.79), z, -j * 0.49), -j);
        } else if (!taken && j * (turn * 100) < 1.6) {
          if (!night && mod(i + j, 3) !== 1 && !spread(d)) {
            const o = frame(q, j * (edge + 7.85), z);
            if (room(o.p, d, 5.7)) {
              palm(o, n);
              taken = true;
            }
          }
          if (!taken && night && mod(i, 2) === 0) beacon(frame(q, j * (edge + 1.66), z), j, tone);
          else if (!taken && mod(i + j, 3) !== 0) pennant(frame(q, j * (edge + 1.6), z), j, tone);
        }
        if (outside === -j) continue;
        if (night && mod(i + j, 3) === 0) {
          const o = frame(q, j * (44 + rand(n + 8) * 19), sea - 0.45);
          if (room(o.p, d, 15)) tower(o, n, tone);
        } else if (!night && mod(i + j, 6) === 0) {
          const o = frame(q, j * (50 + rand(n + 5) * 24), sea, rand(n + 6) * 2.8);
          if (room(o.p, d, 11)) yacht(o, n);
        }
      }
    }
  }

  // Rundblick mit festem Horizont. Die beiden Küstenmotive bilden je einen
  // Halbkreis. In der oberen Hemisphäre setzt ein Wolkenfeld den Himmel fort.
  function makeOrbitSky(gl) {
    const program = gl.createProgram();
    const vao = gl.createVertexArray();
    const horizon = gl.createTexture(),
      waves = gl.createTexture();
    function dispose() {
      gl.deleteTexture(horizon);
      gl.deleteTexture(waves);
      gl.deleteVertexArray(vao);
      gl.deleteProgram(program);
    }
    function stage(type, source) {
      const s = gl.createShader(type);
      gl.shaderSource(s, source);
      gl.compileShader(s);
      gl.attachShader(program, s);
      gl.deleteShader(s);
      return s;
    }
    const vertex = stage(
      gl.VERTEX_SHADER,
      `#version 300 es
      uniform vec3 rightRay, topRay, centerRay;
      out vec3 sight;
      void main() {
        vec2 corner=vec2(gl_VertexID==1?3.:-1., gl_VertexID==2?3.:-1.);
        gl_Position=vec4(corner,1.,1.);
        sight=centerRay+rightRay*corner.x+topRay*corner.y;
      }`,
    );
    const fragment = stage(
      gl.FRAGMENT_SHADER,
      `#version 300 es
      precision highp float;
      in vec3 sight;
      uniform sampler2D coastMap, swell;
      uniform vec3 eyeAtSea, mist, blend;
      uniform float clock;
      out vec4 color;
      vec3 scene(vec3 ray, float longitude, float theme) {
        bool street=theme>2.5, dark=theme>1.5, dusk=theme>.5 && !dark;
        float x=longitude+(street?.314:(dusk?.211:.256));
        float shore=ray.z+min(.15,eyeAtSea.z*.0015);
        float dy=shore*(street?1.05:1.26);
        // Der Winkel läuft über eine volle Umdrehung. Eine explizite
        // Mip-Stufe vermeidet eine unscharfe Linie am Sprung von atan.
        vec3 horizon=textureLod(coastMap, vec2(x,(theme+clamp(.651-dy,.011,.976))*.25),0.).rgb;
        vec3 sun=vec3(-.51,.712,.483);
        float highlight=max(dot(sun,ray),0.);
        if(shore>=0.) {
          if(dy>.32) {
            vec2 p=ray.xy/max(.12,ray.z);
            vec4 clouds=textureLod(swell,p*vec2(.279,.358)+vec2(clock*.0008,.07),0.);
            float cumulus=clouds.b*.54+textureLod(swell,p.yx*.92+vec2(.03,clock*.0012),0.).b*.29;
            cumulus+=textureLod(swell,p*2.34+vec2(.24,clock*.0023),0.).b*.17;
            float haze=smoothstep(.43,.758,cumulus);
            vec3 overhead=street?vec3(.011,.037,.092):dark?vec3(.041,.047,.235):
              dusk?vec3(.36,.135,.365):vec3(.027,.37,.844);
            vec3 wisp=street?vec3(.062,.14,.216):dark?vec3(.22,.19,.54):
              dusk?vec3(.995,.453,.237):vec3(.72,.928,1.);
            overhead=mix(overhead,wisp,haze*.72);
            if(dark){
              vec2 stars=p*69.;
              float spark=textureLod(swell,(floor(stars)+.5)/256.,0.).a;
              float size=max(.0,.82-2.7*length(fract(stars)-.5));
              overhead+=smoothstep(.963,1.,spark)*size*(street?.38:.92);
            }
            horizon=mix(horizon,overhead,smoothstep(.32,.65,dy));
          }
          if(theme<.5) {
            vec3 glow=vec3(1.,.83,.49);
            horizon+=glow*(.16*pow(highlight,14.)+.54*pow(highlight,211.));
            horizon+=vec3(1.,.96,.815)*smoothstep(.99946,.99972,highlight);
          }
          return horizon;
        }
        // Schnitt des Sehstrahls mit dem Wasser. Der Ursprung läuft in
        // Weltkoordinaten mit, sodass sich die Wellen unter der Brücke bewegen.
        float dist=eyeAtSea.z/max(.001,-ray.z);
        vec2 point=eyeAtSea.xy+ray.xy*dist;
        float lod=clamp(log2(max(.5,dist*dist/(58.*eyeAtSea.z))),0.,5.);
        vec2 uv=point*vec2(.037,.061);
        vec3 a=textureLod(swell,uv*.53+vec2(clock*.028,-clock*.009),lod).rgb;
        vec3 b=textureLod(swell,uv.yx*vec2(1.,.68)+vec2(-clock*.031,clock*.019),lod+.5).rgb;
        vec2 normal=a.rg+.65*b.gr-.825;
        float nearWater=smoothstep(.005,.145,-shore);
        float amplitude=nearWater*(.5+min(.5,-ray.z));
        float depth=clamp(.651-dy+.066*normal.y*amplitude,.651,.972);
        vec3 reflection=textureLod(coastMap,vec2(x+.008*normal.x*amplitude,(theme+depth)*.25),0.).rgb;
        vec3 water=street?vec3(.018,.062,.123):dark?vec3(.046,.062,.244):
          dusk?vec3(.32,.085,.207):vec3(.015,.546,.714);
        float foam=abs(a.b+.57*b.b-.785);
        float crest=(1.-smoothstep(.0,.064,foam))*(.26+.74*max(normal.x,normal.y));
        water*=.77+.44*a.b+.45*normal.y;
        vec3 white=street?vec3(.22,.32,.42):dark?vec3(.24,.29,.62):dusk?vec3(1.,.488,.246):vec3(.62,1.,1.);
        water+=white*crest*(dark?.21:.42);
        float spark=smoothstep(.33,.636,normal.y+.62*normal.x);
        float light=smoothstep(.35,.89,max(reflection.r,reflection.g));
        vec3 sea=mix(reflection,water,mix(.674-.23*light,1.,smoothstep(.24,.9,-ray.z))*smoothstep(.04,.46,-shore));
        sea+=white*spark*(.143+.32*light)*nearWater;
        return mix(horizon,sea,smoothstep(0.,.073,-shore));
      }
      void main() {
        vec3 ray=normalize(sight);
        float longitude=atan(ray.x,ray.y+.000001)*.1591549431;
        vec3 rgb=scene(ray,longitude,blend.y);
        if(blend.z<1.) rgb=mix(scene(ray,longitude,blend.x),rgb,blend.z);
        color=vec4(mix(rgb,mist,.045*(1.-abs(ray.z))),1.);
      }`,
    );
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      const message =
        gl.getShaderInfoLog(vertex) || gl.getShaderInfoLog(fragment) || gl.getProgramInfoLog(program);
      dispose();
      throw Error(message);
    }
    gl.useProgram(program);
    const at = (name) => gl.getUniformLocation(program, name);
    const right = at('rightRay'),
      up = at('topRay'),
      forward = at('centerRay'),
      eye = at('eyeAtSea'),
      theme = at('blend'),
      clock = at('clock'),
      fog = at('mist');
    gl.uniform1i(at('coastMap'), 5);
    gl.uniform1i(at('swell'), 6);

    // Nahtloses Höhenfeld. Rot und Grün enthalten die Steigungen, Blau
    // enthält die Höhe und Alpha die Helligkeit einzelner Sterne.
    function waveTile() {
      const tile = new Uint8Array(256 * 256 * 4);
      let seed = 413;
      for (let i = 3; i < tile.length; i += 4) {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        tile[i] = seed >>> 24;
      }
      const at = (x, y) => 4 * ((x & 255) + 256 * (y & 255));
      for (let y = 0; y < 256; y++)
        for (let x = 0; x < 256; x++) {
          let v = 0;
          for (let size = 32; size >= 2; size >>= 1) {
            const i = x & -size,
              j = y & -size;
            const u = (x - i) / size,
              w = (y - j) / size;
            const a = u * u * (3 - 2 * u),
              b = w * w * (3 - 2 * w);
            const p = tile[at(i, j) + 3] * (1 - a) + tile[at(i + size, j) + 3] * a;
            const q = tile[at(i, j + size) + 3] * (1 - a) + tile[at(i + size, j + size) + 3] * a;
            v += (p * (1 - b) + q * b) * Math.sqrt(size);
          }
          tile[at(x, y) + 2] = v / 15.8995;
        }
      const h = (x, y) => tile[at(x, y) + 2];
      const slope = (d) => Math.max(0, Math.min(255, 128 + 4 * d));
      for (let y = 0; y < 256; y++)
        for (let x = 0; x < 256; x++) {
          tile[at(x, y)] = slope(h(x + 1, y) - h(x - 1, y));
          tile[at(x, y) + 1] = slope(h(x, y + 1) - h(x, y - 1));
        }
      return tile;
    }
    gl.activeTexture(gl.TEXTURE6);
    gl.bindTexture(gl.TEXTURE_2D, waves);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 256, 256, 0, gl.RGBA, gl.UNSIGNED_BYTE, waveTile());
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.activeTexture(gl.TEXTURE5);
    gl.bindTexture(gl.TEXTURE_2D, horizon);
    gl.texImage2D(
      gl.TEXTURE_2D,
      0,
      gl.RGBA,
      1,
      1,
      0,
      gl.RGBA,
      gl.UNSIGNED_BYTE,
      new Uint8Array([99, 178, 222, 255]),
    );
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.activeTexture(gl.TEXTURE0);
    const images = ['bridge', 'bay', 'skyline'].map((id) => document.getElementById(id));
    let uploaded = false,
      previous = -1,
      current = -1,
      changed = -10;
    function upload() {
      if (!images.every((img) => img?.complete && img.naturalWidth)) return;
      const atlas = document.createElement('canvas');
      const w = (atlas.width = Math.min(3072, gl.getParameter(gl.MAX_TEXTURE_SIZE)));
      atlas.height = 2048;
      const strip = document.createElement('canvas');
      const target = atlas.getContext('2d', { alpha: false, willReadFrequently: true });
      const brush = strip.getContext('2d', { willReadFrequently: true });
      strip.height = 512;
      // Die Ufer in allen vier Bändern auf dieselbe Höhe legen. Ein schmaler
      // Übergang verbindet abweichende Klippen und Lichter über dem Wasser.
      function band(row, img, x0, x1, sx, sw, top, shore, bottom, flip = false) {
        const start = Math.round(x0 * w),
          end = Math.round(x1 * w);
        const seam = 44,
          width = (strip.width = end - start + seam);
        brush.setTransform(flip ? -1 : 1, 0, 0, 1, flip ? width : 0, 0);
        brush.drawImage(img, sx, top, sw, shore - top, 0, 0, width, 333);
        brush.drawImage(img, sx, shore, sw, bottom - shore, 0, 333, width, 179);
        brush.resetTransform();
        const mask = brush.createLinearGradient(0, 0, seam, 0);
        mask.addColorStop(0, '#000');
        mask.addColorStop(1, '#0000');
        brush.globalCompositeOperation = 'destination-out';
        brush.fillStyle = mask;
        if (start) brush.fillRect(0, 0, seam, 512);
        if (end === w) {
          brush.setTransform(-1, 0, 0, 1, width, 0);
          brush.fillRect(0, 0, seam, 512);
        }
        target.drawImage(strip, start, row * 512);
        if (end === w) {
          // Das Ende der Uferlinie blendet in den Anfang über.
          target.drawImage(strip, width - seam, 0, seam, 512, 0, row * 512, seam, 512);
        }
      }
      const [bridge, bay, city] = images;
      for (let i = 0; i < 3; i++) {
        const row = 374 * i;
        band(i, bridge, 0, 0.5, 0, 1402, row + 3, row + [254, 251, 239][i], row + 371);
        // Kein zweiter Sonnenuntergang auf der Rückseite.
        if (i === 1) {
          band(i, bay, 0.5, 0.826, 0, 818, 377, 623, 745);
          band(i, bay, 0.826, 1, 1050, 352, 377, 623, 745);
        } else band(i, bay, 0.5, 1, 0, 1402, row + 3, row + [224, 249, 216][i], row + 371);
      }
      band(3, city, 0, 0.615, 0, 1774, 1, 519, 885);
      band(3, city, 0.615, 1, 426, 864, 173, 519, 870, true);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, atlas);
      uploaded = true;
    }
    function draw(view, t) {
      gl.activeTexture(gl.TEXTURE5);
      gl.bindTexture(gl.TEXTURE_2D, horizon);
      if (!uploaded) upload();
      gl.activeTexture(gl.TEXTURE6);
      gl.bindTexture(gl.TEXTURE_2D, waves);
      gl.activeTexture(gl.TEXTURE0);
      gl.useProgram(program);
      gl.bindVertexArray(vao);
      gl.disable(gl.DEPTH_TEST);
      gl.depthMask(false);
      gl.disable(gl.CULL_FACE);
      gl.disable(gl.BLEND);
      const next = view.night ? 3 : view.a;
      if (current !== next) {
        previous = current < 0 ? next : current;
        current = next;
        changed = t;
      }
      const mix = previous === current || t < changed ? 1 : Math.min(1, (t - changed) / 1.7);
      gl.uniform3f(theme, previous, current, mix * mix * (3 - 2 * mix));
      gl.uniform1f(clock, t);
      const axis = (loc, v, k) => gl.uniform3f(loc, v[0] * k, v[1] * k, v[2] * k);
      axis(right, view.right, view.tanH);
      axis(up, view.up, view.tanV);
      gl.uniform3fv(forward, view.forward);
      gl.uniform3fv(fog, view.fog);
      gl.uniform3f(
        eye,
        view.eye[0] + view.offset[0],
        view.eye[1] + view.offset[1],
        Math.max(0.2, view.eye[2] - view.sea),
      );
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.depthMask(true);
      gl.enable(gl.DEPTH_TEST);
      gl.enable(gl.CULL_FACE);
      gl.bindVertexArray(null);
    }
    return { draw, dispose };
  }

  // Fennec-Kart aus dem Blender-Modell. Farbe, Achsen, Fahrer und Schal
  // verwenden dasselbe Dreiecksnetz. Umgebungsverdeckung pro Eckpunkt.
  function makeOrbitKart(gl, buffer) {
    const vertexCount = 18906,
      indexCount = 68460;
    const bytes = vertexCount * 12;
    if (buffer.byteLength !== bytes + indexCount * 2) throw Error('Kart-Modell unvollständig');
    const data = ArrayBuffer.isView(buffer) ? buffer.buffer : buffer;
    const offset = buffer.byteOffset || 0;
    const vao = gl.createVertexArray();
    const vbo = gl.createBuffer();
    const ibo = gl.createBuffer();
    const program = gl.createProgram();
    function dispose() {
      gl.deleteVertexArray(vao);
      gl.deleteBuffer(vbo);
      gl.deleteBuffer(ibo);
      gl.deleteProgram(program);
    }
    function stage(type, source) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      gl.attachShader(program, shader);
      gl.deleteShader(shader);
      return shader;
    }
    const vert = stage(
      gl.VERTEX_SHADER,
      `#version 300 es
precision highp float;
layout(location=0) in vec3 vertex;
layout(location=1) in vec3 normal;
layout(location=2) in vec3 details;
uniform mat4 clipFromWorld;
uniform mat3 pose;
uniform vec3 origin, paint, leftPanel, rightPanel;
uniform vec4 move, wheels;
uniform vec3 suspension;
uniform vec4 base[17];
out vec3 P, N, body;
out float ambient, damage;
flat out vec4 tint;
flat out int material, part;
mat2 rotateAxis(float a) {
  float s=sin(a), c=cos(a);
  return mat2(c,s,-s,c);
}
void main(){
  vec3 p=vertex/4096.;
  vec3 n=normal;
  material=int(details.x);
  part=int(details.y);
  ambient=details.z/255.;
  tint=base[material];
  if(material==2) tint.rgb=paint;
  if(material==9) tint.rgb=paint*vec3(.26,.39,.49);
  body=p;
  damage=0.;
  if(part==1 || part==2){
    bool front=part==2;
    vec3 center=front?vec3(1.17,1.21,.46):vec3(1.27,-1.14,.555);
    center.x*=sign(p.x);
    p-=center;
    vec2 cs=front?wheels.zw:wheels.xy;
    mat2 turn=mat2(cs.x,-cs.y,cs.y,cs.x);
    p.yz=turn*p.yz;
    n.yz=turn*n.yz;
    if(front){
      mat2 steer=rotateAxis(-move.x*.35);
      p.xy=steer*p.xy;
      n.xy=steer*n.xy;
    }
    p+=center;
  }else if(part==3){
    // Der Helm schaut leicht in die Kurve. Seitliche Last neigt den Kopf.
    p.z-=1.58;
    mat2 focus=rotateAxis(-move.x*.25);
    mat2 lean=rotateAxis(move.x*.083);
    p.xz=lean*p.xz; n.xz=lean*n.xz;
    p.xy=focus*p.xy; n.xy=focus*n.xy;
    p.z+=1.58+move.z;
  }else if(part==4){
    mat2 steer=rotateAxis(-move.x*.29);
    p.z-=1.22; p.xz=steer*p.xz; n.xz=steer*n.xz; p.z+=1.22;
  }else if(part==5){
    float freeEnd=smoothstep(.53,1.42,-p.y);
    float phase=p.y*9.+move.y;
    p.xz+=freeEnd*vec2(.126*sin(phase)-.22*move.x,.105*cos(phase))*move.w;
  }else if(any(greaterThan(leftPanel+rightPanel,vec3(0.)))){
    vec3 panel=p.x<0.?leftPanel:rightPanel;
    float x=abs(p.x),y=abs(p.y);
    float side=sign(p.x);
    float door=panel.y*smoothstep(.62,1.2,x)*(1.-smoothstep(.15,.75,y));
    float end=(p.y>0.?panel.x:panel.z)*smoothstep(1.37,2.,y)*smoothstep(.03,.61,x);
    float fold=cos(p.z*19.+p.x*7.);
    end*=1.-.62*smoothstep(1.12,1.4,p.z);
    damage=max(door,end);
    p.y-=end*sign(p.y)*(.23+.038*fold);
    p.x-=side*(.16*door+.06*end);
    p.z+=damage*(.053*fold-.08*smoothstep(1.,1.4,p.z));
    n.z+=damage*.7*sin(19.*p.z+p.x*7.);
  }
  vec3 scale=vec3(.557,.6,.6);
  p*=scale;
  n/=scale;
  if(part!=1&&part!=2){
    // Federweg relativ zur Achshöhe, Reifen bleiben auf der Straße.
    p.z-=.32;
    mat2 pitch=rotateAxis(suspension.x), roll=rotateAxis(-suspension.y);
    p.yz=pitch*p.yz; n.yz=pitch*n.yz;
    p.xz=roll*p.xz; n.xz=roll*n.xz;
    p.z+=.32+suspension.z;
  }
  P=origin+pose*p;
  N=pose*n;
  gl_Position=clipFromWorld*vec4(P,1.);
}`,
    );
    const frag = stage(
      gl.FRAGMENT_SHADER,
      `#version 300 es
precision highp float;
precision highp int;
uniform vec3 eye, fog;
uniform vec4 light;
in vec3 P, N, body;
in float ambient, damage;
flat in vec4 tint;
flat in int material, part;
out vec4 color;
float line(float x,float w){return 1.-smoothstep(0.,w,abs(x));}
void main() {
  vec3 v=normalize(eye-P),n=normalize(N);
  if(dot(v,n)<0.)n=-n;
  vec3 r=reflect(-v,n);
  float rim=pow(clamp(1.-dot(v,n),0.,1.),3.);
  vec3 l=normalize(vec3(-.45,-.53,.77));
  float sun=max(dot(n,l),0.),up=clamp(.5+.5*n.z,0.,1.);
  float gloss=tint.w;
  vec3 sky=mix(vec3(.052,.08,.13),vec3(.29,.55,.86),smoothstep(-.12,.7,r.z));
  float ribbon=line(r.z-.22+abs(r.x)*.13+.025*light.x,.144);
  sky+=vec3(1.,1.11,1.35)*ribbon;
  sky+=mix(vec3(.11,.91,1.2),vec3(1.48,.64,.18),step(0.,r.x))*line(abs(r.x)-.76+.09*r.z,.083);
  vec3 fill=mix(vec3(.17,.19,.28),vec3(.71,.86,1.05),up);
  vec3 base=mix(fill*.69,fill,light.z)+vec3(1.05,.94,.82)*sun*light.z;
  vec3 paint=tint.rgb;
  if(material==2&&part==0&&body.y>.83&&body.z>.5){
    float u=abs(body.x);
    float band=smoothstep(.019,.05,u)*(1.-smoothstep(.168,.179,u));
    paint=mix(paint,vec3(.91,.97,1.),band);
  }
  vec3 rgb=paint*base;
  float spec=pow(max(0.,dot(r,l)),mix(17.,196.,gloss));
  rgb+=sky*(rim*.48+gloss*gloss*.122)+vec3(1.,.91,.78)*gloss*3.5*spec;
  if(material==11){
    // Dunkles Visier mit goldener Spiegelung des Horizonts.
    rgb=mix(vec3(.012,.022,.074),vec3(.084,.20,.37),smoothstep(-.06,.79,r.z));
    rgb+=sky*(.053+rim*.41)+vec3(.69,.28,.11)*line(r.z-.08,.034)+spec;
    if(part==3&&body.y>.58){
      vec2 eyePos=vec2((abs(body.x)-.224)/.052,(body.z-2.034)/.112);
      float mask=1.-smoothstep(.64,1.12,length(eyePos));
      rgb+=vec3(1.8,.64,.13)*mask;
    }
  }else if(material==0){
    // Flache umlaufende Rillen auf der Lauffläche.
    float hub=part==1?1.27:1.17;
    float width=part==1?.64:.51;
    float stripe=abs(fract((abs(body.x)-hub)*4./width+.5)-.5);
    rgb*=mix(.44,1.,smoothstep(.03,.118,stripe));
  }
  rgb*=mix(.12,1.,ambient)*(.51+.49*smoothstep(.04,.49,body.z));
  float intact=1.-.975*smoothstep(.38,.79,damage);
  if(material==7)rgb+=vec3(1.16,.002,.012)*(1.+1.3*light.y)*intact;
  if(material==8)rgb+=(vec3(3.2,.127,.14)+light.y*vec3(3.7,.51,.42))*intact;
  if(material==15)rgb+=vec3(.43,2.6,3.9)*intact;
  if(damage>.015){
    // Lokale Schleifspur im Blech. Das Rücklicht wird bei hartem Aufprall matt.
    float u=abs(body.x)*.87+abs(body.y)*.67;
    float q=body.z-.68+(u-2.)*.26+.015*sin(21.*u);
    float scar=1.-smoothstep(.07,.23,abs(q));
    float chip=(line(q-.075,.021)+line(q-.03,.028)+line(q+.023,.009))*scar;
    rgb*=1.-damage*(.29+.62*scar);
    rgb+=vec3(.41,.51,.60)*damage*chip;
  }
  vec3 mapped=pow(1.-exp(-max(rgb,vec3(0.))*1.13),vec3(.454545));
  color=vec4(mix(mapped,fog,smoothstep(42.,159.,distance(eye,P))),light.w);
}`,
    );
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      const message = gl.getShaderInfoLog(vert) || gl.getShaderInfoLog(frag) || gl.getProgramInfoLog(program);
      dispose();
      throw Error(message);
    }
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
    gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(data, offset, bytes), gl.STATIC_DRAW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo);
    gl.bufferData(
      gl.ELEMENT_ARRAY_BUFFER,
      new Uint8Array(data, offset + bytes, indexCount * 2),
      gl.STATIC_DRAW,
    );
    gl.vertexAttribPointer(0, 3, gl.SHORT, false, 12, 0);
    gl.vertexAttribPointer(1, 3, gl.BYTE, true, 12, 6);
    gl.vertexAttribPointer(2, 3, gl.UNSIGNED_BYTE, false, 12, 9);
    for (let i = 0; i < 3; i++) gl.enableVertexAttribArray(i);
    gl.bindVertexArray(null);
    gl.useProgram(program);
    const loc = (name) => gl.getUniformLocation(program, name);
    const linear = (channel) => Math.pow((channel & 255) / 255, 2.2);
    const base = [
      [0x222536, 0.17],
      [0x0a0e1c, 0.41],
      [0x00bfd6, 0.69],
      [0x8996af, 0.74],
      [0x232b41, 0.42],
      [0xe4edef, 0.95],
      [0xff7706, 0.55],
      [0xce0028, 0.66],
      [0xff0422, 0.33],
      [0x007a9b, 0.56],
      [0xeff7fc, 0.56],
      [0x1d2449, 0.94],
      [0xf56411, 0.12],
      [0xffe2ae, 0.12],
      [0xff7950, 0.12],
      [0x9cffff, 0.42],
      [0xfa2614, 0.21],
    ];
    gl.uniform4fv(
      loc('base[0]'),
      base.flatMap(([c, g]) => [linear(c >> 16), linear(c >> 8), linear(c), g]),
    );
    const pose = loc('pose'),
      matrix = loc('clipFromWorld'),
      origin = loc('origin'),
      color = loc('paint'),
      light = loc('light'),
      move = loc('move'),
      wheels = loc('wheels'),
      eye = loc('eye'),
      fog = loc('fog'),
      left = loc('leftPanel'),
      right = loc('rightPanel'),
      suspension = loc('suspension');
    const dent = (v) => 1 - Math.exp(-0.045 * (v || 0));
    function draw(view, c, paint, t) {
      if (view.fade === 0) return;
      gl.useProgram(program);
      gl.bindVertexArray(vao);
      gl.enable(gl.DEPTH_TEST);
      gl.disable(gl.CULL_FACE);
      gl.uniformMatrix4fv(matrix, false, view.matrix);
      gl.uniformMatrix3fv(pose, false, view.basis);
      gl.uniform3fv(eye, view.eye);
      gl.uniform3fv(origin, view.origin);
      if (view.suspension) gl.uniform3fv(suspension, view.suspension);
      else gl.uniform3f(suspension, 0, 0, 0);
      gl.uniform3fv(fog, view.fog);
      const value = parseInt(paint.slice(1), 16);
      gl.uniform3f(color, linear(value >> 16), linear(value >> 8), linear(value));
      const distance = c.d || 0,
        rear = distance / 0.333,
        front = distance / 0.276;
      gl.uniform4f(wheels, Math.cos(rear), Math.sin(rear), Math.cos(front), Math.sin(front));
      const steer = c.rack || c.axis || 0,
        speed = Math.min(1, (c.v || 0) / 25);
      const motion = effects ? speed : 0;
      gl.uniform4f(move, steer, t * 14 + distance * 0.15, 0.016 * Math.sin(t * 8) * motion, motion);
      gl.uniform4f(
        light,
        Math.sin(t * 1.6 + distance * 0.134),
        c.k & 4 ? 1 : 0,
        street ? 0.3 : 1,
        view.fade ?? 1,
      );
      gl.uniform3f(left, dent(c.noseL), dent(c.doorL), dent(c.tailL));
      gl.uniform3f(right, dent(c.noseR), dent(c.doorR), dent(c.tailR));
      gl.drawElements(gl.TRIANGLES, indexCount, gl.UNSIGNED_SHORT, 0);
      gl.bindVertexArray(null);
    }
    return { draw, dispose };
  }

  // Funken, Leuchten und Extras bewegen sich mit der Karosserie, auch im Looping.
  // Nur die Rennuhr steuert ihre Bewegung. Eine Pause hält auch Splitter an.
  const orbitWrecks = new Map();
  function orbitEffects(mesh, frame, c, t, own) {
    if (c.w || c.ghost || (!effects && !(c.h || c.phase || c.magnet || c.service))) return;
    const pt = (x, y, z) => mesh.point(frame, x, y, z);
    const rich = own && detail && effects === 2;
    const speed = clip(c.v / 55, 0, 1),
      length = carGT ? 2.18 : 1.23;
    const boost = !c.z && (c.b || c.comet || c.surge || c.duck || c.pulse || c.hyper);
    const drift = !c.j && (c.slide || c.flare),
      brake = !!(c.k & 4);
    const hue = c.flare
      ? driftColors[c.tier]
      : c.duck
        ? '#ffe733'
        : c.hyper
          ? '#ce62ff'
          : c.comet
            ? '#ff8125'
            : '#2486ff';
    const id = c.i * 113;
    // Feine Spritzer folgen nur den betroffenen Rädern.
    if (effects && c.oilSlip && !c.j && !c.phase && !c.h) {
      const stain = film(c);
      for (const sign of [-1, 1]) {
        if (!(c.oily & (sign < 0 ? 5 : 10))) continue;
        const x = sign * (carGT ? 0.86 : 0.68);
        for (let j = 0; j < (rich ? 9 : 3); j++) {
          const seed = rand(id + j * 7 + sign + 84);
          const f = mod(t * 3.4 + seed * 9, 1);
          const xx = x + sign * f * (0.3 + seed * 0.9) - c.u * f * 0.09;
          const y = -length - f * (0.6 + speed * 3);
          const z = 0.09 + 4 * f * (1 - f) * (0.1 + seed * 0.39);
          const width = 0.048 * (1 - f) * slick(c);
          mesh.beam(
            pt(xx, y, z),
            pt(xx, y - 0.08 - speed * 0.09, z + 0.04),
            width,
            j % 3 ? '#101737' : '#52fff2',
            0.41,
          );
        }
        mesh.flare(pt(x, -length - 0.23, 0.16), 0.64 + stain * 0.55, '#91b1c8', -0.45 * stain);
      }
    }
    // Zwei gekreuzte Keile halten die dünne Lichtspur auch von der Seite sichtbar.
    function spark(x, y, z, dx, dy, dz, r, color) {
      const tip = pt(x + dx, y + dy, z + dz);
      mesh.tri(pt(x - r, y, z), pt(x + r, y, z), tip, color, 1);
      mesh.tri(pt(x, y, z - r), pt(x, y, z + r), tip, color, 1);
    }

    // Nur bei harten Schlägen. Der Ursprung bleibt am Kontaktpunkt im
    // Raum, auch wenn der Wagen sich dreht oder über die Leitplanke fliegt.
    const hard = c.impact && c.hitPower >= 0.64;
    let wreck = orbitWrecks.get(c.i);
    if (effects && hard && (!wreck || wreck.seq !== c.hitSeq || wreck.race !== S.id || t < wreck.at)) {
      const elapsed = clip(0.35 - c.impact, 0, 0.35);
      const v = clip(c.v, 0, 96);
      wreck = {
        seq: c.hitSeq,
        race: S.id,
        at: t - elapsed,
        v,
        lateral: c.u * cos(c.yaw) - c.v * sin(c.yaw),
        frame: { ...frame, p: pt(-c.u * elapsed, -v * elapsed, 0) },
        side: c.hitSide,
        end: c.hitEnd,
        power: c.hitPower,
      };
      orbitWrecks.set(c.i, wreck);
    }
    if (wreck && (t - wreck.at >= 0.86 || t < wreck.at || wreck.seq !== c.hitSeq || wreck.race !== S.id)) {
      orbitWrecks.delete(c.i);
      wreck = null;
    }
    if (effects && wreck) {
      const { side, end, v, power } = wreck;
      const seed = id + wreck.seq * 43;
      const age = t - wreck.at;
      const point = (x, y, z) => mesh.point(wreck.frame, x, y, z);
      const x0 = end ? 0.78 : 1.02;
      const y0 = length * end;
      const haze = rich ? 5 : own ? 3 : 2;
      const bloom = 1 - exp(-10 * age);
      const opacity = power * ease(age / 0.075) * ease((0.49 - age) / 0.37);
      // Negative Intensität erzeugt Staub im selben Durchgang wie die Leuchten.
      if (opacity > 0.01) {
        for (let i = 0; i < haze; i++) {
          const key = seed + 13 * i;
          const k = rand(key + 3);
          const x = (side || (i % 2 ? -1 : 1)) * ((side ? x0 : 0.23) + (k * 1.32 - 0.24) * bloom);
          const y = y0 + (v * (0.65 + 0.39 * k) * bloom) / 10 + (rand(key + 4) - 0.5) * bloom;
          const z = 0.38 + bloom * (0.24 + 0.52 * rand(key + 5));
          const radius = 0.24 + bloom * (0.66 + k * 0.54) + age * 0.45;
          const shade = street ? (i % 2 ? '#888e99' : '#626572') : i % 2 ? '#c5c6c5' : '#9d9fa2';
          mesh.flare(point(x, y, z), radius, shade, -opacity * (rich ? 0.4 : 0.48));
        }
      }
      // Gefaltete Blechteile und kleinere Glassplitter erben den Vortrieb.
      // Die schwereren Teile rollen nach dem ersten Aufprall aus.
      const count = rich ? 15 : own ? 8 : 4;
      for (let i = 0; i < count; i++) {
        const key = seed + 13 * i;
        const k = rand(key + 1);
        const glass = i % 3 === 1;
        const a = age - rand(key + 4) * 0.042;
        if (a <= 0) continue;
        const fade = ease((0.53 + k * 0.32 - a) / 0.2);
        if (fade <= 0) continue;
        const j = side || (i % 2 ? -1 : 1);
        const drift = (1 - exp(-2.3 * a)) / 2.3;
        const x =
          clip(wreck.lateral, -13, 13) * drift * 0.74 +
          j * ((side ? x0 : 0.21) + 0.28 * (rand(key + 10) - 0.5) + (1.85 + 6.2 * k) * drift * power);
        const y =
          y0 + 0.25 * (rand(key + 11) - 0.5) + (end * 3.1 + (0.63 + 0.34 * rand(key + 2)) * v) * drift;
        const lift = (5.4 * rand(key + 6) - 1.47) * power;
        const down = Math.sqrt(lift * lift + 9.81);
        const bounce = (lift + down) / 9.81;
        // Nach dem Aufsetzen klingt die Drehung aus. Glas hüpft
        // kürzer weiter als ein zusammengefaltetes Stück Karosserie.
        const rebound = down * (glass ? 0.22 : 0.39);
        const firstFlight = a - bounce;
        const secondFlight = firstFlight - (2 * rebound) / gravity;
        const h =
          firstFlight <= 0
            ? 0.5 + a * (lift - 4.905 * a)
            : secondFlight <= 0
              ? firstFlight * (rebound - 4.905 * firstFlight)
              : secondFlight * (rebound * 0.31 - 4.905 * secondFlight);
        const r = (glass ? 0.065 : 0.099) * (0.77 + rand(key + 7)) * fade;
        const z = 0.025 + max(h, r * 0.51);
        const yaw = i * 2.41 + j * (a + drift) * (4 + k * 7);
        const roll = 1.27 * i + (glass ? 51 : 23) * drift;
        const u = cos(yaw) * r,
          w = sin(yaw) * r;
        const corner = (s, b, e = 0) =>
          point(x + u * s - w * b * cos(roll), y + w * s + u * b * cos(roll), z + r * (b * sin(roll) + e));
        const l = corner(-1, -0.32),
          m = corner(0.74, -0.18),
          n = corner(0.16, 0.66);
        if (glass) {
          const glint = abs(cos(roll));
          mesh.tri(l, m, n, glint > 0.83 ? '#ebfcff' : '#74b1c9', glint ** 6);
        } else {
          mesh.tri(l, m, n, colors[c.i], 0.21);
          mesh.tri(l, corner(-0.39, -0.63, 0.28), m, '#46525d', 0.05);
          mesh.tri(m, corner(1.03, 0.33, 0.26), n, end < 0 && i === 2 ? '#d52437' : '#b3c5cf', 0.13);
        }
      }
    }

    // Trefferpunkt, Bewegungsenergie und Richtung des Abriebs bestimmen den Fächer.
    if (effects && !c.j && (c.impact || c.scrape)) {
      const scrape = !c.impact,
        strength = scrape ? c.scrape : c.hitPower;
      const inside = c.path && abs(c.x) < (roadEdge + divider(c.d)) * 0.5;
      const side = scrape ? (inside ? -c.path : Math.sign(c.x)) : c.hitSide;
      const end = scrape ? 0 : c.hitEnd;
      const x0 = end ? (side ? 0.78 : 0.45) : 1.02,
        y0 = end * length;
      const burst = clip(1 - c.impact / 0.35, 0, 1);
      const seed = id + c.hitSeq * 43;
      const count = rich ? 25 : own ? 14 : 7;
      const flash = (scrape ? 0.25 : (1 - burst) ** 3) * strength;
      if (flash > 0.01) mesh.flare(pt((side || 1) * x0, y0, 0.44), 0.54 + strength * 0.78, '#ff9c38', flash);
      for (let n = 0; n < count; n++) {
        const key = seed + n * 13,
          k = rand(key + 1);
        const delay = n % 4 ? 0.35 * rand(key + 5) : 0;
        if (!scrape && burst < delay) continue;
        const life = (0.58 + 0.42 * k) * (1 - delay);
        const age = scrape ? mod(t * (3.6 + k) + k * 9, 1) : (burst - delay) / life;
        if (age >= 1) continue;
        const j = side || (n & 1 ? 1 : -1);
        const dx =
          j * (scrape ? 0.1 + rand(key + 2) * 0.45 : (0.5 + 2.8 * rand(key + 2)) * (0.47 + strength * 0.53));
        const dy = scrape
          ? -(1.1 + speed * (2.8 + 2 * k))
          : end * rand(key + 3) * 1.1 - (0.6 + 4.5 * speed) * k;
        const x = j * x0 + dx * age,
          y = y0 + dy * age;
        const lift = (rand(key + 4) * 2.4 - 0.92) * (0.35 + strength);
        // Kurze Flugbahn mit gedämpftem Abprallen auf der Fahrbahn.
        const fall = 1.78;
        const down = Math.sqrt(lift * lift + 4 * fall * 0.4);
        const bounce = (lift + down) / (2 * fall);
        const rebound = age > bounce;
        const time = rebound ? age - bounce : age;
        const velocity = rebound ? down * 0.39 : lift;
        const z = 0.04 + max(0, (rebound ? 0 : 0.4) + time * (velocity - fall * time));
        const size = (1 - age) * (0.01 + 0.022 * strength);
        if (hard && n % 3 === 0) continue;
        if (!scrape && strength > 0.46 && n % 3 === 0) {
          const r = size * (2 + 3 * k),
            a = n + age * (6 + k * 13);
          const u = r * cos(a),
            v = r * sin(a);
          const color = n % 2 ? colors[c.i] : end < 0 ? '#d5203b' : '#162738';
          const l = pt(x - u, y - v, z),
            m = pt(x + u, y + v, z);
          const edge = pt(x - v * 0.55, y + u * 0.55, z + 0.68 * r * cos(a * 1.3));
          mesh.tri(l, m, edge, color, 0.2);
          mesh.tri(l, pt(x + v * 0.4, y - u * 0.4, z - r * 0.4), m, '#9cacc0', 0.12);
        } else {
          const b = -0.092 * (1 - age) * (0.38 + strength);
          spark(
            x,
            y,
            z,
            b * dx,
            b * dy,
            b * (velocity - 2 * fall * time),
            size,
            k > 0.65 ? '#fff8c4' : k > 0.21 ? '#ffba34' : '#ff6725',
          );
        }
      }
    }
    for (let j = -1; j <= 1; j += 2) {
      const dent = carGT ? dentDepth(j < 0 ? c.tailL : c.tailR) : 0;
      if (effects && (own || brake || street) && dent < 0.57) {
        const rear = carGT
          ? pt(j * (0.76 - 0.115 * dent), -2.215 + 0.29 * dent, 0.7 - 0.13 * dent)
          : pt(j * 0.313, -1.255, 0.48);
        mesh.flare(
          rear,
          brake ? 0.72 : 0.43,
          '#ff1532',
          (brake ? 0.8 : street ? 0.46 : 0.2) * (1 - ease(dent * 1.6)),
        );
      }
      if (effects && (own || street)) {
        const front = carGT ? pt(j * 0.93, 2.088, 0.59) : pt(j * 0.267, 1.266, 0.29);
        mesh.flare(
          front,
          street ? 0.64 : 0.37,
          '#c4f2ff',
          (street ? 0.68 : 0.24) * (1 - dentDepth(j < 0 ? c.noseL : c.noseR)),
        );
      }
      if (effects && boost) {
        // Die Flamme wächst aus dem verformten Endrohr.
        const x = j * (carGT ? 0.72 - 0.071 * dent : 0.208),
          y = -length + (carGT ? 0.244 * dent : 0);
        const z = carGT ? 0.265 + 0.072 * dent : 0.24;
        const thrust =
          (0.85 + 0.1 * sin(t * 57 + j) + 0.08 * sin(t * 31)) * (c.hyper ? 1.87 : c.comet ? 1.44 : 1.08);
        const hot = pt(x, y - thrust * 0.33, z);
        const tone = c.hyper && j > 0 ? '#42f9ff' : hue;
        // Innerer heißer Kern und zwei unregelmäßige, schmalere Flammenzungen.
        const nozzle = pt(x, y + 0.033, z);
        const edge = pt(x + j * 0.025, y - 0.52 * thrust, z + 0.016);
        const core = pt(x + 0.02 * j, y - 0.69 * thrust, z + 0.046);
        const p = pt(x + 0.104, y - 0.19, z),
          q = pt(x, y - 0.19, z + 0.096),
          r = pt(x - 0.104, y - 0.19, z),
          s = pt(x, y - 0.19, z - 0.096);
        mesh.tri(p, q, nozzle, '#eeffff', 1);
        mesh.tri(q, r, nozzle, '#bffeff', 1);
        mesh.tri(r, s, nozzle, '#669fff', 1);
        mesh.tri(s, p, nozzle, '#9bcfff', 1);
        mesh.tri(p, q, core, '#acffff', 1);
        mesh.tri(q, r, core, '#e9ffff', 1);
        mesh.tri(r, s, edge, tone, 1);
        mesh.tri(s, p, edge, tone, 1);
        const color = c.comet ? '#ffda66' : '#65dfff';
        spark(x + 0.035 * j, y - 0.48 * thrust, z + 0.044, 0.03 * j, -0.52 * thrust, 0.03, 0.067, tone);
        spark(x - 0.05 * j, y - 0.2, z, -0.031 * j, -thrust * 0.62, 0.076, 0.051, color);
        spark(x + 0.04 * j, y - 0.23, z - 0.036, 0.051 * j, -thrust * 0.52, -0.019, 0.04, tone);
        mesh.flare(hot, 0.73, tone, 0.86);
      }
      const dirt = abs(c.x) > shoulderEdge,
        spray = drift || c.dash || dirt || (street && rich && brake);
      if (effects && !c.j && c.v > 8 && spray) {
        const dust = drift ? (c.flare ? hue : driftHue(c)) : dirt ? '#ffc175' : '#88caff';
        for (let i = 0; i < (rich ? 10 : own ? 5 : 2); i++) {
          const k = rand(id + i * 9 + 12 * j),
            phase = mod(t * (2.4 + k) + k * 19, 1);
          const x = j * (0.91 + phase * (0.22 + k * 0.95)) - clip(c.u / 13, -1, 1) * phase;
          const y = -(carGT ? 1.43 : 0.81) - phase * (0.91 + 2.78 * speed);
          const z = 0.06 + sin(PI * phase) * (0.075 + 0.48 * k);
          spark(
            x,
            y,
            z,
            j * 0.18 * k,
            -0.19 - speed * 0.31,
            0.1 * cos(PI * phase),
            (0.035 - 0.03 * phase) * (drift ? 1 : 0.61),
            i % 4 ? dust : '#fffbed',
          );
        }
      }
    }
    // Wasserdampf hinter einer beschädigten Front oder am Auspuff.
    if (rich && !boost && c.damage > 48) {
      const pressure = ease((c.damage - 48) / 50);
      for (let i = 0; i < 2; i++) {
        const sign = i ? 1 : -1;
        const front = (i ? c.noseR : c.noseL) > (i ? c.tailR : c.tailL);
        const age = mod(t * 1.7 + 0.5 * i, 1);
        const x = sign * (0.81 + age * 0.37) + 0.1 * cos(t * 4 + i);
        const y = (front ? length * 0.66 : -length) - age * (1.16 + speed);
        const z = (front ? 0.76 : 0.34) + age * 1.29;
        mesh.flare(pt(x, y, z), 0.25 + age * 0.88, '#e1e7ef', sin(PI * age) * pressure * 0.28);
      }
    }
    // Leuchtsegmente sitzen seitlich und unterhalb der Fensterlinie.
    if (c.h || c.phase || c.magnet || c.service) {
      const radius = 1.39 + (effects ? 0.048 * sin(t * 5) : 0);
      const tone = c.h ? '#59faff' : c.phase ? '#c182ff' : c.service ? '#67ffb2' : '#ff5a93';
      const steps = rich ? 9 : 5;
      for (let j = -1; j <= 1; j += 2) {
        const offset = (effects ? t * 2.1 : 0) + (j > 0 ? 0 : PI);
        const ring = (ang, r, z = 0) =>
          pt(
            sin(ang) * r,
            (cos(ang) * r * (length + 0.48)) / radius,
            0.39 + 0.15 * cos(ang * 2 + offset) + z,
          );
        let a = ring(offset, radius),
          b = ring(offset, radius + 0.059, 0.044);
        const tint = c.magnet && j > 0 && !c.h && !c.phase ? '#67b8ff' : tone;
        for (let n = 1; n <= steps; n++) {
          const angle = offset + (2.52 * n) / steps;
          const taper = 1 - n / (steps + 1);
          const d = ring(angle, radius),
            e = ring(angle, radius + 0.059 * taper, 0.044 * taper);
          mesh.quad(a, b, e, d, tint, 1);
          if (rich && n < steps) {
            const start = angle - 0.24;
            mesh.quad(
              ring(start, radius, 0.21),
              ring(start, radius + 0.02, 0.236),
              ring(angle, radius + 0.02, 0.236),
              ring(angle, radius, 0.21),
              n < 3 ? '#eaffff' : tint,
              1,
            );
          }
          a = d;
          b = e;
        }
      }
    }
  }

  // Splitter und Schleiffunken bleiben an der Leitplanke, während das
  // Fahrzeug frei weiterfliegt. Die Rennuhr hält auch die Partikel an.
  function orbitRailBurst(mesh, ride) {
    const { point, rotate } = orbitMath;
    const { c, exitTime, railSide, base } = ride;
    if (!effects || exitTime >= 0.81) return;
    const count = detail && effects === 2 ? 39 : 15;
    const origin = { ...base, p: point(base, 0.89 * railSide, -min(6, exitTime * 4.25), 0.81) };
    const flash = 1 - ease(exitTime / 0.34);
    if (flash) mesh.flare(origin.p, 1.42, '#ff9d38', flash);
    for (let i = 0; i < count; i++) {
      const key = 83 * c.i + 11 * i;
      const age = exitTime - 0.12 * rand(key);
      if (age <= 0 || age >= 0.34 + rand(key + 1) * 0.44) continue;
      const vx = (rand(key + 2) - 0.48) * 12;
      const vy = 2.5 - 12 * rand(key + 3);
      const vz = 1.25 + 8 * rand(key + 4);
      const z = (vz - age * 12) * age;
      if (z < -0.79) continue;
      const p = point(origin, age * vx, age * vy, z);
      if (i % 4 === 1) {
        const part = rotate(origin, age * 20, i + age * 17, age * 8);
        part.p = p;
        mesh.box(part, 0, 0, 0, 0.13, 0.31, 0.046, i % 3 ? '#38475f' : colors[c.i], 0.27);
      } else {
        const tail = point(origin, (age - 0.057) * vx, (age - 0.057) * vy, z - (vz - 24 * age) * 0.057);
        mesh.beam(p, tail, 0.031, i % 3 ? '#ffb339' : '#fff3c5', 1);
        if (i % 5 === 0) mesh.flare(p, 0.29, '#ff6822', 0.72);
      }
    }
  }

  function makeOrbitScene(renderer, kartBuffer) {
    const { gl, canvas } = renderer;
    const surfaces = orbitSurfaces(gl),
      backdrop = makeOrbitSky(gl),
      lights = orbitLights(gl);
    const kart = kartBuffer ? makeOrbitKart(gl, kartBuffer) : null;
    const dynamic = surfaces.mesh(true),
      chunks = new Map();
    const { dot, add, point, rotate } = orbitMath;
    let trackId = -1,
      at,
      rideAt;
    const marks = new Map();
    // Beide Hinterräder hinterlassen bei Schlupf zwei Spuren im
    // Weltkoordinatensystem. Beim Springen wird der Verlauf unterbrochen.
    function rubber(o) {
      const { c, frame } = o;
      let trail = marks.get(c.i);
      if (!trail || trail.id !== S.id || c.d < trail.d || c.d - trail.d > 9 || trail.path !== c.path) {
        trail = { id: S.id, path: c.path, d: c.d, points: [] };
        marks.set(c.i, trail);
      }
      const points = trail.points;
      if (c.j || c.phase || c.hop || c.w) {
        points.length = 0;
        return;
      }
      if (!points.length || c.d - trail.d > 0.43) {
        const slip = abs(Math.atan2(c.u, max(c.v, 6)) - c.yaw);
        const level =
          min(
            1,
            max(
              0,
              (slip - 0.06) * 5.4,
              abs(c.spin) * 0.38,
              film(c),
              c.slipTime * 0.96,
              c.slide ? 0.82 : 0,
              c.k & 4 ? 0.6 : 0,
            ),
          ) * ease((c.v - 5) / 10);
        if (!points.length && !level) return;
        const pair = [];
        for (const j of [-1, 1]) {
          for (const k of [-1, 1])
            pair.push(point(frame, j * (carGT ? 0.855 : 0.696) + k * 0.112, carGT ? -1.42 : -0.69, 0.046));
        }
        points.push({ level, pair });
        trail.d = c.d;
        if (points.length > 42) points.shift();
        if (!level && !points.some((p) => p.level)) points.length = 0;
      }
      for (let i = 1; i < points.length; i++) {
        const a = points[i - 1],
          b = points[i];
        if (!a.level) continue;
        const strength = a.level * min(1, i / 7);
        const ink = street ? '#0d1727' : strength > 0.6 ? '#202939' : strength > 0.24 ? '#293344' : '#343f50';
        for (const j of [0, 2]) dynamic.quad(a.pair[j], a.pair[j + 1], b.pair[j + 1], b.pair[j], ink, 0.17);
      }
    }
    function releaseTrack() {
      for (const tile of chunks.values()) tile.dispose();
      chunks.clear();
      trackId = -1;
    }
    function draw(follow, pose, t, a) {
      if (gl.isContextLost()) throw Error('WebGL 2 unterbrochen');
      const d = follow.d;
      if (trackId !== S.a) {
        releaseTrack();
        at = orbitRoute();
        rideAt = orbitMotion();
        trackId = S.a;
      }
      // Auch auf langsamen Geräten die 3D-Perspektive behalten.
      // Nur die Szene wird kleiner gerendert, Anzeigen bleiben scharf.
      const limit =
        renderer.software && detail < 3 ? [448, 560, 720][detail] : [768, 1280, 1680, 2048][detail];
      const pixels =
        renderer.software && detail < 3
          ? [130000, 200000, 350000][detail]
          : [290000, 568000, 1024000, 1640000][detail];
      const width = max(1, min(cv.width, limit, floor(Math.sqrt((pixels * W) / 720)))),
        height = max(1, Math.round((width * 720) / W));
      if (canvas.width !== width) canvas.width = width;
      if (canvas.height !== height) canvas.height = height;
      gl.viewport(0, 0, width, height);
      gl.clearColor(0, 0, 0, 1);
      gl.depthMask(true);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      const own = rideAt(at, follow, d, S.t, true);
      const view = orbitCamera(own, a);
      backdrop.draw(view, t);
      const index = floor(d / 64);
      // Ein Looping belegt 180 Streckenmeter, liegt räumlich aber
      // fast über seiner Einfahrt. Die ganze Schleife zusammen laden.
      const first = index - (sky && hasLoop(d) && partAt(d) > 450 ? 7 : 4);
      const last = index + (sky && hasLoop(d) && partAt(d) < 630 ? 7 : 4);
      for (const [id, tile] of chunks)
        if (id < first || id > last) {
          tile.dispose();
          chunks.delete(id);
        }
      surfaces.use(view);
      for (let id = first; id <= last; id++) {
        const mid = at(id * 64 + 32).p;
        const visible = dot(add(mid, view.eye, -1), view.forward) > -43;
        let tile = chunks.get(id);
        if (!tile) {
          tile = surfaces.mesh();
          orbitPavement(tile, at, id * 64, (id + 1) * 64, street);
          tile.upload();
          chunks.set(id, tile);
        }
        if (visible) tile.draw();
      }
      dynamic.clear();
      orbitCourseItems(dynamic, at, d, S.t, follow);
      const vehicles = [own];
      for (const q of S.c) {
        if (q.w) continue;
        if (q.vortex) {
          const meter = d + gap(follow, { d: q.vd });
          if (abs(meter - d) < 110) {
            const o = at(meter),
              x = q.vx + Math.sign(q.vx) * spread(meter);
            for (let i = 0; i < 24; i++) {
              const u = i * 0.35 + t * 5,
                r = 1.55 - i * 0.042;
              dynamic.beam(
                point(o, x + r * cos(u), r * sin(u), 0.15 + 0.1 * i),
                point(o, x + r * cos(u + 0.39), r * sin(u + 0.39), 0.25 + 0.1 * i),
                0.23,
                i % 2 ? '#fb73ff' : '#8f67ec',
                1,
              );
            }
          }
        }
        if (q.wave) {
          const meter = d + gap(follow, q) + min(48, (0.78 - q.wave) * 95);
          if (abs(meter - d) < 120) {
            const o = at(meter);
            for (const sign of [-1, 1])
              dynamic.box(o, sign * (6.3 + spread(meter)), 0, 0.32, 12.6, 0.44, 0.46, '#7dffff', 1);
          }
        }
        if (q.i === follow.i) continue;
        const c = pose(q),
          meter = d + gap(follow, c);
        if (abs(meter - d) < 157) vehicles.push(rideAt(at, c, meter, S.t, false));
      }
      if (personal && !follow.w) {
        const best = replay(S.t);
        if (best && abs(d - best.d) < 96 && abs(d - best.d) > 1.4) {
          const c = {
            ...S.c[0],
            ...best,
            i: 0,
            yaw: 0,
            slide: 0,
            rack: 0,
            roll: 0,
            damage: 0,
            hop: 0,
            axis: 0,
            k: 0,
            impact: 0,
            ringOut: 0,
            b: 0,
            phase: 0,
          };
          for (const k of panels) c[k] = 0;
          const o = at(best.d),
            base = { ...o, p: point(o, c.x + Math.sign(c.x) * spread(c.d), 0, 0) };
          const lift = c.j ? flyingHeight(c) : sky ? launchHeight(c.d) : 0;
          vehicles.push({ frame: { ...base, p: point(base, 0, 0, lift) }, base, c, lift, steer: 0 });
        }
      }
      // Bei engem Startfeld oder nach einem Stoß darf sich kein Wagen
      // zwischen Kamera und Fahrer schieben. Nur die Sichtbarkeit
      // anpassen, die Position und der Kontakt bleiben unverändert.
      for (const v of vehicles) {
        v.visibility = 1;
        if (!v.own) {
          const relative = add(own.frame.p, v.frame.p, -1);
          const ahead = dot(view.forward, relative);
          const lateral = abs(dot(view.right, relative));
          const depth = dot(view.forward, add(v.frame.p, view.eye, -1));
          if (!own.railSide && ahead > 1.35 && lateral < 2.46) {
            v.visibility = 1 - ease((ahead - 1.35) / 1.15) * ease((2.46 - lateral) / 1.3);
          }
          v.visibility *= ease((depth - 0.54) / 1.9);
        }
        if (v.railSide) {
          marks.delete(v.c.i);
          v.visibility *= 1 - ease((v.exitTime - 1.01) / 0.17);
          if (v.visibility > 0.5) orbitRailBurst(dynamic, v);
          continue;
        }
        if (v.visibility > 0.4 && !v.c.ghost && S.rocket?.victim === v.c.i) {
          const pointOnCar = point(v.frame, 0, -0.6, carGT ? 0.91 : 1.1);
          const delta = add(pointOnCar, view.eye, -1);
          const depth = dot(delta, view.forward);
          if (depth > 1.4 && depth < 68)
            projectPrank(
              ((1 + dot(delta, view.right) / (depth * view.tanH)) * W) / 2,
              (1 - dot(delta, view.up) / (depth * view.tanV)) * 360,
              ((carGT ? 2.35 : 1.95) * W) / (2 * depth * view.tanH),
            );
        }
        if (v.visibility < 0.025) continue;
        if (!v.c.ghost) {
          if (detail && effects) rubber(v);
          if (v.visibility > 0.56) orbitEffects(dynamic, v.frame, v.c, S.t, v.own);
        }
      }
      dynamic.upload();
      dynamic.draw();
      gl.bindVertexArray(null);
      const translucent = (o) => Number(!!(o.c.phase || o.c.ghost || o.visibility < 1));
      vehicles.sort((a, b) => translucent(a) - translucent(b));
      for (const vehicle of vehicles) {
        if (vehicle.visibility < 0.025) continue;
        orbitDriverDraw(scene, vehicle, view, t);
      }
      lights.draw(view, at, vehicles, dynamic.flares);
      g.drawImage(canvas, 0, 0, W, 720);
      // Namensschilder verbleiben oberhalb der Fahrzeuge.
      for (const v of vehicles) {
        if (v.own || v.c.ghost || v.railSide || v.visibility < 0.55) continue;
        const p = point(v.frame, 0, 0, carGT ? 2.05 : 2.55),
          r = add(p, view.eye, -1);
        const z = dot(r, view.forward);
        if (z < 4 || z > 48 || Math.hypot(...r) > 55) continue;
        const x = ((1 + dot(r, view.right) / (z * view.tanH)) * W) / 2,
          y = (1 - dot(r, view.up) / (z * view.tanV)) * 360;
        if (y < 94 || y > 530) continue;
        label(S.drivers?.[v.c.i] || String(v.c.i + 1), x, y, clip(285 / z, 13, 21), colors[v.c.i]);
      }
    }
    function dispose() {
      releaseTrack();
      backdrop.dispose();
      lights.dispose();
      surfaces.dispose();
      dynamic.dispose();
      kart?.dispose();
    }
    const scene = { renderer, kart, draw, dispose };
    return scene;
  }

  let orbitScene = null,
    kartBuffer = null,
    orbitFailed = false;
  function orbitEnabled() {
    return $('gfx').selectedIndex !== 1 && !!driver && !orbitFailed && (carGT || !!kartBuffer);
  }
  function showOrbit(follow, pose, t, a) {
    if (!orbitEnabled()) return false;
    try {
      if (!orbitScene) orbitScene = makeOrbitScene(driver, kartBuffer);
      orbitScene.draw(follow, pose, t, a);
      return true;
    } catch (error) {
      console.warn('3D-Ansicht', error);
      orbitFailed = driverSlow = true;
      return false;
    }
  }

  function loadDriverMesh(kart = false) {
    const file = $(kart ? 'orbitKartMesh' : 'gtMesh');
    if (!file)
      return fetch(kart ? '/assets/coast-fennec.bin' : '/assets/coast-808.bin').then((request) => {
        if (!request.ok) throw Error('GT-Modell fehlt');
        return request.arrayBuffer();
      });
    const raw = atob(file.textContent.trim()),
      bytes = new Uint8Array(raw.length);
    for (let i = 0; i < bytes.length; i++) bytes[i] = raw.charCodeAt(i);
    return bytes.buffer;
  }
  function setupDriver() {
    garageKart?.dispose();
    garageKart = null;
    orbitScene?.dispose();
    orbitScene = null;
    orbitFailed = false;
    stillDriver?.dispose();
    stillDriver = null;
    driver?.dispose();
    driver = null;
    kartBuffer = null;
    const mode = $('gfx').selectedIndex;
    const id = ++driverRequest;
    driverSlow = false;
    if (mode === 1) return;
    const start = async () => {
      try {
        const data = loadDriverMesh(),
          kart = carGT ? null : loadDriverMesh(true);
        const [mesh, second] = data instanceof ArrayBuffer ? [data, kart] : await Promise.all([data, kart]);
        if (id !== driverRequest) return;
        driver = makeDriverGL(mesh);
        driver.canvas.addEventListener('webglcontextlost', (event) => {
          if (id !== driverRequest) return;
          event.preventDefault();
          orbitFailed = driverSlow = true;
        });
        driver.canvas.addEventListener('webglcontextrestored', () => {
          if (id === driverRequest) setupDriver();
        });
        kartBuffer = second;
        if (driver && !inspection.hidden) drawInspection();
      } catch (error) {
        if (id === driverRequest) {
          orbitFailed = true;
          driver = null;
          console.warn('Grafikbeschleunigung', error);
        }
      }
    };
    void start();
  }
  function drawDriver(c, yaw, t) {
    if (!driver || driverSlow || !detail) return null;
    const lean = effects ? motion.load * 0.019 + motion.skid * 0.026 : 0;
    const pitch = effects
      ? clip(-motion.spring * 0.0023 + (c.j ? 0.065 * sin(-TAU * jumpFraction(c)) : 0), -0.095, 0.095)
      : 0;
    try {
      const result = driver.draw(
        yaw,
        pitch,
        lean,
        clip(motion.steering * 0.34 - motion.skid * 0.22, -0.49, 0.49),
        c.d,
        colors[c.i],
        !!(c.k & 4),
        t,
        c,
      );
      if (!result) driverSlow = true;
      return result;
    } catch {
      driverSlow = true;
      return null;
    }
  }

  // Die 36 Ansichten verwenden die orthographische Kamera des 808 GT.
  // Lichtband, Endrohre und Reifen bleiben im selben Koordinatensystem.
  function gtCar(c, index, own, t, size, mirror = false, render = null, heading = 0) {
    const angle = render ? heading : (views[index] * PI) / 180,
      ca = cos(angle),
      sa = sin(angle);
    const pitch = render ? PI * 0.05 : ((9 - 4 * max(0, (views[index] - 28) / 62)) * PI) / 180,
      cp = cos(pitch),
      sp = sin(pitch);
    const k = render ? 200 : 640 / max(3.2, 2.32 * ca + 4.4 * sa + 0.25);
    const ground = 240 + k * (0.62 * cp + 1.29 * sp * ca);
    const length = (157 - 58 * sa * sa) / k;
    g.scale(length, length);
    if (render) g.drawImage(render, -480, -ground - 45, 960, 570);
    else if (!live && index === 31 && hero.naturalWidth && colors[c.i] === factoryColors[0])
      g.drawImage(hero, -320, -ground, 640, 480);
    else if (colors[c.i] === factoryColors[0])
      g.drawImage(gt, (index % 6) * 640, floor(index / 6) * 480, 640, 480, -320, -ground, 640, 480);
    else g.drawImage(paintedView(colors[c.i], index, own && size >= 44), -320, -ground, 640, 480);
    if (size < 13 || ca < 0.08 || mirror) return;
    const brake = !!(c.k & 4),
      thrust = !c.z && (c.b || c.comet || c.surge || c.duck || c.pulse || c.hyper);
    function px(x, y) {
      return k * (x * ca + y * sa);
    }
    function py(x, y, z) {
      return 240 - ground + k * ((0.62 - z) * cp + sp * (x * sa - y * ca));
    }
    g.globalAlpha *= min(1, ca * 1.6);
    g.globalCompositeOperation = 'lighter';
    for (const j of [-1, 1]) {
      const dent = render ? dentDepth(j < 0 ? c.tailL : c.tailR) : 0;
      const x = j * (0.76 - 0.115 * dent),
        tailX = px(x, -2.182 + 0.29 * dent),
        tailY = py(x, -2.182 + 0.29 * dent, 0.7 - 0.13 * dent);
      const alpha = g.globalAlpha;
      if (dent) g.globalAlpha *= 1 - ease(dent * 1.6);
      if (effects && detail) {
        aura(brake ? '#ff1516ca' : '#ff13267a', tailX, tailY, k * 0.53, k * (brake ? 0.215 : 0.134));
        aura(brake ? '#ff2313be' : '#ff132949', tailX, tailY, k * 0.96, k * 0.021);
      }
      if (brake && dent < 0.29) {
        g.beginPath();
        for (const [r, z] of [
          [0, 0.616],
          [0.318, 0.616],
          [0.562, 0.68],
          [0.984, 0.735],
        ])
          g.lineTo(px(j * r, -2.182), py(j * r, -2.182, z));
        g.lineWidth = 0.022 * k;
        g.strokeStyle = '#ff7059';
        g.stroke();
      }
      if (dent) g.globalAlpha = alpha;
      if (thrust && effects) {
        const nozzle = j * (0.72 - 0.071 * dent);
        const x = px(nozzle, -2.18 + 0.244 * dent),
          y = py(nozzle, -2.18 + 0.244 * dent, 0.265 + 0.072 * dent);
        const power = 0.8 + 0.15 * sin(t * 62 + j) + 0.11 * cos(t * 33 + j);
        g.save();
        g.translate(x, y);
        g.scale(k, k);
        g.rotate(Math.atan2(sa - j * 0.05, sp * ca + 0.18));
        aura('#105cffcf', 0, 0.24, 0.205, 0.66 * power);
        poly(
          grad(0, 1.09 * power, '#30c2ffec', '#394dff8d', '#ff4e0000'),
          -0.072,
          0,
          0.072,
          0,
          0.108,
          0.3,
          0,
          1.13 * power,
          -0.113,
          0.36,
        );
        poly('#a5f9ffeb', -0.06, -0.015, 0.06, -0.015, 0, 0.46 * power);
        glow(0, 0, 0.127, '#d0fffffc');
        g.restore();
      }
    }
    if (brake) {
      const dent = render ? (dentDepth(c.tailL) + dentDepth(c.tailR)) * 0.5 : 0;
      const x = px(0, -2.114 + 0.17 * dent),
        y = py(0, -2.114 + 0.17 * dent, 0.832 - 0.036 * dent);
      rect('#ff2e20', x - k * 0.21 * ca, y - 0.011 * k, k * 0.42 * ca, k * 0.022);
      aura('#ff0b21c1', x, y, k * 0.39, k * 0.14);
    }
  }
  function gtPool(c, yaw, own, t, size) {
    if (!gt.naturalWidth) return;
    let index = min(28, Math.round((abs(yaw) * 180) / PI));
    while (index >= 28 && index < views.length - 1 && (360 * abs(yaw)) / PI > views[index] + views[index + 1])
      index++;
    g.save();
    g.scale(yaw < 0 ? -1 : 1, -0.68);
    g.globalAlpha *= live ? 0.19 : 0.29;
    gtCar(c, index, own, t, size, true);
    g.restore();
  }
  // Die Ersatzgrafik und die Gegner verwenden drei lokal schattierte
  // Blechformen. Lichtkante und Lackabrieb entstehen einmal je Form.
  function panelTexture(end) {
    const lamp = end < 0;
    g.translate(66, 40);
    glow(-4, 0, 62, '#00132cce', 0.56);
    const fold = grad(-28, 52, '#07193100', '#06152663', '#11365486', '#dcfaff70', '#90d6ff00');
    poly(fold, -63, -6, -43, -23, -10, -31, 12, -18, 44, -25, 60, -1, 42, 7, 29, 29, -11, 16, -41, 22);
    poly('#071221a8', -62, -6, -19, -12, 15, 0, 43, -10, 21, 8, -13, 2);
    poly('#e9fcffbf', -55, 16, -23, 4, -6, 7, 12, 5, -14, 13, -27, 9);
    poly('#c4eaff9d', 13, 4, 46, -12, 59, -22, 43, -6);
    poly('#030f2ab3', -41, 22, -13, 12, 21, 15, 41, 6, 21, 19);
    if (lamp) {
      // Gesplittertes Rücklicht mit einzelnen reflektierenden Bruchkanten.
      poly(
        '#120f1de3',
        -43,
        -14,
        -23,
        -22,
        -11,
        -18,
        5,
        -29,
        16,
        -20,
        51,
        -25,
        45,
        -13,
        17,
        -8,
        6,
        1,
        -26,
        -9,
      );
      poly('#8b111ddf', -29, -15, -9, -18, 2, -9, 15, -17, 36, -21, 5, -4);
      poly('#ff8e78de', -40, -14, -9, -19, 2, -9, -12, -16);
      poly('#ffe8d5df', 6, -25, 13, -18, 44, -24, 16, -15);
      poly('#11172bdf', 24, -37, 15, -17, -12, 4, -3, -7, 11, -17);
      poly('#faf8eeee', 15, -17, -12, 4, -2, -1);
    }
    for (let i = 0; i < 18; i++) {
      const x = rand(73 + i) * 84 - 55,
        y = (rand(i + 41) - 0.5) * 31 + (lamp ? 8 : 0),
        w = 4 + 32 * rand(33 + i),
        h = w * (lamp ? -0.39 : end ? 0.28 : -0.11);
      poly('#071326cc', x, y, x + w * 0.42, y + h * 0.37 - 2, x + w, y + h, x + w * 0.56, y + h * 0.59 + 2);
      poly(i % 3 ? '#f3f5fada' : '#94c8debf', x - 2, y + 2, x + w * 0.44, y + h * 0.36, x + w, y + h);
    }
  }
  function panelScuff(end, loss, x, y, width, height, skew, visibility) {
    if (!loss || visibility <= 0) return;
    const depth = 1 - exp(-loss * 0.088);
    const grow = 0.62 + 0.38 * depth;
    g.save();
    g.globalAlpha *= visibility * depth;
    g.translate(x, y);
    g.transform(width * grow, skew * grow, 0, height * grow, 0, 0);
    layer('panel' + end, 132, 80, -1, -1, 2, 2, () => panelTexture(end));
    g.restore();
  }

  // Gleichbleibender Startpunkt für den ganzen Stoß, auch wenn sich das
  // Auto danach dreht. Ein Eintrag je Startplatz, keine Teilchensimulation.
  const impacts = [];
  function collisionBurst(c, t, sign, x, y, power, hit, rich, trail) {
    const seed = (trail ? 310 : 43 * (c.hitSeq || 0)) + c.i * 71 + sign * 131;
    const speed = clip(c.v / 47, 0, 1);
    const opacity = g.globalAlpha;
    const flash = power * (trail ? 0.56 : hit ** 3);
    g.globalAlpha = opacity * flash;
    aura('#ff6928f5', x, y, 74, 53);
    aura('#fff9ddff', x, y, 34, 16);
    if (rich) aura('#ffb14ea8', x, y, 108, 4);
    const count = Math.ceil((rich ? (trail ? 19 : 27) : 8) * (0.24 + 0.76 * power));
    for (let i = 0; i < count; i++) {
      const n = seed + i * 11;
      const age = trail ? mod(t * (3.4 + rand(n) * 2) + rand(n + 1), 1) : 1 - hit;
      const shard = !trail && power > 0.46 && i % 3 === 1;
      const life = shard ? 1 : 0.55 + rand(n + 2) * 0.45;
      if (age >= life) continue;
      const strength = 0.4 + power * 0.73;
      const dx = sign * (trail ? 14 + rand(n + 3) * 74 : 48 + rand(n + 3) * 241) * strength;
      const dy = trail ? 74 + speed * (105 + rand(n + 4) * 172) : (37 + 141 * rand(n + 4)) * speed;
      // Fallhöhe und Rückprall in der Bildebene. Die Spur endet immer am
      // Funken. Beim Aufsetzen wird sie auf den neuen Flugabschnitt gekürzt.
      const lift = trail ? 41 * rand(n + 5) : (rand(n + 5) * 227 - 79) * strength;
      const height = trail ? 20 : 44;
      const gravity = 126;
      const drop = Math.sqrt(lift * lift + 4 * gravity * height);
      const bounce = (lift + drop) / (2 * gravity);
      const h = max(0, age - bounce);
      const v = h ? drop * 0.39 : lift;
      const u = h || age;
      const ground = y + height + dy * age;
      const px = x + age * dx;
      const py = ground - max(0, (h ? 0 : height) + u * (v - gravity * u));
      const k = (0.95 + 1.9 * rand(n + 6)) * strength;
      g.globalAlpha = opacity * min(1, (life - age) * 3.4) * (0.48 + 0.52 * power);
      if (shard) {
        g.globalAlpha *= min(1, age * 16);
        const a = sign * age * (13 + rand(n + 7) * 15) + i;
        const r = (5 + rand(n + 8) * 9) * strength;
        const material =
          i % 4 === 0
            ? colors[c.i]
            : i % 4 === 1 && c.hitEnd === -1 && c.hitKind === 2
              ? '#ed3233'
              : '#1c273b';
        if (rich) oval('#0a122b6b', px, ground, r, 1.8);
        g.save();
        g.translate(px, py);
        g.rotate(a);
        g.scale(r, r * (0.18 + 0.82 * abs(sin(i + age * 17))));
        poly(material, -1, -0.24, 0.5, -0.61, 1, 0.08, -0.34, 0.65);
        poly('#020616ad', -1, -0.24, 1, 0.08, -0.34, 0.65);
        poly('#f4f9ffed', -1, -0.24, 0.5, -0.61, 1, 0.08, 0.32, -0.31);
        g.restore();
      } else {
        const tail = min(u, 0.073 + rand(n + 7) * 0.15);
        const ty = py === ground ? py - tail * dy : py - tail * (dy - v + gravity * (2 * u - tail));
        const tx = px - dx * tail;
        // Senkrecht zur Flugrichtung aufspannen, auch bei waagrechten Funken.
        const a = Math.atan2(py - ty, px - tx);
        const ox = k * sin(a),
          oy = k * cos(a);
        poly(age / life > 0.58 ? '#ff6e26' : '#ffbe52', px - ox, py + oy, tx, ty, px + ox, py - oy);
        if (rich && i % 2) aura('#ff7419be', px, py, 4 * k, 4 * k);
        oval('#ffffde', px, py, k * 0.76);
      }
    }
    g.globalAlpha = opacity;
  }

  function damageFX(c, yaw, t, size, own, carGT, still = false) {
    if (c.ghost || size < 13 || (!c.damage && !c.impact && !c.scrape) || abs(yaw) > 1.02) return;
    const wear = clip((c.damage || 0) / 100, 0, 1);
    const hit = clip((c.impact || 0) / 0.35, 0, 1);
    const scrape = clip(c.scrape || 0, 0, 1);
    const force = clip(c.hitPower ?? 0.55, 0, 1);
    const struck = Math.sign(c.hitSide || 0);
    const front = c.hitEnd === 1;
    const gl = carGT && own && c.i === me && driver && !driverSlow && detail && live && size > 24;
    let angle = yaw;
    if (!gl) {
      const degrees = (abs(yaw) * 180) / PI;
      let i = min(28, Math.round(degrees));
      if (!own && degrees <= 28) i = 4 * Math.round(i / 4);
      while (i >= 28 && i < views.length - 1 && 2 * degrees > views[i] + views[i + 1]) i++;
      angle = (Math.sign(yaw) * views[i] * PI) / 180;
    }
    const sa = sin(angle),
      ca = cos(angle);
    const scale = carGT ? 1 - (58 / 157) * sa * sa : 1;
    const lean = gl && effects ? motion.load * 0.019 + motion.skid * 0.026 : 0;
    const pitch =
      gl && effects
        ? clip(-motion.spring * 0.0023 + (c.j ? 0.065 * sin(-TAU * jumpFraction(c)) : 0), -0.095, 0.095)
        : 0;
    const length = carGT ? 342 : 173;
    const alpha = clip((ca - 0.54) * 3, 0, 1);
    // Das 3D-Modell besitzt eigene Dellen im Material. Die Bildansichten
    // erhalten die Spuren separat je Blech, unabhängig vom letzten Treffer.
    if (!gl && wear && size > 19) {
      const sp = carGT ? sin(((9 - 4 * max(0, (abs(angle) - 0.49) / 1.08)) * PI) / 180) : 0.191;
      g.save();
      g.scale(scale, scale);
      for (const side of [-1, 1]) {
        const tail = side < 0 ? c.tailL : c.tailR,
          door = side < 0 ? c.doorL : c.doorR,
          nose = side < 0 ? c.noseL : c.noseR;
        const x = side * (carGT ? 104 : 48);
        panelScuff(
          -1,
          tail,
          x * ca - length * sa,
          (carGT ? -68 : -46) + x * sa * sp + (carGT ? 137 * sp : 14) * (ca - 1),
          side * ca * (carGT ? 48 : 28),
          carGT ? 35 : 19,
          side * sa * sp * (carGT ? 48 : 28),
          alpha,
        );
        const visible = ease((sa * side - 0.12) / 0.22);
        if (!visible) continue;
        if (carGT) {
          const at = (d, z) => 157 * (-z + sp * (side * sa - (1.29 + d) * ca));
          panelScuff(0, door, 154 * side * ca, at(0, 0.46), 111 * sa, 30, -111 * ca * sp, visible);
          panelScuff(
            1,
            nose,
            144 * side * ca + 193 * sa,
            at(1.23, 0.676),
            54 * sa,
            10,
            -36 * ca * sp,
            visible,
          );
        } else {
          panelScuff(0, door, 97 * side * ca, -67 + side * 16 * sa, 52 * sa, 7, 10 * ca, visible);
          panelScuff(1, nose, 84 * side * ca + 86 * sa, -66 + side * 15 * sa, 32 * sa, 10, -6 * ca, visible);
        }
      }
      g.restore();
    }
    if (still || !effects || (!hit && !scrape && wear <= 0.47)) return;
    g.save();
    g.globalAlpha *= alpha;
    g.translate(-length * sa * scale, scale * ((carGT ? 22 : 31) * (ca - 1) + length * pitch));
    g.transform(ca * scale, scale * ((carGT ? 0.156 : 0.191) * sa + lean), 0, scale, 0, 0);
    const heat = ease((wear - 0.47) / 0.5);
    if (heat) {
      const exhaust = carGT ? 111 : 32;
      const density = own && detail && effects === 2 ? 12 : 4;
      const opacity = g.globalAlpha;
      const dark = heat > 0.43;
      // Aus wenigen weichen Teilwolken entsteht ein wiederverwendbarer Rauchwirbel.
      function plume() {
        g.translate(72, 72);
        for (let k = 0; k < 12; k++) {
          const x = (rand(k + 1) - 0.5) * 56,
            y = (rand(k + 7) - 0.5) * 54;
          const radius = 23 + rand(k + 6) * 20;
          glow(x, y, radius, dark ? '#101926cf' : '#d6ecff9c');
          glow(x - 3, y - radius * 0.24, radius * 0.83, dark ? '#6572829f' : '#f1ffffb0');
          if (!(k % 3)) glow(x - 10, y - radius * 0.42, radius * 0.55, dark ? '#c5d5ea8f' : '#ffffff84');
        }
      }
      const fast = clip(c.v / 42, 0, 1);
      for (let i = 0; i < density; i++) {
        const age = mod(t * 1.21 + i / density + c.i * 0.16, 1);
        const side = i % 2 ? 1 : -1,
          phase = i * 11.2 + t * 4.7;
        const smokeFront = carGT && (side > 0 ? c.noseR > c.tailR : c.noseL > c.tailL);
        const origin = smokeFront ? (270 * sa + side * 115) / ca : side * exhaust;
        const x = origin + age * (side * (carGT ? 92 : 138) + sin(phase) * 24 - sa * 67);
        const y =
          (smokeFront ? -160 : -19) - age * (161 - fast * 41 + 31 * sin(i * 8)) + age * age * 26 * fast;
        const r = (12 + age * 44) * (0.79 + 0.3 * heat);
        g.globalAlpha = opacity * 0.86 * min(1, heat * 5) * (0.22 + 0.56 * heat) * sin(PI * age);
        if (detail) {
          g.save();
          g.translate(x, y);
          g.rotate(0.68 * sin(phase));
          layer(
            dark ? 'smoke-dark' : 'smoke-steam',
            144,
            144,
            -r * 1.23,
            -r * 1.18,
            r * 2.46,
            r * 2.36,
            plume,
          );
          g.restore();
        } else aura(dark ? '#10192bef' : '#d4e6ffcc', x, y, r * 1.29, r * 1.17);
      }
    }
    g.restore();
    if (c.j || (!hit && !scrape) || (!own && size < 22)) return;

    const rich = own && detail && effects === 2;
    if (hit) {
      let origin = impacts[c.i];
      if (!origin || origin.id !== S.id || origin.seq !== c.hitSeq || hit > origin.hit) {
        origin = impacts[c.i] = { id: S.id, seq: c.hitSeq, hit, sa, ca, scale, x: c.x };
      }
      origin.hit = hit;
      const flank = c.hitEnd === 0;
      const depth = front ? 0.75 : flank ? -0.13 : -1;
      const offset = carGT ? (flank || front ? 163 : struck ? 117 : 65) : flank || front ? 132 : 58;
      const recoil = clip((origin.x - c.x) * 56, -115, 115);
      for (const sign of [-1, 1]) {
        if (struck && struck !== sign) continue;
        const reach = (front || flank) && sign * origin.sa < 0 ? -0.79 : depth;
        const x = (length * origin.sa * reach + sign * offset * origin.ca) * origin.scale + recoil;
        const y =
          ((front ? (carGT ? -133 : -92) : flank ? -71 : -55) + offset * sign * origin.sa * 0.16) *
          origin.scale;
        collisionBurst(c, t, sign, x, y, force, hit, rich, false);
      }
    }
    if (scrape) {
      // An einer Mitteltrennung reibt die innenliegende Fahrzeugseite.
      const inside = c.path && abs(c.x) < (roadEdge + divider(c.d)) * 0.5;
      const sign = inside ? -c.path : Math.sign(c.x) || struck || 1;
      const x = (sign * (carGT ? 164 : 146) * ca - length * sa * 0.86) * scale;
      const y = (-34 + sign * sa * 27) * scale;
      collisionBurst(c, t, sign, x, y, scrape, 0, rich, true);
    }
  }

  function roadSpray(c, t, size, own) {
    if (!effects || c.ghost || c.j || c.w || size < 18 || c.v < 12) return;
    const mix = clip((c.v - 12) / 39, 0, 1),
      slip = c.r > 0.09;
    g.save();
    g.globalAlpha *= mix;
    for (const j of [-1, 1]) {
      const from = j * 139 - 1.6 * c.u;
      aura(slip ? '#afe7ff83' : '#94dbff49', from + j * 31, 37, 54, 106);
      if (!detail || !own) continue;
      const count = effects === 2 ? 32 : 16;
      g.beginPath();
      for (let i = 0; i < count; i++) {
        const seed = i + j * 83;
        const f = mod(t * (1.6 + rand(seed) * 2) + rand(seed + 45), 1);
        const v = f * f;
        const x = from + j * (rand(seed + 8) * 48 - 23 + v * 144) - c.u * v * 7;
        const y = 2 + f * (54 + rand(seed + 34) * 166) - sin(PI * f) * (slip ? 84 : 54) * rand(seed + 98);
        g.moveTo(x, y);
        g.lineTo(x + (j * 13 - c.u) * v, y + 4 + v * 13);
      }
      g.lineWidth = 1.6;
      g.strokeStyle = slip ? (c.r > 1 ? '#ffdb9be8' : '#aafaffba') : '#c2edff68';
      g.stroke();
    }
    g.restore();
  }

  const fennec = $('apexKart'),
    views = [...Array.from({ length: 29 }, (_, i) => i), 32, 36, 40, 48, 55, 70, 90],
    skins = new Map();
  function paintedView(color, index, full) {
    const key = (carGT ? 'gt' : 'kart') + color + '/' + index + (full ? 'H' : 'L');
    let tile = skins.get(key);
    if (tile) {
      skins.delete(key);
      skins.set(key, tile);
      return tile;
    }
    tile = document.createElement('canvas');
    const w = (tile.width = full ? 640 : 240),
      h = (tile.height = full ? 480 : 180);
    const ctx = tile.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(
      carGT && gt.naturalWidth ? gt : fennec,
      (index % 6) * 640,
      floor(index / 6) * 480,
      640,
      480,
      0,
      0,
      w,
      h,
    );
    const raster = ctx.getImageData(0, 0, w, h),
      bytes = raster.data;
    const tint = Number.parseInt(color.slice(1), 16);
    const red = (tint >> 16) / 255,
      green = ((tint >> 8) & 255) / 255,
      blue = (tint & 255) / 255;
    for (let i = 0; i < bytes.length; i += 4) {
      const r = bytes[i],
        a = bytes[i + 1],
        b = bytes[i + 2],
        v = b - r;
      if (v < 10 || a < r + v * 0.5 || a > b + 10) continue;
      const k = min(1, (a - r - v * 0.5) / 22, (v - 10) / 18);
      const shade = r * 0.89,
        tintValue = b - shade;
      bytes[i] += k * (shade + red * tintValue - r);
      bytes[i + 1] += k * (shade + green * tintValue - a);
      bytes[i + 2] += k * (shade + blue * tintValue - b);
    }
    ctx.putImageData(raster, 0, 0);
    if (skins.size >= 48) skins.delete(skins.keys().next().value);
    skins.set(key, tile);
    return tile;
  }
  function fennecKart(c, yaw, own, t, size, light) {
    if (!(carGT ? gt : fennec).naturalWidth) return false;
    const degrees = min(90, (abs(yaw) * 180) / PI);
    let index = min(28, Math.round(degrees));
    if (!own && degrees <= 28) index = 4 * Math.round(index / 4);
    while (index >= 28 && index < views.length - 1 && 2 * degrees > views[index] + views[index + 1]) index++;
    const ground = 436 - 10 * ease((degrees - 28) / 62),
      k = 0.656;
    const scale = own && size >= 44;
    const angle = (views[index] * PI) / 180;
    g.save();
    if (carGT && live && own && c.i === me && !c.ghost && abs(yaw) < 1.02 && light) {
      const model = drawDriver(c, yaw, t);
      if (model) {
        gtCar(c, index, own, t, size, false, model, yaw);
        g.restore();
        return true;
      }
    }
    if (own && live && !c.ghost && c.i === me) {
      if (degrees > 1.5) motion.mirror = yaw < 0;
      if (motion.mirror) g.scale(-1, 1);
    } else if (yaw < 0) g.scale(-1, 1);
    if (carGT) {
      gtCar(c, index, own, t, size);
      g.restore();
      return true;
    }
    g.scale(k, k);
    if (colors[c.i] === factoryColors[0])
      g.drawImage(fennec, (index % 6) * 640, floor(index / 6) * 480, 640, 480, -320, -ground, 640, 480);
    else g.drawImage(paintedView(colors[c.i], index, scale), -320, -ground, 640, 480);
    if (light && size > 40 && degrees < 32) {
      if (effects && detail) {
        const x = 41 * sin(angle) + 34 * light.glance - 31;
        aura('#ffffffa2', x, 98 - ground + x * x * 0.002, 28, 14);
      }
      for (const j of [-1, 1]) {
        const px = j * 74 * cos(angle) - 220 * sin(angle),
          py = 354 - ground + j * 18 * sin(angle);
        aura(c.k & 4 ? '#ff1338de' : '#ff143667', px, py, c.k & 4 ? 95 : 60, 35);
      }
    }
    if (c.duck) {
      g.save();
      g.translate(-3 - 9 * sin(angle), 145 - ground);
      g.scale(1.3, 1.3);
      duckHelmet(c, t, size, angle);
      g.restore();
    }
    if (size > 13 && !c.z && (c.b || c.comet || c.duck || c.surge || c.pulse || c.v > 58)) {
      const hot = c.hyper || c.pulse || c.v > 58;
      const pitch = ((11 - 6 * max(0, (views[index] - 28) / 62)) * PI) / 180;
      for (const j of [-1, 1]) {
        if (degrees > 55 && j === 1) continue;
        const u = 128 * (j * 0.37 * cos(angle) - 2.06 * sin(angle));
        const v =
          240 +
          128 * (0.906 * cos(pitch) + sin(pitch) * (j * 0.37 * sin(angle) + 2.06 * cos(angle))) -
          ground;
        const len = (hot ? 208 : 125) + (effects ? 18 * sin(t * 31 + j) : 0);
        g.save();
        g.translate(u, v);
        g.rotate(Math.atan2(sin(angle), 0.46 * cos(angle)));
        if (effects) aura(hot ? '#32e5ffbd' : '#ff6514c8', 0, 13, 50, 84);
        poly(hot ? '#006cffab' : '#ff5619b0', -17, 0, 17, 0, 24, len * 0.4, 0, len, -24, len * 0.4);
        poly(hot ? '#46faff' : '#ffb826', -14, 0, 14, 0, 0, len * 0.78);
        poly('#fffff4', -9, 0, 9, 0, 0, len * 0.56);
        oval('#ffffef', 0, 0, 11, 13);
        g.restore();
      }
    }
    g.restore();
    return true;
  }

  // Bildmaßstab am Reifenaufstandspunkt. Die Projektion von Rampe,
  // Sprunghöhe, Gegnern und Fahrbahn bleibt unabhängig von der Karosserie.
  const vehicleScale = 0.84;
  function kart(c, x, y, s, own, t, orbit = 0) {
    if (c.ringOut && !c.ghost) {
      const age = 1.5 - c.ringOut;
      if (age > 1.1) return;
      g.save();
      if (effects) {
        g.globalAlpha *= 1 - ease((age - 0.76) / 0.34);
        g.translate(c.ramSide * age * 6 * s, -s * age * (9.8 - 11.4 * age));
        g.translate(x, y);
        g.rotate(c.ramSide * age * 5.66);
        g.translate(-x, -y);
      }
      kart({ ...c, ringOut: 0 }, x, y, s, own, t, orbit);
      g.restore();
      return;
    }
    const col = colors[c.i],
      lift = (kartLift(c) + (effects ? 0.26 * driftHeight(c) : 0)) / vehicleScale;
    g.save();
    g.translate(x, y - (sky && !c.j ? launchHeight(c.d) * s * 0.43 : 0));
    s *= vehicleScale;
    g.scale(s / 100, s / 100);
    if (!c.ghost && S.rocket?.victim === c.i) projectPrank(0, -100 * lift - 91, 274);
    const light = own && !c.ghost && s > 24 ? kartLight(c) : null;
    if (street && effects && detail && !lift && s > 34 && !c.ghost)
      gtPool(c, light ? motion.yaw : c.u * 0.018, own, t, s);
    if (light) kartGround(c, lift, light);
    else {
      const shadow = 1 - lift * 0.11;
      if (effects && s > 35 && !c.ghost) aura(col + '82', 0, 0, 167 * shadow, 36 * shadow);
      oval('#050a2255', 16, -15, 153 * shadow, 42 * shadow);
      oval('#03092173', 0, -10, 125 * shadow, 25 * shadow);
    }
    if (street && !c.slide && !c.flare) roadSpray(c, t, s, own);
    else wake(c, t, s, own);
    rainbowWake(c, t, own, s);
    if (!street && c.surge && !c.z && !c.j && effects && s > 18) waveCrest(c, t, own);
    if (effects && live && own && !c.ghost && c.i === me && !c.w) bursts(c);
    if (!carGT && !c.duck && !c.comet && !c.z && (c.b || c.r > 0.42)) {
      for (let j of [-1, 1]) {
        const v = c.b ? 190 : 70;
        poly(c.b ? '#ff923e68' : '#47e6ff62', j * 31, -9, j * 66, -9, j * 166, v * 1.7, j * 97, v * 1.7);
        if (effects && s > 28)
          for (let i = 0; i < 11; i++) {
            const k = mod(t * 2.4 + rand(i), 1),
              u = j * (98 + k * 66),
              l = k * 102;
            poly(c.r > 0.99 ? '#ffcc33' : '#a0fbff', u, l, u + j * 4, l - 9, u + j * 13, l + 8);
          }
      }
    }
    const local = live && own && !c.ghost && c.i === me;
    const slide = c.dash ? c.dir * sin((PI * c.dash) / dashTime) : 0;
    const drift = local ? motion.skid : c.slide || 0;
    const bounce = effects && local ? clip(motion.spring, -8, 10) : 0;
    const airborne = lift ? sin(jumpFraction(c) * TAU) : 0;
    const pivot = c.roll && c.j ? (carGT ? 102 : 130) : 65;
    g.translate(-12 * drift, -lift * 100 - pivot - abs(slide) * 10);
    const trick = effects && c.roll && c.j > 0 ? c.dir * TAU * ease(1 - c.j / c.roll) : 0;
    const flip = carGT ? 0.11 * sin(trick) : trick;
    if (!carGT && flip && local && effects === 2 && detail) trickTrail(c, flip);
    const load = local && effects ? motion.load : 0;
    g.rotate(
      flip +
        c.u * (carGT ? 0.0008 : 0.002) +
        slide * (carGT ? 0.062 : 0.094) -
        drift * (carGT ? 0.047 : 0.078) -
        load * 0.021,
    );
    g.translate(0, pivot);
    if (effects && (bounce || lift)) g.scale(1 + bounce * 0.0012, 1 - bounce * 0.006 + airborne * 0.034);
    kartEffects(c, t, s > 23);
    if (c.phase) g.globalAlpha *= 0.64;
    const lean = local ? motion.lean : clip(c.u / 13, -1, 1);
    const a = local
      ? motion.yaw
      : clip((c.yaw || 0) + (S.sport ? 0 : c.u * 0.018) + drift * 0.2 + slide * 0.18, -1, 1);
    const heading = a + orbit + (carGT ? 0.39 * sin(trick) : 0);
    if (!fennecKart(c, heading, own, t, s, light)) {
      if (!own && !c.duck && s < 32) distantKart(c.i);
      else machine(c, a, lean, own && !c.ghost ? 2 : 1, t, s, light);
      if ((c.b || c.comet || c.duck || c.surge) && !c.z) boostTails(c, a, t);
    }
    damageFX(c, heading, t, s, own, carGT);
    if (c.h) ring('#cdffffa6', 0, -80, 166, 148, 4, 0.32, 1.35);
    if (c.magnet) ring('#ffb3ce', 0, -67, 168, 40, 4, 0.08, 2.75, -0.29);
    if (c.phase) ring('#e5d2ff', 0, -64, 152, 23, 4, 0.18, 2.72);
    if (!own && s > 19) {
      const who = peer && S.drivers?.[c.i];
      const size = who ? min(48, max(28, 1400 / s)) : max(48, 1300 / s);
      label(who || c.i + 1, 0, c.duck ? -324 : carGT ? -246 : -289, size, col);
    }
    g.restore();
  }
  // Kamera, Spuren und Partikel werden lokal aus dem Rennzustand abgeleitet.
  // Für die Netzspieler müssen nur das Manöver und seine Restzeit übertragen werden.
  const motion = { id: -1, pass: 0, celebration: 0 };
  const driftHue = (c) => driftColors[driftStage(c.r)];
  // Eine kurze Rückmeldung pro Aufprall. Auch ohne Aktuator bleiben
  // Eingabe und Rennzustand unabhängig von der Anzeige.
  function feedback(power, length) {
    if (!navigator.vibrate || vibrations.value === 'off' || bench || document.hidden || !live || S.pause)
      return;
    try {
      navigator.vibrate(Math.round(clip(length * power * 0.25, 8, 38)));
    } catch {}
  }
  function updateMotion(c, dt, rank) {
    const m = motion;
    if (S.id !== m.id || m.driver !== me || S.t < m.t || S.t - m.t > 0.6) {
      Object.assign(m, {
        id: S.id,
        driver: me,
        t: S.t,
        j: c.j,
        cool: c.cool,
        rank,
        pass: 0,
        count: 0,
        land: 0,
        kick: 0,
        grab: 0,
        hit: 0,
        leap: 0,
        tilt: 0,
        dash: 0,
        skid: 0,
        lean: 0,
        yaw: 0,
        mirror: false,
        steering: 0,
        spring: 0,
        rebound: 0,
        velocity: c.v,
        sideSpeed: c.u,
        hitSeq: c.hitSeq,
        pitch: 0,
        speedLens: 0,
        trail: Array.from({ length: 8 }, () => []),
        load: 0,
        bigJump: false,
        z: c.z,
        hasBoost: 0,
        stock: 0,
      });
    }
    if (S.pause) return;
    for (const key of ['land', 'kick', 'grab', 'pass', 'hit', 'leap', 'dash']) m[key] = max(0, m[key] - dt);
    const turbo = !c.z && (c.hyper ? 4 : c.comet ? 3 : c.duck ? 2 : c.b || c.surge ? 1 : 0);
    const stock = (c.e ? 1 : 0) + (c.reserve ? 1 : 0);
    if (S.t > 0 && !c.w) {
      const hit = c.impact && c.hitSeq !== m.hitSeq;
      if (hit) feedback(c.hitPower, Math.round(65 + 145 * c.hitPower));
      else if (m.j > 0 && !c.j) feedback(m.bigJump ? 0.52 : 0.31, 90);
      if (m.j > 0 && !c.j) m.land = 0.44;
      if (c.j > m.j + 0.35) m.leap = 0.41;
      if (c.z > m.z + 0.3 || hit) m.hit = 0.44;
      if (turbo > m.hasBoost) m.kick = 0.47;
      if (c.cool > 2.28 && m.cool < 1) m.dash = 0.42;
      if (stock > m.stock && S.t > 1) {
        m.grab = 0.52;
        m.tint = tones[c.reserve || c.e];
      }
      if (rank < m.rank && S.t > 1.8) {
        m.count = (m.pass ? m.count : 0) + m.rank - rank;
        m.pass = 1.1;
      } else if (rank > m.rank) m.pass = 0;
    }
    // Gedämpfte Feder. Die Höhe der Räder bleibt beim Einfedern auf der Straße.
    // Anregung durch Aufsetzen, Lastwechsel, Randstreifen und Seitenkräfte.
    const ground = !c.j && !c.w;
    const acceleration = clip((c.v - m.velocity) / max(dt, 0.001), -48, 48);
    // Abbremsen und Lastwechsel verändern die Blickhöhe gedämpft.
    m.pitch += ((ground ? clip(-acceleration / 16, -0.68, 1) : 0) - m.pitch) * (1 - exp(-dt * 7));
    m.speedLens += (ease((c.v - 9) / 61) - m.speedLens) * (1 - exp(-dt * 3.7));
    const corner = clip(
      ((c.u - m.sideSpeed) / max(dt, 0.001)) * 0.005 + curve(c.d) * min(c.v, 44) ** 2 * 0.016,
      -1,
      1,
    );
    const rough = ground && abs(c.x) > shoulderEdge && !c.phase ? min(1, c.v / 26) : 0;
    const signal = ground ? clip(-acceleration * 0.055, -2, 2.6) + rough * 2.4 * sin(c.d * 1.43) : 0;
    if (m.j > 0 && ground) m.rebound += m.bigJump ? 360 : 251;
    if (ground && abs(c.x) > roadEdge - 0.5 && abs(m.sideSpeed - c.u) > 6) m.rebound += 84;
    let time = dt;
    while (time > 0) {
      const step = min(time, 1 / 120);
      m.rebound += ((signal - m.spring) * 630 - m.rebound * 24) * step;
      m.spring += m.rebound * step;
      time -= step;
    }
    m.velocity = c.v;
    m.sideSpeed = c.u;
    if (c.j) m.bigJump = airtime(c) > 1;
    m.load += ((ground ? corner : 0) - m.load) * (1 - exp(-dt * 12));
    const slip = c.slide ? c.slide * (0.78 + 0.22 * c.slide * c.axis) : 0;
    m.skid += (slip - m.skid) * (1 - exp(-dt * 10));
    const bend = clip(curve(c.d + 6) * min(c.v, 46) * 0.9, -1, 1);
    const roll = c.dash ? c.dir * sin((PI * c.dash) / dashTime) : 0;
    const targetLean = clip((c.axis || 0) * 0.5 + bend * 0.36 + m.skid * 0.39 + roll * 0.66, -1, 1);
    m.lean += ((effects ? targetLean : 0) - m.lean) * (1 - exp(-dt * 11));
    m.steering += ((c.axis || 0) - m.steering) * (1 - exp(-dt * 31));
    const targetYaw = clip(
      c.yaw +
        (S.sport ? 0 : Math.atan2(c.u * 0.51, max(c.v, 34))) +
        m.steering * (S.sport ? 0.038 : 0.071) * min(1, c.v / 8) +
        m.skid * 0.375 +
        roll * 0.231 +
        bend * 0.037,
      -1.04,
      1.04,
    );
    m.yaw += (targetYaw - m.yaw) * (1 - exp(-dt * (c.dash ? 26 : c.slide ? 17 : 23)));
    const desired = clip(bend * 0.58 + c.u * 0.019 + m.skid * 0.4 + roll * 0.86, -1, 1);
    m.tilt += (desired - m.tilt) * (1 - exp(-dt * 7));
    m.t = S.t;
    m.j = c.j;
    m.z = c.z;
    m.hitSeq = c.hitSeq;
    m.stock = stock;
    m.rank = rank;
    m.cool = c.cool;
    m.hasBoost = turbo;
  }
  function raceCamera(car) {
    if (!effects || !live || car.w) return;
    const m = motion;
    const strength = effects === 2 ? 1 : 0.45;
    const bank = detail ? -strength * Math.sign(m.tilt) * max(0, abs(m.tilt) - 0.28) * 0.067 : 0;
    const bump = m.spring * 0.82 + sin(m.kick * 9) * m.kick * 10;
    const air = car.j ? sin(PI * jumpFraction(car)) * 16 : 0;
    const shock = car.hitPower * (car.impact / 0.35) ** 2 * strength;
    const dy = (bump + air) * strength + shock * (5 * sin(car.impact * 91) + 7 * car.hitEnd);
    if (shock) g.translate(-shock * car.hitSide * 12 * sin(car.impact * 56), 0);
    if (!bank && !dy) return;
    g.translate(W * 0.5, 275 + dy);
    g.rotate(bank);
    g.translate(-W * 0.5, -275);
  }
  // Zwei Lichtspuren folgen der Drehung des Karts.
  function trickTrail(c, flip) {
    const k = 1 - c.j / c.roll;
    const alpha = sin(k * PI);
    g.save();
    g.globalAlpha *= alpha;
    for (let j = 0; j < 2; j++) {
      const r = 171 + j * 18,
        a = flip + PI * j;
      const tail = min(2.68, abs(flip) + 0.23);
      const hue = j ? '#ffe25b' : '#64fdff';
      const from = c.dir > 0 ? a - tail : a;
      ring(hue + '52', 0, 0, r, r, 21, from, tail);
      ring(hue, 0, 0, r, r, 7, from, tail);
      ring('#fff', 0, 0, r, r, 3, c.dir > 0 ? a - tail * 0.6 : a, tail * 0.6);
      star(r * cos(a), r * sin(a), 19, '#fff');
      for (let i = 0; i < 9; i++) {
        const u = a - c.dir * (i * 0.37 + 0.29),
          d = r + 8 + rand(i * 71) * 48;
        star(d * cos(u), d * sin(u), 2 + rand(i) * 6, i % 2 ? hue : '#ffffff');
      }
    }
    g.restore();
  }
  function star(x, y, r, hue) {
    poly(
      hue,
      x - r,
      y,
      x - r * 0.16,
      y - r * 0.19,
      x,
      y - r * 1.45,
      x + r * 0.16,
      y - r * 0.19,
      x + r,
      y,
      x + r * 0.16,
      y + r * 0.19,
      x,
      y + r * 1.45,
      x - r * 0.16,
      y + r * 0.19,
    );
  }
  // Animierte Reflexe auf dem Asphalt folgen der Streckenprojektion, auch an der Gabelung.
  function lightRun(c, d, proj, a) {
    if (!effects || c.z) return;
    const hue = c.duck
      ? '#fff34c'
      : c.hyper
        ? '#54feff'
        : c.comet
          ? '#ffab37'
          : c.b
            ? '#59ecff'
            : c.s > 0.78
              ? '#c5ecff'
              : null;
    if (!hue && (a !== 2 || effects < 2 || !detail)) return;
    const tint = hue || (street ? '#d8edff' : '#bb63ff');
    const interval = 6,
      strip = mod(-d, interval);
    for (let i = 0; i < (hue ? 11 : 6); i++) {
      const z = strip + i * interval + 4;
      if (z < 5) continue;
      const scale = min(1, (z - 5) / 4) * min(1, (70 - z) / 27);
      for (const side of [-1, 1]) {
        const p = proj(z, 10.34 * side),
          q = proj(z + 3.6, 10.34 * side);
        if ((p.x < 0 && q.x < 0) || (p.x > W && q.x > W)) continue;
        const color = c.hyper && side === 1 ? '#fe69ff' : tint;
        g.globalAlpha = scale * (hue ? 0.84 : 0.3);
        poly(color, p.x, p.y, p.x - side * p.s * 0.4, p.y, q.x - side * q.s * 0.4, q.y, q.x, q.y);
        poly(color + '42', p.x, p.y, p.x - side * p.s * 1.4, p.y, q.x - side * q.s * 1.4, q.y, q.x, q.y);
        if (hue && detail && effects === 2) {
          const h = p.s * 3.8;
          poly(color + 'a8', p.x, p.y, p.x + side * p.s * 0.14, p.y, p.x + side * p.s * 1.3, p.y - h);
          if (i % 2) star(p.x, p.y, p.s * 0.37, '#eeffff');
        }
      }
    }
    g.globalAlpha = 1;
  }
  function aura(color, x, y, w, h) {
    layer('aura' + color, 96, 96, x - w, y - h, 2 * w, 2 * h, () => glow(48, 48, 48, color));
  }
  // Die Reifen bilden getrennte Spuren. Die Farbe zeigt die Driftstufe.
  function wake(c, t, s, own) {
    if (!effects || c.ghost || c.j || c.w || s < 15) return;
    const skid = !!c.slide;
    const dirt = abs(c.x) > shoulderEdge,
      drag = !!(c.k & 4) && c.v > 10;
    const sideJump = c.dash > 0;
    const heat = !c.z && (c.hyper || c.comet || c.b || c.duck);
    const wild = effects === 2 && detail;
    const hue = c.flare
      ? driftColors[c.tier]
      : c.hyper
        ? '#52eaff'
        : c.comet
          ? '#ff8b26'
          : skid
            ? driftHue(c)
            : dirt
              ? '#ffc164'
              : drag
                ? '#ff426b'
                : '#5df5ff';
    if (sideJump && !carGT) {
      const p = sin((PI * c.dash) / dashTime);
      for (let i = wild ? 3 : 1; i > 0; i--) {
        g.save();
        g.globalAlpha *= p * (0.32 - i * 0.06);
        g.translate(-c.dir * i * 69 * p, i * 10);
        distantKart(c.i);
        g.restore();
      }
      for (let n = 0; n < 6; n++) {
        const y = -22 - 26 * n;
        poly(
          n % 2 ? '#6ffffff2' : '#ad76ffdf',
          -c.dir * 55,
          y,
          -c.dir * (150 + 130 * p + 36 * sin(n)),
          y + 22,
          -c.dir * 62,
          y + 7,
        );
      }
    }
    if (!(skid || heat || drag || dirt || sideJump)) return;
    if (own && (c.r > 0.42 || c.flare) && detail) {
      const stage = c.flare ? c.tier : driftStage(c.r);
      const f = c.flare ? 1 - c.flare / 0.56 : 0;
      g.save();
      g.globalAlpha *= c.flare ? 1 - f : 0.82;
      for (const side of [-1, 1]) {
        const xx = side * 122 - (carGT ? 150 : 64) * sin(motion.yaw);
        aura(hue + 'a8', xx, 5, 100 + 12 * stage, 45);
        if (c.flare) {
          poly(hue + 'b6', xx - 32, 0, xx + 32, 0, xx + side * 95, 300 + stage * 82);
          poly('#ffffffcb', xx - 13, 0, xx + 13, 0, xx + side * 67, 179);
        }
        for (let n = 0; n < 4 + 2 * stage; n++) {
          const u = mod(t * 2.8 + rand(n + 12), 1);
          const x = xx + side * (27 + u * (44 + n * 10));
          const y = 10 + 99 * u - 75 * sin(PI * u) * rand(n * 16);
          star(x, y, (1 - u) * (6 + stage * 3), n % 2 ? hue : '#ffffff');
        }
      }
      if (c.flare) ring(hue, 0, -48, 105 + f * 370, 45 + f * 156, 7 * (1 - f));
      g.restore();
    }
    if (own || s > 38) aura(hue + '88', 0, -8, 224, 65);
    for (const j of [-1, 1]) {
      const x = 103 * j;
      if (skid || drag || dirt) {
        const bend = clip(-c.u * 10, -126, 126);
        if (!S.sport || !detail || !carGT)
          poly('#050b24a3', x - 18, -3, x + 18, -3, x + 28 + j * 65 + bend, 194, x - 30 + j * 65 + bend, 194);
        if (!S.sport || !carGT) poly(hue + 'a4', x - 8, -5, x + 8, -5, x + j * 56 + bend, 164);
        if (wild && (own || s > 30))
          for (let k = 0; k < 5; k++) {
            const p = mod(t * 1.9 + k * 0.2, 1);
            const size = 36 + 82 * p;
            g.save();
            g.globalAlpha *= (1 - p) * 0.72;
            aura(
              dirt ? '#ffc779cb' : '#dff7ffb8',
              x + j * (5 + p * 124) + bend * p,
              4 - 26 * p + 13 * sin(k * 17),
              size,
              size * 0.7,
            );
            g.restore();
          }
      }
      if (heat && !skid && !sideJump && !dirt && !drag && !own) continue;
      const count = own ? (wild ? 23 : 9) : wild ? 6 : 2;
      for (let n = 0; n < count; n++) {
        const seed = rand(n + 13 * j);
        const p = mod(t * (1.4 + seed * 1.6) + seed * 89, 1);
        const dx = j * (24 + rand(n * 41 + j) * 175) * p;
        const px = x + dx - c.u * 4 * p,
          py = -7 + (90 + seed * 126) * p - 158 * rand(n * 9) * sin(p * PI);
        const width = (1 - p) * 4 + 0.7;
        poly(
          n % 4 ? hue : '#fffadb',
          px,
          py,
          px + width,
          py - 2,
          px + dx * 0.23 + j * 9,
          py + 16 + seed * 22,
        );
        if (!n && wild) star(x, -11, 22 + 8 * sin(t * 16), 'white');
      }
    }
  }
  function impactFX(age, duration, tint, n, wide) {
    if (!age) return;
    const k = clip(1 - age / duration, 0, 1),
      r = 1 - (1 - k) ** 3;
    g.save();
    g.globalAlpha *= 1 - k;
    const height = wide ? 0.23 : 0.76;
    const y = wide ? 0 : -90;
    ring(tint, 0, y, 45 + 270 * r, (45 + 270 * r) * height, 11 - 8 * k);
    ring('#fbfff9', 0, y, 33 + 230 * r, (33 + 230 * r) * height, 4);
    for (let i = 0; i < n; i++) {
      const a = i * 2.4,
        x = cos(a),
        z = sin(a) * height;
      const v = 80 + r * (115 + rand(i * 21) * 180),
        l = 12 + 36 * rand(i);
      poly(
        i % 3 ? tint : '#ffffff',
        x * v,
        y + z * v,
        x * (v + l),
        y + z * (v + l),
        x * v + 7 * sin(a),
        y + z * v - 6 * x,
      );
      if (!(i % 5)) star(x * v, y + z * v, 8 + 8 * k, '#fffeee');
    }
    g.restore();
  }
  function bursts(c) {
    const m = motion,
      n = detail && effects === 2 ? 32 : 14;
    if (c.duck > 1.76) impactFX(c.duck - 1.76, 0.64, '#ffe84a', n, false);
    else if (c.chainTime > 7.7)
      impactFX(c.chainTime - 7.7, 0.3, c.chain === 2 ? '#ff89cc' : '#6cfaff', floor(n / 2), true);
    impactFX(m.land, 0.44, c.flash ? '#ffdf53' : '#7effff', n, true);
    impactFX(m.leap, 0.41, '#ac84ff', n, true);
    impactFX(m.grab, 0.52, m.tint || '#fff', n, false);
    impactFX(m.hit, 0.44, '#ff6a6d', n, false);
    impactFX(m.kick, 0.47, c.hyper ? '#71ebff' : '#ffaf39', n, false);
  }
  // Geschwindigkeitslinien am Bildrand lassen die Strecke in der Mitte frei.
  function speedFX(c, t) {
    if (!effects || c.w || S.t < 0) return;
    const m = motion;
    const boost = m.hasBoost;
    const gust = max(m.kick * 2, m.dash * 2.3, m.pass * 0.7, c.s * 0.62, c.r * 0.45, c.j ? 0.66 : 0);
    const power = clip((c.v - 26) / 70 + gust + (boost ? 0.4 : 0), 0, 1) * (effects === 2 ? 1 : 0.57);
    if (power < 0.18 && !m.hit) return;
    const color = m.hit
      ? '#ff505c'
      : c.hyper
        ? '#45cfff'
        : c.comet
          ? '#ff993c'
          : c.r > 0.42
            ? driftHue(c)
            : c.phase
              ? '#c899ff'
              : '#55eaff';
    const wild = effects === 2 && detail > 0;
    const center = W / 2 - m.tilt * W * 0.085;
    g.save();
    if (wild && (boost || gust > 0.5 || m.hit)) {
      g.globalAlpha = min(0.88, power);
      for (const side of [-1, 1]) {
        const tint = c.hyper && side === 1 ? '#f340ef' : color;
        aura(tint + '81', side < 0 ? 0 : W, 440, W * 0.2, 410);
      }
    }
    // Die Ringe wandern beim Zünden von Hyper zum Bildrand.
    if (wild && c.hyper && m.kick) {
      const u = 1 - m.kick / 0.47;
      const rx = W * (0.24 + 0.43 * u),
        ry = 195 + 384 * u;
      g.globalAlpha = 0.76 * sin(PI * u);
      for (let i = 0; i < 2; i++) {
        const col = i ? '#65faff' : '#ff6aff';
        const arc = i * PI + u * 0.28 - 1.32;
        ring(col + '6f', center, 335, rx, ry, 24, arc, 2.34);
        ring(col, center, 335, rx, ry, 5, arc, 2.34);
        ring('#ffffff', center, 335, rx + 12, ry + 12, 3, arc + 0.32, 1.67);
      }
    }
    if (m.hit) {
      g.globalAlpha = m.hit;
      rect('#fa346239', 0, 0, W, 720);
    }
    const count = wild ? (boost ? 88 : 46) : 23;
    for (let i = 0; i < count; i++) {
      const seed = rand(33 * i),
        j = i % 2 ? 1 : -1;
      const k = mod(t * (1.3 + seed * 0.9) + i * 0.618, 1);
      const r = 0.52 + 0.63 * k * k;
      const vx = W * 0.54 * j,
        vy = rand(77 * i) * 1060 - 456;
      let x = center + vx * r,
        y = 272 + vy * r;
      if (x < -34 || x > W + 34 || y < -15 || y > 750) continue;
      const len = (0.025 + seed * 0.17) * (0.42 + 0.95 * k) * power;
      const tint =
        c.duck && !c.z ? rainbow[i % 6] : i % 5 ? (c.hyper && j === 1 ? '#ff91ff' : color) : '#fff';
      g.globalAlpha = power * (0.23 + 0.64 * seed) * sin(k * PI);
      poly(tint, x, y, x + vx * len, y + vy * len, x + vx * len, y + vy * len + (0.9 + seed * 3.7) * power);
      if (wild && !(i % 7)) star(x, y, (3 + seed * 6) * power, i % 3 ? tint : 'white');
    }
    g.restore();
  }
  function finishFX(t) {
    if (!effects || motion.celebration <= 0 || !S.done) return;
    const k = 1 - motion.celebration / 3.5;
    g.save();
    g.globalAlpha = min(1, (1 - k) * 4);
    const pieces = detail && effects === 2 ? 118 : 42;
    for (let n = 0; n < pieces; n++) {
      const seed = rand(n * 9);
      const x = mod(W * seed + 46 * sin(k * 6 + n), W);
      const y = (k * 1.86 - rand(n) * 0.72) * 790;
      if (y < 0 || y > 726) continue;
      if (n % 4) {
        const w = 6 * cos(n + t * 7),
          h = 6 * sin(n + t * 7);
        poly(colors[n % 8], x, y, x + w, y + h, x + w - h * 2, y + h + w * 2, x - h * 2, y + w * 2);
      } else star(x, y, 6 + 6 * seed, '#ffec9f');
    }
    g.restore();
  }

  let anim = 0,
    previous = now(),
    focus = -1,
    look = 0;
  // Seitenansicht für den Looping. Beide Reifen berühren die Bahn bei y = 0.
  function sideKart(i) {
    const col = colors[i],
      ink = '#060918',
      pearl = '#f3ffff';
    const hot = ['#ff9138', '#ffbd39', '#ff6b2c', '#ff7e39'][i % 4];
    const enamel = grad(-110, 85, pearl, col, col, '#21416e');
    const metal = grad(-106, 90, '#7185a5', '#10172f', '#3a5070', '#090a18');
    function part(fill, d, stroke = 0) {
      const p = new Path2D(d);
      if (stroke) {
        g.lineWidth = stroke;
        g.strokeStyle = ink;
        g.stroke(p);
      }
      g.fillStyle = fill;
      g.fill(p);
    }
    g.save();
    g.scale(0.96, 0.975);
    g.lineJoin = 'round';
    // Hinterachse, verstellbarer Flügel, Endplatte mit drei Zierstreifen.
    for (const [x, r] of [
      [-89, 42],
      [112, 38],
    ])
      oval('#112032', x, -r - 7, r, r);
    part(metal, 'M-145 -67L-161 -117H-146L-119 -78Z', 5);
    part(grad(-131, 29, pearl, col, col, '#183351'), 'M-176 -132L-108 -123 -116 -104 -164 -103Z', 6);
    poly(pearl, -175, -132, -110, -123, -112, -119, -169, -124);
    poly(ink, -169, -118, -119, -113, -124, -107, -164, -106);
    for (let x = -158; x < -125; x += 9) poly(hot, x, -121, x + 5, -120, x + 9, -109, x + 4, -109);
    part(
      metal,
      'M-165 -84L-94 -112 -75 -139 -30 -131 59 -100 143 -63 166 -47 178 -22 147 -13 -135 -12 -160 -32Z',
      5,
    );
    part('#080e23', 'M-79 -85L-82 -125Q-80 -140 -65 -136L-41 -123 31 -119 58 -85Z');
    // Rennanzug und Lenkrad mit Handschuh.
    part(grad(-130, 48, pearl, col, '#073064'), 'M-62 -83L-56 -121 -17 -129 21 -93 22 -82Z', 5);
    part('#091633', 'M52 -85L41 -109 46 -113 70 -87Z');
    g.save();
    g.translate(36, -108);
    g.rotate(-0.45);
    oval(ink, 0, 0, 8, 19);
    oval('#4a526a', -2, -4, 3, 12);
    g.restore();
    part(col, 'M-35 -116Q-17 -118 -7 -106L27 -113 32 -101 4 -87 -11 -87 -38 -99Z', 5);
    poly(pearl, -23, -113, -10, -110, -1, -102, 15, -107, 18, -99, -7, -95);
    part(metal, 'M17 -114L33 -121Q47 -120 41 -106L27 -99 17 -103Z', 4);
    poly(pearl, 20, -111, 30, -117, 38, -116, 31, -114, 25, -107);
    // Fliegender Schal mit goldener Kante.
    part(
      '#ff4226',
      'M-44 -130C-83 -144 -83 -128 -111 -147L-140 -159 -127 -141 -150 -139Q-123 -123 -88 -125L-45 -114Z',
      4,
    );
    poly('#ffe55c', -133, -153, -103, -140, -75, -135, -48, -128, -93, -133, -110, -137);
    oval(ink, -31, -120, 31, 9);
    oval('#dd1737', -31, -120, 29, 7);
    oval('#ff902c', -29, -122, 25, 4);
    // Fuchshelm mit reflektierendem Visier und weißer Schnauze.
    g.save();
    g.translate(-26, -163);
    part(hot, 'M-4 -40Q12 -57 23 -56L24 -28Z', 5);
    poly(ink, 10, -52, 23, -57, 24, -43, 20, -47, 17, -46);
    part(
      grad(-48, 87, pearl, col, col, '#143960'),
      'M-49 2C-56 -50 15 -69 41 -21Q55 11 34 32L-19 39Q-46 32 -49 2Z',
      6,
    );
    part('#fff', 'M-9 -45Q25 -44 34 -25L20 -23Q12 -40 -9 -45Z');
    part('#152743', 'M3 -44Q26 -41 39 -23L33 -23Q22 -39 3 -44Z');
    part(hot, 'M-34 -26Q-46 -43 -44 -56Q-39 -61 -11 -38L-9 -29Z', 5);
    poly(ink, -44, -57, -36, -57, -24, -49, -34, -50, -33, -46, -39, -47, -42, -40);
    poly('#fff0b9', -37, -43, -18, -36, -19, -31, -34, -31);
    part(ink, 'M-11 -18Q23 -29 44 -23Q57 -6 47 11L-3 18Z');
    part(grad(-21, 33, '#7dcaf6', '#264276', '#08112c'), 'M0 -14Q28 -23 43 -19Q52 -5 44 6L3 10Z');
    part('#e7ffff', 'M10 -15Q34 -22 42 -16L45 -11Q37 -16 10 -15Z');
    poly('#44e9ff', 26, 7, 45, 1, 44, 5);
    poly('#8fceff47', 17, -17, 24, -19, 11, 7, 6, 8);
    poly('#8fceff29', 27, -19, 30, -19, 17, 7, 14, 7);
    part(grad(2, 38, hot, '#ffefc6', '#ffe5a0'), 'M-16 6L1 7 12 14 47 8Q52 23 34 34L9 36 -18 29Z', 4);
    part('#fff9e5', 'M9 23L16 21 14 25 37 15 45 17 34 28 18 32Z');
    oval(ink, 48, 12, 6, 5);
    oval('#8394bb', 49, 10, 2, 1);
    part('#71312c', 'M33 24Q37 27 45 23Q37 30 33 24Z');
    part(hot, 'M-12 2L-44 10 -54 7 -47 20 -55 19Q-45 38 -14 37L-2 28Z', 4);
    poly('#fff6d6', -50, 22, -35, 26, -38, 19, -23, 24, -14, 21, -4, 29, -18, 35, -37, 32);
    oval(ink, -14, 0, 17, 18);
    oval(grad(-15, 30, '#d9f8ff', '#425879', '#95c9ff'), -14, 0, 14, 15);
    oval('#0f213d', -14, 0, 12);
    oval(col, -14, 0, 8);
    poly(ink, -19, -3, -11, -3, -8, 0, -11, 3, -19, 3, -16, 0);
    poly(pearl, -46, -7, -30, -17, -36, -9, -25, -12, -33, -4, -44, 0);
    g.restore();
    // Karosserie und Diffusor.
    part(
      enamel,
      'M-163 -87L-117 -108 -82 -108 -46 -87 23 -87 58 -109Q140 -91 171 -41L157 -26 -136 -32 -161 -64Z',
      5,
    );
    poly(ink, -84, -104, -39, -82, 23, -82, 49, -96, 27, -66, -58, -69);
    poly(pearl, -159, -86, -116, -106, -85, -105, -112, -101, -147, -84);
    poly(pearl, 31, -83, 59, -108, 102, -94, 68, -99, 57, -96);
    poly(ink, -154, -60, -64, -67, -2, -55, 55, -76, 148, -69, 174, -38, 111, -22, -75, -20);
    poly(col, -67, -61, 22, -48, 65, -68, 53, -33, -60, -33);
    poly(pearl, -58, -61, 20, -56, 62, -70, 27, -49);
    poly('#020716', -63, -20, -48, -45, 51, -47, 69, -17);
    poly('#43567d', -56, -22, -40, -34, 48, -37, 42, -30);
    poly(col, -65, -21, -13, -28, 54, -29, 49, -25);
    for (let x = -46; x < -20; x += 7) poly(ink, x, -74, x + 4, -73, x + 11, -55, x + 6, -56);
    // Startnummer und Fuchsabzeichen.
    part('#0c1731', 'M-26 -75H29L17 -40H-37Z', 3);
    poly('#ffbb49', -25, -73, 22, -73, 19, -69, -24, -69);
    label(String(i + 1).padStart(2, '0'), -4, -48, 22, pearl, 'center', false);
    poly(ink, 25, -69, 46, -75, 40, -51, 26, -47);
    poly(hot, 28, -68, 34, -64, 43, -71, 39, -58, 33, -53, 28, -59);
    poly('#fff5c5', 28, -60, 34, -58, 40, -61, 33, -54);
    // Rücklicht, LED-Scheinwerfer, Lufteinlass und Außenspiegel.
    poly('#f50543', -164, -82, -133, -82, -150, -60, -164, -63);
    poly('#fff7ca', -162, -80, -139, -80, -145, -75, -161, -73);
    poly('#080c1d', 130, -78, 148, -70, 172, -42, 152, -44);
    poly('#83faff', 139, -72, 152, -62, 166, -46, 151, -52);
    poly(pearl, 139, -72, 153, -61, 159, -54, 149, -60);
    part(metal, 'M133 -36L176 -28 178 -19 139 -16Z', 4);
    poly(col, 141, -33, 174, -27, 166, -24, 141, -28);
    poly(ink, 56, -98, 66, -119, 76, -117, 63, -96);
    part(grad(-124, 15, pearl, col, '#123045'), 'M60 -119Q67 -129 84 -118L80 -110 59 -111Z', 4);
    poly(pearl, 62, -118, 68, -122, 80, -119);
    poly(ink, 24, -78, 61, -91, 41, -80);
    poly(pearl, -49, -29, -17, -35, -5, -35);
    for (let k = 0; k < 3; k++) poly(hot, 25 + 7 * k, -34, 28 + 7 * k, -34, 32 + 7 * k, -39, 29 + 7 * k, -39);
    // Bei Loopingtempo bilden die Felgen geschlossene Ringe.
    for (const [x, r] of [
      [-102, 47],
      [105, 43],
    ]) {
      g.save();
      g.translate(x, -r);
      g.scale(r / 47, r / 47);
      oval(ink, 0, 0, 47);
      oval(grad(-45, 90, '#6b788e', '#29354b', '#0a1226', '#010413'), 0, 0, 44);
      ring('#121828', 0, 0, 38, 38, 5);
      oval('#0b1427', 0, 0, 34);
      ring(col, 0, 0, 33, 33, 3);
      ring('#fff', 0, 0, 33, 33, 1, -2.4, 1.9);
      oval(grad(-29, 58, '#eefeff', '#657394', '#dee7f0'), 0, 0, 28);
      oval('#14192f', 0, 0, 24);
      ring('#61728e', 0, 0, 18, 18, 9);
      ring('#aabdd6', 0, 0, 21, 21, 1.6);
      ring('#2c405e', 0, 0, 15, 15, 2);
      oval(ink, 0, 0, 11);
      oval(col, 0, 0, 8);
      oval(pearl, 0, 0, 3.6);
      g.restore();
    }
    g.restore();
  }

  function skyHint(c) {
    const s = loopAt(c.d),
      key = 'DRIFT';
    if (c.pulse) return 'LOOP-TURBO!';
    if (summitOpen(c)) return key + '!';
    if (s > 16 && s <= 90 - apexWindow) return 'BEREIT?';
    if (s > -83 && s <= 16) return 'LOOP-BOOST';
    if (c.halo && (!c.j || c.f || jumpFraction(c) < 0.35)) return 'RING-TURBO!';
    if (gp && partAt(c.d) > 904 && partAt(c.d) < 975 && c.path === side(c.d)) return 'ZUR RAMPE!';
    if (partAt(c.d) > 135 && partAt(c.d) < 225) {
      const x = skyRingAt(c.d) - c.x;
      return abs(x) < 2.6 ? 'SCHANZE' : x > 0 ? 'RING  ››' : '‹‹  RING';
    }
    return '';
  }
  // Die Absprungkante und die Höhe des Karts verwenden die gleiche Parabel.
  function springboard(d, proj) {
    const start = sectorAt(d) * sectorSize() + 187;
    if (d >= start + 42 || start - d > 167) return;
    const point = (m, x, up = 0) => {
      const p = proj(max(2, start + m - d + 8), x * 1.318);
      return [p.x, p.y - p.s * (rampHeight(m) * 0.43 + up)];
    };
    for (let j = 18; j >= 0; j--) {
      const m = j * 2,
        n = m + 2;
      if (start + n < d - 5) break;
      const strip = (col, l, r, h = 0, u = h) =>
        poly(col, ...point(m, l, h), ...point(m, r, u), ...point(n, r, u), ...point(n, l, h));
      strip(j % 2 ? '#382b80' : '#442e91', -9.52, 9.52);
      strip(street ? '#3795b6' : '#9054f7', -7.6, 7.6);
      strip(street ? (j % 2 ? '#213653' : '#253d57') : j % 2 ? '#733deb' : '#6233cf', -7.4, 7.4);
      for (const k of [-1, 1]) {
        strip('#281e62', k * 7.8, k * 8.9);
        strip('#6affe7', k * 8.9, k * 9.26);
        strip('#261f4a', k * 9.26, k * 9.46, 0, 0.82);
        strip(j % 3 ? '#ff4eb4' : '#fff8ca', k * 9.26, k * 9.53, 0.82);
        strip('#af8cff', k * 2.55, k * 2.65);
      }
      if (j % 3 === 1)
        for (const x of [-5, 0, 5]) {
          for (const k of [-1, 1])
            poly(
              street ? '#81f4ff' : '#e8fff3',
              ...point(m, x + k * 2.12),
              ...point(n, x),
              ...point(n + 1.6, x),
              ...point(m + 1.6, x + k * 2.12),
            );
        }
    }
    poly('#ffe461', ...point(37, -9.2), ...point(37, 9.2), ...point(38, 9.2), ...point(38, -9.2));
  }
  function goldRing(t) {
    g.translate(0, -4.78);
    ring('#ffb52255', 0, 0, 3.05, 3.05, 1.05);
    ring('#b34108', 0, 0, 3.12, 3.12, 0.53);
    ring('#ffb600', 0, 0, 3.1, 3.1, 0.39);
    ring('#fffcac', 0, 0, 3.16, 3.16, 0.14);
    ring('#fff2a1', 0, 0, 2.81, 2.81, 0.064);
    if (effects) g.rotate(t * 0.85);
    for (let i = 0; i < 12; i++) {
      g.rotate(PI / 6);
      poly('#ffe439', -0.21, -3.08, 0, -3.54, 0.21, -3.08, 0, -2.76);
      poly('#fff', -0.13, -3.15, 0, -3.47, 0.13, -3.15, 0, -2.92);
      if (i % 3 === 0) glow(0, -3.12, 0.85, '#fff7b7f2');
    }
  }

  // Der Versatz zwischen Ein- und Ausfahrt hält die beiden Fahrbahnen getrennt.
  // Am Übergang stimmt die Tangente mit der anschließenden Geraden überein.
  function loopNode(m) {
    const f = clip(m / 180, 0, 1),
      a = TAU * f;
    return {
      m,
      x: -25 * (f - sin(a) / TAU),
      y: 28 * (1 - cos(a)),
      z: 28 * sin(a) + m - 180 * f,
      sa: sin(a),
      ca: cos(a),
    };
  }
  // Vorberechnete Stützpunkte für die drei Detailstufen. Die Position der
  // Karts und der Zeitmessung bleibt von der Grafikstufe unabhängig.
  const loopMeshes = [4, 3, 2].map((spacing) => {
    const nodes = [];
    for (let s = -210; s <= 390; s += s >= 0 && s < 180 ? spacing : spacing === 2 ? 5 : 10)
      nodes.push(loopNode(s));
    return nodes;
  });
  // Die Unterseite der Strecke wird nur für die seitliche Kamera benötigt.
  // Ein kleines, wiederverwendetes Bild genügt für die gebrochene Spiegelung.
  let loopMirror;
  function loopWater(project, turn, loopAlpha, railTint, accent, t) {
    if (!detail || !effects || turn < 0.025) return;
    const strength = ease(turn * 1.8) * (effects === 2 ? 1 : 0.72);
    const ratio = min(detail === 1 ? 0.29 : 0.42, 630 / (W + 24));
    const top = 280,
      w = Math.ceil((W + 24) * ratio),
      h = Math.ceil((720 - top) * ratio);
    if (!loopMirror) loopMirror = document.createElement('canvas').getContext('2d');
    const ctx = loopMirror,
      surface = ctx.canvas;
    if (surface.width !== w || surface.height !== h) {
      surface.width = w;
      surface.height = h;
    }
    ctx.setTransform(ratio, 0, 0, ratio, 12 * ratio, -top * ratio);
    ctx.clearRect(-12, top, W + 32, 448);
    ctx.lineCap = 'round';
    let first = 720;
    const feet = [];
    function stroke(a, b, color, width) {
      first = min(first, a.y, b.y);
      ctx.strokeStyle = color;
      ctx.lineWidth = max(1.7, (a.scale + b.scale) * width * 0.5);
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
      ctx.stroke();
    }
    // Die Weltkoordinaten vor der Perspektivteilung am Wasserspiegel spiegeln.
    // So wandert die Reflexion auch beim Schwenk mit den Pfeilern mit.
    let prev;
    for (const node of loopMeshes[0]) {
      const water = -13 + 4 * ease(min(node.m, 180 - node.m) / 35);
      const p = { ...node, y: 2 * water - node.y };
      const l = project(p, -12.6),
        r = project(p, 12.6);
      ctx.globalAlpha = node.m <= 180 ? loopAlpha : 1;
      if (
        prev &&
        min(l.depth, r.depth, prev.l.depth, prev.r.depth) > 1 &&
        min(l.y, r.y, prev.l.y, prev.r.y) < 732 &&
        max(l.x, r.x, prev.l.x, prev.r.x) > -12 &&
        min(l.x, r.x, prev.l.x, prev.r.x) < W + 12
      ) {
        ctx.fillStyle = '#090f37';
        ctx.beginPath();
        ctx.moveTo(l.x, l.y);
        ctx.lineTo(r.x, r.y);
        ctx.lineTo(prev.r.x, prev.r.y);
        ctx.lineTo(prev.l.x, prev.l.y);
        ctx.fill();
        stroke(prev.l, l, accent, 0.92);
        stroke(prev.r, r, railTint, 0.78);
      }
      prev = { l, r };
      if (!ctx.globalAlpha) continue;
      const slant = node.m === 40 || node.m === 140;
      if (!slant && (node.m % 20 || (node.m > 0 && node.m < 180))) continue;
      for (const side of [-8, 8]) {
        const y = slant ? -9 : -13;
        const rail = slant ? 1.8 : 0.7;
        const reflected = project(
          { ...node, y: 2 * y - node.y + rail * node.ca, z: node.z + rail * node.sa },
          side,
        );
        for (const offset of slant ? [-6, 12] : [0]) {
          const foot = project({ ...node, y, z: node.z + offset * (node.m < 90 ? 1 : -1) }, side);
          if (foot.depth < 2 || foot.y > 735 || foot.x < -42 || foot.x > W + 42) continue;
          stroke(foot, reflected, '#0a153c', 1.8);
          stroke(foot, reflected, slant ? '#ff7354' : railTint, 0.72);
          feet.push({ foot, alpha: ctx.globalAlpha, slant, seed: rand(node.m + offset * 7 + side * 99) });
        }
      }
    }
    g.save();
    const opacity = g.globalAlpha * strength;
    // Leere Zeilen aussparen. Die Wellen bleiben beim Kameraschwenk in denselben Bändern.
    const speed = t * 1.7;
    const skip = (first - top - 16) * ratio;
    for (let n = 0; n < h; ) {
      const rows = min(h - n, 1 + floor(rand(n * 23 + 51) * 3));
      if (n + rows < skip) {
        n += rows;
        continue;
      }
      const ripple = sin(n * 1.07 + speed) + 0.65 * sin(n * 0.27 - speed);
      const depth = n / h;
      g.globalAlpha = opacity * (0.32 + 0.08 * sin(n * 1.5 + speed));
      g.drawImage(
        surface,
        0,
        n,
        w,
        rows,
        ripple * (2 + depth * 3) - 12,
        top + n / ratio,
        w / ratio,
        rows / ratio,
      );
      n += rows;
    }
    for (const { foot: p, alpha, slant, seed } of feet) {
      const size = clip(p.scale * 1.8, 4, 40);
      const phase = mod(t * 0.51 + seed, 1);
      g.globalAlpha = opacity * alpha * min(1, p.scale * 0.18);
      oval('#0a22466e', p.x, p.y + 1, size * 1.6, size * 0.27);
      ring(slant ? '#ffca8f' : '#b8f9ff', p.x, p.y, size, size * 0.15, 1.4, 0.25, 2.7);
      g.globalAlpha *= 1 - phase;
      const r = size * (1.2 + 1.5 * phase);
      ring('#dcffff', p.x, p.y + 1, r, r * 0.15, 1.25, 0.04, 2.13);
      ring(railTint, p.x, p.y + 1, r, r * 0.15, 0.85, 3.6, 1.9);
    }
    g.restore();
  }

  function loopView(d, follow, cam, t, F, pose, far) {
    const s = loopAt(d),
      turn = ease(min(s + 105, 285 - s) / 96);
    const scene = loopNode(s);
    const narrow = clip((780 - W) / 390, 0, 1),
      angle = turn * 1.29,
      tilt = turn * 0.2;
    const cy = cos(angle),
      sy = sin(angle),
      up = cos(tilt),
      down = sin(tilt);
    const ox = scene.x + cam * (1 - turn * 0.82),
      oy = (2480 / F) * (1 - turn) + turn * (28 + (scene.y - 28) * (0.24 + 0.11 * narrow)),
      oz = scene.z * (1 - turn * (0.64 - 0.5 * narrow));
    const range = 8 + turn * 88,
      lens = F + (min(850, W * 1.36) - F) * turn;
    function project(node, x, h = 0) {
      const dx = node.x + x - ox,
        dy = node.y + h * node.ca - oy,
        dz = node.z - h * node.sa - oz;
      const forward = cy * dz - sy * dx;
      const depth = range + forward * up - down * dy;
      const scale = lens / max(0.65, depth);
      return {
        x: W * 0.5 + scale * (dx * cy + dz * sy),
        y: 270 + (112 + 28 * narrow) * turn - scale * (forward * down + dy * up),
        scale,
        depth,
      };
    }
    const strip = (col, a, b, c, d) => {
      if (min(a.depth, b.depth, c.depth, d.depth) < 0.65) return;
      poly(col, a.x, a.y, b.x, b.y, c.x, c.y, d.x, d.y);
    };
    const beam = (col, a, b, r) => {
      if (a.depth < 0.65 || b.depth < 0.65) return;
      g.strokeStyle = col;
      g.lineWidth = max(0.6, r * (a.scale + b.scale) * 0.5);
      g.beginPath();
      g.moveTo(a.x, a.y);
      g.lineTo(b.x, b.y);
      g.stroke();
    };
    g.save();
    if (far) g.globalAlpha = ease((s + 240) / 111);
    const theme = skyThemes[clip(sectorAt(d), 0, 5)];
    const railTint = ['#51ffc1', '#35e7ff', '#fff191', '#ffd446', '#80ffe3', '#9ceaff'][theme];
    const accent = ['#17afc3', '#a53596', '#db5243', '#e33b45', '#b549fe', '#7459fd'][theme];
    const panels = [];
    let prev;
    const level = far ? 0 : detail === 0 ? 0 : detail > 2 ? 2 : 1;
    for (const node of loopMeshes[level]) {
      const m = node.m;
      if (far && m < 0) continue;
      // Hinter dem Scheitel schwenkt der Blick durch die äußere Bahn.
      // Diese Streckenteile verlassen vor dem Schwenk die Aufnahme.
      if (s >= 226 && m < 180) continue;
      const center = project(node, 0);
      const cur = { node, center, left: project(node, -12.6), right: project(node, 12.6) };
      if (
        prev &&
        center.depth > 0 &&
        max(cur.right.x, prev.right.x, cur.left.x, prev.left.x) > -50 &&
        min(cur.left.x, cur.right.x, prev.left.x, prev.right.x) < W + 50
      ) {
        panels.push({ q: prev, r: cur, z: (center.depth + prev.center.depth) * 0.5 });
      }
      prev = cur;
    }
    const loopAlpha = ease((226 - s) / 27);
    const opacity = g.globalAlpha;
    if (!far) loopWater(project, turn, loopAlpha, railTint, accent, t);
    // Gebürstete Schienen, eingelassene Spulen und beleuchtete Lager.
    const dusk = theme === 2 || theme === 3,
      neon = theme >= 4;
    const paint = neon ? '#9563ff' : dusk ? '#ff622d' : '#0299cc';
    const lamp = neon ? '#56fffa' : dusk ? '#ffcc52' : '#54faff';
    const enamel = neon ? '#352468' : dusk ? '#6c2b49' : '#14518c';
    const bridge = neon ? '#353c76' : dusk ? '#624368' : '#33598a';
    const rim = dusk ? '#ffe2af' : '#bcf8ff';
    const polished = grad(75, 610, rim, bridge, '#93b4d6', '#e9fbff', bridge, enamel);
    const road = grad(
      50,
      660,
      neon ? '#483579' : '#485777',
      '#10172f',
      neon ? '#262653' : dusk ? '#513450' : '#354a6d',
      '#1e2b4c',
      '#202946',
    );
    const fine = !far && level > 0,
      pulseOn = fine && effects;
    const sides = [-1, 1];

    // Die Führungsrollen sitzen in der Ebene der Wange. Ihre achteckige Fassung
    // wird einmal pro Farbe berechnet. Die Lichtspur läuft unabhängig davon.
    function bearing(a, b, size, color) {
      const x = (a.x + b.x) * 0.5,
        y = (a.y + b.y) * 0.5;
      if (x < -48 || x > W + 48 || y < -48 || y > 768 || size < 3 || size > 130) return;
      g.save();
      g.translate(x, y);
      g.rotate(Math.atan2(b.y - a.y, b.x - a.x));
      g.scale(size, size);
      layer('skyLock' + color, 144, 100, -1.44, -1, 2.88, 2, () => {
        g.translate(72, 50);
        poly('#080d28', -70, -9, -46, -36, -15, -48, 24, -48, 67, -16, 69, 9, 42, 41, -21, 48, -66, 17);
        poly(
          grad(-42, 78, '#eff9ff', '#5271a0', '#233057', '#93a4c6'),
          -64,
          -9,
          -43,
          -33,
          -12,
          -44,
          21,
          -44,
          62,
          -14,
          64,
          9,
          39,
          36,
          -19,
          43,
          -60,
          16,
        );
        for (const k of sides) {
          oval('#0a1734', 49 * k, 0, 6);
          oval('#a9ccdc', 49 * k, -1, 3);
        }
        oval('#091335', 0, 0, 39);
        ring(color, 0, 0, 31, 31, 8);
        ring('#ecffff', 0, 0, 32, 32, 3, 3.3, 2.4);
        oval(grad(-23, 46, '#53668d', '#0c1630'), 0, 0, 22);
        poly('#0c1934', -14, -8, 0, -16, 14, -8, 14, 8, 0, 16, -14, 8);
        oval(color, 0, 0, 8);
      });
      g.restore();
    }

    // Zwei schräge Streben teilen sich oben ein Lager. Die Sockel enden
    // genau dort, wo die Wasserreflexionen beginnen.
    function pylon(top, foot, splayed, k) {
      if (
        min(top.depth, foot.depth) < 1 ||
        max(top.x, foot.x) < -48 ||
        min(top.x, foot.x) > W + 48 ||
        min(top.y, foot.y) > 752 ||
        min(top.scale, foot.scale) > 72
      )
        return;
      const r = splayed ? 2.12 : 1.75;
      const mix = (v) => ({
        x: top.x + (foot.x - top.x) * v,
        y: top.y + (foot.y - top.y) * v,
        scale: top.scale + (foot.scale - top.scale) * v,
        depth: 1,
      });
      beam('#091433', top, foot, r);
      beam(k < 0 ? '#334670' : bridge, top, foot, r * 0.73);
      if (fine && (splayed || top.scale > 12)) {
        const rail = mix(0.12),
          stop = mix(0.84),
          neck = mix(0.74);
        beam(polished, rail, stop, r * 0.4);
        beam('#122343', rail, stop, r * 0.24);
        beam(splayed ? lamp : paint, rail, neck, 0.21);
        beam('#0a1736', top, rail, r * 1.26);
        beam(paint, mix(0.073), rail, r * 1.08);
        beam('#132241', stop, foot, r * 1.22);
        beam(polished, stop, mix(0.88), r * 1.21);
        beam(splayed ? '#ff8c42' : paint, mix(0.894), mix(0.945), r * 1.2);
      }
      if (splayed) {
        oval('#0a183b', foot.x, foot.y, foot.scale * 1.87, foot.scale * 0.45);
        oval(lamp, foot.x, foot.y - foot.scale * 0.19, foot.scale * 1.74, foot.scale * 0.17);
      }
    }
    for (const k of sides) {
      g.globalAlpha = opacity * loopAlpha;
      if (loopAlpha)
        for (const m of [40, 140]) {
          const base = loopNode(m),
            sign = m < 90 ? 1 : -1;
          const top = project(base, k * 8, -1.84);
          for (const off of [-6, 12]) {
            const foot = project({ ...base, y: -9, z: base.z + off * sign }, k * 8);
            pylon(top, foot, true, k);
          }
        }
      if (!far)
        for (let m = -200; m <= 380; m += 20) {
          if ((m > 0 && m < 180) || (m <= 0 && !loopAlpha)) continue;
          g.globalAlpha = opacity * (m > 0 ? 1 : loopAlpha);
          const u = loopNode(m);
          pylon(project(u, k * 8, -0.06), project(u, k * 8, -13), false, k);
        }
    }
    // Die außen liegende Wange verdeckt nur von der Kameraseite aus den Fahrbahnrand.
    const eyeX = ox + range * sy * up;
    panels.sort((a, b) => b.z - a.z);
    for (const { q, r } of panels) {
      const m = r.node.m,
        inside = m > 0 && m <= 180,
        hot = abs(m - 90) <= apexWindow;
      if (min(q.left.depth, r.left.depth, q.right.depth, r.right.depth) < 0.65) continue;
      if (
        min(q.left.y, q.right.y, r.left.y, r.right.y) > 775 ||
        max(q.left.y, q.right.y, r.left.y, r.right.y) < -55
      )
        continue;
      g.globalAlpha = opacity * (m > 180 ? 1 : loopAlpha);
      if (m <= 180 && !loopAlpha) continue;
      const color = hot ? '#ffbd25' : lamp;
      const luminous = hot ? '#fff5a0' : rim;
      const trim = hot ? '#fa621c' : paint;
      const on = inside ? mod(m, 12) < 6 : mod(m, 20) < 10;
      const joint = inside ? floor(m / 15) !== floor(q.node.m / 15) : m % 20 === 0;
      const closeDeck = !inside && max(q.center.scale, r.center.scale) > 18;
      const pulse = inside && pulseOn ? max(0, 1 - abs(mod(m - t * 27 + 36, 72) - 36) * 0.115) : 0;
      // Tiefe und Schatten am Rand statt eines aufgemalten Musters.
      const roadFace = hot ? (neon ? '#433367' : '#523949') : road;
      strip(roadFace, q.left, q.right, r.right, r.left);
      beam(roadFace, r.left, r.right, 0.11);
      if (joint && fine && inside) beam('#08152c88', q.left, q.right, 0.075);
      for (const k of sides) {
        const a = k < 0 ? q.left : q.right,
          b = k < 0 ? r.left : r.right;
        const rail = project(q.node, k * 12.6, 0.34),
          end = project(r.node, k * 12.6, 0.34);
        const inner = project(q.node, k * 10.69),
          outer = project(r.node, k * 10.69);
        strip(hot ? '#912c29' : enamel, a, inner, outer, b);
        if (closeDeck) {
          // Nahe am Auge bestimmt die Projektion die Breite an jedem Ende.
          const a0 = project(q.node, k * 10.21),
            b0 = project(r.node, k * 10.21);
          strip(on ? trim : '#ebf6ff', a0, project(q.node, k * 11.16), project(r.node, k * 11.16), b0);
          strip(
            '#92e7f3',
            project(q.node, k * 9.61),
            project(q.node, k * 9.76),
            project(r.node, k * 9.76),
            project(r.node, k * 9.61),
          );
        } else beam(on ? trim : '#ebf6ff', inner, outer, 0.61);
        if (fine && inside && k === 1) {
          beam(hot ? '#ffac4e63' : neon ? '#965fff64' : '#a5ebff37', inner, outer, 1.28);
          if (pulse > 0.1) beam('#ffffdf', inner, outer, pulse * 0.52);
        }
        if (on && (!inside || level)) {
          if (closeDeck) {
            strip(
              '#d6e4efc4',
              project(q.node, k * 3.45),
              project(q.node, k * 3.64),
              project(r.node, k * 3.64),
              project(r.node, k * 3.45),
            );
          } else beam('#d9f5ffb0', project(q.node, k * 3.54), project(r.node, k * 3.54), 0.125);
        }
        if ((hot && joint) || (m >= -30 && m <= 0 && m % 10 === 0)) {
          const before = loopNode(m - 2.9),
            endTip = loopNode(m + 1.15);
          strip(
            luminous,
            project(before, k * 5.5),
            r.center,
            project(endTip, 0),
            project(loopNode(m - 1.75), k * 5.5),
          );
        }
        // Die Schiene hat eine dunkle Nut zwischen zwei polierten Flanschen.
        if (k * (eyeX - r.node.x) <= 12.6) {
          if (closeDeck) strip('#0d1738', a, rail, end, b);
          if (closeDeck) {
            strip(railTint, rail, project(q.node, k * 12.6, 0.59), project(r.node, k * 12.6, 0.59), end);
          } else beam(inside ? color : railTint, rail, end, 0.31);
          continue;
        }
        const low = project(q.node, k * 12.6, -2.1),
          bottom = project(r.node, k * 12.6, -2.1);
        strip('#0b1630', rail, low, bottom, end);
        if (inside) {
          beam('#0a1134', low, bottom, 0.78);
          beam(fine ? polished : bridge, low, bottom, 0.36);
          const u = project(q.node, k * 12.6, -0.99),
            v = project(r.node, k * 12.6, -0.99);
          beam(hot ? '#a4452d' : enamel, u, v, 1.12);
          beam(trim, u, v, 0.63);
          if (fine && (on || pulse || hot)) {
            beam(pulse > 0.34 ? '#ffffff' : color, u, v, 0.22 + pulse * 0.23);
          }
        } else {
          beam(bridge, low, bottom, 0.44);
          if (fine && joint) beam(rim, a, low, 0.21);
        }
        beam(inside ? color : railTint, rail, end, 0.42);
        if (fine && inside) {
          if (hot) beam(luminous, rail, end, 0.14);
          if (pulse > 0.35 && r.center.scale < 24) {
            const size = r.center.scale * (1.9 + pulse);
            aura(hot ? '#ffb415a7' : '#4affffa2', b.x, b.y, size, size);
          }
        }
      }
    }

    // Nach der Wange zeichnen, damit die nächste Platte die Nabe nicht anschneidet.
    if (fine && turn > 0.27 && loopAlpha) {
      g.globalAlpha = opacity * loopAlpha * ease((turn - 0.27) / 0.26);
      for (let m = 15; m < 180; m += 15) {
        const q = loopNode(m - 0.32),
          r = loopNode(m + 0.32);
        const a = project(q, 12.65, -0.98),
          b = project(r, 12.65, -0.98);
        const hot = abs(m - 90) <= apexWindow,
          lampColor = hot ? '#ffb826' : lamp;
        if (min(a.depth, b.depth) < 4 || a.x < -50 || a.x > W + 50 || a.y < -50 || a.y > 765) continue;
        const scale = a.scale * (hot ? 1.84 : 1.57);
        bearing(a, b, scale, lampColor);
        if (pulseOn && a.x > -36 && a.x < W + 36) {
          const strength = 0.5 + 0.5 * sin(t * 4 - m * 0.19);
          const reach = scale * (0.98 + 0.65 * strength);
          aura(hot ? '#ffaa16b3' : '#35eeff89', a.x, a.y, reach, reach);
        }
      }
    }

    if (far) {
      g.restore();
      return;
    }
    g.globalAlpha = 1;
    if (live && S.oil?.length && (s < 0 || s > 160))
      oilRoad(follow, (z, x) => project(loopNode(s + z), x), s < 0 ? -s : 385 - s);
    if (s > 140) {
      const n = sectorAt(d) * (gp ? 20 : 12) + 10;
      for (const [j, x] of slotsAt.entries()) {
        const p = project(loopNode(300), x);
        if (p.depth <= 2) continue;
        g.save();
        g.globalAlpha = ease((s - 140) / 70);
        g.translate(p.x, p.y);
        g.scale(p.scale, p.scale);
        crystal(prize(n, j), t, p.scale);
        g.restore();
      }
    }
    if (live) {
      for (const c of S.c) {
        if (!c.vortex && !c.wave) continue;
        for (const wh of [true, false]) {
          if (wh ? !c.vortex : !c.wave) continue;
          const dist = wh ? c.vd : c.d + min(48, (0.78 - c.wave) * 95);
          const node = loopNode(s + gap(follow, { d: dist }));
          const p = project(node, wh ? c.vx : 0, 0.15);
          if (p.depth <= 4 || p.depth > 187 || p.x < -150 || p.x > W + 150) continue;
          if (wh) {
            g.save();
            g.translate(p.x, p.y);
            g.scale(p.scale, p.scale);
            whirl(t, c.vortex);
            g.restore();
          } else {
            beam('#3c78ff88', project(node, -9, 0.55), project(node, 9, 0.55), 1.75);
            beam('#8ffcff', project(node, -9, 0.6), project(node, 9, 0.6), 0.4);
          }
        }
      }
    }
    // Beide Spuren laufen genau über die projizierten Radaufstandspunkte.
    if (live && effects && turn > 0.32 && !follow.w && follow.v > 42) {
      g.save();
      g.globalAlpha = ease((turn - 0.32) / 0.4);
      const length = (follow.pulse ? 42 : 24) * (effects === 2 ? 1 : 0.68);
      g.lineCap = 'round';
      for (const j of [-1, 1]) {
        let a;
        for (let i = 0; i <= 14; i++) {
          const q = i / 14;
          const p = project(loopNode(s - length * (1 - q)), follow.x + j * 1.1, 0.25);
          if (a) {
            g.globalAlpha = q * q * ease((turn - 0.32) / 0.4);
            beam(follow.pulse ? '#00eaff75' : '#ff6f1f80', a, p, 2.1 * q);
            beam(follow.pulse ? '#7effff' : '#ffda5a', a, p, 0.62 * q);
            if (detail) beam('#ffffec', a, p, 0.19 * q);
          }
          a = p;
        }
      }
      if (follow.pulse > 1.42 && effects === 2) {
        const phase = (2 - follow.pulse) / 0.58,
          p = project(loopNode(90), follow.x, 1.8);
        g.globalAlpha = sin(phase * PI) * 0.61;
        const size = p.scale * (5 + phase * 28);
        ring('#62ffff8c', p.x, p.y, size, size, 12);
        ring('#fff', p.x, p.y, size, size, 2);
      }
      g.restore();
    }
    const racers = [];
    function add(c, own) {
      const m = s + gap(follow, c);
      if (m < -205 || m > 380 || (!own && c.w) || (m <= 180 && !loopAlpha) || (m < s - 5 && turn < 0.12))
        return;
      const p = project(loopNode(m), c.x);
      if (p.depth < 4 || p.x < -160 || p.x > W + 160) return;
      racers.push({ p, m, c, own });
    }
    if (live) {
      for (const q of S.c) add(q.i === follow.i ? follow : pose(q), q.i === follow.i);
    } else {
      for (const [i, q] of S.c.entries()) {
        const k = mod((effects ? t * 48 : 110) - i * 37, 300) - 58;
        add({ ...q, d: 450 + k, w: 0, j: 0, x: ((i % 3) - 1) * 3.5, b: i % 2 }, false);
      }
    }
    const best = live && personal && !S.c[me].w ? replay(S.t) : null;
    if (best && abs(best.d - d) > 1 && abs(best.d - d) < 105) add(best, false);
    const sideMix = ease((turn - 0.23) / 0.14);
    const hero = project(scene, follow.x);
    for (const { p, m, c, own } of racers.sort((a, b) => (a.own ? 1 : b.own ? -1 : b.p.depth - a.p.depth))) {
      const near = abs(p.x - hero.x) < hero.scale * 7 && abs(p.y - hero.y) < hero.scale * 4.2;
      const alpha = (own ? 1 : c.ghost ? 0.38 : near && live ? 0.23 : 0.98) * (m <= 180 ? loopAlpha : 1);
      if (sideMix < 1) {
        g.save();
        g.globalAlpha = alpha * (1 - sideMix) * (own ? 1 : ease((p.depth - 7) / 2));
        kart(c, p.x, p.y, p.scale, own, t, (turn * PI) / 2);
        g.restore();
      }
      if (!sideMix) continue;
      const before = project(loopNode(m - 0.2), c.x),
        after = project(loopNode(m + 0.2), c.x);
      const spin = Math.atan2(after.y - before.y, after.x - before.x);
      const size = vehicleScale * p.scale * (1 + (own ? 3.25 : 1.13) * turn);
      g.save();
      g.globalAlpha = sideMix * alpha;
      g.translate(p.x, p.y);
      g.rotate(spin);
      g.scale(size / 100, size / 100);
      oval('#080e2d99', 0, -4, 185, 19);
      if (
        !(carGT ? gt : fennec).naturalWidth &&
        effects &&
        (c.b || c.comet || c.duck || c.pulse || c.surge)
      ) {
        const tail = 360 + 40 * sin(t * 52 + c.i);
        poly('#0094ff99', -114, -12, -tail * 1.4, -45, -120, -94);
        poly('#4bfaff', -133, -31, -tail, -56, -110, -82);
        poly('#ffffdf', -121, -38, -tail * 0.8, -51, -116, -74);
      }
      if (c.h || c.phase) ring(c.phase ? '#d883ff' : '#65ffff', 0, -98, 212, 151, 8);
      g.imageSmoothingQuality = 'medium';
      if (!fennecKart(c, (turn * PI) / 2, own, t, size))
        layer('side' + c.i + colors[c.i], 380, 240, -190, -230, 380, 240, () => {
          g.translate(190, 230);
          sideKart(c.i);
        });
      g.restore();
      if (own && sideMix > 0.5) {
        const x = p.x + sin(spin) * ((c.duck ? 3.5 : 2.79) * size + 16),
          y = p.y - cos(spin) * ((c.duck ? 3.5 : 2.79) * size + 16);
        g.save();
        g.globalAlpha = sideMix;
        g.save();
        g.translate(x, y);
        g.rotate(spin);
        poly('#ffe04c', -7, 11, 7, 11, 0, 18);
        g.restore();
        poly('#ffe04c', x - 19, y - 12, x + 23, y - 12, x + 18, y + 12, x - 24, y + 12);
        label('DU', x, y + 6, 17, '#0c1434', 'center', false);
        // Bei einem Rad-an-Rad-Duell zeigt die Seitenkamera beide Karts
        // übereinander. Die Nummern am eigenen Schild markieren ihre Spuren.
        let links = 0,
          rechts = 0;
        for (const r of racers) {
          if (r.own || r.c.ghost || abs(r.m - m) > 5.4) continue;
          const left = r.c.x < c.x,
            off = left ? -(38 + 26 * links++) : 38 + 26 * rechts++;
          if (x + off < 13 || x + off > W - 13) continue;
          oval('#081131', x + off, y, 13);
          ring(colors[r.c.i], x + off, y, 11, 11, 2);
          label(r.c.i + 1, x + off, y + 5, 14, '#fff', 'center', false);
        }
        g.restore();
      }
    }
    g.restore();
  }

  function skyBonus(c) {
    const bonus = max(c.halo, c.pulse ? c.pulse - 0.8 : 0);
    if (bonus > 0 && effects) {
      const age = (1.2 - bonus) / 1.2;
      g.save();
      g.globalAlpha = 1 - ease(age);
      // Funken bleiben am Bildrand und lassen den Blick auf das nächste Ziel frei.
      for (let i = 0; i < (detail ? 36 : 14); i++) {
        const a = TAU * rand(i * 3 + 18),
          p = rand(i + 111) * 0.33 + 0.48 + age * 0.65;
        const x = W * 0.5 * (1 + cos(a) * p),
          y = 365 + 380 * p * sin(a);
        star(x, y, 2 + rand(i + 70) * 6, i % 2 ? '#ffda3d' : '#ffffd9');
      }
      g.restore();
    }
  }

  // Der Materialpass liegt unter den Markierungen und Fahrzeugen.
  // Das separate Fahrbahnmaterial wird im Studio-Modus zugeschaltet.
  let roadPass = null,
    renderLabel = '';
  function stopStudio() {
    if (roadPass) roadPass.dispose();
    roadPass = null;
    renderLabel = '';
    $('gpuInfo').hidden = true;
  }
  function useStudio() {
    if ($('gfx').selectedIndex !== 3) {
      stopStudio();
      return;
    }
    $('gpuInfo').hidden = false;
    try {
      if (!roadPass) roadPass = makeRoadPass();
      renderLabel = roadPass.label;
      put('gpuInfo', renderLabel + ' · F zeigt die Bildrate. Bei Rucklern „Automatisch“ wählen.');
    } catch {
      stopStudio();
      $('gfx').selectedIndex = 0;
      detail = 2;
      resize();
      $('gpuInfo').hidden = false;
      put('gpuInfo', 'WebGL 2 nicht verfügbar. Das Rennen läuft mit automatischer Grafik weiter.');
    }
  }
  function makeRoadPass() {
    const canvas = document.createElement('canvas');
    const gl = canvas.getContext('webgl2', {
      alpha: true,
      depth: false,
      stencil: false,
      antialias: false,
      premultipliedAlpha: true,
    });
    if (!gl) throw Error();
    // Nur lokal zwischen Software-Renderer und Hardwarehinweis unterscheiden.
    // Der Gerätename wird weder gespeichert noch an Mitspieler gesendet.
    const dbg = gl.getExtension('WEBGL_debug_renderer_info');
    const renderer = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '';
    const label =
      'WebGL 2 · ' +
      (/swiftshader|llvmpipe|softpipe|software|basic render|lavapipe|swrast/i.test(renderer)
        ? 'Software'
        : /nvidia|geforce|radeon|apple (gpu|[am]\d)|mali|adreno|intel|powervr|amd/i.test(renderer)
          ? 'GPU erkannt'
          : 'Gerät unbekannt');
    const onCPU = label.endsWith('Software');
    let quality = onCPU ? 0.53 : 1.25,
      slowSamples = 0;
    const program = gl.createProgram();
    function shader(type, source) {
      const code = gl.createShader(type);
      gl.shaderSource(code, source);
      gl.compileShader(code);
      gl.attachShader(program, code);
      gl.deleteShader(code);
    }
    shader(
      gl.VERTEX_SHADER,
      `#version 300 es
    layout(location=0) in vec3 screenPos;
    layout(location=1) in vec2 asphalt;
    out vec2 meters;
    void main(){
      meters=asphalt;
      gl_Position=vec4(screenPos.xy,0.0,1.0)*screenPos.z;
    }`,
    );
    shader(
      gl.FRAGMENT_SHADER,
      `#version 300 es
    precision highp float;
    in vec2 meters;
    out vec4 pixel;
    uniform vec4 scene;
    uniform vec3 view;
    uniform sampler2D grain;
    uniform sampler2D bay;
    uniform sampler2D bridge;
    uniform sampler2D city;
    vec3 reflection(float n, vec2 uv){
      if(n>5.5)return textureLod(city,vec2(clamp(uv.x,.014,.986),uv.y),2.4).rgb;
      vec2 place=vec2(clamp(uv.x,.014,.986),(clamp(uv.y,.06,.63)+floor(n*.5))/3.);
      return mod(n,2.) < .5 ? textureLod(bay,place,3.8).rgb : textureLod(bridge,place,3.8).rgb;
    }
    void main(){
      float x=gl_FragCoord.x/view.x, y=1.-gl_FragCoord.y/view.y;
      float v=clamp((y-.12)*1.18,0.,1.);
      float lane=abs(meters.x);
      vec3 grit=texture(grain,meters*vec2(.36,.14)).rgb-.5;
      vec3 wear=texture(grain,meters*vec2(.025,.003)).rgb-.5;
      float streak=pow(abs(cos((lane-1.22)*1.13)),11.);
      float wet=clamp(.64+.26*wear.r+.16*grit.b-.13*streak,.26,1.);
      float light=scene.w;
      vec2 p=vec2(view.z+x*.76,.61-v*.46)+.044*wear.xy+.06*grit.xy;
      vec3 env=mix(reflection(scene.x,p),reflection(scene.y,p),scene.z);
      vec3 base=scene.x>5.5?vec3(.086,.118,.167):mix(vec3(.114,.14,.208),vec3(.063,.053,.155),light);
      float rough=.69+.12*grit.y+.16*wear.g;
      float shimmer=pow(1.-v,2.6)*.38+.16;
      vec3 steel=base*rough*(1.11-.16*streak)+env*shimmer*wet;
      float edge=clamp((lane-6.5)/4.,0.,1.);
      float flare=abs(x-.67+.012*wear.r)+.3*v;
      vec3 daylight=scene.x>5.5?vec3(.66,.85,1.):mix(vec3(.96,.84,.63),vec3(.1,.86,1.),light);
      steel+=daylight*exp(-flare*7.)*(.39+grit.g*.31);
      steel+=mix(daylight,vec3(.93,.08,.43),step(0.,meters.x))*pow(edge,3.)*(.05+light*.21)*(1.+.42*grit.x);
      steel+=vec3((grit.r*.105+wear.b*.05)*v);
      float opacity=.88*smoothstep(.105,.185,y);
      pixel=vec4(clamp(steel,0.,1.)*opacity,opacity);
    }`,
    );
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error();
    gl.useProgram(program);
    const scene = gl.getUniformLocation(program, 'scene'),
      view = gl.getUniformLocation(program, 'view');
    const handle = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, handle);
    gl.enableVertexAttribArray(0);
    gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 20, 0);
    gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 20, 12);
    const data = new Float32Array(5 * 2 * 2 * 105);
    gl.bufferData(gl.ARRAY_BUFFER, data.byteLength, gl.DYNAMIC_DRAW);
    const textures = [];
    function texture(unit, name, img) {
      const tx = gl.createTexture();
      textures.push(tx);
      gl.activeTexture(gl.TEXTURE0 + unit);
      gl.bindTexture(gl.TEXTURE_2D, tx);
      if (img) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
      else {
        let seed = 42758;
        const noise = Uint8Array.from({ length: 256 * 256 * 4 }, () => {
          seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
          return seed >>> 24;
        });
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 256, 256, 0, gl.RGBA, gl.UNSIGNED_BYTE, noise);
      }
      gl.generateMipmap(gl.TEXTURE_2D);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
      gl.uniform1i(gl.getUniformLocation(program, name), unit);
    }
    texture(0, 'grain');
    let ready = false;
    function draw(nodes, d, cam, a) {
      if (!ready) {
        if (!panoramas.every((img) => img.complete && img.naturalWidth)) return;
        if (!cityImage.naturalWidth) return;
        texture(3, 'city', cityImage);
        texture(1, 'bay', panoramas[0]);
        texture(2, 'bridge', panoramas[1]);
        ready = true;
      }
      const ratio = min(quality, (onCPU ? 720 : 1680) / W, cv.width / W);
      const w = max(1, Math.round(W * ratio)),
        h = max(1, Math.round(520 * ratio));
      if (w !== canvas.width || h !== canvas.height) {
        canvas.width = w;
        canvas.height = h;
        gl.viewport(0, 0, w, h);
      }
      const unit = long ? 2000 : sky ? sectorSize() : L,
        n = Math.round(d / unit);
      const blend = ease(0.5 + (d - n * unit) / (long ? 128 : sky ? 104 : 62));
      const before = vistaAt(n - 1),
        after = vistaAt(n);
      const night = (before > 3 ? 1 - blend : 0) + (after > 3 ? blend : 0);
      gl.uniform4f(scene, street ? 6 : before, street ? 6 : after, blend, street ? 1 : night);
      gl.uniform3f(view, w, h, 0.12 + 0.07 * Math.tanh(yaw(d) - yaw(d - 82)) + 0.001 * cam);
      let i = 0;
      for (const side of [-1, 1])
        for (const p of nodes) {
          for (const x of [0, side * 10.55]) {
            data[i++] = (2 * (p.x + x * p.s + p.h * side)) / W - 1;
            data[i++] = 1 - (p.y - 200) / 260;
            data[i++] = p.depth;
            data[i++] = x;
            data[i++] = p.n * 2;
          }
        }
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, data, 0, i);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, i / 10);
      gl.drawArrays(gl.TRIANGLE_STRIP, i / 10, i / 10);
      g.drawImage(canvas, 0, 200, W, 520);
    }
    canvas.addEventListener('webglcontextlost', () => {
      if (roadPass?.draw === draw) {
        stopStudio();
        $('gfx').selectedIndex = 0;
        detail = 2;
        resize();
        $('gpuInfo').hidden = false;
        put('gpuInfo', 'Grafikverbindung verloren. Die Automatik übernimmt.');
      }
    });
    return {
      label,
      draw,
      // Nur die Materialebene reduzieren. Anzeige und Spiellogik bleiben unverändert.
      adapt(fps, p95) {
        if (fps >= 48 && p95 < 38) {
          slowSamples = 0;
          return;
        }
        quality = max(0.34, quality * 0.72);
        if (fps < 31 || p95 > 72) slowSamples++;
        else slowSamples = 0;
        if (slowSamples >= 2) {
          stopStudio();
          $('gfx').selectedIndex = 0;
          detail = fps < 26 ? 0 : 1;
          resize();
          $('gpuInfo').hidden = false;
          put('gpuInfo', label + ' · Niedrige Bildrate. Die Automatik übernimmt.');
          if (showPerf) put('meter', 'Grafik · Automatisch · ' + Math.round(fps) + ' FPS');
        }
      },
      dispose() {
        gl.deleteBuffer(handle);
        gl.deleteProgram(program);
        for (const tx of textures) gl.deleteTexture(tx);
        gl.getExtension('WEBGL_lose_context')?.loseContext();
      },
    };
  }
  // Lichtbänder auf der Piste auch ohne WebGL. Fernes Licht wird zum Fluchtpunkt hin breiter.
  function roadLight(d, nodes, lane, cam, a) {
    if (roadPass) {
      try {
        roadPass.draw(nodes, d, cam, a);
      } catch {
        stopStudio();
        $('gfx').selectedIndex = 0;
        detail = 2;
        resize();
        $('gpuInfo').hidden = false;
        put('gpuInfo', 'Material konnte nicht geladen werden. Die Grafik läuft automatisch weiter.');
      }
    }
    if (street) {
      slickRoad(d, nodes, cam);
      return;
    }
    if (!detail) return;
    for (const sign of [-1, 1]) {
      lane(sign, 8.4, 10.42, ['#acefff14', '#ff92592b', sign > 0 ? '#fe65c928' : '#5fdaff27'][a]);
      lane(sign, 9.8, 10.42, ['#acffff22', '#ffac5c2b', '#acfcff2d'][a]);
      lane(sign, 10.31, 10.42, sign > 0 ? '#ffb8b970' : '#85f1ff79');
      lane(sign, 10.01, 10.16, '#10203c33');
    }
    if (roadPass) return;
    const col = ['#b0ecff', '#ffad75', '#af80ff'][a];
    const wash = grad(270, 340, col + '55', col + '12', col + '00');
    for (const j of [-1, 1]) lane(j, 0, 10.42, wash);
  }
  // Randabdunklung und Streulicht liegen hinter den Anzeigen.
  function optics(a, d, cam) {
    if (!detail || !effects) return;
    g.save();
    const dusk = a === 1,
      night = a === 2;
    const x =
      clip(
        (night ? 0.29 : dusk ? 0.77 : 0.68) - Math.tanh(yaw(d) - yaw(d - 82)) * 0.07 + cam * 0.001,
        0.1,
        0.9,
      ) * W;
    const sun = street ? '#b1e3ff' : dusk ? '#ff9938' : night ? '#a772ff' : '#fff0ba';
    const radial = g.createRadialGradient(x, dusk ? 158 : 114, 0, x, dusk ? 158 : 114, 460);
    radial.addColorStop(0, sun + (dusk ? '37' : night ? '26' : '2c'));
    radial.addColorStop(0.35, sun + '12');
    radial.addColorStop(1, sun + '00');
    rect(radial, 0, 0, W, 620);
    const shadows = g.createLinearGradient(0, 0, 0, 720);
    shadows.addColorStop(0, '#06183229');
    shadows.addColorStop(0.29, '#0e195100');
    shadows.addColorStop(0.62, '#060d2c00');
    shadows.addColorStop(1, '#050b24a0');
    g.globalAlpha = 0.71;
    rect(shadows, 0, 0, W, 720);
    g.restore();
  }

  // Der Hafen liegt abseits der Fahrbahn. Licht und Spiegelungen der Bühnen
  // und Yachten entstehen einmal pro Tageszeit in einem gemeinsamen Bild.
  function harborClub(vip, time) {
    const night = time === 2,
      sunset = time === 1;
    const white = ['#fffcdf', '#ffd6a5', '#d3e6ff'][time];
    const hull = grad(
      203,
      87,
      white,
      night ? '#777ece' : sunset ? '#fe9070' : '#bfdfef',
      night ? '#352e79' : '#3e7ba2',
    );
    const glass = grad(138, 101, '#123157', night ? '#9250e2' : sunset ? '#ed7658' : '#50cddf', '#17234c');
    const paint = ['#ec2557', '#ee3444', '#ed2ebe'][time],
      neon = ['#04ebee', '#ffbb36', '#39ffff'][time];
    const navy = '#101936';
    function fill(c, d) {
      g.fillStyle = c;
      g.fill(new Path2D(d));
    }
    function line(c, w, d) {
      g.strokeStyle = c;
      g.lineWidth = w;
      g.stroke(new Path2D(d));
    }
    function crowd(x, y, count, seed) {
      const shirts = ['#ff5f45', '#ffd82d', '#22f5dc', '#54c1ff', '#ff5599', '#fbfdff'];
      for (let i = 0; i < count; i++) {
        const k = seed + 13 * i,
          u = x + i * 13,
          h = y - rand(k) * 7;
        const coat = shirts[floor(rand(k + 2) * 6)];
        if (rand(k + 4) > 0.63) line(coat, 4, 'M' + (u - 8) + ' ' + (h - 21) + 'l8 13 8 -15');
        oval(coat, u, h - 4, 6, 9);
        oval(navy, u, h - 14, 5.6, 6);
        oval(k % 3 ? '#ffc486' : '#a35836', u, h - 12, 4.3, 4.7);
        if (k % 2) rect(coat, u - 5.5, h - 18, 12, 4);
      }
    }
    function bunting(x, y, width, sag) {
      line(white, 1.8, 'M' + x + ' ' + y + 'q' + width / 2 + ' ' + sag * 2 + ' ' + width + ' 0');
      for (let j = 0; j < 12; j++) {
        const v = (j + 0.5) / 12,
          cx = x + v * width,
          cy = y + sag * 4 * v * (1 - v);
        poly([paint, '#ffdb38', white, neon][j % 4], cx - 8, cy, cx + 8, cy, cx + 2, cy + 21);
      }
    }
    if (!vip) {
      // Motoryacht in Dreiviertelansicht mit Sonnendeck und gläserner Brücke.
      fill(hull, 'M32 208 Q214 247 606 182 L565 252 Q531 278 441 292 L64 280 Z');
      fill(navy, 'M50 242 Q310 273 593 205 L573 242 Q325 284 54 263Z');
      fill(paint, 'M60 267Q332 290 574 241L561 256Q391 302 60 277Z');
      fill(
        grad(182, 112, night ? '#865ecf' : '#679ec8', '#24406d', navy),
        'M473 210Q549 198 606 182 L565 252 Q521 280 441 292Z',
      );
      fill('#ffffff2d', 'M473 209L497 205L453 286L441 292Z');
      line(paint, 6, 'M447 281Q514 274 566 245');
      line('#ffdc64', 3.5, 'M55 235Q293 263 479 216L597 190');
      for (let j = 0; j < 3; j++) {
        const x = 513 + 25 * j,
          y = 227 - 6 * j;
        oval(white, x, y, 8, 8);
        oval(navy, x + 1, y - 1, 6.3, 6.3);
      }
      fill(white, 'M53 218L87 177L183 171L212 125L317 120Q356 124 418 202L577 188Q243 251 53 218Z');
      fill(glass, 'M90 210L120 183L368 170Q396 174 417 204Q243 224 90 210Z');
      fill(glass, 'M186 167 L214 133L318 128 L368 161 Z');
      for (let j = 0; j < 6; j++)
        poly(
          '#dddfffaa',
          133 + j * 41,
          180 - j,
          139 + j * 41,
          180 - j,
          131 + j * 41,
          217 - j,
          122 + j * 41,
          217 - j,
        );
      fill(white, 'M65 178L275 162L391 161L402 173L132 185Z');
      fill(navy, 'M163 125Q202 110 315 116L351 130L186 136Z');
      fill(white, 'M155 125Q204 104 317 113L353 127L176 128Z');
      fill(navy, 'M200 113L222 74L240 73L265 111Z');
      rect('#9ae8ff', 213, 82, 33, 6);
      line(navy, 5, 'M226 76V23 M205 61H253 M272 112V69');
      oval(white, 272, 69, 16, 15);
      oval(white, 246, 101, 9, 10);
      line(white, 2.5, 'M38 208L41 180 M350 210L605 181V154 M433 203V184L605 154 M487 195V175 M546 181V164');
      for (let j = 0; j < 8; j++) oval(neon, 102 + 43 * j, 255 - 0.00034 * (j * 43 - 100) ** 2, 11, 4.5);
      line(neon, 4, 'M68 225Q341 244 604 183 M69 181L393 163');
      crowd(89, 171, 8, 69);
      crowd(449, 198, 4, 184);
      bunting(228, 49, 237, 48);
      line(navy, 3, 'M465 49L482 188');
      line(white, 2.5, 'M432 198L577 175M432 204L573 182 M78 173L193 165 M99 172V159 M175 166V152');
      fill(paint, 'M464 42q32 -21 62 -4l-15 13 17 7q-30 -9 -62 6Z');
      fill(neon, 'M227 23Q195 6 157 27L171 39L162 52Q196 36 227 52Z');
      fill(hull, 'M46 281L436 292L563 255L510 285L438 297L79 293Z');
    } else {
      // Schwimmende Tribüne mit gespanntem Doppeldach und zwei Zuschauerrängen.
      fill(navy, 'M18 241L61 126L539 119L623 222L590 280L521 297L34 290Z');
      fill('#42558c', 'M55 134H507L581 251H28Z');
      fill('#152353', 'M504 134L541 113L618 218L581 251Z');
      for (let j = 0; j < 4; j++) {
        const y = 163 + j * 25;
        crowd(81 - j * 8, y, 32 + j * 2, 251 * j + 15);
        rect('#152047', 64 - j * 7, y, 456 + j * 14, 5);
      }
      fill(grad(49, 90, '#27305b', '#633496', '#171b44'), 'M41 119L108 72L542 76L594 101L509 142L89 145Z');
      for (const x of [75, 285, 495]) line(white, 4, 'M' + x + ' 142V28');
      bunting(75, 31, 210, 21);
      bunting(285, 31, 210, 21);
      fill(white, 'M16 119Q59 100 76 48Q169 132 285 47Q403 119 496 46Q543 95 595 101L512 125Z');
      fill(
        grad(47, 74, paint, '#cd0c4c'),
        'M16 119Q59 100 76 48Q86 99 128 119L237 119Q270 101 285 47Q303 100 329 120L434 121Q474 105 496 46Q508 108 551 114L512 125Z',
      );
      fill('#363576', 'M496 46Q543 95 595 101L551 114Q510 97 496 46Z');
      line(neon, 6, 'M16 119L512 125L595 101');
      for (const x of [54, 282, 503]) {
        line(white, 6, 'M' + x + ' 118L' + (x - 23) + ' 241');
        glow(x, 135, 29, night ? '#72fffeb8' : '#ffe4af83');
        oval('#fffda4', x, 135, 8, 5);
      }
      fill(paint, 'M23 226H528L621 207L614 252L527 279L25 274Z');
      fill('#841b68', 'M528 226L621 207L614 252L527 279Z');
      fill(white, 'M16 272L529 276L614 246L610 259L528 290L21 283Z');
      label('COAST', 200, 265, 36, '#ffffff', 'center', false);
      label('RUSH', 317, 265, 36, '#ffea62', 'center', false);
      for (const x of [45, 390])
        for (let j = 0; j < 6; j++) rect(white, x + 14 * j, 232 + (j % 2) * 15, 15, 15);
      g.save();
      g.translate(573, 243);
      g.transform(1, -0.27, 0, 1, 0, 0);
      label('VIP', 0, 8, 27, '#ffe463', 'center', false);
      g.restore();
      line(neon, 4, 'M22 289L522 297L600 274');
      // Kopf des seitlichen Windsegels in Streckenfarben.
      line(navy, 6, 'M568 214L579 39');
      fill(grad(22, 157, neon, '#1847b7', navy), 'M572 179L580 27Q643 28 614 191Z');
      fill(white, 'M582 118L598 94L612 124L597 113Z M583 88L599 64L613 94L598 83Z');
      line(neon, 4, 'M580 27Q643 28 614 191L572 179');
    }
    if (night) {
      for (let i = 0; i < 8; i++) {
        const x = 76 + i * 63,
          y = vip ? 282 : 234 - (i - 3) ** 2 * 1.5;
        glow(x, y, 33, i % 3 ? '#61f1ff9d' : '#ff56ca96');
        oval(white, x, y, 5, 2);
      }
    }
    // Schmale gebrochene Farbspuren unterhalb der Wasserlinie.
    for (let i = 0; i < 27; i++) {
      const y = 302 + i * 4;
      g.globalAlpha = 0.34 * (1 - i / 27);
      g.drawImage(g.canvas, 0, 292 - i * 7, 640, 6, sin(i * 11) * (5 + i * 0.5), y, 640, 3.8);
    }
    g.globalAlpha = 1;
  }

  const clubBerths = [
    [265, -48, 0],
    [229, 38, 1],
    [146, -49, 1],
    [83, 39, 0],
    [61, -46, 0],
  ];
  function festival(d, proj, t) {
    if (!sky || !live) return;
    const leg = floor((d + 165) / sectorSize()),
      s = d - leg * sectorSize();
    if (s > 208 || leg < 0 || leg > 6) return;
    const light = floor(vistaAt(leg) / 2);
    const calm = !detail || !effects;
    const fade = ease((s + 165) / 36) * ease((208 - s) / 25);
    if (!fade) return;
    const sign = leg % 2 ? -1 : 1;
    for (const [meter, berth, stand] of clubBerths) {
      if ((leg % 3 === 1 && meter === 146) || (leg % 3 === 2 && meter === 83)) continue;
      const z = meter + 8 - s;
      if (z < 20 || z > 190) continue;
      const p = proj(z);
      const side = Math.sign(berth) * sign;
      const x = W / 2 + p.s * (berth * sign + 14 * Math.tanh((p.x - W / 2) / (14 * p.s)));
      const unit = p.s * (stand ? 0.052 : 0.059);
      if (x + 320 * unit < -12 || x - 320 * unit > W + 12) continue;
      const phase = calm ? 0 : t * 1.3 + meter;
      const y = p.y + p.s * 5.3 + (calm ? 0 : sin(phase) * p.s * 0.12);
      g.save();
      g.globalAlpha *= fade * ease((190 - z) / 47) * ease((z - 20) / 12);
      g.translate(x, y);
      g.scale((stand ? 1 : -side) * unit, unit);
      if (!calm) g.rotate(0.006 * sin(phase));
      oval('#071b443d', 0, 1, 301, 13);
      layer('club' + stand + light, 640, 412, -320, -297, 640, 412, () => harborClub(stand, light));
      if (!calm) {
        if (stand && effects > 1) {
          // Kurzer Lichtreflex im Publikum, synchron mit der Spielzeit.
          const k = t * 1.25 + meter;
          const r = max(0, 1 - 10 * Math.abs(mod(k, 1) - 0.5)) * 17;
          if (r > 0) star(-225 + 390 * rand(floor(k)), -133 + 45 * rand(floor(k) + 1), r, '#fffef5');
        }
        for (let i = 0; i < 12; i++) {
          const f = mod(t * 0.34 + i * 0.284, 1);
          g.fillStyle = light === 2 ? '#baf5ff8c' : '#fffedbaa';
          g.fillRect(666 * rand(i + 20) - 332 + 9 * sin(phase + i), 4 + 48 * f, 10 + 53 * f, 1.8 * (1 - f));
        }
      }
      g.restore();
    }
  }

  // Der Nullpunkt bleibt auf der Fahrbahn. Nur die Boje hebt sich vom Schatten ab.
  function reefCrab(t, seed, size) {
    const ink = '#321636',
      ruby = '#a0113d',
      shine = '#fff3b9';
    const phase = seed * 2.47,
      close = size > 10,
      move = effects && close;
    const beat = effects ? t * 4.2 + phase : 0;
    const flash = effects ? (0.5 + 0.5 * sin(1.8 * beat)) ** 3 : 0.75;
    function shell(path, fill, width = 4.5, edge = ink) {
      const p = new Path2D(path);
      g.lineJoin = 'round';
      g.fillStyle = fill;
      g.fill(p);
      if (width) {
        g.strokeStyle = edge;
        g.lineWidth = width;
        g.stroke(p);
      }
    }
    g.save();
    g.scale(0.01, 0.01);
    oval('#070d285e', 10, 0, 179, 29);
    oval('#070b24a8', 3, -1, 139, 20);
    if (close && detail) {
      aura('#ff9a2d9e', 0, -8, 138, 30);
      ring('#ffd35298', 0, -5, 106, 11, 2.5);
    }
    g.translate(0, move ? 5 * sin(beat) : 0);
    layer('reef-float', 720, 540, -180, -270, 360, 270, () => {
      g.scale(2, 2);
      g.translate(180, 270);
      // Orange Rettungsboje mit Reflexstreifen und leuchtendem Unterboden.
      oval(ink, 0, -45, 124, 29);
      oval('#ff9220', 0, -42, 116, 21);
      oval('#fff3a3', 0, -44, 106, 20);
      const tube = 'M-163 -75C-164 -133 164 -133 163 -75L158 -53C141 -8 -141 -8 -158 -53Z';
      shell(tube, grad(-104, 82, '#ffe370', '#ff9a16', '#ff530b', '#c03915'), 6);
      oval('#802038', 0, -84, 127, 24);
      for (const side of [-1, 1]) {
        g.save();
        g.scale(side, 1);
        shell(
          'M57 -73L97 -77Q118 -59 109 -35L68 -28Q79 -55 57 -73',
          grad(-76, 50, '#fff9de', '#fffdf6', '#a5b1d1'),
          0,
        );
        shell('M130 -75Q152 -68 155 -57L161 -75Q160 -84 146 -91Z', '#fff8ed', 0);
        shell('M35 -70Q100 -70 134 -81Q117 -66 42 -62Z', '#fff0ad', 0);
        // Segmente der Laufbeine und das Gelenk unter der Schere.
        for (let i = 0; i < 3; i++) {
          g.save();
          g.translate(18 * i, -5 * i);
          g.rotate(i * 0.078);
          shell(
            'M32 -120L78 -131Q99 -126 101 -86Q81 -96 74 -110L32 -95Z',
            grad(-130, 46, '#ff8c40', '#fa2036', '#a30f36'),
            3.5,
          );
          oval('#ffb37b', 80, -122, 7, 3);
          g.restore();
        }
        shell(
          'M65 -148Q97 -138 129 -173L152 -151Q118 -97 71 -124Z',
          grad(-163, 46, '#ffb450', '#ff3524', '#980932'),
        );
        g.restore();
      }
      // Panzer, Wangen und das kleine Grinsen.
      oval(ink, 0, -140, 94, 60);
      oval(grad(-199, 118, '#ffb743', '#ff4a27', '#f31c34', '#ae0937'), 0, -141, 89, 56);
      oval('#ff7445', 0, -111, 49, 20);
      oval('#ff915e', 0, -114, 42, 16);
      for (const side of [-1, 1]) {
        oval('#ffe194', side * 75, -160, 6, 4);
        oval('#ff7a80', side * 58, -135, 17, 8);
        oval('#ffc5a0', side * 63, -137, 6, 2.5);
      }
      shell('M-26 -140Q0 -131 26 -140Q21 -113 0 -113Q-21 -113 -26 -140Z', '#53132f', 3);
      shell('M-15 -122Q0 -131 15 -122Q0 -109 -15 -122Z', '#ff7186', 0);
      shell('M-17 -137Q0 -133 17 -137L13 -131H-13Z', '#fffef0', 0);
      // Warnschild vor dem Schwimmring.
      shell('M-8 -101Q0 -113 8 -101L50 -41Q57 -29 43 -28H-43Q-57 -29 -50 -41Z', '#fff7d5', 5);
      shell('M0 -98L43 -36H-43Z', grad(-94, 56, '#fff35d', '#ffac00'), 4, '#d63713');
      poly(ink, -7, -76, 7, -76, 4, -57, -4, -57);
      oval(ink, 0, -48, 5.5);
      // Sockel der Rundumleuchte.
      shell('M-23 -231Q-23 -262 0 -262Q23 -262 23 -231Z', grad(-260, 28, '#fff056', '#ff8a0c', '#fd3c0f'), 4);
      shell('M-27 -234H27L31 -218H-31Z', grad(-234, 18, '#79e7ff', '#26395c'), 4);
      rect('#fffde4', -19, -231, 22, 3);
    });
    // Die Scheren öffnen unabhängig voneinander um das Gelenk.
    for (const side of [-1, 1]) {
      const snap = move ? sin(beat * 1.4 + side * 1.12) : 0;
      g.save();
      g.scale(side, 1);
      g.translate(146, -167 + 6 * snap);
      g.rotate(0.12 * snap);
      layer('reef-claw', 180, 246, -36, -86, 90, 123, () => {
        g.scale(2, 2);
        g.translate(36, 86);
        shell(
          'M-24 20Q-33 -6 -7 -24Q8 -36 -12 -77C41 -73 60 -17 33 14Q6 44 -24 20Z',
          grad(-76, 103, '#ffbd53', '#ff4b22', '#ff1934', '#b10c3a'),
          5,
        );
        shell('M2 -67Q32 -54 35 -25Q22 -49 6 -45Z', shine, 0);
        oval('#ffba83', 34, -12, 4, 6);
        shell('M-22 6Q13 24 36 -2Q12 43 -19 17Z', ruby, 0);
      });
      g.rotate(0.2 * snap);
      layer('reef-pincer', 158, 178, -60, -58, 79, 89, () => {
        g.scale(2, 2);
        g.translate(60, 58);
        shell(
          'M8 16Q-47 37 -48 -50Q-24 -24 -6 -23Q15 -19 8 16Z',
          grad(-49, 70, '#ffba50', '#ff4a23', '#e30d3a'),
          4,
        );
        shell('M-42 -38Q-35 -31 -18 -23Q-36 -14 -42 -38Z', '#ffe08c', 0);
      });
      g.restore();
    }
    const blink = move ? max(0, 1 - abs(mod(t + seed * 0.81, 3.8) - 2) * 12) : 0;
    for (const side of [-1, 1]) {
      g.save();
      g.translate(side * 44, -192);
      g.scale(1, 1 - blink * 0.86);
      layer('reef-eye', 180, 188, -45, -47, 90, 94, () => {
        g.scale(2, 2);
        g.translate(45, 47);
        oval(ink, 0, 0, 43, 45);
        oval(grad(-42, 86, '#ffae4c', '#eb2137', '#ba0b42'), 0, 0, 39, 41);
        oval('#761230', 0, 1, 34, 36);
        oval(grad(-32, 68, '#fff', '#fff', '#cee9ff'), 0, 0, 32, 34);
      });
      g.translate(-side * 5 + (move ? sin(beat * 0.62) * 3 : 0), 3);
      oval('#15132f', 0, 0, 21, 25);
      oval('#16bfe6', 0, 7, 17, 15);
      oval('#122048', 0, -2, 16, 19);
      oval('#fff', -6, -10, 7, 8);
      oval('#b8faff', 8, 4, 3.5);
      g.restore();
    }
    if (close && effects && detail) {
      g.save();
      g.globalAlpha *= 0.4 + 0.6 * flash;
      aura('#ffaf16dd', 0, -247, 74, 57);
      for (const side of [-1, 1])
        poly(shine, side * 28, -252, side * 44, -266, side * 49, -257, side * 30, -247);
      g.restore();
    }
    oval('#ffdf37', 0, -246, 14, 10);
    oval('#ffffe8', -2, -247, 5 + 8 * flash, 4 + 5 * flash);
    g.restore();
  }

  // Sturmkap GP, Panoramaröhre. Die Riffkulisse wird einmal in die Bildablage
  // gezeichnet. Tiere, Licht und gebogene Tragwerke liegen auf getrennten Ebenen.
  function reefBackdrop() {
    rect(grad(0, 515, '#79fff9', '#01bbdb', '#006aa9', '#123274', '#091844'), 0, 0, 1600, 760);
    rect('#091844', 0, 515, 1600, 245);
    glow(834, -120, 622, '#ecffdbb5');
    const gleam = grad(0, 280, '#e2ffff81', '#afffea15', '#9eeeff00');
    for (let i = 0; i < 75; i++) {
      const x = rand(i + 67) * 1850 - 125;
      const y = 150 + rand(i + 161) * 240;
      const X = x + (x - 850) * 0.27;
      poly(gleam, x, -15, x + 3 + rand(i) * 69, -15, X + 73, y, X, y);
    }
    // Vom Wellengang gestreckte Sonnenflecken.
    for (let i = 0; i < 500; i++) {
      const x = 1600 * rand(i + 32),
        y = 137 * rand(i + 22) ** 2;
      const b = 14 + rand(i + 65) * 63;
      g.globalAlpha = (1 - y / 141) * (0.21 + 0.6 * rand(i + 186));
      poly('#f8ffe5', x - b, y, x, y - 4, x + b * 0.74, y + 1, x + b, y - 2, x + b * 0.5, y + 4);
    }
    g.globalAlpha = 1;
    // Gebrochenes Licht auf den Wellen. Die waagerechte Stauchung der
    // Maschen vermittelt den Blick von unten zur Wasseroberfläche.
    const light = grad(0, 122, '#f4ffee8c', '#c2ffed07');
    g.strokeStyle = light;
    g.lineWidth = 2.1;
    g.beginPath();
    for (let i = 0; i < 220; i++) {
      const x = 1600 * rand(i + 778),
        y = rand(i + 733) * 104;
      const w = 15 + 80 * rand(i + 831);
      g.moveTo(x, y);
      g.bezierCurveTo(x + w * 0.27, y - 9, x + w * 0.6, y + 7, x + w, y - 3);
    }
    g.stroke();
    // Hintere, von oben beleuchtete Felsnadeln.
    for (let i = 0; i < 28; i++) {
      const x = rand(i + 532) * 1600,
        y = rand(i + 506) * 175 + 144,
        w = 12 + rand(i + 99) * 66;
      poly('#07569296', x - w, 470, x - w * 0.6, y + 31, x, y, x + w * 0.44, y + 26, x + w, 470);
      poly(
        '#58f9e72a',
        x - w * 0.6,
        y + 31,
        x,
        y,
        x + w * 0.44,
        y + 26,
        x - w * 0.36,
        y + 39,
        x - w * 0.62,
        y + 122,
      );
    }
    for (let i = 0; i < 54; i++) {
      const x = 1600 * rand(i + 50),
        y = 122 + 76 * rand(i + 70),
        r = rand(i + 381) * 4 + 1;
      oval('#00356959', x, y, r * 1.9, r * 0.75);
      poly('#00356959', x - r, y, x - r * 3, y - r, x - r * 3, y + r);
    }
    function coral(x, y, sz, c) {
      g.save();
      g.translate(x, y);
      g.scale(sz, sz);
      g.lineCap = 'round';
      g.lineJoin = 'round';
      g.lineWidth = 10;
      g.strokeStyle = c;
      g.stroke(
        new Path2D(
          'M1 3Q-2 -50 13 -92 M4 -44L-24 -64L-28 -86 M-22 -63L-47 -67L-56 -87 M-8 -55L-5 -74 M9 -73L33 -85L40 -103 M0 -28L37 -51L42 -69 M37 -49L58 -54L64 -68 M8 -76L-3 -98',
        ),
      );
      g.lineWidth = 4;
      g.stroke(
        new Path2D(
          'M-23 -65L-40 -81L-39 -97 M-43 -67L-66 -71L-71 -78 M-13 -55L-9 -77L-16 -87 M-26 -78L-21 -95 M4 -54L21 -58L25 -70 M20 -79L20 -95L29 -103 M42 -53L50 -75 M56 -53L75 -53L88 -70',
        ),
      );
      for (let i = 0; i < 9; i++) {
        const x0 = -54 + 13 * i,
          y0 = -67 - 24 * sin(i * 0.45);
        oval(c + '9a', x0, y0, 3);
        oval('#ffec9490', x0, y0 - 1, 1.6);
      }
      g.lineWidth = 2.5;
      g.strokeStyle = '#fff7e67a';
      g.stroke(
        new Path2D('M-1 0Q-4 -50 11 -92 M4 -46L-22 -66L-26 -86 M9 -75L31 -87L38 -103 M3 -32L35 -55L41 -69'),
      );
      g.restore();
    }
    for (let i = 0; i < 65; i++) {
      const x = rand(53 + i) * 1600;
      const y = 339 + 54 * sin(x * 0.013) + rand(i + 246) * 77;
      const w = 41 + rand(i + 372) * 73;
      if (i % 3 === 1)
        for (let k = 0; k < 7; k++) {
          const v = (k - 3) * 14;
          const top = y - 25 - 88 * rand(62 * i + k);
          g.fillStyle = grad(top, y - top, '#3cecbe', '#10759d', '#1a3068');
          g.beginPath();
          g.moveTo(x, y);
          g.bezierCurveTo(x + v + 25, y - 42, x + v - 17, top + 36, x + v, top);
          g.bezierCurveTo(x + v + 20, top + 47, x + v + 22, y - 19, x, y);
          g.fill();
        }
      if (i % 2)
        coral(
          x,
          y,
          0.46 + 0.76 * rand(i + 325),
          ['#673aa9', '#0ea2b8', '#ff5869', '#fd8f55', '#ac4fdd'][i % 5],
        );
      poly(
        grad(y - 19, 96, '#0f83a0', '#153570', '#071544'),
        x - w,
        y + 128,
        x - w * 0.5,
        y + 9,
        x,
        y - 18,
        x + w * 0.41,
        y - 2,
        x + w,
        y + 132,
      );
      poly('#4cd8c0a9', x - w * 0.5, y + 9, x, y - 18, x + w * 0.41, y - 2, x + 5, y - 7);
    }
    for (let i = 0; i < 750; i++)
      oval(
        i % 5 ? '#e4fff996' : '#68fff3',
        rand(i + 431) * 1600,
        rand(i + 512) * 420,
        0.25 + rand(i + 615) * 1.25,
      );
  }

  function reefManta(x, y, size, p) {
    g.save();
    g.translate(x, y);
    g.scale(size, size);
    g.rotate(-0.14 + 0.06 * sin(p * 0.5));
    const body = grad(-60, 110, '#0a386c', '#153767', '#119bc0');
    // Schlanker Schwanz und die schwingende, nach hinten auslaufende Flossenkante.
    g.strokeStyle = '#06315c';
    g.lineWidth = 2.7;
    g.beginPath();
    g.moveTo(14, 24);
    g.bezierCurveTo(42, 52, 50 + sin(p) * 26, 94, 104 + sin(p) * 23, 99);
    g.stroke();
    for (const j of [-1, 1]) {
      g.save();
      g.scale(j, 1);
      const h = -48 + sin(p) * 36 + j * 9;
      g.beginPath();
      g.moveTo(9, -30);
      g.bezierCurveTo(50, -26, 91, h + 30, 155, h);
      g.bezierCurveTo(128, h + 34, 94, 38, 42, 45);
      g.quadraticCurveTo(37, 46, 6, 29);
      g.closePath();
      g.fillStyle = body;
      g.fill();
      g.beginPath();
      g.moveTo(16, -21);
      g.quadraticCurveTo(89, 0, 139, h + 12);
      g.quadraticCurveTo(66, 30, 16, 27);
      g.fillStyle = '#7cdace';
      g.fill();
      g.beginPath();
      g.moveTo(15, -21);
      g.quadraticCurveTo(55, 3, 101, h * 0.22 + 14);
      g.quadraticCurveTo(62, 31, 20, 21);
      g.fillStyle = '#d7f7e7';
      g.fill();
      for (let i = 0; i < 5; i++) oval('#186188', 32 + i * 5, 13 + (i % 2) * 4, 1.4 + i * 0.22);
      g.restore();
    }
    g.fillStyle = body;
    g.fill(
      new Path2D(
        'M-32 -27Q-25 -38 -27 -51Q-14 -50 -16 -32Q0 -35 16 -32Q15 -50 27 -51Q24 -41 32 -27Q39 -1 18 32L0 44L-21 32Q-39 0 -32 -27Z',
      ),
    );
    g.fillStyle = '#d7f7e7';
    g.fill(new Path2D('M-24 -43L-16 -26Q0 -22 16 -26L24 -43Q35 -1 20 21L0 39L-21 22Q-34 -1 -24 -43Z'));
    for (const j of [-1, 1]) {
      oval('#061944', j * 29, -24, 5.2, 4);
      oval('#9ef4f2', j * 29 - 1, -25, 2.1);
      for (let i = 0; i < 5; i++) oval('#4287a0', j * (15 - i), -12 + i * 4, 5 - i * 0.55, 1.2);
    }
    g.restore();
  }

  function reefShoal() {
    for (let i = 0; i < 16; i++) {
      const x = 35 + 247 * rand(i + 292),
        y = 25 + 66 * rand(i + 42);
      const r = 5 + 8 * rand(i + 67);
      const tint = i % 3 ? '#ffb130' : '#ff6441';
      poly(tint, x - r * 0.6, y, x - r * 1.8, y - r * 0.8, x - r * 1.58, y, x - r * 1.8, y + r * 0.8);
      oval(tint, x, y, r, r * 0.61);
      oval('#ffeec2', x, y + r * 0.22, r * 0.76, r * 0.31);
      oval('#242d5a', x + r * 0.53, y - r * 0.15, r * 0.16);
      oval('#fff8cd', x - r * 0.12, y, r * 0.12, r * 0.59);
    }
  }

  function reefFade(d) {
    if (!gp || sectorAt(d) % 2 !== 1) return 0;
    const u = partAt(d);
    return ease((u - 315) / 28) * ease((720 - u) / 34);
  }

  function reefTunnel(d, proj, t) {
    const fade = reefFade(d);
    if (!fade) return;
    const u = partAt(d),
      calm = !detail || !effects;
    const tick = calm ? 0 : t;
    const drift = Math.tanh((proj(73).x - W / 2) / W) * 0.11;
    const size = max(1, W / 1280);
    g.save();
    g.globalAlpha *= fade;
    // Die Umgebung bleibt im Freien
    // außerhalb des ersten und im Ausgang des letzten Bogens sichtbar.
    function portal(z, exit) {
      const p = proj(z);
      const r = p.s * (exit ? ease((u - 598) / 45) : 1);
      g.beginPath();
      if (exit) g.rect(-W, -600, W * 3, 2200);
      g.moveTo(p.x - 16.8 * r, p.y + 0.55 * r);
      g.ellipse(p.x, p.y - 3 * r, 16.8 * r, 12.6 * r, 0, Math.PI, TAU);
      g.lineTo(p.x + 16.8 * r, p.y + 0.55 * r);
      g.closePath();
      g.clip('evenodd');
    }
    g.save();
    if (u < 383) portal(388 - u, false);
    if (u > 598) portal(max(4, 716 - u), true);
    const width = max(1600, W * 1.36);
    layer('reefLagoon', 1600, 760, (W - width) / 2 + W * drift, -32, width, 780, reefBackdrop);
    if (!calm) {
      const beams = grad(0, 368, '#d7ffe947', '#68ffef00');
      for (let i = 0; i < 9; i++) {
        const x = W * (i * 0.14 + 0.08 * sin(0.31 * t + i * 0.65)) - 0.07 * W;
        const m = x + 124 * sin(0.32 * t + i * 0.34);
        poly(beams, x, 0, x + 17 + (i % 3) * 12, 0, m + 52, 368, m, 365);
      }
    }
    const course = sectorAt(d);
    const pos = sin(tick * 0.23 + course);
    const mx = W * (0.5 + 0.26 * pos + drift);
    reefManta(mx, (W < 600 ? 181 : 144) + sin(tick * 0.68) * 19, min(1.22, W / 865), tick * 2.47);
    if (detail)
      reefManta(
        W * (0.7 - 0.23 * pos + drift),
        185 + sin(tick * 0.48 + 1) * 23,
        0.41 * min(1, W / 890),
        tick * 2.15,
      );
    for (const j of [-1, 1]) {
      g.save();
      g.translate(
        W * (0.5 + j * 0.33 + drift + 0.09 * sin(tick * 0.45 + j)),
        211 + 34 * sin(tick * 0.53 + j),
      );
      g.scale(-j * size * min(1, W / 650), size * min(1, W / 650));
      layer('reefSnapper', 320, 128, -154, -64, 304, 121, reefShoal);
      g.restore();
    }
    if (!calm) {
      g.beginPath();
      for (let i = 0; i < 45; i++) {
        const x = W * rand(i + 431) + 8 * sin(tick + i),
          y = mod(560 * rand(i + 181) - tick * (10 + rand(i) * 15), 560) - 8,
          r = 1 + rand(i + 72) * 4;
        g.moveTo(x + r, y);
        g.arc(x, y, r, 0, TAU);
      }
      g.strokeStyle = '#daffff82';
      g.lineWidth = 1;
      g.stroke();
    }
    // Längsstreben folgen der Kurve zwischen den Tragwerken.
    const near = max(4, 388 - u),
      far = min(716 - u, 165);
    const samples = [];
    for (let z = near; z < far; z += detail ? 5 : 10) samples.push(proj(z));
    if (near < far) samples.push(proj(far));
    function strip(a, b, j, color) {
      const x1 = j * 16.8 * cos(a),
        y1 = 3 + 12.6 * sin(a);
      const x2 = j * 16.8 * cos(b),
        y2 = 3 + 12.6 * sin(b);
      g.beginPath();
      for (const p of samples) g.lineTo(p.x + x1 * p.s, p.y - y1 * p.s);
      for (let i = samples.length - 1; i >= 0; i--) {
        const p = samples[i];
        g.lineTo(p.x + x2 * p.s, p.y - y2 * p.s);
      }
      g.fillStyle = color;
      g.fill();
    }
    for (const j of [-1, 1]) {
      strip(0.041, 0.125, j, '#152755b3');
      strip(0.074, 0.105, j, '#61fff8cc');
      strip(0.306, 0.324, j, '#91fcff61');
      strip(0.324, 0.383, j, '#91fcff1a');
      strip(0.63, 0.72, j, '#a1eaff2e');
      strip(0.63, 0.64, j, '#edfff780');
      strip(1.07, 1.105, j, '#0d3068');
      strip(1.078, 1.092, j, '#74ffff');
      if (detail) strip(1.105, 1.235, j, '#d9ffff20');
      // Der Sockel verankert die Tragwerke am Fahrbahnrand.
      g.beginPath();
      for (const p of samples) g.lineTo(p.x + j * 17.2 * p.s, p.y - 0.2 * p.s);
      for (let i = samples.length - 1; i >= 0; i--) {
        const p = samples[i];
        g.lineTo(p.x + j * 13.96 * p.s, p.y + 0.64 * p.s);
      }
      g.fillStyle = '#132656';
      g.fill();
      g.lineWidth = 1.6;
      g.strokeStyle = '#60defd';
      g.stroke();
    }
    g.restore();
    // Bögen in Weltkoordinaten mit Schattenkante, Glasfalz und Leuchtstreifen.
    const rib = grad(0, 312, '#202456', '#164a77', '#071538');
    for (let i = 8; i >= 0; i--) {
      const z = 388 + 41 * i - u;
      if (z < 4 || z > 184) continue;
      const p = proj(z);
      const rx = 16.8 * p.s,
        ry = 12.6 * p.s;
      const x = p.x,
        y = p.y - 3 * p.s;
      g.save();
      g.globalAlpha *= ease((184 - z) / 66);
      if (i > 0 && u < 383) portal(388 - u, false);
      g.beginPath();
      g.moveTo(x - rx, p.y + 0.3 * p.s);
      g.ellipse(x, y, rx, ry, 0, Math.PI, TAU);
      g.lineTo(x + rx, p.y + 0.3 * p.s);
      function rim(w, c) {
        g.lineWidth = w * p.s;
        g.strokeStyle = c;
        g.stroke();
      }
      if (i === 0 || i === 8) {
        rim(1.62, '#09244d');
        rim(1.34, '#55ffff');
      }
      rim(0.97, '#c0fffa92');
      rim(0.85, rib);
      rim(0.21, '#118fb6');
      rim(0.095, '#95fffc');
      if (detail) {
        for (const j of [-1, 1]) {
          const h = j > 0 ? -0.69 : Math.PI + 0.69;
          g.beginPath();
          g.ellipse(x, y, rx, ry, 0, h - 0.17, h + 0.17);
          rim(0.52, '#1a2655');
          rim(0.28, i % 3 ? '#63ffef' : '#ff9853');
          rim(0.095, '#fffef4');
          if (z < 89) glow(x + rx * cos(h), y + ry * sin(h), 2.55 * p.s, i % 3 ? '#35faff7f' : '#ffb04e7d');
        }
      }
      g.restore();
    }
    g.restore();
  }

  // Getönte Fahrbahn mit schmalen Spiegelungen der Leuchtbänder.
  function reefLight(d, proj, t) {
    const fade = reefFade(d);
    if (!fade) return;
    const u = partAt(d),
      near = max(3, 388 - u),
      far = min(716 - u, 178);
    if (near >= far) return;
    const nodes = [];
    for (let z = near; z < far; z += 5) nodes.push(proj(z));
    nodes.push(proj(far));
    function band(a, b, col) {
      g.beginPath();
      for (const p of nodes) g.lineTo(p.x + p.s * a, p.y);
      for (let i = nodes.length - 1; i >= 0; i--) {
        const p = nodes[i];
        g.lineTo(p.x + p.s * b, p.y);
      }
      g.fillStyle = col;
      g.fill();
    }
    g.save();
    g.globalAlpha *= fade;
    band(-14, 14, grad(270, 385, '#07508f87', '#03497366', '#09679d34'));
    for (const j of [-1, 1]) {
      band(10.12 * j, 14 * j, '#0c3258bc');
      band(13.4 * j, 13.74 * j, '#5cfaff');
      band(5.62 * j, 7.42 * j, '#2cedf321');
      if (detail) band(6.7 * j, 7.42 * j, '#61fff92c');
    }
    if (detail && effects) {
      for (let i = 0; i < 9; i++) {
        const z = 388 + 41 * i - u;
        if (z < 5 || z > 96) continue;
        const p = proj(z);
        const y = p.y;
        const h = min(23, 3300 / (z * z)) * (1 + 0.18 * sin(t * 1.8 + i * 1.71));
        const fill = grad(y - h, 2 * h, '#74fff900', '#3efff32f', '#74fff900');
        poly(
          fill,
          p.x - p.s * 7.5,
          y - h,
          p.x + p.s * 7.5,
          y - h,
          p.x + p.s * 7.5,
          y + h,
          p.x - p.s * 7.5,
          y + h,
        );
        if (z < 48) {
          const j = sin(1.8 * t + i) * 2;
          const x = p.x + j * p.s;
          poly(
            '#a3fff31e',
            x - 3.8 * p.s,
            y,
            x - 1.7 * p.s,
            y - 0.5 * h,
            x + p.s * 2.2,
            y + 0.48 * h,
            x + p.s * 4.1,
            y - 0.21 * h,
            x + 2.2 * p.s,
            y + 0.75 * h,
            x - 1.8 * p.s,
            y - 0.19 * h,
          );
        }
      }
    }
    g.restore();
  }

  function nightSky(d, t, cam) {
    const shift = live ? Math.tanh((yaw(d) - yaw(d - 82)) * 0.67 + cam * 0.012) : 0;
    const w = max(1240, 1.28 * W),
      h = live ? max(553, min(644, w / 2)) : 674;
    const x = (W - w) * (0.5 + 0.43 * shift),
      y = (live ? 308 : 357) - (h * 519) / 887;
    rect('#061121', 0, 0, W, 720);
    if (cityImage.naturalWidth) g.drawImage(cityImage, x, y, w, h);
    rect(grad(322, 227, '#03122400', '#0812218a', '#060d18'), 0, 322, W, 420);
  }

  // Kacheln in Fahrbahnkoordinaten statt Bildschirmrauschen. Der Asphalt
  // bewegt sich nur, wenn das Auto fährt. Das Licht folgt der Kamera.
  let gritTile;
  function asphaltTile() {
    if (gritTile) return gritTile;
    const c = document.createElement('canvas');
    const w = (c.width = 1024),
      h = (c.height = 512);
    const ctx = c.getContext('2d'),
      tile = ctx.createImageData(w, h);
    let state = 32786;
    const noise = () => ((state = (Math.imul(1664525, state) + 1013904223) >>> 0) >>> 8) / 16777216;
    for (let x = 0; x < w; x++) {
      const u = x / w,
        grooves = 0.62 + 0.13 * cos(46 * PI * u) + noise() * 0.21;
      const polish = (0.5 + 0.5 * cos(12 * PI * u)) ** 9;
      for (let y = 0; y < h; y++) {
        const j = (x + y * w) * 4;
        const k =
          grooves *
          (1 - 0.27 * polish) *
          (0.78 +
            0.16 * sin(u * 84 + 1.36 * sin((TAU * y) / h) + 0.14 * cos((y * TAU) / 32)) +
            0.23 * noise() +
            0.1 * cos(6 * TAU * u + (TAU * y) / h));
        const grain = noise() ** 4;
        const glint = noise() > 0.99 ? 54 : 0;
        tile.data[j] = k * (23 + grain * 42) + glint;
        tile.data[j + 1] = k * (37 + grain * 48) + glint;
        tile.data[j + 2] = k * (53 + grain * 55) + glint;
        tile.data[j + 3] = 255;
      }
    }
    ctx.putImageData(tile, 0, 0);
    return (gritTile = c);
  }
  function slickRoad(d, nodes, cam) {
    const tile = asphaltTile();
    for (const j of [-1, 1]) {
      g.save();
      g.beginPath();
      for (const p of nodes) g.lineTo(p.x + j * (p.h - 0.015 * p.s), p.y);
      for (let i = nodes.length - 1; i >= 0; i--) {
        const p = nodes[i];
        g.lineTo(p.x + j * (p.h + 10.55 * p.s), p.y);
      }
      g.clip();
      if (!roadPass) {
        g.globalAlpha = detail ? 0.88 : 0.32;
        for (let i = 1; i < nodes.length; i++) {
          const p = nodes[i - 1],
            q = nodes[i],
            dy = p.y - q.y;
          if (q.z > 48 || dy < 0.6 || q.y > 738) continue;
          const dx = p.x - q.x + j * (p.h - q.h);
          g.save();
          g.transform(1, 0, dx / dy, 1, q.x + j * q.h, q.y);
          g.drawImage(tile, 0, mod(-q.n, 16) * 32, 1024, 32, -10.59 * p.s, 0, 21.18 * p.s, dy + 0.75);
          g.restore();
        }
        if (cityImage.naturalWidth) {
          const dx = 0.5 + 0.42 * Math.tanh((yaw(d) - yaw(d - 82)) * 0.67 + cam * 0.012);
          g.globalAlpha = detail ? 0.26 : 0.2;
          g.save();
          g.translate(0, 310);
          g.scale(1, -1);
          g.drawImage(cityImage, (1774 - 1300) * dx, 108, 1300, 439, 0, -65, W, 565);
          g.restore();
        }
      }
      g.globalAlpha = 1;
      for (const p of nodes) {
        if (p.n % 18 || p.z > 91 || p.z < 6) continue;
        const x = p.x + j * (p.h + p.s * 8.34),
          y = p.y,
          s = p.s;
        const warm = mod(floor(p.n / 72), 3) === 1;
        g.save();
        g.transform(1, 0, clip((x - W / 2) / max(60, y - 270), -2.6, 2.6), 1, x, y);
        aura(warm ? '#ff9f507b' : '#79caff73', 0, 0, 1.5 * s, s * 2.14);
        aura(warm ? '#ffd587ad' : '#c0f3ff9d', 0, 0, 0.31 * s, s * 1.36);
        g.restore();
      }
      aura('#bcdeff33', W / 2 + j * W * 0.122, 424, W * 0.23, 111);
      g.restore();
    }
  }
  function nightShowcase(t) {
    const x = W > 0.95 * 720 ? W * 0.704 : W * 0.6,
      y = 499;
    if (!street) {
      rect(grad(363, 357, '#8ba1b1', '#617087', '#26364c'), 0, 363, W, 357);
      rect('#d0edf8', 0, 343, W, 18);
      rect('#38597c', 0, 359, W, 8);
      for (let i = -1; i < W / 62 + 1; i++) {
        rect('#1c3c64', i * 62, 302, 5, 55);
        if (i % 2 === 0) rect('#ff4263', i * 62, 344, 62, 15);
      }
      rect('#213e5c', 0, 301, W, 7);
      rect('#eeffff', 0, 300, W, 3);
      rect('#ffffff4a', 0, 322, W, 2);
      g.save();
      g.globalAlpha = 0.18;
      g.drawImage(asphaltTile(), 0, 0, 1024, 253, 0, 367, W, 353);
      g.restore();
      for (let i = 0; i < 11; i++) {
        const px = (i - 4) * W * 0.23;
        poly(
          i % 2 ? '#ed355c' : '#fff5e6',
          px,
          686,
          px + W * 0.231,
          686,
          px + W * 0.146 + 36,
          622,
          px * 0.95 + W * 0.03,
          622,
        );
      }
      rect(grad(587, 133, '#11243900', '#092139aa'), 0, 587, W, 133);
    } else {
      rect(grad(360, 360, '#02081658', '#071221dc', '#030917'), 0, 360, W, 360);
      g.save();
      g.globalAlpha = 0.44;
      g.drawImage(asphaltTile(), 0, 0, 1024, 253, 0, 368, W, 352);
      g.restore();
      rect(grad(367, 135, '#597d8b55', '#070d1899', '#050e1b33'), 0, 367, W, 353);
      for (let i = 0; i < 10; i++) {
        const x = ((i + 0.4) * W) / 10;
        aura(i % 2 ? '#ffc48b42' : '#4dbee94d', x, 412, 63, 292);
        aura('#c5ecff41', x, 407, 7, 92);
      }
    }
    const r = min(1.5, W / 1110),
      yaw = (40 * PI) / 180;
    g.save();
    g.translate(x, y);
    g.scale(r, r);
    const c = { i: 0, v: 0 };
    if (street) gtPool(c, yaw, true, t, 100);
    g.save();
    g.translate(0, -20);
    g.rotate(-0.112);
    aura('#000316fa', -17, 0, 346, 106);
    oval('#01060bd8', -5, -8, 253, 40);
    for (const x of [-198, -21, 195]) aura('#000109ff', x, 2, 75, 22);
    g.restore();
    aura('#ff1305a2', -199, 35, 110, 177);
    aura('#ff33268a', -127, 35, 25, 225);
    aura('#c1edff72', 238, -46, 137, 55);
    fennecKart(c, yaw, true, t, 100);
    g.restore();
  }
  function drizzle(t, car) {
    if (!detail || !effects) return;
    const rate = live ? min(1, car.v / 66) : 0;
    g.save();
    g.lineWidth = 1;
    g.strokeStyle = '#d7ecff3b';
    g.beginPath();
    const n = effects === 2 ? 84 : 44;
    for (let i = 0; i < n; i++) {
      const wet = rand(i + 56),
        p = mod(t * (0.42 + 0.74 * wet) + rand(i + 198), 1);
      const y = p * 812 - 64,
        x = (W + 186) * rand(i + 538) - 64 - 66 * p;
      const dx = (x - W * 0.5) * rate * 0.05;
      if (live && abs(x - W * 0.5) < W * 0.29 && y > 185 && y < 620) continue;
      g.moveTo(x, y);
      g.lineTo(x + dx - 1.6, y + 6 + wet * 14 + (y - 270) * rate * 0.036);
    }
    g.stroke();
    g.restore();
  }

  // Beleuchtung der Stadtautobahn. Mast, Leuchtkegel und Halos werden pro
  // Lichtfarbe nur einmal gerastert. Der Sockel liegt bei (240, 540).
  function freewayLamp(amber) {
    const tone = amber ? '#ff9c3d' : '#56baff';
    const lamp = amber ? '#ffdf9b' : '#d5f8ff';
    const steel = g.createLinearGradient(234, 0, 246, 0);
    ['#08101d', '#344456', '#101d28', '#050812', '#697b91'].forEach((c, i) => steel.addColorStop(i / 4, c));
    g.fillStyle = steel;
    g.fill(new Path2D('M233 540L236 164Q236 142 219 138L128 118L129 111L222 130Q245 136 244 163L247 540Z'));
    g.strokeStyle = '#9bb5cd9e';
    g.lineWidth = 1.3;
    g.stroke(new Path2D('M234 520L237 161Q237 139 219 136L132 117 M135 111L221 130Q242 134 244 154'));
    g.strokeStyle = '#233341';
    g.lineWidth = 3;
    g.stroke(new Path2D('M238 184L182 128'));
    for (const y of [160, 184, 447, 475]) {
      rect('#020711', 233, y, 14, 6);
      rect('#6b8299', 233, y, 14, 1.5);
    }
    rect('#09101e', 223, 486, 34, 53);
    rect(steel, 231, 484, 18, 50);
    rect('#4c5968', 221, 486, 38, 3);
    rect('#07101b', 217, 529, 46, 11);
    rect('#a2bdcf', 217, 529, 46, 1.3);
    rect(tone, 229, 498, 22, 6);
    rect(lamp, 230, 498, 8, 5);
    rect('#416078', 234, 423, 10, 15);
    for (let i = 0; i < 3; i++) rect('#10202f', 235, 426 + i * 3, 8, 1);
    poly('#070f17', 100, 112, 106, 103, 140, 104, 158, 112, 153, 120, 103, 117);
    poly('#586a75', 102, 108, 106, 103, 140, 104, 158, 112, 129, 108);
    const shaft = grad(119, 419, tone + '32', tone + '0f', tone + '00');
    poly(shaft, 106, 117, 150, 118, 286, 537, -67, 537);
    glow(126, 118, 109, tone + '3a');
    glow(126, 118, 72, tone + '5a');
    glow(126, 118, 39, lamp + '8a');
    const streak = g.createLinearGradient(4, 0, 249, 0);
    streak.addColorStop(0, tone + '00');
    streak.addColorStop(0.5, lamp + 'bf');
    streak.addColorStop(1, tone + '00');
    poly(streak, 4, 117, 123, 115, 249, 118, 126, 121);
    oval(lamp, 126, 118, 23, 5);
    oval('#fffefc', 126, 117, 21.5, 3.2);
    for (let i = 0; i < 3; i++) oval('#ffffff', 112 + i * 14, 117, 4.5, 4.8);
    glow(237, 497, 29, tone + '49');
    oval('#030714aa', 240, 540, 42, 5.2);
  }

  function freewaySign(blue) {
    const metal = g.createLinearGradient(0, 0, 12, 0);
    metal.addColorStop(0, '#1d2633');
    metal.addColorStop(0.32, '#708999');
    metal.addColorStop(0.65, '#2e4054');
    metal.addColorStop(1, '#080e17');
    // Ein Ausleger hält die Tafel über dem äußeren Geländer.
    g.save();
    g.translate(blue ? 67 : 233, 0);
    g.scale(blue ? 1 : -1, 1);
    rect(metal, 0, 30, 12, 265);
    rect('#070d1a', -8, 282, 29, 15);
    rect('#536675', -8, 282, 29, 2);
    rect('#657282', -3, 178, 19, 8);
    poly('#132033', 5, 232, 5, 219, 115, 161, 138, 161);
    poly('#6a8491', 5, 222, 5, 219, 115, 161, 119, 161);
    rect('#142638', -17, 165, 213, 8);
    rect('#94a6ac', -17, 165, 213, 2);
    rect('#a4abb1', 1, 254, 10, 5);
    rect('#030711', 0, 261, 13, 4);
    g.restore();
    rect('#040a15', 9, 41, 284, 127);
    rect('#577086', 12, 40, 277, 3);
    rect(blue ? '#06356a' : '#01534a', 13, 44, 274, 116);
    rect(grad(42, 118, '#071937a1', '#a4ddff29', '#0f263338'), 13, 43, 274, 117);
    g.strokeStyle = '#b7e5ee';
    g.lineWidth = 3;
    g.strokeRect(18, 48, 264, 107);
    for (let x of [68, 224]) {
      rect('#081125', x - 4, 148, 8, 22);
      rect('#364755', x - 22, 166, 44, 6);
      rect('#dceef7', x - 15, 164, 31, 2);
      glow(x, 165, 88, '#abdfff3c');
    }
    // Piktogramm einer Hochstraße und reflektierender Richtungspfeil.
    g.fillStyle = '#e3f3fa';
    g.fill(
      new Path2D(
        'M35 136L56 68H66L58 136Z M72 68H82L103 136H80Z M33 91H105V99H33Z M42 92V84H47V92Z M91 92V84H96V92Z M232 139V91L216 107L208 97L239 64L270 97L261 107L246 91V139Z',
      ),
    );
    g.font = '700 29px system-ui';
    g.textAlign = 'center';
    g.fillText(blue ? 'CITY' : 'PORT', 151, 100);
    g.font = '600 22px system-ui';
    g.fillText(blue ? 'A 08' : 'E 16', 151, 133);
    for (const x of [21, 276]) for (const y of [51, 149]) oval('#405569', x, y, 2);
  }

  // Versiegelte LED-Tafel an der Außenseite der Kurve.
  function streetBend(index, size) {
    g.save();
    g.scale(index, 1);
    const depth = 0.13 + min(0.19, size * 0.0028);
    // Die sichtbare Seitenwand der LED-Kassette verjüngt sich zur Kurve.
    poly('#091322', 1.58, -3.53, 1.58 + depth, -3.42, 1.58 + depth, -1.29, 1.58, -1.17);
    poly('#263345', -1.58, -1.2, 1.58, -1.2, 1.58 + depth, -1.29, -1.58 + depth, -1.34);
    if (detail && size > 9) {
      for (let i = 0; i < 7; i++) rect('#485465', 1.59, -2.83 + i * 0.096, depth * 0.74, 0.028);
      rect('#687181', 1.58, -3.48, depth * 0.86, 0.04);
    }
    g.beginPath();
    g.moveTo(-3, -5);
    g.lineTo(3, -5);
    g.lineTo(3, -1.42);
    g.lineTo(-3, -0.32);
    g.closePath();
    g.clip();
    layer('motorwayBend', 248, 248, -2, -4, 4, 4, () => {
      for (const x of [58, 188]) {
        rect('#111723', x - 6, 118, 12, 130);
        rect('#82919c', x - 6, 118, 3, 130);
        rect('#38455a', x - 3, 118, 3, 130);
        rect('#202734', x - 11, 229, 22, 18);
        rect('#848d93', x - 11, 229, 22, 2);
      }
      rect('#040812', 25, 33, 198, 142);
      rect('#727a85', 27, 33, 194, 4);
      rect('#ddb070', 31, 39, 186, 129);
      rect(grad(38, 120, '#263340', '#11151e', '#090d16'), 34, 42, 180, 123);
      for (const x of [37, 211]) for (const y of [45, 161]) oval('#a6a897', x, y, 1.9);
      for (const x of [51, 122]) {
        const y = 52;
        poly('#d57917', x, y, x + 38, y, x + 75, y + 51, x + 38, y + 102, x, y + 102, x + 37, y + 51);
        glow(x + 45, y + 51, 73, '#ff791f57');
        for (let row = -8; row <= 8; row++)
          for (let k = 0; k < 5; k++) {
            const dx = x + 41 + k * 6 - 4.26 * abs(row);
            oval('#fff2b5', dx, y + 51 + 6.1 * row, 2.55);
          }
      }
      rect('#131b29', 27, 30, 194, 5);
      rect('#a4b2bd', 27, 29, 194, 1.8);
    });
    if (size > 9 && detail) {
      glow(0.12, -2.34, 2.13, '#ffc46f28');
      rect('#b7c3d5', 1.17, -1.01, 0.051, 0.29);
    }
    g.restore();
  }

  function streetSide(side, index, t, size) {
    const k = mod(index, 20);
    const a = mod(floor(index / 8), 3) === 1;
    const sign = (side === 1 && k === 5) || (side === -1 && k === 15);
    const mast = mod(index, 2) === 0;
    if (!mast && !sign) return;
    g.save();
    g.scale(side, 1);
    g.beginPath();
    g.rect(-7, -14, 14, 13.07);
    g.clip();
    if (sign) {
      poly('#152737', -1.32, -5.36, -1.69, -5.2, -1.69, -2.72, -1.32, -2.59);
      poly('#657684', -1.32, -5.36, -1.69, -5.2, 3.46, -5.2, 4.23, -5.36);
      rect('#203141', -0.12, -2.41, 0.26, 1.48);
      rect('#788694', -0.08, -2.41, 0.046, 1.48);
      g.scale(side, 1);
      const x = side === 1 ? -1.49 : -4.51;
      layer('motorwaySign' + side, 300, 300, x, -6, 6, 6, () => freewaySign(side === 1));
      if (size > 9 && detail)
        for (const offset of [-0.13, 2.98]) glow(offset * side, -2.72, 1.1, '#bddfff35');
    } else {
      const tint = a ? '#ffb063' : '#85dfff';
      layer('cityMast' + a, 360, 552, -6, -13.5, 9, 13.8, () => freewayLamp(a));
      if (size > 8 && detail) {
        // Wartungsklappe, Kabelklemmen und seitliche Linsen.
        poly('#152535', 0.11, -3.42, 0.23, -3.36, 0.23, -2.59, 0.11, -2.55);
        rect('#090e19', -0.14, -3.42, 0.255, 0.89);
        rect('#304455', -0.1, -3.39, 0.154, 0.79);
        for (let k = 0; k < 4; k++) rect('#091323', -0.084, -3.31 + k * 0.135, 0.12, 0.044);
        rect(tint, -0.13, -1.87, 0.28, 0.13);
        glow(0, -1.82, 0.74, tint + '52');
        const power = effects ? 0.72 + 0.035 * sin(t + index) : 0.7;
        g.globalAlpha *= power;
        glow(-2.86, -10.53, 2.6, tint + '27');
      }
    }
    g.restore();
  }

  // Seitlich verlaufende Hochstraße mit eigenen Stützen.
  function skylineEdge(d, proj, t) {
    const fade = sky ? ease((abs(partAt(d) - 476) - 253) / 35) : 1;
    if (!fade) return;
    const segment = floor((d + 32) / 540),
      u = d - segment * 540;
    const viaduct = ease((u + 32) / 53) * ease((255 - u) / 69);
    g.save();
    g.globalAlpha *= fade;
    function strip(path, h1, h2, col, dx = 0) {
      g.beginPath();
      for (const p of path) g.lineTo(p.x, p.y - p.s * h1);
      for (let i = path.length - 1; i >= 0; i--) {
        const p = path[i];
        g.lineTo(p.x + p.s * dx, p.y - p.s * h2);
      }
      g.fillStyle = col;
      g.fill();
    }
    if (viaduct > 0) {
      const side = segment % 2 ? 1 : -1;
      function point(z) {
        const p = proj(z);
        const v = (p.x - W * 0.5) / p.s;
        p.x = W * 0.5 + p.s * (10 * Math.tanh(v / 10) + side * (35 + 0.00145 * (u + z - 115) ** 2));
        return p;
      }
      g.save();
      g.globalAlpha *= viaduct;
      const bridge = [];
      for (let z = 12; z <= 180; z += 8) bridge.push(point(z));
      const concrete = g.createLinearGradient(0, 175, 0, 395);
      concrete.addColorStop(0, '#06101f');
      concrete.addColorStop(0.47, '#23334a');
      concrete.addColorStop(1, '#090f1c');
      const last = bridge[bridge.length - 1];
      for (const f of [0.7, 0.46, 0.22, 0.015]) {
        const p = { x: last.x - side * (1 - f) * W * 0.13, y: 270 + (last.y - 270) * f, s: f * last.s };
        bridge.push(p);
        rect('#0a1622', p.x - p.s, p.y - 7 * p.s, 2 * p.s, 12 * p.s);
      }
      for (let n = floor((d + 186) / 42); n * 42 - d >= 10; n--) {
        const p = point(n * 42 - d);
        if (p.x < -14 * p.s || p.x > W + 14 * p.s) continue;
        const { x, y, s } = p;
        const water = y + 4.2 * s;
        poly(
          concrete,
          x - 1.23 * s,
          water,
          x - 1.23 * s,
          y - 2.6 * s,
          x - 5 * s,
          y - 6.8 * s,
          x + 5 * s,
          y - 6.8 * s,
          x + 1.23 * s,
          y - 2.6 * s,
          x + 1.23 * s,
          water,
        );
        poly(
          '#080c16d8',
          x - 0.36 * s,
          water,
          x - 0.36 * s,
          y - 2.6 * s,
          x + 3 * s,
          y - 6.8 * s,
          x + 5 * s,
          y - 6.8 * s,
          x + 1.23 * s,
          y - 2.6 * s,
          x + 1.23 * s,
          water,
        );
        rect('#4e6373', x - 1.23 * s, y - 2.6 * s, 0.09 * s, 6.8 * s);
        oval('#102131c9', x, water, 1.96 * s, 0.29 * s);
        if (detail) glow(x - 1.23 * s, y - 2.5 * s, 4.6 * s, '#d781322c');
      }
      strip(bridge, 6.4, 8.7, '#060e1c');
      strip(bridge, 7.2, 8.7, concrete);
      strip(bridge, 7.1, 7.24, '#8ea7be');
      strip(bridge, 8.45, 8.65, '#b2cddf');
      strip(bridge, 6.38, 6.5, '#a96738');
      strip(bridge, 8.74, 9.12, '#060f20');
      if (detail)
        for (let n = floor((d + 168) / 6); n * 6 - d > 12; n--) {
          const p = point(n * 6 - d);
          if (p.x < -p.s || p.x > W + p.s) continue;
          rect('#050d17a8', p.x, p.y - 8.45 * p.s, 0.09 * p.s, 2.07 * p.s);
          if (!(n % 3)) {
            rect('#ffbb69', p.x - 0.19 * p.s, p.y - 7.14 * p.s, 0.38 * p.s, 0.15 * p.s);
            glow(p.x, p.y - 7.08 * p.s, 1.21 * p.s, '#ffa96375');
          }
        }
      for (let i = 0; i < 14; i++) {
        const z = mod(i * 53 + (effects && detail ? t * (i % 2 ? 13 : -21) : 0) + 168, 157) + 18;
        const p = point(z),
          w = p.s * (i % 2 ? 0.83 : 1.26);
        if (p.x < -5 * w || p.x > W + 5 * w) continue;
        const y = p.y - p.s * (i % 2 ? 8.77 : 9.15);
        const hue = i % 2 ? '#ff4e30' : '#a6e4ff';
        g.save();
        g.globalAlpha *= ease((z - 18) / 31) * ease((175 - z) / 36);
        rect(hue, p.x - w, y, 2 * w, 0.12 * p.s);
        if (detail) glow(p.x, y, 0.92 * p.s, hue + '9a');
        g.restore();
      }
      g.restore();
    }
    g.restore();
  }

  // Nachtfahrt im abgesenkten Teil des GP. Das Lichtraumprofil ist an die
  // Fahrbahn gebunden, die beiden Portale öffnen sich zur Stadt.
  function streetTunnel(d, proj, t) {
    const alpha = reefFade(d);
    if (!alpha) return;
    const u = partAt(d),
      near = max(4, 388 - u),
      far = min(192, 716 - u);
    if (near >= far) return;
    const active = detail && effects,
      cold = sectorAt(d) !== 3;
    const sodium = cold ? '#ffab54' : '#68e6ff',
      ice = cold ? '#96daff' : '#ffc18b';
    const joints = [];
    for (let z = near; z < far; z += detail ? 4 : 7) joints.push(proj(z));
    joints.push(proj(far));

    function arch(p, k = 1) {
      const r = p.s * k;
      g.moveTo(p.x - 17.66 * r, p.y + 0.4 * r);
      g.ellipse(p.x, p.y - 4.85 * r, 17.66 * r, 6.9 * r, 0, PI, TAU);
      g.lineTo(p.x + 17.66 * r, p.y + 0.4 * r);
    }
    function trim(width, color) {
      g.lineWidth = width;
      g.strokeStyle = color;
      g.stroke();
    }
    function band(s, h, x, y, color) {
      g.beginPath();
      for (const p of joints) g.lineTo(p.x + p.s * s, p.y - p.s * h);
      for (let i = joints.length - 1; i >= 0; i--) {
        const p = joints[i];
        g.lineTo(p.x + p.s * x, p.y - p.s * y);
      }
      g.fillStyle = color;
      g.fill();
    }
    function frame(p) {
      g.beginPath();
      arch(p);
      trim(1.75 * p.s, '#071325');
      trim(1.43 * p.s, '#455369');
      trim(1.28 * p.s, '#121c28');
      trim(0.74 * p.s, '#273c4f');
      trim(0.44 * p.s, '#945734');
      trim(0.21 * p.s, sodium);
      trim(0.086 * p.s, '#fff8e0');
      for (const j of [-1, 1]) {
        const x = p.x + j * p.s * 17.66;
        rect('#152235', x - 1.08 * p.s, p.y - 4.6 * p.s, 2.16 * p.s, 4.9 * p.s);
        rect('#617487', x - 0.98 * p.s, p.y - 4.48 * p.s, 1.96 * p.s, 0.11 * p.s);
        rect(sodium, x - 0.12 * p.s, p.y - 3.98 * p.s, 0.24 * p.s, 3.8 * p.s);
        glow(x, p.y - 3.38 * p.s, 2.23 * p.s, sodium + '49');
      }
    }
    g.save();
    g.globalAlpha *= alpha;
    g.save();
    if (u < 384) {
      g.beginPath();
      arch(joints[0]);
      g.closePath();
      g.clip();
    }
    if (u > 550) {
      g.beginPath();
      g.rect(-W, -700, 3 * W, 2300);
      arch(joints[joints.length - 1], ease((u - 550) / 60));
      g.closePath();
      g.clip('evenodd');
    }
    rect(grad(-80, 620, '#0d131d', '#1e2734', '#314357', '#172532', '#0a0e17'), -W, -450, 3 * W, 1700);
    const rb = grad(-64, 429, '#0b101b', '#181e2a', '#3d495b', '#122134');
    const wall = grad(152, 270, '#29313c', '#6b7781', '#303e50', '#142135');
    for (const j of [-1, 1]) {
      // Betonsockel mit geneigter Krone und schrägem Anprallschutz.
      band(j * 16.43, -0.45, j * 16.56, 0.92, '#111c2a');
      band(j * 16.56, 0.92, j * 17.65, 1.32, '#83929c');
      band(j * 16.45, 0.22, j * 16.45, 0.39, sodium);
      band(j * 16.56, 0.85, j * 16.56, 0.91, '#b7d1df');
      // Seitenwand, Sockel, Kabelführung, gerillte Metallverkleidung.
      band(j * 17.66, -1, j * 17.66, 5.04, wall);
      band(j * 17.66, 0.75, j * 17.66, 1.14, '#0d1524');
      band(j * 17.66, 1.12, j * 17.66, 1.21, '#7d8d9d');
      band(j * 17.66, 2.26, j * 17.66, 2.58, '#283340');
      band(j * 17.66, 2.44, j * 17.66, 2.54, sodium);
      band(j * 17.66, 4.55, j * 17.66, 4.83, '#091521');
      band(j * 17.66, 4.72, j * 17.66, 4.76, '#a8c8dd');

      band(j * 17.66, 4.85, j * 16.01, 7.76, rb);
      band(j * 16.01, 7.76, j * 12.19, 9.83, '#1d2635');
      band(j * 12.19, 9.83, j * 7.58, 11.04, '#202a3b');
      band(j * 7.58, 11.04, 0, 11.75, rb);
      for (const x of [2.85, 6.45, 10.96, 14.45, 16.78]) {
        const y = 4.85 + 6.9 * Math.sqrt(1 - (x / 17.66) ** 2);
        band(j * x, y, j * (x + 0.2), y - 0.19, '#040b14');
        if (detail) band(j * x, y - 0.11, j * (x + 0.15), y - 0.25, '#657383');
      }
      band(j * 15.02, 8.52, j * 15.56, 8.09, '#0a101a');
      band(j * 15.11, 8.38, j * 15.31, 8.25, sodium + '95');
      band(j * 7.74, 10.97, j * 8.97, 10.73, '#080f18');
      if (detail) {
        for (let k = 0; k < 4; k++) {
          const y = 1.45 + k * 0.72;
          band(j * 17.66, y, j * 17.66, y + 0.027, '#15202d99');
        }
      }
    }
    // Querrippen und Leuchten sitzen fest an den Fugen der Tübbinge.
    for (let i = 19; i >= 1; i--) {
      const z = 388 + i * 16.4 - u;
      if (z < 4 || z > 186 || (!detail && i % 2)) continue;
      const p = proj(z),
        r = p.s;
      g.save();
      g.globalAlpha *= ease((186 - z) / 55);
      g.beginPath();
      arch(p);
      trim(max(0.5, (i % 3 ? 0.046 : 0.31) * r), '#040a16bb');
      if (i % 3 === 0) trim(max(0.45, 0.058 * r), '#607185');
      const q = proj(z + 4.3);
      for (const j of [-1, 1]) {
        // Zwei Lichtbänder mit separat modelliertem Gehäuse und Diffusor.
        for (const k of [0, 1]) {
          const x = k ? 15.19 : 8.26,
            h = k ? 8.31 : 10.77;
          const X = p.x + r * j * x,
            Y = p.y - r * h;
          if (X < -10 * r || X > W + 10 * r || Y < -6 * r) continue;
          const x2 = q.x + q.s * j * x,
            y2 = q.y - q.s * h;
          const hue = k ? sodium : ice;
          g.beginPath();
          g.moveTo(X, Y);
          g.lineTo(x2, y2);
          trim(0.58 * r, '#080f1a');
          trim(0.43 * r, '#53606b');
          trim(0.31 * r, hue);
          trim(0.17 * r, '#fff9e9');
          const mx = (X + x2) * 0.5,
            my = (Y + y2) * 0.5;
          glow(mx, my, 2.2 * r, hue + '45');
          if (detail && z < 95) {
            glow(mx, my, 1.24 * r, hue + '72');
            glow(mx, my, 4.9 * r, hue + '23');
          }
        }
        const x = p.x + j * r * 17.62;
        if (x < -6 * r || x > W + 6 * r) continue;
        if (i % 3 === 0) {
          const dx = j * r;
          const dx2 = q.x + j * q.s * 17.6;
          const y = p.y - r * 4.89;
          poly('#1a2637', x, y, x - dx * 0.49, y + 0.42 * r, x - dx * 0.49, p.y, x, p.y);
          poly(
            '#435364',
            x - dx * 0.49,
            y + 0.42 * r,
            x - dx * 0.49,
            p.y,
            dx2 - j * q.s * 0.49,
            q.y,
            dx2 - j * q.s * 0.49,
            q.y - q.s * 4.48,
          );
          poly(
            '#0c1421',
            x,
            y - 0.11 * r,
            x - dx * 0.59,
            y + 0.52 * r,
            dx2 - j * q.s * 0.6,
            q.y - q.s * 4.38,
            dx2,
            q.y - q.s * 5,
          );
          if (detail) {
            rect('#b0b9bc', x - j * r * 0.46, y + 0.42 * r, 0.054 * r, 4.23 * r);
            rect(sodium, x - j * r * 0.33, y + 1.33 * r, 0.118 * r, 1.69 * r);
            glow(x - j * r * 0.33, y + 1.42 * r, 1.58 * r, sodium + '34');
          }
        }
        if (detail) {
          rect('#081527', x - 0.18 * r, p.y - 4.75 * r, 0.36 * r, 0.45 * r);
          oval('#dffaff', x, p.y - 4.52 * r, 0.15 * r, 0.067 * r);
          glow(x, p.y - 4.52 * r, 2.94 * r, ice + '39');
        }
      }
      if (i % 6 === 3 && z > 14 && detail) {
        for (const j of [-1, 1]) {
          const x = p.x + j * 1.3 * r,
            y = p.y - 10.24 * r;
          if (x < -2 * r || x > W + 2 * r || y < -2 * r) continue;
          g.save();
          g.translate(x, y);
          g.scale(r, r);
          rect('#07101c', -0.45, -1.55, 0.9, 0.75);
          layer('tunnelVent', 140, 140, -1.1, -1.1, 2.2, 2.2, () => {
            oval('#060912', 70, 70, 69);
            oval(grad(3, 133, '#c3dfff', '#53657a', '#15212e', '#687688'), 70, 70, 65);
            oval('#0f1725', 70, 70, 59);
            oval(grad(11, 116, '#01050c', '#1f2b38'), 70, 70, 53);
            for (let n = 0; n < 12; n++)
              oval('#172332', 70 + 62 * cos((n * TAU) / 12), 70 + 62 * sin((n * TAU) / 12), 1.8);
          });
          if (active) g.rotate(t * 1.3 * j);
          for (let n = 0; n < 8; n++) {
            g.rotate(TAU / 8);
            poly('#364555', 0, 0, 0.33, -0.71, 0.14, -0.81, -0.07, -0.34);
            poly('#6c7785', 0.14, -0.81, -0.07, -0.34, -0.03, -0.31);
          }
          oval('#101829', 0, 0, 0.28);
          oval('#617182', 0, 0, 0.19);
          g.restore();
        }
      }
      g.restore();
    }
    g.restore();
    if (u < 384) frame(joints[0]);
    if (u > 550) {
      const open = ease((u - 550) / 60),
        last = joints[joints.length - 1];
      g.globalAlpha *= open;
      frame({ x: last.x, y: last.y, s: last.s * open });
    }
    g.restore();
  }

  function streetTunnelLight(d, proj, t) {
    const alpha = reefFade(d);
    if (!alpha) return;
    const u = partAt(d),
      near = max(4, 388 - u),
      far = min(188, 716 - u);
    if (near >= far) return;
    const points = [];
    for (let z = near; z < far; z += 4) points.push(proj(z));
    points.push(proj(far));
    function wash(l, h, c) {
      g.beginPath();
      for (const p of points) g.lineTo(p.x + l * p.s, p.y);
      for (let i = points.length - 1; i >= 0; i--) {
        const p = points[i];
        g.lineTo(p.x + h * p.s, p.y);
      }
      g.fillStyle = c;
      g.fill();
    }
    const tone = sectorAt(d) === 3 ? '#ffb769' : '#92dafa';
    g.save();
    g.globalAlpha *= alpha;
    wash(-10.55, 10.55, '#0e15234a');
    for (const j of [-1, 1]) {
      wash(9.2 * j, 10.55 * j, tone + '1a');
      wash(5.45 * j, 7.42 * j, tone + '18');
      if (detail) wash(6.3 * j, 7.42 * j, tone + '1e');
    }
    if (detail) {
      for (let i = 19; i >= 1; i--) {
        const z = 388 + i * 16.4 - u;
        if (z < 5 || z > 99) continue;
        const p = proj(z),
          h = min(37, 6300 / (z * z));
        const k = effects ? 1 + 0.04 * sin(t * 0.8 + i) : 1;
        for (const j of [-1, 1]) {
          const x = p.x + j * 5.97 * p.s;
          if (x < -2 * p.s || x > W + 2 * p.s) continue;
          g.save();
          g.translate(x, p.y);
          g.scale(1.84 * p.s * k, 1.35 * h);
          glow(0, 0, 1, tone + '42');
          glow(0, 0, 0.58, tone + '1b');
          if (z < 39) {
            const shimmer = grad(-0.63, 1.26, tone + '00', tone + '23', tone + '00');
            poly(shimmer, -0.31, -0.63, -0.17, -0.63, 0.38, 0.63, 0.28, 0.63);
          }
          g.restore();
        }
      }
    }
    // Seitliche Notrufnischen liegen vor der jeweils nächsten Kurve.
    for (let i = 17; i > 0; i -= 5) {
      const z = 388 + 16.4 * i - u;
      if (z < 4 || z > 76 || u < 358) continue;
      const p = proj(z);
      for (const j of [-1, 1]) {
        const x = p.x + j * 17.29 * p.s;
        if (x < -2 * p.s || x > W + 2 * p.s) continue;
        g.save();
        g.globalAlpha *= ease((76 - z) / 26) * ease((u - 358) / 24);
        g.translate(x, p.y);
        g.scale(j * p.s, p.s);
        g.beginPath();
        g.rect(-2, -7, 4, 6.06);
        g.clip();
        layer('tunnelStation', 88, 236, -0.86, -4.72, 1.76, 4.72, () => {
          rect('#080e17', 10, 37, 68, 199);
          rect('#74838c', 12, 39, 64, 194);
          rect('#202936', 14, 41, 60, 192);
          rect('#07101a', 18, 72, 54, 153);
          rect(grad(77, 145, '#cb5041', '#a42313', '#591918'), 21, 76, 47, 145);
          rect('#d74635', 21, 77, 3, 142);
          rect('#4b120b', 65, 78, 3, 142);
          rect('#28161e', 29, 87, 32, 35);
          rect('#117353', 32, 90, 26, 29);
          g.fillStyle = '#e9fffb';
          g.fill(new Path2D('M35 97L40 94L44 101L41 104L47 110L50 106L56 111L52 116Q37 111 35 97Z'));
          rect('#0d1622', 7, 228, 74, 8);
          rect('#667588', 8, 228, 72, 2);
          for (let b = 0; b < 5; b++) rect('#551417', 30, 189 + b * 4, 28, 2);
          rect('#161321', 26, 134, 4, 19);
          rect('#a5afb1', 26, 134, 2, 13);
          rect('#4bffe0', 17, 45, 55, 18);
          rect('#0f896d', 18, 47, 53, 14);
          poly('#dffff4', 24, 54, 34, 48, 34, 52, 57, 52, 57, 56, 34, 56, 34, 60);
          glow(45, 54, 43, '#44ffd899');
          rect('#c0cfd2', 15, 40, 59, 2);
        });
        glow(0, -3.63, 1.98, '#2cddc340');
        g.restore();
      }
    }
    g.restore();
  }

  // Verzinkte Doppelleitplanke mit dem Rand der Brücke im selben Fahrbahnprofil.
  // Höhen und Tiefen sind in Metern. Der seitliche Abstand zur Kollisionsfläche
  // bleibt auch an den auseinanderlaufenden Spuren der Gabelung konstant.
  function steelRails(d, nodes, lane) {
    if (nodes.length < 2) return;
    const wet = reefFade(d);
    const steel = grad(270, 225, '#354253', '#546c85', '#25384a');
    const top = grad(270, 185, '#607687', '#c7e2ee', '#8094a6');
    const concrete = grad(270, 256, '#273241', '#1d2939', '#111723');
    const dim = grad(270, 165, '#263346', '#101926', '#090f16');
    let close = 0;
    while (close < nodes.length && nodes[close].z < (detail ? 76 : 40)) close++;
    close = min(close + 1, nodes.length);
    for (const j of [-1, 1]) {
      // Entwässerungsrinne, Fahrbahnrand und auskragender Wartungssteg.
      lane(j, 10.55, 12.36, dim);
      lane(j, 12.34, 16.5, concrete);
      lane(j, 16.5, 16.5, '#060d16', 0, -0.52);
      lane(j, 10.55, 10.72, '#bacfdd1c');
      lane(j, 11.23, 11.31, '#77909e40');
      lane(j, 11.31, 11.6, '#080f18');
      lane(j, 11.58, 11.67, '#34495a');
      lane(j, 11.68, 12.23, '#03060e9e');
      lane(j, 12.53, 13.61, '#0d111b99');
      lane(j, 15.74, 16.48, '#070a0f8f');
      if (detail) {
        lane(j, 14.31, 14.35, '#697e91');
        lane(j, 14.35, 14.53, '#101824');
      }
      // Massive Außenkante und filigrane obere Handläufe.
      lane(j, 16.11, 16.14, '#141e2d', -0.03, 0.44);
      lane(j, 16.14, 16.49, '#546979', 0.44, 0.42);
      for (let i = nodes.length - 1; i > 0; i--) {
        const p = nodes[i];
        if (p.z > 116 || p.n % 2 !== 0) continue;
        const s = p.s,
          x = p.x + j * (16.24 * s + p.h),
          y = p.y;
        if (x < -2 * s || x > W + 2 * s) continue;
        rect('#0c1420', x - 0.079 * s, y - 1.32 * s, 0.158 * s, 0.93 * s);
        if (detail && p.z < 52) rect('#718596', x - 0.032 * s, y - 1.3 * s, 0.038 * s, 0.89 * s);
      }
      lane(j, 16.2, 16.2, '#0b1420', 0.82, 0.91);
      lane(j, 16.18, 16.18, '#141e2b', 1.19, 1.34);
      lane(j, 16.18, 16.33, top, 1.34, 1.34);

      // Ein in der Perspektive interpolierter Abschnitt. Die Textur folgt
      // der Kurve auch dann, wenn sich der sichtbare Winkel umkehrt.
      function seam(p, q, x, a, b, width, color) {
        const k = width / 2;
        const px = p.x + j * (p.h + p.s * x),
          qx = q.x + j * (q.h + q.s * x);
        const dx = (qx - px) * k,
          dy = (q.y - p.y) * k,
          dh = (q.s - p.s) * k;
        poly(
          color,
          px,
          p.y - a * p.s,
          px,
          p.y - b * p.s,
          px + dx,
          p.y + dy - b * (p.s + dh),
          px + dx,
          p.y + dy - a * (p.s + dh),
        );
      }
      for (let i = close - 2; i >= 0; i--) {
        const p = nodes[i],
          q = nodes[i + 1];
        if (p.n % 2 !== 0 || q.n - p.n !== 1) continue;
        const s = p.s,
          y = p.y,
          x = p.x + j * (p.h + 12.33 * s);
        if (x < -3 * s || x > W + 3 * s) continue;
        const l = x - j * 0.17 * s,
          r = x + j * 0.17 * s;
        // Verschraubter H-Anker hinter dem Profil.
        poly(
          '#050a14ab',
          x - j * 0.74 * s,
          y + 0.04 * s,
          r,
          y - 0.16 * s,
          x + j * 0.73 * s,
          y + 0.04 * s,
          x,
          y + 0.175 * s,
        );
        rect('#0a0e18', x - 0.37 * s, y - 0.07 * s, 0.74 * s, 0.14 * s);
        rect('#869aa6', x - 0.32 * s, y - 0.08 * s, 0.64 * s, 0.04 * s);
        rect('#0d1824', x - 0.12 * s, y - 1.14 * s, 0.24 * s, 1.08 * s);
        rect('#425366', l, y - 1.13 * s, 0.09 * s, 1.05 * s);
        rect('#5a6d7c', r - 0.05 * s, y - 1.13 * s, 0.05 * s, 1.04 * s);
        if (detail) {
          seam(p, q, 12.24, 0.07, 1.16, 0.24, '#758799');
          for (const k of [-0.25, 0.25]) oval('#e0effc', x + k * s, y - 0.086 * s, 0.027 * s, 0.021 * s);
          // Entwässerungsgitter und Dehnfugen sind am Streckenmeter befestigt.
          if (p.n % 6 === 0) {
            const X = p.x + j * (p.h + 11.47 * s);
            for (let k = 0; k < 6; k++)
              poly(
                '#47556a',
                X - 0.14 * s,
                y - k * 0.029 * s,
                X + 0.14 * s,
                y - k * 0.029 * s,
                X + 0.13 * s,
                y - (k + 0.48) * 0.029 * s,
                X - 0.14 * s,
                y - (k + 0.48) * 0.029 * s,
              );
            poly('#060d17ad', l, y, l, y + 0.05 * s, x + j * 3.83 * s, y + 0.05 * s, x + j * 3.83 * s, y);
          }
        }
      }
      // Schatten unter dem Fuß, abgewinkelte Flanken und Lichtkante jeder Sicke.
      lane(j, 11.77, 12.14, '#05091288', 0, 0.18);
      lane(j, 12.14, 12.11, '#182432', 0.12, 1.22);
      lane(j, 12.04, 12.1, steel, 0.36, 0.61);
      lane(j, 12.03, 12.1, steel, 0.84, 1.13);
      lane(j, 12.02, 12.43, top, 1.2, 1.21);
      lane(j, 12.0, 12.0, '#c4d9e8', 1.15, 1.2);
      lane(j, 12.03, 12.03, '#91a6b6', 0.62, 0.69);
      if (detail) {
        for (const y of [0.12, 0.6]) {
          lane(j, 12.12, 12.02, '#101a25', y, y + 0.11, close);
          lane(j, 12.02, 12.02, '#617589', y + 0.11, y + 0.18, close);
          lane(j, 12.02, 12.16, '#233344', y + 0.18, y + 0.3, close);
          lane(j, 12.16, 12.01, '#536980', y + 0.3, y + 0.43, close);
          lane(j, 12.01, 12.01, '#a2b8c8', y + 0.43, y + 0.48, close);
        }
      }
      // Plattenstoß, Lichtreflex und Rückstrahler. Derselbe Versatz gilt für
      // jede Schraube und für das darauf befestigte Katzenauge.
      for (let i = nodes.length - 2; i >= 0; i--) {
        const p = nodes[i],
          q = nodes[i + 1];
        if (p.z > 100 || p.n % 2 !== 0) continue;
        const s = p.s,
          x = p.x + j * (12.02 * s + p.h),
          y = p.y;
        if (x < -2 * s || x > W + 2 * s) continue;
        const warm = wet > 0.3 || mod(floor((p.n * 2 + 18) / 144), 3) === 1;
        const tint = warm ? '#ffc27c' : '#a1dbff';
        const offset = abs(mod(p.n * 2 + 18, 36) - 18);
        if (detail && p.z < 61) {
          if (offset < 7) {
            seam(p, q, 12.01, 0.18, 1.17, 2, tint + (offset < 3 ? '39' : '15'));
            seam(p, q, 12.01, 1.17, 1.21, 2, tint + 'af');
          }
          rect('#101824aa', x - 0.015 * s, y - 1.2 * s, 0.03 * s, 1.05 * s);
          rect('#cde4ee63', x + 0.015 * s, y - 1.2 * s, 0.014 * s, 1.05 * s);
          if (p.z < 39)
            for (const h of [0.34, 0.81]) {
              oval('#0c1825', x, y - h * s, 0.047 * s, 0.049 * s);
              oval('#a2b5c5', x - 0.007 * s, y - (h + 0.012) * s, 0.028 * s, 0.022 * s);
            }
        }
        if (p.n % 6) continue;
        const c = j === 1 ? '#ff9645' : '#dcf6ff';
        const c2 = j === 1 ? '#ffe5bc' : '#ffffff';
        g.save();
        g.translate(x, y);
        g.scale(j * s, s);
        rect('#131d2c', 0.01, -1.54, 0.2, 0.39);
        poly('#475361', 0.21, -1.54, 0.35, -1.56, 0.36, -1.22, 0.21, -1.15);
        poly('#a5b2bd', 0.01, -1.54, 0.15, -1.57, 0.35, -1.56, 0.21, -1.54);
        rect(c, 0.03, -1.49, 0.16, 0.22);
        rect(c2, 0.045, -1.47, 0.06, 0.17);
        if (detail && p.z < 62) {
          glow(0.1, -1.39, 0.52, c + '8e');
          rect('#060e16', -0.14, -1.0, 0.29, 0.32);
          rect(c, -0.09, -0.96, 0.2, 0.23);
          rect(c2, -0.075, -0.94, 0.067, 0.19);
          glow(0.015, -0.85, 0.38, c + '92');
          poly(c + '28', -0.84, 0.045, -0.14, -0.106, -0.31, 0.04, -0.61, 0.098);
        }
        g.restore();
      }
    }
    for (const j of [-1, 1]) {
      // Der vordere Wandabschnitt deckt die gegenüberliegende Fahrbahn
      // einer Kehre ab. Bis zur ersten Tangente bleibt die Wand sichtbar.
      if (wet > 0 && partAt(d) > 376) {
        const stop = min(70, 716 - partAt(d));
        let n = 1;
        while (n < nodes.length && nodes[n].z <= stop) {
          const a = nodes[n - 1],
            b = nodes[n];
          if (j * (b.x - a.x) + 17.28 * (b.s - a.s) > 0) break;
          n++;
        }
        if (n > 1) {
          g.save();
          g.globalAlpha *= wet * ease((partAt(d) - 376) / 14) * ease((stop - 5) / 18);
          const wall = grad(188, 230, '#344153', '#516174', '#213040', '#121b27');
          lane(j, 17.31, 17.31, wall, 0.83, 3.96, n);
          lane(j, 17.31, 17.31, '#253441', 3.97, 4.11, n);
          lane(j, 17.31, 17.31, '#708697', 4.03, 4.08, n);
          lane(j, 17.31, 17.31, '#182435', 2.06, 2.55, n);
          lane(j, 17.31, 17.31, sectorAt(d) === 3 ? '#72ddff' : '#eab66b', 2.37, 2.47, n);
          lane(j, 17.31, 16.47, '#212e42', 0.86, 0.65, n);
          lane(j, 17.31, 16.47, '#6b7e90', 0.91, 0.75, n);
          if (detail)
            for (let k = 1; k < n; k++) {
              const p = nodes[k];
              if (p.n % 3) continue;
              const x = p.x + j * 17.31 * p.s,
                s = p.s;
              if (x < -s || x > W + s) continue;
              rect('#162231', x - 0.06 * s, p.y - 4 * s, 0.12 * s, 3.15 * s);
              rect('#8193a0', x - 0.02 * s, p.y - 4 * s, 0.025 * s, 3.15 * s);
              if (p.n % 9 === 0) {
                rect('#1c2833', x - 0.42 * s, p.y - 3.88 * s, 0.84 * s, 0.33 * s);
                rect('#edfcff', x - 0.38 * s, p.y - 3.75 * s, 0.76 * s, 0.13 * s);
                glow(x, p.y - 3.69 * s, 2.78 * s, '#a1eaff50');
              }
            }
          g.restore();
        }
      }
    }
  }

  // Ortsfeste Bake mit wechselnden Warnleuchten und Spiegelung im nassen Belag.
  function roadBlock(t, index, s) {
    const close = detail && s > 9;
    const phase = effects ? sin(t * 6.1 + index * 1.73) : 0;
    const brightness = (side) => (effects ? 0.24 + 0.76 * ease(0.5 + side * phase) : 0.78);
    g.save();
    g.scale(0.01, 0.01);
    oval('#020819c9', 0, 1, 186, 17);
    if (close) {
      // Gebrochene Lichtspuren verlaufen längs zur Fahrbahn.
      aura('#ff213c64', 0, 21, 179, 39);
      for (const side of [-1, 0, 1]) {
        const x = side * 127;
        g.save();
        g.globalAlpha *= side ? brightness(side) : 0.91;
        aura(side ? '#ff850285' : '#ff163e90', x, 53, side ? 34 : 45, 72);
        poly(side ? '#ff94234a' : '#ff284b50', x - 10, 8, x + 13, 8, x + 5, 67, x - 2, 106);
        if (effects && s > 15) {
          for (let i = 0; i < 10; i++) {
            const w = 14 + 9 * sin(i * 3.4 + side);
            const y = 11 + i * 8 + 2.5 * sin(i * 8 + index);
            rect(
              side ? '#ffd96e91' : '#ff788c99',
              x + 5 * sin(i * 9.1 + index) - w / 2,
              y,
              w,
              2.1 - i * 0.14,
            );
          }
        }
        g.restore();
      }
    }
    // Rahmen, Folie und LED-Matrix nur einmal rastern.
    layer('night-roadblock-1', 760, 444, -190, -210, 380, 222, () => {
      g.scale(2, 2);
      g.translate(190, 210);
      const box = (color, x, y, w, h, r) => {
        g.fillStyle = color;
        g.beginPath();
        g.roundRect(x, y, w, h, r);
        g.fill();
      };
      const black = '#060e20',
        steel = '#93abc6';
      for (const side of [-1, 1]) {
        g.save();
        g.scale(side, 1);
        // Gummifuß mit zwei profilierten Kanten und verzinkter Stütze.
        poly(black, 84, 4, 88, -13, 98, -19, 155, -19, 166, -11, 170, 4);
        poly('#3a4e67', 88, -12, 98, -19, 155, -19, 165, -12);
        rect('#61768e', 92, -12, 70, 2);
        for (let x = 96; x <= 159; x += 10) rect('#17283d', x, -9, 4, 11);
        rect(black, 112, -161, 30, 150);
        rect('#475871', 116, -159, 22, 146);
        rect('#b4cde2', 117, -159, 4, 146);
        rect('#22344e', 132, -159, 5, 146);
        box('#18253c', 108, -28, 37, 14, 3);
        rect('#7d95b1', 109, -27, 35, 2);
        box('#ff5b2f', 114, -23, 25, 5, 2);
        g.restore();
      }
      box(black, -153, -50, 306, 18, 4);
      rect('#748ea7', -149, -48, 298, 3);
      rect('#243e58', -149, -45, 298, 9);
      for (let x = -143; x < 140; x += 26) rect('#ff4a36', x, -44, 17, 5);
      box(black, -178, -141, 356, 79, 8);
      box(grad(-139, 73, '#def4ff', '#6c819e', '#273b58'), -175, -138, 350, 71, 6);
      box(grad(-133, 61, '#ffffff', '#ecf8ff', '#b5c5de'), -171, -133, 342, 61, 3);
      g.save();
      g.clip();
      const red = grad(-133, 61, '#ff5365', '#ed1432', '#a80629');
      for (let x = -229; x < 190; x += 62) poly(red, x, -72, x + 31, -72, x + 69, -133, x + 38, -133);
      rect('#ffffff48', -171, -132, 342, 5);
      rect('#ffffff24', -171, -122, 342, 2);
      rect('#070f2d44', -171, -76, 342, 4);
      g.restore();
      for (const sign of [-1, 1]) {
        rect(black, sign * 165 - 3, -137, 6, 68);
        rect(steel, sign * 165 - 3, -134, 2, 63);
        for (const y of [-125, -81]) {
          oval('#1d2a43', sign * 151, y, 3.8);
          oval('#ccdeeb', sign * 151, y - 0.6, 2.4);
          rect('#52657b', sign * 151 - 1.8, y - 1, 3.6, 1);
        }
      }
      // Schwarzer Blendschutz und ein durchgehend erkennbares Sperrkreuz.
      box(black, -46, -151, 92, 96, 9);
      box(grad(-149, 90, '#9cb6d1', '#374664', '#1a253e'), -43, -149, 86, 90, 7);
      box('#0b1021', -39, -145, 78, 82, 5);
      for (let x = -30; x <= 30; x += 6) for (let y = -30; y <= 30; y += 6) oval('#252338', x, y - 104, 1.85);
      for (const slope of [-1, 1]) {
        g.save();
        g.translate(0, -104);
        g.rotate((slope * PI) / 4);
        box('#7f0d26', -8, -43, 16, 86, 5);
        box('#ff1231', -6, -42, 12, 84, 4);
        for (let n = -36; n <= 36; n += 6) {
          oval('#ffaf87', 0, n, 3.35);
          oval('#fff6ca', 0, n - 0.6, 1.9);
        }
        g.restore();
      }
      poly('#253d59', -48, -144, -40, -155, 40, -155, 48, -144);
      rect('#a5c7df', -46, -146, 92, 2);
      for (const x of [-127, 127]) {
        oval(black, x, -173, 25);
        oval('#b8844a', x, -173, 21);
        oval('#ff6510', x, -173, 18);
        oval('#ffab1c', x, -174, 14);
        oval('#ffefad', x - 4, -181, 7, 3);
        for (let i = -8; i <= 8; i += 4) rect('#a3310e61', x + i, -183, 1.4, 21);
      }
    });
    if (close) aura('#ff0e263d', 0, -104, 70, 67);
    for (const side of [-1, 1]) {
      const x = side * 127;
      g.save();
      g.globalAlpha *= brightness(side);
      aura('#ff6504ed', x, -173, close ? 71 : 53, close ? 70 : 53);
      if (close) aura('#ffcf5880', x, -173, 96, 8);
      oval('#ffda48', x, -173, 15);
      oval('#fffbdc', x, -174, 10);
      g.restore();
    }
    g.restore();
  }

  // Kamera im mitdrehenden Rahmen der Bahn. Der Fahrer bleibt auch
  // über Kopf acht Meter vor dem Auge. x ist die freie Querrichtung.
  function followArc(s, F, behind = 8, heightAtCar = 310) {
    const base = loopNode(s),
      slope = (25 / 180) * (1 - base.ca),
      norm = 1 / Math.sqrt(1 + slope * slope);
    return function (z, l, bend, cam, height) {
      const n = loopNode(s + z - 8);
      const dx = n.x - base.x,
        dy = n.y - base.y,
        dz = n.z - base.z;
      const along = dy * base.sa + dz * base.ca,
        up = dy * base.ca - dz * base.sa;
      const depth = max(0.5, behind + norm * (along - dx * slope));
      const across = (dx + along * slope) * norm,
        size = F / depth;
      const warp = sin(PI * clip(s / 180, 0, 1));
      return {
        x: W * 0.5 + (bend + l - cam + across) * size,
        y: 270 + 20 * warp + (heightAtCar * behind + 430 * height - F * up) / depth,
        s: size,
        depth,
      };
    };
  }
  function arcBackground(s, d, t, cam) {
    const theta = TAU * clip(s / 180, 0, 1),
      inv = cos(theta) < 0;
    const dy = sin(theta) * 690;
    if (!theta || s >= 180) {
      if (street) nightSky(d, t, cam);
      else world(d, t, cam);
      return;
    }
    const colors = dy > 0 ? ['#010412', '#0a2144', '#42719a'] : ['#0b233b', '#052240', '#061221'];
    rect(grad(0, 720, ...colors), 0, 0, W, 720);
    g.save();
    if (inv) {
      g.translate(W, 720 + dy);
      g.rotate(PI);
    } else g.translate(0, dy);
    if (street) nightSky(d, t, cam);
    else world(d, t, cam);
    g.restore();
    const fade = ease((abs(dy) - 300) / 290);
    if (fade) {
      g.save();
      g.globalAlpha = fade;
      rect(grad(0, 720, ...colors), 0, 0, W, 720);
      for (let i = 0; i < 66; i++) {
        const x = rand(i + 98) * W,
          y = mod(rand(i + 74) * 940 + (dy > 0 ? s : 180 - s) * 9, 940) - 90;
        const r = rand(i + 47);
        if (dy > 0) oval('#e6fbffae', x, y, r * 1.3 + 0.24);
        else aura(i % 3 ? '#65b7f24d' : '#ffad663d', x, y, 4 + 8 * r, 27 + 38 * r);
      }
      g.restore();
    }
  }
  function arcLights(d, nodes, lane) {
    const glowTone = abs(loopAt(d) - 90) < apexWindow ? '#ffa650' : '#52d9ff';
    for (const side of [-1, 1]) {
      lane(side, 9.99, 10.34, glowTone);
      lane(side, 9.15, 9.99, glowTone + '37');
      lane(side, 9.06, 9.15, '#e9fbffcc');
      lane(side, 11.88, 11.88, glowTone, 1.16, 1.28);
      for (let i = 1; i < nodes.length; i++) {
        const q = nodes[i],
          p = nodes[i - 1];
        if (q.n % 3 || q.z > 95 || q.y < -60 || q.y > 754) continue;
        const x = q.x + side * q.s * 10.12;
        if (effects && detail) aura(glowTone + '9a', x, q.y, q.s * 1.05, q.s * 1.45);
        const tone = abs(partAt(q.n * 2) - 540) < apexWindow ? '#ffc268' : '#adf6ff';
        poly(
          tone,
          p.x + 9.06 * side * p.s,
          p.y,
          p.x + 9.96 * side * p.s,
          p.y,
          q.x + 9.96 * side * q.s,
          q.y,
          q.x + 9.06 * side * q.s,
          q.y,
        );
      }
    }
  }

  // Pro Seite bleibt der nächste relevante Wagen sichtbar. Die Pfeile folgen
  // seiner Relativgeschwindigkeit. Eine gelbe Kante warnt vor dem Spurwechsel.
  function sideRadar(car, t, small) {
    if (!live || S.done || car.w || S.t <= 0 || S.c.length < 2) {
      sideRadar.memo = null;
      return;
    }
    let memo = sideRadar.memo;
    if (!memo || memo.race !== S.id || memo.driver !== car.i || t < memo.t || S.t < memo.start - 0.3) {
      memo = sideRadar.memo = {
        race: S.id,
        driver: car.i,
        start: S.t,
        t: t - 1 / 60,
        left: { a: 0 },
        right: { a: 0 },
      };
    }
    const dt = S.pause ? 0 : clip(t - memo.t, 0, 0.085);
    memo.t = t;
    memo.start = S.t;
    const touch = !small;
    const slots = touch ? [car.comet, car.phase, car.h, car.magnet, car.vortex].filter(Boolean).length : 0;
    const zoom = small ? min(0.72, W / 435) : touch ? 0.85 : 1;
    const middle = small ? 340 : touch ? min(310, 358 - 31 * slots) : 349;
    const speed = car.v / progressRatio(car);
    for (const j of [-1, 1]) {
      const state = j < 0 ? memo.left : memo.right;
      let best = Infinity,
        pick = null,
        amount = 0;
      for (const q of S.c) {
        if (q.i === car.i || q.w || q.ghost || car.path * q.path < 0) continue;
        const dx = (q.x - car.x) * j;
        if (dx < 0.18 || dx > 8.5) continue;
        const dz = gap(car, q),
          dv = q.v / progressRatio(q) - speed;
        const reach = 8 + clip(dv * 0.78, 0, 15);
        if (dz < -reach || dz > 8) continue;
        if ((car.path || q.path) && Math.sign(car.x) !== Math.sign(q.x)) continue;
        const dist = abs(dz);
        // Ähnliche Werte behalten ihre Reihenfolge. Ein Überholvorgang soll
        // die Anzeige nicht in jedem Bild auf ein anderes Fahrzeug umschalten.
        const visible =
          ease((reach + dz) / 3.4) * ease((8 - dz) / 3) * ease((8.5 - dx) / 2.5) * ease((dx - 0.18) / 0.55);
        const near = dist < 3.2 && dx < 4.8;
        const score = dist + 0.49 * dx - (near ? 4 : 0) - (state.id === q.i ? 1.45 : 0) + (1 - visible) * 3;
        if (score >= best || visible <= 0.001) continue;
        const open = car.ringOut || q.ringOut || airborneGap(car, q);
        best = score;
        pick = { id: q.i, z: dz, v: dv, risk: !open && near };
        amount = visible;
      }
      if (pick) {
        if (state.id !== pick.id) {
          state.id = pick.id;
          state.z = pick.z;
          state.v = pick.v;
          state.a = min(state.a, 0.24);
        }
        const f = 1 - exp(-dt * 22);
        state.z += (pick.z - state.z) * f;
        state.v += (pick.v - state.v) * f;
        state.risk = pick.risk;
      }
      state.a += (amount - state.a) * (1 - exp(-dt * (amount > state.a ? 15 : 10)));
      if (state.a < 0.026 || state.id === undefined) continue;
      const tone = colors[state.id],
        warn = state.risk ? '#ffb847' : tone;
      const y = middle - clip(state.z * 4.4, -47, 28) * zoom;
      const x = j < 0 ? 31 * zoom : W - 31 * zoom;
      g.save();
      g.globalAlpha *= state.a * ease(S.t / 0.72);
      g.translate(x, y);
      g.scale(zoom, zoom);
      // Die Außenkante bleibt am Bildschirmrand, damit die Fahrbahn frei ist.
      g.save();
      g.scale(j, 1);
      poly('#030b18da', -19, -46, 31, -46, 31, 46, -19, 46, -26, 36, -26, -36);
      rect(warn, 25, -46, 6, 92);
      rect('#ffffff84', 25, -41, 1.2, 82);
      if (state.risk) {
        for (let k = -35; k < 43; k += 14) poly('#381c0ccf', 25, k, 31, k - 6, 31, k - 1, 25, k + 5);
        poly('#ffb847', -28, -11, -19, 0, -28, 11, -33, 11, -24, 0, -33, -11);
        rect('#ffb847', 18, -11, 3, 22);
      }
      g.restore();
      const dir = state.v > 1.8 ? -1 : state.v < -1.8 ? 1 : 0;
      g.translate(0, -7);
      if (dir) {
        g.save();
        g.scale(1, dir);
        poly(warn, -10, 22, 0, 28, 10, 22, 10, 27, 0, 33, -10, 27);
        g.restore();
      } else {
        for (const s of [-1, 1]) rect(warn, s * 16 - 1.3, -6, 2.6, 12);
      }
      // Vogelperspektive mit heller Front und getrennten Rücklichtern.
      poly(tone, -10, -12, -7, -18, 7, -18, 10, -12, 11, 13, 8, 17, -8, 17, -11, 13);
      poly('#102338', -7, -8, 0, -10, 7, -8, 6, -3, -6, -3);
      poly('#0b172b', -6, 5, 6, 5, 8, 11, -8, 11);
      rect('#ffffff69', -6, -2, 12, 1.5);
      for (const k of [-1, 1]) {
        rect('#ffffff', k * 5 - 2.1, -16, 4.2, 3);
        rect('#fa4c58', k * 6 - 2.5, 13, 5, 2.3);
      }
      const value = abs(state.z);
      label(Math.round(value) + ' m', 0, 47, 14, '#ecf7ff', 'center', false);
      g.restore();
    }
  }

  // Oberfläche im Streckenraum. Die gleiche Kachel sitzt immer auf denselben
  // Metern der Straße. Entfernte Körnung wird vor dem Horizont ausgeblendet.
  let dryGrit;
  function drySurface() {
    if (dryGrit) return dryGrit;
    const tile = document.createElement('canvas');
    const w = (tile.width = 768),
      h = (tile.height = 256);
    const ctx = tile.getContext('2d');
    const frame = ctx.createImageData(w, h);
    let seed = 970759;
    const grain = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) >>> 8) / 16777216;
    const grit = frame.data;
    for (let x = 0; x < w; x++) {
      const rough = grain() * 16;
      for (let y = 0; y < h; y++) {
        const i = (y * w + x) * 4;
        const stone = grain(),
          color = 0.5 * grain() + 0.5 * stone;
        const shade = rough + 64 * color + (stone > 0.977 ? 37 : 0);
        const dark = shade < 42;
        grit[i] = dark ? 17 : 222;
        grit[i + 1] = dark ? 32 : 224;
        grit[i + 2] = dark ? 55 : 241;
        grit[i + 3] = abs(shade - 42) * 2.48;
      }
    }
    ctx.putImageData(frame, 0, 0);
    for (let k = 0; k < 190; k++) {
      const x = grain() * w,
        y = grain() * h;
      ctx.fillStyle = k % 3 ? '#07153917' : '#ffffff1a';
      const length = grain() * 39 + 2;
      ctx.fillRect(x, y, grain() * 1.6 + 0.5, min(length, h - y));
    }
    return (dryGrit = tile);
  }
  // Palmen werfen ihre Schatten von rechts schräg in Fahrtrichtung.
  // Die Silhouette wird einmalig gezeichnet und pro Baum projiziert.
  function palmShade() {
    const shade = '#061838';
    poly(shade, 0, 61, 149, 40, 154, 49, 0, 68);
    g.translate(151, 44);
    for (let i = 0; i < 11; i++) {
      g.rotate(TAU / 11);
      const n = 50 + 35 * rand(312 + i);
      g.save();
      g.scale(n / 70, 0.7 + 0.52 * rand(i + 711));
      for (let k = 0; k < 13; k++) {
        const x = k * 4.7,
          y = sin(x * 0.049);
        poly(shade, x, y * 5 - 5, x + 5, y * 5 - 5, x + 16, y * 16 + 1, x + 5, y * 13 + 1);
        poly(shade, x, y * 5 - 4, x + 6, y * 6 - 4, x + 13, -y * 11, x + 5, -y * 8);
      }
      g.restore();
    }
  }
  function leafShadow(nodes, count) {
    for (let i = 1; i < count; i++) {
      const p = nodes[i];
      if (p.n % 9 || p.h || p.z < 5 || p.y > 760) continue;
      const index = p.n / 9,
        d = p.n * 2,
        part = long ? mod(floor(d / 2000), 4) : 0;
      if ((sky && partAt(d) > 315 && partAt(d) < 748) || (gp && partAt(d) >= 895 && partAt(d) < 1205))
        continue;
      const seed = 17 * index + 3;
      if (rand(seed) < (part === 2 ? 0.52 : 0.19) || rand(seed + 7) >= [0.55, 0.42, 0.28, 0.48][part])
        continue;
      const size = 0.78 + 0.31 * rand(seed + 2),
        s = p.s * size;
      const x = p.x + 13.45 * p.s;
      if (x < 0 || x - 11 * s > W) continue;
      g.save();
      g.globalAlpha *= 0.28 * ease((45 - p.z) / 20) * ease((p.z - 5) / 3);
      const slant = clip((x - 6 * s - W * 0.5) / max(100, p.y - 270), -2.5, 2.5);
      const depth = clip(4 / p.z, 0.08, 0.55);
      g.transform(-s, 0, slant * s * depth, s * depth, x, p.y);
      layer('palmShade', 236, 144, 0, -2.72, 10.1, 6.1, palmShade);
      g.restore();
    }
  }
  // Reifenabrieb auf der Innenseite längerer Kurven.
  function coastTreads(nodes, count) {
    let last;
    for (let i = 0; i < count; i++) {
      const p = nodes[i];
      if (p.h || p.z > 41 || p.y > 840) {
        last = null;
        continue;
      }
      const dist = p.n * 2;
      const k = curve(dist),
        strength = ease((abs(k) - 0.005) / 0.016) * ease((42 - p.z) / 18);
      if (strength < 0.03) {
        last = null;
        continue;
      }
      const x = p.x + Math.sign(k) * (3.5 + 1.1 * sin(dist * 0.078) + 0.6 * sin(dist * 0.023)) * p.s;
      if (last && last.turn === Math.sign(k)) {
        g.save();
        g.globalAlpha *= 0.16 * min(last.strength, strength);
        for (const j of [-1, 1]) {
          const l = j * 0.87 - 0.17,
            r = l + 0.34;
          poly(
            '#101730',
            x + l * p.s,
            p.y,
            x + r * p.s,
            p.y,
            last.x + r * last.s,
            last.y,
            last.x + l * last.s,
            last.y,
          );
        }
        g.restore();
      }
      last = { x, y: p.y, s: p.s, strength, turn: Math.sign(k) };
    }
  }
  function dryRoad(nodes, lane, a) {
    if (!detail || nodes.length < 2) return;
    let n = 1;
    while (n < nodes.length && nodes[n].z < 44) n++;
    if (!roadPass) {
      const tile = drySurface();
      let fork = false;
      for (let i = 0; i < n && !fork; i++) fork = nodes[i].h > 0;
      // Auf der Geraden reicht ein Streifen für beide Hälften. Erst ab
      // der Weiche läuft die Textur für jede Spur getrennt mit.
      for (const j of fork ? [-1, 1] : [0]) {
        g.save();
        g.beginPath();
        const left = j === 1 ? 0 : -10.56,
          right = j === -1 ? 0 : 10.56;
        for (let i = 0; i < n; i++) {
          const p = nodes[i];
          g.lineTo(p.x + left * p.s + j * p.h, p.y);
        }
        for (let i = n - 1; i >= 0; i--) {
          const p = nodes[i];
          g.lineTo(p.x + right * p.s + j * p.h, p.y);
        }
        g.closePath();
        g.clip();
        for (let i = 1; i < n; i++) {
          const p = nodes[i - 1],
            q = nodes[i],
            h = p.y - q.y;
          if (h < 0.5 || q.y > 776 || p.y < -48) continue;
          const size = max(p.s, q.s) * 10.6,
            alpha = ease((44 - q.z) / 27);
          g.save();
          g.transform(1, 0, (p.x - q.x + j * (p.h - q.h)) / h, 1, q.x + j * q.h, q.y);
          g.globalAlpha *= alpha * (a === 0 ? 0.34 : a === 1 ? 0.28 : 0.2);
          g.drawImage(tile, 0, mod(-q.n, 8) * 32, 768, 32, -size, 0, size * 2, h + 0.65);
          g.restore();
        }
        g.restore();
      }
    }
    // Polierte Radspuren und ein Streifen warmes Gegenlicht.
    const tire = grad(304, 430, '#13162b00', '#0b163613', '#010d261e');
    const sheen = grad(272, 320, ['#fff9da41', '#ffe87441', '#53ceff33'][a], '#e1e6f410', '#e1e6f400');
    for (const j of [-1, 1]) {
      for (const pos of [1.18, 5.84, 8.11]) {
        lane(j, pos - 0.36, pos + 0.36, tire, 0, 0, n);
        lane(j, pos - 0.17, pos + 0.22, tire, 0, 0, n);
      }
      lane(j, 0.01, 10.5, sheen, 0, 0);
    }
    if (detail > 1) {
      coastTreads(nodes, n);
      if (!a) leafShadow(nodes, n);
    }
  }
  // Stahlrücken des Loopings. Die vier Streifen verwenden dieselben Punkte
  // wie die Fahrbahn und bleiben so auch beim Aufstieg bündig.
  function coastArc(nodes, a) {
    if (!sky) return;
    let i = 0;
    const inside = (p) => abs(loopAt(p.n * 2) - 90) < 104;
    while (i < nodes.length && !inside(nodes[i])) i++;
    if (i === nodes.length) return;
    let end = i + 1;
    while (end < nodes.length && inside(nodes[end])) end++;
    if (end - i < 2) return;
    function inset(left, right, shade) {
      g.fillStyle = shade;
      g.beginPath();
      for (let k = i; k < end; k++) {
        const p = nodes[k];
        g.lineTo(p.x + left * p.s, p.y);
      }
      for (let k = end - 1; k >= i; k--) {
        const p = nodes[k];
        g.lineTo(p.x + right * p.s, p.y);
      }
      g.closePath();
      g.fill();
    }
    inset(-10.55, 10.55, grad(62, 315, '#132355c0', '#16457c9f', '#2f419e00'));
    for (const j of [-1, 1]) {
      inset(j * 12.05, j * 16.5, a === 2 ? '#231451' : '#224776');
      inset(j * 12.39, j * 14.46, a === 2 ? '#5f2aaf' : '#226885');
      inset(j * 15.7, j * 16.06, a === 2 ? '#fd8ee7' : '#95e7ff');
      inset(j * 16.33, j * 16.5, '#c4f5fc');
      if (detail) {
        for (let k = i + 1; k < end; k++) {
          const p = nodes[k - 1],
            q = nodes[k];
          if (q.n % 3) continue;
          const x = p.x + j * 13.58 * p.s,
            X = q.x + j * 13.58 * q.s;
          poly('#12204765', x - j * p.s, p.y, X - j * q.s, q.y, X + j * q.s, q.y, x + j * p.s, p.y);
        }
      }
    }
  }
  // Gepolsterte Banden, farbige Randsteine und deren Schatten.
  // Die Längsfugen folgen dem Straßenprofil bis in den Looping.
  function coastRails(nodes, lane, a) {
    if (nodes.length < 2) return;
    const night = a === 2;
    const cap = ['#fffce9', '#ffd692', '#e6f8ff'][a],
      tinted = ['#239fc3', '#dc4b46', '#9934de'][a],
      beam = ['#08d4cb', '#ffaa31', '#13efff'][a],
      face = ['#08507e', '#872d54', '#32165c'][a],
      inner = ['#27426a', '#502c51', '#191941'][a],
      white = ['#eff6ff', '#ffe5c7', '#84faff'][a],
      red = night ? '#f336cf' : '#f33540';
    coastArc(nodes, a);
    let end = 1;
    while (end < nodes.length && nodes[end].z < (detail ? 72 : 42)) end++;
    for (const j of [-1, 1]) {
      const sun = j === -1;
      lane(j, 10.56, 12.6, inner);
      lane(j, 10.34, 10.53, white);
      lane(j, 10.58, 11.47, white, 0, 0.092);
      lane(j, 11.46, 11.59, '#1b2633', 0.092, 0.02);
      lane(j, 11.59, 12.06, tinted);
      lane(j, 11.76, 12.3, '#09143599', 0, 0.04);
      lane(j, 12.08, 12.08, '#0d1f40', 0, 1.02);
      lane(j, 12.07, 12.07, sun ? tinted : face, 0.17, 0.93);
      lane(j, 12.06, 12.06, beam, 0.69, 0.9);
      lane(j, 12.05, 12.05, white, 0.91, 1.05);
      lane(j, 12.05, 12.69, cap, 1.05, 1.04);
      lane(j, 12.62, 12.68, tinted, 1.04, 1.04);
      if (detail) {
        lane(j, 11.96, 12.05, '#153055', 0.04, 0.2, end);
        lane(j, 11.96, 12.09, '#77a5c1', 0.2, 0.24, end);
        lane(j, 12.04, 12.04, '#14345560', 0.61, 0.7, end);
        lane(j, 12.04, 12.04, '#ffffff9a', 0.85, 0.9, end);
        lane(j, 12.72, 13.37, '#332d533b', 0, 0, end);
        lane(j, 14.01, 14.24, '#eeb8634a', 0, 0, end);
      }
      // Farbwechsel in Abschnitten von vier Metern. Die Länge wird aus
      // der Entfernung zum Start bestimmt, unabhängig von der Bildrate.
      for (let i = nodes.length - 2; i >= 0; i--) {
        const p = nodes[i],
          q = nodes[i + 1];
        if (p.z > 107 || q.y > 860 || p.y < -60) continue;
        const x = p.x + j * p.h,
          X = q.x + j * q.h,
          s = p.s,
          S = q.s;
        if (
          max(x + j * s * 10, X + j * S * 10, x + j * s * 13, X + j * S * 13) < 0 ||
          min(x + j * s * 10, X + j * S * 10, x + j * s * 13, X + j * S * 13) > W
        )
          continue;
        function strip(color, l, y, r, b) {
          poly(
            color,
            x + j * l * s,
            p.y - y * s,
            x + j * r * s,
            p.y - b * s,
            X + j * r * S,
            q.y - b * S,
            X + j * l * S,
            q.y - y * S,
          );
        }
        if (mod(p.n, 4) < 2) strip(red, 10.58, 0, 11.47, 0.092);
        if (!detail || i >= end) continue;
        strip('#ffffff63', 10.56, 0, 10.68, 0.012);
        strip('#09163434', 11.2, 0.06, 11.46, 0.092);
        if (!sun) strip('#0714393f', 10.05, 0, 11.96, 0.04);
        if (p.n % 2) continue;
        const xp = x + j * s * 12.044,
          yp = p.y;
        const seam = clip(s * 0.013, 0.38, 1.35);
        rect('#092043b3', xp - seam, yp - s, 2 * seam, 0.79 * s);
        rect('#e1ffff93', xp + seam, yp - s, seam, 0.79 * s);
        if (i < 19) {
          for (const y of [0.3, 0.55]) {
            oval('#07446a', xp, yp - s * y, s * 0.036, s * 0.034);
            oval('#cbecf4', xp, yp - s * (y + 0.011), s * 0.022, s * 0.018);
          }
        }
        if (mod(p.n, 4) === 0) {
          const v = x + j * 12.24 * s;
          rect('#132949', v - 0.164 * s, yp - 1.29 * s, 0.328 * s, 0.28 * s);
          rect('#98bad3', v - 0.17 * s, yp - 1.32 * s, 0.34 * s, 0.045 * s);
          rect(night ? '#ff4ebc' : '#fb8029', v - 0.119 * s, yp - 1.25 * s, 0.238 * s, 0.159 * s);
          rect(cap, v - 0.1 * s, yp - 1.244 * s, 0.202 * s, 0.06 * s);
        }
      }
    }
  }

  // Reifenspuren bleiben am Aufstandspunkt in Straßenkoordinaten. Pro Wagen
  // nur wenige Meter Historie, ohne zusätzliche Pakete oder Speicherstände.
  function tireMarks(follow, proj) {
    for (const c of S.c) {
      const points = motion.trail[c.i];
      const last = points[points.length - 1];
      const z = 8 + gap(follow, c);
      if (
        c.w ||
        c.j ||
        c.phase ||
        c.hop ||
        z < 3 ||
        z > 96 ||
        (last && (last.d > c.d || c.d - last.d > 7 || last.path !== c.path))
      ) {
        points.length = 0;
        continue;
      }
      const slip = abs(Math.atan2(c.u, max(c.v, 6)) - c.yaw);
      const strength =
        min(1, max(0, (slip - 0.055) * 5.4, abs(c.spin) * 0.38, c.slide ? 0.77 : 0, c.k & 4 ? 0.48 : 0)) *
        ease((c.v - 5) / 10);
      if (!S.pause && (strength || last) && (!last || c.d - last.d > 0.39)) {
        points.push({ d: c.d, x: c.x - 1.12 * sin(c.yaw), opacity: strength, path: c.path });
        while (points.length > 42 || c.d - points[0].d > 22) points.shift();
        if (!strength && !points.some((p) => p.opacity)) points.length = 0;
      }
      if (points.length < 2) continue;
      g.save();
      g.fillStyle = street ? '#060d19' : '#172131';
      for (const sign of [-1, 1]) {
        let prev;
        for (const p of points) {
          const depth = z + p.d - c.d;
          if (depth < 4) continue;
          const q = proj(depth, p.x + sign * 1.17);
          const r = 0.147 * q.s;
          if (prev && prev.opacity > 0 && q.s < 260 && prev.s < 260) {
            g.globalAlpha = prev.opacity * 0.56;
            g.beginPath();
            g.moveTo(prev.x - prev.r, prev.y);
            g.lineTo(prev.x + prev.r, prev.y);
            g.lineTo(q.x + r, q.y - 0.5);
            g.lineTo(q.x - r, q.y - 0.5);
            g.closePath();
            g.fill();
          }
          prev = { x: q.x, y: q.y, s: q.s, r, opacity: p.opacity };
        }
      }
      g.restore();
    }
  }

  // Alle Instrumente verwenden CSS-Pixel. So bleiben Schrift und Symbole
  // unabhängig von der automatischen Auflösung der 3D-Szene gut lesbar.
  function duckMascot(ctx, x, y, size, t, mood) {
    if (!(size > 0)) return;
    const panic = mood === 'panic',
      joy = mood === 'joy',
      fine = size >= 76;
    const ink = '#15223b',
      snow = '#fffdf3',
      syrup = '#9f3d21';
    const beat = t * (panic ? 21 : joy ? 11 : 6.4),
      wave = Math.sin(beat);
    const flap = Math.sin(beat + 0.55),
      nod = Math.sin(beat * 0.5);
    const cache = duckMascot.paths || (duckMascot.paths = new Map());
    function path(d, fill, stroke = ink, width = 4.8) {
      let p = cache.get(d);
      if (!p) {
        p = new Path2D(d);
        cache.set(d, p);
      }
      if (fill) {
        ctx.fillStyle = fill;
        ctx.fill(p);
      }
      if (stroke) {
        ctx.strokeStyle = stroke;
        ctx.lineWidth = width;
        ctx.stroke(p);
      }
      return p;
    }
    function oval(a, b, rx, ry, fill, angle = 0) {
      ctx.beginPath();
      ctx.ellipse(a, b, rx, ry, angle, 0, Math.PI * 2);
      ctx.fillStyle = fill;
      ctx.fill();
    }
    function shade(a, b, c, d, e) {
      const g = ctx.createLinearGradient(0, a, 0, b);
      g.addColorStop(0, c);
      g.addColorStop(0.59, d);
      g.addColorStop(1, e);
      return g;
    }
    function pivot(a, b, r, sx = 1, sy = sx) {
      ctx.save();
      ctx.translate(a, b);
      ctx.rotate(r);
      ctx.scale(sx, sy);
    }
    function wing(side) {
      pivot(side > 0 ? 141 : 59, 161, side * (flap * (panic ? 0.32 : 0.14) - (joy ? 0.27 : 0)), side, 1);
      path(
        'M-8 -1 Q-6 -9 6 -13 Q23 -19 42 -32 C50 -36 54 -24 42 -14 C57 -17 54 -1 37 5 C48 9 35 23 12 21 Q-10 19 -8 -1Z',
        shade(-28, 20, '#fff985', '#ffcb19', '#ed8320'),
      );
      path('M-2 12 Q14 21 38 7 Q19 24 5 16Z', '#fe9916', null);
      path('M42 -14 L30 -6 M37 5 L25 9', null, syrup, 3);
      if (fine) path('M14 -12 L39 -26', null, '#fffbb4', 3.5);
      ctx.restore();
    }
    function lens(a, b, far) {
      pivot(a, b, far ? 0.1 : -0.1, far ? 0.86 : 1, far ? 0.91 : 1);
      path(
        'M-34 -10 Q-34 -30 -1 -31 Q33 -32 34 -11 C35 12 23 29 0 29 Q-35 28 -34 -10Z',
        shade(-30, 29, '#94fff4', '#15d4d7', '#087797'),
      );
      const glass = path(
        'M-26 -9 Q-26 -23 0 -23 Q26 -24 26 -9 C26 11 16 21 0 21 Q-26 21 -26 -9Z',
        shade(-22, 21, '#a6e6fe', '#ffffff', '#d8fbff'),
        ink,
        3.8,
      );
      ctx.save();
      ctx.clip(glass);
      const blink = Math.pow(Math.max(0, Math.cos(2.23 * t + 2.5)), 130);
      if (joy || blink > 0.55) {
        path(joy ? 'M-14 8 Q0 -16 15 7' : 'M-16 3 Q2 10 15 4', null, ink, 7);
      } else {
        const dx = panic ? 5 * nod : (far ? 5 : 8) + 2 * nod;
        const dy = panic ? -1 : 4;
        const r = panic ? 8.8 : 12.5;
        oval(dx, dy, r, r * 1.18, ink);
        if (fine) oval(dx, dy + r * 0.71, r * 0.58, r * 0.24, '#247394', -0.15);
        oval(dx - 3, dy - 5, 4, 4, 'white');
        if (fine) oval(dx + 4, dy + 2, 1.8, 1.8, '#ccffff');
        if (!panic && !far) {
          path('M-28 -26 H28 V3 Q-3 -4 -28 -14Z', '#ffce24', ink, 5);
        }
      }
      if (fine) path('M-25 2 L-13 -17 M-20 7 L-16 1', null, '#ffffff91', 3.5);
      ctx.restore();
      path('M-26 -19 Q-17 -28 4 -27', null, '#eeffff', 3.1);
      ctx.restore();
    }

    ctx.save();
    ctx.translate(x, y);
    ctx.scale(size / 200, size / 200);
    ctx.translate(-100, -112);
    ctx.lineJoin = ctx.lineCap = 'round';
    oval(101, 211, 58 - wave * 3, 8, '#0a142d40');
    ctx.translate(0, -2 + wave * (joy ? 3.6 : 2.1));
    wing(1);
    // Schwimmfüße und Bauch
    for (const side of [-1, 1]) {
      pivot(101 + side * 30, 191, side * (0.17 + 0.21 * wave * side), side, 1);
      path(
        'M-16 9 Q-19 -8 1 -10 Q16 -12 25 -3 Q36 5 23 8 Q26 18 12 16 Q2 24 -16 9Z',
        shade(-5, 18, '#ffb419', '#ff7420', '#db4521'),
      );
      ctx.restore();
    }
    path(
      'M52 147 Q95 110 140 138 C168 172 145 206 102 206 C58 206 43 181 52 147Z',
      shade(147, 206, '#d75c13', '#ffbd0b', '#ff9f10'),
    );
    oval(108, 182, 33, 19, '#fff18b');
    // Rennschal
    path('M52 134 Q97 153 147 133 Q158 145 145 156 Q110 174 55 155 Q43 148 52 134Z', '#da2040');
    path('M55 146 Q92 166 135 155', null, '#ff6750', 4);
    wing(-1);
    pivot(100, 108, panic ? 0.06 * wave : joy ? 0.075 * nod : -0.055 + 0.029 * nod);
    ctx.translate(-100, -108);
    // Kopf mit windzerzaustem Schopf
    path(
      'M30 93 Q29 64 56 50 Q45 44 42 34 Q61 33 71 41 Q76 39 82 39 C133 26 173 56 173 97 C189 129 153 153 107 153 C57 156 14 130 30 93Z',
      shade(32, 151, '#fff785', '#ffdb16', '#ff9713'),
    );
    path('M39 117 Q54 133 80 131 Q90 142 123 146 Q66 153 39 117Z', '#ffbf14', null);
    if (fine) path('M119 44 Q145 49 154 66', null, '#fffcb2', 6);
    oval(58, 124, 13, 7, '#ff893e', 0.12);
    oval(162, 116, 10, 6, '#ff893e', -0.25);
    if (fine) path('M51 125 L54 121 M59 126 L62 122', null, '#ffcb65', 3);
    // Pilotenbrille
    path('M30 75 L53 74 L51 97 L28 94Z', '#184668');
    path('M31 83 L45 84', null, '#40deeb', 5);
    path('M98 77 Q110 70 122 76 L120 93 Q110 87 99 94Z', '#22d2cd');
    lens(139, 89, true);
    lens(74, 90, false);
    if (panic) {
      path('M55 56 Q67 58 79 51 M128 51 Q140 58 150 57', null, ink, 5.7);
      path('M177 51 C180 61 193 66 188 76 C185 85 170 82 171 72 Q171 65 177 51Z', '#43edff', ink, 3.8);
      oval(181, 72, 2.6, 4, snow, -0.45);
    } else if (!joy) {
      path('M58 55 Q70 51 88 58 M122 56 Q133 47 148 55', null, ink, 5.2);
    }
    // Beweglicher Unterschnabel
    pivot(117, 126, 0, panic ? 0.77 : 1, (panic ? 1.18 : joy ? 1.08 : 0.69) + 0.13 * wave);
    path(panic ? 'M-34 1 C-33 45 31 45 34 1Z' : 'M-39 -4 Q-22 35 3 34 Q29 33 38 -6Z', '#ff7d19');
    const mouth = path(
      panic ? 'M-27 1 C-28 36 27 36 27 1Z' : 'M-36 -5 Q-20 26 2 26 Q27 25 34 -4Z',
      '#591831',
      syrup,
      3,
    );
    ctx.save();
    ctx.clip(mouth);
    path('M-24 25 Q-13 10 -2 15 Q7 11 18 24 L15 29 H-20Z', '#ff6077', null);
    ctx.restore();
    ctx.restore();
    path(
      panic
        ? 'M86 124 C98 116 98 104 117 104 C134 104 137 119 150 121 C160 123 155 134 143 132 Q119 119 95 133 C85 138 80 129 86 124Z'
        : 'M76 121 C95 121 101 103 117 104 C134 104 133 116 155 117 C169 117 163 129 149 131 Q110 140 81 127 Q73 124 76 121Z',
      shade(104, 133, '#ffdf4e', '#ff9913', '#ff7218'),
      ink,
      4.3,
    );
    if (!panic) path('M70 126 Q72 119 80 119', null, ink, 4.3);
    oval(107, 117, 3.8, 2.2, syrup, -0.46);
    oval(129, 115, 3.6, 2.2, syrup, 0.46);
    if (fine && !panic) path('M90 124 Q111 131 138 125', null, '#ffca48', 3);
    // Schiefe Krone
    pivot(86, 35, -0.25 + 0.06 * flap);
    path(
      'M-21 12 L-28 -13 L-11 -5 L0 -20 L11 -5 L28 -13 L21 12 Q1 19 -21 12Z',
      shade(-20, 15, '#fffeb2', '#ffda26', '#ff8d00'),
      ink,
      4.5,
    );
    path('M-22 8 Q0 13 22 8', null, syrup, 2.4);
    path('M0 -11 L7 -2 L0 6 L-7 -2Z', '#ff3d56', syrup, 2.5);
    if (fine) oval(-1, -4, 2, 2, snow);
    for (const i of [-1, 0, 1]) {
      const a = 28 * i,
        b = i ? -13 : -20;
      oval(a, b, 5, 5, ink);
      oval(a, b, 2.9, 2.9, '#ffed65');
    }
    ctx.restore();
    ctx.restore();
    ctx.restore();
  }

  function paintDuck(t) {
    const canvas = $('quacker');
    if (!canvas.offsetWidth) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, 144, 144);
    duckMascot(ctx, 72, 73, 133, effects && chaosEnabled ? t : 0, chaosEnabled ? 'smug' : 'panic');
  }
  const botNames = ['Kai', 'Juno', 'Rio', 'Sora', 'Nova', 'Taro', 'Mika', 'Lio'];
  // Knallbonbon auf Abwegen. Alle Phasen sind an die Spielzeit gebunden,
  // auch bei kurzen Bildaussetzern oder verspäteten Netzwerkdaten.
  function rocketShow(ctx, x, y, size, age, blocked, motion) {
    if (!(size > 0) || age <= -1.4 || age >= 1.35) return;
    const { max, min, sin, cos, PI } = Math,
      tau = 2 * PI;
    const rich = motion === 2,
      opacity = ctx.globalAlpha;
    const ink = '#151530',
      ice = '#57fffa',
      gold = '#ffdc28',
      white = '#fffdec';
    const cap = (a) => max(0, min(1, a));
    const alpha = (a) => {
      ctx.globalAlpha = opacity * cap(a);
    };
    const cache = rocketShow.paths || (rocketShow.paths = new Map());
    function shape(d, fill, edge, w = 4.5) {
      let p = cache.get(d);
      if (!p) {
        p = new Path2D(d);
        cache.set(d, p);
      }
      if (fill) {
        ctx.fillStyle = fill;
        ctx.fill(p);
      }
      if (edge) {
        ctx.strokeStyle = edge;
        ctx.lineWidth = w;
        ctx.stroke(p);
      }
    }
    function dot(x, y, r, c, h = r, angle = 0) {
      ctx.beginPath();
      ctx.ellipse(x, y, r, h, angle, 0, tau);
      ctx.fillStyle = c;
      ctx.fill();
    }
    function at(x, y, r, angle = 0, h = r) {
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(angle);
      ctx.scale(r, h);
    }
    function tint(x, y, x2, y2, a, b, c) {
      const g = ctx.createLinearGradient(x, y, x2, y2);
      g.addColorStop(0, a);
      g.addColorStop(0.54, b);
      g.addColorStop(1, c);
      return g;
    }
    function light(x, y, r, h, a, b) {
      at(x, y, r, 0, h);
      const glow = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
      glow.addColorStop(0, a);
      glow.addColorStop(0.45, b);
      glow.addColorStop(1, b.slice(0, 7) + '00');
      dot(0, 0, 1, glow);
      ctx.restore();
    }
    function gleam(x, y, r, c, a = 0) {
      at(x, y, r, a);
      shape('M0 -1 Q.08 -.12 .73 0 Q.08 .12 0 1 Q-.08 .12 -.73 0 Q-.08 -.12 0 -1Z', c);
      ctx.restore();
    }
    function arc(x, y, r, h, c, l, a = 0, b = tau) {
      ctx.beginPath();
      ctx.ellipse(x, y, r, h, 0, a, b);
      ctx.strokeStyle = c;
      ctx.lineWidth = l;
      ctx.stroke();
    }
    ctx.save();
    const viewWidth = ctx.canvas.width / (Math.abs(ctx.getTransform().a) || 1);
    const width = min(92, max(34, 17 + size * 0.53), viewWidth * 0.235);
    const span =
      min(max(88, 2.04 * size), viewWidth * 0.31, max(110, y)) * (2 * cap(x / (0.22 * viewWidth) - 0.36) - 1);
    const rise = max(90, y) + width * 0.9;
    const px = (u) => -span * sin(2.7 * u);
    const py = (u) => -rise * u * (1.6 - 3 * u + 2.4 * u * u) - width * 0.28;
    const heat = blocked ? ice : '#ff6c1b';
    const burst = min(142, max(30, size));
    ctx.translate(x, y);
    ctx.lineCap = ctx.lineJoin = 'round';
    const cloud =
      'M-.9 .2 C-1.4 -.3 -.8 -.8 -.45 -.74 Q-.04 -1.33 .48 -.73 C1 -.8 1.31 .22 .73 .4 Q.36 1.22 -.23 .79 Q-.98 1 -.9 .2Z';
    // Farbiger Kondensstreifen aus einzelnen, ortsfesten Zuckerwölkchen.
    if (motion && age < 0.34 && age > -1.34) {
      const count = rich ? 19 : 10,
        lag = 0.42 / count;
      const tick = Math.floor(age / lag);
      for (let i = 0; i < count; i++) {
        const dt = (i + (age / lag - tick)) * lag;
        if (dt < age || dt < 0.025) continue;
        const v = dt / 0.42,
          u = (dt - age) / 1.4,
          seed = (tick - i) * 2.4;
        const w = width * (0.102 + 0.18 * v) * (0.91 + 0.17 * cos(seed));
        const cx = px(u) + width * 0.12 * v * cos(seed),
          cy = py(u) - width * v * (0.25 + 0.17 * sin(seed));
        const dark = v > 0.66 ? '#6127ad' : v > 0.34 ? '#b5228b' : '#f63556';
        const top = v > 0.66 ? '#d5aaff' : v > 0.34 ? '#ff85eb' : '#ffba4a';
        alpha(
          (1 - v * v) *
            0.91 *
            cap((0.34 - age) * 5) *
            cap((0.22 - age) * 5 + u * 4) *
            (blocked && age > 0 ? cap(u * 8) : 1),
        );
        at(cx, cy, w, 0.4 * cos(seed) + v);
        shape(cloud, top, dark, 0.26);
        shape(
          'M-.74 -.36 Q-.48 -.7 -.24 -.53 Q-.11 -.92 .33 -.64 Q.02 -.67 -.14 -.36 Q-.36 -.47 -.74 -.36Z',
          '#ffffffae',
        );
        ctx.restore();
        if (rich && (tick - i) % 3 === 0)
          gleam(cx + 1.4 * w * sin(seed), cy - w, 0.44 * w, white, 0.3 * cos(seed));
      }
    }
    if (age < 0) {
      // Leicht geneigtes, freches Bonbon mit Lackglanz und Rennflossen.
      const u = -age / 1.4;
      const bank = 0.63 * Math.atan2(-2.7 * span * cos(2.7 * u), rise * (1.6 - 6 * u + 7.2 * u * u));
      const s = motion ? width * (0.64 + 0.36 * sin(PI * u)) : min(48, width);
      const beat = motion ? sin(44 * age) : 0;
      const dx = motion ? px(u) : -min(0.63 * size, 54),
        dy = motion ? py(u) : -size * 0.48 - s * 0.48;
      alpha(min((1.4 + age) * 7, -age * (motion ? 27 : 6)));
      if (motion && age > -0.39) {
        const power = cap((age + 0.39) / 0.35);
        ctx.save();
        ctx.globalAlpha *= power;
        light(dx * 0.43, 0, burst * 0.62, burst * 0.26, '#ffc62e88', '#ff451748');
        ctx.restore();
      }
      at(dx, dy, s / 124, motion ? bank : -0.28);
      if (rich) light(0, -38, 96, 126, '#fff5be9c', '#ff711946');
      at(0, -43, 1, 0.06 * beat, 0.9 + 0.2 * beat);
      shape(
        'M-17 2 Q-36 -16 -17 -52 L-13 -34 Q-3 -47 -5 -89 Q11 -77 13 -47 L21 -54 Q31 -25 17 2Z',
        '#ff4c12',
        '#bf1750',
        3,
      );
      shape('M-13 3 Q-22 -11 -12 -33 L-8 -21 Q2 -41 0 -64 Q18 -38 13 2Z', '#ffdb20');
      shape('M-8 3 Q-10 -6 3 -35 Q12 -17 8 4Z', '#fffde3');
      ctx.restore();
      const steel = tint(-24, 0, 22, 4, '#7a86ac', '#ecffff', '#4a5587');
      shape('M-17 -39 L-23 -53 Q0 -61 23 -53 L17 -39Z', steel, ink);
      shape('M-26 -40 Q-7 -48 26 -40 L31 -26 L-31 -26Z', gold, ink);
      for (const side of [-1, 1]) {
        at(0, 0, side, 0, 1);
        shape(
          'M28 -25 Q39 -48 57 -42 Q47 -26 60 2 Q62 11 53 8 L31 -2Z',
          tint(35, -38, 53, 5, '#9cffff', '#11d6ec', '#1650a9'),
          ink,
        );
        shape('M40 -30 L51 -38 L47 -24Z', white);
        ctx.restore();
      }
      shape(
        'M-44 -4 Q-44 -39 0 -37 Q45 -39 44 -4 C46 26 17 61 0 63 C-18 60 -46 28 -44 -4Z',
        tint(-32, -27, 35, 32, '#ff9458', '#ff2054', '#9e1550'),
        ink,
        5.6,
      );
      shape('M-38 -9 Q-38 -31 -9 -31 Q-32 -21 -34 -4Z', '#ffceb9');
      shape('M-16 51 Q0 56 16 51 Q1 71 -16 51Z', gold, ink, 3.6);
      for (const side of [-1, 1]) {
        at(0, 0, side, 0.06 * side, 1);
        shape(
          'M3 -6 Q17 -9 34 -21 C44 5 19 19 6 7 Q2 4 3 -6Z',
          tint(0, -10, 0, 10, '#9eefff', '#ffffff', '#e2faff'),
          ink,
          3.7,
        );
        dot(15, 0, 7.6, ink, 8.2);
        dot(13, -2, 2.8, 'white');
        shape('M2 -6 Q24 -12 34 -23', null, ink, 5.4);
        ctx.restore();
      }
      shape('M-28 10 Q-8 19 29 8 Q17 39 -3 37 Q-21 34 -28 10Z', '#511334', ink, 4);
      shape('M-24 14 Q-3 20 24 12 Q5 29 -17 23Z', white);
      shape('M-12 31 Q-5 25 9 31 Q1 37 -12 31Z', '#ff6993');
      shape('M-32 14 L-25 9 M26 6 L32 10', null, ink, 3.7);
      if (rich) {
        shape('M-25 24 Q-21 33 -10 41 M21 31 L25 25', null, '#ff8b8f', 2.5);
        gleam(-29, -27, 11 + 2 * beat, white, 0.2);
      }
      ctx.restore();
    } else {
      const a = age;
      const q = motion ? a : 0.12;
      const fade = cap((0.68 - a) * 2.6);
      const grow = 1 - Math.exp(-q * 12);
      const core = cap((0.4 - q) * 4.6);
      // Alle Maße folgen der projizierten Fahrzeugbreite.
      at(0, 0, burst / 100);
      if (!motion && fade > 0) {
        alpha(fade * 0.84);
        arc(0, 10, 69, 39, blocked ? '#0569ad' : '#a71e4a', 6);
        arc(0, 10, 69, 39, blocked ? ice : gold, 3);
        gleam(-61, -8, 11, white, 0.35);
        gleam(45, 39, 10, white, -0.23);
      }
      if (motion && q < 0.65) {
        const r = 19 + 126 * (1 - Math.exp(-q * 5));
        alpha(0.82 * cap(1 - q / 0.65));
        arc(0, 19, r, r * 0.245, blocked ? '#11cbef' : '#ff6521', 7 - 6 * q);
        arc(0, 18, r, r * 0.245, blocked ? '#d9ffff' : '#fff696', 2.5);
        if (rich) arc(0, 17, r * 0.83, r * 0.21, white, 2.2, 0.18, 2.65);
      }
      if (motion && blocked && fade > 0) {
        // Elliptische Hülle mit sichtbarem Wagen in der Mitte.
        alpha(fade);
        const dome = 55 + 12 * grow;
        const shield = ctx.createRadialGradient(0, 0, dome * 0.45, 0, 0, dome);
        shield.addColorStop(0, '#36ffff00');
        shield.addColorStop(0.8, '#13e7ff40');
        shield.addColorStop(1, '#78fffcc0');
        dot(0, 0, dome, shield);
        arc(0, 0, dome, dome, '#0569ad', 5);
        arc(0, 0, dome, dome, ice, 3);
        arc(0, 0, dome - 5, dome - 5, '#eeffff', 2.3, 3.7 + q, 4.6 + q);
        arc(0, 0, dome - 5, dome - 5, '#eeffff', 2.3, 0.45 + q, 1.35 + q);
        if (motion) {
          at(0, -dome, 0.88 + 0.24 * grow, 0);
          shape(
            'M-66 14 L-39 0 L-28 6 L-10 -5 L-2 -5 L4 -28 L15 -22 L27 -36 L22 -12 L12 -15 L6 4 L28 -4 L36 1 L65 -7 L31 12 L21 6 L-4 17 L-22 9 L-32 14Z',
            ice,
            '#087ada',
            3,
          );
          shape(
            'M-57 11 L-38 5 L-29 9 L-11 1 L2 0 L6 -2 L4 8 L26 1 L34 6 L54 -2 L31 9 L23 4 L-3 13 L-21 6 L-31 11Z',
            white,
          );
          ctx.restore();
          light(0, -dome, 53, 32, '#ffffff', '#5afffff0');
          gleam(-3, -dome, 28 * core, white, 0.25);
        }
      } else if (motion && !blocked && fade > 0) {
        // Kurze helle Mitte, dann driftet die Wolke seitlich auseinander.
        alpha(cap((0.46 - q) * 3));
        light(0, 0, 112, 84, '#fff27ea9', '#ff591f71');
        const petals = rich ? 11 : 7;
        const fire = tint(-1, 0, 1, 0.1, '#ffe53d', '#ff6c0f', '#db1943');
        for (let i = 0; i < petals; i++) {
          const seed = sin(i * 22.5 + 0.7),
            curl = cos(i * 27.2);
          const phi = (tau * i) / petals + 0.19 + 0.11 * curl + q * 0.33 * seed;
          const h = sin(phi);
          const r = (0.55 + 0.45 * grow) * (24 + 7 * seed) * (1 - 0.46 * q);
          const d = 15 + grow * (31 + 6 * seed) + q * (26 + 28 * curl);
          const cx = cos(phi) * d,
            cy = h * d * (h > 0 ? 0.42 : 0.84) - q * (29 + 19 * seed);
          const ember = cap(1 - (q - 0.12) * 4 + seed * 0.23);
          if (q > 0.15) {
            alpha(fade * (1 - ember) * 0.48);
            at(cx, cy, r * 1.19, phi + 1.8 * q * curl, r);
            shape(cloud, '#79315a', '#391338', 0.13);
            shape(
              'M-.89 -.02 Q-.77 -.75 -.41 -.54 Q-.14 -1.12 .37 -.77 Q-.04 -.73 -.17 -.36 Q-.62 -.42 -.89 -.02Z',
              '#cf6471',
            );
            ctx.restore();
          }
          if (!ember) continue;
          alpha(fade * ember);
          at(cx, cy, r * (0.6 + 0.62 * ember), phi + 0.43 * curl + q * seed, r * 0.86);
          shape(cloud, fire, '#b72c32', 0.12);
          shape(
            'M-1.58 -.27 Q-.62 -.08 -.27 -.5 Q.44 -.92 .37 -.43 Q.89 -.43 .66 -.03 Q.67 .39 .14 .35 Q-.18 .91 -1.58 -.27Z',
            '#ffbf16',
          );
          shape(
            'M-1.51 -.19 Q-.68 .04 -.37 -.18 Q.03 -.54 .22 -.04 Q-.04 -.11 -.28 .22 Q-.57 .39 -1.51 -.19Z',
            '#fff99a',
          );
          ctx.restore();
        }
        if (core) {
          alpha(core);
          light(0, -7, 64, 55, '#ffffff', '#fff53cf8');
          light(0, -8, 144, 8, '#ffffff', '#ffec7fdd');
          gleam(-8, -7, 51 * core, white, 0.49);
        }
      }
      if (motion) {
        const count = rich ? 40 : 18;
        for (let i = 0; i < count; i++) {
          const a0 = 2.399963 * i,
            seed = 0.5 + 0.5 * sin(i * 48.1);
          const u = q / (0.49 + 0.83 * seed);
          if (u >= 1) continue;
          const d = (32 + 98 * (1 - Math.exp(-q * 4)) + q * 55) * (0.66 + 0.53 * seed);
          const cx = cos(a0) * d,
            cy = (blocked ? -28 : -1) + sin(a0) * d * 0.72 - 85 * q + 91 * q * q;
          alpha(cap((1 - u) * 2.1) * cap((q + 0.008) * 17));
          const fill = blocked ? (i % 3 ? '#dfffff' : ice) : i % 3 ? '#fff78b' : gold;
          if (i % 4 === 0) {
            gleam(cx, cy, (9 + 9 * seed) * (1 - u), fill, 0.2 + q * 2);
          } else {
            const len = (5 + 24 * seed) * (1 - u) * (1 - u);
            at(cx, cy, len, a0, 1.6 + seed * 1.5);
            if (rich && i % 3 === 2 && q < 0.55)
              shape('M-2.3 0 Q-.8 -.6 .25 0 Q-.51 .53 -2.3 0Z', blocked ? '#21c8ff99' : '#ff602399');
            shape('M-1 0 L0 -.86 L.32 0 L0 .86Z', heat);
            shape('M-.72 0 L0 -.45 L.23 0 L0 .45Z', fill);
            ctx.restore();
          }
        }
      }
      ctx.restore();
    }
    ctx.restore();
  }

  // Zielpunkt aus der gerade gezeichneten Kamera. Keine zweite Simulation
  // und keine feste Position auf dem Bildschirm, auch bei Sprüngen.
  let rocketPoint = null;
  function projectPrank(x, y, width) {
    const m = g.getTransform();
    const px = ((m.a * x + m.c * y + m.e) * innerWidth) / cv.width;
    const py = ((m.b * x + m.d * y + m.f) * innerHeight) / cv.height;
    const w = (Math.hypot(m.a, m.b) * width * innerWidth) / cv.width;
    if (px > 0 && px < innerWidth && py > 0 && py < innerHeight && w > 10) rocketPoint = { x: px, y: py, w };
  }
  function rocketFX() {
    const r = S.rocket;
    if (!r || !rocketPoint || r.outcome === 3) return;
    const { x, y, w } = rocketPoint;
    const size = min(innerWidth * 0.31, innerHeight * 0.31, w);
    g.save();
    g.setTransform(cv.width / innerWidth, 0, 0, cv.height / innerHeight, 0, 0);
    rocketShow(g, x, y, size, S.t - r.at, r.outcome === 2, effects);
    g.restore();
  }
  function hazardHUD(c, x, y, span, stuntCue, block, word) {
    const r = S.rocket;
    const hit = r?.victim === c.i;
    const mine = r?.owner === c.i;
    let title, hint, tint, amount;
    if (r && r.outcome !== 3 && (hit || mine || (!c.oilSlip && !stuntCue))) {
      const target = S.drivers?.[r.victim] || botNames[r.victim];
      tint = r.outcome === 2 ? '#59ffed' : r.outcome ? '#ffdc58' : tones[9];
      if (!r.outcome) {
        title = hit ? 'RAKETENALARM!' : mine ? 'RAKETE LOS!' : 'RAKETE!';
        const guard = c.e === 2 || c.e === 6;
        hint = hit
          ? c.h || c.phase
            ? 'Schutz aktiv!'
            : guard
              ? extras[c.e] + ' zünden!'
              : c.reserve === 2 || c.reserve === 6
                ? 'Schutz einwechseln!'
                : 'Du bist das Ziel!'
          : 'Sie jagt ' + target;
        amount = clip((r.at - S.t) / 2, 0, 1);
      } else {
        title =
          r.outcome === 2 ? 'ABGEWEHRT!' : hit ? 'KABUMM!' : mine ? 'VOLLTREFFER!' : 'KNALL AUF PLATZ 1!';
        hint = hit
          ? r.outcome === 2
            ? 'Glück gehabt!'
            : 'Auto abfangen!'
          : target + (r.outcome === 2 ? ' ist geschützt' : ' hat’s erwischt');
        amount = clip(1 - (S.t - r.at) / 1.35, 0, 1);
      }
    } else if (c.oilSlip > 0.12 && !c.j) {
      tint = tones[8];
      title = 'ÖLSPUR!';
      hint = abs(c.u) > 1.25 ? 'Sanft gegenlenken!' : 'Lenkung ruhig halten!';
      amount = c.oilSlip / 1.32;
    } else return false;
    const width = min(span < 442 ? span - 18 : span - 231, 216),
      left = x - width / 2;
    g.save();
    block(left, -20 + y, width, 42, '#071229f5', 7);
    block(left, -20 + y, 12, 42, tint, 7);
    const mid = x + 16;
    word(title, mid, y + (stuntCue ? 0 : -3), 16, tint, width - 53);
    if (!stuntCue) {
      word(hint, mid, y + 10, 11, '#f4fbff', width - 53);
      rect('#354360', left + 40, y + 14, width - 53, 3);
      rect(tint, left + 40, y + 14, (width - 53) * amount, 3);
    }
    g.translate(left + 11, y - 12);
    g.scale(0.8, 0.8);
    g.fillStyle = tint;
    g.fill(glyphs[tint === tones[8] ? 8 : 9], 'evenodd');
    g.restore();
    return true;
  }

  function chaosHUD(c, x, y, span, wide, stuntCue, block, word) {
    const z = S.chaos;
    if (!z?.round) return false;
    const age = S.t - z.at;
    const incoming = !z.outcome,
      leader = c.i === z.victim,
      lucky = c.i === z.thief,
      blocked = z.outcome === 2,
      escaped = z.outcome === 4;
    const seconds = blocked || lucky ? 2.25 : leader ? prankSeconds[z.kind] : 1.65;
    if (age >= seconds || z.outcome === 3 || (stuntCue && !(leader || lucky))) return false;
    const other = S.drivers?.[z.victim] || botNames[z.victim];
    const color = incoming ? '#ffe04d' : blocked ? '#78ffed' : leader ? '#ff87c5' : '#ffde4c';
    const title = incoming
      ? leader
        ? 'ENTE IM ANFLUG!'
        : lucky
          ? 'LETZTER? JACKPOT!'
          : pranks[z.kind] + '!'
      : blocked
        ? leader
          ? 'GEKONTERT!'
          : 'ABGEBLOCKT!'
        : lucky
          ? 'GESCHENKT!'
          : escaped
            ? 'ENTWISCHT!'
            : pranks[z.kind] + '!';
    let detail;
    if (incoming)
      detail = leader ? firstAdvice(c, z.kind) : lucky ? 'Gleich gibt’s Hyper-Turbo' : 'Sie jagt ' + other;
    else if (blocked) detail = leader ? 'Du kassierst den Turbo!' : other + ' behält die Krone';
    else if (lucky) detail = z.stolen ? 'Hyper + ' + extras[z.stolen] + ' geklaut!' : 'Hyper-Turbo + Magnet';
    else if (escaped) detail = leader ? 'Die Ente geht leer aus!' : other + ' ist davongeflogen';
    else if (leader)
      detail = [
        '',
        z.stolen ? extras[z.stolen] + ' weg. Quak!' : 'Ausgebremst. Quak!',
        'Links ist rechts!',
        'Drift für einen Trick!',
      ][z.kind];
    else detail = other + ['', ' wurde ausgebremst', ' lenkt verkehrt', ' hüpft davon'][z.kind];
    const time = effects ? S.t : 0;
    const zoom = effects ? 1 + 0.15 * exp(-max(0, age + 2) * 8) * sin(21 * (age + 2)) : 1;
    const width = min(238, wide ? span - 238 : span - 12),
      left = -width * 0.5;
    const size = min(innerHeight < 460 && !wide ? 42 : 54, width * 0.24);
    const center = left + size + 3;
    const area = width - size - 14;
    const ratio = clip(incoming ? -age * 0.5 : 1 - age / seconds, 0, 1);
    // Bei Schanzen und Loopings bleibt die Leiste für das Trickfenster frei.
    g.save();
    g.translate(x, y);
    g.scale(zoom, zoom);
    block(left + 11, -20, width - 9, 41, '#071636f5', 7);
    block(left + 11, -20, 9, 41, color, 7);
    block(-left - 8, -20, 10, 41, '#ff418b', 7);
    if (!stuntCue) {
      rect('#405375', center, 14, area, 3);
      rect(color, center, 14, area * ratio, 3);
    }
    word(title, center + area * 0.5, stuntCue ? 0 : -3, 16, color, area);
    if (!stuntCue) word(detail, center + area * 0.5, 10, 11, '#f5ffff', area);
    const dx = left + size * 0.48;
    if (effects) {
      for (let i = 0; i < 8; i++) {
        const a = time * 1.6 + i * PI * 0.25,
          r = size * (0.5 + 0.05 * sin(time * 11 + i));
        const tx = dx + cos(a) * r,
          ty = sin(a) * r;
        const b = 2.9 + 1.4 * sin(time * 8 + i);
        poly(
          color,
          tx - b,
          ty,
          tx - 0.7,
          ty - 1,
          tx,
          ty - b * 1.5,
          tx + 0.7,
          ty - 1,
          tx + b,
          ty,
          tx + 0.7,
          ty + 1,
          tx,
          ty + b * 1.5,
          tx - 0.7,
          ty + 1,
        );
      }
    }
    duckMascot(
      g,
      dx,
      sin(9 * time) * 1.4,
      size,
      time,
      blocked || escaped ? 'panic' : incoming ? 'smug' : 'joy',
    );
    g.restore();
    return true;
  }
  function firstAdvice(c, kind) {
    if (c.h || c.phase) return 'Schutz aktiv!';
    if (c.e === 2 || c.e === 6) return extras[c.e] + ' zünden!';
    if (c.reserve === 2 || c.reserve === 6) return 'Tausch zu ' + extras[c.reserve] + '!';
    return [
      '',
      c.e ? 'Extra schnell zünden!' : 'Festhalten!',
      'Gleich ist links rechts!',
      'Vorsicht, Flummireifen!',
    ][kind];
  }

  function mobileHUD(c, t, pos, cars, d, section, spatial) {
    const w = innerWidth,
      h = innerHeight;
    const left = 9 + hudInset.left,
      top = 9 + hudInset.top,
      right = w - 9 - hudInset.right;
    const span = right - left;
    const compact = span < 442;
    const unit = min(1.13, (span - 99) / 196, max(1, h / 525));
    const bar = 196 * unit;
    const ink = '#06152bef',
      mint = '#58ffe6',
      gold = '#ffda4b',
      white = '#f6ffff';
    const sx = left + bar + 7,
      room = span - bar - 108;
    const alertX = (left + right) * 0.5;
    const meter = bench || showPerf;
    const wide = !compact && room >= 136;
    const second = wide ? top : top + 44 * unit + 6;
    const width = wide ? min(342, room) : min(span - (meter ? 155 : 0), 408);
    const x = wide ? clip(alertX - width * 0.5, sx, right - 101 - width) : left;
    const high = c.comet || c.hyper || c.pulse || c.b;
    const v = Math.round(c.v * 3.6);
    motion.gear = shiftGear(motion.gear || 0, c.v);
    function block(x, y, width, height, fill = ink, slant = 6) {
      poly(fill, x + slant, y, x + width, y, x + width - slant, y + height, x, y + height);
    }
    function word(value, x, y, size, fill = white, maxWidth = span, align = 'center') {
      g.font = 'italic 900 ' + size + 'px system-ui,sans-serif';
      g.fillStyle = fill;
      g.textAlign = align;
      g.fillText(value, x, y, maxWidth);
    }
    g.save();
    g.setTransform(cv.width / w, 0, 0, cv.height / h, 0, 0);
    // Position und Tempo teilen eine Zeile. Rechts bleiben die Tasten frei.
    g.save();
    g.translate(left, top);
    g.scale(unit, unit);
    block(0, 0, 196, 44, ink, 7);
    block(0, 0, 57, 44, gold, 7);
    if (crashTrial || cars.length === 1) {
      word(crashTrial ? 'TEST' : 'ZEIT', 28, 26, 15, ink, 41);
    } else {
      word(pos, 19, 31, 27, ink, 21);
      word('/' + cars.length, 38, 29, 15, ink, 18);
    }
    if (crashTrial) {
      word(exercise.value.toUpperCase(), 88, 18, 10, white, 54);
      word(crashTrial.id + 1 + ' / ' + exercise.options.length, 86, 34, 14, mint, 53);
    } else {
      word(long ? 'VON 24 KM' : 'RUNDE', 88, 16, 10, '#c5d4ea', 53);
      word(
        long ? (max(0, c.d) / 1000).toFixed(2) : clip(1 + floor(c.d / L), 1, 3) + ' / 3',
        86,
        34,
        16,
        mint,
        51,
      );
    }
    poly('#516484', 120, 7, 121, 7, 117, 36, 116, 36);
    const gear = motion.gear;
    const speedTone = c.k & 4 ? '#ff9679' : high ? gold : mint;
    word(c.w ? 'ZIEL' : v, 145, 29, 23, white, 43);
    word('KM/H', 180, 14, 9, speedTone, 22);
    block(167, 18, 21, 15, speedTone, 3);
    word(c.v < 1 ? 'N' : gear + 1, 177, 30, 12, ink, 14);
    const rpm = clip(
      (c.v - (gear ? gears[gear - 1] - 2.6 : 0)) / (gears[gear] - (gear ? gears[gear - 1] - 2.6 : 0)),
      0,
      1,
    );
    for (let n = 0; n < 12; n++)
      block(
        120 + 5.5 * n,
        37,
        5,
        3,
        n < (gear ? 0.56 + 0.44 * rpm : rpm) * 12 ? (n >= 10 ? '#ff6b54' : speedTone) : '#31435d',
        1,
      );
    g.restore();

    // Strecke und Positionen im Feld, mit Platz für die optionale FPS-Anzeige.
    const name = long
      ? stageNames[section]
      : gp
        ? hasLoop(max(0, d))
          ? 'STURMKAP'
          : street
            ? 'TUNNEL'
            : 'RIFF'
        : names[S.a];
    const time = formatTime(max(0, S.t)).slice(0, cars.length === 1 ? -2 : -4);
    g.save();
    g.translate(x, second);
    const compactBar = width < 216;
    const tall = wide ? 44 : 37;
    block(0, 0, width, tall);
    const sy = wide ? 19 : 16;
    if (sky && !compactBar) {
      const cx = width * 0.44;
      word(name.toUpperCase(), 12, sy, 12, white, cx - 25, 'left');
      ring(gold, cx, sy - 4, 4.4, 4.4, 2);
      word(c.rings + '/6', cx + 9, sy, 11, gold, 24, 'left');
      ring(mint, cx + 43, sy - 4, 4.4, 4.4, 1.8, -0.2, TAU - 0.7);
      poly(mint, cx + 46, sy - 10, cx + 51, sy - 10, cx + 49, sy - 6);
      word(c.apex + (gp ? '/3' : '/6'), cx + 52, sy, 11, mint, 24, 'left');
    } else {
      word(name.toUpperCase(), 12, sy, 12, white, width - 83, 'left');
    }
    const end = S.end < raceLimit(S.a) && !c.w;
    word(
      end ? Math.ceil(max(0, S.end - S.t)) + ' s' : time,
      width - 12,
      sy,
      13,
      end ? '#ff9679' : mint,
      compactBar ? 51 : width * 0.5 - 58,
      'right',
    );
    const bx = 12,
      bw = width - 27,
      by = tall - 10;
    rect('#34445d', bx, by - 1.5, bw, 3);
    rect(mint, bx, by - 1.5, (bw * max(0, c.d)) / finish, 3);
    const marks = long ? 12 : 3;
    for (let j = 1; j < marks; j++) rect('#eef7ffaa', bx + (bw * j) / marks, by - 3.5, 1.5, 7);
    for (const q of cars) {
      if (q.i === me) continue;
      const u = bx + (bw * max(0, q.d)) / finish;
      oval('#030c22', u, by, 4.2);
      oval(colors[q.i], u, by, 3.1);
    }
    const own = bx + (bw * max(0, c.d)) / finish;
    oval('#030c22', own, by, 6.5);
    oval(colors[c.i], own, by, 5);
    oval(white, own, by, 2.2);
    g.restore();

    // Seitenangaben kurz halten, damit die nächste Kurve sichtbar bleibt.
    const line = second + tall + 5;
    let below = line;
    if (!c.w && (c.damage || c.service)) {
      const fixed = !!c.service;
      const tone = fixed ? '#70ffb9' : c.impact || c.damage > 61 ? '#ff8865' : gold;
      block(left, below, 110, 23, ink, 4);
      word(
        fixed ? 'SERVICE' : c.impact ? ['TREFFER', 'PLANKE', 'KONTAKT'][c.hitKind] : 'SCHADEN',
        left + 9,
        below + 15,
        10,
        tone,
        57,
        'left',
      );
      word(Math.ceil(c.damage) + '%', left + 99, below + 15, 11, white, 33, 'right');
      rect(tone, left + 4, below + 20, c.damage, 2);
      below += 26;
    }
    if (delta !== null && !c.w && !crashTrial) {
      block(left, below, 110, 21, ink, 4);
      word(
        'BEST ' + (delta > 0 ? '+' : '') + delta.toFixed(2) + ' s',
        left + 55,
        below + 14,
        10,
        delta <= 0 ? mint : '#ff957f',
        95,
      );
      below += 24;
    }
    const zone = wide ? top + 50 : line;
    let sideY = max(zone, meter ? top + 83 : 0);
    if (!c.w && (c.duck || (c.chain && c.chainTime))) {
      const hue = c.duck ? gold : c.chain === 2 ? '#ff90dc' : mint;
      const y = sideY;
      block(right - 113, y, 113, 23, ink, 4);
      const title = c.duck ? 'QUAK-TURBO' : c.chainTime > 7 ? chainMoves[c.chainMove] : 'SERIE';
      word(title, right - 104, y + 15, 10, hue, 68, 'left');
      word(c.duck ? c.duck.toFixed(1) + 's' : c.chain + '/3', right - 11, y + 15, 11, white, 31, 'right');
      rect(hue, right - 111, y + 20, 103 * (c.duck ? c.duck / 2.4 : c.chainTime / 8), 2);
      sideY += 26;
    }
    if (!c.w) {
      for (const [id, key, duration] of [
        [4, 'comet', 2.25],
        [6, 'phase', 4],
        [2, 'h', 7],
        [5, 'magnet', 10],
        [7, 'vortex', 7],
      ]) {
        if (!c[key] || (c.recover && key === 'phase')) continue;
        const shade = id === 4 && c.hyper ? mint : tones[id];
        const limit = h * (wide ? 0.47 : 0.265) - 18;
        const leftSide = sideY > limit;
        const yy = leftSide ? below : sideY;
        if (yy > limit) break;
        const px = leftSide ? left : right - 94;
        block(px, yy, 94, 19, ink, 4);
        word(id === 4 && c.hyper ? 'HYPER' : extras[id], px + 9, yy + 13, 10, shade, 50, 'left');
        word(c[key].toFixed(1) + 's', px + 86, yy + 13, 10, white, 25, 'right');
        rect(shade, px + 2, yy + 17, 86 * min(1, c[key] / duration), 2);
        if (leftSide) below += 22;
        else sideY += 22;
      }
    }

    const duel = crashTrial?.id === 7 && !c.hitSeq && S.t < 1.24;
    const wait = gp ? 900 - partAt(d) : 600 - mod(d, 2000);
    const fork = (long || gp) && wait > (gp ? 16 : 48) && wait < 155;
    const draft = c.s > 0.09 && !c.z && !c.j && !c.phase && !c.cool && !c.r && c.v >= 12.5;
    const main = sky ? skyHint(c) : '';
    const timer = c.ringOut || c.ramFlash || c.recover || 0;
    const loop = sky && loopAt(d) >= 0 && loopAt(d) <= 90 + apexWindow && !c.pulse;
    const launch = c.j && !c.f;
    let cue = '',
      color = mint,
      fill = 0;
    if (S.pause) cue = 'PAUSE';
    else if (c.w) cue = (cars.length > 1 ? 'PLATZ ' + pos : 'ZIEL') + '  ·  ' + formatTime(c.w);
    else if (c.ringOut) {
      cue = 'RAUS!  ' + c.ringOut.toFixed(1) + ' s';
      color = '#ff9d79';
      fill = c.ringOut / 1.5;
    } else if (c.ramFlash) {
      cue = 'RAUSGERAMMT!  ×' + c.knockouts;
      color = gold;
      fill = c.ramFlash / 1.48;
    } else if (c.recover) {
      cue = 'ZURÜCK · GESCHÜTZT';
      fill = c.recover / 1.4;
    } else if (c.shove > 0.16) {
      cue = 'GEGENLENKEN!';
      fill = c.shove / 0.94;
    } else if (duel) cue = 'RECHTS HALTEN!';
    else if (S.t < 0) cue = String(Math.ceil(-S.t));
    else if (!crashTrial && S.t < 0.75) cue = 'LOS!';
    else if (fork)
      cue =
        (side(d) > 0 ? '‹ SCHILD' : '‹ ' + (gp ? 'KÜRZER' : 'SPRUNG')) +
        '   ' +
        Math.ceil(wait) +
        ' m   ' +
        (side(d) < 0 ? 'SCHILD ›' : (gp ? 'KÜRZER' : 'SPRUNG') + ' ›');
    else if (main) cue = main;
    else if (c.flash || c.pro)
      cue = spatial && effects && c.pro && c.j && airtime(c) > 1 ? '360° PERFEKT!' : 'PERFEKT!';
    else if (c.f) cue = 'TRICK!';
    else if (launch) cue = 'DRIFT!';
    else if (c.slide) {
      cue =
        (c.slide < 0 ? '‹ ' : '') +
        ['DRIFT', 'TURBO I', 'TURBO II', 'TURBO III'][driftStage(c.r)] +
        (c.slide > 0 ? ' ›' : '');
      fill = c.r / 1.8;
      color = driftHue(c);
    } else if (
      S.sport &&
      manual() &&
      !bench &&
      !crashTrial &&
      !c.j &&
      !c.z &&
      c.v > 18 &&
      !(c.k & 4) &&
      (!sky || loopAt(d) < -75 || loopAt(d) > 274) &&
      sportPace(c, c.v, peer ? zeroParts : activeParts) < c.v - 1.7
    ) {
      cue = 'BREMSEN';
      color = '#ff9975';
    } else if (motion.pass > 0) {
      cue = '+' + motion.count + ' ÜBERHOLT';
      color = '#7fffb9';
    } else if (motion.dash > 0.03 && !c.surge) cue = 'DASH!';
    else if (draft && !c.b && !c.comet && !c.hyper) {
      cue = canSurf(c) ? (S.sport ? 'AUSSCHEREN' : '2× LINKS / RECHTS') : 'WINDSCHATTEN';
      fill = c.s / 0.82;
    } else {
      cue = effectMessage(c);
      color = c.z ? tones[7] : gold;
      if (!cue && c.cool) {
        cue = 'DASH · ' + c.cool.toFixed(1) + ' s';
        fill = 1 - c.cool / 2.5;
      }
      if (!cue && c.last && S.t - c.split < 4) cue = 'ABSCHNITT · ' + c.last.toFixed(2) + ' s';
    }
    const y = wide ? top + 59 + (h > 340 ? 10 : 0) : min(h * 0.317, max(below, sideY, line + 18) + 19);
    const prankY = wide ? top + 78 : max(y, min(innerHeight * 0.36, max(below, sideY) + 28));
    const prank =
      !S.pause &&
      !c.w &&
      !timer &&
      !c.shove &&
      (hazardHUD(c, alertX, prankY, span, loop || launch, block, word) ||
        chaosHUD(c, alertX, prankY, span, wide, loop || launch, block, word));
    if (cue && !prank) {
      if (!duel && !S.pause && S.t < 0.75 && !crashTrial) {
        label(cue, alertX, y + 13, 36, gold);
      } else {
        const big = cue.length > 14;
        const overlap = !wide && (below > y - 17 || sideY > y - 17);
        const ww = min(
          wide || overlap ? max(150, span - 242) : span - 12,
          big ? (cue.length > 20 ? 256 : 201) : 165,
        );
        const height = fill || loop || launch ? 32 : 27;
        block(alertX - ww / 2, y - height / 2, ww, height, ink, 5);
        word(cue, alertX, y + (height === 27 ? 5 : 2), big ? 14 : 16, color, ww - 16);
        if (fill > 0) rect(color, alertX - ww / 2 + 5, y + 11, (ww - 13) * clip(fill, 0, 1), 3);
      }
    }
    if (!timer && !S.pause && (launch || loop)) {
      const baseY = prank ? prankY : y;
      const left = alertX - 68 + (prank ? 18 : 0);
      const f = launch ? 1 - jumpFraction(c) : clip((loopAt(d) - 90) / 180 + 0.5, 0, 1);
      const amount = launch ? 0.175 : apexWindow / 180;
      rect('#546e87', left, baseY + 7, 136, 5);
      rect(mint, left + 136 * (0.5 - amount), baseY + 7, 272 * amount, 5);
      rect(white, left + 132 * f, baseY + 5, 4, 9);
    }
    if (S.t < 0 && !S.pause) {
      const n = Math.ceil(-S.t);
      for (let i = 0; i < 3; i++) {
        const x = alertX + (i - 1) * 22,
          lit = i <= 3 - n;
        oval(ink, x, y + 29, 9);
        oval(lit ? '#ff4664' : '#435678', x, y + 29, 6);
        if (lit) oval('#ffe1d8', x - 1, y + 27, 2);
      }
    }
    g.restore();
  }

  // Die Startansicht nutzt die Fahrzeugbilder aus dem Rennen. Bei einem
  // Seitenwechsel bleiben Strecke, Lack und Musik erhalten.
  function phoneScene(t) {
    const box = $('phoneBanner').getBoundingClientRect();
    const factor = 720 / max(1, innerHeight);
    const w = box.width * factor,
      h = box.height * factor;
    rect('#071329', 0, 0, W, 720);
    if (!w || !h) return;
    g.save();
    g.translate(box.left * factor, box.top * factor);
    g.beginPath();
    g.rect(0, 0, w, h);
    g.clip();
    const background = street ? cityImage : $('bridge');
    const section = mode === 3 ? 1 : mode === 4 ? 2 : 0;
    const floorY = h * 0.731;
    rect(grad(0, h, '#08366e', '#19bfd4', '#20365b'), 0, 0, w, h);
    if (background.naturalWidth) {
      const bh = background.naturalHeight / (street ? 1 : 3),
        bw = background.naturalWidth;
      const zoom = max(w / bw, floorY / bh);
      const sx = (bw - w / zoom) * 0.5,
        sy = max(0, bh - floorY / zoom) * 0.58;
      g.drawImage(background, sx, sy + (street ? 0 : section * bh), w / zoom, floorY / zoom, 0, 0, w, floorY);
    }
    rect(grad(0, h * 0.51, '#020819cd', '#07122d69', '#00112c00'), 0, 0, w, h * 0.51);
    rect('#102444', 0, floorY - h * 0.024, w, h * 0.032);
    rect('#a4d3e4', 0, floorY - h * 0.025, w, h * 0.004);
    for (let i = -1; i < 22; i++) {
      rect(i % 2 ? '#e95544' : '#eaf6ff', i * w * 0.06, floorY - h * 0.019, w * 0.061, h * 0.014);
    }
    rect(
      grad(floorY, h - floorY, street ? '#273248' : '#667996', '#273752', '#0e1f3d'),
      0,
      floorY,
      w,
      h - floorY,
    );
    g.save();
    g.globalAlpha = 0.25;
    g.drawImage(asphaltTile(), 0, 0, 1024, 224, 0, floorY, w, h - floorY);
    g.restore();
    for (let i = -1; i < 7; i++) {
      const a = i * w * 0.27;
      poly(
        '#fcc451a6',
        a,
        h * 0.935,
        a + w * 0.18,
        h * 0.935,
        a + w * 0.21,
        h * 0.929,
        a + w * 0.03,
        h * 0.929,
      );
    }
    const c = { i: 0, v: 0, k: 0 },
      angle = (40 * PI) / 180;
    const r = min(w / (carGT ? 642 : 395), h / (carGT ? 410 : 527));
    g.save();
    g.translate(w * 0.5, h * 0.828);
    g.scale(r, r);
    if (street && carGT) gtPool(c, angle, true, t, 100);
    g.save();
    g.rotate(-0.1);
    aura('#010516fa', -6, -12, carGT ? 316 : 186, 73);
    oval('#020716af', 0, -15, carGT ? 237 : 125, 29);
    g.restore();
    if (carGT) {
      aura('#ff2d137c', -184, 16, 86, 95);
      aura('#acf1ff42', 210, -36, 120, 58);
    }
    fennecKart(c, angle, true, t, 100);
    g.restore();
    rect(grad(h * 0.864, h * 0.137, '#07132900', '#071329b3', '#071329'), 0, h * 0.864, w, h * 0.14);
    g.restore();
  }

  function phoneStatus() {
    put('grade', 'LV ' + rankAt(career.xp));
    put('phoneName', racerName || 'Neues Profil');
    put('raceClass', $('handling').value === 'sport' ? 'Sport' : 'Kart');
    const route = $('mode').selectedOptions[0].textContent;
    put(
      'onlineTrack',
      route + '  ·  ' + $('raceClass').textContent + (chaosEnabled ? ' · Chaos' : '') + '   ›',
    );
    const energy = $('pcEnergy');
    const soloItem = bots.value === '0' && starter > 7 ? 1 : starter;
    energy.replaceChildren(icon(soloItem), document.createTextNode(extras[soloItem]));
    energy.style.color = tones[soloItem];
  }
  function phonePage(name) {
    const menu = $('menu');
    if (!menu || live) return;
    const pages = {
      race: 'Rennen',
      online: $('invited').hidden ? 'Online' : 'Einladung',
      pilot: racerName ? 'Fahrerprofil' : 'Neues Profil',
      garage: 'Garage',
      setup: 'Setup',
      power: 'Start-Extra',
    };
    if (name !== menu.dataset.page) {
      returnOnline = name === 'pilot' && menu.dataset.page === 'online';
    }
    menu.dataset.page = name;
    showDriver(name);
    offerLobby(name);
    offerRoom(name);
    $('phoneRace').hidden = name !== 'race';
    $('phoneOnline').hidden = name !== 'online';
    $('phonePilot').hidden = name !== 'pilot';
    $('phoneSetup').hidden = name !== 'setup';
    $('loadout').hidden = $('powerDone').hidden = name !== 'power';
    $('garage').hidden = name !== 'garage';
    $('garage').open = name === 'garage';
    if (name === 'race' && !$('msg').classList.contains('summaryLine') && !peer) select();
    $('home').classList.toggle('tuning', name === 'garage');
    for (const btn of $('phoneDock').children)
      btn.setAttribute('aria-pressed', String(btn.dataset.page === (name === 'power' ? 'race' : name)));
    put('pageTitle', pages[name]);
    $('phonePanel').scrollTop = 0;
    phoneStatus();
    if (name === 'garage') refreshGarage();
  }
  // Die Bildschirm-Sperre nur auf aktiven Fahrten verhindern. Ohne
  // Unterstützung durch den Browser läuft das Spiel unverändert weiter.
  let wakeToken = null,
    wakePending = false;
  async function awake() {
    if (!navigator.wakeLock) return;
    if (document.hidden || !live || S.pause) {
      const lock = wakeToken;
      wakeToken = null;
      if (lock)
        try {
          await lock.release();
        } catch {}
      return;
    }
    if (wakeToken || wakePending) return;
    wakePending = true;
    try {
      const lock = await navigator.wakeLock.request('screen');
      wakeToken = lock;
      lock.addEventListener(
        'release',
        () => {
          if (wakeToken === lock) wakeToken = null;
        },
        { once: true },
      );
      if (document.hidden || !live || S.pause) await awake();
    } catch {
    } finally {
      wakePending = false;
    }
  }
  function phonePauseUI() {
    const paused = live && S.pause && inspection.hidden && !bench;
    $('phonePause').hidden = !paused;
    $('race').classList.toggle('phonePaused', paused);
    $('out').hidden = !bench && !me;
    $('phoneContinue').hidden = !!me;
    if (paused) {
      put('pauseTitle', me ? 'Pause beim Gastgeber' : 'Pause');
      put('pauseTrack', crashTrial ? exercise.value : names[S.a]);
      put('phoneExit', peer ? 'Raum verlassen' : 'Hauptmenü');
    }
    awake();
  }
  function setupPhone() {
    const toggle = $('chaosSwitch');
    function showRules() {
      toggle.setAttribute('aria-pressed', String(chaosEnabled));
      $('powers').classList.toggle('nitro', chaosEnabled);
      for (const button of Array.from($('powers').children).slice(7)) button.hidden = !chaosEnabled;
      if (!chaosEnabled && starter > 7) loadout(1);
      toggle.querySelector('span').textContent = chaosEnabled ? 'Chaos' : 'Klassik';
      phoneStatus();
    }
    showRules();
    toggle.onclick = () => {
      chaosEnabled = !chaosEnabled;
      writeLocal(chaosKey, chaosEnabled ? 'chaos' : 'classic');
      showRules();
    };
    for (const btn of $('phoneDock').children) btn.onclick = () => phonePage(btn.dataset.page);
    $('phoneBack').onclick = $('powerDone').onclick = $('onlineTrack').onclick = () => phonePage('race');
    $('quickPilot').onclick = () => {
      if (!$('home').hidden) phonePage('pilot');
    };
    $('pickExtra').onclick = () => phonePage('power');
    $('pilotSave').onclick = () => {
      phonePage('garage');
      requestAnimationFrame(() => $('storageInfo').scrollIntoView({ block: 'center' }));
    };
    $('phoneContinue').onclick = () => $('pause').click();
    $('phoneExit').onclick = () => $('out').click();
    $('powers').addEventListener('click', phoneStatus);
    bots.addEventListener('change', phoneStatus);
    $('mode').addEventListener('change', phoneStatus);
    $('handling').addEventListener('change', phoneStatus);
    const full = $('phoneFull');
    full.hidden = !document.fullscreenEnabled || !document.documentElement.requestFullscreen;
    full.onclick = async () => {
      try {
        if (document.fullscreenElement) await document.exitFullscreen();
        else await document.documentElement.requestFullscreen({ navigationUI: 'hide' });
      } catch {
        full.hidden = true;
      }
    };
    document.addEventListener('fullscreenchange', () => {
      full.setAttribute('aria-label', document.fullscreenElement ? 'Vollbild beenden' : 'Vollbild');
      full.setAttribute('aria-pressed', String(!!document.fullscreenElement));
    });
    // Nach einer Drehung keine Lenk- oder Gaswerte vom alten Layout übernehmen.
    let landscape = innerWidth > innerHeight;
    addEventListener('resize', () => {
      const next = innerWidth > innerHeight;
      if (live && landscape !== next) {
        reset();
        input();
      }
      landscape = next;
    });
    const keyboard = () => {
      const vv = window.visualViewport;
      const editing = !live && document.activeElement?.matches('input[type="text"]:not([readonly])');
      const height = editing && vv ? Math.round(vv.height) : innerHeight;
      $('menu').classList.toggle('typing', editing);
      $('menu').style.setProperty('--phone-height', height + 'px');
      if (editing) requestAnimationFrame(() => document.activeElement.scrollIntoView({ block: 'nearest' }));
    };
    for (const k of ['focusin', 'focusout'])
      document.addEventListener(k, () => requestAnimationFrame(keyboard));
    window.visualViewport?.addEventListener('resize', keyboard);
    addEventListener('resize', keyboard);
    keyboard();
    document.addEventListener('visibilitychange', awake);
    addEventListener('pagehide', () => {
      if (live) {
        checkpoint();
        reset();
      }
    });
    $('vibrations').hidden = typeof navigator.vibrate !== 'function';
    const noTouch =
      navigator.maxTouchPoints === 0 &&
      !('ontouchstart' in window) &&
      !matchMedia('(any-pointer:coarse)').matches;
    $('menu').classList.toggle('noTouch', noTouch);
    $('touchNotice').hidden = !noTouch;
    phonePage('race');
  }

  function paint() {
    const tm = now(),
      dt = min(0.08, max(0, tm - previous));
    previous = tm;
    if (!live || !S.pause) anim += dt;
    const t = anim,
      car = S.c[me];
    if (!live) {
      phoneScene(t);
      return;
    }
    const official = live ? standings() : null,
      pos = live ? official.findIndex((q) => q.i === me) + 1 : 0;
    if (live) updateMotion(car, dt, pos);
    else motion.celebration = max(0, motion.celebration - dt);
    g.save();
    const remainder = live && !me && !S.pause && S.t > 0 && clock > 0 && clock < 1 / 120 ? clock : 0;
    function extrapolate(q) {
      if (!remainder || q.w || q.ringOut) return { ...q };
      const d = min(finish, q.d + (q.v * remainder) / progressRatio(q));
      const x = clip(q.x + q.u * remainder + dashTravel(q, remainder), -roadEdge, roadEdge);
      const leaving = sky && !q.j && partAt(q.d) < 225 && partAt(d) >= 225;
      const flight = leaving && S.sport ? jumpTime(q.v / Math.hypot(1, rampGradient(rampSpan))) : q.flight;
      return {
        ...q,
        d,
        x: q.path && x * q.path < divider(d) ? q.path * divider(d) : x,
        dash: max(0, q.dash - remainder),
        flight,
        j: leaving ? (flight || launchTime) - (partAt(d) - 225) / max(q.v, 1) : max(0, q.j - remainder),
      };
    }
    const poses = live && (remainder || me || S.t <= 0) ? S.c.map(extrapolate) : null;
    if (poses) settle(poses);
    const pose = (q) => (poses ? poses[q.i] : q);
    const follow = pose(live && car.w ? order().find((c) => !c.w) || car : car);
    const d = live ? follow.d : sky ? 540 : mod(t * 19 + 105, L);
    const focusId = live ? S.id * 9 + follow.i : -1;
    const turnAhead = effects && live && !follow.w && !follow.j ? motion.tilt * 0.6 + motion.skid * 0.45 : 0;
    const lateral = live ? follow.x * 0.918 + spread(d) * Math.sign(follow.x) + turnAhead : -1 + spread(d);
    if (focus !== focusId) {
      look = lateral;
      zoom = 0;
      focus = focusId;
    }
    if (!live || !S.pause) look += (lateral - look) * (1 - exp(-dt * (follow.dash ? 17 : 11.5)));
    const aim =
      live && carGT && effects && !car.w ? clip(motion.yaw * 0.82, -0.42, 0.42) * min(1, car.v / 12) : 0;
    const cam = lateral + 1.48 * Math.tanh((look - lateral) / 1.48) + aim;
    const a = street ? 2 : long ? clip(floor(d / 8000), 0, 2) : sky ? floor(vistaAt(sectorAt(d)) / 2) : S.a;
    if (!live || !S.pause)
      zoom +=
        ((live && !follow.z && (follow.comet || follow.b || follow.duck || follow.surge)
          ? follow.comet
            ? 1.48
            : 1
          : 0) -
          zoom) *
        (1 - exp(-dt * 7));
    const impulse = live && effects && !car.w ? max(motion.kick * 2, motion.dash, car.j * 0.46) : 0;
    // Tiefere Perspektive hinter dem GT. Die Tangente im Looping benutzt
    // dieselbe Kamera und denselben Abstand wie die Anfahrt.
    const close = live && carGT && !reduceMotion;
    const behind = close ? 6.48 : 8;
    const heightAtCar =
      (close ? 318 + (effects ? 10 * motion.pitch : 0) : 310) - (live ? 116 - 74 * ease((W - 515) / 550) : 0);
    const speedLens = close && effects ? 0.044 * motion.speedLens : 0;
    const F =
      (min(W * 0.793, 615) - (zoom + 0.57 * impulse) * min(33, W * 0.038)) * (close ? 0.925 - speedLens : 1);
    const section = clip(floor(d / 2000), 0, 11);
    const chase = live && sky && !reduceMotion;
    const onArc = chase && loopAt(d) > -207 && loopAt(d) < 181;
    rocketPoint = null;
    const spatial = live && showOrbit(follow, pose, t, a);
    if (!spatial) {
      if (onArc) arcBackground(loopAt(d), d, t, cam);
      else if (street) nightSky(d, t, cam);
      else world(d, t, cam);
      // Nur die Strecke neigt sich. Horizont und Anzeigen bleiben stabil.
      const sLoop = loopAt(d);
      if (!live && carGT) nightShowcase(t);
      else if (!live && sky) {
        g.translate(W * 0.17, 0);
        const demo = 540 + (effects ? sin(t * 0.55) * 20 : 0);
        loopView(demo, { d: demo, x: 0 }, 0, t, F, pose, false);
      } else if (!chase && live && sky && sLoop >= -105 && sLoop <= 285) {
        loopView(d, follow, cam, t, F, pose, false);
      } else {
        raceCamera(car);
        const row = [],
          obj = [];
        const height = roadHeight;
        const base =
          height(d) +
          (sky && live
            ? ((follow.j ? (airtime(follow) > 1 ? flyingHeight(follow) : 0) : launchHeight(d)) * 0.55 * F) /
              1000
            : 0);
        if (!chase && live && sky && sLoop < -105 && sLoop > -240) loopView(d, follow, cam, t, F, pose, true);
        let X = 0,
          V = 0;
        for (let i = 0; i <= 210; i += 2) {
          row.push(X);
          const k = curve(d + i - 7);
          X += V * 2 + k * 2;
          V += 2 * k;
        }
        const arc = onArc ? followArc(sLoop, F, behind, heightAtCar) : null;
        function proj(z, l = 0) {
          const i = floor(z / 2),
            v = row[i] + (row[i + 1] - row[i]) * (z / 2 - i);
          const extra = spread(d + z - 8) * Math.sign(l);
          if (arc) return arc(z, l + extra, v, cam, base - height(d + z - 8));
          const depth = max(0.5, z + behind - 8);
          return {
            x: W / 2 + ((v + l + extra - cam) * F) / depth,
            y: 270 + (heightAtCar * behind + (base - height(d + z - 8)) * 430) / depth,
            s: F / depth,
            depth,
          };
        }
        if (street) {
          skylineEdge(d, proj, t);
          streetTunnel(d, proj, t);
        } else {
          festival(d, proj, t);
          reefTunnel(d, proj, t);
        }
        const asphalt = street
          ? grad(275, 440, '#425165', '#192535', '#0f1825')
          : grad(
              280,
              430,
              ...[
                ['#9caec2', '#68788e', '#535f79', '#424f67'],
                ['#af7185', '#674963', '#36314c', '#24263e'],
                ['#7355a6', '#3e3266', '#1e1d48', '#101132'],
              ][a],
            );
        const trackNodes = [];
        for (let n = floor((d - 5) / 2); n < floor((d + 198) / 2); n++) {
          const z = n * 2 + 8 - d;
          if (z <= 2 || z > 206) continue;
          if (!chase && live && sky && sLoop < 0 && z > 15 - sLoop) break;
          if (arc && sLoop < 136 && z > 55 - min(0, sLoop)) break;
          if ((z > (detail ? 54 : 32) && n % 2) || (z > (detail ? 108 : 78) && n % 4)) continue;
          const p = proj(z);
          trackNodes.push({ s: p.s, x: p.x, y: p.y, n, h: spread(n * 2) * p.s, z, depth: p.depth || z });
          if (arc && p.y < -155) break;
        }
        function lane(j, u, v, c, y1 = 0, y2 = 0, limit = trackNodes.length) {
          g.fillStyle = c;
          g.beginPath();
          for (let i = 0; i < limit; i++) {
            const p = trackNodes[i];
            const x = p.x + j * (u * p.s + p.h),
              y = p.y - y1 * p.s;
            if (i === 0) g.moveTo(x, y);
            else g.lineTo(x, y);
          }
          for (let i = limit - 1; i >= 0; i--) {
            const p = trackNodes[i];
            g.lineTo(p.x + j * (v * p.s + p.h), p.y - y2 * p.s);
          }
          g.closePath();
          g.fill();
        }
        const night = a === 2,
          bank = street ? '#192531' : ['#ffdc92', '#fd995c', '#313468'][a],
          glint = street ? '#a5b7c9' : night ? '#ef54d2' : '#b7f5ff';
        for (let j of [-1, 1]) {
          lane(j, 0, 16.5, bank);
          lane(j, -0.012, 12.15, asphalt);
        }
        roadLight(d, trackNodes, lane, cam, a);
        if (street) {
          steelRails(d, trackNodes, lane);
          streetTunnelLight(d, proj, t);
        } else {
          dryRoad(trackNodes, lane, a);
          coastRails(trackNodes, lane, a);
          reefLight(d, proj, t);
        }
        for (let i = 1; i < trackNodes.length; i++) {
          const p = trackNodes[i - 1],
            q = trackNodes[i],
            n = q.n,
            z = q.z;
          const mile = n * 2;
          const fork = gp
            ? partAt(mile - 1) >= 900 && partAt(mile - 1) < 1200
            : long && mod(mile - 1, 2000) >= 600 && mod(mile - 1, 2000) < 1000;
          function bar(j, l, r, c, y = 0, h = 0) {
            poly(
              c,
              p.x + j * (p.h + l * p.s),
              p.y - y * p.s,
              p.x + j * (p.h + r * p.s),
              p.y - h * p.s,
              q.x + j * (q.h + r * q.s),
              q.y - h * q.s,
              q.x + j * (q.h + l * q.s),
              q.y - y * q.s,
            );
          }
          if (z < 98)
            for (const j of [-1, 1]) {
              if (fork) {
                const tone = side(mile) === j ? '#ba8aff' : '#10ffdb';
                bar(j, 0, 0.32, tone);
                bar(j, 0.32, 0.85, side(mile) === j ? '#ba8aff55' : '#10ffdb55');
              } else if (mod(n, 6) < 2) {
                bar(j, 3.44, 3.62, street ? '#f9f5dfbc' : '#bfdbeaaf');
                if (detail && z < 56) bar(j, 3.44, 3.48, '#ffffffb3');
              }
              if (street && z < 54 && detail) {
                if (mod(n, 9) === 1) bar(j, 0, 10.5, '#15223218');
                if (mod(n, 9) === 0) bar(j, 0, 10.5, '#040d221d');
              }
            }
        }
        if (live && S.oil?.length) oilRoad(follow, (z, x) => proj(8 + z, x), trackNodes.at(-1).z - 8);
        if (live && S.sport && carGT && detail && effects) tireMarks(follow, proj);
        if (chase && sLoop > -56 && sLoop < 203) {
          g.save();
          g.globalAlpha = ease(min(sLoop + 56, 203 - sLoop) / 24);
          arcLights(d, trackNodes, lane);
          g.restore();
        } else if (live) lightRun(follow, d, proj, a);
        if (gp) {
          for (const mark of obstacles(d)) {
            const z = mark + 8 - partAt(d);
            if (z >= 4 && z < 168) obj.push([z, 'crab', crabLane(d, mark, S.t), mark]);
          }
        }
        if (sky) {
          springboard(d, proj);
          const target = sectorAt(d) * sectorSize() + 257;
          const z = target + 8 - d;
          if (z > 4 && z < 190) obj.push([z, 'gold', skyRingAt(target)]);
        }
        for (let n = Math.ceil((d - 4) / 18); n * 18 - d < 175; n++) {
          const z = n * 18 - d + 8;
          if (
            (sky && partAt(n * 18) > 315 && partAt(n * 18) < 748) ||
            (gp && partAt(n * 18) >= 895 && partAt(n * 18) < 1205)
          )
            continue;
          const bend = gp ? curve(n * 18) : 0;
          for (const j of [-1, 1]) {
            if (abs(bend) > 0.016 && Math.sign(bend) === -j) obj.push([z, 'bend', j * 13.45, -j]);
            else obj.push([z, 'tree', j * 13.45, n]);
          }
        }
        for (let n = floor((d - 8) / step) + 1; n * step - d < 195; n++) {
          const z = n * step - d + 8;
          if (reserved(n) || onRamp(n)) continue;
          if (!splitPad(n) && !arch(n) && n % 3 === 1) {
            for (let j = 0; j < slotsAt.length; j++) {
              const dx = slotsAt[j];
              const pull = live && follow.magnet ? ease((42 - z) / 34) : 0;
              obj.push([z, 'item', dx + (follow.x - dx) * pull, prize(n, j)]);
            }
          } else if (!splitPad(n)) obj.push([z, 'pad', n]);
          else {
            if (splitIndex(n) === 6 || splitIndex(n) === 8) obj.push(bonus(z, n, true));
            if (splitIndex(n) !== 8) obj.push(bonus(z, n, false));
          }
        }
        if (live) {
          for (const c of S.c) {
            if (c.vortex) obj.push([8 + gap(follow, { d: c.vd }), 'vortex', c.vx, c.vortex]);
            if (c.wave) {
              const front = min(48, (0.78 - c.wave) * 95);
              const ahead = gap(follow, c) + front;
              obj.push([8 + ahead, 'wave', c.path ? c.path * 4.6 : 0, c.wave]);
            }
          }
          if (personal && !car.w) {
            const best = replay(S.t + remainder);
            if (best && best.d > follow.d + 1 && best.d < follow.d + 100)
              obj.push([8 + best.d - follow.d, best, best.x]);
          }
          for (const q of S.c)
            if (!q.w || q.i === follow.i) {
              const c = q.i === follow.i ? follow : pose(q);
              obj.push([8 + gap(follow, c), c, c.x]);
            }
        } else
          for (let i = 0; i < min(4, S.c.length, room ? 8 : Number(bots.value) + 1); i++) {
            const offset = [2.05, 4.5, -1.3, 2.8][i] + 0.75 * sin(t * 0.85 + i);
            const preview = { ...S.c[i], u: 3 * sin(t + i) };
            if (!i) {
              const key = ['', 'b', 'h', 'wave', 'comet', 'magnet', 'phase', 'vortex'][starter];
              if (key) preview[key] = 1;
              if (starter === 7) obj.push([17, 'vortex', -0.62, 6]);
              if (starter === 3) obj.push([13 + mod(t, 2) * 10, 'wave', 0, 0.58]);
            }
            obj.push([8 + i * 6, preview, offset]);
          }
        for (const [z, b, l, index] of obj.sort((a, b) => b[0] - a[0])) {
          if (z < 4 || z > 202 || (arc && z > trackNodes.at(-1).z + 1)) continue;
          const gateMode = b === 'pad',
            v = gateMode ? gate(l) : l;
          const { x, y, s } = proj(z, v);
          if (typeof b === 'object') {
            if (b.ghost) {
              if (z <= 9 || z >= 108) continue;
              g.save();
              g.globalAlpha = 0.42 * ease((z - 9) / 5) * ease((108 - z) / 40);
              kart(b, x, y, s, true, t);
              if (s > 15) label('BEST', x, y - 2.1 * s, 14, '#9cfff0');
              g.restore();
              continue;
            }
            const own = live ? b === follow : b.i === 0;
            if (z < 7.75 && !own) continue;
            if (live && !own && z < 10 && abs(b.x - follow.x) < 1.35 && abs(b.j - follow.j) < 0.22) continue;
            if (!own && (x < -2 * s || x > W + 2 * s)) continue;
            g.save();
            g.globalAlpha = ease((205 - z) / 50) * (own ? 1 : ease((z - 7.75) / 2.5));
            kart(b, x, y, s * (close && own ? 0.89 : 1), own, t);
            g.restore();
            continue;
          }
          if (b === 'tree' && (x < -s * 5 || x > W + 5 * s || (!detail && z > 112))) continue;
          g.save();
          g.globalAlpha = ease(
            (!detail && b === 'tree' ? 112 - z : 200 - z) / (!detail && b === 'tree' ? 34 : 66),
          );
          g.translate(x, y);
          g.scale(s, s);
          if (b === 'crab') {
            g.globalAlpha *= ease((z - 4) / 4);
            if (street) roadBlock(t, index, s);
            else reefCrab(t, index, s);
          } else if (b === 'gold') {
            g.globalAlpha *= ease((z - 4) / 5);
            goldRing(t);
          } else if (b === 'vortex') {
            whirl(t, index);
          } else if (b === 'wave') {
            const r = l ? 5.9 : 11.7;
            g.globalAlpha *= min(1, index * 4);
            oval('#247cff66', 0, 0, r, 0.7);
            for (let i = 0; i < 3; i++) {
              ring(i === 1 ? '#d2fff8' : '#40e6ff', 0, -0.23 - i * 0.24, r, 0.82 + 0.25 * i, 0.16, PI, PI);
            }
          } else if (b === 'item') {
            g.globalAlpha *= ease((z - 7.8) / 2.85);
            crystal(index, t, s);
          } else if (b === 'safe' || b === 'jump') {
            const safe = b === 'safe',
              tone = safe ? '#29f9df' : '#ba87ff';
            if (index === 6) {
              for (let x of [-3.55, 3.55]) rect(tone, x - 0.09, -5, 0.18, 5);
              rect('#091632', -3.6, -6, 7.2, 1.35);
              rect(tone, -3.6, -6.12, 7.2, 0.12);
              label(safe ? 'SCHILD' : gp ? '−45 M' : 'SPRUNG', 0, -4.96, 1.02, tone);
            } else {
              const ramp = index === 7;
              poly(
                ramp ? '#7446e7' : '#f2732d',
                -1.85,
                0,
                -1.5,
                ramp ? -1.2 : -0.47,
                1.5,
                ramp ? -1.2 : -0.47,
                1.85,
                0,
              );
              for (let j of [-1, 1])
                poly(
                  '#fff8da',
                  j * 0.85 - 0.8,
                  -0.03,
                  j * 0.85,
                  ramp ? -1.05 : -0.44,
                  j * 0.85 + 0.8,
                  -0.03,
                  j * 0.85,
                  -0.28,
                );
            }
          } else if (b === 'bend') {
            if (street && z > 9) streetBend(index, s);
            else if (z > 9) {
              g.scale(index, 1);
              for (const post of [-1.18, 1.18]) {
                rect('#0b1435', post - 0.08, -2, 0.18, 2);
                rect('#a8eaff', post - 0.08, -2, 0.06, 2);
              }
              rect('#071731', -1.72, -3.74, 3.44, 2.68);
              rect(night ? '#49ffff' : '#fff9d4', -1.63, -3.65, 3.26, 2.5);
              rect(night ? '#141349' : '#221930', -1.52, -3.54, 3.04, 2.28);
              for (const x of [-1.42, -0.16])
                poly(
                  night ? '#43ffe3' : '#ffbb16',
                  x,
                  -3.45,
                  x + 0.72,
                  -3.45,
                  x + 1.53,
                  -2.4,
                  x + 0.72,
                  -1.35,
                  x,
                  -1.35,
                  x + 0.78,
                  -2.4,
                );
            }
          } else if (b === 'tree') {
            if (street) streetSide(Math.sign(l), index, t, s);
            else landmark(long ? clip(floor((index * 18) / 8000), 0, 2) : a, index, Math.sign(l), t);
          } else if (arch(l)) {
            for (let j of [-12.45, 12.45]) rect('#07163b', j - 0.22, -6, 0.44, 6);
            rect('#061531', -12.7, -6.7, 25.4, 1.6);
            for (let k = -12; k < 12; k++)
              if (abs(k + 0.5) > 4) rect('#fff', k, -6.65 + mod(k, 2) * 0.75, 1, 0.75);
            label(
              gp && mod(l, 40) === 20
                ? street
                  ? 'HAFENTUNNEL'
                  : 'KORALLENRIFF'
                : gp
                  ? 'STURMKAP GP'
                  : sky && mod(l, 24) === 12
                    ? 'SKYLOOP'
                    : long && l > 0 && l < 240
                      ? l / 10 + ' KM'
                      : 'COAST RUSH',
              0,
              -5.49,
              1.04,
              '#ffd24d',
            );
            rect('white', -10.5, 0, 21, 0.14);
          } else {
            rect(l % 3 ? '#f96c21' : '#8d46ff', -2.12, -0.6, 4.24, 0.65);
            for (let j of [-1, 1]) poly('#fff3cb', j - 1, -0.06, j, -0.55, j + 1, -0.06, j, -0.27);
            if (l % 3 === 0) rect('#c994ff', -2.1, -0.86, 4.2, 0.24);
          }
          g.restore();
        }
      }
    }
    g.restore();
    if (!spatial) optics(a, d, cam);
    if (street) drizzle(t, car);
    if (!live) {
      if (!careerFX(t)) finishFX(t);
      return;
    }
    speedFX(car, t);
    sideRadar(car, t, W < 760);
    rocketFX();
    inventory(car);
    if (car.e === 9 || car.e === 8) {
      const wait = car.e === 9 ? Math.ceil(S.rocketReady - S.t) : 0;
      const hint =
        S.t < 0 || car.w
          ? extras[car.e]
          : car.e === 9
            ? wait > 0
              ? wait + ' s'
              : pos === 1
                ? 'PLATZ 1'
                : 'RAKETE'
            : car.j || car.d < 10.7 || !canBounce(car.d - 6.7, 10)
              ? 'WARTEN'
              : 'ÖL';
      const elem = $('useItem').querySelector('b');
      if (elem.textContent !== hint) elem.textContent = hint;
    }
    if (sky && !car.w) skyBonus(car);
    mobileHUD(car, t, pos, official, d, section, spatial);
  }
  let peer,
    link,
    peers = [],
    slots = [],
    room = '',
    gen = 0,
    waiting,
    stamp = 0,
    sent = 0,
    target = null,
    auto = false;
  let history3 = [],
    viewTime = null,
    driverTime = null,
    jitter = 0,
    spacing = 1 / 15;
  const fields =
    'd x v u axis surge b h j r f e k w z s split last path pro flash roll reserve used usedAt comet hyper phase magnet wave grace vortex vd vx dash cool dir chain chainTime chainMove duck quacks rings apex pulse halo slide hop tier flare damage impact service rack yaw spin hitSide hitEnd hitPower scrape noseL noseR doorL doorR tailL tailR hitKind hitSeq hitDelta back shove ramBy ramSide ramSpeed ringOut recover ramFlash knockouts slipTime loadLong loadSide flight oilSlip oily'.split(
      ' ',
    );
  // Für laufende Rennen ganzzahlige Millimeterwerte übertragen. Die Lobby nutzt vollständige Daten.
  function encode() {
    const s = {
      ...S,
      t: Math.round(S.t * 10000) / 10000,
      end: Math.round(S.end * 1000) / 1000,
      ranking: order().map((q) => q.i),
      c: S.c.map((c) => fields.map((k) => Math.round(c[k] * 1000))),
    };
    return s;
  }
  function decode(s) {
    if (!Array.isArray(s.c[0])) return s;
    const cars = [];
    for (const v of s.c) {
      if (!Array.isArray(v) || v.length !== fields.length || !v.every(Number.isSafeInteger)) return null;
      const c = { i: cars.length };
      for (let i = 0; i < fields.length; i++) c[fields[i]] = v[i] / 1000;
      cars.push(c);
    }
    return { ...s, c: cars };
  }
  const held = new Map(),
    tickets = {};
  function say(t) {
    put('msg', t);
    $('msg').classList.remove('summaryLine');
    $('phonePanel').scrollTop = 0;
  }
  // Die Übung läuft im normalen Rennen mit definierten Anfahrten.
  // Es gibt dafür weder einen Karriereeintrag noch eine Zeitmessung.
  const exercise = $('crashCase');
  let crashTrial = null;
  function crashStart() {
    if (peer || bench || (live && !crashTrial)) return;
    const id = exercise.selectedIndex;
    crashTrial = { id, until: 3.35, over: false };
    fresh(5, undefined, id === 4 ? 3 : id === 3 ? 1 : 2);
    S.drivers = nameGrid(S.c.length);
    S.t = -1.5;
    beginRecord(false);
    ride = null;
    activeParts = zeroParts;
    const [a, b, c] = S.c;
    for (const q of S.c) Object.assign(q, { d: 256, x: 0, v: 34, e: 0 });
    if (id === 0 || id === 4) {
      Object.assign(a, { x: id ? 0 : 0.63, v: 59, comet: 1.4 });
      Object.assign(b, { d: 297, v: 16 });
      if (c) Object.assign(c, { d: 323, v: 6 });
    } else if (id === 1) {
      Object.assign(a, { x: -5, u: 17 });
      Object.assign(b, { x: 6, u: -17, d: 255.2 });
    } else if (id === 2) {
      Object.assign(a, { d: 302, v: 18 });
      Object.assign(b, { x: -0.64, v: 60, comet: 1.6 });
    } else if (id === 7) {
      Object.assign(a, { x: 3.55, d: 278, v: 34 });
      Object.assign(b, { x: 9.35, d: 278, v: 34 });
      crashTrial.until = 3.7;
    } else if (id === 5 || id === 6) {
      const [inside, outside] = id === 5 ? [a, b] : [b, a];
      Object.assign(inside, {
        x: S.sport ? 8.5 : 8.73,
        d: 339,
        v: 36,
        u: 16.5,
        yaw: S.sport ? 0.21 : 0.07,
        rack: 0.85,
      });
      Object.assign(outside, { x: 11.79, d: 339.51, v: 34 });
      crashTrial.until = 2.12;
    } else {
      Object.assign(a, { x: S.sport ? 5.9 : 10.5, v: 48, u: 17, yaw: 0.39 });
    }
    screen(true);
  }
  function endTrial() {
    if (crashTrial.id === 7 && S.c[0].knockouts) crashTrial.until = min(crashTrial.until, S.t + 1.95);
    if (crashTrial.id < 5 && S.c[0].hitSeq)
      crashTrial.until = min(crashTrial.until, S.t + (crashTrial.id === 4 ? 1.78 : 1.25));
    if (S.t < crashTrial.until) return;
    crashTrial.over = S.pause = true;
    reset();
    pauseLabel();
  }

  const inspection = $('inspection'),
    inspector = $('inspectDriver'),
    model = $('inspectModel'),
    compare = $('inspectCompare'),
    zoneList = $('inspectZones'),
    panelNames = ['Vorne links', 'Vorne rechts', 'Tür links', 'Tür rechts', 'Heck links', 'Heck rechts'],
    panelViews = [-2.55, 2.55, -1.4, 1.4, -0.59, 0.59];
  const zoneColor = (v) => (v >= 24 ? '#ff796d' : v >= 10 ? '#ffb563' : v > 0 ? '#ffe689' : '#6be4d9');
  let inspectionYaw = 0,
    cleanView = false,
    rotateFrame = 0,
    stillDriver;
  // Der kleine Wagen in der Anzeige und die Ansicht ohne WebGL verwenden
  // dieselben sechs Lackflächen. Fahrtrichtung ist oben.
  const zoneShapes = [
    'M.75 -22 Q10 -22 10 -16 L10 -8 1 -10Z',
    'M1 -8 L10 -6 10 9 1 10Z',
    'M1 12 L10 11 10 19 Q10 22 6 22 L1 22Z',
    'M-7 -7 Q0 -10 7 -7 L5 -2 H-5 Z M-5 6 H5 L7 10 Q0 12 -7 10Z',
  ].map((path) => new Path2D(path));
  function panelMap(ctx, c, x, y, scale, clean = false) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(scale, scale);
    for (let i = 0; i < 6; i++) {
      ctx.save();
      if (!(i % 2)) ctx.scale(-1, 1);
      ctx.fillStyle = zoneColor(clean ? 0 : c[panels[i]]);
      ctx.fill(zoneShapes[i >> 1]);
      ctx.restore();
    }
    ctx.fillStyle = '#0a1930d9';
    ctx.fill(zoneShapes[3]);
    ctx.restore();
  }
  function inspectSprite(ctx, car) {
    const ready = (carGT ? gt : fennec).naturalWidth;
    panelMap(ctx, car, ready ? 808 : 480, 228, ready ? 7.5 : 9, cleanView);
    if (!ready) return;
    // Im Sparmodus die tatsächliche Lackierung und die Schrammen aus
    // dem Rennen neben der Draufsicht zeigen. Kein zweiter WebGL-Kontext.
    const previous = g;
    const angle = Math.sign(inspectionYaw) * (abs(inspectionYaw) > 1 ? 0.838 : 0.49);
    const stationary = { i: car.i, k: 0 };
    g = ctx;
    ctx.save();
    try {
      ctx.translate(358, 380);
      const scale = carGT ? 0.98 : 1.29;
      ctx.scale(scale, scale);
      oval('#010d258a', 0, -5, carGT ? 302 : 176, 28);
      fennecKart(stationary, angle, false, 0, 84, false);
      if (!cleanView) damageFX(car, angle, 0, 84, false, carGT, true);
    } finally {
      ctx.restore();
      g = previous;
    }
  }
  function drawInspection() {
    if (inspection.hidden) return;
    const car = S.c[+inspector.value];
    const ctx = model.getContext('2d');
    ctx.clearRect(0, 0, 960, 458);
    let image = null;
    const renderer = driver || stillDriver;
    if (renderer) {
      try {
        image = galleryModel(renderer, car);
      } catch (error) {
        console.warn('Fahrzeugansicht', error);
      }
    }
    if (image) {
      const lift = sin(inspectElevation);
      const half =
        ((carGT ? 220 : 178) * (1 + 0.64 * abs(sin(inspectionYaw)))) / (1 + lift * 0.65) / inspectScale;
      ctx.save();
      ctx.translate(
        480,
        229 + ((carGT ? 115 : 141) * cos(inspectElevation)) / (1 + lift * 0.74) / inspectScale,
      );
      ctx.scale(half, (50 + lift * (carGT ? 136 : 80)) / inspectScale);
      const shade = ctx.createRadialGradient(0, 0, 0.1, 0, 0, 1.1);
      shade.addColorStop(0, '#000613f5');
      shade.addColorStop(1, '#020b1a00');
      ctx.fillStyle = shade;
      ctx.fillRect(-1.1, -1.1, 2.2, 2.2);
      ctx.restore();
      ctx.drawImage(image, 0, 0);
    } else {
      inspectSprite(ctx, car);
    }
    model.tabIndex = image ? 0 : -1;
    model.setAttribute(
      'aria-label',
      image ? 'Auto drehen mit Ziehen oder Pfeiltasten' : 'Schadenszonen von oben',
    );
    put('inspectHint', image ? '360° · Ziehen und zoomen' : 'Draufsicht · Front oben');
    compare.hidden = showroom || !car.damage;
    if (showroom)
      put(
        'inspectNote',
        image
          ? 'Mit Maus oder Finger drehen. Mausrad oder zwei Finger zum Zoomen.'
          : 'Klassische Ansicht · Für die 3D-Ansicht brauchst du WebGL 2.',
      );
    compare.setAttribute('aria-pressed', String(cleanView));
    put('inspectCompare', cleanView ? 'Mit Schaden' : 'Intakt ansehen');
  }
  function turnInspection(angle) {
    inspectionYaw = angle;
    if (!rotateFrame)
      rotateFrame = requestAnimationFrame(() => {
        rotateFrame = 0;
        drawInspection();
      });
  }
  function selectPanel(i) {
    const car = S.c[+inspector.value],
      value = car[panels[i]];
    cleanView = false;
    for (const [j, b] of Array.from(zoneList.children).entries())
      b.setAttribute('aria-pressed', String(i === j));
    const note =
      i < 2
        ? 'Weniger Halt beim Einlenken.'
        : i < 4
          ? 'Mehr Luftwiderstand.'
          : 'Das Heck bricht leichter aus.';
    put(
      'inspectNote',
      value
        ? panelNames[i] +
            ' · ' +
            (value < 10 ? 'Leichte Delle' : value < 24 ? 'Eingedrückt' : 'Stark verformt') +
            '. ' +
            (S.sport || i === 2 || i === 3 ? note : 'Weniger Haftung.')
        : panelNames[i] + ' · Intakt.',
    );
    inspectionYaw = panelViews[i];
    inspectElevation = 0.24;
    inspectScale = 1;
    drawInspection();
  }
  function selectBody() {
    const c = S.c[+inspector.value];
    const cause = [
      'Hindernis',
      'Leitplanke',
      c.hitEnd === 1 ? 'Fronttreffer' : c.hitEnd === -1 ? 'Hecktreffer' : 'Seitentreffer',
    ][c.hitKind];
    put(
      'inspectHit',
      c.hitSeq
        ? cause + ' · Δv\u00a0' + Math.round(c.hitDelta * 3.6) + '\u00a0km/h'
        : c.damage
          ? 'Karosserieschaden'
          : 'Kein Schaden',
    );

    put('inspectLoss', Math.ceil(c.damage) + ' %');
    let worst = 4;
    for (const [i, b] of Array.from(zoneList.children).entries()) {
      const v = c[panels[i]],
        tint = zoneColor(v);
      if (v > c[panels[worst]]) worst = i;
      b.style.setProperty('--ink', tint);
      b.style.setProperty('--panel', tint + (v ? '30' : '0e'));
      b.textContent = panelNames[i];
      b.title = panelNames[i] + ' · ' + (v ? Math.ceil(v) + ' Schadenspunkte' : 'intakt');
      b.setAttribute('aria-label', b.title);
    }
    selectPanel(showroom ? 0 : worst);
  }
  function checkBody() {
    const show = showroom || (live && S.pause && !bench && (!!crashTrial || S.c.some((c) => c.damage)));
    if (show === !inspection.hidden) return;
    inspection.hidden = !show;
    $('race').classList.toggle('inspecting', !!show);
    modelPointers.clear();
    if (!show) return;
    inspection.scrollTop = 0;
    put(
      'inspectTitle',
      showroom
        ? '360°  /  FAHRZEUG'
        : crashTrial
          ? crashTrial.id === 7 && crashTrial.over
            ? S.c[0].knockouts
              ? 'ERFOLGREICH RAUSGERAMMT'
              : 'NOCHMAL MIT MEHR SCHWUNG'
            : 'CRASHTEST  /  ' + exercise.value.toUpperCase()
          : 'PAUSE  /  SCHADENSANALYSE',
    );
    inspector.hidden = showroom;
    inspection.querySelector('.pit-total').hidden = showroom;
    $('inspectResume').hidden = showroom || !!me || !!crashTrial?.over;
    $('inspectRetry').hidden = $('inspectNext').hidden = !crashTrial;
    put('inspectExit', showroom ? 'Zurück' : peer ? 'Raum verlassen' : 'Hauptmenü');
    inspector.replaceChildren(
      ...S.c.map(
        (c, i) =>
          new Option(
            i === me ? 'Dein Wagen' : (S.drivers?.[i] || 'Bot ' + i) + ' · ' + Math.ceil(c.damage) + ' %',
            String(i),
          ),
      ),
    );
    // Bei einem erfolgreichen Rammversuch direkt den Schaden am
    // getroffenen Fahrzeug zeigen. Der eigene Wagen bleibt auswählbar.
    const showTarget = crashTrial?.over && (crashTrial.id === 5 || crashTrial.id === 7) && S.c[0].knockouts;
    inspector.value = String(showTarget ? 1 : me);
    inspector.disabled = S.c.length === 1;
    selectBody();
    if (showroom) put('inspectHit', carGT ? '808 GT' : 'Fennec');
    if (!driver && !stillDriver && (showroom || $('gfx').selectedIndex !== 1)) {
      const id = driverRequest;
      Promise.resolve()
        .then(() => Promise.all([loadDriverMesh(), carGT ? null : kartBuffer || loadDriverMesh(true)]))
        .then(([data, kart]) => {
          if (inspection.hidden || driver || stillDriver || id !== driverRequest) return;
          stillDriver = makeDriverGL(data);
          kartBuffer = kart;
          drawInspection();
        })
        .catch(() => {});
    }
  }
  for (const i of panels.keys()) {
    const zone = document.createElement('button');
    zone.type = 'button';
    zone.onclick = () => selectPanel(i);
    zoneList.append(zone);
  }
  // Dieselbe Karosserie und dieselben Dellen wie im Rennen. Im Stand
  // genügt ein Bild pro Eingabe, auch bei langsamer Grafik.
  let showroom = false,
    inspectElevation = 0.24,
    inspectScale = 1,
    garageKart = null;
  const modelPointers = new Map();
  function galleryModel(renderer, car) {
    const { gl, canvas } = renderer;
    if (gl.isContextLost() || (!carGT && !kartBuffer)) return null;
    if (canvas.width !== 960) canvas.width = 960;
    if (canvas.height !== 458) canvas.height = 458;
    gl.viewport(0, 0, 960, 458);
    gl.clearColor(0, 0, 0, 0);
    gl.depthMask(true);
    gl.disable(gl.BLEND);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const z = carGT ? 0.71 : 0.97;
    const r = (carGT ? 7.85 : 6.85) * inspectScale;
    const lift = sin(inspectElevation),
      radius = cos(inspectElevation) * r;
    const eye = [radius * sin(inspectionYaw), -radius * cos(inspectionYaw), z + lift * r];
    const vf = (carGT ? 0.182 : 0.204) + lift * (carGT ? 0.195 : 0.09);
    const view = orbitProject(eye, [0, 0, z], [0, 0, 1], (vf * 960) / 458, vf);
    const frame = { p: [0, 0, 0], r: [1, 0, 0], f: [0, 1, 0], u: [0, 0, 1] };
    const data = cleanView ? { i: car.i, d: car.d } : car;
    const vehicle = { c: { ...data, k: 0, v: 0, phase: 0 }, frame, steer: 0, suspension: [0, 0, 0] };
    if (!carGT && !orbitScene?.kart && !garageKart) garageKart = makeOrbitKart(gl, kartBuffer);
    orbitDriverDraw(
      { renderer, kart: orbitScene?.kart || garageKart },
      vehicle,
      { ...view, fog: [0.59, 0.78, 1] },
      0,
    );
    return canvas;
  }
  $('look360').onclick = () => {
    if (live || peer) return;
    showroom = true;
    $('menu').inert = true;
    checkBody();
    $('inspectExit').focus({ preventScroll: true });
  };
  function closeGallery() {
    showroom = false;
    $('menu').inert = false;
    checkBody();
    $('look360').focus({ preventScroll: true });
  }
  window.addEventListener('keydown', (e) => {
    if (showroom && e.code === 'Escape') closeGallery();
  });
  function inspectSpan() {
    const [a, b] = modelPointers.values();
    return a && b ? Math.hypot(a.x - b.x, a.y - b.y) : 0;
  }
  model.onpointerdown = (e) => {
    if (model.tabIndex < 0 || modelPointers.size >= 2 || e.button !== 0) return;
    model.setPointerCapture(e.pointerId);
    modelPointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  };
  model.onpointermove = (e) => {
    const p = modelPointers.get(e.pointerId);
    if (!p) return;
    const span = inspectSpan();
    if (!span) {
      inspectionYaw += ((e.clientX - p.x) * TAU) / model.clientWidth;
      inspectElevation = clip(inspectElevation + ((p.y - e.clientY) * 1.55) / model.clientHeight, 0.04, 1.44);
    }
    p.x = e.clientX;
    p.y = e.clientY;
    if (span > 1) inspectScale = clip((inspectScale * span) / max(1, inspectSpan()), 0.66, 1.4);
    turnInspection(inspectionYaw);
  };
  for (const event of ['pointerup', 'pointercancel', 'lostpointercapture'])
    model.addEventListener(event, (e) => modelPointers.delete(e.pointerId));
  model.addEventListener(
    'wheel',
    (e) => {
      if (model.tabIndex < 0) return;
      e.preventDefault();
      inspectScale = clip(inspectScale + clip(e.deltaY * 0.001, -0.14, 0.14), 0.66, 1.4);
      turnInspection(inspectionYaw);
    },
    { passive: false },
  );
  model.onkeydown = (e) => {
    if (model.tabIndex < 0) return;
    switch (e.code) {
      case 'ArrowLeft':
        inspectionYaw -= 0.14;
        break;
      case 'ArrowRight':
        inspectionYaw += 0.14;
        break;
      case 'ArrowUp':
        inspectElevation = min(1.44, inspectElevation + 0.08);
        break;
      case 'ArrowDown':
        inspectElevation = max(0.04, inspectElevation - 0.08);
        break;
      case 'Minus':
        inspectScale = min(1.4, inspectScale + 0.06);
        break;
      case 'Equal':
        inspectScale = max(0.66, inspectScale - 0.06);
        break;
      default:
        return;
    }
    e.preventDefault();
    turnInspection(inspectionYaw);
  };
  compare.onclick = () => {
    cleanView = !cleanView;
    drawInspection();
  };
  inspector.onchange = selectBody;
  $('inspectResume').onclick = () => $('pause').click();
  $('inspectExit').onclick = () => (showroom ? closeGallery() : requestExit());
  $('inspectRetry').onclick = $('crashStart').onclick = crashStart;
  $('inspectNext').onclick = () => {
    exercise.selectedIndex = (exercise.selectedIndex + 1) % exercise.options.length;
    crashStart();
  };

  function pauseLabel() {
    checkBody();
    phonePauseUI();
    showWaiting();
    $('pause').hidden = !!me || !!crashTrial?.over;
    $('pause').setAttribute('aria-pressed', String(!!S.pause));
    $('pause').setAttribute('aria-label', S.pause ? 'Weiterfahren' : 'Pause');
  }
  const steering = $('steering'),
    response = $('response'),
    stick = $('stick'),
    wheel = $('wheel');
  const steerButtons = [...wheel.querySelectorAll('button')];
  const pedals = $('pedals');
  remember(pedals, 'auto');
  remember($('handling'), 'sport');
  $('handling').onchange = () => {
    const top = $('phonePanel').scrollTop;
    select();
    setupSteering();
    $('phonePanel').scrollTop = top;
  };
  const manual = () => pedals.value === 'manual';
  function pedalLayout() {
    $('gasKey').hidden = !manual();
    $('extraKey').hidden = manual();
    $('pedalPad').classList.toggle('manual', manual());
  }
  pedals.onchange = pedalLayout;
  pedalLayout();
  remember(steering, 'stick');
  remember(response, 'balanced');
  remember($('quickDash'), 'double');
  const vibrations = $('vibrations');
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
  remember(vibrations, reduceMotion ? 'off' : 'on');
  let profile = response.selectedIndex;
  function setupSteering() {
    const analog = steering.value === 'stick',
      sport = $('handling').value === 'sport';
    $('quickDash').hidden = sport;
    profile = response.selectedIndex;
    stick.hidden = !analog;
    for (const button of steerButtons) button.hidden = analog;
    put(
      'steerTip',
      (analog
        ? 'Zieh den Regler nach links oder rechts. '
        : 'Wische zwischen den Pfeilen, um die Richtung zu wechseln. ') +
        (sport
          ? 'Sport · ohne Dash. '
          : $('quickDash').value === 'key'
            ? 'Doppeltipp ist aus. '
            : 'Ein Doppeltipp auf derselben Seite löst einen Dash aus. ') +
        [
          'Kurzes Antippen korrigiert die Spur sanft.',
          'Kleine Bewegungen lenken besonders fein.',
          'Mit „Direkt“ erreicht die Lenkung in weniger als einer Zehntelsekunde den vollen Einschlag.',
        ][profile],
    );
    placeManeuver();
  }
  $('quickDash').onchange = steering.onchange = response.onchange = setupSteering;
  setupSteering();
  const direction = (k) => Number(!!(k & 2)) - Number(!!(k & 1));
  let testAxis = 0;
  let stickTouch = null,
    stickAxis = 0,
    localAxis = 0,
    throttle = manual() ? 0 : 1,
    braking = 0,
    pendingAxis = false;
  let tapTime = -1,
    tapKey = 0;
  const pointers = new Map();
  function idleStick() {
    stickAxis = 0;
    stickTouch = null;
    stick.classList.remove('active');
    stick.firstElementChild.style.transform = '';
  }
  function reset() {
    tapTime = -1;
    tapKey = 0;
    pendingAxis = false;
    for (const m of slots) if (m) m.k = m.edge = m.axis = m.gas = m.brake = 0;
    held.clear();
    pointers.clear();
    for (const pedal of document.querySelectorAll('#pedalPad [data-level]')) showPedal(pedal, 1);
    throttle = manual() ? 0 : 1;
    braking = 0;
    idleStick();
    keys = edge = localAxis = 0;
    document.querySelectorAll('[data-k], #useItem').forEach((b) => b.classList.remove('on'));
  }
  function dash(side) {
    if (!side || S.t < 0 || S.sport) return;
    if (live && !link && !bench && !S.pause) advancePhysics(now());
    edge |= side < 0 ? 64 : 128;
    tapKey = 0;
  }
  function directionalTap(side) {
    // Die Lenkung darf den gehaltenen Drift nicht als Doppeltipp abbrechen.
    if (keys & 8 || Array.from(held.values()).some((k) => k & 8)) {
      tapKey = 0;
      return;
    }
    if (!side || S.t < 0 || $('quickDash').value === 'key') return;
    const time = now();
    if (tapKey === side && time - tapTime <= 0.27) dash(side);
    else {
      tapKey = side;
      tapTime = time;
    }
  }
  const lineControl = $('padLine'),
    deadControl = $('padDead');
  function tuneAxis() {
    $('lineText').textContent = lineControl.value + ' %';
    $('deadText').textContent = deadControl.value + ' %';
    showSteering(analogValue(testAxis, +deadControl.value / 100));
  }
  function showSteering(value) {
    $('axisNeedle').style.left = 50 + 47 * value + '%';
    $('axisAmount').textContent =
      (value < 0 ? '‹ ' : value > 0 ? '› ' : '') + Math.round(abs(value) * 100) + ' %';
  }
  for (const slider of [lineControl, deadControl]) {
    try {
      const saved = localStorage.getItem('coast4-' + slider.id);
      if (saved !== null && Number.isFinite(+saved)) slider.value = saved;
    } catch {}
    slider.oninput = () => {
      try {
        localStorage.setItem('coast4-' + slider.id, slider.value);
      } catch {}
      tuneAxis();
    };
  }
  // Beide Achsenhälften sind symmetrisch. Ein sanfter Verlauf um den
  // Nullpunkt verhindert Sprünge. Voller Ausschlag bleibt erreichbar.
  function analogValue(raw, dead) {
    if (!Number.isFinite(raw)) return 0;
    const a = clip((abs(raw) - dead) / (1 - dead), 0, 1);
    const f = +lineControl.value * 0.01,
      w = profile === 1 ? 0.4 + 0.58 * f : profile === 2 ? 0.34 * f : f;
    const output = a * (1 - w + w * (0.54 * a + 0.46 * a * a));
    return (Math.sign(raw) * Math.round(output * 1000)) / 1000;
  }
  response.addEventListener('change', tuneAxis);
  tuneAxis();
  let previewTouch = null;
  const previewBar = $('padMeter');
  function tryStick(e) {
    if (e.pointerId !== previewTouch) return;
    const r = previewBar.getBoundingClientRect();
    testAxis = clip((e.clientX - r.left - r.width * 0.5) / (r.width * 0.47), -1, 1);
    showSteering(analogValue(testAxis, +deadControl.value * 0.01));
  }
  previewBar.onpointerdown = (e) => {
    previewTouch = e.pointerId;
    previewBar.setPointerCapture(previewTouch);
    tryStick(e);
  };
  previewBar.onpointermove = tryStick;
  previewBar.onlostpointercapture = () => {
    previewTouch = null;
    testAxis = 0;
    showSteering(0);
  };
  // Erst die seit dem letzten Bild verstrichene Zeit mit der bisherigen
  // Eingabe simulieren. Auch kurze Lenkimpulse erreichen einen festen Tick.
  function advancePhysics(t) {
    const h = 1 / 120;
    // Im Crashtest bleibt der Aufprall kurz in Zeitlupe sichtbar.
    const slowMotion = crashTrial && effects && S.c[0].impact > 0;
    clock += clip(t - physicsStamp, 0, 0.15) * (slowMotion ? 0.34 : 1);
    physicsStamp = max(physicsStamp, t);
    while (clock + 1e-10 >= h && live && !S.pause) {
      clock = max(0, clock - h);
      if (bench) keys = bot(S.c[0]);
      tick(h);
    }
  }
  function input(sampled = false) {
    if (!sampled && live && !link && !bench && !S.pause) {
      advancePhysics(now());
      if (!live) return;
    }
    const old = keys,
      previousAxis = localAxis,
      oldGas = throttle,
      oldBrake = braking;
    keys = 0;
    // Beim Lenken zählt die letzte Richtung. Auf demselben Pedal
    // gilt der stärkste Finger, bis er loslässt.
    throttle = manual() ? 0 : 1;
    braking = 0;
    for (const [id, k] of held) {
      if (k & 3) keys &= ~3;
      keys |= k;
      if (k & 4) braking = max(braking, pointers.get(id)?.level ?? 1);
      if (k & 512) throttle = max(throttle, pointers.get(id)?.level ?? 1);
    }
    // Der Gastgeber erwartet das Bremsbit nur bei positiver Bremskraft.
    if (keys & 4 && !braking) edge &= ~4;
    keys = (keys & 59) | (braking ? 4 : 0);
    localAxis = direction(keys) || (stickTouch === null ? 0 : stickAxis);
    const pressed = keys & ~old;
    if (pressed & 8) tapKey = 0;
    if (pressed & 3) edge &= ~3;
    edge |= pressed & 63;
    if (live && link?.open && (link.dataChannel?.bufferedAmount || 0) < 2000) {
      // Bei einer längeren Rückfrage übernimmt wie bei einer Unterbrechung der Bot.
      if (leaveDialog.open) return;
      // Stufenlose Lenkung begrenzen, aber Tastendruck und Loslassen sofort senden.
      if (
        !edge &&
        keys === old &&
        !!oldGas === !!throttle &&
        !!oldBrake === !!braking &&
        Math.sign(previousAxis) === Math.sign(localAxis) &&
        now() - sent < 1 / 60
      ) {
        pendingAxis = true;
        return;
      }
      pendingAxis = false;
      link.send({
        id: S.id,
        k: keys,
        tap: edge,
        automatic: !manual(),
        gas: Math.round(throttle * 1000),
        brake: Math.round(braking * 1000),
        steer: Math.sign(localAxis) * Math.round(abs(localAxis) * 1000),
        profile,
      });
      sent = now();
      edge = 0;
    }
  }
  function screen(on) {
    if (!on && leaveDialog.open) leaveDialog.close();
    if (on) {
      $('garage').open = false;
      awardFX = null;
      if (me) {
        beginRide();
        if (roomSave?.room === room && !roomSave.host && roomSave.race === S.id)
          ride.id = roomSave.id;
      }
    }
    closeDeck(false);
    preview = false;
    live = on;
    if (on) {
      if (peer) {
        checkpointOnline();
        forgetLobby();
      }
      if (orbitFailed) setupDriver();
      motion.id = -1;
      motion.pass = motion.celebration = 0;
    }
    pauseLabel();
    reset();
    elapsed = fast = 0;
    perfFrames = [];
    lastStats = null;
    $('meter').hidden = !on || (!bench && !showPerf);
    put('meter', '');
    history3 = [];
    viewTime = driverTime = null;
    jitter = 0;
    spacing = 1 / 15;
    clock = 0;
    physicsStamp = now();
    sent = -1;
    auto = false;
    $('menu').hidden = on;
    if (!on) phoneStatus();
    $('race').hidden = !on;
    paintTime = -1;
    $('pause').hidden = !!me;
    soundFrame(true);
    radioControls();
    placeManeuver();
  }
  $('perf').onchange = () => {
    showPerf = $('perf').checked;
  };
  function select() {
    mode = $('mode').selectedIndex;
    fresh();
    say(
      (gp
        ? '9 km · 3 Runden · 6 Abkürzungen'
        : sky
          ? '2 Schanzen · 2 Loopings pro Runde'
          : long
            ? '12 Abschnitte'
            : mode === 1
              ? '3 Rennen'
              : 'Einzelrennen') + (sky ? '' : ' · Bis zu 8 Spieler online'),
    );
    $('msg').classList.add('summaryLine');
    $('skyInfo').hidden = !sky;
    put(
      'skyInfo',
      gp
        ? street
          ? 'Zum Überholen im Windschatten anfahren und ausscheren. Für den Turbo oben im Looping „Drift“ antippen.'
          : 'Lenke in der Kurve ein und halte Drift. Lass bei farbigen Funken für den Turbo los. Die grüne Spur repariert Schäden.'
        : 'Flieg durch die Goldringe. Für den Turbo oben im Looping kurz „Drift“ antippen.',
    );
  }
  function exit(t) {
    checkpoint();
    stopReconnect?.();
    stopReconnect = null;
    if (!t && roomReady) forgetLobby();
    roomReady = false;
    crashTrial = null;
    ride = null;
    activeParts = zeroParts;
    beginRecord(false);
    gen++;
    clearTimeout(waiting);
    const p = peer;
    peer = link = target = null;
    peers = [];
    slots = [];
    season.clear();
    cupNext = null;
    roomBoard = [];
    me = 0;
    const retry = !!(t && room);
    if (!retry && room && !$('invited').hidden) dismissInvite();
    room = '';
    if (p) p.destroy();
    usePaint();
    $('invite').hidden = true;
    $('whatsapp').removeAttribute('href');
    $('manualCopy').value = '';
    screen(false);
    $('home').hidden = false;
    $('room').hidden = true;
    phonePage(retry ? 'online' : 'race');
    if (t) say(t);
  }
  // Der Name ist ein Anzeigename. Nur der Gastgeber kennt die Schlüssel
  // für einen erneuten Beitritt. Sie gehören weder in Ergebnisse noch Links.
  const driverName = $('driverName'),
    onlineBots = $('onlineBots');
  const boardKey = 'coast4-times-v1',
    pilotKey = 'coast4-nickname';
  function nickname(value) {
    if (typeof value !== 'string') return '';
    return Array.from(
      value
        .slice(0, 60)
        .normalize('NFC')
        .replace(/[^\p{L}\p{N}\p{M} _.-]/gu, '')
        .replace(/\s+/gu, ' ')
        .trim(),
    )
      .slice(0, 14)
      .join('')
      .trim();
  }
  function validPilot(value) {
    return (
      typeof value === 'string' &&
      value.length <= 28 &&
      /[\p{L}\p{N}]/u.test(value) &&
      nickname(value) === value
    );
  }
  function pilot(index = 0, value = racerName) {
    const label = nickname(value);
    return validPilot(label) ? label : 'Fahrer ' + (index + 1);
  }
  function nameGrid(count) {
    const taken = new Set();
    return Array.from({ length: count }, (_, i) => {
      if (i && !peers[i]?.open) return null;
      const name = i ? pilot(i, slots[i].name) : pilot();
      let id = name,
        n = 1;
      while (taken.has(id.toLowerCase())) id = Array.from(name).slice(0, 11).join('').trim() + ' ' + ++n;
      taken.add(id.toLowerCase());
      return id;
    });
  }
  function validGrid(v, n) {
    return (
      Array.isArray(v) && v.length === n && v.every((name, i) => (name === null && i > 0) || validPilot(name))
    );
  }
  // Name und Helm gehören zur bestehenden Karriere dieses Browsers.
  const helmetKey = 'coast4-helmet',
    helmets = [
      ['Lagune', '#45f5e1'],
      ['Sonne', '#ffc635'],
      ['Koralle', '#ff596a'],
      ['Orchidee', '#bc93ff'],
      ['Limette', '#a1ed50'],
    ];
  const validHelmet = (id) => Number.isInteger(id) && id >= 0 && id < helmets.length;
  let racerName = '',
    helmet = 0,
    pickedHelmet = 0,
    returnOnline = false;

  function chooseHelmet(id) {
    pickedHelmet = id;
    $('pilotEditor').style.setProperty('--helmet', helmets[id][1]);
    for (const [i, btn] of Array.from($('helmetChoices').children).entries())
      btn.setAttribute('aria-pressed', String(i === id));
  }
  function profileHint() {
    driverName.removeAttribute('aria-invalid');
    const online = $('menu').dataset.page === 'online';
    const creating = online && !racerName && driverName.value.trim();
    put(
      'profileHint',
      !storageOK
        ? 'Speichern gesperrt. Dein Profil gilt nur für diese Sitzung.'
        : online
          ? creating
            ? 'Dein Profil wird in diesem Browser gespeichert.'
            : 'Ohne Namen fährst du als Gast.'
          : 'Dieser Browser speichert dein Profil und deinen Fortschritt.',
    );
    put('saveProfile', racerName ? 'Änderungen speichern' : 'Profil erstellen');
    put(
      'join',
      $('invited').hidden
        ? 'Beitreten'
        : racerName
          ? 'Als ' + racerName + ' beitreten'
          : creating
            ? 'Profil erstellen & beitreten'
            : 'Als Gast beitreten',
    );
  }
  function showDriver(page) {
    const online = page === 'online';
    if (!online && page !== 'pilot') return;
    const inline = online && !racerName;
    const editor = $('pilotEditor');
    // Auch beim Einfügen eines Links und beim Raumwechsel den Entwurf behalten.
    const keepDraft = !racerName && editor.parentElement === $('onlineIdentity');
    if (inline) $('onlineIdentity').append(editor);
    else $('pilotForm').prepend(editor);
    $('editOnline').hidden = !racerName;
    put('editOnline', racerName + '  ·  Profil bearbeiten');
    if (!keepDraft) {
      driverName.value = racerName;
      chooseHelmet(helmet);
    }
    profileHint();
    if (online) return;
    const stats = $('pilotStats');
    stats.replaceChildren();
    for (const [label, value] of [
      ['Level', rankAt(career.xp)],
      ['Rennen', career.races],
      ['Siege', career.wins],
      ['Pokale', career.cups],
    ]) {
      const cell = document.createElement('span'),
        score = document.createElement('b');
      score.textContent = value;
      cell.append(score, label);
      stats.append(cell);
    }
  }
  function storeDriver(name, color) {
    racerName = name;
    helmet = color;
    writeLocal(pilotKey, name);
    writeLocal(helmetKey, color);
    $('quickPilot').style.setProperty('--helmet', helmets[color][1]);
    phoneStatus();
  }
  function saveDriver(online) {
    if (online && racerName) return true;
    if (online && !driverName.value.trim()) {
      helmet = pickedHelmet;
      $('quickPilot').style.setProperty('--helmet', helmets[helmet][1]);
      return true;
    }
    const raw = driverName.value.trim().normalize('NFC').replace(/ +/g, ' ');
    if (!validPilot(raw)) {
      driverName.setAttribute('aria-invalid', 'true');
      put(
        'profileHint',
        'Wähle einen Spitznamen mit Buchstaben oder Zahlen. Auch Leerzeichen, Punkt, _ und - sind erlaubt.',
      );
      driverName.focus();
      return false;
    }
    driverName.blur();
    storeDriver(raw, pickedHelmet);
    return true;
  }
  function configureDrivers() {
    const stored = nickname(readLocal(pilotKey)),
      color = readLocal(helmetKey);
    racerName = validPilot(stored) ? stored : '';
    helmet = validHelmet(color) ? color : 0;
    $('quickPilot').style.setProperty('--helmet', helmets[helmet][1]);
    for (const [i, [name, shade]] of helmets.entries()) {
      const button = document.createElement('button');
      button.type = 'button';
      button.setAttribute('aria-label', 'Helmfarbe ' + name);
      button.style.setProperty('--shade', shade);
      button.onclick = () => {
        chooseHelmet(i);
        profileHint();
      };
      $('helmetChoices').append(button);
    }
    driverName.addEventListener('input', profileHint);
    driverName.onkeydown = (event) => {
      if (event.key === 'Enter' && !event.isComposing && !driverName.form) {
        event.preventDefault();
        driverName.blur();
      }
    };
    $('editOnline').onclick = () => phonePage('pilot');
    $('pilotForm').onsubmit = (event) => {
      event.preventDefault();
      if (!saveDriver(false)) return;
      if (returnOnline) phonePage('online');
      else {
        showDriver('pilot');
        put('pageTitle', 'Fahrerprofil');
        if (storageOK) put('profileHint', 'Profil gespeichert. Du fährst als ' + racerName + '.');
      }
    };
    onlineBots.replaceChildren(...Array.from(bots.options, (o) => o.cloneNode(true)));
    remember(onlineBots, 7);
    onlineBots.onchange = () => {
      if (peer && !me && !live) lobby();
    };
    for (const [i, x] of names.entries()) $('recordTrack').add(new Option(x, String(i)));
    $('rankToggle').onclick = () => {
      const panel = $('recordsPanel');
      panel.hidden = !panel.hidden;
      $('rankToggle').setAttribute('aria-expanded', String(!panel.hidden));
      if (!panel.hidden) {
        const m = $('mode').selectedIndex;
        $('recordTrack').value = String(m === 0 ? 3 : m === 1 ? 0 : m >= 5 ? m - 1 : m - 2);
        $('recordStyle').value = $('handling').value;
        $('recordType').value = lastRaceType;
        renderRecords();
        panel.scrollIntoView({ block: 'nearest' });
      }
    };
    for (const key of ['recordTrack', 'recordType', 'recordStyle']) $(key).onchange = renderRecords;
  }
  // Nur gefahrene Bestzeiten, pro Name und Klasse der schnellste Lauf.
  function validTimes(value) {
    return (
      Array.isArray(value) &&
      value.length <= 480 &&
      value.every(
        (r) =>
          r &&
          validPilot(r.name) &&
          integer(r.a, 5) &&
          (r.chaos === undefined || typeof r.chaos === 'boolean') &&
          typeof r.sport === 'boolean' &&
          typeof r.online === 'boolean' &&
          integer(r.time, 1801000) &&
          r.time > 0 &&
          integer(r.place, 8) &&
          r.place > 0 &&
          integer(r.size, 8) &&
          r.size >= r.place,
      )
    );
  }
  function raceTimes() {
    const data = readLocal(boardKey);
    return validTimes(data) ? data : [];
  }
  const category = (r) => r.a * 8 + (r.chaos ? 4 : 0) + Number(r.online) * 2 + Number(r.sport);
  const recordClass = (r) => (r.online ? 'online' : 'solo') + (r.chaos ? '-chaos' : '');
  let lastRaceType = 'solo';
  function saveTimes() {
    if (!S.done || !S.drivers || bench) return;
    const online = !!peer;
    lastRaceType = recordClass({ online, chaos: S.chaos });
    const key = category({ ...S, online });
    const stored = raceTimes(),
      same = stored.filter((r) => category(r) === key);
    for (const [place, c] of order().entries()) {
      const name = S.drivers[c.i];
      if (!name || !c.w || !Number.isFinite(c.w) || c.w < 0.001 || c.w > 1801) continue;
      const row = {
        name,
        online,
        chaos: !!S.chaos,
        sport: S.sport,
        a: S.a,
        time: Math.round(c.w * 1000),
        place: place + 1,
        size: S.c.length,
      };
      const i = same.findIndex((r) => r.name.toLowerCase() === name.toLowerCase());
      if (i < 0) same.push(row);
      else if (row.time < same[i].time) same[i] = row;
    }
    same.sort((a, b) => a.time - b.time);
    writeLocal(boardKey, stored.filter((r) => category(r) !== key).concat(same.slice(0, 10)));
    if (!$('recordsPanel').hidden) {
      $('recordTrack').value = String(S.a);
      $('recordStyle').value = S.sport ? 'sport' : 'kart';
      $('recordType').value = lastRaceType;
      renderRecords();
    }
  }
  function standingRow(parent, pos, name, stat, time) {
    const row = document.createElement('div');
    row.className = 'resultLine';
    for (const [tag, txt] of [
      ['b', String(pos)],
      ['strong', name],
      ['span', stat],
      ['b', time],
    ]) {
      const cell = document.createElement(tag);
      cell.textContent = txt;
      row.append(cell);
    }
    parent.append(row);
  }
  function renderRecords() {
    const list = $('recordList');
    list.replaceChildren();
    const rows = raceTimes().filter(
      (r) =>
        r.a === +$('recordTrack').value &&
        r.sport === ($('recordStyle').value === 'sport') &&
        recordClass(r) === $('recordType').value,
    );
    rows
      .sort((a, b) => a.time - b.time)
      .slice(0, 10)
      .forEach((r, i) => standingRow(list, i + 1, r.name, r.place + '/' + r.size, formatTime(r.time / 1000)));
    if (!rows.length) list.textContent = 'Noch keine Zielzeit in dieser Klasse.';
    put(
      'careerLine',
      'Level ' +
        rankAt(career.xp) +
        ' · ' +
        career.races +
        ' Rennen · ' +
        career.wins +
        ' Siege · ' +
        career.cups +
        ' Pokale',
    );
  }

  let season = new Map(),
    cupNext = null,
    roomBoard = [];
  const participant = (i) => (i ? slots[i]?.key : 'host');
  function raceGrid() {
    // Am Start wird das Feld ohne Lücken neu sortiert. Während der Fahrt
    // behält jeder Fahrer seinen Platz auch bei einer kurzen Unterbrechung.
    const active = [0];
    for (let i = 1; i < 8; i++) if (peers[i]?.open) active.push(i);
    peers = active.map((i) => peers[i] || null);
    slots = active.map((i) => slots[i] || null);
    const size = min(8, active.length + Number(onlineBots.value));
    const pts = cupNext
      ? Array.from(
          { length: size },
          (_, i) => cupNext.points.get(participant(i) || 'bot' + (i - active.length)) || 0,
        )
      : undefined;
    fresh(cupNext?.a, pts, size);
    S.drivers = nameGrid(size);
    S.paints = eight((i) => (i ? slots[i]?.paint || 0 : career.paint));
    S.cap = Number(onlineBots.value);
    S.chaos = chaosEnabled && size > 1 ? chaosRace() : null;
    usePaint();
  }
  function scoreRoom() {
    const cup = new Map();
    let bots = 0;
    for (const [place, c] of order().entries()) {
      const i = c.i,
        name = S.drivers[i],
        id = participant(i);
      if (!name) {
        cup.set('bot' + bots++, S.p[i]);
        continue;
      }
      cup.set(id, S.p[i]);
      if (i && !peers[i]?.open) {
        S.drivers[i] = null;
        continue;
      }
      const row = season.get(id) || { name, score: 0, wins: 0, rounds: 0 };
      row.name = name;
      row.rounds++;
      if (c.w) {
        row.score += points[place];
        row.wins += Number(place === 0 && S.c.length > 1);
      }
      season.set(id, row);
    }
    cupNext = S.m === 1 && S.a < 2 ? { a: S.a + 1, points: cup } : null;
    roomBoard = Array.from(season.values())
      .sort((a, b) => b.score - a.score || b.wins - a.wins || a.rounds - b.rounds)
      .slice(0, 8);
  }
  function showGrid(online) {
    const panel = $('roomSettings');
    panel.hidden = !peer;
    if (!peer) return;
    const n = online.filter(Boolean).length;
    $('onlinePick').hidden = !!me;
    const botCount = min(8 - n, S.cap);
    put(
      'lineup',
      (S.done ? 'Nächster Start · ' : '') +
        n +
        ' online + ' +
        botCount +
        (botCount === 1 ? ' Bot' : ' Bots') +
        ' · ' +
        (S.sport ? 'Sport' : 'Kart'),
    );
    const box = $('seriesBoard');
    box.hidden = !roomBoard.length;
    box.replaceChildren();
    if (!box.hidden) {
      const h = document.createElement('h3');
      h.textContent = 'Raumrangliste';
      box.append(h);
      for (const [i, r] of roomBoard.entries())
        standingRow(box, i + 1, r.name, r.wins + (r.wins === 1 ? ' Sieg' : ' Siege'), r.score + ' P');
    }
  }

  function broadcast(list, teamHelmets) {
    if (!peer) return;
    const s = list ? S : encode();
    peers.forEach((c, i) => {
      if (c?.open && (list || S.pause || S.t <= 0 || (c.dataChannel?.bufferedAmount || 0) < 8000))
        c.send({ s, i, list, teamHelmets, board: list ? roomBoard : undefined });
    });
    sent = now();
  }
  function formatTime(value) {
    const ms = Math.round(value * 1000);
    return (
      floor(ms / 60000) +
      ':' +
      String(floor(ms / 1000) % 60).padStart(2, '0') +
      '.' +
      String(ms % 1000).padStart(3, '0')
    );
  }
  function lobby(list, teamHelmets) {
    if (peer && !me && !list) {
      if (live && S.done) scoreRoom();
      else if (!live) raceGrid();
    }
    if (peer && S.done) finishOnline();
    if (live && S.done) {
      saveTimes();
      finishRide();
    }
    $('reward').hidden = !S.done || !lastPrize;
    put('reward', lastPrize);
    $('toGarage').hidden = !!peer || !S.done;
    if (live && S.done && S.c[me].w) motion.celebration = 3.5;
    screen(false);
    $('home').hidden = true;
    $('room').hidden = false;
    $('phonePanel').scrollTop = 0;
    rememberLobby();
    showInvitation();
    $('go').hidden = !!me;
    const cup = S.m === 1,
      final = cup && S.a === 2 && S.done;
    put('go', S.done ? (cup && !final ? 'Weiter · ' + names[S.a + 1] : 'Revanche') : 'Rennen starten');
    const online = list || S.c.map((c) => !c.i || !!peers[c.i]?.open);
    const solo = !peer,
      trial = solo && S.c.length === 1;
    showGrid(online);
    // Helme nur im Raum übertragen, ohne zusätzliche Daten in den Rennbildern.
    if (!list) teamHelmets = online.map((_, i) => (i ? slots[i]?.helmet || 0 : helmet));
    const winner = S.c[me];
    const rank = order();
    if (final) rank.sort((a, b) => S.p[b.i] - S.p[a.i]);
    $('table').replaceChildren();
    const podium = $('podium');
    podium.hidden = !S.done;
    if (S.done) {
      const pos = 1 + rank.findIndex((q) => q.i === me);
      const title = trial
        ? 'ZEITFAHREN'
        : final
          ? 'POKAL · PLATZ ' + pos
          : pos === 1 && winner.w
            ? 'SIEG!'
            : 'PLATZ ' + pos + ' / ' + rank.length;
      const result = document.createElement('strong');
      result.textContent = winner.w ? formatTime(winner.w) : 'Zeitlimit erreicht';
      if (winner.knockouts) result.textContent += ' · ' + winner.knockouts + '× rausgerammt';
      if (S.c[me].quacks) result.textContent += ' · ' + S.c[me].quacks + '× Quak-Turbo';
      if (S.chaos?.round) result.textContent += ' · ' + S.chaos.round + '× Entenalarm';
      podium.replaceChildren(title, result);
    }
    for (const [j, c] of rank.entries()) {
      const row = document.createElement('p'),
        i = c.i;
      row.style.color = colors[i];
      row.textContent = trial
        ? (S.drivers?.[0] || pilot()) + ' · ' + names[S.a] + (cup ? ' · Rennen ' + (S.a + 1) + '/3' : '')
        : (S.done ? j + 1 + '.  ' : '') +
          (S.drivers?.[i] || botNames[i]) +
          ' · ' +
          (i === me ? 'Du' : online[i] ? 'Online' : 'Bot') +
          (S.done ? ' · ' + (c.w ? c.w.toFixed(3) + ' s' : 'DNF') + (cup ? ' · ' + S.p[i] + ' P' : '') : '');
      if (online[i] && validHelmet(teamHelmets?.[i])) {
        const badge = $('quickPilot').querySelector('.helmet').cloneNode(true);
        badge.style.setProperty('--helmet', helmets[teamHelmets[i]][1]);
        row.prepend(badge);
      }
      $('table').append(row);
    }
    say(
      (final ? 'Pokalstand' : names[S.a]) +
        (S.sport ? ' · Sport' : '') +
        (S.chaos ? ' · Chaos' : '') +
        ' · ' +
        (solo
          ? trial
            ? 'Alleinfahrt'
            : rank.length - 1 + (rank.length === 2 ? ' Bot' : ' Bots')
          : online.filter(Boolean).length + '/8 am Start') +
        (!S.done ? ' · Start mit ' + extras[S.starter] : '') +
        (me ? ' · Host startet' : ''),
    );
    if (!list) broadcast(online, teamHelmets);
    if (!storageOK && lastPrize) $('reward').textContent += '\nSpeicher gesperrt · In der Garage sichern.';
    if (S.done && !peer && report) $('msg').textContent += ' · ' + report;
    if (!S.chaos && S.done && S.c[me].w)
      try {
        const key = (peer ? 'coast4-online-' : 'coast4-solo-') + (S.sport ? 'sport-' : '') + S.a,
          v = min(S.c[me].w, Number(localStorage.getItem(key)) || Infinity);
        localStorage.setItem(key, v);
        $('msg').textContent += ' · Bestzeit ' + v.toFixed(3) + ' s';
      } catch {}
  }
  function benchScene(i) {
    bench.i = i;
    bench.age = 0;
    bench.samples = [];
    bench.left = -1;
    fresh(3);
    S.t = 8;
    const pos = [515, 12475, 18130][i];
    for (const c of S.c) {
      c.x = [3, -4, 4, -2, 1, -5, 3, 5][c.i];
      c.d = pos + [0, 7, 14, 20, 26, 40, -12, -20][c.i];
      c.v = 34;
    }
    S.c[0].b = 0.8;
    clock = 0;
    physicsStamp = last = now();
  }
  function finishBench(completed) {
    const scores = bench.stats;
    bench = null;
    $('race').className = '';
    put('out', '×');
    $('out').setAttribute('aria-label', 'Rennen verlassen');
    screen(false);
    select();
    if (!completed) return;
    const fps = min(...scores.map((s) => s.fps)),
      p95 = max(...scores.map((s) => s.p95));
    const level = fps < 38 || p95 > 42 ? 0 : fps < 52 || p95 > 26 ? 1 : 2;
    if (!$('gfx').selectedIndex && level < detail) {
      detail = level;
      resize();
    }
    const rows = scores.map(
      (s, i) => names[i] + ' · ' + Math.round(s.fps) + ' FPS · P95 ' + Math.round(s.p95) + ' ms',
    );
    const note = $('gfx').selectedIndex
      ? 'Manuelle Grafikstufe beibehalten.'
      : 'Automatik startet mit ' + ['reduzierter', 'mittlerer', 'normaler'][detail] + ' Auflösung.';
    $('results').hidden = false;
    put(
      'results',
      rows.join('\n') + '\n' + note + '\nP95 zeigt, wie lange 95 % der Bilder höchstens brauchten.',
    );
    $('settings').open = true;
    $('results').scrollIntoView({ block: 'nearest' });
  }
  $('benchmark').onclick = () => {
    if (peer || live) return;
    beginRecord(false);
    bench = { stats: [] };
    screen(true);
    $('race').className = 'testing';
    put('out', 'Stopp');
    $('out').setAttribute('aria-label', 'Grafiktest stoppen');
    $('results').hidden = true;
    benchScene(0);
  };
  function start() {
    if (peer) raceGrid();
    else {
      const size = S.done ? S.c.length : 1 + Number(bots.value);
      const chaos = S.done ? !!S.chaos : chaosEnabled;
      if (S.done && S.m === 1 && S.a < 2) {
        const sport = S.sport;
        fresh(S.a + 1, S.p.slice(), size);
        S.sport = sport;
      } else fresh(undefined, undefined, size);
      S.drivers = nameGrid(size);
      S.chaos = chaos && size > 1 ? chaosRace() : null;
    }
    if (!S.chaos && S.starter > 7) {
      S.starter = 1;
      for (const c of S.c) c.e = 1;
    }
    for (let m of slots)
      if (m) {
        m.edge = m.k = m.axis = m.gas = m.brake = 0;
        m.t = now();
      }
    beginRide();
    if (peer) {
      S.paints = eight((i) => (i ? slots[i]?.paint || 0 : career.paint));
      usePaint();
    }
    beginRecord(!S.chaos && !peer && $('ghost').checked);
    screen(true);
    broadcast();
  }
  function receive(v) {
    if (v?.full) return exit('Raum voll oder Rennen läuft schon.');
    const count = v?.s?.c?.length;
    if (
      !Array.isArray(v?.s?.c) ||
      count < 2 ||
      count > 8 ||
      !Number.isInteger(v.i) ||
      v.i < 1 ||
      v.i >= count
    )
      return;
    const q = decode(v.s);
    if (
      !q ||
      !validChaos(q.chaos, count) ||
      !validRoadEvents(q) ||
      typeof q.sport !== 'boolean' ||
      !Number.isFinite(q.t) ||
      !Number.isInteger(q.id) ||
      !Number.isInteger(q.a) ||
      q.a < 0 ||
      q.a > 5
    )
      return;
    if (!validGrid(q.drivers, count) || !integer(q.cap, 7) || (live && q.id === S.id && count !== S.c.length))
      return;
    if (
      v.list &&
      (!Array.isArray(v.board) ||
        v.board.length > 8 ||
        v.board.some(
          (r) => !r || !validPilot(r.name) || !integer(r.score) || !integer(r.wins) || !integer(r.rounds),
        ))
    )
      return;
    const validItem = (x) => Number.isInteger(x) && x >= 0 && x < extras.length;
    if (!validItem(q.starter) || !q.starter) return;
    if (q.paints && (!Array.isArray(q.paints) || q.paints.length !== 8 || !q.paints.every(validPaint)))
      return;
    if (!Array.isArray(q.p) || q.p.length !== count || !q.p.every(Number.isFinite)) return;
    if (
      v.list &&
      (!Array.isArray(v.list) || v.list.length !== count || v.list.some((x) => typeof x !== 'boolean'))
    )
      return;
    if (
      q.ranking &&
      (!Array.isArray(q.ranking) ||
        q.ranking.length !== count ||
        new Set(q.ranking).size !== count ||
        q.ranking.some((i) => !Number.isInteger(i) || i < 0 || i >= count))
    )
      return;
    if (
      q.c.some(
        (c, i) =>
          !c ||
          c.i !== i ||
          !fields.every((k) => Number.isFinite(c[k])) ||
          !validItem(c.e) ||
          !validItem(c.reserve) ||
          !validItem(c.used) ||
          !skyFields(c) ||
          abs(c.vx) > roadEdge ||
          abs(c.dir) !== 1 ||
          abs(c.axis) > 1 ||
          c.s < 0 ||
          c.s > 1 ||
          c.surge > 1.2 ||
          c.dash > dashTime ||
          c.cool > 2.5 ||
          !Number.isInteger(c.chain) ||
          c.chain < 0 ||
          c.chain > 2 ||
          !Number.isInteger(c.chainMove) ||
          c.chainMove < 0 ||
          c.chainMove >= chainMoves.length ||
          !Number.isSafeInteger(c.quacks) ||
          c.quacks < 0 ||
          c.quacks > 800 ||
          c.duck > 2.4 ||
          c.chainTime > 8 ||
          c.vd < -20 ||
          c.vd > 24000 ||
          timers.some((k) => c[k] < 0 || c[k] > 10) ||
          abs(c.x) > roadEdge ||
          c.d < -20 ||
          c.d > 24000,
      )
    )
      return;
    if (live && (q.id < S.id || (q.id === S.id && q.t < S.t))) return;
    const interval = now() - stamp;
    clearTimeout(waiting);
    me = v.i;
    roomReady = true;
    stamp = now();
    if (v.list) {
      roomBoard = v.board;
      S = q;
      usePaint();
      target = null;
      track();
      lobby(v.list, Array.isArray(v.teamHelmets) ? v.teamHelmets : null);
      return;
    }
    if (!live || q.id !== S.id) {
      S = JSON.parse(JSON.stringify(q));
      usePaint();
      track();
      screen(true);
    }
    if (q.t < S.t) return;
    const cars = S.c;
    const pauseChange = q.pause !== S.pause;
    if (pauseChange) reset();
    S = { ...q, c: cars };
    const prev = history3[history3.length - 1];
    if (!prev || q.pause || prev.pause || q.t <= 0 || q.t - prev.t > 0.5) {
      history3 = [];
      viewTime = driverTime = null;
      spacing = 1 / 15;
      jitter = 0;
      for (const c of cars) Object.assign(c, q.c[c.i]);
    } else if (q.t > prev.t) {
      const diff = q.t - prev.t;
      spacing += 0.12 * (clip(diff, 0.03, 0.12) - spacing);
      jitter += 0.15 * (min(0.15, abs(diff - interval)) - jitter);
    }
    if (pauseChange) pauseLabel();
    target = q;
    history3.push(q);
    if (history3.length > 9) history3.shift();
  }
  // Pakete treffen unregelmäßig ein. Die beiden Anzeigeuhren laufen gleichmäßig
  // vorwärts. Nur Gegner haben einen zusätzlichen Puffer zum Interpolieren.
  function advanceView(time, dt, wanted, limit) {
    if (time === null || target.t - time > 0.45) return target.t;
    const error = wanted - time - dt;
    const correction = clip(error * (1.25 + min(3, abs(error) * 30)), -0.22, 0.18);
    return min(target.t + limit, time + dt * (1 + correction));
  }
  function predict(dt) {
    if (S.pause || S.t <= 0) return;
    const age = clip(now() - stamp, 0, 0.15);
    const lag = clip(spacing * 1.35 + 1.85 * jitter, 0.085, 0.185);
    viewTime = advanceView(viewTime, dt, target.t + age - lag, 0.06);
    driverTime = advanceView(driverTime, dt, target.t + age, 0.15);
    const rivals = history3.findIndex((s) => s.t > viewTime);
    const driver = history3.findIndex((s) => s.t > driverTime);
    for (const c of S.c) {
      const latest = target.c[c.i];
      if (latest.w) {
        Object.assign(c, latest);
        continue;
      }
      const own = c.i === me;
      const at = own ? driverTime : viewTime;
      const r = own ? driver : rivals;
      const a = r < 0 ? target : history3[max(0, r - 1)];
      const b = r > 0 ? history3[r] : null;
      const p = a.c[c.i];
      const elapsed = max(0, at - a.t);
      const { d, v, u } = c;
      // Die Kante und die neue Spur sind getrennte Positionen. Keine
      // Zwischenbilder quer durch andere Fahrzeuge interpolieren.
      if (p.ringOut || c.ringOut) {
        Object.assign(c, p);
        if (p.ringOut) {
          c.ringOut = max(0.001, p.ringOut - elapsed);
          if (b?.c[c.i].ringOut) c.d += (b.c[c.i].d - p.d) * clip(elapsed / (b.t - a.t), 0, 1);
        }
        continue;
      }
      const lateral = own ? c.x + dashTravel(c, dt) : 0;
      const steer = own ? steeringAngle(c, keys, dt, localAxis, profile) : 0;
      Object.assign(c, p);
      if (b) {
        const q = b.c[c.i];
        const w = elapsed / (b.t - a.t);
        for (const name of ['x', 'd', 'u', 'v', 'axis', 'r', 's', 'yaw', 'spin', 'rack', 'scrape'])
          c[name] = p[name] + (q[name] - p[name]) * w;
      } else {
        c.d += (p.v * elapsed) / progressRatio(p);
        c.x += p.u * elapsed + dashTravel(p, elapsed);
      }
      for (const name of timers) c[name] = max(0, p[name] - elapsed);
      if (own) {
        const blend = 1 - exp(-dt * 24);
        const lead = S.sport && c.j ? 0 : steer * min(1, c.v / 14) * 0.26;
        c.d = d + (c.d - d) * blend;
        c.x = lateral + (c.x + lead - lateral) * (1 - exp(-dt * (c.dash ? 60 : 24)));
        c.v = v + (c.v - v) * blend;
        c.u = u + (c.u - u) * (1 - exp(-dt * 18));
        c.axis = steer;
      }
      c.d = clip(c.d, d, finish);
      c.x = clip(c.x, -roadEdge, roadEdge);
      if (c.path && c.x * c.path < divider(c.d)) c.x = divider(c.d) * c.path;
    }
    settle(S.c);
  }
  // Ein gescheiterter WebRTC-Kanal meldet nicht immer ein PeerJS-close.
  function watchConnection(c, drop) {
    const pc = c.peerConnection;
    if (!pc) return;
    const check = () => {
      if (pc.connectionState === 'failed' || pc.iceConnectionState === 'failed') {
        drop();
        c.close();
      }
    };
    pc.addEventListener('connectionstatechange', check);
    pc.addEventListener('iceconnectionstatechange', check);
    check();
  }
  function attach(c, id) {
    function add() {
      const key = c.metadata?.key;
      if (id !== gen || !validTicket(key)) return c.close();
      let i = slots.findIndex((m) => m?.key === key && (!m.until || now() < m.until));
      if (i < 1 && !live) i = eight((n) => n).find((n) => n && !peers[n]);
      if (!i || i < 1) {
        c.send({ full: true });
        setTimeout(() => c.close(), 500);
        return;
      }
      const old = peers[i];
      peers[i] = c;
      if (old) old.close();
      const paintId = validPaint(c.metadata.paint) ? c.metadata.paint : 0;
      const m = (slots[i] = {
        key,
        t: now(),
        k: 0,
        edge: 0,
        axis: 0,
        profile: 0,
        gas: 0,
        brake: 0,
        name: nickname(c.metadata.name),
        helmet: validHelmet(c.metadata.helmet) ? c.metadata.helmet : 0,
        paint: paintId,
      });
      if (!S.paints) S.paints = eight((i) => (i ? 0 : career.paint));
      S.paints[i] = paintId;
      usePaint();
      c.on('data', (v) => {
        const i = peers.indexOf(c);
        if (i < 1 || peers[i] !== c || v?.id !== S.id || !Number.isInteger(v.k) || v.k < 0 || v.k > 63)
          return;
        if (
          !!(v.k & 4) !== !!v.brake ||
          !Number.isInteger(v.gas) ||
          v.gas < 0 ||
          v.gas > 1000 ||
          !Number.isInteger(v.brake) ||
          v.brake < 0 ||
          v.brake > 1000 ||
          !Number.isInteger(v.steer) ||
          abs(v.steer) > 1000 ||
          !Number.isInteger(v.profile) ||
          v.profile < 0 ||
          v.profile > 2
        )
          return;
        m.t = now();
        if (live && !S.pause) advancePhysics(m.t);
        if (S.pause || !live) {
          m.edge = m.k = m.axis = m.gas = m.brake = 0;
          return;
        }
        m.axis = v.steer / 1000;
        m.profile = v.profile;
        m.automatic = v.automatic === true;
        m.gas = v.gas / 1000;
        m.brake = v.brake / 1000;
        if (v.k & 3 && (v.k ^ m.k) & 3) m.edge &= ~3;
        m.edge |= (v.k & ~m.k & 63) | (Number.isInteger(v.tap) ? v.tap & 248 : 0);
        m.k = v.k;
      });
      function drop() {
        const i = peers.indexOf(c);
        if (i < 1 || id !== gen || peers[i] !== c) return;
        peers[i] = null;
        m.until = now() + seatSeconds;
        if (live) showWaiting();
        else lobby();
      }
      c.on('close', drop);
      c.on('error', drop);
      watchConnection(c, drop);
      if (live) {
        showWaiting();
        broadcast();
      } else lobby();
    }
    if (c.open) add();
    else c.on('open', add);
  }
  function randomToken() {
    return Array.from(crypto.getRandomValues(new Uint32Array(4)), (n) => n.toString(16).padStart(8, '0')).join('');
  }
  async function raceNetwork() {
    const iceServers = [{ urls: 'stun:stun.l.google.com:19302' }];
    const config = { iceServers, sdpSemantics: 'unified-plan' };
    try {
      // Öffentlicher Dienst und Beispielschlüssel aus www.metered.ca/tools/openrelay/ (Static Auth).
      // Das zeitlich begrenzte TURN-Ticket enthält weder Raumcode noch Fahrerdaten.
      const enc = new TextEncoder();
      const key = await crypto.subtle.importKey(
        'raw',
        enc.encode('openrelayprojectsecret'),
        { name: 'HMAC', hash: 'SHA-1' },
        false,
        ['sign'],
      );
      const username = floor(Date.now() / 1000) + 21600 + ':' + randomToken().slice(0, 16);
      const mac = await crypto.subtle.sign('HMAC', key, enc.encode(username));
      const credential = btoa(String.fromCharCode(...new Uint8Array(mac)));
      const relay = 'staticauth.openrelay.metered.ca';
      const urls = [
        'turn:' + relay + ':80',
        'turn:' + relay + ':443',
        'turns:' + relay + ':443',
        'turn:' + relay + ':443?transport=tcp',
      ];
      const server = { urls, username, credential };
      try {
        new RTCPeerConnection({ iceServers: [server] }).close();
      } catch {
        // Einige WebKit-Versionen lehnen die TCP-Abfrage ab. UDP und TLS bleiben möglich.
        urls.pop();
        new RTCPeerConnection({ iceServers: [server] }).close();
      }
      iceServers.push(server);
    } catch {
      // Ohne WebCrypto oder TURN bleibt die Direktverbindung verfügbar.
    }
    return { secure: true, config };
  }
  async function connect(host, recovery = null) {
    if (peer || live || $('home').hidden) return;
    if (!recovery && !host && !validCode.test(codeField.value.trim().toUpperCase()))
      return say('Bitte sechs Zeichen eingeben.');
    const code = codeField.value.trim().toUpperCase();
    if (!host && !recovery && (ownLobby(code) || (roomSave?.host && roomSave.room === code))) {
      acceptInvite('#raum=' + code);
      return;
    }
    if (!recovery && !saveDriver(true)) return;
    driverName.blur();
    const rand = () => crypto.getRandomValues(new Uint32Array(1))[0];
    room = recovery
      ? recovery.room
      : host
        ? Array.from({ length: 6 }, () => 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'[rand() % 32]).join('')
        : code;
    $('code').blur();
    const id = ++gen,
      stop = (t) => {
        if (id === gen) exit(t);
      };
    if (host && recovery && !recovery.state) {
      $('mode').selectedIndex = recovery.mode;
      $('handling').value = recovery.sport ? 'sport' : 'kart';
      setupSteering();
      onlineBots.value = String(recovery.bots);
      if (chaosEnabled !== recovery.chaos) $('chaosSwitch').click();
      loadout(recovery.starter);
    }
    select();
    season.clear();
    cupNext = null;
    roomBoard = [];
    $('code').value = room;
    $('home').hidden = true;
    $('room').hidden = false;
    $('go').hidden = $('invite').hidden = $('podium').hidden = true;
    $('seriesBoard').hidden = $('roomSettings').hidden = true;
    $('reward').hidden = $('toGarage').hidden = true;
    $('table').replaceChildren();
    say(recovery ? 'Zurück in Raum ' + room + ' …' : 'Online-Spiel wird geladen …');
    const loadError = 'Online-Spiel konnte nicht geladen werden. Lade die Seite neu.';
    waiting = setTimeout(() => stop(loadError), 10000);
    let opt;
    try {
      if (!window.Peer)
        await new Promise((ok, no) => {
          const e = document.createElement('script');
          e.onload = ok;
          e.onerror = no;
          e.src = '/js/vendor/peerjs.min.js';
          document.head.append(e);
        });
      if (id !== gen) return;
      if (!window.RTCPeerConnection) return stop('Für Online-Rennen braucht dein Browser WebRTC.');
      opt = await raceNetwork();
    } catch {
      return stop(loadError);
    }
    if (id !== gen) return;
    const rid = 'aban-nitro-v4-' + room;
    const networkError = 'Raumvermittlung nicht erreichbar. Prüfe dein Netz und versuche es erneut.';
    const channelError =
      'Keine Verbindung zum Gastgeber. Lasst das Spiel offen und probiert WLAN statt Mobilfunk oder umgekehrt.';
    function start(second) {
      if (id !== gen) return;
      clearTimeout(waiting);
      say(second ? 'Zweiter Versuch für Raum ' + room + ' …' : 'Verbinde mit der Raumvermittlung …');
      let p;
      try {
        // Eine eigene Gast-ID erspart eine zusätzliche Anfrage und trennt die beiden Versuche.
        p = peer = new Peer(host ? rid : 'coast-guest-' + randomToken(), opt);
      } catch {
        return stop(loadError);
      }
      watchSignal(p, id);
      const current = () => id === gen && p === peer;
      function retry(reason, delay = 750) {
        if (!current()) return;
        if (host || second || roomReady) return stop(reason);
        // Erst die alten Rückrufe entwerten. destroy() kann sofort close auslösen.
        peer = link = null;
        stopReconnect?.();
        stopReconnect = null;
        clearTimeout(waiting);
        p.destroy();
        say('Verbindung stockt. Zweiter Versuch für Raum ' + room + ' …');
        waiting = setTimeout(() => start(true), delay);
      }
      function deadline(ms, reason) {
        clearTimeout(waiting);
        waiting = setTimeout(() => {
          if (!roomReady) retry(reason);
        }, ms);
      }
      deadline(8000, networkError);
      p.on('error', (e) => {
        if (!current()) return;
        // EXPIRE betrifft nur einen einzelnen Gast. Der Raum bleibt offen.
        if (host && (e.type === 'peer-unavailable' || e.type === 'webrtc')) return;
        if (roomReady && e.type === 'unavailable-id') return;
        if (['network', 'socket-error', 'socket-closed', 'server-error'].includes(e.type)) {
          // Ein kurzer Abbruch der Vermittlung darf laufende Datenkanäle nicht schließen.
          if (roomReady) return;
          return retry(networkError);
        }
        if (e.type === 'webrtc') return retry(channelError);
        const msg = {
          'peer-unavailable': recovery?.race
            ? 'Der Gastgeber muss den Raum zuerst fortsetzen. Versuche es danach erneut.'
            : 'Gastgeber nicht erreichbar. Bitte ihn, zu Coast Rush zurückzukehren, und versuche es erneut.',
          'unavailable-id': recovery
            ? 'Der Raum ist noch offen. Wechsle zum ursprünglichen Spiel-Tab oder versuche es gleich noch einmal.'
            : 'Dieser Raumcode ist belegt. Erstelle einen neuen Raum.',
        };
        // Beim Wechsel von WhatsApp zurück ins Spiel meldet sich der Gastgeber neu an.
        if (e.type === 'peer-unavailable') return retry(msg[e.type], 2500);
        stop(msg[e.type] || 'Online-Fehler · ' + e.type);
      });
      if (host) p.on('connection', (c) => attach(c, id));
      p.on('open', () => {
        if (!current()) return;
        if (host) {
          clearTimeout(waiting);
          if (roomReady) return;
          roomReady = true;
          if (recovery?.state) restoreHost(recovery);
          else lobby();
          return;
        }
        if (link) return;
        say((second ? 'Zweiter Versuch · ' : '') + 'Verbinde mit Raum ' + room + ' …');
        deadline(second ? 12000 : 8500, channelError);
        let key = tickets[rid] || randomToken();
        try {
          key = sessionStorage.getItem(rid) || key;
          sessionStorage.setItem(rid, key);
        } catch {}
        tickets[rid] = key;
        try {
          link = p.connect(rid, {
            metadata: { key, paint: career.paint, name: racerName, helmet },
            serialization: 'json',
            reliable: true,
          });
        } catch {
          return retry(channelError);
        }
        const c = link;
        if (!c) return retry(channelError);
        c.on('data', (v) => {
          if (current()) receive(v);
        });
        const lost = () => {
          if (!current()) return;
          if (!roomReady) return retry(channelError);
          stop(
            live
              ? 'Verbindung unterbrochen. Sobald der Gastgeber wieder da ist, tippe auf „Online fortsetzen“.'
              : 'Verbindung unterbrochen. Warte kurz, bis der Gastgeber wieder da ist.',
          );
        };
        for (const e of ['close', 'error']) c.on(e, lost);
        c.on('open', () => {
          if (!current() || roomReady) return;
          say('Verbunden. Warte auf die Fahrerliste …');
          deadline(5500, 'Keine aktuellen Renndaten. Ladet beide die Seite neu und erstellt einen neuen Raum.');
        });
        watchConnection(c, lost);
      });
    }
    start(false);
  }
  $('mode').onchange = select;
  $('solo').onclick = () => {
    select();
    start();
  };
  $('host').onclick = () => connect(true);
  // Beim Schließen der Handy-Tastatur springt sonst die Taste vor dem Klick weg.
  $('join').addEventListener('pointerdown', (e) => {
    if (document.activeElement === codeField) e.preventDefault();
  });
  $('entry').onsubmit = (e) => {
    e.preventDefault();
    connect(false);
  };
  $('go').onclick = start;
  $('leave').onclick = $('out').onclick = requestExit;
  // Der Code im Fragment bleibt beim Seitenaufruf im Browser. Erst der
  // ausdrückliche Beitritt baut die Verbindung mit dem Gastgeber auf.
  const codeField = $('code');
  const validCode = /^[A-Z2-9]{6}$/;
  const hosted =
    /^https?:$/.test(location.protocol) && !/^(localhost|127(?:\.\d+){3}|\[::1\])$/.test(location.hostname);
  // Der Warteraum existiert vor dem Rennspielstand. Ein neuer WhatsApp-Tab
  // erkennt nur den eigenen Raumcode und die Einstellungen, keine Gastschlüssel.
  const lobbyKey = 'coast4-lobby-v1';
  let tabLobby = null;
  function readLobby(shared = false) {
    try {
      const info = JSON.parse((shared ? localStorage : sessionStorage).getItem(lobbyKey));
      if (
        !info || typeof info.room !== 'string' || !validCode.test(info.room) ||
        typeof info.host !== 'boolean' || (shared && !info.host) ||
        !Number.isFinite(info.time) || info.time > Date.now() || Date.now() - info.time > 30 * 60 * 1000 ||
        !integer(info.mode, 6) || !integer(info.bots, 7) ||
        !integer(info.starter, 9) || !info.starter ||
        typeof info.sport !== 'boolean' || typeof info.chaos !== 'boolean'
      ) return null;
      return info;
    } catch {
      return null;
    }
  }
  function rememberLobby() {
    if (!roomReady || !peer || !room || live || S.done) return;
    tabLobby = {
      room, host: !me, time: Date.now(), mode: S.m, sport: S.sport,
      bots: S.cap, starter: S.starter, chaos: chaosEnabled,
    };
    const data = JSON.stringify(tabLobby);
    try {
      sessionStorage.setItem(lobbyKey, data);
    } catch {}
    if (!me) {
      try {
        localStorage.setItem(lobbyKey, data);
      } catch {}
    }
  }
  function forgetLobby() {
    if (tabLobby?.room !== room) return;
    const owner = tabLobby.host;
    tabLobby = null;
    try {
      sessionStorage.removeItem(lobbyKey);
      if (owner && readLobby(true)?.room === room) localStorage.removeItem(lobbyKey);
    } catch {}
  }
  function ownLobby(code) {
    if (tabLobby?.host && tabLobby.room === code) return tabLobby;
    const shared = readLobby(true);
    return shared?.room === code ? shared : null;
  }
  function offerLobby(page) {
    const invitation = !$('invited').hidden;
    const previous = tabLobby || (!roomSave && readLobby(true));
    const code = invitation ? codeField.value : previous?.room;
    const info = code && (code === previous?.room ? previous : ownLobby(code));
    const show = info && roomSave?.room !== code && (page === 'race' || page === 'online');
    $('lobbyReturn').hidden = !show;
    if (!show) return;
    $('restoreLobby').hidden = !info.host;
    $('returnGuest').hidden = info.host;
    put('lobbyRole', (info.host ? 'Dein Warteraum' : 'Zurück in Raum') + ' · ' + code);
    put(
      'lobbyAdvice',
      info.host
        ? 'Du bist Gastgeber. Wechsle zum offenen Spiel-Tab. Ist er weg, öffne hier denselben Raum.'
        : 'Sobald der Gastgeber zurück im Spiel ist, kannst du mit demselben Code wieder beitreten.',
    );
    $('restoreLobby').onclick = () => {
      const own = ownLobby(info.room);
      if (own) connect(true, own);
      else {
        offerLobby(page);
        offerRoom(page);
        say('Dieser Warteraum ist nicht mehr gespeichert.');
      }
    };
    $('returnGuest').onclick = () => connect(false, info);
  }
  function returnFromShare() {
    const code = location.hash.match(/^#raum=([A-Z2-9]{6})$/i)?.[1]?.toUpperCase();
    if (
      !tabLobby?.host || (location.hash && code !== tabLobby.room) ||
      roomSave?.room === tabLobby.room || $('menu').classList.contains('noTouch')
    ) return;
    // Nur im wiederhergestellten Gastgeber-Tab automatisch verbinden.
    const entry = performance.getEntriesByType('navigation')[0];
    if (entry?.type === 'reload' || entry?.type === 'back_forward' || document.wasDiscarded)
      connect(true, tabLobby);
  }

  // Die Vermittlung kann beim App-Wechsel aussetzen, obwohl die direkten
  // Verbindungen zu den Mitspielern noch bestehen. Dieselbe Peer-ID behalten.
  let stopReconnect;
  function watchSignal(p, id) {
    let retry, delay = 450;
    const current = () => id === gen && p === peer && !p.destroyed;
    function wake() {
      clearTimeout(retry);
      if (!current() || !p.disconnected || document.hidden || navigator.onLine === false) return;
      try {
        p.reconnect();
      } catch {
        schedule();
      }
    }
    function schedule() {
      if (!current()) return;
      clearTimeout(retry);
      if (roomReady && !live) put('shareStatus', 'Verbindung zum Raum wird erneuert. Der Code bleibt gleich.');
      retry = setTimeout(wake, delay);
      delay = min(8000, delay * 2);
    }
    p.on('disconnected', schedule);
    p.on('open', () => {
      clearTimeout(retry);
      delay = 450;
      if (current() && roomReady && !live) put('shareStatus', 'Wieder verbunden. Dein Link bleibt gültig.');
    });
    window.addEventListener('online', wake);
    window.addEventListener('pageshow', wake);
    document.addEventListener('visibilitychange', wake);
    stopReconnect = () => {
      clearTimeout(retry);
      window.removeEventListener('online', wake);
      window.removeEventListener('pageshow', wake);
      document.removeEventListener('visibilitychange', wake);
    };
  }

  function invitationURL() {
    // Eine lokale Datei oder Vorschau wäre auf dem Handy eines Freundes unerreichbar.
    return 'https://abannews.com/coast-rush#raum=' + room;
  }
  function showInvitation() {
    $('invite').hidden = !room;
    if (!room) return;
    put('roomCode', room);
    $('copy').setAttribute('aria-label', 'Raumcode ' + room + ' kopieren');
    const text = [
      '🏁 Coast Rush 4 · ' + (S.m === 1 ? 'Pokal' : names[S.a]),
      'Fährst du mit? Öffne den Link auf deinem Handy und tritt bei.',
      invitationURL(),
      'Raumcode ' + room,
    ].join('\n');
    $('whatsapp').href = 'https://wa.me/?text=' + encodeURIComponent(text);
    $('manualCopy').hidden = true;
    put('shareStatus', me
      ? 'Teile den Link nur mit Freunden. Kehre danach ins Spiel zurück.'
      : 'Nach WhatsApp über die App-Übersicht zurück ins Spiel. Der Link ist für deine Freunde.',
    );
  }
  async function copyInvite(asLink) {
    const value = asLink ? invitationURL() : room,
      id = gen;
    if (!room) return;
    const manual = $('manualCopy');
    manual.hidden = true;
    try {
      await navigator.clipboard.writeText(value);
      if (id === gen) put('shareStatus', asLink ? 'Einladungslink kopiert.' : 'Raumcode kopiert.');
    } catch {
      if (id !== gen) return;
      manual.value = value;
      manual.hidden = false;
      manual.focus();
      manual.select();
      put('shareStatus', 'Text ist markiert. Wähle „Kopieren“.');
    }
  }
  function dismissInvite() {
    if (/^#raum=/i.test(location.hash)) {
      try {
        history.replaceState(history.state, '', location.pathname + location.search);
      } catch {}
    }
    $('invited').hidden = true;
    $('hostOptions').hidden = codeField.hidden = false;
    $('entry').classList.remove('active');
    codeField.value = '';
    put('invitedCode', '');
  }
  $('otherRoom').onclick = () => {
    dismissInvite();
    say('');
    phonePage('online');
  };
  function acceptInvite(hash) {
    if (live || peer || $('home').hidden) return;
    const code = hash.match(/^#raum=([A-Z2-9]{6})$/i)?.[1];
    if (!code) {
      if (!$('invited').hidden) $('otherRoom').click();
      if (/^#raum=/i.test(hash)) {
        phonePage('online');
        say('Der Link ist unvollständig. Gib den sechsstelligen Raumcode ein.');
      }
      return;
    }
    codeField.blur();
    codeField.value = code.toUpperCase();
    put('invitedCode', codeField.value);
    $('invited').hidden = false;
    $('hostOptions').hidden = codeField.hidden = true;
    $('entry').classList.add('active');
    say('');
    phonePage('online');
  }
  codeField.addEventListener('paste', (event) => {
    const text = event.clipboardData?.getData('text')?.trim() || '';
    const code = text.match(/(?:#raum=|\bRaumcode\s+)([A-Z2-9]{6})(?=\s|$)/i)?.[1] || text;
    if (validCode.test(code.toUpperCase())) {
      event.preventDefault();
      acceptInvite('#raum=' + code);
    } else if (text.length > 6) {
      event.preventDefault();
      say('Kein gültiger Raumcode in der Zwischenablage.');
    }
  });
  window.addEventListener('hashchange', () => acceptInvite(location.hash));
  $('whatsapp').addEventListener('click', rememberLobby);
  $('copy').onclick = () => copyInvite(false);
  $('copyLink').onclick = () => copyInvite(true);
  // Die Dateiversion enthält eine leere HTML-Vorlage. Keine Sitzungsdaten,
  // Spielstände oder Wiederbeitrittsschlüssel aus dem laufenden Raum kopieren.
  const fileSource = $('fileSource');
  const includedRoom = document.querySelector('meta[name="coast-room"]')?.content;
  if (fileSource && !hosted) {
    $('saveInvite').hidden = false;
    $('saveInvite').onclick = () => {
      if (!validCode.test(room)) return;
      const parts = {
        room,
        source: fileSource.textContent,
        style: $('fileStyle').textContent,
        bay: $('bay').src,
        bridge: $('bridge').src,
        apexKart: $('apexKart').src,
        streetGT: $('streetGT').src,
        skyline: $('skyline').src,
        gtHero: $('gtHero').src,
        mesh: $('gtMesh').textContent,
        kartMesh: $('orbitKartMesh').textContent,
        solar: $('songData0').textContent,
        midnight: $('songData1').textContent,
        peer: $('filePeer').textContent,
        game: $('fileGame').textContent,
      };
      const html = JSON.parse(parts.source).replace(/@@(\w+)@@/g, (_, key) => parts[key]);
      const download = document.createElement('a');
      const url = URL.createObjectURL(new Blob([html], { type: 'text/html;charset=utf-8' }));
      download.href = url;
      download.download = 'Coast-Rush-4-Mobile-' + room + '.html';
      download.click();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
      put('shareStatus', 'Teile die HTML-Datei als Dokument. Der Code ist beim Öffnen eingetragen.');
    };
  }
  $('pause').onclick = () => {
    if (me || !live) return;
    if (crashTrial?.over) return exit();
    physicsStamp = now();
    S.pause = !S.pause;
    if (S.pause) checkpoint();
    pauseLabel();
    reset();
    broadcast();
  };
  window.onblur = () => {
    if (live && !peer && !bench && !S.pause && !crashTrial?.over) $('pause').click();
    reset();
    input();
  };
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      rememberLobby();
      checkpoint();
    }
    if (!document.hidden && link) stamp = now();
    if (document.hidden && live && me) {
      reset();
      input();
    }
    if (!live || me) return;
    if (document.hidden) {
      auto = !!(peer || bench) && !S.pause;
      S.pause = true;
    } else if (auto) S.pause = false;
    clock = 0;
    physicsStamp = last = now();
    pauseLabel();
    reset();
    broadcast();
  });
  function moveStick(e, bounds, start) {
    const width = bounds.width;
    const raw = clip((e.clientX - bounds.left - width / 2) / (width * 0.39), -1, 1);
    stickAxis = analogValue(raw, +deadControl.value * 0.01);
    stick.style.setProperty('--from', 50 + min(0, stickAxis) * 41 + '%');
    stick.style.setProperty('--angle', abs(stickAxis) * 41 + '%');
    const travel = (width - bounds.height) * 0.5;
    stick.firstElementChild.style.transform =
      'translate3d(' + (raw * travel).toFixed(2) + 'px,0,0) rotate(' + Math.round(86 * stickAxis) + 'deg)';
    if (start && abs(raw) > 0.67) directionalTap(Math.sign(raw));
  }
  const rideButtons = [...document.querySelectorAll('[data-k], #useItem')];
  function showPedal(el, value) {
    if (value === 1) {
      if (el.hasAttribute('data-level')) {
        el.removeAttribute('data-level');
        el.style.removeProperty('--power');
      }
      return;
    }
    const percent = String(Math.round(value * 100));
    if (el.dataset.level === percent) return;
    el.dataset.level = percent;
    el.style.setProperty('--power', value);
  }
  function lightButtons() {
    for (const el of rideButtons) {
      const key = el.id === 'useItem' ? 16 : +el.dataset.k;
      el.classList.toggle('on', key === 512 ? !!throttle : !!(keys & key));
      if (key === 4 || key === 512) {
        const value = key === 4 ? braking : throttle;
        // Auch ganz entlastet bleibt der Daumen auf dem Pedal.
        const active = value || Array.from(held.values()).some((mask) => mask & key);
        showPedal(el, active ? value : 1);
      }
    }
  }
  function movePedal(point, e) {
    const key = held.get(e.pointerId);
    const target = point.pedals.find(
      ({ box }) =>
        e.clientX > box.left + 2 &&
        e.clientX < box.right - 2 &&
        e.clientY > box.top + 2 &&
        e.clientY < box.bottom - 2,
    );
    if (S.sport && (key === 4 || key === 512)) {
      // Der freie Platz über der Bremse ist von beiden Pedalen erreichbar.
      // Senkrecht vom Gas zum Drift bleibt der bisherige Tastenwechsel.
      const gas = key === 512;
      const dx = point.startX - e.clientX,
        dy = point.startY - e.clientY;
      const distance = gas ? (dx + dy) * Math.SQRT1_2 : dy;
      const drag = gas ? dx > max(6, dy * 0.48) && dy > max(6, dx * 0.39) : dy > 7 && abs(dx) < dy * 0.72 + 3;
      const crossing = target && target.key !== key;
      if (point.dosing || drag) {
        const changing = crossing && (target.key === 8 ? dx < max(8, dy * 0.25) : dy < 8);
        if (!changing && distance > 7) {
          point.dosing = true;
          const width = gas ? point.bounds.width : point.bounds.height;
          const path = gas ? clip(width, 72, 104) : clip(width, 56, 72);
          const level = Math.round(clip((path - distance) / (path - 7), 0, 1) * 1000) / 1000;
          if (point.level === level) return false;
          point.level = level;
          return true;
        }
        point.dosing = false;
      }
    }
    if (target && target.key !== key) {
      const next = target.key === 8 ? (key & 512) | 8 : target.key;
      if (next === key) return false;
      held.set(e.pointerId, next);
      point.startX = e.clientX;
      point.startY = e.clientY;
      point.bounds = target.box;
    } else if (point.level === 1) return false;
    point.level = 1;
    return true;
  }
  function release(e) {
    if (!pointers.delete(e.pointerId)) return;
    held.delete(e.pointerId);
    if (e.pointerId === stickTouch) idleStick();
    if (e.type === 'pointercancel') tapKey = 0;
    input();
    lightButtons();
  }
  for (const button of [...rideButtons, stick]) {
    // Nach einem Unfall darf das Loslassen keinen Klick im neuen Menü erzeugen.
    button.addEventListener(
      'touchstart',
      (e) => {
        if (e.cancelable) e.preventDefault();
      },
      { passive: false },
    );
    const action = button.id === 'useItem' ? 16 : +button.dataset.k;
    button.onpointerdown = (e) => {
      if (
        e.pointerType === 'mouse' ||
        !live ||
        bench ||
        S.pause ||
        e.button !== 0 ||
        button.getAttribute('aria-disabled') === 'true'
      )
        return;
      if (button === stick && stickTouch !== null) return;
      const bounds = (action & 3 ? wheel : button).getBoundingClientRect();
      // Beim Wechsel zwischen Gas, Drift und Bremse kann der Daumen
      // auf dem Display bleiben. Maße einmal am Anfang der Geste lesen.
      const pedals =
        action & (512 | 8 | 4)
          ? rideButtons
              .filter((el) => !el.hidden && +el.dataset.k & (512 | 8 | 4))
              .map((el) => ({ key: +el.dataset.k, box: el.getBoundingClientRect() }))
          : null;
      button.setPointerCapture(e.pointerId);
      pointers.set(e.pointerId, {
        bounds,
        pedals,
        startX: e.clientX,
        startY: e.clientY,
        level: 1,
        dosing: false,
      });
      if (button === stick) {
        stickTouch = e.pointerId;
        stick.classList.add('active');
        moveStick(e, bounds, true);
      } else {
        held.set(e.pointerId, action);
        if (action & 3) directionalTap(direction(action));
      }
      input();
      lightButtons();
    };
    button.onpointermove = (e) => {
      const point = pointers.get(e.pointerId);
      if (!point) return;
      const { bounds, pedals } = point;
      if (button === stick) moveStick(e, bounds, false);
      else if (action & 3) {
        const next = e.clientX < bounds.left + bounds.width / 2 ? 1 : 2;
        if (next === held.get(e.pointerId)) return;
        tapKey = 0;
        held.set(e.pointerId, next);
      } else if (pedals) {
        if (!movePedal(point, e)) return;
      } else return;
      input();
      lightButtons();
    };
    button.onpointerup = button.onpointercancel = button.onlostpointercapture = release;
    button.onclick = (e) => {
      if (e.detail || button === stick || action < 16 || !live || bench || S.pause) return;
      held.set('activate', action);
      input();
      held.delete('activate');
      input();
    };
    button.oncontextmenu = () => false;
  }
  const gears = [13, 22, 31, 44, 57, 72, 84, 98];
  function shiftGear(gear, v) {
    while (gear < gears.length - 1 && v >= gears[gear]) gear++;
    while (gear && v < gears[gear - 1] - 2.6) gear--;
    return gear;
  }
  function racingMotor(ctx, output) {
    // Zwei Zündfolgen mit leicht versetzten Obertönen. Alle Stimmen bleiben phasenkontinuierlich.
    const mix = ctx.createWaveShaper();
    mix.curve = Float32Array.from({ length: 2049 }, (_, i) => 0.104 * Math.tanh((i / 1024 - 1) / 0.104));
    mix.connect(output);
    function volume(source, destination = mix, value = 0) {
      const node = ctx.createGain();
      node.gain.value = value;
      source.connect(node);
      node.connect(destination);
      return node.gain;
    }
    function bank(harmonics) {
      const osc = ctx.createOscillator();
      osc.setPeriodicWave(
        ctx.createPeriodicWave(new Float32Array(harmonics.length), new Float32Array(harmonics), {
          disableNormalization: true,
        }),
      );
      osc.frequency.value = 34;
      const level = volume(osc);
      osc.start();
      return { osc, level };
    }
    const body = bank([0, 0.32, 0.59, 0.24, -0.11, 0.12, 0.085, -0.06, 0.045, 0.03, 0.04]);
    const rasp = bank([0, 0, 0.069, 0.13, 0.42, 0.18, 0.29, 0.08, -0.07, 0.1, -0.06, 0.04, 0.09]);
    // Ein lokales Rauschband für Fahrtwind und kleine Schwankungen der Drehzahl.
    const noise = ctx.createBufferSource();
    noise.buffer = ctx.createBuffer(1, Math.round(ctx.sampleRate * 2.73), ctx.sampleRate);
    const data = noise.buffer.getChannelData(0);
    let seed = 137;
    for (let i = 0; i < data.length; i++) {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      data[i] = seed / 2147483648 - 1;
    }
    const wind = ctx.createBiquadFilter(),
      jitter = ctx.createBiquadFilter();
    wind.type = 'bandpass';
    wind.Q.value = 0.83;
    wind.frequency.value = 280;
    jitter.type = 'lowpass';
    jitter.frequency.value = 32;
    noise.connect(wind);
    noise.connect(jitter);
    const air = volume(wind);
    volume(jitter, body.osc.detune, 340);
    volume(jitter, rasp.osc.detune, 470);
    noise.loop = true;
    noise.start();
    // Der zusätzliche Fahrtwind braucht erst beim ersten Looping einen eigenen Signalweg.
    // Ein kurzer Versatz trennt die Luftströmung vom gleichzeitigen Reifenrauschen.
    let gust,
      gustOn = false;
    function loopWind() {
      const delay = ctx.createDelay(0.03),
        pass = ctx.createBiquadFilter();
      const stereo = ctx.createStereoPanner?.();
      delay.delayTime.value = 0.017;
      pass.type = 'bandpass';
      pass.frequency.value = 420;
      pass.Q.value = 0.68;
      noise.connect(delay);
      delay.connect(pass);
      const level = volume(pass, stereo || mix);
      if (stereo) stereo.connect(mix);
      return { level, cutoff: pass.frequency, pan: stereo?.pan };
    }
    // Zwei breite Rauschbänder für Fahrbahn und Schlupf, beide aus dem vorhandenen Windsignal.
    function tireBand(hz, q) {
      const band = ctx.createBiquadFilter();
      band.type = 'bandpass';
      band.Q.value = q;
      band.frequency.value = hz;
      noise.connect(band);
      return { band, level: volume(band) };
    }
    const roll = tireBand(165, 0.82),
      scrub = tireBand(930, 1.85),
      bump = volume(roll.band);
    let lateral = 0,
      airborne = false,
      shoulder = false,
      lastBump = -1,
      rollLevel = -1,
      scrubLevel = -1,
      scrubHz = -1;
    function tires(c, at, dt, reset, flying, v) {
      const u = c.u || 0,
        x = Math.abs(c.x || 0);
      const ground = !flying && !c.w && !c.phase;
      const moving = ground ? Math.min(1, v / 30) : 0;
      const dirt = S.sport ? shoulderShare(c) : Number(x > shoulderEdge && !c.h);
      const edge = dirt > 0.26;
      const fresh = !reset && dt < 0.22;
      const side = fresh ? Math.min(1, Math.abs(u - lateral) / (120 * dt)) : 0;
      const steer = Math.abs(c.axis || 0);
      const turn = S.sport
        ? max(
            0.64 * ease((abs(c.loadSide) - 6) / 5),
            ease((abs(Math.atan2(u, max(v, 6)) - c.yaw) - 0.049) / 0.19),
          )
        : Math.max(0, 0.55 * side + 0.36 * steer - 0.14);
      const slide = c.slide ? Math.min(1, steer * 0.63 + Math.abs(u) / 22 + (c.r || 0) * 0.35) : 0;
      const brake = c.k & 4 ? ease((v - 9) / 12) * (S.sport ? ease((-c.loadLong - 2) / 9) : 1) : 0;
      const slip =
        c.z || c.dash
          ? 0
          : Math.max(turn, slide, brake * 0.84, (c.scrape || 0) * 1.7, min(1, abs(c.spin || 0) * 0.45));
      const grip = moving * (edge ? 0.036 : 0.082) * slip;
      const rumble = moving * (0.019 + 0.069 * dirt);
      const hz = 760 + 8 * Math.min(v, 55) + 330 * slide + 190 * brake + 150 * side;
      if (Math.abs(grip - scrubLevel) > 0.0003 || (!grip && scrubLevel))
        scrub.level.setTargetAtTime((scrubLevel = grip), at, ground ? 0.045 : 0.011);
      if (grip && Math.abs(hz - scrubHz) > 8) scrub.band.frequency.setTargetAtTime((scrubHz = hz), at, 0.05);
      if (Math.abs(rumble - rollLevel) > 0.0003 || (!rumble && rollLevel))
        roll.level.setTargetAtTime((rollLevel = rumble), at, ground ? 0.03 : 0.011);

      // Bei perfekten Landungen hat das bestehende Motiv bereits einen tiefen Anschlag.
      const land = airborne && !(c.flash > 0.62);
      const curb = !airborne && !shoulder && edge;
      if (fresh && moving && !c.z && (land || curb) && at - lastBump > 0.26) {
        lastBump = at;
        const hit = (land ? 0.28 : 0.16) * moving;
        bump.setTargetAtTime(hit, at, 0.002);
        bump.setTargetAtTime(0, at + 0.012, 0.021);
        if (land) {
          bump.setTargetAtTime(hit * 0.34, at + 0.068, 0.006);
          bump.setTargetAtTime(0, at + 0.083, 0.026);
        }
      }
      lateral = u;
      airborne = !!flying;
      shoulder = edge || (shoulder && dirt > 0.06 && fresh);
    }
    // Schaltpunkte in m/s. Getrennte Schwellen verhindern Pendeln zwischen zwei Gängen.

    let gear = 0,
      previous = -1,
      speed = 0,
      shifted = -1,
      steady = -1;
    return (c, at) => {
      const dt = at - previous;
      if (dt < 0.022) return;
      const v = Math.min(95, Math.max(0, c.v)),
        reset = previous < 0 || dt > 0.5;
      const load = reset ? 0 : Math.max(-1, Math.min(1, (v - speed) / (dt * 15)));
      const before = gear;
      gear = shiftGear(gear, v);
      if (!reset && gear > before) shifted = at;
      const boost = !c.z && (c.hyper || c.comet || c.surge || c.duck || c.pulse || c.b) ? 1 : 0;
      const flying = c.j ? 1 : 0,
        braking = c.k & 4 || c.z ? 1 : 0;
      tires(c, at, dt, reset, flying, v);
      const flags = boost + 2 * flying + 4 * braking;
      speed = v;
      previous = at;
      // Auch bei konstanter Geschwindigkeit ändert sich der Fahrtwind über den Scheitel.
      const s = sky ? loopAt(c.d) : -100,
        inside = s > -70 && s < 275;
      if (!inside && !reset && load === 0 && flags === steady) return;
      steady = !inside && load === 0 && at - shifted > 0.45 ? flags : -1;
      let lift = 0;
      if (inside) {
        if (!gust) gust = loopWind();
        gustOn = true;
        const edge = Math.min(1, (s + 70) / 70, (275 - s) / 95);
        const pressure = edge * edge * (3 - 2 * edge) * Math.min(1, v / 68);
        const turn = Math.min(1, Math.max(0, s / 180)) * 2 * Math.PI;
        const height = 0.5 - 0.5 * Math.cos(turn);
        const surge = c.pulse && boost ? 1 : 0;
        // Oben wird der Motor leichter. Beim Loop-Turbo kehrt der tiefe Klang zurück.
        lift = pressure * height * (1 - 0.8 * surge);
        gust.level.setTargetAtTime(pressure * (0.023 + 0.028 * height + 0.013 * surge), at, 0.06);
        gust.cutoff.setTargetAtTime(420 + 1170 * height + 460 * surge, at, 0.09);
        gust.pan?.setTargetAtTime(-0.34 * Math.sin(turn), at, 0.075);
      } else if (gustOn) {
        gust.level.setTargetAtTime(0, at, 0.055);
        gustOn = false;
      }
      const clutch = 1 - (gear >= 6 ? 0.19 : 0.286) * Math.exp((shifted - at) / 0.065);
      const torque = clutch * (1 - lift * 0.16);
      const hz = Math.hypot(gear ? 11 : 34, ((gear ? 76 : 69) * v) / gears[gear]);
      const rev = hz + load * 1.9 + boost * 3 + flying * 4 - braking * 2;
      body.osc.frequency.setTargetAtTime(rev, at, 0.045);
      rasp.osc.frequency.setTargetAtTime(rev * 1.005 + 0.14, at, 0.055);
      body.level.setTargetAtTime(
        (0.045 + 0.006 * Math.min(v / 25, 1) + 0.003 * load - flying * 0.006) * torque,
        at,
        0.028,
      );
      rasp.level.setTargetAtTime(
        (0.014 + 0.005 * load + boost * 0.009 - braking * 0.005) * torque,
        at,
        0.043,
      );
      wind.frequency.setTargetAtTime(280 + 11 * v + flying * 265 + boost * 890 + 430 * lift, at, 0.092);
      air.setTargetAtTime((0.022 * v) / 70 + 0.019 * flying + 0.012 * boost + 0.008 * lift, at, 0.071);
    };
  }

  // Beide Stücke werden lokal dekodiert. Auf der Website lädt erst der gewählte Titel.
  const records = [
    {
      title: 'Island Sprint',
      kind: 'Funk Fusion',
      bpm: 144,
      bars: 56,
      file: '/assets/coast-sprint.mp3',
      id: 'songSolar',
    },
    {
      title: 'Sunset Rally',
      kind: 'Surf Rock',
      bpm: 160,
      bars: 64,
      file: '/assets/coast-rally.mp3',
      id: 'songNight',
    },
  ];
  const radioKey = 'coast4-radio';
  const radio = { song: 0, music: 75, motor: 73, muted: false };
  try {
    const pref = JSON.parse(localStorage.getItem(radioKey));
    if (pref) {
      for (const key of ['music', 'motor'])
        if (Number.isInteger(pref[key])) radio[key] = clip(pref[key], 0, 100);
      radio.song = pref.song === 1 ? 1 : 0;
      radio.muted = pref.muted === true;
    }
  } catch {}
  let sound = !radio.muted,
    audio,
    mixer,
    gain,
    motor,
    fxBus;
  let musicSource = null,
    musicLevelNode,
    musicBus,
    highPass,
    airShelf;
  let preview = false,
    buffer = null,
    loaded = -1,
    loading = -1,
    failed = -1,
    requestId = 0;
  let lastMix = -1,
    openedBy = null,
    sourceRace = null;

  function radioControls() {
    const record = records[radio.song];
    put('trackTitle', record.title);
    put('trackGenre', record.kind + ' · ' + record.bpm + ' BPM');
    const playing = !!musicSource && sound && radio.music > 0;
    const problem = failed === radio.song;
    const status = problem
      ? 'Musik nicht geladen. Titel erneut wählen.'
      : loading === radio.song
        ? 'Musik lädt …'
        : !sound
          ? 'Ton aus'
          : !radio.music
            ? 'Musik aus'
            : playing
              ? 'Läuft · ' + record.title
              : live && S.pause
                ? 'Pausiert'
                : 'Startet mit dem Rennen';
    put('radioStatus', status);
    $('previewSong').setAttribute('aria-pressed', String(playing && preview));
    $('previewSong').setAttribute('aria-label', playing && preview ? 'Hörprobe stoppen' : 'Hörprobe starten');
    $('radio').classList.toggle('playing', playing && preview);
    $('radio').classList.toggle('silent', !sound);
    $('sound').setAttribute('aria-pressed', String(sound));
    $('sound').setAttribute('aria-label', sound ? 'Ton ausschalten' : 'Ton einschalten');
    $('sound').title = sound ? 'Ton aus' : 'Ton an';
    put('muteDeck', sound ? 'Ton ausschalten' : 'Ton einschalten');
    records.forEach((r, i) => $(r.id).setAttribute('aria-pressed', String(radio.song === i)));
    for (const key of ['music', 'motor']) {
      $(key + 'Level').value = radio[key];
      put(key + 'Percent', radio[key] + ' %');
    }
  }
  function saveRadio() {
    radio.muted = !sound;
    try {
      localStorage.setItem(radioKey, JSON.stringify(radio));
    } catch {}
    radioControls();
  }
  function openAudio() {
    if (!sound) return;
    try {
      if (!audio) {
        audio = new AudioContext();
        mixer = audio.createGain();
        mixer.gain.value = 0.86;
        mixer.connect(audio.destination);
        gain = audio.createGain();
        gain.gain.value = 0;
        gain.connect(mixer);
        motor = racingMotor(audio, gain);
        fxBus = audio.createGain();
        fxBus.gain.value = radio.motor * 0.01;
        fxBus.connect(mixer);
        highPass = audio.createBiquadFilter();
        highPass.type = 'highpass';
        highPass.frequency.value = 23;
        highPass.Q.value = -3;
        airShelf = audio.createBiquadFilter();
        airShelf.type = 'highshelf';
        airShelf.frequency.value = 3500;
        airShelf.gain.value = 0;
        musicBus = audio.createGain();
        musicBus.gain.value = 0;
        highPass.connect(airShelf);
        airShelf.connect(musicBus);
        musicBus.connect(mixer);
      }
      if (audio.state !== 'running')
        audio.resume().catch(() => {
          put('radioStatus', 'Ton gesperrt. Bitte erneut einschalten.');
        });
    } catch {
      sound = false;
      radioControls();
      put('radioStatus', 'Der Browser unterstützt den Ton nicht.');
    }
  }

  function musicWanted() {
    return (
      !!audio &&
      sound &&
      !bench &&
      !document.hidden &&
      radio.music > 0 &&
      (live ? !S.pause && !S.done : preview)
    );
  }
  async function loadRecord(i) {
    const id = ++requestId;
    loading = i;
    radioControls();
    try {
      const embedded = $('songData' + i);
      let bytes;
      if (embedded) {
        const raw = atob(embedded.textContent.trim());
        const data = new Uint8Array(raw.length);
        for (let j = 0; j < data.length; j++) data[j] = raw.charCodeAt(j);
        bytes = data.buffer;
      } else {
        const response = await fetch(records[i].file);
        if (!response.ok) throw Error();
        bytes = await response.arrayBuffer();
      }
      if (requestId !== id) return;
      const decoded = await audio.decodeAudioData(bytes);
      if (requestId !== id) return;
      loaded = i;
      buffer = decoded;
    } catch {
      if (requestId === id) failed = i;
    } finally {
      if (requestId === id) {
        loading = -1;
        syncMusic();
        radioControls();
      }
    }
  }
  function stopRecord(dt = 0.045) {
    if (!musicSource) return;
    const old = musicSource,
      node = musicLevelNode,
      at = audio.currentTime;
    node.gain.setTargetAtTime(0, at, dt);
    old.stop(at + dt * 6);
    old.onended = () => {
      old.disconnect();
      node.disconnect();
    };
    musicSource = null;
    sourceRace = null;
  }
  function syncMusic() {
    if (!musicWanted()) {
      if (musicSource) {
        stopRecord(0.012);
        radioControls();
      }
      return;
    }
    const song = radio.song;
    if (loaded !== song) {
      if (loading !== song && failed !== song) loadRecord(song);
      return;
    }
    const rideId = live ? S.id : -1;
    if (musicSource && musicSource.buffer === buffer && sourceRace === rideId) return;
    stopRecord(0.078);
    const src = audio.createBufferSource(),
      volume = audio.createGain();
    const r = records[song];
    const duration = min(buffer.duration, (240 * r.bars) / r.bpm);
    src.buffer = buffer;
    src.loop = true;
    src.loopEnd = duration;
    src.connect(volume);
    volume.connect(highPass);
    const start = audio.currentTime + 0.02;
    volume.gain.value = 0;
    volume.gain.setTargetAtTime(1, start, 0.058);
    // Auf den ersten Schlag bei „LOS!“ einsteigen, auch bei späterer Dekodierung.
    src.start(start, live ? mod(S.t + 0.02, duration) : 0);
    sourceRace = rideId;
    musicSource = src;
    musicLevelNode = volume;
    radioControls();
  }
  function soundFrame(force = false) {
    if (!audio) return;
    const at = audio.currentTime,
      c = S.c[me];
    if (!force && at - lastMix < 0.022) return;
    lastMix = at;
    const running = live && !bench && !document.hidden && !S.pause && sound;
    syncMusic();
    mixer.gain.setTargetAtTime(
      sound && !document.hidden && !bench && !(live && S.pause) ? 0.86 : 0,
      at,
      0.008,
    );
    fxBus.gain.setTargetAtTime(radio.motor * 0.01, at, 0.023);
    gain.gain.setTargetAtTime(running && !c.w ? radio.motor * 0.01 : 0, at, 0.038);
    if (running) motor(c, at);
    // Im Flug und bergauf tritt der Bass zurück. Am Scheitel setzt er wieder ein.
    const climb =
      running && sky && !c.pulse ? ease((loopAt(c.d) - 16) / 74) * ease((120 - loopAt(c.d)) / 24) : 0;
    const soar = running && c.j ? sin(PI * jumpFraction(c)) : 0;
    const rush = running && (c.b || c.comet || c.surge || c.duck || c.pulse) && !c.z;
    const thin = max(climb * 0.94, soar * 0.81, running && S.t < 0 ? clip(-S.t / 2.3, 0, 1) : 0);
    highPass.frequency.setTargetAtTime(23 + 290 * thin * thin, at, c.pulse ? 0.025 : 0.056);
    airShelf.gain.setTargetAtTime((rush ? 1.65 : 0) + 1.25 * soar - (running && c.z ? 4 : 0), at, 0.071);
    const amount = radio.music * 0.0063 * (rush ? 1.06 : 1) * (running && c.w ? 0.57 : 1);
    musicBus.gain.setTargetAtTime(musicWanted() ? amount : 0, at, 0.04);
  }
  function closeDeck(focus = true) {
    $('deck').hidden = true;
    for (const id of ['mixRace', 'openDeck']) $(id).setAttribute('aria-expanded', 'false');
    if (focus && openedBy) openedBy.focus({ preventScroll: true });
    openedBy = null;
  }
  function toggleDeck(e) {
    if (!$('deck').hidden) {
      closeDeck();
      return;
    }
    openedBy = e.currentTarget;
    openedBy.setAttribute('aria-expanded', 'true');
    $('deck').hidden = false;
    $('deck').classList.toggle('overRace', live);
    radioControls();
    $('closeDeck').focus({ preventScroll: true });
  }
  function toggleSound() {
    sound = !sound;
    if (sound) {
      openAudio();
      failed = -1;
    } else preview = false;
    saveRadio();
    soundFrame(true);
  }
  $('openDeck').onclick = $('mixRace').onclick = toggleDeck;
  $('closeDeck').onclick = () => closeDeck();
  $('sound').onclick = $('muteDeck').onclick = toggleSound;
  $('previewSong').onclick = () => {
    preview = !preview || !sound || !radio.music;
    if (preview) {
      failed = -1;
      sound = true;
      if (!radio.music) radio.music = 70;
      openAudio();
    }
    saveRadio();
    soundFrame(true);
  };
  for (const [i, r] of records.entries())
    $(r.id).onclick = () => {
      if (loading !== -1 && loading !== i) {
        ++requestId;
        loading = -1;
      }
      radio.song = i;
      failed = -1;
      if (!live) preview = true;
      if (!radio.music) radio.music = 70;
      sound = true;
      openAudio();
      saveRadio();
      soundFrame(true);
    };
  for (const key of ['music', 'motor']) {
    $(key + 'Level').oninput = (e) => {
      radio[key] = Number(e.target.value);
      if (radio[key] > 0) {
        sound = true;
        if (!live && key === 'music') preview = true;
        openAudio();
      }
      saveRadio();
      soundFrame(true);
    };
  }
  document.addEventListener('pointerdown', (e) => {
    if (!$('deck').hidden && !e.target.closest('#deck,#openDeck,#mixRace')) closeDeck(false);
  });
  document.addEventListener('keydown', (e) => {
    if (!$('deck').hidden && e.code === 'Escape') {
      e.preventDefault();
      e.stopPropagation();
      closeDeck();
    }
  });
  for (const id of ['solo', 'go', 'resume', 'pause', 'host', 'crashStart'])
    $(id).addEventListener('click', openAudio, true);
  $('entry').addEventListener('submit', openAudio, true);
  document.addEventListener('visibilitychange', () => soundFrame(true));
  radioControls();

  // Pro Ton: Einsatz, Start- und Zielfrequenz, Länge, Pegel, optionale Wellenform.
  const extraChords = {
    hyper: [
      [0, 220, 880, 0.26, 0.06, 'triangle'],
      [0.08, 440, 1760, 0.22, 0.04],
      [0.17, 660, 1320, 0.29, 0.035],
      [0.27, 880, 1760, 0.27, 0.028],
    ],
    pickup: [
      [0, 659, 659, 0.09, 0.054],
      [0.052, 988, 1020, 0.17, 0.05],
    ],
    swap: [
      [0, 760, 510, 0.062, 0.042],
      [0.046, 510, 760, 0.07, 0.042],
    ],
    hit: [
      [0, 290, 65, 0.25, 0.072, 'triangle'],
      [0, 173, 74, 0.13, 0.024, 'sawtooth'],
    ],
    1: [
      [0, 105, 420, 0.25, 0.071, 'triangle'],
      [0.04, 210, 840, 0.21, 0.032],
    ],
    2: [
      [0, 660, 660, 0.39, 0.05],
      [0.028, 990, 990, 0.34, 0.036],
      [0.055, 1320, 1320, 0.25, 0.024],
    ],
    3: [
      [0, 680, 128, 0.31, 0.066],
      [0.09, 510, 96, 0.32, 0.048, 'triangle'],
    ],
    4: [
      [0, 108, 650, 0.35, 0.073, 'triangle'],
      [0.11, 375, 1480, 0.27, 0.04],
      [0.24, 1480, 1480, 0.19, 0.023],
    ],
    5: [
      [0, 410, 820, 0.086, 0.046],
      [0.09, 820, 410, 0.086, 0.048],
      [0.18, 410, 820, 0.12, 0.047],
    ],
    6: [
      [0, 494, 245, 0.47, 0.044],
      [0, 501, 249, 0.47, 0.044],
      [0.12, 247, 988, 0.27, 0.022],
    ],
    7: [
      [0, 220, 690, 0.15, 0.054],
      [0.1, 690, 185, 0.22, 0.044],
      [0.19, 170, 590, 0.18, 0.046, 'triangle'],
    ],
  };
  let extraBus = null;
  const heard = { kart: null };
  // Einmalig aus kurzen Schwingungen und Rauschstößen aufgebaut.
  // 0 Hindernis, 1 Leitplanke, 2 Karosserie, 3 Schleifen an der Planke.
  // 4 Anflug, 5 Comic-Knall, 6 Schild, 7 Ölschlitterer.
  const impactBuffers = [];
  const trickLength = [0.8, 0.48, 0.41, 0.91];
  // Jede Stimme braucht zur Laufzeit nur einen Mono-Puffer.
  function trickWave(kind, data, rate, random) {
    let phase = 0,
      overtone = 0,
      grain = 0;
    for (let i = 0; i < data.length; i++) {
      const t = i / rate,
        u = i / data.length;
      const hiss = random() * 2 - 1;
      grain += (hiss - grain) * (kind === 5 ? 0.12 : 0.38);
      let pitch, tone;
      if (kind === 4) {
        // Erst aufziehen, dann im Bogen in den Aufprall fallen.
        pitch = 460 + 544 * sin(PI * u) + 19 * sin(54 * t) - 196 * u ** 4;
        phase += (TAU * pitch) / rate;
        tone =
          (sin(phase) + 0.15 * sin(2 * phase) + 0.27 * grain) *
          (0.27 + 0.73 * u) *
          min(1, t * 11, (1 - u) * 14);
      } else if (kind === 5) {
        // Kurzer Riss, hörbarer Bauch auch auf kleinen Lautsprechern, federndes Ausklingen.
        pitch = 62 + 160 * exp(-27 * t);
        phase += (TAU * pitch) / rate;
        overtone += (TAU * (197 + 71 * sin(45 * t) + 214 * exp(-26 * t))) / rate;
        tone =
          (0.82 * sin(phase) + 0.39 * sin(phase * 2) + 2.1 * grain) * exp(-11 * t) +
          0.53 * hiss * exp(-76 * t) +
          0.33 * sin(overtone) * exp(-7 * t);
      } else if (kind === 6) {
        // Heller, aufsteigender Dreiklang für den abgewehrten Treffer.
        phase += (TAU * (780 - 430 * exp(-85 * t))) / rate;
        tone =
          sin(phase) * exp(-12 * t) +
          0.58 * sin(TAU * 1170 * t) * min(1, t * 24) * exp(-9 * t) +
          0.46 * sin(TAU * 1560 * t) * min(1, t * 11) * exp(-8 * t);
      } else {
        // Zwei gegeneinander verstimmte Reifen über nassem Zischen.
        pitch = 730 - 386 * u + 119 * sin(13 * t) + 17 * sin(62 * t);
        phase += (TAU * pitch) / rate;
        overtone += (TAU * (pitch * 1.16 + 38 * sin(21 * t))) / rate;
        tone =
          (0.39 * sin(phase) + 0.27 * sin(overtone) + 0.94 * grain + 0.14 * hiss) *
          min(1, t * 48) *
          (1 - u) *
          (0.88 + 0.12 * sin(28 * t));
      }
      data[i] = tone;
    }
  }
  let nextBuffer = 0;
  function contactBuffer(kind) {
    if (impactBuffers[kind]) return impactBuffers[kind];
    const rub = kind === 3,
      rail = kind === 1,
      body = kind === 2,
      rate = 20000;
    const sample = audio.createBuffer(
      1,
      kind >= 4 ? Math.round(rate * trickLength[kind - 4]) : rub ? rate : rate / 2,
      rate,
    );
    const data = sample.getChannelData(0);
    let seed = 151 + kind;
    function random() {
      seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
      return seed / 4294967296;
    }
    // Gedämpfte Resonanz mit unregelmäßigen Stößen des Blechs.
    function strike(at, hz, decay, level, grain) {
      const start = floor(at * rate),
        end = min(data.length, start + floor(4 * decay * rate));
      const fade = exp(-1 / (rate * decay)),
        angle = (TAU * hz) / rate,
        step = 2 * cos(angle);
      let previous = -sin(angle),
        wave = 0,
        noise = (random() * 4294967296) | 0,
        low = 0;
      for (let i = start; i < end; i++) {
        noise = (Math.imul(1664525, noise) + 1013904223) | 0;
        low += 0.21 * (noise / 2147483648 - low);
        data[i] += level * (wave + grain * low);
        const next = step * wave - previous;
        previous = wave;
        wave = next;
        level *= fade;
      }
    }
    if (kind >= 4) trickWave(kind, data, rate, random);
    else {
      if (!rub) {
        // Tiefes Nachgeben der Knautschzone, kurzer Riss, zweiter Anschlag.
        strike(0, body ? 72 : 101, 0.059, 0.68, 0.95);
        strike(0, rail ? 571 : 287, 0.033, 0.43, 1.9);
        strike(0.002, 1934, 0.009, 0.29, 2.6);
        strike(body ? 0.038 : 0.022, body ? 49 : 82, 0.067, body ? 0.48 : 0.27, 1.4);
        // Die Tür gibt kurz nach, danach schwingt der Rahmen aus.
        if (body) {
          strike(0.012, 168, 0.084, 0.35, 1.45);
          strike(0.071, 244, 0.052, 0.19, 2.4);
        }
        if (rail) strike(0.011, 1184, 0.087, 0.17, 0.6);
      }
      // Beim Rammen knittert das Blech in mehreren kurzen Schüben.
      const count = rub ? 89 : body ? 29 : 13;
      for (let i = 0; i < count; i++) {
        const t = random();
        const at = rub ? t : 0.006 + 0.31 * t * t;
        const level = (0.045 + 0.116 * random()) * (rub ? 1 : 1 - t * 0.84);
        strike(at, (body ? 190 : 490) + 3210 * random() ** 2, 0.004 + 0.015 * random(), level, 3.5);
      }
    }
    let peak = 0.001;
    for (let i = 0; i < data.length; i++) {
      if (i < 12) data[i] *= i / 12;
      if (i >= data.length - 100) data[i] *= (data.length - 1 - i) / 100;
      if (abs(data[i]) > peak) peak = abs(data[i]);
    }
    for (let i = 0; i < data.length; i++) data[i] /= peak;
    return (impactBuffers[kind] = sample);
  }
  function contactVoice(kind, side) {
    const source = audio.createBufferSource(),
      volume = audio.createGain(),
      stereo = audio.createStereoPanner?.();
    source.buffer = contactBuffer(kind);
    volume.gain.value = 0;
    source.connect(volume);
    if (stereo) {
      stereo.pan.value = side * 0.52;
      volume.connect(stereo);
      stereo.connect(fxBus);
    } else volume.connect(fxBus);
    return { source, level: volume.gain, pan: stereo?.pan };
  }
  // Je ein Kanal für Warnung, Ergebnis und Reifen. Abblenden verhindert Klicks.
  const tricks = [null, null, null];
  function stopTrick(i) {
    const v = tricks[i];
    if (!v) return;
    tricks[i] = null;
    const t = audio.currentTime;
    v.level.setTargetAtTime(0, t, 0.005);
    v.source.stop(t + 0.032);
  }
  function stopTricks() {
    for (let i = 0; i < 3; i++) stopTrick(i);
  }
  function playTrick(i, kind, amount, pan = 0, speed = 1) {
    stopTrick(i);
    const v = (tricks[i] = contactVoice(kind, pan));
    v.level.value = amount;
    v.source.playbackRate.value = speed;
    v.source.onended = () => {
      if (tricks[i] === v) tricks[i] = null;
    };
    v.source.start();
  }
  function specialHit(c) {
    const r = S.rocket;
    return (
      (c.oilSlip > 0 && !driving.oiled) ||
      (r &&
        r.victim === me &&
        (r.outcome === 1 || r.outcome === 2) &&
        (S.t - r.at < 0.24 || (driving.rocketId === r.id && driving.outcome === 0)))
    );
  }
  function trickSounds(c, d, same) {
    const r = S.rocket;
    // Ohne gültigen Vorgänger nur merken. Pause und neu geladene Pakete
    // dürfen keinen bereits eingetretenen Treffer wiederholen.
    if (!same || !radio.motor || !live || c.w || S.t < 0 || S.t < d.time || S.t - d.time >= 0.45)
      stopTricks();
    else {
      if (tricks[0] && (!r || r.id !== d.rocketId || r.outcome)) stopTrick(0);
      if (r && r.id === d.rocketId && d.outcome === 0) {
        const age = S.t - r.at,
          own = r.victim === me;
        const side = own ? 0 : clip(((S.c[r.victim]?.x ?? c.x) - c.x) * 0.16, -1, 1);
        const distance = own ? 1 : 0.21;
        if (!r.outcome && d.time < r.at - 0.8 && age >= -0.8 && age < -0.12)
          playTrick(0, 4, 0.092 * distance, side, min(1.44, 0.8 / -age));
        if (r.outcome === 1 || r.outcome === 2) {
          const blocked = r.outcome === 2;
          playTrick(1, blocked ? 6 : 5, (blocked ? 0.16 : 0.46) * distance, side);
        }
      }
      if (c.oilSlip > 0 && !d.oiled) playTrick(2, 7, 0.17, 0, 0.91 + min(0.23, c.v * 0.004));
      else if (!c.oilSlip) stopTrick(2);
    }
    d.rocketId = r?.id;
    d.outcome = r?.outcome;
    d.oiled = c.oilSlip > 0;
  }
  function crashAudio(c) {
    if (!radio.motor) return;
    const at = audio.currentTime,
      power = clip(c.hitPower || 0.3, 0, 1);
    // Mehrfachtreffer werden kurz abgesenkt, damit sich die Spitzen nicht zu stark addieren.
    const spacing = at - (driving.lastHit ?? -1);
    const scale = clip(0.35 + spacing * 7, 0.35, 1);
    driving.lastHit = at;
    const { source, level } = contactVoice(c.hitKind || 0, c.hitSide || 0);
    source.playbackRate.value = 1.21 - power * 0.26 + ((c.hitSeq || 0) % 5) * 0.024;
    level.setValueAtTime((0.065 + 0.43 * power) * scale, at);
    if (power < 0.58) level.setTargetAtTime(0, at + 0.028, 0.017 + power * 0.045);
    source.start(at);
  }
  let grinding = null;
  function scrapeAudio(c) {
    const rub = c && radio.motor && !c.j && !c.h && !c.phase && c.scrape;
    if (!rub && !grinding) return;
    const at = audio.currentTime;
    if (!rub) {
      grinding.level.setTargetAtTime(0, at, 0.01);
      grinding.source.stop(at + 0.065);
      grinding = null;
      return;
    }
    const side = Math.sign(c.x);
    if (!grinding) {
      grinding = contactVoice(3, side);
      grinding.source.loop = true;
      grinding.source.start(at);
    } else if (at - grinding.changed < 0.022) return;
    grinding.changed = at;
    grinding.level.setTargetAtTime(0.23 * Math.sqrt(min(1, rub)), at, 0.018);
    grinding.source.playbackRate.setTargetAtTime(0.58 + min(0.84, c.v * 0.014), at, 0.045);
    grinding.pan?.setTargetAtTime(side * 0.52, at, 0.02);
  }
  function chime(id) {
    if (!extraBus) {
      extraBus = audio.createGain();
      extraBus.connect(fxBus);
    }
    const t = audio.currentTime;
    for (const [delay, from, to, length, level, type = 'sine'] of extraChords[id]) {
      const voice = audio.createOscillator(),
        envelope = audio.createGain();
      const start = t + delay,
        end = start + length;
      voice.type = type;
      voice.frequency.setValueAtTime(from, start);
      voice.frequency.exponentialRampToValueAtTime(to, end);
      envelope.gain.setValueAtTime(0, start);
      envelope.gain.linearRampToValueAtTime(level, start + 0.008);
      envelope.gain.exponentialRampToValueAtTime(0.0001, end);
      voice.connect(envelope);
      envelope.connect(extraBus);
      voice.start(start);
      voice.stop(end);
    }
  }
  function extraSounds() {
    const c = S.c[me];
    if (!raceAudioReady()) {
      if (extraBus) {
        extraBus.gain.setTargetAtTime(0, audio.currentTime, 0.004);
        extraBus = null;
      }
      heard.kart = null;
      return;
    }
    if (!live || S.t < 0 || c.w) {
      heard.kart = null;
      return;
    }
    // Erst nach dem ersten gültigen Zustand des eigenen Karts auf Änderungen reagieren.
    if (heard.kart === c && S.t >= heard.time && S.t - heard.time < 0.5) {
      if (c.usedAt > heard.usedAt && Number.isInteger(c.used) && c.used >= 1 && c.used <= 7) {
        chime(c.hyper > 2 && (c.used === 1 || c.used === 4) ? 'hyper' : c.used);
      } else if (c.e && c.reserve && c.e !== heard.e && c.e === heard.reserve && c.reserve === heard.e) {
        chime('swap');
      } else if ((c.e && !heard.e) || (c.reserve && !heard.reserve)) {
        chime('pickup');
      }
      const collision = specialHit(c) || (c.impact && c.hitSeq !== heard.hitSeq);
      if (!collision && c.z > 0 && (!heard.z || c.z > heard.z + 0.2)) chime('hit');
    }
    heard.kart = c;
    heard.time = S.t;
    heard.e = c.e;
    heard.reserve = c.reserve;
    heard.usedAt = c.usedAt;
    heard.z = c.z;
    heard.hitSeq = c.hitSeq;
  }
  // Kurze Akzente auf derselben Lautstärkespur wie die Extras.
  Object.assign(extraChords, {
    count: [[0, 392, 392, 0.135, 0.05, 'triangle']],
    go: [
      [0, 784, 784, 0.3, 0.048, 'triangle'],
      [0.04, 1175, 1175, 0.23, 0.026],
    ],
    skid: [
      [0, 685, 340, 0.14, 0.028, 'triangle'],
      [0.035, 750, 453, 0.12, 0.016],
    ],
    maxDrift: [
      [0, 587, 659, 0.09, 0.027, 'triangle'],
      [0.06, 880, 988, 0.11, 0.03, 'triangle'],
      [0.13, 1175, 1318, 0.16, 0.023, 'triangle'],
    ],
    charge: [
      [0, 659, 988, 0.15, 0.036],
      [0.044, 988, 1318, 0.12, 0.018],
    ],
    lift: [
      [0, 183, 622, 0.34, 0.044],
      [0.07, 370, 1245, 0.27, 0.017],
    ],
    perfect: [
      [0, 173, 68, 0.21, 0.065, 'triangle'],
      [0.025, 880, 880, 0.17, 0.034],
      [0.08, 1109, 1109, 0.2, 0.031],
      [0.14, 1319, 1319, 0.25, 0.027],
    ],
    surf: [
      [0, 146, 620, 0.28, 0.05, 'triangle'],
      [0.06, 392, 880, 0.23, 0.035],
      [0.11, 587, 1175, 0.26, 0.028],
      [0.23, 1320, 370, 0.46, 0.036, 'triangle'],
    ],
    dash: [
      [0, 270, 1060, 0.1, 0.03, 'triangle'],
      [0.045, 620, 94, 0.22, 0.046],
    ],
    series1: [
      [0, 550, 827, 0.15, 0.036],
      [0.035, 828, 1100, 0.18, 0.018],
    ],
    series2: [
      [0, 740, 1110, 0.14, 0.038],
      [0.075, 1110, 1480, 0.19, 0.025],
    ],
    swindle: [
      [0, 1150, 230, 0.24, 0.043, 'triangle'],
      [0.12, 570, 95, 0.2, 0.026, 'sawtooth'],
      [0.26, 240, 650, 0.13, 0.034, 'triangle'],
    ],
    quack: [
      [0, 390, 710, 0.051, 0.051, 'sawtooth'],
      [0.032, 705, 327, 0.164, 0.05, 'triangle'],
      [0.033, 1260, 612, 0.17, 0.025],
      [0.18, 410, 800, 0.054, 0.043, 'sawtooth'],
      [0.21, 803, 387, 0.2, 0.05, 'triangle'],
      [0.21, 1530, 762, 0.2, 0.024],
      [0.38, 880, 1320, 0.22, 0.038],
      [0.44, 1320, 1760, 0.24, 0.021],
    ],
    pass: [
      [0, 860, 337, 0.175, 0.027],
      [0.025, 480, 157, 0.185, 0.035, 'triangle'],
    ],
    finish: [
      [0, 392, 392, 0.21, 0.049, 'triangle'],
      [0.088, 494, 494, 0.21, 0.043],
      [0.176, 587, 587, 0.24, 0.04],
      [0.265, 784, 784, 0.44, 0.044],
      [0.28, 1175, 1175, 0.38, 0.025],
    ],
  });
  Object.assign(extraChords, {
    skiRush: [
      [0, 122, 455, 0.33, 0.043, 'triangle'],
      [0.046, 291, 1060, 0.27, 0.018, 'triangle'],
      [0.09, 314, 1180, 0.28, 0.014],
      [0.163, 802, 228, 0.35, 0.024, 'triangle'],
    ],
    skyRing: [
      [0, 1175, 1175, 0.114, 0.032],
      [0.042, 1480, 1480, 0.133, 0.024],
      [0.088, 1760, 1760, 0.17, 0.021],
    ],
    loopBell: [
      [0, 587, 587, 0.64, 0.036],
      [0.004, 1413, 1410, 0.26, 0.014],
      [0.029, 1175, 1166, 0.38, 0.017],
      [0.108, 588, 294, 0.46, 0.024],
    ],
  });

  const driving = { kart: null, next: 0 };
  function raceAudioReady() {
    return (
      sound &&
      (live || S.done || now() < careerChimeUntil) &&
      !bench &&
      !S.pause &&
      !document.hidden &&
      audio?.state === 'running'
    );
  }
  document.addEventListener('visibilitychange', () => {
    driving.kart = heard.kart = null;
    if (document.hidden) {
      scrapeAudio(null);
      stopTricks();
      extraSounds();
      gain?.gain.setTargetAtTime(0, audio.currentTime, 0.008);
    }
  });
  function motionSounds() {
    const c = S.c[me],
      d = driving,
      nowMs = Date.now();
    if (!raceAudioReady()) {
      scrapeAudio(null);
      stopTricks();
      d.kart = null;
      return;
    }
    // Beim ersten Countdown pro Bild höchstens einen Klang vorbereiten.
    if (live && S.t < 0 && radio.motor && nextBuffer < 8) contactBuffer(nextBuffer++);
    scrapeAudio(live && S.t >= 0 && !c.w ? c : null);
    // Das letzte Online-Paket darf beim Wechsel zur Wertung die Karts ersetzen.
    const same =
      d.kart &&
      d.id === S.id &&
      d.me === me &&
      (d.kart === c || S.done) &&
      nowMs >= d.wall &&
      nowMs - d.wall < 450;
    const effectHit = specialHit(c);
    trickSounds(c, d, same);
    if (!same) d.next = 0;
    else if (!d.w && c.w) chime('finish');
    else if (live && !c.w && S.t >= d.time && S.t - d.time < 0.45) {
      if (d.time < 0 && S.t >= 0) chime('go');
      else if (S.t < 0) {
        if (Math.floor(d.time) < Math.floor(S.t)) chime('count');
      } else {
        let cue;
        if (!effectHit && c.impact && c.hitSeq !== d.hitSeq) crashAudio(c);
        if ((S.chaos && d.alarm !== S.chaos.round) || c.quacks > d.quacks) cue = 'quack';
        else if (S.chaos?.outcome && !d.prank)
          cue = S.chaos.outcome === 2 ? 'perfect' : S.chaos.kind === 3 ? 'lift' : 'swindle';
        else if (sky && c.apex > d.apex) cue = 'loopBell';
        else if (sky && c.rings > d.rings) cue = 'skyRing';
        else if (sky && c.j > 1.25 && c.j > d.jump + 0.3) cue = 'skiRush';
        else if (c.surge > d.surge + 0.5) cue = 'surf';
        else if (c.flash > d.flash + 0.2) cue = 'perfect';
        else if (c.chain > d.chain) cue = 'series' + c.chain;
        else if (c.j > d.jump + 0.3) cue = 'lift';
        else if (c.cool > d.cool + 1) cue = 'dash';
        else if (motion.pass > d.pass + 0.12) cue = 'pass';
        else if (c.r > 1.57 && !d.maxDrift) cue = 'maxDrift';
        else if (c.r > 0.99 && !d.full) cue = 'charge';
        else if (c.r > 0.42 && !d.drift) cue = 'skid';
        if (
          cue &&
          !effectHit &&
          (nowMs >= d.next || cue === 'perfect' || cue === 'surf' || cue === 'quack')
        ) {
          chime(cue);
          d.next = nowMs + 140;
        }
      }
    }
    d.kart = c;
    d.id = S.id;
    d.me = me;
    d.time = S.t;
    d.wall = nowMs;
    d.w = c.w;
    d.jump = c.j;
    d.hitSeq = c.hitSeq;
    d.quacks = c.quacks;
    d.alarm = S.chaos?.round;
    d.prank = S.chaos?.outcome;
    d.rings = c.rings;
    d.apex = c.apex;
    d.chain = c.chain;
    d.cool = c.cool;
    d.surge = c.surge;
    d.flash = c.flash;
    d.pass = motion.pass;
    d.drift = c.r > 0.42 || (same && d.drift && c.r > 0.24);
    d.maxDrift = c.r > 1.57 || (same && d.maxDrift && c.r > 1.4);
    d.full = c.r > 0.99 || (same && d.full && c.r > 0.8);
  }
  // Eigene Motive für verdiente Münzen und einen neuen Rang.
  Object.assign(extraChords, {
    payday: [
      [0, 1175, 1182, 0.19, 0.028],
      [0.075, 1568, 1568, 0.29, 0.027],
    ],
    rankUp: [
      [0, 587, 587, 0.19, 0.043, 'triangle'],
      [0.08, 784, 784, 0.21, 0.036],
      [0.16, 988, 988, 0.24, 0.033],
      [0.26, 1175, 1175, 0.43, 0.036],
      [0.28, 1568, 1568, 0.37, 0.019],
    ],
  });
  const quietHonor = matchMedia('(prefers-reduced-motion: reduce)');
  let careerChimeUntil = 0,
    awardFX = null;
  function honor(levelUp = false) {
    if (bench || document.hidden) return;
    awardFX = { levelUp, start: anim, expires: now() + 5 };
    if (sound && audio?.state === 'running' && !S.pause && now() >= careerChimeUntil) {
      careerChimeUntil = now() + 0.76;
      chime(levelUp ? 'rankUp' : 'payday');
    }
  }
  // Die geprägten Flächen des Pokals nur einmal auf den Grafikcache zeichnen.
  function foxCup() {
    g.translate(320, 320);
    g.scale(2, 2);
    g.lineJoin = 'round';
    const ink = '#1b1336',
      light = '#fffcc1';
    const gold = grad(-85, 151, '#fffad2', '#ffbd31', '#e87910', '#fff18d', '#ffaf18');
    function plate(path, fill, edge = ink, width = 4) {
      const p = new Path2D(path);
      g.fillStyle = fill;
      g.fill(p);
      g.strokeStyle = edge;
      g.lineWidth = width;
      g.stroke(p);
    }
    for (const side of [-1, 1]) {
      g.save();
      g.scale(side, 1);
      plate('M9 27L51 5L103 94L67 88L54 119Z', grad(30, 70, '#82064f', '#ff285e', '#ff6997'));
      poly('#ffda69', 57, 33, 91, 92, 84, 91, 52, 36);
      poly('#c41050', 10, 27, 51, 5, 72, 42, 33, 72);
      plate('M57 -67H121Q124 7 51 21L55 2Q94 -6 101 -48H60Z', gold);
      poly(light, 80, -64, 119, -64, 116, -52, 114, -59, 80, -59);
      g.restore();
    }
    plate('M-21 32H21Q7 64 40 78H-40Q-7 64 -21 32Z', grad(33, 45, '#c7620b', '#ffdf54', '#fff5b0'));
    plate('M-44 76H44L54 86H-54Z', light);
    plate('M-54 86H54L62 112H-62Z', grad(85, 30, '#365783', '#0e1636'));
    plate('M-32 91H32L36 105H-36Z', grad(91, 14, light, '#ffb326'), '#fe9b1a', 2);
    plate('M-78 -77H78Q74 45 0 48Q-74 45 -78 -77Z', gold);
    poly('#fffbc1', -66, -70, -52, -70, -49, -14, -57, -23);
    poly('#d26c0f', 48, -67, 70, -67, 55, -17, 43, -5);
    plate('M-85 -83H85L82 -65H-82Z', grad(-83, 18, light, '#ffbd10', '#dc6e15'));
    rect('#fffdeb', -78, -80, 156, 3);
    oval(ink, 0, -11, 56);
    oval(grad(-64, 106, light, '#ffb51c', '#fff197'), 0, -11, 52);
    oval(grad(-59, 96, '#17668c', '#101636'), 0, -11, 46);
    ring('#ffdf65', 0, -11, 42, 42, 1.4);
    // Ohren, Wangen und Maske des Rennfuchses.
    plate(
      'M-34 -44L-13 -32L0 -36L13 -32L34 -44L31 -15L37 -6L0 22L-37 -6L-31 -15Z',
      grad(-42, 58, '#ffe15d', '#ff8e1a', '#e84419'),
      ink,
      3,
    );
    for (const side of [-1, 1]) {
      g.save();
      g.scale(side, 1);
      poly('#81254a', 29, -36, 26, -19, 17, -28);
      poly('#fff8de', 0, 20, 0, 8, 13, -2, 33, -7, 26, 0, 29, 0);
      poly(ink, 5, -15, 20, -21, 16, -9, 8, -6);
      oval('#ffffff', 13, -14, 2.2);
      g.restore();
    }
    poly(ink, -7, 6, 7, 6, 0, 14);
  }
  function honorStar() {
    g.translate(48, 48);
    oval('#692918', 0, 0, 47);
    oval(grad(-44, 90, '#fffec2', '#ffc12f', '#ee7508'), 0, 0, 44);
    oval('#c9650c', 0, 0, 35);
    oval('#ffb625', 0, 2, 33);
    poly('#fffac5', 0, -30, 9, -10, 29, -8, 14, 7, 18, 27, 0, 17, -18, 27, -14, 7, -29, -8, -9, -10);
    poly('#ffd13b', 0, -30, 1, 0, -9, -10);
    poly('#ffe167', 0, 1, 14, 7, 18, 27);
  }
  function careerFX(t) {
    const a = awardFX;
    if (!a) return false;
    const age = t - a.start,
      life = a.levelUp ? 4.8 : 3.8;
    if (live || age >= life || now() > a.expires) {
      awardFX = null;
      return false;
    }
    // Die freie Fläche neben oder über dem Menü nur beim ersten Bild und nach Drehung ausmessen.
    if (a.width !== W || a.height !== innerHeight) {
      const panel = $('menu').getBoundingClientRect(),
        unit = 720 / max(1, innerHeight);
      const left = (panel.right + 6) * unit,
        free = W - left;
      a.width = W;
      a.height = innerHeight;
      a.above = free < max(140, 106 * unit);
      a.x = a.above ? W * 0.5 : left + free * 0.54;
      a.y = a.above ? panel.top * unit * 0.5 : 176;
      a.scale = a.above ? min(0.85, a.y / 163) : min(a.levelUp ? 1.11 : 0.95, free / 446);
    }
    const moving = effects > 0 && !quietHonor.matches,
      rich = moving && effects === 2 && detail > 0;
    const u = moving ? age : 0,
      enter = moving ? ease(age / 0.34) : 1;
    g.save();
    g.globalAlpha = moving ? enter * ease((life - age) / 0.48) : 1;
    g.translate(a.x, a.y);
    g.scale(a.scale, a.scale);
    if (moving && !a.above) {
      const pieces = rich ? 32 : 11;
      for (let n = 0; n < pieces; n++) {
        const f = mod(u * (0.29 + rand(n + 13) * 0.22) + rand(n + 8), 1);
        const x = (n % 2 ? 1 : -1) * (119 + rand(n + 65) * 81 + 12 * sin(6 * f + n));
        const y = 555 * f - 176,
          w = 4 * cos(n + u * 6);
        if (n % 3 === 0) star(x, y, 4 + 5 * abs(w / 4), '#fffbc4');
        else poly(n % 3 === 1 ? '#64f9ff' : '#ffca36', x, y, x + w, y - 6, x + w + 8, y + 9, x + 7, y + 13);
      }
    }
    g.translate(9 * sin(2.6 * u), 50 * (1 - enter) + 6 * sin(3 * u));
    g.rotate(0.043 * sin(u * 2.3));
    aura('#102854bb', 0, 10, 202, 180);
    if (rich) aura('#ffdf5fba', 0, -18, 212, 180);
    layer('career-fox', 640, 640, -160, -160, 320, 320, foxCup);
    const count = a.levelUp ? 3 : 1;
    for (let i = 0; i < count; i++) {
      const j = i === 0 ? 0 : i === 1 ? -1 : 1,
        r = i === 0 ? 28 : 19;
      g.save();
      g.translate(j * 55, -110 + abs(j) * 7 + 4 * sin(u * 3 + i));
      g.scale(1 - (rich ? 0.78 * Math.pow(sin(u * 3 + i), 8) : 0), 1);
      layer('career-star', 96, 96, -r, -r, 2 * r, 2 * r, honorStar);
      g.restore();
    }
    star(-85, -80, 10 + 6 * sin(5 * u), '#fffdf3');
    star(47, 8, 10 - 5 * sin(5 * u), '#fffdf3');
    g.restore();
    return true;
  }

  // Karriere und Spielstand bleiben auf dem Gerät. Im Raum sind Name, Helm und Lack sichtbar.
  const profileKey = 'coast4-career-v1',
    raceKey = 'coast4-save-v1';
  const factoryColors = colors.slice();
  const liveries = [
    ['Teamfarbe', '', 1],
    ['Koralle', '#ff565d', 2],
    ['Limette', '#9afb39', 4],
    ['Sonnenfeuer', '#ffb52e', 6],
    ['Violett', '#9767ff', 9],
    ['Eis', '#dcffff', 12],
    ['Kirschblüte', '#ff7bc8', 16],
    ['Saphir', '#458bff', 21],
    ['Polarlicht', '#25ffab', 27],
    ['Schatten', '#465577', 34],
    ['Rubin', '#de1555', 42],
    ['Meistergold', '#ffda34', 50],
  ];
  const components = [
    ['Motor', 'km/h Grundtempo', 2.5, 122.4],
    ['Getriebe', '% mehr Beschleunigung', 5, 0],
    ['Reifen', '% weniger Abdrift', 3.5, 0],
    ['Drift-Turbo', 's zusätzlicher Schub', 0.08, 0],
  ];
  const zeroParts = [0, 0, 0, 0];
  const stepGoals = [
    ['races', 'Zieleinläufe', [1, 5, 15, 35, 75, 150, 300]],
    ['distance', 'Kilometer', [5, 20, 60, 150, 350, 700, 1500]],
    ['quacks', 'Quak-Turbos', [1, 5, 20, 50, 120, 250, 500]],
    ['wins', 'Siege mit Gegnern', [1, 3, 10, 25, 50, 100, 200]],
    ['cups', 'Pokalsiege', [1, 2, 5, 10, 20, 40, 80]],
  ];
  const integer = (v, m = 1e9) => Number.isInteger(v) && v >= 0 && v <= m;
  const validParts = (v) => Array.isArray(v) && v.length === 4 && v.every((n) => integer(n, 8));
  const validPaint = (i) => integer(i, liveries.length - 1);
  const uid = (id) => typeof id === 'string' && /^[a-f0-9]{24}$/.test(id);
  const xpAt = (level) => (level - 1) * (112 + 13 * (level - 2));
  function rankAt(xp) {
    let level = 1;
    while (level < 50 && xp >= xpAt(level + 1)) level++;
    return level;
  }
  function cleanProfile(p) {
    if (
      !p ||
      !['xp', 'coins', 'distance', 'wins', 'quacks', 'races', 'cups'].every((k) => integer(p[k])) ||
      !validParts(p.parts) ||
      !validPaint(p.paint) ||
      liveries[p.paint][2] > rankAt(p.xp) ||
      !Array.isArray(p.receipts) ||
      p.receipts.length > 50 ||
      !p.receipts.every(uid)
    )
      return null;
    return {
      xp: p.xp,
      coins: p.coins,
      parts: p.parts.slice(),
      paint: p.paint,
      distance: p.distance,
      meters: integer(p.meters) ? p.meters : p.distance * 1000,
      wins: p.wins,
      races: p.races,
      quacks: p.quacks,
      cups: p.cups,
      receipts: p.receipts.slice(),
    };
  }
  let storageOK = true;
  const chaosKey = 'coast4-rules';
  let chaosEnabled = readLocal(chaosKey) !== 'classic';
  function readLocal(key) {
    try {
      return JSON.parse(localStorage.getItem(key));
    } catch {
      storageOK = false;
      return null;
    }
  }
  let career = cleanProfile(readLocal(profileKey)) || {
    xp: 0,
    coins: 0,
    parts: [0, 0, 0, 0],
    paint: 0,
    races: 0,
    wins: 0,
    cups: 0,
    quacks: 0,
    distance: 0,
    meters: 0,
    receipts: [],
  };
  let saved = null,
    ride = null,
    activeParts = zeroParts,
    saveAt = 0,
    lastPrize = '',
    pendingBackup = null;
  function storageNote() {
    put(
      'storageInfo',
      storageOK
        ? 'Automatisch in diesem Browser gespeichert. Für ein anderes Gerät oder eine neue Spieldatei sichere dein Profil als Datei.'
        : 'Lokales Speichern nicht möglich. Sichere deinen Fortschritt vor dem Schließen als Datei.',
    );
  }
  function writeLocal(key, data) {
    try {
      if (data) localStorage.setItem(key, JSON.stringify(data));
      else localStorage.removeItem(key);
    } catch {
      storageOK = false;
      storageNote();
    }
  }
  function storeCareer() {
    writeLocal(profileKey, career);
    phoneStatus();
    refreshGarage();
  }
  function usePaint() {
    const livery = peer ? S.paints : null;
    for (let i = 0; i < 8; i++) {
      const id = livery?.[i] ?? (i === 0 ? career.paint : 0);
      colors[i] = liveries[id]?.[1] || factoryColors[i];
    }
  }
  function paintPreview() {
    const stage = $('showroom'),
      old = g;
    g = stage.getContext('2d');
    try {
      g.save();
      g.clearRect(0, 0, 640, 320);
      rect(grad(0, 320, '#162441', '#244075', '#071021'), 0, 0, 640, 320);
      const tint = colors[0];
      glow(320, 156, 228, tint + '70', 0.75);
      for (let i = -5; i <= 5; i++)
        poly('#7abaff24', 320 + i * 50, 210, 322 + i * 50, 210, 325 + i * 128, 320, 318 + i * 128, 320);
      for (let y of [219, 244, 292]) rect('#a9e9ff38', 0, y, 640, 2);
      oval('#070d22', 320, 267, 244, 34);
      ring(tint, 320, 267, 240, 34, 4);
      oval('#03091a', 320, 268, 179, 26);
      g.translate(320, 268);
      g.scale(0.943, 0.943);
      if (!fennecKart({ i: 0, v: 0 }, 0.91, true, 0, 100))
        machine({ i: 0, d: 0, v: 0 }, 0.17, 0.23, 2, 0, 100);
    } finally {
      g.restore();
      g = old;
    }
  }
  function requirement(i, step) {
    return 1 + i + step * 5;
  }
  function cost(i, step) {
    return 90 + step * 65 + step * step * 9 + i * 15;
  }
  function buyPart(i) {
    const n = career.parts[i];
    if (peer || live || n === 8 || rankAt(career.xp) < requirement(i, n) || career.coins < cost(i, n)) return;
    career.coins -= cost(i, n);
    career.parts[i]++;
    storeCareer();
    put(
      'shopStatus',
      components[i][0] + ' auf Stufe ' + (n + 1) + ' eingebaut. Aktiv ab dem nächsten Solostart.',
    );
    honor(false);
  }
  function refreshGarage() {
    const level = rankAt(career.xp);
    const remaining = level < 50 ? xpAt(level + 1) - career.xp : 0;
    put('level', 'Level ' + level);
    put('coins', career.coins);
    $('xpBar').style.width =
      (level === 50 ? 100 : (100 * (career.xp - xpAt(level))) / (xpAt(level + 1) - xpAt(level))) + '%';
    put(
      'nextXP',
      career.xp +
        ' XP · ' +
        (level < 50 ? 'Noch ' + remaining + ' bis Level ' + (level + 1) : 'Meisterklasse erreicht'),
    );
    put('paintTitle', liveries[career.paint][0]);
    put('stats', (122.4 + career.parts[0] * 2.5).toFixed(1).replace('.', ',') + ' km/h · Solo');
    for (const [i, [name, color, need]] of liveries.entries()) {
      const button = $('paint' + i),
        locked = level < need;
      button.classList.toggle('locked', locked);
      button.setAttribute('aria-pressed', String(i === career.paint));
      button.title = name + ' · Level ' + need;
      button.setAttribute('aria-label', button.title);
      button.style.setProperty('--paint', color || factoryColors[0]);
      button.textContent = locked ? 'L' + need : i === career.paint ? '✓' : '';
    }
    for (const [i, [name, unit, gain, base]] of components.entries()) {
      const n = career.parts[i],
        need = requirement(i, n),
        price = cost(i, n);
      const button = $('upgrade' + i);
      button.disabled = n === 8 || level < need || career.coins < price;
      const fmt = (k) => (+(base + k * gain).toFixed(2)).toLocaleString('de-CH').replace('.', ',');
      button.querySelector('strong').textContent = name + ' ' + n + '/8';
      button.querySelector('b').textContent =
        n === 8 ? 'Maximal' : level < need ? 'Level ' + need : price + ' Münzen';
      button.querySelector('span').textContent = fmt(n) + (n < 8 ? ' → ' + fmt(n + 1) : '') + ' ' + unit;
    }
    put('careerStats', career.races + ' Rennen · ' + career.wins + ' Siege · ' + career.cups + ' Pokale');
    $('goals').replaceChildren();
    for (const [key, title, marks] of stepGoals) {
      const at = marks.findIndex((n) => n > career[key]);
      const row = document.createElement('p');
      row.textContent =
        title +
        ' · ' +
        career[key] +
        (at < 0 ? ' ✓' : ' / ' + marks[at] + '  ·  +' + (45 + at * 15) + ' Münzen');
      if (at < 0) row.className = 'earned';
      $('goals').append(row);
    }
    storageNote();
    if ($('garage').open) paintPreview();
  }
  for (let i = 0; i < liveries.length; i++) {
    const button = document.createElement('button');
    button.type = 'button';
    button.id = 'paint' + i;
    button.onclick = () => {
      if (live || peer) return;
      const [name, , need] = liveries[i];
      if (rankAt(career.xp) < need)
        return put('shopStatus', name + ' wird auf Level ' + need + ' freigeschaltet.');
      career.paint = i;
      usePaint();
      storeCareer();
      put('shopStatus', name + ' ausgewählt. Die Lackierung ist auch online sichtbar.');
    };
    $('paints').append(button);
  }
  for (let i = 0; i < 4; i++) {
    const button = document.createElement('button');
    button.type = 'button';
    button.id = 'upgrade' + i;
    for (const tag of ['strong', 'b', 'span']) button.append(document.createElement(tag));
    button.onclick = () => buyPart(i);
    $('tuning').append(button);
  }
  $('garage').ontoggle = () => {
    const open = $('garage').open;
    $('home').classList.toggle('tuning', open);
    if (open) {
      refreshGarage();
      put('shopStatus', 'Tippe auf eine Farbe oder baue ein neues Teil ein. L zeigt das benötigte Level.');
    }
  };
  $('doneTuning').onclick = () => {
    phonePage('race');
  };
  $('toGarage').onclick = () => {
    exit();
    phonePage('garage');
  };
  function beginRide() {
    lastPrize = '';
    activeParts = peer ? zeroParts : career.parts.slice();
    ride = {
      id: Array.from(crypto.getRandomValues(new Uint8Array(12)), (n) => n.toString(16).padStart(2, '0')).join(
        '',
      ),
    };
    saveAt = 0;
  }
  function rewardRace() {
    if (!ride || bench || !S.done) return;
    const id = ride.id;
    ride = null;
    const c = S.c[me];
    if (!c.w || career.receipts.includes(id)) return;
    const previousLevel = rankAt(career.xp);
    const pos = 1 + order().findIndex((k) => k.i === me);
    const win = pos === 1 && S.c.length > 1;
    const cup = S.m === 1 && S.a === 2 && S.c.length > 1 && S.p[me] === max(...S.p);
    const bonus = S.c.length > 1 ? [80, 55, 32, 20, 12, 8, 5, 0][pos - 1] : 0;
    const driveXP = long ? 590 : gp ? 340 : sky ? 210 : 125;
    const tricks = min(c.quacks, long ? 35 : 8);
    let xp = driveXP + bonus + tricks * 7 + (cup ? 200 : 0);
    let coins = (long ? 330 : 78) + Math.round(bonus * 0.55) + tricks * 4 + (cup ? 145 : 0);
    if (sky) {
      xp += c.apex * 14 + c.rings * 10;
      coins += c.apex * 10 + c.rings * 8;
    }
    const rams = min(c.knockouts, 5);
    xp += rams * 10;
    coins += rams * 5;
    const old = { ...career };
    career.races++;
    career.wins += Number(win);
    career.cups += Number(cup);
    career.meters += finish;
    career.distance = floor(career.meters / 1000);
    career.quacks += c.quacks;
    const badges = [];
    for (const [key, title, marks] of stepGoals)
      for (const [i, mark] of marks.entries()) {
        if (old[key] < mark && career[key] >= mark) {
          xp += 30 + i * 10;
          coins += 45 + i * 15;
          badges.push(title + ' ' + mark);
        }
      }
    career.xp += xp;
    const level = rankAt(career.xp);
    coins += 40 * (level - previousLevel);
    career.coins += coins;
    career.receipts = [id, ...career.receipts.slice(0, 49)];
    const unlocks = liveries.filter(([, c, n]) => n > previousLevel && n <= level).map(([name]) => name);
    lastPrize =
      (level > previousLevel ? 'LEVEL ' + level + '!  ·  ' : '') +
      '+' +
      xp +
      ' XP  ·  +' +
      coins +
      ' Münzen' +
      (sky ? '\n' + c.rings + '/6 Ringe · ' + c.apex + (gp ? '/3' : '/6') + ' Loop-Turbos' : '') +
      (badges.length ? '\nMeilenstein · ' + badges.join(' · ') : '') +
      (unlocks.length ? '\nNeuer Lack · ' + unlocks.join(' · ') : '');
    storeCareer();
    honor(level > previousLevel);
  }

  function validGhost(track, length) {
    return (
      Array.isArray(track) &&
      track.length <= length / 5 + 1 &&
      track.every(
        (row, i) =>
          Array.isArray(row) &&
          row.length === 3 &&
          row.every(Number.isInteger) &&
          row[0] >= 0 &&
          row[0] <= 1801000 &&
          (!i || row[0] > track[i - 1][0]) &&
          abs(row[1]) <= roadEdge * 100 &&
          integer(row[2], length === 5400 || length === 9000 ? 2400 : 840),
      )
    );
  }
  function skyFields(c) {
    return (
      abs(c.rack) <= 1 &&
      abs(c.yaw) <= 1.1 &&
      abs(c.spin) <= 4 &&
      [-1, 0, 1].includes(c.hitSide) &&
      [-1, 0, 1].includes(c.hitEnd) &&
      integer(c.hitKind, 2) &&
      integer(c.hitSeq, 9999) &&
      c.back >= 0 &&
      c.back <= 24000 &&
      integer(c.knockouts, 29999) &&
      integer(c.ramBy, 8) &&
      [-1, 0, 1].includes(c.ramSide) &&
      c.ramSpeed >= 0 &&
      c.ramSpeed <= 38 &&
      c.shove <= 0.941 &&
      c.ringOut <= 1.501 &&
      c.recover <= 1.401 &&
      c.ramFlash <= 1.481 &&
      integer(c.oily, 15) &&
      c.oilSlip <= 1.321 &&
      c.slipTime <= 0.801 &&
      (!c.ringOut || (c.ramSide !== 0 && c.ramBy !== 0 && !c.w)) &&
      c.hitDelta >= 0 &&
      c.hitDelta <= 150 &&
      c.hitPower >= 0 &&
      c.hitPower <= 1 &&
      c.scrape >= 0 &&
      c.scrape <= 1 &&
      panels.every((key) => c[key] >= 0 && c[key] <= 100) &&
      c.damage >= 0 &&
      c.damage <= 100 &&
      c.impact <= 0.35 &&
      c.service <= 1.25 &&
      [-1, 0, 1].includes(c.slide) &&
      c.hop <= hopTime &&
      c.r >= 0 &&
      c.r <= 1.8 &&
      integer(c.tier, 3) &&
      c.flare <= 0.56 &&
      integer(c.rings, 6) &&
      integer(c.apex, 6) &&
      c.pulse <= 2 &&
      c.halo <= 1.2 &&
      abs(c.loadLong) <= 12 &&
      abs(c.loadSide) <= 16 &&
      c.flight >= 0 &&
      c.flight <= 2.4 &&
      (c.flight === 0 || c.flight >= 0.95) &&
      c.j <= (c.flight || 1.64) + 0.001
    );
  }
  function checkedSave(value, account, online = false) {
    const s = value?.state;
    if (
      !s ||
      !uid(value.id) ||
      !validParts(value.parts) ||
      !integer(s.m, 6) ||
      !integer(s.a, 5) ||
      (s.m === 1 ? s.a > 2 : s.a !== (s.m === 0 ? 3 : s.m >= 5 ? s.m - 1 : s.m - 2)) ||
      !integer(s.starter, 9) ||
      !s.starter ||
      !Number.isFinite(s.t) ||
      s.t < (online ? -3 : 0) ||
      s.t > 1801 ||
      !Number.isFinite(s.end) ||
      s.end < 0 ||
      s.end > 1800 ||
      !Array.isArray(s.c) ||
      s.c.length < 1 ||
      s.c.length > 8 ||
      !validChaos(s.chaos, s.c.length) ||
      (s.chaos && value.recording !== null) ||
      !Array.isArray(s.p) ||
      s.p.length !== s.c.length ||
      !s.p.every((p) => integer(p, 45)) ||
      typeof s.done !== 'boolean'
    )
      return null;
    s.oil ??= [];
    s.rocket ??= null;
    s.rocketSeq ??= 0;
    s.rocketReady ??= 0;
    if (!validRoadEvents(s)) return null;
    const length = courseDistance(s.a);
    // Vor Island Rally gab es keine eigene Driftseite und keinen Anstellhüpfer.
    for (const c of s.c)
      if (c && typeof c === 'object') {
        for (const key of [
          'slide',
          'hop',
          'tier',
          'flare',
          'damage',
          'impact',
          'service',
          'rack',
          'yaw',
          'spin',
          'hitSide',
          'hitEnd',
          'hitPower',
          'hitKind',
          'hitSeq',
          'hitDelta',
          'back',
          'shove',
          'ramBy',
          'ramSide',
          'ramSpeed',
          'ringOut',
          'recover',
          'ramFlash',
          'knockouts',
          'slipTime',
          'oily',
          'oilSlip',
          'loadLong',
          'loadSide',
          'flight',
          'scrape',
        ])
          c[key] ??= 0;
      }
    for (const c of s.c)
      if (c && typeof c === 'object') {
        if (c.noseL === undefined && Number.isFinite(c.damage)) dentPanel(c, c.damage, c.hitSide, c.hitEnd);
        for (const key of panels) c[key] ??= 0;
      }
    // Alte Pro-Sicherungen haben noch keine Stunt-Zähler.
    if (s.a < 4)
      for (const c of s.c)
        if (c && typeof c === 'object') for (const key of ['rings', 'apex', 'pulse', 'halo']) c[key] ??= 0;
    if (s.done ? s.m !== 1 || s.a >= 2 : account.receipts.includes(value.id) || s.t >= s.end) return null;
    if (
      s.c.some(
        (c, i) =>
          !c ||
          c.i !== i ||
          !fields.every((k) => Number.isFinite(c[k]) && abs(c[k]) < 30000) ||
          c.d < -20 ||
          c.d > length ||
          !skyFields(c) ||
          abs(c.x) > roadEdge ||
          abs(c.axis) > 1 ||
          abs(c.dir) !== 1 ||
          abs(c.u) > 20 ||
          abs(c.vx) > roadEdge ||
          c.dash > dashTime ||
          c.v < 0 ||
          c.v > (s.a >= 4 ? loopMax : 70) ||
          ![c.e, c.reserve, c.used].every((n) => integer(n, 9)) ||
          !integer(c.quacks, 800) ||
          !integer(c.chain, 2) ||
          !integer(c.chainMove, 4) ||
          !integer(c.k, 255) ||
          ![-1, 0, 1].includes(c.path) ||
          timers.some((k) => c[k] < 0 || c[k] > 10),
      )
    )
      return null;
    if (value.recording !== null && !validGhost(value.recording, length)) return null;
    return {
      id: value.id,
      parts: value.parts.slice(),
      recording: value.recording,
      delta: Number.isFinite(value.delta) ? value.delta : null,
      state: {
        id: 0,
        a: s.a,
        sport: s.sport === true,
        chaos: s.chaos ?? null,
        oil: s.oil,
        rocket: s.rocket,
        rocketSeq: s.rocketSeq,
        rocketReady: s.rocketReady,
        drivers: validGrid(s.drivers, s.c.length)
          ? [s.drivers[0], ...Array(s.c.length - 1).fill(null)]
          : null,
        m: s.m,
        starter: s.starter,
        t: s.t,
        end: s.end,
        done: s.done,
        pause: false,
        p: s.p.slice(),
        c: s.c.map((c, i) => {
          const kart = { i };
          for (const key of fields) kart[key] = c[key];
          return kart;
        }),
      },
    };
  }
  // Nur der Gastgeber sichert die Physik. Gäste behalten ihren Platz über
  // den bestehenden Schlüssel im selben Tab. Beides bleibt aus der Exportdatei.
  const roomKey = 'coast4-online-v1',
    seatSeconds = 300,
    validTicket = (key) => typeof key === 'string' && /^[a-f0-9]{32}$/.test(key);
  let roomSave = null,
    keptInTab = true,
    roomReady = false;
  function checkedRoom(data) {
    if (
      !data ||
      typeof data.room !== 'string' ||
      !validCode.test(data.room) ||
      !uid(data.id) ||
      !integer(data.race) ||
      !integer(data.track, 5)
    )
      return null;
    if (data.host === false) {
      const rid = 'aban-nitro-v4-' + data.room;
      return validTicket(tickets[rid] || sessionStorage.getItem(rid)) ? data : null;
    }
    const s = data.state;
    if (
      data.host !== true ||
      !s ||
      s.done ||
      s.a !== data.track ||
      s.id !== data.race ||
      !integer(s.cap, 7) ||
      !Array.isArray(s.c) ||
      !validGrid(s.drivers, s.c.length) ||
      !Array.isArray(s.paints) ||
      s.paints.length !== 8 ||
      !s.paints.every(validPaint) ||
      !Array.isArray(data.seats) ||
      data.seats.length !== s.c.length ||
      !data.seats.every((seat, i) =>
        i && s.drivers[i]
          ? seat && validTicket(seat.key) && validHelmet(seat.helmet)
          : seat === null,
      ) ||
      !Array.isArray(data.scores) ||
      !data.scores.every(
        (entry) =>
          Array.isArray(entry) &&
          (entry[0] === 'host' || validTicket(entry[0])) &&
          validPilot(entry[1]?.name) &&
          integer(entry[1].score) &&
          integer(entry[1].rounds) &&
          integer(entry[1].wins),
      )
    )
      return null;
    const copy = checkedSave(
      { id: data.id, state: s, parts: zeroParts, recording: null },
      career,
      true,
    );
    if (!copy) return null;
    const state = { ...copy.state, id: s.id, drivers: s.drivers, cap: s.cap, paints: s.paints, pause: true };
    return { ...data, state };
  }
  function readRoom() {
    try {
      return checkedRoom(JSON.parse(sessionStorage.getItem(roomKey)));
    } catch {
      return null;
    }
  }
  function checkpointOnline() {
    if (!roomReady || !live || !peer || !ride || S.done || !room) return;
    roomSave = { host: !me, room, id: ride.id, race: S.id, track: S.a };
    if (!me) {
      roomSave.state = S;
      roomSave.seats = S.c.map((c, i) =>
        i && slots[i] ? { key: slots[i].key, helmet: slots[i].helmet } : null,
      );
      roomSave.scores = Array.from(season);
    }
    saveAt = S.t + 2;
    try {
      sessionStorage.setItem(roomKey, JSON.stringify(roomSave));
      keptInTab = true;
    } catch {
      keptInTab = false;
    }
  }
  function finishOnline() {
    if (roomSave?.room !== room) return;
    roomSave = null;
    try {
      sessionStorage.removeItem(roomKey);
    } catch {}
    $('resumeOnline').hidden = true;
  }
  function offerRoom(page) {
    const button = $('resumeOnline');
    button.hidden =
      !roomSave ||
      (page !== 'race' && page !== 'online') ||
      (!$('invited').hidden && codeField.value !== roomSave.room);
    $('phoneOnline').classList.toggle(
      'returning',
      (!button.hidden || !$('lobbyReturn').hidden) && !$('invited').hidden,
    );
    if (button.hidden) return;
    const s = roomSave;
    const label = s.host
      ? 'Gastgeber · ' + (max(0, s.state.c[0].d) / 1000).toFixed(1).replace('.', ',') + ' km'
      : 'Zurück ins Rennen';
    put('savedRoom', s.room + ' · ' + names[s.track] + ' · ' + label);
  }
  function showWaiting() {
    if (!live || !peer || me || !S.pause) return;
    const total = S.drivers.filter(Boolean).length;
    const count = peers.filter((c) => c?.open).length + 1;
    const status = 'Raum ' + room + ' · ' + count + '/' + total + ' online' +
      (keptInTab ? '' : ' · Speicher gesperrt');
    put('pauseTrack', status);
    if (!inspection.hidden) put('inspectTitle', status);
  }
  function restoreHost(data) {
    S = data.state;
    seq = max(seq, S.id);
    mode = S.m;
    $('mode').selectedIndex = mode;
    $('handling').value = S.sport ? 'sport' : 'kart';
    setupSteering();
    onlineBots.value = String(S.cap);
    if (S.c.length > 1 && !!S.chaos !== chaosEnabled) $('chaosSwitch').click();
    loadout(S.starter);
    season = new Map(data.scores);
    slots = data.seats.map((seat, i) =>
      seat
        ? {
            key: seat.key,
            name: S.drivers[i],
            paint: S.paints[i],
            helmet: seat.helmet,
            until: now() + seatSeconds,
          }
        : null,
    );
    peers = [];
    track();
    usePaint();
    beginRecord(false);
    activeParts = zeroParts;
    ride = { id: data.id };
    lastPrize = '';
    screen(true);
  }
  $('resumeOnline').onclick = () => {
    if (!roomSave || peer || live) return;
    const data = checkedRoom(roomSave);
    if (!data) {
      say('Dieser Online-Spielstand ist nicht mehr verfügbar.');
      return;
    }
    connect(data.host, data);
  };

  // Ein falscher Tipp darf weder den Raum schließen noch eine Fahrt beenden.
  const leaveDialog = $('leaveDialog');
  function requestExit() {
    if (bench) return finishBench(false);
    if (!roomReady) return exit();
    if (leaveDialog.open) return;
    reset();
    if (live && link) input();
    checkpointOnline();
    const host = !me;
    put('leaveRoom', 'RAUM ' + room);
    put('leaveTitle', host ? 'Raum schließen?' : 'Raum verlassen?');
    const hint = live
      ? host
        ? 'Alle werden getrennt. Öffne zuerst „Online fortsetzen“, damit deine Freunde wieder einsteigen können.'
        : 'Ein Bot fährt weiter. Du kannst im laufenden Rennen fünf Minuten lang im selben Tab zurückkehren.'
      : host
        ? 'Damit schließt du den Raum für alle Fahrer.'
        : 'Du verlässt den gemeinsamen Raum.';
    put('leaveHint', hint + (live && !keptInTab ? ' Speicher gesperrt. Diese Seite nicht neu laden.' : ''));
    put('confirmLeave', host ? (live ? 'Speichern und schließen' : 'Raum schließen') : 'Raum verlassen');
    if (leaveDialog.showModal) leaveDialog.showModal();
    else if (window.confirm(hint)) exit();
  }
  $('stayOnline').onclick = () => leaveDialog.close();
  $('confirmLeave').onclick = () => {
    leaveDialog.close();
    exit();
  };

  function resumeButton() {
    $('resume').hidden = $('saveHint').hidden = !saved;
    if (!saved) return;
    const s = saved.state;
    put(
      'resume',
      s.done
        ? 'Pokal fortsetzen · ' + names[s.a + 1]
        : 'Fortsetzen · ' +
            names[s.a] +
            ' · ' +
            (max(0, s.c[0].d) / 1000).toFixed(1).replace('.', ',') +
            ' km',
    );
  }
  function checkpoint() {
    if (peer) return checkpointOnline();
    if (!live || !ride || bench || S.t < 0 || S.done) return;
    const snapshot = { id: ride.id, state: S, recording, delta, parts: activeParts };
    saved = structuredClone(snapshot);
    saveAt = S.t + 6;
    writeLocal(raceKey, saved);
    resumeButton();
  }
  function finishRide() {
    const id = ride?.id;
    rewardRace();
    if (peer || !id) return;
    saved =
      S.m === 1 && S.a < 2
        ? structuredClone({ id, state: S, parts: activeParts, recording: null, delta: null })
        : null;
    writeLocal(raceKey, saved);
    resumeButton();
  }
  function resumeRace() {
    if (!saved || live || peer) return;
    const copy = checkedSave(saved, career);
    if (!copy) return;
    S = copy.state;
    if (!S.drivers) S.drivers = nameGrid(S.c.length);
    S.id = ++seq;
    mode = S.m;
    $('handling').value = S.sport ? 'sport' : 'kart';
    setupSteering();
    $('mode').selectedIndex = mode;
    loadout(S.starter);
    bots.value = String(S.c.length - 1);
    chooseBots();
    track();
    if (S.done) {
      start();
      return;
    }
    beginRecord(copy.recording !== null);
    recording = copy.recording?.slice() || null;
    delta = copy.delta;
    activeParts = copy.parts;
    ride = { id: copy.id };
    saveAt = S.t + 6;
    lastPrize = '';
    S.pause = true;
    screen(true);
  }
  $('resume').onclick = resumeRace;
  function createBackup() {
    const data = {
      format: 'CoastRush4-v1',
      career,
      saved,
      bests: [],
      ghosts: [],
      sportBests: [],
      sportGhosts: [],
      nickname: racerName,
      helmet,
      times: raceTimes(),
    };
    for (let i = 0; i < names.length; i++) {
      data.ghosts.push(readLocal('coast-v4-solo-' + i));
      data.bests.push(readLocal('coast4-solo-' + i));
      data.sportBests.push(readLocal('coast4-solo-sport-' + i));
      data.sportGhosts.push(readLocal('coast-v4-sport-' + i));
    }
    const url = URL.createObjectURL(new Blob([JSON.stringify(data)], { type: 'application/json' }));
    const link = document.createElement('a');
    link.download = 'Coast-Rush-4-Level-' + rankAt(career.xp) + '.json';
    link.href = url;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  }
  $('exportGame').onclick = createBackup;
  $('loadGame').onclick = () => $('pickSave').click();
  $('pickSave').onchange = async () => {
    pendingBackup = null;
    $('checkBackup').hidden = true;
    const file = $('pickSave').files[0];
    $('pickSave').value = '';
    if (!file) return;
    try {
      if (file.size > 1000000) throw Error();
      const data = JSON.parse(await file.text());
      const p = cleanProfile(data.career);
      if (data.format !== 'CoastRush4-v1' || !p) throw Error();
      const save = checkedSave(data.saved, p);
      if (data.saved && !save) throw Error();
      if (
        !Array.isArray(data.ghosts) ||
        ![4, 5, 6].includes(data.ghosts.length) ||
        !Array.isArray(data.bests) ||
        data.bests.length !== data.ghosts.length ||
        data.bests.some((v) => v !== null && (!Number.isFinite(v) || v <= 0 || v > 1801)) ||
        data.ghosts.some((g, i) => g !== null && !validGhost(g, courseDistance(i)))
      )
        throw Error();
      if (data.sportGhosts !== undefined || data.sportBests !== undefined) {
        if (
          !Array.isArray(data.sportGhosts) ||
          data.sportGhosts.length !== names.length ||
          !Array.isArray(data.sportBests) ||
          data.sportBests.length !== names.length ||
          data.sportBests.some((v) => v !== null && (!Number.isFinite(v) || v <= 0 || v > 1801)) ||
          data.sportGhosts.some((g, i) => g !== null && !validGhost(g, courseDistance(i)))
        )
          throw Error();
      }
      if (data.times !== undefined && !validTimes(data.times)) throw Error();
      if (data.nickname !== undefined && typeof data.nickname !== 'string') throw Error();
      pendingBackup = { p, save, data };
      put(
        'replaceNote',
        'Level ' +
          rankAt(p.xp) +
          ' · ' +
          p.coins +
          ' Münzen. Übernehmen ersetzt Spielstand und Solo-Bestfahrten sowie den Namen und die Rangliste, falls enthalten.',
      );
      $('checkBackup').hidden = false;
      $('checkBackup').scrollIntoView({ block: 'nearest' });
    } catch {
      put('storageInfo', 'Ungültige Sicherung. Dein Spielstand bleibt erhalten.');
    }
  };
  $('keepGame').onclick = () => {
    pendingBackup = null;
    $('checkBackup').hidden = true;
  };
  $('applyBackup').onclick = () => {
    if (!pendingBackup || live || peer) return;
    const { p, save, data } = pendingBackup;
    career = p;
    if (data.nickname !== undefined) {
      const name = nickname(data.nickname);
      storeDriver(validPilot(name) ? name : '', validHelmet(data.helmet) ? data.helmet : 0);
    }
    if (data.times !== undefined) writeLocal(boardKey, data.times);
    if (!$('recordsPanel').hidden) renderRecords();
    saved = save;
    for (let i = 0; i < names.length; i++) {
      writeLocal('coast-v4-solo-' + i, data.ghosts[i]);
      writeLocal('coast4-solo-' + i, data.bests[i]);
      if (data.sportGhosts) {
        writeLocal('coast4-solo-sport-' + i, data.sportBests[i]);
        writeLocal('coast-v4-sport-' + i, data.sportGhosts[i]);
      }
    }
    writeLocal(raceKey, saved);
    $('keepGame').click();
    usePaint();
    storeCareer();
    resumeButton();
    if (storageOK) put('storageInfo', 'Spielstand übernommen.');
  };

  saved = checkedSave(readLocal(raceKey), career);
  usePaint();
  refreshGarage();
  resumeButton();
  let last = now(),
    paintTime = -1;
  function frame() {
    const t = now(),
      raw = max(0, t - last),
      dt = min(raw, 0.15);
    last = t;

    if (live) {
      if (link) {
        if (!document.hidden && !S.pause && t - stamp > 12) {
          exit('Keine Antwort vom Gastgeber. Im selben Tab erneut beitreten.');
        } else {
          if (t - sent > (pendingAxis ? 1 / 60 : 0.06)) input();
          if (target) predict(dt);
        }
      } else if (!S.pause) {
        advancePhysics(t);
        if (live && S.c[0].w && S.c.every((c) => c.w || (!peers[c.i] && !(slots[c.i]?.until > t)))) {
          const until = now() + 0.004;
          for (let i = 0; i < 800 && live; i++) {
            tick(1 / 120);
            if ((i & 31) === 31 && now() > until) break;
          }
        }
        if (live && !bench && !crashTrial && S.t >= saveAt) checkpoint();
        if (live && peer && t - sent > 0.06) broadcast();
      }
    }
    soundFrame();
    extraSounds();
    motionSounds();
    adapt(raw);
    // Im Menü und bei Pause weniger häufig zeichnen, die Eingaben bleiben aktiv.
    if (
      !document.hidden &&
      inspection.hidden &&
      ((live && !S.pause) || t - paintTime >= (live ? 0.12 : 0.25))
    ) {
      paint();
      if (!live && !peer && !$('home').hidden) paintDuck(t);
      paintTime = t;
    }
    requestAnimationFrame(frame);
  }
  fennec.addEventListener('load', paintPreview);
  setupDriver();
  configureDrivers();
  roomSave = readRoom();
  tabLobby = readLobby();
  select();
  setupPhone();
  acceptInvite(location.hash || (includedRoom ? '#raum=' + includedRoom : ''));
  returnFromShare();
  frame();
})();
