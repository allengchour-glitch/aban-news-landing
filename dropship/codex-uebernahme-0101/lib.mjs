/**
 * Regeln für die Übernahme von Codex-Textentwürfen (Titel und SEO-Felder).
 * Reine Rechnung, kein Netz — darum ohne Shopify testbar.
 *
 * ENTSCHEID 1.1.2027: Von Codex' Entwürfen werden NUR `titel`, `seo_titel` und `seo_text`
 * übernommen. `kopf` und `punkte` bleiben liegen: sie behaupten Passform und Sitz
 * («Der Kragen sitzt dicht am Hals»), was sich aus den Shop-Daten nicht belegen lässt,
 * und sie sind mit rund 150 Zeichen ohnehin zu kurz für `prosaPruefen` (verlangt 450).
 */

// Stoff- und Eigenschaftswörter, die ein Titel nur nennen darf, wenn eine Quelle sie nennt.
export const BEHAUPTUNG = /\b(echtleder|leder|wildleder|veloursleder|leinen|seide|kaschmir|merino|wolle|baumwolle|daunen|samt|satin|edelstahl|sterling|silber|gold|platin|titan|bambus|marmor|porzellan|kristall|pelz|fell|wasserdicht\w*|wasserfest\w*|waterproof|bluetooth|wlan|akkubetrieb\w*|medizinisch\w*|antibakteriell\w*|bio|biologisch)\b/gi;

// Was die Lieferzeit im SEO-Text behaupten darf, hängt am Lager.
export const CH_LAGER = /\b(ch-lager|schweizer-lager|fortura|printful|pod|print-on-demand)\b/i;

export function textAus(html = '') {
  return String(html ?? '').replace(/<[^>]*>/g, ' ').replace(/&[a-z]+;/gi, ' ').replace(/\s+/g, ' ').trim();
}

/** Alles, was als Beleg für eine Titel-Behauptung zählt. Der alte Titel zählt mit: er stand schon live. */
export function quellen({ title = '', descriptionHtml = '', tags = [], optionen = [] } = {}) {
  return [title, textAus(descriptionHtml), (tags || []).join(' '), (optionen || []).flatMap(o => [o?.name, ...(o?.values || [])]).join(' ')]
    .join(' ').toLowerCase();
}

/** Nennt jede Behauptung im neuen Titel, die in den Quellen fehlt. */
export function unbelegt(titelNeu, produkt) {
  const quelle = quellen(produkt), offen = [];
  for (const m of String(titelNeu ?? '').matchAll(BEHAUPTUNG)) {
    const wort = m[0].toLowerCase(), stamm = wort.slice(0, Math.min(wort.length, 6));
    if (!quelle.includes(stamm)) offen.push(m[0]);
  }
  return [...new Set(offen)];
}

/** Mechanische Prüfung eines Entwurfs gegen den echten Produktstand. Gibt die Gründe zurück, warum er NICHT gesetzt wird. */
export function pruefe(entwurf = {}, produkt = null, { verboten = null, maxTitel = 60, maxText = 155 } = {}) {
  const g = [];
  if (!produkt) return { ok: false, gruende: ['Produkt nicht gefunden'] };
  if (produkt.status !== 'ACTIVE') g.push(`Produkt ist ${produkt.status}`);
  const titel = String(entwurf.titel || '').trim();
  const sTitel = String(entwurf.seo_titel || '').trim();
  const sText = String(entwurf.seo_text || '').trim();
  if (titel.length < 8) g.push('Titel fehlt oder ist zu kurz');
  if (!sTitel) g.push('SEO-Titel fehlt');
  if (!sText) g.push('SEO-Text fehlt');
  if (sTitel.length > maxTitel) g.push(`SEO-Titel ${sTitel.length} Zeichen (höchstens ${maxTitel})`);
  if (sText.length > maxText) g.push(`SEO-Text ${sText.length} Zeichen (höchstens ${maxText})`);
  const alles = [titel, sTitel, sText].join(' ');
  if (/ß/.test(alles)) g.push('ß statt ss');
  if (/[一-鿿]/.test(alles)) g.push('chinesische Zeichen');
  if (verboten) { const v = alles.match(verboten); if (v) g.push(`verbotenes Wort: ${v[0]}`); }
  const offen = unbelegt(titel, produkt).concat(unbelegt(sTitel, produkt));
  if (offen.length) g.push(`Behauptung ohne Beleg im Titel: ${[...new Set(offen)].join(', ')}`);
  // Lieferzeit: «10–20 Werktage» gilt nur für Direktversand. Liegt die Ware im Schweizer Lager
  // oder wird sie gedruckt, ist die Angabe falsch.
  if (/\b10\s*[–-]\s*20\s*Werktage/i.test(sText) && CH_LAGER.test((produkt.tags || []).join(' '))) {
    g.push('Lieferzeit 10–20 Werktage, aber das Produkt liegt im Schweizer Lager oder wird gedruckt');
  }
  return { ok: g.length === 0, gruende: g };
}

