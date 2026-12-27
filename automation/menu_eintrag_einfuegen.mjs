#!/usr/bin/env node
/**
 * Fügt einer Collection im Hauptmenü einen Eintrag hinzu — ohne das übrige Menü zu verändern.
 *
 * WARUM SO VORSICHTIG: `menuUpdate` ERSETZT den ganzen Baum. Ein Eintrag, den die Eingabe vergisst, ist danach weg
 * (404 im Menü, Kundinnen sehen eine Kategorie weniger). Darum: 1) altes Menü als Datei sichern, 2) Eingabe AUS dem gelesenen Baum
 * bauen (nichts von Hand), 3) nach dem Schreiben den Baum neu lesen und gegen den alten vergleichen — alles ausser dem neuen
 * Eintrag muss gleich sein, sonst ist das Ergebnis ein Fehler und die Sicherungsdatei zeigt den alten Stand.
 *
 * Übersetzungen: menuUpdate kann sie verwerfen (gemessen 12.11.2026). Darum vorher alle lesen, nachher vergleichen, fehlende wieder eintragen.
 * TITEL_FR trägt den französischen Namen des neuen Eintrags ein.
 *
 * Trockenlauf ist Vorgabe.
 * ELTERN darf ein Pfad sein: ELTERN="Schmuck > Halsketten & Anhänger".
 * Einträge entfernen: WEG="Highlights > Premium & Marken|Schmuck > Ketten > Silberketten" [LIVE=1] node … (nur Einträge ohne Unterpunkte)
 * Aufruf: ELTERN="Wohnen & Garten" NACH="Küche & Kochen" HANDLE=tassen-becher TITEL="Tassen & Becher" [LIVE=1] node automation/menu_eintrag_einfuegen.mjs
 */
import { shopifyGql } from './lib/shopify_gql.mjs';
import { shopifyClientSecret } from './lib/shopify_secret.mjs';
import { linkGid, uebersetzungenWiederherstellen, REG_M } from './lib/menu_uebersetzung.mjs';
import { writeFileSync, mkdirSync } from 'node:fs';

const LIVE = process.env.LIVE === '1';
const MENUE = process.env.MENUE || 'main-menu';

const FELDER = 'id title type resourceId url tags';
const ABFRAGE = `query($h:String!){menus(first:1,query:$h){nodes{id title handle items{${FELDER} items{${FELDER} items{${FELDER}}}}}}}`;

