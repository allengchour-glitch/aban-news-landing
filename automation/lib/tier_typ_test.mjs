// tier_typ_test.mjs — Kanarien, Gleichlauf mit Python, Einbau in alle drei CJ-Importer (28.12.2026)
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { tierTyp, istTierartikel, ausSpielzeug, ausTier, KANARIEN, KANARIEN_SPIELZEUG, KANARIEN_AUS_TIER } from './tier_typ.mjs';
let ok = 0, fehl = 0;
const P = (name, ist, soll) => { if (JSON.stringify(ist) === JSON.stringify(soll)) ok++; else { fehl++; console.log('  FAIL', name, '→', JSON.stringify(ist), 'statt', JSON.stringify(soll)); } };
for (const [t, s] of KANARIEN) P(t, istTierartikel(t), s);
P('Spielzeug-Tags weg, Tier-Tags dazu', tierTyp('Plüschtier für Hunde', 'Spielzeug & Spiele', ['cj-real', 'spielzeug', 'kinder']), { type: 'Haustierbedarf', tags: ['cj-real', 'haustier', 'pet'] });
P('keine doppelten Tags', tierTyp('Trinkbrunnen für Katzen', 'Gadget', ['Haustier', 'gadget']), { type: 'Haustierbedarf', tags: ['Haustier', 'pet'] });
P('schon richtig: unverändert', tierTyp('Trinkbrunnen für Katzen', 'Haustierbedarf', ['a']), { type: 'Haustierbedarf', tags: ['a'] });
P('kein Tierartikel: unverändert', tierTyp('Plüschtier Hase', 'Spielzeug & Spiele', ['spielzeug']), { type: 'Spielzeug & Spiele', tags: ['spielzeug'] });
P('cj-real bleibt immer', tierTyp('Napf für Hunde', 'Küche & Bar', ['cj-real', 'kueche']).tags.includes('cj-real'), true);
for (const [t, s] of KANARIEN_SPIELZEUG) P(t, ausSpielzeug(t), s);
P('Mantel aus Spielzeug heraus', tierTyp('Herren Plüsch-Mantel', 'Spielzeug & Spiele', ['cj-real', 'spielzeug']), { type: 'Herrenmode', tags: ['cj-real'] });
P('andere Gruppe bleibt', tierTyp('Plüsch-Mantel', 'Damenmode', ['a']), { type: 'Damenmode', tags: ['a'] });
P('Herren-Tag entscheidet', ausSpielzeug('Plüschpullover mit Spinne', ['sort-herren-pullover']), 'Herrenmode');
P('beide Tags: bleibt Damenmode', ausSpielzeug('Plüschpullover', ['sort-herren-x', 'sort-damen-y']), 'Damenmode');
for (const [t, s] of KANARIEN_AUS_TIER) P(t, ausTier(t), s);
P('Tiermotiv verlässt Haustierbedarf', tierTyp('Malen nach Zahlen mit Katze', 'Haustierbedarf', ['cj-real', 'Katze', 'kat-katzen', 'sort-tier-naepfe', 'sort-malen-nach-zahlen-sets']), { type: 'Basteln & DIY', tags: ['cj-real', 'sort-malen-nach-zahlen-sets', 'basteln'] });
P('Tierartikel bleibt', tierTyp('Hundepullover mit Katzenmotiv', 'Haustierbedarf', ['katze']), { type: 'Haustierbedarf', tags: ['katze'] });
P('andere Gruppe unberührt', tierTyp('Buchstütze Katzenbüro', 'Spass-Elektronik', ['katze']), { type: 'Spass-Elektronik', tags: ['katze'] });
// Python muss dasselbe Urteil fällen
const hier = new URL('../', import.meta.url).pathname;
const titel = KANARIEN.map(k => k[0]).concat(['Napf für HUNDE', 'Hundekorb', 'Tasche für kleine Hunde', 'für Hunden', 'Katzenminze', 'Fürstliche Hundehütte']);
const py = JSON.parse(execFileSync('python3', ['-c', 'import sys,json;sys.path.insert(0,sys.argv[1]);import tier_typ_heilen as t;print(json.dumps([t.ist_tier(x) for x in json.loads(sys.argv[2])]))', hier, JSON.stringify(titel)], { encoding: 'utf8' }));
P('Python = Node', py, titel.map(istTierartikel));
const sp = KANARIEN_SPIELZEUG.map(k => k[0]);
P('Python = Node (Spielzeug)', JSON.parse(execFileSync('python3', ['-c', 'import sys,json;sys.path.insert(0,sys.argv[1]);import tier_typ_heilen as t;print(json.dumps([t.aus_spielzeug(x) for x in json.loads(sys.argv[2])]))', hier, JSON.stringify(sp)], { encoding: 'utf8' })), sp.map(x => ausSpielzeug(x)));
const at = KANARIEN_AUS_TIER.map(k => k[0]);
P('Python = Node (aus Tier)', JSON.parse(execFileSync('python3', ['-c', 'import sys,json;sys.path.insert(0,sys.argv[1]);import tier_typ_heilen as t;print(json.dumps([t.aus_tier(x) for x in json.loads(sys.argv[2])]))', hier, JSON.stringify(at)], { encoding: 'utf8' })), at.map(x => ausTier(x)));
// Einbau: Import UND Aufruf vor dem Anlegen
for (const [f, rx] of [['cj_category_fill.mjs', /tags:tagsFinal\}=tierTyp\(title,typeFinal,tagsFinal\)[\s\S]*?const input=\{title,handle:slug,productType:typeFinal/], ['cj_sku_import.mjs', /const tier = tierTyp\(title, typImport, tagsFinal\);[\s\S]{0,200}productType: tier\.type/], ['cj_trending_import.mjs', /const tier=tierTyp\(title,input\.productType,input\.tags\); input\.productType=tier\.type; input\.tags=tier\.tags;/]]) {
  const q = readFileSync(hier + f, 'utf8');
  P(f + ' importiert', /import \{ tierTyp \} from '\.\/lib\/tier_typ\.mjs'/.test(q), true);
  P(f + ' ruft vor dem Anlegen auf', rx.test(q), true);
}
console.log(`TIER-TYP-TEST: ${ok} ok, ${fehl} Fehler`);
process.exit(fehl ? 1 : 0);
