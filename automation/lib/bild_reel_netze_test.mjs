// Test für bild_reel_netze.mjs (03.12.2026): node automation/lib/bild_reel_netze_test.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { stand, bildReelErlaubt, istBildReel, gesperrteZaehlen, MAX_ALTER_H, zielNetze, ersatzEntscheid, ersatzHeute, ersatzMerken, zuerichTag, ERSATZ_MAX_TAG } from './bild_reel_netze.mjs';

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

// ── 16.12.2026: Facebook getrennt + Ersatz-Regel (Gegenproben a–d) ──
const neu = schreibe('neu.json', { zeit: iso(1), lernen_gelesen: true, kanaele: ['tiktok', 'youtube', 'instagram', 'facebook'], aus: ['instagram', 'youtube'], ersatz: ['youtube', 'instagram'] });
const sn = stand(neu, jetzt);
t('(a) Facebook-Freigabe bei Instagram-Sperre: Bild-Reel auf facebook erlaubt, auf instagram nicht', () => {
  assert.equal(sn.getrennt, true);
  assert.equal(bildReelErlaubt('bildreel-kleid-1', 'facebook', sn), true);
  assert.equal(bildReelErlaubt('bildreel-kleid-1', 'instagram', sn), false);
  assert.deepEqual(zielNetze('bildreel-kleid-1', 'instagram', sn), ['facebook']);   // → Metricool-Post NUR mit Netz facebook
  assert.deepEqual(zielNetze('cjreel-abc', 'instagram', sn), ['instagram', 'facebook']);   // Video-Reels unverändert auf beiden
});
t('(a) alte Stand-Datei ohne «kanaele»: Facebook folgt Instagram (rückwärtskompatibel, gesperrt)', () => {
  assert.equal(st.getrennt, false);
  assert.equal(bildReelErlaubt('bildreel-kleid-1', 'facebook', st), false);
  assert.deepEqual(zielNetze('bildreel-kleid-1', 'instagram', st), []);
});
t('(b) ohne Datei keine Bild-Reels — auch nicht auf Facebook, auch kein Ersatz', () => {
  const s0 = stand(path.join(dir, 'weg.json'), jetzt);
  assert.deepEqual(zielNetze('bildreel-a', 'instagram', s0, new Set(['instagram', 'facebook'])), []);
  assert.equal(ersatzEntscheid({ netz: 'youtube', st: s0, videoVorrat: 0, tag: '2026-12-16', datei: path.join(dir, 'e0.tsv') }).ok, false);
  assert.equal(bildReelErlaubt('bildreel-a', 'facebook', s0), false);
});
t('(c) Ersatz nur bei leerem Video-Vorrat', () => {
  const ed = path.join(dir, 'e1.tsv');
  assert.equal(ersatzEntscheid({ netz: 'youtube', st: sn, videoVorrat: 1, tag: '2026-12-16', datei: ed }).ok, false);
  assert.equal(ersatzEntscheid({ netz: 'youtube', st: sn, videoVorrat: undefined, tag: '2026-12-16', datei: ed }).ok, false);   // unbekannt ≠ leer
  const e = ersatzEntscheid({ netz: 'youtube', st: sn, videoVorrat: 0, tag: '2026-12-16', datei: ed });
  assert.equal(e.ok, true); assert.match(e.grund, /Ersatz: kein Video im Vorrat/);
  assert.deepEqual(zielNetze('bildreel-a', 'youtube', sn, new Set(['youtube'])), ['youtube']);
  assert.deepEqual(zielNetze('bildreel-a', 'youtube', sn), []);   // ohne freien Ersatz gesperrt
});
t(`(c) Ersatz höchstens ${ERSATZ_MAX_TAG}/Tag je Kanal, nächster Tag wieder frei, anderer Kanal unabhängig`, () => {
  const ed = path.join(dir, 'e2.tsv');
  ersatzMerken('youtube', 'bildreel-a', '2026-12-16', 'kein Video im Vorrat', ed);
  assert.equal(ersatzHeute('youtube', '2026-12-16', ed), 1);
  assert.equal(ersatzEntscheid({ netz: 'youtube', st: sn, videoVorrat: 0, tag: '2026-12-16', datei: ed }).ok, false);
  assert.equal(ersatzEntscheid({ netz: 'youtube', st: sn, videoVorrat: 0, tag: '2026-12-17', datei: ed }).ok, true);
  assert.equal(ersatzEntscheid({ netz: 'instagram', st: sn, videoVorrat: 0, tag: '2026-12-16', datei: ed }).ok, true);
  assert.match(fs.readFileSync(ed, 'utf8'), /^2026-12-16\tyoutube\tbildreel-a\t\S+\tkein Video im Vorrat\n$/);
});
t('(c) kein Ersatz auf regulär erlaubtem Kanal oder ohne Ersatz-Eintrag (Bild < 0,3 × Video)', () => {
  const ed = path.join(dir, 'e3.tsv');
  assert.equal(ersatzEntscheid({ netz: 'facebook', st: sn, videoVorrat: 0, tag: '2026-12-16', datei: ed }).ok, false);
  const sx = stand(schreibe('ohneersatz.json', { zeit: iso(1), lernen_gelesen: true, kanaele: ['tiktok', 'youtube', 'instagram', 'facebook'], aus: ['youtube'], ersatz: [] }), jetzt);
  assert.equal(ersatzEntscheid({ netz: 'youtube', st: sx, videoVorrat: 0, tag: '2026-12-16', datei: ed }).ok, false);
  assert.equal(stand(frisch, jetzt).ersatz.size, 0);   // alte Datei ohne «ersatz» → kein Ersatz
});
t('(d) kein Doppelpost: dasselbe Bild-Reel/Produkt nach FB-only nicht nochmals per Ersatz auf Instagram', () => {
  // Nachbau der Poster-Auswahl: _basis = ready && Medium nicht im Ledger (post_guard.seen), dann zielNetze; nach dem Post mark(url).
  const ledger = new Set();
  const rows = [{ id: 'bildreel-kleid-1', status: 'ready', url: 'https://x/social/reels/bildreel-kleid-1.mp4' }];
  const wahl = frei => rows.filter(r => r.status === 'ready' && !ledger.has(r.url) && zielNetze(r.id, 'instagram', sn, frei).length);
  assert.equal(wahl(new Set()).length, 1);
  assert.deepEqual(zielNetze(rows[0].id, 'instagram', sn, new Set()), ['facebook']);
  ledger.add(rows[0].url); rows[0].status = 'posted-facebook';   // Poster: mark(url) + Status
  assert.equal(wahl(new Set(['instagram'])).length, 0, 'Instagram-Ersatz darf dasselbe Medium nicht nochmals nehmen');
  // auch wenn die Zeile fälschlich wieder ready stünde: das Medien-Ledger sperrt
  rows[0].status = 'ready';
  assert.equal(wahl(new Set(['instagram'])).length, 0);
});
t('zuerichTag: Mitternacht Zürich (23:30 UTC = nächster Tag)', () => {
  assert.equal(zuerichTag(Date.parse('2026-12-16T23:30:00Z')), '2026-12-17');
  assert.equal(zuerichTag(Date.parse('2026-12-16T22:59:00Z')), '2026-12-16');
});

fs.rmSync(dir, { recursive: true, force: true });
console.log(`bild_reel_netze_test: ${n}/${n} ok`);
