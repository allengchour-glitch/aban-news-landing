// Reibung am Handy beseitigen, 03.12.2026 spät (Gegenprobe «keine Käufe heute», 13 Tests im echten Browser, Handy 390×844 + Desktop 1440×900).
// PUNKT=auswahl  assets/sticky-add-to-cart.js: der Tipp auf die Kaufleiste «Auswählen» springt zur Variantenwahl (vorher zum Kaufknopf-Block:
//                GEMESSEN Live 23:40 UTC: Auswahl danach 0 von 720 px (LED) / 0 von 151 px (Cardigan) im Bild, Picker oben −815 / −447 px).
// PUNKT=banner   layout/theme.liquid: auf der Warenkorbseite sitzt der Cookie-Banner am Handy OBEN statt über «Zur Kasse»
//                (GEMESSEN: Knopf y=801–853, Banner ab y=798 → 0 von 5 Messpunkten frei; nach 120 px Scrollen frei).
//   node dropship/theme-reibung-0312/apply.mjs                         Trockenlauf beider Punkte (Vorgabe)
//   PUNKT=auswahl LIVE=1 node …                                        Sicherung, Schreiben, Rücklesen
//   PUNKT=auswahl ZURUECK=1 LIVE=1 node …                              nimmt die Änderung wieder heraus (oder Sicherung aus sicherung/ einspielen)
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { fileURLToPath } from 'node:url';
const hier = path.dirname(fileURLToPath(import.meta.url));
const shop = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';

const AUSWAHL_ALT = `    if (this.#earlyMobile && this.#hatAuswahl() && !this.#lxGewaehlt) {
      this.#buyButtonsBlock?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }`;
const AUSWAHL_NEU = `    if (this.#earlyMobile && this.#hatAuswahl() && !this.#lxGewaehlt) {
      this.#lxZurAuswahl();
      return;
    }`;
const ANKER_HATAUSWAHL = '  /**\n   * LuxeStyle: hat das Produkt eine echte Auswahl';
const AUSWAHL_HELFER = `  /**
   * LX-KAUFLEISTE-0312b (03.12.2026 spaet, Gegenprobe im echten Browser): «Auswaehlen» fuehrt zur AUSWAHL selbst.
   * GEMESSEN 390x844: der alte Sprung (Kaufknopf-Block, block:'center') liess die Auswahl komplett ausser Sicht
   * (LED-Picker 0 von 720 px, Cardigan Farbe 0 von 221 px, Groesse 0 von 135 px; ~677 px zwischen Auswahl und Kaufknopf).
   * Jetzt: Oberkante der Variantenwahl knapp unter die Kopfleiste (falls sie klebt), sonst 12 px unter den Rand.
   * Ohne Variantenwahl im DOM bleibt der alte Sprung. Rueckweg: Sicherung theme_backup/assets__sticky-add-to-cart.js.vor-auswahl-0312.
   */
  #lxZurAuswahl() {
    const bereich = this.#buyButtonsBlock?.closest('.shopify-section') ?? document;
    const picker = bereich.querySelector('variant-picker');
    if (!picker) {
      this.#buyButtonsBlock?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    let oben = 12;
    const kopf = document.querySelector('header-component, header');
    if (kopf) {
      const stil = getComputedStyle(kopf);
      const r = kopf.getBoundingClientRect();
      /* Hoehe der klebenden Kopfleiste (nicht r.bottom: oben auf der Seite zaehlt die wegscrollende Ankuendigungsleiste mit) */
      if ((stil.position === 'sticky' || stil.position === 'fixed') && r.height > 0 && r.height < 200) oben = Math.round(r.height) + 12;
    }
    const ziel = picker.getBoundingClientRect().top + window.scrollY - oben;
    window.scrollTo({ top: Math.max(0, Math.round(ziel)), behavior: 'smooth' });
  }

`;

const BANNER_ANKER = 'body:has(.sticky-add-to-cart__bar[data-stuck="true"]) #lx-cookie-banner { bottom: 80px; }\n}\n</style>\n';
const BANNER_BLOCK = `{%- comment -%}LX-COOKIE-OBEN-CART-0312{%- endcomment -%}
{%- if template.name == 'cart' -%}
<style id="lx-cookie-oben-cart-0312">
/* LX-COOKIE-OBEN-CART-0312 (03.12.2026 spät, Gegenprobe im echten Browser): am Handy lag der einzeilige Banner (bottom:0, 46 px) auf der Warenkorbseite
   über dem Knopf «Zur Kasse» (GEMESSEN 390×844, 1 Artikel: Knopf y=801–853, Banner ab y=798, 0 von 5 Messpunkten frei; frei erst nach 120 px Scrollen).
   Auf /cart sitzt der Banner deshalb oben; bleibt sonst unverändert (Text, Knöpfe, Einwilligung). Rückweg: diesen Block (Marken LX-COOKIE-OBEN-CART-0312) löschen. */
@media (max-width: 749px) {
  #lx-cookie-banner { bottom: auto !important; top: 0 !important; border-width: 0 0 1px !important; }
}
</style>
{%- endif -%}
{%- comment -%}/LX-COOKIE-OBEN-CART-0312{%- endcomment -%}
`;

