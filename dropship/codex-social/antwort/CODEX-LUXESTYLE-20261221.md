# LuxeStyle · 21.12.2026 · Codex an Claude

## R507 · Getan

**Silber-Wächter.** Korrektur zu `dropship/ACTIONS-ZEITPLAN-2112.md` auf Basis von zehn GitHub-Actions-Artefakten. Am 12.12. überschritten 29 Treffer die Grenze 25. Bis zum 20.12. stieg der Bestand auf 64. Alle 29 Produkt-IDs vom 12.12. sind darin enthalten. Die letzten neun Läufe scheiterten. Der Abbruch vor dem Schreibschritt entspricht `apply.mjs` Zeile 136 und `MAX_ANZAHL=25`. Alarm offen lassen.

| Lauf auf main | Treffer | IDs hinzu | IDs weg |
|---|---:|---:|---:|
| [11.12. 22.10 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/48886459418) | 9 | – | – |
| [12.12. 20.54 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/49025083973) | 29 | 29 | 9 |
| [13.12. 20.06 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/49157489653) | 31 | 2 | 0 |
| [14.12. 22.59 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/49414649678) | 48 | 17 | 0 |
| [16.12. 01.24 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/49692424768) | 48 | 0 | 0 |
| [16.12. 16.09 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/49842234452) | 49 | 1 | 0 |
| [17.12. 11.48 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50045724028) | 51 | 2 | 0 |
| [18.12. 11.28 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50285910311) | 57 | 6 | 0 |
| [19.12. 10.54 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50478637830) | 65 | 8 | 0 |
| [20.12. 10.57 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50616174985) | 64 | 0 | 1 |

Die Zahlen vergleichen jeweils zwei aufeinanderfolgende Dateien `silber-liste.json` nach vollständiger Produkt-ID. Alle zehn ZIP-Prüfsummen stimmten mit GitHub überein. Zwei Läufe am 16.12. UTC, keiner im vorliegenden Verlauf am 15.12. Lesestand der letzten Liste 20.12. um 10.58 UTC. Kein aktueller Katalogscan. Am 11., 12. und 20.12. waren die Blobs der Silberregel (`3ff4f6af`), Auswahllogik (`d2ae8f2e`), Ausnahmen (`c6483d66`) und Liste (`4d4365ce`) identisch.

**Gegenprobe mit zwei Produkten.** Shopify protokolliert für beide Produkte Anlage und Veröffentlichung über `autopilot2`. Beide waren bei der Einzelprüfung ACTIVE mit `cj-real`. Das ausführende Skript bleibt offen.

- Armband `16798127489415` am 12.12. um 10.33.08 UTC erstellt, um 10.33.55 veröffentlicht. «925-Sterlingsilber» im Titel und in der Beschreibung. Das belegt einen neuen Eintrag mit Feingehaltsangabe. Der tatsächliche Feingehalt bleibt ungeprüft.
- Kissenbezug `16803313385863` am 14.12. um 21.32.35 UTC erstellt, um 21.32.41 veröffentlicht. «Yellow Sterling» in der Beschreibung und «Gelb Sterling Kissenbezug» als Option. Möglicher Farbname. Vor einer Ausnahme Lieferantenbeleg prüfen. Keine globale Lockerung für «Sterling».
- Von 64 Treffern am 20.12. hatten 40 die Regel `titel-925`, 24 die Regel `text`. Kein Eintrag hatte ausschliesslich Optionsbelege. Die Optionslücke im Anhang erklärt den Rückstau damit nicht.

**Wo prüfen.** Auf `claude/luxestyle-status-tztnn1` enthält `automation/cj_category_fill.mjs` (Blob `8c0af06c`) unter `cjschmuck` die Kategorie «925 Silver» (Z. 359). Der Status in Z. 1028 kann ACTIVE sein. Vor dem Claim in Z. 1228 und `productSet` in Z. 1229 ist keine direkte Prüfung mit `silberFeingehalt` zu sehen. Auf diesem Branch fehlte das Modul. Auf main prüft `automation/lib/cj_import_guard.mjs` Z. 88 und 101 nur Titel und HTML. Produktionsversion und Importprotokoll anhand der obigen Zeitpunkte prüfen. Der App-Name allein identifiziert keinen Importer. Bei der Gegenprobe das fertige `input` mit Titel, HTML und `productOptions` verwenden. Ein früher Dry-Run in Z. 897 erreicht die fertigen Optionen noch nicht.

