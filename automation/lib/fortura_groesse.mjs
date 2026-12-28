// Grösse einer Fortura-Zeile in lesbarer Form (28.12.2026) — Zwilling von fasnacht_anlegen.groesse (Python); der Selbsttest von fasnacht_anlegen.py vergleicht beide an 67 Schreibweisen aus dem Datenblatt.
// Quelle in dieser Reihenfolge: Artikeltitel («…, Grösse S-M»), Bez1DE, Bez2DE, GrösseDE. Das Feld GrösseDE ist bei Doppelgrössen abgeschnitten («S» statt «S-M», «48» statt «48-50»).
const B = '(?:X{0,3}S|M|X{0,4}L|[2-6]XL)';
const G = 'Gr(?:ö|oe)?(?:sse|\\.)\\s*';
const DOPPEL = new RegExp(`(?:${G}|(?<![A-Za-z/-]))(${B})\\s*[/-]\\s*(${B})(?![A-Za-z/-])`);
const ZAHLPAAR = /Gr(?:ö|oe)?(?:sse|\.)\s*(\d{2})\s*[/-]\s*(\d{2})(?!\d|\s*cm)/;
const EINZEL = new RegExp(`${G}(${B})(?![A-Za-z/-])`);

function paar(a, b, zeilen = []) {
  if (!/^\d+$/.test(a)) return `${a}/${b}`;
  const x = +a, y = +b;
  if (x >= 74 && x < y && y <= 190 && y - x <= 24 && x % 2 === 0 && y % 2 === 0) return `${a}–${b} cm`;                                             // Kindergrössen «80/92», «98/104»; Startnummern «101-150» nicht
  if (y <= 16) return `${a}–${b}${zeilen.some((z) => /Jahr|\bJ\b/.test(z)) ? ' Jahre' : ''}`;       // Kinderalter
  return y - x > 2 ? `${a}–${b}` : `${a}/${b}`;                                                       // Schuhspanne «39–42», Konfektion «40/42»
}

// Grösse, die mindestens zwei Zeilen gleich nennen; schlägt ein falsches Grössenfeld (XL mit Feld «S», 28.12.2026)
const EINIG = new RegExp(`${G}(${B}|\\d{2,3})(?![A-Za-z0-9]|\\s*[/-]\\s*(?:${B}|\\d))`);
function einig(zeilen) {
  const L = zeilen.map((b) => b.match(EINIG)?.[1]).filter(Boolean);
  return L.length >= 2 && new Set(L).size === 1 ? L[0] : '';
}

export function groesse(r) {
  let g = String(r['GrösseDE'] || '').trim();
  const zeilen = ['ArtikelTitelDE', 'Bez1DE', 'Bez2DE'].map((k) => String(r[k] || '').replace(/\bSMM\b/g, 'S/M'));
  for (const b of zeilen) {
    const d = b.match(DOPPEL) || b.match(ZAHLPAAR);
    if (d && (!g || [d[1], d[2], `${d[1]}/${d[2]}`, `${d[1]}-${d[2]}`].includes(g.replace(/\s/g, '')))) return paar(d[1], d[2], zeilen);
  }
  const e = einig(zeilen);
  if (e && g && e !== g.replace(/\s|cm/g, '')) g = e;
  if (!g) { const m = zeilen[0].match(/Gr(?:ö|oe)?(?:sse|\.)\s*(\d{2,3})\s*cm/); g = m ? `${m[1]} cm` : ''; }       // «Einhorn Kostüm aus Plüsch, Grösse 86 cm»
  if (!g) for (const b of zeilen) { const m = b.match(EINZEL); if (m) return m[1]; }
  const b2 = zeilen[2];
  if (!g) { const m = b2.match(/Gr(?:ö|oe)?(?:sse|\.)?\s*(\d{2,3}(?:\s*[/-]\s*\d{2,3})?)/); g = m ? m[1].replace(/ /g, '') : ''; }
  if (!g) { const m = b2.match(/(\d{1,2})\s*-\s*(\d{1,2})\s*J/); g = m ? `${m[1]}-${m[2]} Jahre` : ''; }
  if (/^one ?size$/i.test(g)) return 'Einheitsgrösse';
  g = g.replace(/(\d+)\s*bis\s*(\d+)\s*Jahre/g, '$1–$2 Jahre').replace(/(\d+)-(\d+) Jahre/g, '$1–$2 Jahre').replace(/^(\d{2,3})\s*cm$/, '$1 cm');
  if (/^\d{2,3}$/.test(g) && +g >= 74 && +g <= 190 && +g !== 75) g += ' cm';
  if (g === '75 cm' || g === '75') g = '76 cm';
  const k = g.match(/^(\d{1,4})\s*[/-]\s*(\d{1,4})(?:\s*cm)?$/);
  if (k) g = paar(k[1], k[2], zeilen);
  return g;
}

