/**
 * CJ-Wache, reine Logik: vergleicht Bestand und Einkaufspreis bei CJ mit dem Shop.
 * Kein Netz, keine Uhr, keine Umgebung: alles kommt als Argument herein (Test: automation/cj_wache_test.mjs).
 *
 * SKU-Formen im Shop (GEMESSEN 26.12.2026 an 184 Produkten): «CJ-CJYD188109102BY» und «CJJX257816201AZ» = Ausführungsnummer,
 * «CJ-2609060811021611800» und «CJ-2E1F8D37-00A2-…» = Produktnummer (pid) von CJ.
 */
export const VORGABE = Object.freeze({ kurs: 0.824, teurerProzent: 8, teurerUsd: 0.5, margeMin: 2 });

const UUID = /^[0-9A-F]{8}(-[0-9A-F]{4}){3}-[0-9A-F]{12}$/i;
export const istCj = (sku) => /^CJ/i.test(String(sku || '').trim());
export const cjNummer = (sku) => String(sku || '').trim().replace(/^CJ-(?=CJ|\d|[0-9A-F]{8}-)/i, '');
export const istPid = (s) => /^\d{12,}$/.test(s) || UUID.test(s);
/** Abfrageweg für ein Produkt: Produktnummer direkt, sonst über die erste Ausführungsnummer. */
export function abfrageWeg(varianten) {
  const v = (varianten || []).find((x) => istCj(x.sku));
  if (!v) return null;
  const s = cjNummer(v.sku);
  return istPid(s) ? `product/query?pid=${encodeURIComponent(s)}` : `product/query?variantSku=${encodeURIComponent(s)}`;
}

/** Bestand je vid aus getInventoryByPid. Unlesbar oder nicht genannt = unbekannt (fehlt in der Map), NICHT 0. */
export function bestandJeVid(daten) {
  const m = new Map();
  for (const x of daten?.variantInventories || []) {
    const zeilen = Array.isArray(x.inventory) ? x.inventory : [];
    const zahlen = zeilen.map((z) => Number(z.totalInventory ?? z.totalInventoryNum)).filter(Number.isFinite);
    if (x.vid && zahlen.length) m.set(String(x.vid), zahlen.reduce((a, b) => a + b, 0));
  }
  return m;
}

/** CJ-Ausführung zu einer Shop-Ausführung. Einzelprodukt mit Produktnummer statt Ausführung: alle CJ-Ausführungen zusammen («ungenau»). */
export function passende(variante, cjVarianten, einzige) {
  const s = cjNummer(variante.sku).toLowerCase();
  const treffer = cjVarianten.find((x) => String(x.variantSku || '').toLowerCase() === s || String(x.vid || '').toLowerCase() === s);
  if (treffer) return { liste: [treffer], ungenau: false };
  if (einzige && cjVarianten.length) return { liste: cjVarianten, ungenau: cjVarianten.length > 1 };
  return null;
}

/**
 * Preisbasis klein halten: ein Shopify-Metafeld fasst höchstens 131 072 Byte (GEMESSEN 26.12.2026: der erste Lauf mit 4 819 Ausführungen brauchte 152 385).
 * Gespeichert wird je Produkt {Preis: 'kurz kurz …'}. «kurz» sind die letzten fünf Zeichen der Ausführungsnummer zur Basis 36.
 */
export const kurz = (id) => Number(String(id).split('/').pop()).toString(36).slice(-5);
export function packen(preise) { const m = {}; for (const [k, p] of Object.entries(preise || {})) m[p] = m[p] ? `${m[p]} ${k}` : k; return m; }
export function auspacken(p) { const m = {}; for (const [preis, liste] of Object.entries(p || {})) for (const k of String(liste).split(' ')) if (k) m[k] = Number(preis); return m; }

const rund = (x) => Math.round(x * 100) / 100;
const usd = (x) => { const m = String(x ?? '').match(/\d+(?:\.\d+)?/); return m ? Number(m[0]) : null; };

/**
 * Ein Produkt prüfen.
 * @param {{handle:string,varianten:{id:string,sku:string,titel:string,vk:number,ek:number|null,kaufbar:boolean}[]}} produkt
 * @param {{gefunden:boolean,status?:string,varianten?:object[]}} cj   Antwort von product/query (gefunden=false: CJ kennt das Produkt nicht mehr)
 * @param {Map<string,number>} bestand  je vid; leer = unbekannt
 * @param {{p?:Record<string,string>}|undefined} alt  Preise vom letzten Lauf, gepackt
 */
