/**
 * musik_ab.mjs — Musik-A/B auf TikTok (15.12.2026, Musik-Workflow Schritt 5).
 *
 * Zuteilung: SHA-256 über «<warengruppe>|<produkt-id>» → erstes Byte gerade = A, ungerade = B.
 *   A = eigene Musik (eingebrannter Ton des Reels), B = Trendton auf TikTok (TT_TREND, lib/tt_trend.mjs).
 *   Produkt-ID = Reel-ID ohne «cjreel-»/«bildreel-». Andere Reels (montage-…, Marken-Videos) bekommen KEINE Gruppe.
 *   Warengruppe = Spalte 4 von social/_musik_verlauf.txt (Thema des Reel-Motors, je Reel einmal geschrieben → stabil).
 * Spalte 9 von social/_musik_verlauf.txt = «ab:A|B». Zeilen ohne Spalte 9 (vor dem 15.12.) bekommen beim Lesen dieselbe
 * Rechnung — das Ergebnis ist identisch, weil die Regel deterministisch ist.
 * Python-Zwilling: automation/musik_ab.py (gleiche Rechnung, Selbsttest vergleicht beide). Auswertung: tools/musik_ab_auswertung.py
 *
 *   node automation/lib/musik_ab.mjs --selbsttest
 *   node automation/lib/musik_ab.mjs --gruppe <warengruppe> <reel-id>
 */
import crypto from 'node:crypto';
import fs from 'node:fs';

export function produktId(reelId) {
  const m = /^(?:cjreel|bildreel)-(.+)$/.exec(String(reelId || '').trim());
  return m ? m[1].trim() : null;
}

export function abGruppe(warengruppe, reelId) {
  const pid = produktId(reelId);
  if (!pid) return null;
  const wg = String(warengruppe || '').trim().toLowerCase() || 'allgemein';
  const h = crypto.createHash('sha256').update(`${wg}|${pid}`, 'utf8').digest();
  return (h[0] & 1) ? 'B' : 'A';
}

/** Gruppe einer Verlaufszeile (Felder): Spalte 9 «ab:X» gewinnt, sonst gerechnet. */
export function abAusFeldern(f) {
  const m = /^ab:([AB])$/.exec(String(f[8] || '').trim());
  return m ? m[1] : abGruppe(f[3], f[4]);
}

/** Spalte 9 an eine Verlaufszeile (ohne \n) hängen: nur wenn es noch keine Spalte 9 gibt; fehlende Spalte 8 bleibt leer. */
export function mitAbSpalte(zeile, gruppe) {
  if (!gruppe) return zeile;
  const f = zeile.split('\t');
  if (f.length >= 9) return zeile;                // Spalte 9 existiert → nichts verschieben, nichts überschreiben
  while (f.length < 8) f.push('');
  f.push(`ab:${gruppe}`);
  return f.join('\t');
}

/** Gruppe eines Reels laut Verlauf (letzte Zeile mit dieser Reel-ID). null = keine Zeile / keine Produkt-ID. */
export function gruppeAusVerlauf(pfad, reelId) {
  let treffer = null;
  try {
    for (const z of fs.readFileSync(pfad, 'utf8').split('\n')) {
      const f = z.split('\t');
      if (f.length >= 5 && f[4].trim() === String(reelId).trim()) treffer = f;
    }
  } catch { return null; }
  return treffer ? abAusFeldern(treffer) : null;
}