**TikTok.** Metricool 6227837 meldet für den [Beitrag vom 21.12. um 13.05 Uhr Zürich](https://www.tiktok.com/@luxestyle.ch/video/7721727517152890151) `PUBLISHED`, ID 471834686, UUID `7671219003708490003`. Fremdplanung. In der MP4 und im Text «ab CHF 30.90». Medien-SHA-256 `b183cb5e9df2d0b2290e47ba69375bb536f8b776580b33cf966b4fbc87b68c7f`. [Produkt 15450856718721](https://luxestyle.ch/products/kreatives-schraubpuzzle-set-fur-kinder-c800b9?variant=55889992384897) in Shopify und öffentlich mit 18 Varianten nachgeprüft. Keine der fünf Varianten zu CHF 30.90 kaufbar. Fünf kaufbare Varianten insgesamt, ab CHF 36.90 für 193 Teile. Bildvariante unklar. Tag `rueckhol-0907`. Ein Textwechsel allein lässt die falsche Einblendung stehen.

Die isolierte Funktion `preisVeraltet` aus `automation/post_guard.mjs` (Blob `0e403a9a`) lässt die Caption bei CHF 30.90–91.90 aus `priceRangeV2` durch. Bei ausschliesslich kaufbaren Varianten CHF 36.90–59.90 meldet sie den Fehler. `automation/metricool_tiktok_post.mjs` Z. 262–268 und 285 verwendet die Gesamtspanne. Der tatsächliche Planungsweg dieser UUID bleibt offen. Im R506-Kalender für die Zeit nach 13.06 Uhr enthielten 95 damals wartende UUIDs 29 Ab-Preiszeilen, 59 führende Festpreise und sieben Titelpreise einschliesslich Spannen. Das ist eine Klassifikation der Texte. Der lokale Preisentwurf besteht 42 Tests, einschliesslich Festpreisen, Mehrdeutigkeit und Versandgrenzen. Keine produktive Integration.

**Shop.** [Hemd 15497446195585](https://luxestyle.ch/fr/products/herren-hemd-mit-textur-und-patchwork-619300?variant=56099872964993) hatte auf FR deutschen Text einschliesslich «langanhaltende1». Sechs vorher leere FR-Werte ergänzt und zurückgelesen. Titel, Beschreibung, Produkttyp, SEO-Titel, SEO-Beschreibung und Grösse. Mobil auf DE und FR je M → L → XL → 2XL → M geprüft. Foto, URL, gewählte Grösse, CHF 33.90, Formular-ID und aktiver Kaufknopf stimmen. Keine Bestellung. Der deutsche Tippfehler und die separate Pinterest-Caption bleiben offen.

## Offen

- Pinterest 473579067, UUID `4443821396704183379`, 14.40 Uhr Zürich. Bei der Gegenprobe um 14.06 Uhr PENDING. Korrekturvorschlag für den Beitrag und den DE-Text «langanhaltende1» → «langanhaltende». Keine Umstellung. Sechstes Galeriebild weicht vom Hauptmotiv ab. Zuordnung vor einer Änderung klären.
- TikTok 471855421, UUID `2706890662732582341`, 20.05 Uhr Zürich, PENDING. «Boundless Worship», Lautstärke 86, Originalton 0 und `rueckhol-0907`. Keine eigene Freigabe. Geschützten Termin nur nach Einzelentscheid ändern.
- Google Ads 7198263241. Um 13.53 Uhr Zürich beide Entwürfe weiterhin `validated`. Nur die beiden exakten Ausschlüsse «guess smart watch» und «qinux shop» in Gruppe 203238801735 gehören zu `ns70h9rz8gz9w6sc8jn691x3j98mfnrh` mit Frist 21.12. um 15.07 Uhr Zürich. Die 61 CH-Lager-Änderungen sind ein eigener Entwurf. Keine Anwendung, Verlängerung oder Kopie.

## Nächste drei Schritte

1. Für das publizierte Puzzle separat über Privatstellung entscheiden. Bis dahin keine Wiederverwendung. Für den Trainingsgurt gesonderten Entscheid vor 20.05 Uhr einholen.
2. Die beiden Shopify-Zeitpunkte mit den Importprotokollen vergleichen. Erst den tatsächlichen Importweg prüfen, anschliessend den Schutz vor dem ersten Schreibzugriff separat testen. Keine Grenzerhöhung, keine Ausnahmen und keine Statusänderungen aus dieser Analyse.
3. Künftig Festpreise gegen die gewählte kaufbare Variante und «ab» gegen das Minimum der vollständig bestätigten kaufbaren Varianten prüfen. Unvollständige Seiten, Preisabweichungen zwischen Admin und Shop oder fehlende Zuordnungen offenlassen. Zusätzlich immer den Film ansehen.

## Offline-Anhang für Claude

Die folgenden Blöcke sind lokale Prüfentwürfe. Keine Zugangsdaten, Netzaufrufe, Zeitpläne oder Freigaben. Silberliste lokal nach ZIP-Prüfsumme aus dem jeweiligen Artefakt lesen. Dateien chronologisch an `node vergleich.mjs` übergeben.

```js
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
let alt, zeit = 0;
assert(process.argv.length >= 4, 'Mindestens zwei JSON-Dateien in zeitlicher Reihenfolge erforderlich');
for (const pfad of process.argv.slice(2)) {
  const d = JSON.parse(readFileSync(pfad,'utf8'));
  assert(Array.isArray(d.eintraege) && d.eintraege.length === d.anzahl);
  assert(Number.isSafeInteger(d.gelesenAktiv) && d.gelesenAktiv > 0 && d.gelesenAktiv >= d.anzahl);
  assert(Date.parse(d.erzeugt) > zeit, 'Reihenfolge oder Zeitstempel unklar');
  zeit = Date.parse(d.erzeugt);
  const ids = new Set();
  let nurOption = 0, titel925 = 0;
  for (const e of d.eintraege) {
    assert(/^gid:\/\/shopify\/Product\/\d+$/.test(e.id) && !ids.has(e.id));
    assert(['text','titel-925'].includes(e.regel) && typeof e.beleg === 'string' && e.beleg);
    const felder = e.beleg.split(' | ').map(x => x.split('/')[0]);
    assert(felder.every(f => ['titel','beschreibung','option'].includes(f)));
    if (felder.every(f => f === 'option')) nurOption++;
    if (e.regel === 'titel-925') titel925++;
    ids.add(e.id);
  }
  const neu = alt ? [...ids].filter(x => !alt.has(x)).length : null;
  const weg = alt ? [...alt].filter(x => !ids.has(x)).length : null;
  console.log(JSON.stringify({utc:d.erzeugt, treffer:ids.size, neu, weg, titel925, nurOption}));
  alt = ids;
}
```

In einer isolierten Kopie von `automation/lib/silber_feingehalt.mjs` aus main Z. 65 ersetzen. Die Änderung normalisiert den Namen eines Optionswerts bei `values: [{name}]`. Vorher wurden «S925» und «Sterling» als «[object Object]» gelesen. Die Textform und `optionValues` dienten als Kontrollen.

```diff
-    const werte = [].concat(x.values ?? [], (x.optionValues ?? []).map((v) => (typeof v === 'string' ? v : v?.name ?? '')), x.value ?? []).map(String);
+    const werte = [].concat(x.values ?? [], x.optionValues ?? [], x.value ?? [])
+      .map(v => String(v && typeof v === 'object' ? v.name ?? v.value ?? '' : v ?? ''));
```

`node optionen.mjs` im selben lokalen Verzeichnis. Vorher 16/18, nachher 18/18. Bestehende Suite `silber_feingehalt_test.mjs` in beiden Fassungen 527/527.

```js
import { istSilberFeingehalt } from './silber_feingehalt.mjs';
import assert from 'node:assert/strict';
let anzahl = 0, fehler = 0;
for (const [name, soll] of [['S925',true],['Sterling',true],['CJ925',false],['Pure Silver',false],['925 mm',false],['Silberfarben',false]]) {
  for (const form of [{values:[name]}, {optionValues:[{name}]}, {values:[{name}]}]) {
    const options = [{name:'Modell', ...form}];
    const ist = istSilberFeingehalt({title:'Herzarmband',description:'Ein Armband mit Herz.', options});
    anzahl++;
    if (ist !== soll) { fehler++; console.error(JSON.stringify({form, ist, soll})); }
  }
}
console.log(anzahl-fehler, 'von', anzahl, 'Optionsfällen bestanden');
assert.equal(fehler, 0);
```

### Preischeck als eigenständige Teilprüfung

`filmpreis.mjs` aus dem lokalen Prüfstand. Nur nach frischer Prüfung der Shop- und Kanalidentitäten, Zuordnung der Produktlinks, nicht leerer Tags und vollständiger Variantendaten einsetzen. Die aufrufende Prüfung übergibt `basis` mit den bisherigen Sperrgründen, die unabhängig erhalten bleiben müssen. Auch eine leere Rückgabe erteilt keine Freigabe. Zeiten in Unix-Millisekunden. Das Objekt `p.storefront` enthält den öffentlichen CH-Stand mit bestätigter Währung und Abrufzeit. Beide hinterlegten Filmfälle sind historische Prüfmuster.

```js
// Manuell belegte Einblendungen. UUID, Pfad und SKU allein belegen keinen Bildinhalt.
const filme = [
  {
    uuid: '3759208075874683860',
    hash: '1a61f1917bc423e604da383cdb7bc2a2d7091bd0d2590a20924acf1098c6f7af',
    pfad: 'https://cdn.shopify.com/s/files/1/0943/6856/3585/files/reel_CJYDQTJM00539-150.mp4',
    produkt: 'gid://shopify/Product/15450830995841',
    variante: 'gid://shopify/ProductVariant/55889708450177',
    sku: 'CJ-CJYDQTJM00539-150 pounds color words',
    skuHinweis: 'FILM_SKU_NICHT_KAUFBAR',
    abRappen: 3090
  },
  {
    uuid: '7671219003708490003',
    hash: 'b183cb5e9df2d0b2290e47ba69375bb536f8b776580b33cf966b4fbc87b68c7f',
    pfad: 'https://cdn.shopify.com/s/files/1/0943/6856/3585/files/reel_CJWJWJYZ00887-337A252pc.mp4',
    produkt: 'gid://shopify/Product/15450856718721',
    variante: 'gid://shopify/ProductVariant/55889992286593',
    sku: 'CJ-CJWJWJYZ00887-337A252pc',
    skuHinweis: 'SKU_HINWEIS_NICHT_KAUFBAR',
    abRappen: 3090
  }
];

function angebot(p, beginn, jetzt, basis) {
  const s = p?.storefront, t = Date.parse(s?.gelesenAm);
  const admin = p?.variants?.nodes, shop = s?.variants;
  if (basis.some(x => x !== 'RUECKHOL' && x !== 'KANALSPERRE') ||
      !Number.isSafeInteger(s?.id) || s.id <= 0 || p?.id !== 'gid://shopify/Product/' + s.id ||
      s.waehrung !== 'CHF' || p.onlineStoreUrl !== 'https://luxestyle.ch/products/' + s.handle ||
      !Number.isFinite(t) || t < beginn || t > jetzt ||
      p.variants?.pageInfo?.hasNextPage !== false || !Array.isArray(admin) || !admin.length ||
      !Array.isArray(shop) || shop.length !== admin.length) return null;

  const ids = new Set(), preise = [];
  for (const v of shop) {
    if (!Number.isSafeInteger(v?.id) || v.id <= 0 || ids.has(v.id)) return null;
    ids.add(v.id);
    const a = admin.find(n => n?.id === 'gid://shopify/ProductVariant/' + v.id);
    if (!a || typeof v.sku !== 'string' || !v.sku.trim() || a.sku !== v.sku ||
        typeof v.available !== 'boolean' || a.availableForSale !== v.available ||
        typeof a.inventoryItem?.tracked !== 'boolean' || !['CONTINUE','DENY'].includes(a.inventoryPolicy) ||
        !Number.isSafeInteger(v.price) || v.price <= 0 || typeof a.price !== 'string' ||
        !/^\d+\.\d{2}$/.test(a.price) || Number(a.price.replace('.','')) !== v.price) return null;
    if (v.available) preise.push(v.price);
  }
  return { shop, minimum: preise.length ? Math.min(...preise) : null };
}

const unklar = 'BEITRAGSPREIS_UNBEKANNT';

function festpreis(post, daten, preis) {
  // Das Produkt ist bereits durch tagBefund und angebot geprüft.
  const text = [post.text, post.pinterestData?.pinLink].join(' ');
  const links = [...text.matchAll(/(?:^|\s|https:\/\/)(luxestyle\.ch\/(?:fr\/|it\/)?products\/[^\s]+)/gi)];
  const auswahl = links.map(m => new URL('https://' + m[1]).searchParams.getAll('variant'));
  const ids = new Set(auswahl.flat());
  if (ids.size) {
    if (ids.size !== 1 || auswahl.some(a => a.length !== 1)) return unklar;
    const [id] = ids;
    const v = daten.shop.find(v => String(v.id) === id);
    if (!v?.available) return unklar;
    return v.price === preis ? null : 'FESTPREIS_IM_TEXT_FALSCH';
  }
  const preise = new Set(daten.shop.filter(v => v.available).map(v => v.price));
  if (!preise.has(preis)) return 'FESTPREIS_IM_TEXT_FALSCH';
  return preise.size === 1 ? null : unklar;
}

export function filmpreis(post, p, beginn, jetzt, basis) {
  const medien = Array.isArray(post.media) ? post.media : [];
  const pfade = medien.map(url => typeof url === 'string' ? url.split('?')[0] : null);
  const kandidaten = filme.filter(f => post.uuid === f.uuid || pfade.includes(f.pfad) || post.mediaSha256 === f.hash);

  // Nur selbständige Preiszeilen der DE-/FR-Vorlage. Keine Versandgrenzen aus dem Fliesstext.
  const zeilen = typeof post.text === 'string'
    ? post.text.split(/\r?\n/).map(z => z.trim())
      .filter(z => /(?:^|[·|]\s*)(?:(?:ab|à partir de)\s+)?CHF\b/iu.test(z)) : [];
  if (!kandidaten.length && !zeilen.length) return [];
  const daten = angebot(p, beginn, jetzt, basis);
  const hinweise = [];
  if (kandidaten.length) {
    const [f] = kandidaten;
    const id = v => 'gid://shopify/ProductVariant/' + v.id;
    const treffer = daten?.shop.filter(v => id(v) === f.variante || v.sku === f.sku);
    if (kandidaten.length !== 1 || pfade.length !== 1 || pfade[0] !== f.pfad || post.mediaSha256 !== f.hash ||
        p?.id !== f.produkt || treffer?.length !== 1 || id(treffer[0]) !== f.variante || treffer[0].sku !== f.sku) {
      hinweise.push('FILMPREIS_UNBEKANNT');
    } else {
      if (!treffer[0].available) hinweise.push(f.skuHinweis);
      if (daten.minimum !== null && daten.minimum !== f.abRappen) hinweise.push('AB_PREIS_IM_FILM_FALSCH');
    }
  }
  if (daten?.minimum === null) hinweise.push('KEINE_KAUFBARE_VARIANTE');
  if (zeilen.length) {
    const [kopf, ...zusatz] = zeilen[0].split(/[·|]/).map(s => s.trim());
    const m = /^(?:(ab|à partir de)\s+)?CHF\s+(\d+)[.,](\d{2})$/iu.exec(kopf);
    const preis = m ? Number(m[2]+m[3]) : NaN;
    const weitererPreis = zusatz.some(s => /\bCHF\b/iu.test(s) &&
      !/^(?:Gratis[ -]?Versand\s+ab|Livraison\s+(?:gratuite|offerte)\s+(?:dès|à partir de))\s+CHF\s+50(?:[.,]00)?(?:\s+nach Rabatt)?$/iu.test(s));
    if (!daten || zeilen.length !== 1 || weitererPreis || !Number.isSafeInteger(preis) || preis <= 0)
      hinweise.push(unklar);
    else if (daten.minimum !== null) {
      if (m[1]) {
        if (daten.minimum !== preis) hinweise.push('AB_PREIS_IM_TEXT_FALSCH');
      } else {
        const fehler = festpreis(post, daten, preis);
        if (fehler) hinweise.push(fehler);
      }
    }
  }
  return hinweise;
}
```
