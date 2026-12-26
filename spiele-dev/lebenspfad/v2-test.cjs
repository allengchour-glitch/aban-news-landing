'use strict';
/* Lebenspfad v2 — kopflose Prüfung der v2-Änderungen (Profi-Robo, Meta-Stufe,
   Online-Eigenmarkierung) plus Verdrahtung und der reparierten path-qa-Suite.
   Läuft ohne Browser: node spiele-dev/lebenspfad/v2-test.cjs */
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const root = path.resolve(__dirname, '../..');
const html = fs.readFileSync(path.join(root, 'lebenspfad.html'), 'utf8');

let gut = 0, schlecht = 0;
function ok(cond, name) { if (cond) { gut++; } else { schlecht++; console.log('ROT:', name); } }
function abschnitt(name) { console.log('—', name); }
function extract(von, bis) {
  const a = html.indexOf(von), b = html.indexOf(bis, a);
  if (a < 0 || b < 0) throw new Error('Extraktion fehlt: ' + von);
  return html.slice(a, b);
}

// ---------- 1. Verdrahtung im HTML ----------
abschnitt('Verdrahtung');
ok(html.includes('if(OPT.botProfi===undefined)OPT.botProfi=false;'), 'OPT-Default botProfi=false');
ok(html.includes('id="botProfiRow"') && html.includes('id="botProfiChk"'), 'Startbildschirm: Profi-Zeile + Checkbox vorhanden');
ok(html.includes('bpc.checked=!!OPT.botProfi'), 'Profi-Checkbox wird aus OPT initialisiert');
ok(html.includes('if(!NET.on)G.botProfi=!!OPT.botProfi;'), 'begin(): lokale Robo-Stärke aus OPT');
ok(html.includes('g0.botProfi=!!init.botProfi;'), 'beginNet(): Robo-Stärke aus dem Host-Init');
ok((html.match(/botProfi:!!OPT\.botProfi/g) || []).length === 2, 'netLaunch: Init trägt botProfi (Gast + Host selbst)');
ok(html.includes('Robo-Stärke') && html.includes('G.botProfi=v;OPT.botProfi=v;'), 'Pausen-Menü: Robo-Stärke-Umschalter');
ok(html.includes('fx:o.fx,r:o.r||0'), 'Ereignis-Optionen tragen fx + Risiko für die Bot-Bewertung');
ok(html.includes('gut:(k===Q.c)?1:0'), 'Quiz-Optionen markieren die richtige Antwort (nur Bot-Bewertung)');
ok(html.includes('jobMult:j.mult'), 'Berufswahl trägt den Einkommens-Faktor für die Bot-Bewertung');
ok(html.includes('var FORK_BFX={'), 'Weggabel-Profile FORK_BFX vorhanden');
ok(html.includes('fx:(FORK_BFX[fk.at]||{}).a') && html.includes('fx:(FORK_BFX[fk.at]||{}).b'), 'Gabel-Karte hängt die Profile an beide Optionen');
ok(html.includes('var selfRing='), 'Online-Eigenring definiert');
ok(html.includes('selfRing.position.set(_selfPw.position.x'), 'Eigenring folgt der eigenen Figur in updTurnMarker');
ok(html.includes('NET.on&&i===NET.my?'), 'HUD-Karte markiert den eigenen Spieler mit DU');
ok(html.includes('function lpRank()') && html.includes('Stufe "+rk.stufe+"'), 'Meta-Stufe wird auf dem Startbildschirm angezeigt');
const botRegion = extract('function botEval(', '// ⏰ AFK-Watchdog');
ok(!botRegion.includes('srand('), 'Bot-Bewertung verbraucht keinen Lockstep-Zufall (srand)');