export function pruefe(produkt, cj, bestand, alt, opt = {}) {
  const o = { ...VORGABE, ...opt }, befunde = [], preise = {}, frueher = auspacken(alt?.p);
  const kaufbar = produkt.varianten.filter((v) => v.kaufbar && istCj(v.sku));
  if (!kaufbar.length) return { befunde, preise };
  if (!cj.gefunden) return { befunde: [{ art: 'weg', wieviele: kaufbar.length, von: kaufbar.length }], preise };
  const weg = [], leer = [], teurer = [], marge = [];
  for (const v of kaufbar) {
    const t = passende(v, cj.varianten || [], kaufbar.length === 1);
    if (!t) { weg.push(v.titel); continue; }
    const p = t.liste.map((x) => usd(x.variantSellPrice)).filter((x) => x > 0);
    const jetzt = p.length ? Math.min(...p) : null;
    const lager = t.liste.map((x) => bestand.get(String(x.vid))).filter((x) => x !== undefined);
    if (lager.length === t.liste.length && lager.every((x) => x <= 0)) leer.push(v.titel);
    if (jetzt === null) continue;
    const key = kurz(v.id), vorher = frueher[key];
    preise[key] = jetzt;
    const mehr = vorher === undefined ? 0 : jetzt - vorher;
    if (mehr >= o.teurerUsd && mehr / vorher * 100 >= o.teurerProzent) teurer.push({ titel: v.titel, von: vorher, auf: jetzt });
    if (v.ek > 0) { const bleibt = rund(v.vk - v.ek - Math.max(0, mehr) * o.kurs); if (bleibt < o.margeMin) marge.push({ titel: v.titel, bleibt }); }
  }
  const n = kaufbar.length;
  if (weg.length) befunde.push({ art: 'weg', wieviele: weg.length, von: n, titel: weg.slice(0, 5) });
  if (leer.length) befunde.push({ art: leer.length === n ? 'ausverkauft' : 'teilweise', wieviele: leer.length, von: n, titel: leer.slice(0, 5) });
  if (teurer.length) befunde.push({ art: 'teurer', wieviele: teurer.length, von: n, titel: teurer.slice(0, 5) });
  if (marge.length) befunde.push({ art: 'marge', wieviele: marge.length, von: n, titel: marge.slice(0, 5) });
  return { befunde, preise };
}

/** Wird der Stand trotzdem zu gross, fällt die Preisbasis der unwichtigsten Produkte weg (hinten in der Liste: am wenigsten besucht). Befunde bleiben. */
export function einpassen(stand, grenze = 125000) {
  let gekuerzt = 0; const reihe = Object.keys(stand.produkte), gross = () => new TextEncoder().encode(JSON.stringify(stand)).length;
  for (let zuviel = gross() - grenze; zuviel > 0 && reihe.length; zuviel = gross() - grenze) while (zuviel > 0 && reihe.length) {
    const p = stand.produkte[reihe.pop()]; if (!p.p) continue;
    zuviel -= JSON.stringify(p.p).length; delete p.p; gekuerzt++;
  }
  return gekuerzt;
}

export const schwere = (b) => ({ ausverkauft: 0, weg: 1, marge: 2, teurer: 3, teilweise: 4 }[b.art] ?? 5);

/** Neuer Stand. Nicht gelesene Produkte behalten ihren alten Preis, damit eine Störung keine Preisbasis löscht. */
export function neuerStand(alt, ergebnisse, am) {
  const produkte = {};
  for (const e of ergebnisse) {
    const a = alt?.produkte?.[e.handle];
    if (e.fehler) { if (a) produkte[e.handle] = a; continue; }
    produkte[e.handle] = { p: packen(e.preise), ...(e.befunde.length ? { b: e.befunde, seit: a?.b?.length ? a.seit : am } : {}) };
  }
  const liste = ergebnisse.filter((e) => !e.fehler && e.befunde.length)
    .map((e) => ({ handle: e.handle, warum: e.warum, seit: produkte[e.handle].seit, befunde: e.befunde }))
    .sort((x, y) => Math.min(...x.befunde.map(schwere)) - Math.min(...y.befunde.map(schwere)) || x.handle.localeCompare(y.handle));
  return { v: 1, am, geprueft: ergebnisse.filter((e) => !e.fehler).length, nichtLesbar: ergebnisse.filter((e) => e.fehler).map((e) => e.handle), befunde: liste, produkte };
}
