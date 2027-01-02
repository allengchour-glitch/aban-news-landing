/* Gesten der wählbaren Anime-Figuren im echten Spiel: Hände über dem Kopf beim Jubeln, Hände zusammen beim Klatschen,
   ruhiger Stand mit den Füssen am Boden, Rückkehr in die Ruhe, Vorrang fürs Laufen, Tote bleiben liegen, Boy 2 ohne neue Bewegungen. Dazu ein Bilderbogen.
   PORT=8150 node spiele-dev/neon-flug/server.cjs &   LP_BASE=http://localhost:8150 node spiele-dev/lebenspfad/anime-gesten-qa.cjs [Paar 0-4] */
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const base = process.env.LP_BASE || 'http://localhost:8150', out = process.env.LP_OUT || '/tmp/lebenspfad-anime-gesten';
const PAARE = [['hero', 'warrior'], ['mage', 'ninja'], ['schoolgirl', 'girl'], ['boy', 'girl2'], ['boy', 'boy2']];

function messen(i) {
  const pw = __lp.world().pawns[i], u = pw.userData, B = {}, aus = {}, alle = Object.values(u.gacts);
  u.gscene.traverse(n => { if (n.isBone) B[n.name] = n; });
  const P = n => B[n].getWorldPosition(new THREE.Vector3()), stand = a => { alle.forEach(x => x.stop()); a.reset().setEffectiveWeight(1).setEffectiveTimeScale(1).play(); };
  const bei = (a, t) => { a.time = t; u.gmix.update(0); pw.updateMatrixWorld(true); };
  stand(u.gacts.idle); bei(u.gacts.idle, .1);
  // tiefste Hautstelle im Stand gegenüber dem Platz der Figur
  const v3 = new THREE.Vector3(); let haut = 9; u.gscene.traverse(m => { if (!m.isSkinnedMesh) return; m.skeleton.update(); const p = m.geometry.attributes.position; for (let k = 0; k < p.count; k += 2) { m.boneTransform(k, v3.fromBufferAttribute(p, k)); haut = Math.min(haut, v3.applyMatrix4(m.matrixWorld).y); } });
  const H = P('Head').y - Math.min(P('LeftFoot').y, P('RightFoot').y), boden = Math.min(P('LeftToeBase').y, P('RightToeBase').y), kopf = P('Head').y; aus.stand = {haut: +((haut - pw.position.y) / H).toFixed(3), ruhig: u.gacts.idle === u.geste('ruhe'), haende: +(Math.max(P('LeftHand').y, P('RightHand').y) - P('Hips').y).toFixed(2), auseinander: +(P('LeftHand').distanceTo(P('RightHand')) / H).toFixed(2)};
  for (const art of ['wurf', 'jubel', 'klatschen', 'wink', 'highfive', 'tanz', 'denken', 'staunen', 'stolz', 'faust', 'seufzen']) {
    const a = u.geste(art), d = a.getClip().duration, r = {dauer: +d.toFixed(2), ueberKopf: 0, rechtsHoch: 0, zusammen: 9, auseinander: 0, hoch: 0, tief: 9, kopfTief: 9, weg: 0, zahl: true}; stand(a); let v = null;
    for (let k = 0; k <= 24; k++) {
      bei(a, d * k / 24 * .999);
      const l = P('LeftHand'), h = P('RightHand'), c = P('Head'), t = Math.min(P('LeftToeBase').y, P('RightToeBase').y), ab = l.distanceTo(h) / H;
      if (Math.min(l.y, h.y) > c.y) r.ueberKopf++; if (h.y > P('RightArm').y) r.rechtsHoch++;
      r.zusammen = Math.min(r.zusammen, ab); r.auseinander = Math.max(r.auseinander, ab); r.hoch = Math.max(r.hoch, (t - boden) / H); r.tief = Math.min(r.tief, (t - boden) / H); r.kopfTief = Math.min(r.kopfTief, (c.y - kopf) / H);
      if (v) r.weg += (l.distanceTo(v[0]) + h.distanceTo(v[1]) + P('LeftFoot').distanceTo(v[2]) + P('RightFoot').distanceTo(v[3])) / H; v = [l, h, P('LeftFoot'), P('RightFoot')];
      r.zahl = r.zahl && [...l.toArray(), ...h.toArray(), ...c.toArray()].every(Number.isFinite);
    }
    for (const k of ['zusammen', 'auseinander', 'hoch', 'tief', 'kopfTief', 'weg']) r[k] = +r[k].toFixed(3);
    aus[art] = r; a.stop();
  }
  stand(u.gacts.idle); u.gcur = u.gacts.idle; return aus;
}