export function selbsttest() {
  const fehler = [];
  const t = (n, soll, ist) => { if (JSON.stringify(soll) !== JSON.stringify(ist)) fehler.push(`${n}: erwartet ${JSON.stringify(soll)}, gemessen ${JSON.stringify(ist)}`); };
  t('produktId cj', '1772796977965707264', produktId('cjreel-1772796977965707264'));
  t('produktId bild', 'ring-x-1', produktId('bildreel-ring-x-1'));
  t('produktId montage', null, produktId('montage-2026-12-01'));
  t('montage ohne Gruppe', null, abGruppe('mode', 'montage-x'));
  t('deterministisch', abGruppe('mode', 'cjreel-1'), abGruppe('MODE ', 'cjreel-1'));
  t('leere Warengruppe = allgemein', abGruppe('allgemein', 'cjreel-9'), abGruppe('', 'cjreel-9'));
  // feste Vektoren (gleich im Python-Zwilling)
  t('Vektor 1', 'B', abGruppe('home', 'cjreel-1772796977965707264'));
  t('Vektor 3', 'A', abGruppe('beauty', 'bildreel-augencreme-ringe-und-feuchtigkeit-261504'));
  t('Vektor 2', 'B', abGruppe('mode', 'cjreel-1723221132863610880'));
  // Balance über 2000 synthetische IDs: 45–55 %
  let b = 0; for (let i = 0; i < 2000; i++) if (abGruppe('gadget', `cjreel-${i}`) === 'B') b++;
  if (b < 900 || b > 1100) fehler.push(`Balance: ${b}/2000 B`);
  // Spalte 9
  t('7 Spalten → 9', 'a\tb\tc\td\tcjreel-1\tstimme:nein\tanteil\t\tab:A', mitAbSpalte('a\tb\tc\td\tcjreel-1\tstimme:nein\tanteil', 'A'));
  t('8 Spalten → 9', 'a\tb\tc\td\te\tf\tg\tquelle:bild\tab:B', mitAbSpalte('a\tb\tc\td\te\tf\tg\tquelle:bild', 'B'));
  t('9 Spalten bleiben', 'a\tb\tc\td\te\tf\tg\th\tx', mitAbSpalte('a\tb\tc\td\te\tf\tg\th\tx', 'B'));
  t('ohne Gruppe unverändert', 'a\tb', mitAbSpalte('a\tb', null));
  t('Spalte 9 gewinnt', 'B', abAusFeldern(['t', 'm', '0', 'home', 'cjreel-1772796977965707264', '', '', '', 'ab:B']));
  t('ohne Spalte 9 gerechnet', 'B', abAusFeldern(['t', 'm', '0', 'home', 'cjreel-1772796977965707264', '', '']));
  t('Spalte 9 A gewinnt', 'A', abAusFeldern(['t', 'm', '0', 'home', 'cjreel-1772796977965707264', '', '', '', 'ab:A']));
  // gruppeAusVerlauf: letzte Zeile der Reel-ID; fehlende Datei/ID = null
  const tmp = `/tmp/_musik_ab_test_${process.pid}.txt`;
  fs.writeFileSync(tmp, 'z\tm\t0\thome\tcjreel-1772796977965707264\tstimme:nein\tanteil\n'
    + 'z\tm\t0\tmode\tcjreel-7\tstimme:nein\tanteil\t\tab:A\nkaputt\n');
  t('Verlauf gerechnet', 'B', gruppeAusVerlauf(tmp, 'cjreel-1772796977965707264'));
  t('Verlauf Spalte 9', 'A', gruppeAusVerlauf(tmp, 'cjreel-7'));
  t('Verlauf ohne Zeile', null, gruppeAusVerlauf(tmp, 'cjreel-unbekannt'));
  t('Verlauf ohne Datei', null, gruppeAusVerlauf(tmp + '.fehlt', 'cjreel-7'));
  try { fs.unlinkSync(tmp); } catch {}
  return fehler;
}

if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split('/').pop())) {
  if (process.argv.includes('--selbsttest')) {
    const f = selbsttest();
    console.log(f.length ? `musik_ab.mjs Selbsttest ROT:\n  ${f.join('\n  ')}` : 'musik_ab.mjs Selbsttest grün (21 Prüfungen)');
    process.exit(f.length ? 1 : 0);
  }
  const i = process.argv.indexOf('--gruppe');
  if (i > 0) { console.log(abGruppe(process.argv[i + 1], process.argv[i + 2]) || '-'); process.exit(0); }
  if (process.argv.includes('--viele')) {   // für den Python-Vergleich: stdin «wg\tid» je Zeile → Gruppe je Zeile
    const ein = fs.readFileSync(0, 'utf8').split('\n').filter(Boolean);
    console.log(ein.map(z => { const [w, id] = z.split('\t'); return abGruppe(w, id) || '-'; }).join('\n'));
  }
}