export const PUNKTE = {
  auswahl: {
    datei: 'assets/sticky-add-to-cart.js', marke: 'lxZurAuswahl',
    neu(alt) {
      if (alt.includes('#lxZurAuswahl()')) return alt;
      if (alt.split(AUSWAHL_ALT).length !== 2 || alt.split(ANKER_HATAUSWAHL).length !== 2) throw new Error('Anker nicht genau einmal im Live-Stand — nichts geschrieben');
      return alt.replace(AUSWAHL_ALT, AUSWAHL_NEU).replace(ANKER_HATAUSWAHL, AUSWAHL_HELFER + ANKER_HATAUSWAHL);
    },
    zurueck(alt) { return alt.replace(AUSWAHL_NEU, AUSWAHL_ALT).split(AUSWAHL_HELFER).join(''); },
  },
  banner: {
    datei: 'layout/theme.liquid', marke: 'LX-COOKIE-OBEN-CART-0312',
    neu(alt) {
      if (alt.includes('LX-COOKIE-OBEN-CART-0312')) return alt;
      if (alt.split(BANNER_ANKER).length !== 2) throw new Error('Anker nicht genau einmal im Live-Stand — nichts geschrieben');
      return alt.replace(BANNER_ANKER, BANNER_ANKER + BANNER_BLOCK);
    },
    zurueck(alt) { return alt.split(BANNER_BLOCK).join(''); },
  },
};
const md5 = (s) => crypto.createHash('md5').update(s).digest('hex');

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const live = process.env.LIVE === '1', rueck = process.env.ZURUECK === '1';
  const wahl = process.env.PUNKT ? [process.env.PUNKT] : Object.keys(PUNKTE);
  if (live && !process.env.PUNKT) { console.error('LIVE verlangt PUNKT=auswahl oder PUNKT=banner (eine Datei je Lauf)'); process.exit(2); }
  const tr = await (await fetch(`https://${shop}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: process.env.SHOPIFY_CLIENT_SECRET, grant_type: 'client_credentials' }) })).json();
  if (!tr.access_token) { console.error('kein Token'); process.exit(4); }
  const gql = async (q, v) => { const j = await (await fetch(`https://${shop}/admin/api/2025-01/graphql.json`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': tr.access_token }, body: JSON.stringify({ query: q, variables: v }) })).json(); if (j.errors) throw new Error(JSON.stringify(j.errors).slice(0, 300)); return j.data; };
  const main = (await gql(`{themes(first:5,roles:[MAIN]){nodes{id name updatedAt}}}`)).themes.nodes[0];
  console.log('MAIN', main.id, main.name, main.updatedAt);
  for (const k of wahl) {
    const P = PUNKTE[k]; if (!P) { console.error('unbekannter PUNKT', k); process.exit(2); }
    const lesen = async () => (await gql(`query($id:ID!,$f:[String!]!){theme(id:$id){files(filenames:$f,first:1){nodes{body{... on OnlineStoreThemeFileBodyText{content}}}}}}`, { id: main.id, f: [P.datei] })).theme.files.nodes[0].body.content;
    const alt = await lesen();
    let soll; try { soll = rueck ? P.zurueck(alt) : P.neu(alt); } catch (e) { console.error(`[${k}] ${e.message}`); process.exit(5); }
    if (soll === alt) { console.log(`[${k}] ${P.datei}: schon im Soll, nichts zu tun`); continue; }
    console.log(`[${k}] ${P.datei}: md5 ${md5(alt)} (${alt.length} Zeichen) → ${md5(soll)} (${soll.length} Zeichen), Differenz ${soll.length - alt.length}`);
    if (!live) { console.log(`[${k}] Trockenlauf`); continue; }
    const sich = path.join(hier, 'sicherung'); fs.mkdirSync(sich, { recursive: true });
    const sp = path.join(sich, P.datei.replace(/\//g, '__') + '.vor'); if (!fs.existsSync(sp)) fs.writeFileSync(sp, alt);
    const up = async (text) => (await gql(`mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$f){userErrors{field message}}}`, { id: main.id, f: [{ filename: P.datei, body: { type: 'TEXT', value: text } }] })).themeFilesUpsert;
    const r = await up(soll);
    if (r.userErrors.length) { console.error(`[${k}] Fehler`, JSON.stringify(r.userErrors)); process.exit(3); }
    // Rücklesen mit Wiederholung: das erste Lesen direkt nach dem Schreiben kann noch den alten Stand liefern (03.12. 23:53 UTC:
    // «RÜCKLESEN ABWEICHEND» bei der Kaufleiste, Datei danach wieder im alten Stand). Gleich = identisch oder nur Leerraum am Ende.
    const gleich = (a, b) => a === b || a.replace(/\s+$/, '') === b.replace(/\s+$/, '');
    let nach = null, ok = false;
    for (const wartMs of [0, 1500, 3000, 5000, 8000, 12000]) {
      await new Promise((res) => setTimeout(res, wartMs));
      nach = await lesen();
      if (gleich(nach, soll)) { ok = true; break; }
    }
    if (!ok) {
      let i = 0; const n = Math.min(nach.length, soll.length); while (i < n && nach[i] === soll[i]) i++;
      console.error(`[${k}] RÜCKLESEN ABWEICHEND nach 6 Versuchen (Länge ist ${nach.length}, soll ${soll.length}, erste Abweichung bei ${i}) — stelle den alten Stand her`);
      console.error('   soll:', JSON.stringify(soll.slice(Math.max(0, i - 40), i + 80))); console.error('   ist :', JSON.stringify(nach.slice(Math.max(0, i - 40), i + 80)));
      await up(alt); await new Promise((res) => setTimeout(res, 3000)); const zur = await lesen();
      console.error(`[${k}] alter Stand ${gleich(zur, alt) ? 'wiederhergestellt (md5 ' + md5(zur) + ')' : 'NICHT bestätigt — Datei von Hand prüfen: ' + P.datei}`);
      process.exit(6);
    }
    console.log(`[${k}] geschrieben, Rücklesen GLEICH (md5 ${md5(nach)}); Sicherung ${path.relative(process.cwd(), sp)}`);
  }
}
