export const meta = {
  name: 'etiketten-uebersetzen',
  description: 'Lieferanten-Etiketten in deutsche Auswahlwerte übersetzen, unabhängig gegenlesen, hart prüfen (schreibt nur in den Arbeitsordner)',
  whenToUse: 'Wenn die Ampel «AUSWAHL-LAUF» übersprungene Artikel meldet. Ablauf: dropship/auswahl-etiketten-2812/LIESMICH.md. args: {ordner: "/abs/pfad", nrs: [2,3,4]} — höchstens 4 Stapel je Lauf.',
  phases: [{ title: 'Übersetzen' }, { title: 'Gegenlesen' }],
}
const A = (args && typeof args === 'object') ? args : {}
const V = String(A.ordner || ''), nrs = Array.isArray(A.nrs) ? A.nrs : []
if (!V.startsWith('/') || !nrs.length) return { fehler: 'args.ordner (absolut) und args.nrs (Liste) fehlen' }
const R = '/home/user/aban-news-landing/dropship/auswahl-etiketten-2812/REGELN.md'
const P = n => `ARBEIT=${V} python3 /home/user/aban-news-landing/automation/auswahl_etiketten.py pruefen ${n}`
const paar = (a, b) => ({ type: 'array', items: { type: 'object', properties: { nr: { type: 'integer' }, [b]: { type: 'string' } }, required: ['nr', b] } })
const T = { type: 'object', properties: { artikel: { type: 'integer' }, sauber: { type: 'boolean' }, marken: paar('nr', 'marke'), ausgelassen: paar('nr', 'grund'), unsicher: { type: 'array', items: { type: 'string' } } }, required: ['artikel', 'sauber', 'marken', 'ausgelassen', 'unsicher'] }
const G = { type: 'object', properties: { geprueft: { type: 'integer' }, sauber: { type: 'boolean' }, korrekturen: { type: 'array', items: { type: 'object', properties: { nr: { type: 'integer' }, original: { type: 'string' }, vorher: { type: 'string' }, nachher: { type: 'string' }, warum: { type: 'string' } }, required: ['nr', 'original', 'vorher', 'nachher'] } }, marken: paar('nr', 'marke') }, required: ['geprueft', 'sauber', 'korrekturen', 'marken'] }
const out = await pipeline(nrs,
  n => agent(`Du übersetzt Auswahlwerte für einen Schweizer Onlineshop. Lies zuerst ${R} ganz, dann ${V}/stapel_${n}.json (grosse Datei: in Teilen lesen, alles lesen).
Übersetze JEDEN Artikel selbst, mit Blick auf Titel und Lieferantennamen — kein Übersetzungsprogramm, keine Wort-für-Wort-Ersetzung per Skript. Schreibe das Ergebnis nach ${V}/fertig_${n}.json (am einfachsten in Teilen von etwa 40 Artikeln als ${V}/teil_${n}_1.json, _2 … und am Schluss mit einem kurzen Python-Befehl zusammenfügen).
Danach: ${P(n)} — beheben, bis 0 Beanstandungen. Ändere das Prüfprogramm, die Regeln und die Stapel nicht und schreibe sonst nirgends hin; nichts im Shop, nichts im Git.
Gib zurück: Anzahl Artikel, ob die Prüfung sauber ist, Markenfälle, ausgelassene Artikel mit Grund und höchstens 15 Werte, bei denen du unsicher warst.`, { label: `übersetzen ${n}`, phase: 'Übersetzen', schema: T, effort: 'medium' }),
  (r, n) => r && agent(`Du bist die unabhängige Gegenleserin. Eine andere Person hat Lieferanten-Etiketten in deutsche Auswahlwerte übersetzt. Dein Auftrag: Fehler finden, nicht bestätigen.
Lies ${R}, dann ${V}/stapel_${n}.json (Original) und ${V}/fertig_${n}.json (Übersetzung) vollständig und vergleiche Wert für Wert; am besten lässt du dir je Artikel Titel, Lieferantenname, Original und Übersetzung nebeneinander ausgeben.
Achte besonders auf: falsche Einheiten (32G Speicher ist kein Gramm, 18M bei Babykleidern sind Monate); falscher Farbton oder wörtlich übersetzte Farbnamen; Werte, die am Artikel vorbeigehen (was ist das Produkt wirklich?); verlorene oder veränderte Masse, Mengen, Lieferumfänge; vertauschte Reihenfolge; Restenglisch; unverständliche oder geschraubte Wörter; Unterschiede zwischen zwei Werten, die in der Übersetzung verschwinden (Passform, Kapazität, Gerätemodell); fremde Marken ohne Eintrag in «marke»; erfundene Bedeutungen bei sinnlosen Werten (dann «Motiv 1» usw.).
Korrigiere direkt in ${V}/fertig_${n}.json (per Python, Datei bleibt gültiges JSON) und lass danach ${P(n)} laufen, bis 0 Beanstandungen. Ändere sonst nichts, nichts im Shop, nichts im Git.
Gib zurück: Anzahl geprüfter Artikel, ob sauber, alle deine Korrekturen (Original, vorher, nachher, warum in wenigen Worten) und Markenfälle, die fehlten.`, { label: `gegenlesen ${n}`, phase: 'Gegenlesen', schema: G, effort: 'medium' }).then(g => ({ n, uebersetzer: r, gegenleser: g })))
return out.filter(Boolean)
