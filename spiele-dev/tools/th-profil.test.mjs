/* th-profil.test.mjs — Profile mit eigenem Speicherstand (js/traumhaus-profil.js), ohne Browser.
 *   node spiele-dev/tools/th-profil.test.mjs
 */
import { createRequire } from 'node:module'
const P = createRequire(import.meta.url)('../../js/traumhaus-profil.js')
let ok = 0, rot = 0
function t(name, bed) { if (bed) ok++; else { rot++; console.log('ROT  ' + name) } }
function speicher(voll) { const m = new Map(); let n = 0
  return { get length() { return m.size }, key: (i) => [...m.keys()][i] ?? null, getItem: (k) => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => { if (voll && voll(k, ++n)) throw new Error('QuotaExceeded'); m.set(k, String(v)) }, removeItem: (k) => { m.delete(k) }, _m: m } }
const spiel = (geld, tag) => JSON.stringify({ gw: 20, walls: {}, geld, tag, zt: 1700000000000 })

/* 1 Erststart: vorhandener Stand gehoert «Spieler 1» */
let s = speicher(); s.setItem('th_save1', spiel(5140, 3)); s.setItem('th_streak', '4'); s.setItem('th_grafik', 'hoch'); s.setItem('fremd', 'x')
let pr = P.laden(s, 111)
t('Erststart legt Spieler 1 an', pr.aktiv === 'p1' && pr.liste.length === 1 && pr.liste[0].name === 'Spieler 1')
t('Erststart laesst den Stand liegen', s.getItem('th_save1') === spiel(5140, 3))
t('Stand von Spieler 1 lesbar', P.stand(s, 'p1').geld === 5140 && P.stand(s, 'p1').tag === 3)

/* 2 Neues Profil: beginnt leer, alter Stand im Lager, Geraete-Einstellung bleibt */
let r = P.neu(s, '  Mia  ', 222)
t('neues Profil ok', r.ok && r.id === 'p2')
t('neues Profil ist aktiv', P.laden(s).aktiv === 'p2')
t('neues Profil hat keinen Spielstand', s.getItem('th_save1') === null && s.getItem('th_streak') === null && P.stand(s, 'p2') === null)
t('alter Stand liegt im Lager', s.getItem('th_p:p1:th_save1') === spiel(5140, 3) && s.getItem('th_p:p1:th_streak') === '4')
t('Geraete-Einstellung bleibt', s.getItem('th_grafik') === 'hoch' && s.getItem('th_p:p1:th_grafik') === null)
t('fremde Schluessel unberuehrt', s.getItem('fremd') === 'x')
t('Stand des inaktiven Profils lesbar', P.stand(s, 'p1').geld === 5140)
t('Name wird gesaeubert', P.laden(s).liste[1].name === 'Mia')

/* 3 Mia spielt, Wechsel zurueck und wieder hin: nichts vermischt */
s.setItem('th_save1', spiel(900, 1)); s.setItem('th_rennen_best_ring', '61.5')
r = P.wechseln(s, 'p1')
t('Wechsel zurueck ok', r.ok && r.gewechselt && P.laden(s).aktiv === 'p1')
t('Spieler 1 hat seinen Stand wieder', s.getItem('th_save1') === spiel(5140, 3) && s.getItem('th_streak') === '4')
t('Mias Bestzeit ist nicht bei Spieler 1', s.getItem('th_rennen_best_ring') === null)
t('Mias Stand im Lager', s.getItem('th_p:p2:th_save1') === spiel(900, 1) && s.getItem('th_p:p2:th_rennen_best_ring') === '61.5')
t('kein Rest im Lager von Spieler 1', [...s._m.keys()].filter((k) => k.startsWith('th_p:p1:')).length === 0)
r = P.wechseln(s, 'p2')
t('Mia hat ihren Stand wieder', s.getItem('th_save1') === spiel(900, 1) && s.getItem('th_rennen_best_ring') === '61.5' && s.getItem('th_streak') === null)
t('Wechsel auf das aktive Profil aendert nichts', P.wechseln(s, 'p2').gewechselt === false && s.getItem('th_save1') === spiel(900, 1))
t('Wechsel auf unbekanntes Profil scheitert', P.wechseln(s, 'p9').ok === false && P.laden(s).aktiv === 'p2')