// Wer stirbt, bleibt liegen: mitten in der Trauer und auch, wenn gerade ein Tanz endet. Und wer tot ist, beginnt keine neue Geste.
async function liegen(i) {
  const pw = __lp.world().pawns[i], s = __lp.state().players[i], z = Math.PI / 2, aus = [];
  for (const [art, t] of [['trauer', 0], ['tanz', 3.55]]) {
    __lp.emote(i, art); pw.userData.emote.t = t; s.dead = true; pw.rotation.z = z; await new Promise(k => setTimeout(k, 900));
    const liegt = Math.abs(pw.rotation.z - z) < .01; __lp.emote(i, 'jubel'); aus.push(liegt && !pw.userData.emote); s.dead = false; pw.rotation.z = 0;
  }
  return aus;
}

function bild(arten) {
  const W = __lp.world(), B = 300, cv = document.createElement('canvas'), x = cv.getContext('2d'), g = new THREE.Vector2(), R = W.renderer; cv.width = B * arten.length; cv.height = B * 2; R.getSize(g);
  const cam = new THREE.PerspectiveCamera(30, g.x / g.y, .1, 400);
  [0, 1].forEach(i => {
    const pw = W.pawns[i], u = pw.userData; pw.visible = true;
    arten.forEach((art, k) => {
      const a = u.geste && u.geste(art) || u.gacts.idle; Object.values(u.gacts).forEach(y => y.stop()); a.reset().setEffectiveWeight(1).play(); a.time = a.getClip().duration * .45; u.gmix.update(0);
      const r = pw.rotation.y; cam.position.set(pw.position.x + Math.sin(r + .35) * 7.2, pw.position.y + 2.6, pw.position.z + Math.cos(r + .35) * 7.2); cam.lookAt(pw.position.x, pw.position.y + 1.35, pw.position.z); pw.updateMatrixWorld(true);
      R.render(W.scene, cam); const c = R.domElement, s = Math.min(c.width, c.height); x.drawImage(c, (c.width - s) / 2, (c.height - s) / 2, s, s, k * B, i * B, B, B);
      x.fillStyle = '#000a'; x.fillRect(k * B, i * B, 130, 24); x.fillStyle = '#fff'; x.font = '15px sans-serif'; x.fillText(art, k * B + 8, i * B + 17); a.stop();
    });
    u.gacts.idle.reset().play(); u.gcur = u.gacts.idle;
  });
  return cv.toDataURL('image/png').split(',')[1];
}