/** Was tatsächlich geschrieben würde — leer, wenn der Shop schon so steht. */
/**
 * Shopify speichert einen SEO-Titel, der dem Produkttitel gleicht, als LEER und gibt ihn als
 * `null` zurück. Ohne diese Normalform meldet das Rücklesen ewig «weicht ab», obwohl alles steht.
 * Gemessen 1.1.2027 an 20 Modeartikeln; steht auch im Projektgedächtnis vom 17.11.2026.
 */
export function seoTitelStand(produkt = {}) {
  const gesetzt = produkt.seo?.title || '';
  return gesetzt || String(produkt.title ?? '');
}

export function aenderung(entwurf = {}, produkt = {}) {
  const felder = {};
  const seoTitelAlt = seoTitelStand(produkt);
  const seoTextAlt = produkt.seo?.description || '';
  if (String(entwurf.titel).trim() !== produkt.title) felder.title = String(entwurf.titel).trim();
  const sT = String(entwurf.seo_titel).trim(), sB = String(entwurf.seo_text).trim();
  // ProductInput.seo ERSETZT: beide Felder immer zusammen senden, sonst löscht Shopify das andere.
  if (sT !== seoTitelAlt || sB !== seoTextAlt) felder.seo = { title: sT, description: sB };
  return felder;
}

// ---------------------------------------------------------------------------
// Zweites Codex-Paket (`dropship/codex-auftrag-2812`): andere Form derselben Arbeit.
// Es kennt nur `id` (kein handle), fast nie `seo_titel`, dafür `auswahl_neu`, `melden`,
// `hauptbild` und `bild_weg`. Hier wird ausschliesslich der Textteil übernommen.
// Markennamen im Titel («für Apple Watch») lässt die Prüfung NICHT durch: sie sind bei Zubehör
// zwar üblich, aber Google wertet sie ohne Originalware als falsche Marke. Solche Zeilen werden
// abgelehnt und im Protokoll genannt — 17 von 4 431 (Stand 1.1.2027).
// ---------------------------------------------------------------------------

/**
 * Bringt eine Zeile aus beiden Paketen auf dieselbe Form.
 * `seoTitelBauen` ist die erprobte Funktion aus automation/lib/seo_titel.mjs (wird übergeben,
 * damit diese Datei ohne Netz und ohne weitere Abhängigkeit testbar bleibt).
 * Zeilen ohne Titel (reine Bild- oder Meldezeilen) werden übersprungen, nicht abgelehnt.
 */
export function normalisiere(zeile = {}, seoTitelBauen = null) {
  const titel = String(zeile.titel ?? '').trim();
  if (!titel) return { ueberspringen: true, grund: 'keine Textzeile (nur Bild oder Meldung)' };
  let sTitel = String(zeile.seo_titel ?? '').trim();
  if (!sTitel && seoTitelBauen) sTitel = seoTitelBauen(titel).title || '';
  return {
    ueberspringen: false,
    id: zeile.id ? String(zeile.id) : '',
    handle: zeile.handle || '',
    titel,
    seo_titel: sTitel,
    seo_text: String(zeile.seo_text ?? '').trim(),
    melden: zeile.melden || [],
  };
}