/* 4 Regeln: Name, Doppel, Hoechstzahl */
t('leerer Name abgelehnt', P.neu(s, '   ').ok === false)
t('doppelter Name abgelehnt', P.neu(s, 'mia').ok === false)
t('Sonderzeichen entfernt', P.sauber('<b>Leo&"\'</b>') === 'bLeo/b' && P.sauber('x'.repeat(40)).length === 14)
t('Umbenennen ok', P.umbenennen(s, 'p2', 'Mia M.').ok && P.laden(s).liste[1].name === 'Mia M.')
t('Umbenennen auf fremden Namen abgelehnt', P.umbenennen(s, 'p2', 'spieler 1').ok === false)
for (let i = 3; i <= 6; i++) P.neu(s, 'Kind ' + i)
t('sechs Profile', P.laden(s).liste.length === 6)
t('siebtes abgelehnt', P.neu(s, 'Zuviel').ok === false && P.laden(s).liste.length === 6)

/* 5 Loeschen: Stand weg, andere bleiben; aktives loeschen wechselt; letztes bleibt */
P.wechseln(s, 'p1')
r = P.loeschen(s, 'p2')
t('Loeschen ok', r.ok && !P.laden(s).liste.some((p) => p.id === 'p2'))
t('Stand des geloeschten Profils ist weg', [...s._m.keys()].filter((k) => k.startsWith('th_p:p2:')).length === 0)
t('Spieler 1 unberuehrt', s.getItem('th_save1') === spiel(5140, 3))
s.setItem('th_p:p3:th_save1', spiel(77, 9))
r = P.loeschen(s, 'p1')
t('aktives loeschen wechselt ins naechste', r.ok && P.laden(s).aktiv === 'p3' && s.getItem('th_save1') === spiel(77, 9))
t('Stand des geloeschten aktiven Profils ist weg', [...s._m.keys()].filter((k) => k.startsWith('th_p:p1:')).length === 0)
let e = speicher(); P.laden(e)
t('letztes Profil bleibt', P.loeschen(e, 'p1').ok === false && P.laden(e).liste.length === 1)

/* 6 Voller Speicher mitten im Wechsel: alles bleibt beim alten Profil */
let v = speicher(); v.setItem('th_save1', spiel(1, 1)); v.setItem('th_streak', '2'); P.laden(v)
const p = JSON.parse(v.getItem(P.KEY)); p.liste.push({ id: 'p2', name: 'B', neu: 0 }); v._m.set(P.KEY, JSON.stringify(p)); v._m.set('th_p:p2:th_save1', spiel(2, 2))
let bruch = speicher((k) => k === 'th_p:p1:th_streak'); for (const [k, w] of v._m) bruch._m.set(k, w)
r = P.wechseln(bruch, 'p2')
t('voller Speicher: Wechsel meldet Fehler', r.ok === false)
t('voller Speicher: aktives Profil unveraendert', JSON.parse(bruch.getItem(P.KEY)).aktiv === 'p1')
t('voller Speicher: Stand liegt wieder am Platz', bruch.getItem('th_save1') === spiel(1, 1) && bruch.getItem('th_streak') === '2')
t('voller Speicher: Zielstand bleibt im Lager', bruch.getItem('th_p:p2:th_save1') === spiel(2, 2))

/* 7 Kaputte Profildaten: neu aufsetzen statt abstuerzen */
let k = speicher(); k.setItem(P.KEY, '{kaputt'); k.setItem('th_save1', spiel(3, 3))
t('kaputte Profildaten: Spieler 1, Stand bleibt', P.laden(k).aktiv === 'p1' && k.getItem('th_save1') === spiel(3, 3))
k.setItem(P.KEY, JSON.stringify({ aktiv: 'x', liste: [{ id: 'p1; drop', name: 'a' }, { id: 'p4', name: '<i>' }] }))
t('fremde ids und Namen gefiltert', P.laden(k).liste.length === 1 && P.laden(k).aktiv === 'p4' && P.laden(k).liste[0].name === 'i')

console.log(`${ok} gruen, ${rot} rot`); process.exit(rot ? 1 : 0)
