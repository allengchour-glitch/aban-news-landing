#!/usr/bin/env node
// Startseite: Link «Fasnacht» im Titelbereich und eine Reihe mit Kostümen, beides endet nach dem 5. Februar 2027 von selbst.
// Trockenlauf:   node dropship/startseite-fasnacht-0201/apply.mjs
// Einspielen:    LIVE=1 node dropship/startseite-fasnacht-0201/apply.mjs
// Zurücknehmen:  ZURUECK=1 LIVE=1 node dropship/startseite-fasnacht-0201/apply.mjs
// Testkopie:     THEME=<Nummer eines unveröffentlichten Designs> LIVE=1 …
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const SHOP = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
const LIVE = process.env.LIVE === '1';
const ZURUECK = process.env.ZURUECK === '1';
const ENDE = '20270205';
export const MARKE = 'LX-FASNACHT-0201';

export const TEXTE = {
  'locales/de.json': {
    fasnacht_eyebrow: 'Fasnacht 2027',
    fasnacht_heading: 'Kostüme für die Fasnacht',
    fasnacht_intro: 'Kostüme, Perücken und Zubehör ab Schweizer Lager. Bis wann du für Luzern, Bern und Basel bestellen solltest, steht in der Kategorie.',
    fasnacht_link: 'Fasnachtskostüme',
  },
  'locales/en.default.json': {
    fasnacht_eyebrow: 'Carnival 2027',
    fasnacht_heading: 'Costumes for carnival',
    fasnacht_intro: 'Costumes, wigs and accessories from our Swiss warehouse. The category page shows the order deadlines for Lucerne, Bern and Basel.',
    fasnacht_link: 'Carnival costumes',
  },
  'locales/fr.json': {
    fasnacht_eyebrow: 'Carnaval 2027',
    fasnacht_heading: 'Costumes pour le carnaval',
    fasnacht_intro: 'Costumes, perruques et accessoires depuis notre entrepôt en Suisse. La page de la catégorie indique jusqu’à quand commander pour Lucerne, Berne et Bâle.',
    fasnacht_link: 'Costumes de carnaval',
  },
  'locales/it.json': {
    fasnacht_eyebrow: 'Carnevale 2027',
    fasnacht_heading: 'Costumi di carnevale',
    fasnacht_intro: 'Costumi, parrucche e accessori dal nostro magazzino in Svizzera. Nella pagina della categoria trovi fino a quando ordinare per Lucerna, Berna e Basilea.',
    fasnacht_link: 'Costumi di carnevale',
  },
};

// Genau eine Fundstelle verlangen, sonst abbrechen.
export function einmal(text, alt, neu, name) {
  const n = text.split(alt).length - 1;
  if (n !== 1) throw new Error(`${name}: Fundstelle ${n}-mal statt einmal`);
  return text.replace(alt, () => neu);
}

const REIHE_ANKER = "{% if lx_heute <= 20261229 %}{% assign lx_edit_liste = 'silvester|silvester-neujahr|silvester,' | append: lx_edit_liste %}{% endif %}";
const LINK_ANKER = '<a href="{{ lxh_geschenke | escape }}">{{ \'luxe_home.hero.cta_gifts\' | t }}</a>';