(async () => {
  fs.mkdirSync(out, {recursive: true}); const nur = process.argv[2], b = await chromium.launch({args: ['--no-sandbox', '--enable-unsafe-swiftshader']}); let rot = 0;
  for (const [nr, paar] of PAARE.entries()) {
    if (nur !== undefined && +nur !== nr) continue;
    const p = await (await b.newContext({viewport: {width: 640, height: 400}})).newPage(), fehler = []; p.on('pageerror', e => fehler.push(e.message));
    await p.addInitScript(([a, c]) => {
      localStorage.clear(); localStorage.setItem('lp_tut_seen', '1'); localStorage.setItem('lp_opt', JSON.stringify({music: false, sfx: false, graphics: 'light'}));
      localStorage.setItem('lp_char_rot', JSON.stringify({g: 'm', style: 0, skin: 0, hair: -1, pants: 0, cloth: -1, top: 0, meshy: a})); localStorage.setItem('lp_char_blau', JSON.stringify({g: 'f', style: 0, skin: 0, hair: -1, pants: 0, cloth: -1, top: 0, meshy: c}));
    }, paar);
    await p.goto(base + '/lebenspfad.html', {waitUntil: 'domcontentloaded'}); await p.waitForFunction(() => window.__lp); await p.evaluate(() => { [...document.querySelectorAll('#pselect button')].find(x => x.textContent.trim().startsWith('2')).click(); document.getElementById('startBtn').click(); }); // zu zweit, Robo hat immer sein eigenes Aussehen
    await p.waitForFunction(() => window.__lp && __lp.state() && __lp.world().pawns.length > 1 && __lp.world().pawns.slice(0, 2).every(w => w.userData.gmix), null, {timeout: 25000});
    for (const [i, id] of paar.entries()) {
      try {
        if (id === 'boy2') { assert.deepEqual(await p.evaluate(liegen, i), [true, true], id + ': tote Figur bleibt liegen'); await p.waitForTimeout(500); assert.equal(await p.evaluate(i => typeof __lp.world().pawns[i].userData.geste, i), 'undefined', 'Boy 2 bekommt keine neuen Bewegungen'); assert.equal(await p.evaluate(i => { __lp.emote(i, 'jubel'); const u = __lp.world().pawns[i].userData; return !u.gacts.geste && !!u.emote; }, i), true); console.log(`ok  ${id}: bleibt bei der alten Bewegung`); continue; }
        await p.waitForFunction(i => !!__lp.world().pawns[i].userData.geste, i, {timeout: 15000});
        const {stand, ...m} = await p.evaluate(messen, i), q = (t, w) => assert(w, `${id}: ${t} ${JSON.stringify(stand)} ${JSON.stringify(m)}`);
        q('Ruhe: ruhiger Stand statt Kampfstellung, Arme hängen, Füsse am Boden', stand.ruhig && stand.auseinander < .75 && Math.abs(stand.haut) < .04);
        for (const [art, r] of Object.entries(m)) { q(art + ' mit gültigen Zahlen', r.zahl); q(art + ' bewegt sich', r.weg > .1); q(art + ' Füsse nicht im Boden', r.tief > -.09); if (art !== 'faust') q(art + ' Füsse am Boden', r.tief < .08); }
        q('Jubel: beide Hände über dem Kopf', m.jubel.ueberKopf >= 8); q('Klatschen: Hände zusammen', m.klatschen.zusammen < .2 && m.klatschen.auseinander > m.klatschen.zusammen + .04);
        q('Winken: rechte Hand oben', m.wink.rechtsHoch >= 12); q('Einschlagen: rechte Hand oben', m.highfive.rechtsHoch >= 18); q('Überlegen: Hand oben am Kopf', m.denken.rechtsHoch >= 8); q('Freudensprung: vom Boden weg', m.faust.hoch > .15);
        // Echter Ablauf: Geste läuft, blendet zurück in die Ruhe; wer loslaufen muss, läuft.
        const lauf = await p.evaluate(i => { const u = __lp.world().pawns[i].userData; __lp.emote(i, 'klatschen'); return u.gcur === u.gacts.geste && u.emoteOnce === true; }, i); q('Geste startet', lauf);
        await p.waitForFunction(i => { const u = __lp.world().pawns[i].userData; return u.gcur === u.gacts.idle && !u.emoteOnce; }, i, {timeout: 12000});
        assert.deepEqual(await p.evaluate(liegen, i), [true, true], id + ': tote Figur bleibt liegen');
        q('Mischer bleibt aufgeräumt', await p.evaluate(i => (__lp.world().pawns[i].userData.gmix._listeners.finished || []).length, i) <= 1);
        console.log(`ok  ${id}: elf Gesten, Stand ${stand.haut}, Jubel ${m.jubel.ueberKopf}/25 Bilder über dem Kopf, Klatschen bis ${m.klatschen.zusammen} der Körperhöhe, Sprung ${m.faust.hoch}`);
      } catch (e) { rot++; console.log('ROT ' + id + ': ' + e.message.slice(0, 1200)); }
    }
    if (paar[1] !== 'boy2') fs.writeFileSync(path.join(out, `bogen${nr}.png`), Buffer.from(await p.evaluate(bild, ['ruhe', 'wurf', 'jubel', 'klatschen', 'wink', 'tanz']), 'base64'));
    if (fehler.length) { rot++; console.log('ROT JS-Fehler: ' + fehler.slice(0, 3).join(' | ')); } await p.context().close();
  }
  await b.close(); console.log(rot ? `${rot} rot` : 'alles grün'); process.exit(rot ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