/** Reiner Umbau: aus dem gelesenen Baum die Eingabe für menuUpdate (IDs bleiben, damit nichts neu angelegt wird). */
export function eingabeAus(items) {
  return items.map(i => ({ id: i.id, title: i.title, type: i.type, ...(i.resourceId ? { resourceId: i.resourceId } : {}), ...(i.url ? { url: i.url } : {}),
    ...(i.tags?.length ? { tags: i.tags } : {}), items: eingabeAus(i.items || []) }));
}
/** Fügt den neuen Eintrag unter ELTERN ein (NACH=^ zuerst, NACH=<Titel> dahinter, sonst am Ende). Wirft, wenn ELTERN oder NACH fehlt oder der Eintrag schon da ist. */
export function einfuegen(eingabe, { eltern, nach, neu }) {
  const suche = baum => eltern.split(' > ').reduce((e, t) => e?.items?.find(x => x.title === t.trim()), { items: baum });
  const e = suche(eingabe);
  if (!e) throw new Error(`Eltern-Eintrag «${eltern}» nicht gefunden`);
  if (e.items.some(x => x.title === neu.title || (neu.resourceId && x.resourceId === neu.resourceId))) throw new Error('Eintrag ist schon vorhanden');
  const pos = nach && nach !== '^' ? e.items.findIndex(x => x.title === nach) : -1;
  if (nach && nach !== '^' && pos < 0) throw new Error(`Eintrag «${nach}» (NACH) nicht gefunden`);
  const kopie = JSON.parse(JSON.stringify(eingabe));
  const ziel = suche(kopie);
  ziel.items.splice(nach === '^' ? 0 : pos >= 0 ? pos + 1 : ziel.items.length, 0, neu);
  return kopie;
}
/** Entfernt Einträge nach Pfad («A > B > C»). Wirft, wenn ein Pfad fehlt, mehrfach vorkommt oder noch Unterpunkte hat. */
export function entfernen(eingabe, pfade) {
  const kopie = JSON.parse(JSON.stringify(eingabe));
  for (const pfad of pfade) {
    const teile = pfad.split('>').map(x => x.trim()).filter(Boolean);
    let liste = kopie;
    for (const t of teile.slice(0, -1)) {
      const e = liste.find(x => x.title === t);
      if (!e) throw new Error(`Pfad «${pfad}»: «${t}» nicht gefunden`);
      liste = e.items;
    }
    const letzte = teile.at(-1), n = liste.filter(x => x.title === letzte).length;
    if (n !== 1) throw new Error(`Pfad «${pfad}»: ${n} Einträge «${letzte}»`);
    const i = liste.findIndex(x => x.title === letzte);
    if (liste[i].items?.length) throw new Error(`Pfad «${pfad}» hat noch Unterpunkte`);
    liste.splice(i, 1);
  }
  return kopie;
}
/** Vergleich alt/neu: alles ausser dem einen neuen Eintrag muss unverändert sein (Titel, Typ, Ziel, Reihenfolge, Tiefe). */
export function unterschiede(alt, neu) {
  const flach = (items, pfad = '') => items.flatMap(i => [`${pfad}/${i.title}|${i.type}|${i.url || i.resourceId || ''}`, ...flach(i.items || [], `${pfad}/${i.title}`)]);
  const a = flach(alt), n = flach(neu);
  return { fehlend: a.filter(x => !n.includes(x)), neu: n.filter(x => !a.includes(x)), reihenfolgeGleich: JSON.stringify(a.filter(x => n.includes(x))) === JSON.stringify(n.filter(x => a.includes(x))) };
}

/** Alle Einträge eines Baums als flache Liste. */
export const flacheListe = items => items.flatMap(i => [i, ...flacheListe(i.items || [])]);
/** Französische Übersetzungen aller Einträge: Map MenuItem-id → [{locale,key,value}] */
export async function uebersetzungenAlle(q, items, locale = 'fr') {
  const ids = flacheListe(items).map(i => i.id), aus = new Map();
  for (let k = 0; k < ids.length; k += 100) {
    const teil = ids.slice(k, k + 100);
    const r = await q(`query($i:[ID!]!){translatableResourcesByIds(first:100,resourceIds:$i){nodes{resourceId translations(locale:"${locale}"){key value}}}}`, { i: teil.map(linkGid) });
    for (const n of r.translatableResourcesByIds.nodes) if (n.translations.length) aus.set(n.resourceId.replace('/Link/', '/MenuItem/'), n.translations.map(t => ({ locale, key: t.key, value: t.value })));
  }
  return aus;
}
/** Welche Einträge haben nachher weniger Übersetzungen als vorher? */
export const verloreneUebersetzungen = (vor, nach) => [...vor].filter(([id, w]) => { const n = nach.get(id) || []; return w.some(x => !n.some(y => y.key === x.key && y.value === x.value)); }).map(([id, werte]) => ({ id, werte }));