// ---------- 2. botEval: Einheiten ----------
abschnitt('botEval Einheiten');
function evalCtx(goal) {
  const ctx = { console, G: { goal, players: [] }, Math };
  ctx.window = ctx; vm.createContext(ctx);
  vm.runInContext(extract('function botEval(', 'function updBot('), ctx);
  return ctx;
}
{
  const ctx = evalCtx({ k: 'geld', n: 30 });
  const p = { geld: 20, glueck: 10, wissen: 5, freunde: 5 };
  ok(ctx.botEval({ gut: 1 }, p) === 1000, 'Quiz richtig = 1000');
  ok(ctx.botEval({ gut: 0 }, p) === -1000, 'Quiz falsch = -1000');
  ok(ctx.botEval({ hidden: 1, gut: 1 }, p) === null, 'Versteckte Option wird nicht bewertet');
  ok(ctx.botEval({ l: 'Weiter' }, p) === 0, 'Option ohne fx ist neutral (0)');
  ok(ctx.botEval({ fx: { geld: 6 } }, p) > ctx.botEval({ fx: { geld: -5 } }, p), 'Geld-Gewinn schlägt Geld-Verlust');
  ok(ctx.botEval({ fx: { glueck: 9 }, r: 0.25 }, p) < ctx.botEval({ fx: { glueck: 3 } }, p), 'Todesrisiko 25 % verliert gegen sichere +3 Glück');
  ok(ctx.botEval({ fx: { geld: -10, glueck: 6 } }, { geld: 2, glueck: 10, wissen: 5, freunde: 5 })
     < ctx.botEval({ fx: { glueck: 2 } }, { geld: 2, glueck: 10, wissen: 5, freunde: 5 }), 'Kauf ohne Deckung (Pleite-Umwandlung) wird gemieden');
  ok(ctx.botEval({ fx: { glueck: -2 }, jobMult: 1.6 }, p) > ctx.botEval({ fx: { glueck: 3 }, jobMult: 0.7 }, p), 'Beruf: Manager (x1.6) schlägt Künstler (x0.7) trotz -2 Glück');
  const ctxW = evalCtx({ k: 'wissen', n: 22 });
  ok(ctxW.botEval({ fx: { wissen: 3 } }, p) > ctxW.botEval({ fx: { geld: 3 } }, p), 'Rundenziel-Wert zählt mehr: Wissen-Ziel -> Wissen schlägt gleich viel Geld');
}

// ---------- 3. updBot: Integration mit Stubs ----------
abschnitt('updBot Integration');
{
  const picks = [];
  const ctx = {
    console, Math, running: true,
    NET: { on: false, host: false },
    G: { turn: 0, phase: 'idle', botProfi: true, goal: { k: 'geld', n: 30 },
         players: [{ bot: true, dead: false, done: false, geld: 20, glueck: 10, wissen: 5, freunde: 5, tile: 0 }] },
    sendPick(k) { picks.push(k); }, emote() {}, chatAdd() {}, rollCore() {}, netSend() {},
  };
  ctx.window = ctx; vm.createContext(ctx);
  vm.runInContext(botRegion, ctx);
  function Zug(opts) {
    picks.length = 0; ctx.window._cardOpts = opts; ctx._botT = 0;
    ctx.updBot(1.7); return picks[0];
  }
  ok(Zug([{ fx: { geld: -5 } }, { fx: { geld: 6 } }, { fx: { glueck: 2 } }]) === 1, 'Profi wählt die beste Geld-Option');
  ok(Zug([{ gut: 0 }, { gut: 1 }, { gut: 0 }]) === 1, 'Profi beantwortet das Quiz richtig');
  ok(Zug([{ fx: { glueck: 9 }, r: 0.25 }, { fx: { glueck: 3 } }]) === 1, 'Profi meidet das Todesrisiko');
  ok(Zug([{ hidden: 1, gut: 1 }, { fx: { geld: 1 } }]) === 1, 'Profi überspringt versteckte Optionen');
  ok(Zug([{ fx: { wissen: 6, geld: 2 } }, { fx: { glueck: 3, freunde: 2, geld: -1 } }]) === 0, 'Profi nimmt den Studium-Weg an der Gabel (Profilwerte)');
  ctx.G.botProfi = false;
  const gesehen = new Set();
  for (let i = 0; i < 40; i++) gesehen.add(Zug([{ fx: { geld: 6 } }, { fx: { geld: -5 } }]));
  ok(gesehen.has(0) && gesehen.has(1), 'Normal-Modus bleibt zufällig (beide Optionen kommen vor)');
}