/** Steht diese Grösse schon im Titel? «S/M» = «S-M» = «S – M», «116 cm» = «116cm» = «116»; «S» trifft kein Wort mit s. */
export function stehtImTitel(titel, g) {
  const teile = String(g).replace(/\s*(?:cm|Jahre)$/, '').split(/[/–-]/).map((x) => x.trim().replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  return new RegExp(`(?<![A-Za-z0-9ÄÖÜäöü])${teile.join('\\s*(?:[/–-]|bis)\\s*')}(?![A-Za-z0-9ÄÖÜäöü])`, 'i').test(String(titel || ''));
}

if (import.meta.url === `file://${process.argv[1]}` && process.argv.includes('--selbsttest')) {
  const F = [
    [groesse({ 'GrösseDE': 'S', ArtikelTitelDE: 'Schlaghose schwarz, Grösse S-M ' }), 'S/M'], [groesse({ 'GrösseDE': 'S', Bez2DE: 'Overall Grösse SMM' }), 'S/M'],
    [groesse({ 'GrösseDE': '', Bez2DE: 'Bordeauxrot, Grösse XL' }), 'XL'], [groesse({ 'GrösseDE': '48', Bez2DE: 'weinrot, Grösse 48-50 Kleid' }), '48/50'],
    [groesse({ 'GrösseDE': '39-42', ArtikelTitelDE: 'Clownschuhe, Grösse 39-42 ' }), '39–42'], [groesse({ 'GrösseDE': 'one Size' }), 'Einheitsgrösse'],
    [groesse({ 'GrösseDE': '4 bis 6 Jahre' }), '4–6 Jahre'], [groesse({ 'GrösseDE': '104' }), '104 cm'], [groesse({ 'GrösseDE': '98/104' }), '98–104 cm'], [groesse({ 'GrösseDE': '40/42' }), '40/42'], [groesse({ 'GrösseDE': '86/92', ArtikelTitelDE: 'Pinguin, Grösse 86-92' }), '86–92 cm'], [groesse({ 'GrösseDE': '10-12', ArtikelTitelDE: 'Arztkittel, Grösse 10-12 Jahre' }), '10–12 Jahre'], [groesse({ 'GrösseDE': 'XXL', Bez2DE: 'Overall S/M' }), 'XXL'], [groesse({ Bez2DE: 'schwarz 120 cm' }), ''],
    [stehtImTitel('Hippie Bluse, Grösse S-M', 'S/M'), true], [stehtImTitel('Hippie Bluse Samt', 'S'), false], [stehtImTitel('Kostüm Pirat, Grösse 116 cm', '116 cm'), true],
    [stehtImTitel('Kostüm Pirat 5 bis 6 Jahre', '5–6 Jahre'), true], [stehtImTitel('Kostüm Pirat', 'M'), false], [stehtImTitel('Kostüm Pirat Gr. XL', 'L'), false],
  ];
  const f = F.filter(([a, b]) => a !== b);
  console.log(`FORTURA-GROESSE Selbsttest: ${f.length ? `${f.length} FEHLER ${JSON.stringify(f)}` : `${F.length}/${F.length} grün`}`);
  process.exit(f.length ? 1 : 0);
}

if (import.meta.url === `file://${process.argv[1]}` && process.argv.includes('--stdin')) {
  let t = '';
  for await (const c of process.stdin) t += c;
  process.stdout.write(JSON.stringify(JSON.parse(t).map(groesse)));
}