async function main() {
  const { ELTERN, NACH, HANDLE, TITEL } = process.env;
  const WEG = (process.env.WEG || '').split('|').map(x => x.trim()).filter(Boolean);
  if (!WEG.length && (!ELTERN || !HANDLE || !TITEL)) { console.error('ELTERN, HANDLE und TITEL sind Pflicht (oder WEG)'); process.exit(1); }
  const SHOP = process.env.SHOPIFY_SHOP, CS = shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET);
  const r = await fetch(`https://${SHOP}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: CS, grant_type: 'client_credentials' }) });
  const tok = (await r.json()).access_token;
  const q = (query, variables) => shopifyGql(SHOP, '2025-01', tok, query, variables);

  const m = (await q(ABFRAGE, { h: `handle:${MENUE}` })).menus.nodes[0];
  if (!m) throw new Error('Menü nicht gefunden');
  const col = WEG.length ? null : (await q(`query($h:String!){collectionByHandle(handle:$h){id title}}`, { h: HANDLE })).collectionByHandle;
  if (!WEG.length && !col) throw new Error(`Collection ${HANDLE} nicht gefunden`);

  mkdirSync('dropship/menu-sicherung', { recursive: true });
  const datei = `dropship/menu-sicherung/${MENUE}-vor-${WEG.length ? 'entfernen-' + new Date().toISOString().slice(0, 16).replace(/:/g, '') : HANDLE}.json`;
  writeFileSync(datei, JSON.stringify(m, null, 1));
  console.log('Sicherung:', datei, '| oberste Einträge', m.items.length);

  const eingabe = eingabeAus(m.items);
  const neu = WEG.length ? entfernen(eingabe, WEG) : einfuegen(eingabe, { eltern: ELTERN, nach: NACH, neu: { title: TITEL, type: 'COLLECTION', resourceId: col.id, items: [] } });
  const kinder = WEG.length ? [] : ELTERN.split(' > ').reduce((e, t) => e.items.find(x => x.title === t.trim()), { items: neu }).items.map(x => x.title);
  if (WEG.length) console.log('Entfernen:', WEG.join(' | '));
  else console.log(`Neue Reihenfolge unter «${ELTERN}» (${kinder.length}):`, kinder.slice(0, 8).join(' | '), kinder.length > 8 ? '…' : '');
  const uVor = await uebersetzungenAlle(q, m.items);
  console.log('Übersetzungen vorher', uVor.size);
  if (!LIVE) { console.log('Trockenlauf — nichts geschrieben.'); return; }

  const w = await q(`mutation($id:ID!,$t:String!,$h:String!,$i:[MenuItemUpdateInput!]!){menuUpdate(id:$id,title:$t,handle:$h,items:$i){menu{id} userErrors{field message code}}}`,
    { id: m.id, t: m.title, h: m.handle, i: neu });
  if (w.menuUpdate.userErrors.length) throw new Error('menuUpdate ' + JSON.stringify(w.menuUpdate.userErrors));
  const nach_ = (await q(ABFRAGE, { h: `handle:${MENUE}` })).menus.nodes[0];
  const u = unterschiede(m.items, nach_.items);
  console.log('Vergleich nach dem Schreiben:', JSON.stringify({ fehlend: u.fehlend.length, neu: u.neu, reihenfolgeGleich: u.reihenfolgeGleich }));
  if (u.fehlend.length !== WEG.length || !u.reihenfolgeGleich || u.neu.length !== (WEG.length ? 0 : 1)) {
    console.error('ABWEICHUNG! Fehlende Einträge:', u.fehlend.slice(0, 10), '— Sicherung liegt in', datei);
    process.exit(2);
  }
  console.log(WEG.length ? `OK: genau ${WEG.length} Einträge entfernt, alles andere unverändert.` : 'OK: genau ein neuer Eintrag, alles andere unverändert.');
  const da = new Set(flacheListe(nach_.items).map(i => i.id));
  const weg = verloreneUebersetzungen(uVor, await uebersetzungenAlle(q, nach_.items)).filter(x => da.has(x.id));
  let offen = 0;
  for (const x of weg) { const r2 = await uebersetzungenWiederherstellen(q, x.id, x.werte); offen += r2.fehler.length; }
  console.log('Übersetzungen verloren', weg.length, 'davon offen', offen);
  if (process.env.TITEL_FR && !WEG.length) {
    const neuer = flacheListe(nach_.items).find(i => i.resourceId === col.id && i.title === TITEL);
    const d = (await q('query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest}}}', { i: linkGid(neuer.id) })).translatableResource.translatableContent.find(c => c.key === 'title');
    const r3 = (await q(REG_M, { id: linkGid(neuer.id), t: [{ key: 'title', locale: 'fr', value: process.env.TITEL_FR, translatableContentDigest: d.digest }] })).translationsRegister;
    console.log('Französisch', JSON.stringify(r3.userErrors)); offen += r3.userErrors.length;
  }
  if (offen) process.exit(3);
}
if (import.meta.url === `file://${process.argv[1]}`) main().catch(e => { console.error('FEHLER', e.message); process.exit(1); });
