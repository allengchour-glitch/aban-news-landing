// Test für bild_reel_netze.mjs (03.12.2026): node automation/lib/bild_reel_netze_test.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { stand, bildReelErlaubt, istBildReel, gesperrteZaehlen, MAX_ALTER_H } from './bild_reel_netze.mjs';

const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'bildnetze-'));
const jetzt = Date.parse('2026-12-03T12:00:00Z');
const schreibe = (name, d) => { const p = path.join(dir, name); fs.writeFileSync(p, typeof d === 'string' ? d : JSON.stringify(d)); return p; };
const iso = h => new Date(jetzt - h * 3600000).toISOString().replace(/\.\d+Z$/, 'Z');
let n = 0;
const t = (name, f) => { f(); n++; console.log('  ok   ' + name); };

// Stand: Instagram aus, frisch
const frisch = schreibe('frisch.json', { zeit: iso(1), lernen_gelesen: true, aus: ['instagram'], gruende: { instagram: 'x' } });
const st = stand(frisch, jetzt);
t('frischer Stand: ok, instagram aus', () => { assert.equal(st.ok, true); assert.deepEqual([...st.aus], ['instagram']); });
t('Bild-Reel auf Instagram: nicht erlaubt', () => assert.equal(bildReelErlaubt('bildreel-kleid-123456', 'instagram', st), false));
t('Bild-Reel auf TikTok und YouTube: erlaubt', () => { assert.equal(bildReelErlaubt('bildreel-kleid-123456', 'tiktok', st), true); assert.equal(bildReelErlaubt('bildreel-kleid-123456', 'youtube', st), true); });
t('CJ-Video-Reel: überall erlaubt, auch auf Instagram', () => { for (const netz of ['instagram', 'tiktok', 'youtube']) assert.equal(bildReelErlaubt('cjreel-CJYD189003201AZ', netz, st), true); });
t('Marken-Video und leere ID: erlaubt (nur «bildreel-» wird gefiltert)', () => { assert.equal(bildReelErlaubt('luxestyle-brand-1', 'instagram', st), true); assert.equal(bildReelErlaubt('', 'instagram', st), true); assert.equal(bildReelErlaubt(undefined, 'instagram', st), true); });
t('«bildreel» ohne Bindestrich-Präfix zählt nicht als Bild-Reel', () => { assert.equal(istBildReel('xbildreel-a'), false); assert.equal(istBildReel('bildreel-a'), true); });

// Fail-closed
t('Datei fehlt → fail-closed: Bild-Reel nirgends, Video-Reel überall', () => {
  const s = stand(path.join(dir, 'gibtsnicht.json'), jetzt);
  assert.equal(s.ok, false);
  assert.equal(bildReelErlaubt('bildreel-a', 'tiktok', s), false);
  assert.equal(bildReelErlaubt('cjreel-a', 'tiktok', s), true);
});
t('kaputtes JSON → fail-closed', () => assert.equal(stand(schreibe('kaputt.json', '{nicht json'), jetzt).ok, false));
t('ohne Zeit → fail-closed', () => assert.equal(stand(schreibe('ohnezeit.json', { lernen_gelesen: true, aus: [] }), jetzt).ok, false));
t(`älter als ${MAX_ALTER_H} h → fail-closed`, () => { const s = stand(schreibe('alt.json', { zeit: iso(MAX_ALTER_H + 1), lernen_gelesen: true, aus: [] }), jetzt); assert.equal(s.ok, false); assert.match(s.grund, /alt/); });
t(`genau ${MAX_ALTER_H} h alt ist noch gültig`, () => assert.equal(stand(schreibe('grenze.json', { zeit: iso(MAX_ALTER_H), lernen_gelesen: true, aus: [] }), jetzt).ok, true));
t('Lernstand nicht gelesen → fail-closed', () => assert.equal(stand(schreibe('ohnelernen.json', { zeit: iso(1), lernen_gelesen: false, aus: [] }), jetzt).ok, false));
t('leere aus-Liste: Bild-Reels überall erlaubt', () => { const s = stand(schreibe('leer.json', { zeit: iso(2), lernen_gelesen: true, aus: [] }), jetzt); for (const netz of ['instagram', 'tiktok', 'youtube']) assert.equal(bildReelErlaubt('bildreel-b', netz, s), true); });
t('aus kein Array → wie leer, kein Absturz', () => assert.equal(stand(schreibe('typ.json', { zeit: iso(2), lernen_gelesen: true, aus: 'instagram' }), jetzt).aus.size, 0));

// Zählen
t('gesperrteZaehlen zählt nur Bild-Reels auf gesperrten Netzen', () => {
  const z = [{ id: 'bildreel-a' }, { id: 'cjreel-b' }, { id: 'bildreel-c' }];
  assert.equal(gesperrteZaehlen(z, r => r.id, 'instagram', st), 2);
  assert.equal(gesperrteZaehlen(z, r => r.id, 'tiktok', st), 0);
});

fs.rmSync(dir, { recursive: true, force: true });
console.log(`bild_reel_netze_test: ${n}/${n} ok`);