// ---------- 4. Messung: Profi gegen Zufall über alle echten Ereignis-Karten ----------
abschnitt('Messung Ereignis-Karten');
{
  const evCtx = { window: {} }; vm.createContext(evCtx);
  const evStart = html.indexOf('window.LP_EVENTS=');
  const evEnd = html.indexOf('</script>', evStart);
  vm.runInContext(html.slice(evStart, evEnd), evCtx);
  const EV = evCtx.window.LP_EVENTS, EV18 = evCtx.window.LP_EVENTS18 || [];
  let karten = 0, profiSum = 0, zufallSum = 0, profiRisiko = 0, zufallRisiko = 0, risikoKarten = 0;
  const p = { geld: 20, glueck: 10, wissen: 5, freunde: 5 };
  for (let ziel = 0; ziel < 4; ziel++) {
    const ctx = evalCtx([{ k: 'geld', n: 30 }, { k: 'glueck', n: 25 }, { k: 'wissen', n: 22 }, { k: 'freunde', n: 22 }][ziel]);
    for (let ch = 0; ch < 8; ch++) {
      const pool = (EV[ch] || []).concat(EV18[ch] || []);
      for (const ev of pool) {
        const werte = ev.o.map(o => ctx.botEval({ fx: o.fx, r: o.r || 0 }, p));
        const best = Math.max(...werte), mittel = werte.reduce((a, b) => a + b, 0) / werte.length;
        profiSum += best; zufallSum += mittel; karten++;
        const bestIdx = werte.indexOf(best);
        if ((ev.o[bestIdx].r || 0) > 0) profiRisiko++;
        zufallRisiko += ev.o.filter(o => (o.r || 0) > 0).length / ev.o.length;
        if (ev.o.some(o => (o.r || 0) > 0)) risikoKarten++;
      }
    }
  }
  console.log(`  Karten ausgewertet: ${karten} · Profi-Summe ${profiSum.toFixed(1)} · Zufalls-Summe ${zufallSum.toFixed(1)} · Profi-Risikowahlen ${profiRisiko} · Zufall erwartet ${zufallRisiko.toFixed(1)} · Karten mit Risiko-Option: ${risikoKarten}`);
  ok(karten > 500, 'Mehr als 500 echte Ereignis-Karten ausgewertet');
  ok(profiSum > zufallSum * 1.25, 'Profi erzielt im Mittel >25 % mehr Nutzen als Zufallswahl');
  ok(profiRisiko < zufallRisiko * 0.35, 'Profi wählt Todesrisiko-Optionen >65 % seltener als Zufall');
}

// ---------- 5. Meta-Stufe ----------
abschnitt('lpRank');
{
  const ctx = { console, LPSTATS: { games: 0 } }; vm.createContext(ctx);
  vm.runInContext(extract('var LP_RANKS=', 'function renderStartStats('), ctx);
  let r = ctx.lpRank();
  ok(r.stufe === 1 && r.next && r.fehlt === 1, '0 Spiele: Stufe 1, nächstes Ziel 1 Spiel entfernt');
  ctx.LPSTATS.games = 4; r = ctx.lpRank();
  ok(r.stufe === 4 && r.next && r.fehlt === 2, '4 Spiele: Stufe 4, noch 2 bis Stufe 5');
  ctx.LPSTATS.games = 9; r = ctx.lpRank();
  ok(r.stufe === 6 && r.next === null, '9 Spiele: höchste Stufe 6, kein nächstes Ziel');
  ctx.LPSTATS.games = 40; r = ctx.lpRank();
  ok(r.stufe === 6, '40 Spiele: bleibt Stufe 6 (kein Überlauf)');
}

// ---------- 6. Gabel-Profile ----------
abschnitt('FORK_BFX');
{
  const m = /var FORK_BFX=(\{[^;]*\});/.exec(html);
  ok(!!m, 'FORK_BFX-Literal gefunden');
  const bfx = vm.runInContext('(' + m[1] + ')', vm.createContext({}));
  ok([6, 39, 93, 129].every(k => bfx[k] && bfx[k].a && bfx[k].b), 'Alle 4 Gabeln (Felder 6/39/93/129) haben a- und b-Profile');
  const erlaubt = ['geld', 'glueck', 'wissen', 'freunde'];
  ok(Object.values(bfx).every(v => [v.a, v.b].every(o => Object.keys(o).every(k => erlaubt.includes(k)))), 'Profile nutzen nur die 4 echten Werte');
}

// ---------- 7. path-qa (reparierte Fixture) bleibt grün ----------
abschnitt('path-qa');
{
  let out = '', code = 0;
  try { out = execFileSync(process.execPath, [path.join(__dirname, 'path-qa.cjs')], { encoding: 'utf8' }); }
  catch (e) { code = e.status || 1; out = String(e.stdout || ''); }
  const bericht = JSON.parse(out.slice(out.indexOf('{')));
  ok(code === 0 && bericht.pass === true && bericht.checks === 13, 'path-qa: 13/13 grün, logische Signatur unverändert');
}

// ---------- 8. FREEZE-Abgleich ----------
abschnitt('FREEZE');
{
  const crypto = require('node:crypto');
  const freeze = fs.readFileSync(path.join(__dirname, 'FREEZE-FIGUR.sha256'), 'utf8');
  const zeile = freeze.split('\n').find(z => z.endsWith('  lebenspfad.html'));
  const ist = crypto.createHash('sha256').update(fs.readFileSync(path.join(root, 'lebenspfad.html'))).digest('hex');
  ok(!!zeile && zeile.startsWith(ist), 'FREEZE-FIGUR.sha256: Hash von lebenspfad.html ist aktuell');
}

console.log(`\nErgebnis: ${gut} gut, ${schlecht} schlecht`);
process.exit(schlecht ? 1 : 0);