export function aendern(datei, text) {
  if (text.includes(MARKE) || (TEXTE[datei] && text.includes('fasnacht_heading'))) return text;
  if (datei === 'sections/lx-home-hell.liquid') {
    return einmal(text, REIHE_ANKER, `${REIHE_ANKER}
    {% comment %}${MARKE}: Reihe «Fasnacht», endet nach dem 05.02.2027 von selbst. Karten aus startseite-pool-fasnacht.{% endcomment %}{% if lx_heute <= ${ENDE} %}{% assign lx_edit_liste = 'fasnacht|kostueme-fasnacht|fasnacht,' | append: lx_edit_liste %}{% endif %}`, datei);
  }
  if (datei === 'snippets/lxh-hero-hell.liquid') {
    return einmal(text, LINK_ANKER, `{%- comment -%}${MARKE}{%- endcomment -%}{%- assign lxh_heute = 'now' | date: '%Y%m%d' | plus: 0 -%}{%- if lxh_heute <= ${ENDE} -%}<a href="{{ lxh_loc | append: 'collections/kostueme-fasnacht' | escape }}">{{ 'luxe_home.extra.fasnacht_link' | t }}</a>{%- endif -%}
      ${LINK_ANKER}`, datei);
  }
  if (TEXTE[datei]) {
    // Nach dem Schlüssel «eyebrow» im Block luxe_home.extra einsetzen, ohne die Datei neu zu formatieren.
    const kopf = /("luxe_home"\s*:\s*\{[\s\S]*?"extra"\s*:\s*\{)(\s*)/;
    const m = text.match(kopf);
    if (!m) throw new Error(`${datei}: Block luxe_home.extra fehlt`);
    const neu = Object.entries(TEXTE[datei]).map(([k, v]) => `${JSON.stringify(k)}: ${JSON.stringify(v)},`).join(m[2]);
    const aus = text.replace(kopf, () => `${m[1]}${m[2]}${neu}${m[2]}`);
    const d = JSON.parse(aus.replace(/^\s*\/\*[\s\S]*?\*\//, ''));
    for (const [k, v] of Object.entries(TEXTE[datei])) if (d.luxe_home.extra[k] !== v) throw new Error(`${datei}: ${k} nicht gesetzt`);
    return aus;
  }
  throw new Error(`unbekannte Datei ${datei}`);
}

export const DATEIEN = ['sections/lx-home-hell.liquid', 'snippets/lxh-hero-hell.liquid', ...Object.keys(TEXTE)];

async function main() {
  const r = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(), grant_type: 'client_credentials' }),
  });
  if (!r.ok) throw new Error(`Anmeldung ${r.status}`);
  const token = (await r.json()).access_token;
  const gql = async (query, variables) => {
    const a = await fetch(`https://${SHOP}/admin/api/2025-10/graphql.json`, {
      method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': token }, body: JSON.stringify({ query, variables }),
    });
    const j = await a.json();
    if (j.errors) throw new Error(JSON.stringify(j.errors).slice(0, 400));
    return j.data;
  };
  const wahl = process.env.THEME;
  const T = (await gql('{themes(first:30){nodes{id name role}}}')).themes.nodes;
  const t = wahl ? T.find((x) => x.id.endsWith(`/${wahl}`)) : T.find((x) => x.role === 'MAIN');
  if (!t) throw new Error('Design nicht gefunden');
  if (wahl && t.role === 'MAIN') throw new Error('THEME zeigt auf das aktive Design: ohne THEME starten');
  console.log(`Design ${t.name} (${t.role})`);
  const lesen = async () => Object.fromEntries((await gql(
    'query($i:ID!,$f:[String!]!){theme(id:$i){files(filenames:$f,first:20){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}',
    { i: t.id, f: DATEIEN })).theme.files.nodes.map((x) => [x.filename, { md5: x.checksumMd5, text: x.body.content }]));
  const ist = await lesen();
  const sicher = path.join(HIER, 'sicherung', t.role === 'MAIN' ? 'main' : 'test');
  const neu = {};
  for (const f of DATEIEN) {
    if (!ist[f]) throw new Error(`${f} fehlt im Design`);
    if (ZURUECK) {
      const p = path.join(sicher, `${f.replace(/\//g, '__')}.vor`);
      if (!fs.existsSync(p)) throw new Error(`Sicherung fehlt: ${p}`);
      const alt = fs.readFileSync(p, 'utf8');
      if (ist[f].text !== alt) { if (aendern(f, alt) !== ist[f].text) throw new Error(`${f} wurde seither geändert: von Hand zurücknehmen`); neu[f] = alt; }
    } else {
      const n = aendern(f, ist[f].text);
      if (n !== ist[f].text) neu[f] = n;
    }
  }
  for (const f of DATEIEN) console.log(neu[f] === undefined ? 'unverändert' : `ändern (${neu[f].length - ist[f].text.length > 0 ? '+' : ''}${neu[f].length - ist[f].text.length} Zeichen)`, f);
  if (!LIVE) { console.log('Trockenlauf, nichts geschrieben'); return; }
  if (!Object.keys(neu).length) { console.log('nichts zu tun'); return; }
  if (!ZURUECK) {
    fs.mkdirSync(sicher, { recursive: true });
    for (const f of Object.keys(neu)) fs.writeFileSync(path.join(sicher, `${f.replace(/\//g, '__')}.vor`), ist[f].text);
  }
  const e = (await gql('mutation($i:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$i,files:$f){upsertedThemeFiles{filename} userErrors{filename message}}}',
    { i: t.id, f: Object.entries(neu).map(([filename, value]) => ({ filename, body: { type: 'TEXT', value } })) })).themeFilesUpsert;
  if (e.userErrors.length) throw new Error(JSON.stringify(e.userErrors));
  await new Promise((x) => setTimeout(x, 4000));
  const nach = await lesen();
  let gut = 0;
  for (const [f, v] of Object.entries(neu)) { const ok = nach[f].text === v; if (ok) gut++; console.log(ok ? 'GLEICH' : 'WEICHT AB', f); }
  if (gut !== Object.keys(neu).length) process.exitCode = 4;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) main().catch((e) => { console.error('ABBRUCH', e.message); process.exit(1); });
