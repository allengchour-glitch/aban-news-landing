# Reichweite über Kategorien — gemessen 2.1.2027

Alles **nur lesend** gemessen, bis auf einen Eingriff: zehn Kategorien sind aus dem
Google-Index genommen (`seo.hidden = 1`), umkehrbar, 10 von 10 zurückgelesen.

## Drei Null-Befunde: die Suchmaschinen-Felder sind gepflegt

| gemessen | Ergebnis |
|---|---|
| 65 709 aktive Produkte | **6 843 ohne `seo.title`**, 0 ohne `seo.description` |
| 1 793 Kategorien | 13 ohne `seo.title`, 35 ohne `seo.description`, 16 ohne Text |
| 26 Kategorien mit `seo.hidden` | 23 von 25 internen Hilfslisten sind gesperrt |

### 🚨 Die 6 843 fehlenden SEO-Titel kosten nichts — nicht anfassen
Die Lücke sieht nach Mangel aus, ist aber keiner. `snippets/meta-tags.liquid` Zeile 191
hängt den Shop-Namen an, wenn der Titel ihn nicht enthält:

```liquid
{%- unless page_title contains shop.name %} &ndash; {{ shop.name }}{% endunless -%}
```

GEMESSEN: `shop.name` ist `LuxeStyle`. Der **Fallback-Titel** ist median 61 Zeichen lang,
1,6 % über Googles Kappgrenze von 70. Ein **gesetzter** `seo.title` ist median 55 Zeichen,
1,0 % darüber. Das angehängte ` – LuxeStyle` (12 Zeichen) ist sogar **drei Zeichen kürzer**
als das Suffix ` | LuxeStyle CH` (15), das `automation/seo_catalog_fix.py` schreibt.
Beispiel: `Kristallspitzen-Set 8-teilig in Holzbox – LuxeStyle`.
→ **6 843 Produkte wurden NICHT angefasst.** Dieselbe Klasse wie der Lieferzeit-Befund:
erst messen, was die Seite wirklich ausliefert.

Die 35 Kategorien ohne Meta-Beschreibung sind durchweg interne Hilfslisten
(«Startseite Pool Streetwear», «Warenkorb-Ergänzung»), die gar nicht ranken sollen.

## 🚨 Der echte Befund: Kategorien ohne jeden internen Link

Zuerst nur die Menüs gezählt (`main-menu`, `footer`, `customer-account-main-menu`,
1 463 Links, 815 Kategorien) — das ergab 949 «unverlinkte». **Die Zahl war falsch.**
Zwei weitere Verlinkungswege mussten geprüft werden:

1. **Unterfilter-Chips.** Drei Dateien des Live-Themes `217034654087` lesen die Metafelder
   `lux.unterfilter` und `lux.eltern`: `sections/lx-collection-details.liquid`,
   `sections/lx-collection-welten.liquid`, `snippets/lx-kopf-chips.liquid`.
   **424 Kategorien sind als Chip-Kind verlinkt, 379 tragen ein `lux.eltern`.**
   (Der Skill `kategorien-nach-google` sagt, die Chips erschienen nur im Theme-Entwurf
   `212498841991` — das stimmt seit dem Theme-Wechsel vom 26.12. nicht mehr.)
2. **Startseite und Templates.** Alle 245 Template-, Section- und Snippet-Dateien
   durchsucht: **53 der vermeintlich verwaisten Kategorien kommen dort doch vor**
   (`lx-home-hell.liquid`, `lux-assistent.liquid`, `luxe-studio.liquid` …).

| | |
|---|---:|
| Kategorien gesamt | 1 793 |
| im Menü verlinkt | 815 |
| als Chip-Kind oder mit `lux.eltern` | 424 / 379 |
| in Startseite oder Templates | +53 |
| **nirgends verlinkt, mit Ware, nicht gesperrt** | **631** |
| davon **ohne jeden echten Besuch** in 90 Tagen | **595** |

«Echter Besuch» = `utm_source='chatgpt.com'` oder `referrer_source='search'`; der
Menschenfilter von Shopify ist unbrauchbar.

## ✅ LIVE: zehn Dubletten aus dem Index (10 von 10 zurückgelesen)

Nur Fälle genommen, bei denen der Beleg wasserdicht ist — 0 Besuch **und** eine
gepflegte Nachfolgerin oder ein abgelaufenes Ereignis:

| Kategorie | Artikel | Grund |
|---|---:|---|
| `bestseller-unter-50` | 84 672 | mehr Artikel als der Shop hat, kein Suchbegriff |
| `🎁-geschenke-bis-chf-30-alt-20261010` | 11 182 | ausrangiert, Nachfolgerin hat Besuch |
| `geschenke-unter-30` | 6 339 | unfokussierte Dublette zu `🎁-geschenke-bis-chf-30` |
| `sommer-2026` | 3 795 | Jahreszahl, `sommer` hat Besuch |
| `hype-2026` | 732 | Jahreszahl, abgelaufen |
| `halloween-2026` | 326 | **dieselben 326 Artikel** wie `halloween` (59 Besuche) |
| `wm-fussball-2026` | 27 | Ereignis vorbei |
| `vatertag-2026-papa` | 9 | Ereignis vorbei |
| `us-summer-2026` | 6 | Jahreszahl, abgelaufen |
| `black-friday-2026` | 2 | Ereignis vorbei |

`seo.hidden` ist `number_integer` mit Wert `1` (Typ von den 26 bestehenden abgelesen).
Rücknahme: Wert auf `0` setzen oder das Metafeld löschen; Vorzustand in `vorher.json`.

### Bewusst NICHT gesperrt
`elektronik-gadgets` (7 407), `elektronik-computer` (6 891), `beauty-selfcare` (5 895),
`sub-uhren` (4 706), `premium-marken-lager` (7 496), `💎-premium-ab-chf-80` (9 469).
Das sind **echte Warengruppen** mit 0 Besuch. Meine Faustregel «über 3 000 Artikel = kein
Suchbegriff» trifft auf sie nicht zu: «Elektronik & Computer» gibt jemand ein.
Sie gehören eher ins Menü als aus dem Index — das ist ein Entscheid des Besitzers.

## 36 Kategorien bringen Besuch, obwohl sie nirgends verlinkt sind
Darunter `nachtwaesche-pyjamas` (11), `wanddeko` (5), `lockenstaebe` (5),
`nagellampen-uv-led` (5), `wasserfester-schmuck` (4) — und, bemerkenswert, **`rizinusoel`**
(die einzige rankende Nische des Shops, 6 Artikel) sowie **`🎁-geschenke-bis-chf-30`**,
auf das drei der eben gesperrten Dubletten verweisen.
→ ChatGPT und Google finden sie über die Sitemap, nicht über interne Links.
**Nichts daran geändert:** Die passende Elternkategorie zuzuordnen ist Handarbeit über 36
Fälle, und zusammen tragen sie nur rund 73 Besuche in 90 Tagen. Eine Änderung am Menü wäre
der sichtbarste Eingriff im ganzen Shop und steht mitten in der Saisonumstellung
(Valentinstag, Fasnacht) — ohne Not nicht angebracht.

## 🚨 Ein Falschtreffer im eigenen Filter, selbst gefunden
Mein Muster für «interne Hilfsliste» (`^…|pool-`) erfasste `pool-schwimmen` (327 Artikel)
und `pool-sonnenschutz-gartenmoebel` (31) — **echte Swimmingpool-Kategorien**, keine
Startseiten-Pools. Nichts gesperrt. Ein Namensmuster ist ein Vorfilter, kein Urteil.

## Technik, die nicht im Gedächtnis stand
- ShopifyQL: die Spalte heisst **`landing_page_path`**, nicht `landing_page`
  (auch `landing_page_url`, `landing_page_type`, `utm_source`, `referrer_source`;
  `first_landing_page` gibt es nicht). Werte von `landing_page_type` sind gross:
  `'Product'`, `'Collection'`, `'Homepage'`.
- **`parseErrors` ist ein Skalar** (String-Liste), kein Objekt: `parseErrors{code message}`
  wird mit «Selections can't be made on scalars» abgelehnt. Ohne es zu lesen sieht ein
  Tippfehler im Spaltennamen wie `Cannot read properties of null` aus.
- `Menu` hat **kein** Feld `itemsCount`.

## Ungemessen
Ob das Sperren der zehn Seiten die echten Kategorien im Index besser stellt. Crawl-Budget
ist bei 65 709 Produkten plausibel ein Thema, aber von hier nicht messbar.

---

# Nachtrag 2.1.2027 abends: die Agenten-Schnittstelle läuft, und sie kann kaufen

Der Befund oben hielt fest, dass `/.well-known/ucp` antwortet. Jetzt auch gemessen, **was**
dahinter steht. Der MCP-Endpunkt `https://luxestyle.ch/api/ucp/mcp` antwortet auf
`tools/list` und bietet **14 Werkzeuge**:

| Gruppe | Werkzeuge |
|---|---|
| Suchen und Ansehen | `search_catalog`, `lookup_catalog`, `get_product` |
| Warenkorb | `create_cart`, `get_cart`, `update_cart`, `cancel_cart` |
| **Kaufen** | `create_checkout`, `get_checkout`, `update_checkout`, **`complete_checkout`**, `cancel_checkout` |
| Danach | `get_order`, `ask_business` |

→ **Der Agenten-Kaufweg ist technisch offen.** Ein Assistent kann im Namen einer Kundin
suchen, in den Warenkorb legen und den Kauf abschliessen, ohne dass jemand die Seite öffnet.
Für den Shop ist das der Kanal, über den ohnehin am meisten verkauft wird (ChatGPT, 6 von 19
Käufen seit dem 5.12.) — er ist also nicht nur auffindbar, sondern bedienbar.

## Was von hier NICHT prüfbar ist
Ein Aufruf von `search_catalog` wird abgewiesen:

> `UCP discovery failed` · `profile_unreachable` · «Unable to fetch agent profile: Http error»

Die Schnittstelle verlangt im Feld `meta.ucp-agent.profile` die **erreichbare Adresse eines
Agentenprofils** und holt sie ab. **Das ist richtig so, kein Mangel:** der Shop prüft, wer
fragt, bevor er einen Kaufweg öffnet. Diese Sitzung hat kein solches Profil und soll auch
keines veröffentlichen.

**Offen bleibt damit, was ChatGPT als Suchergebnis wirklich sieht** — Reihenfolge, Preise,
Verfügbarkeit, und ob die Texte dort sinnvoll ankommen. Wer das messen will, braucht ein
echtes, veröffentlichtes Agentenprofil; ohne das ist jede Aussage darüber eine Vermutung.

**Nicht verwechseln:** Die Produktseiten bleiben für diese Sitzung gesperrt (Cloudflare, 429).
Erreichbar waren nur `robots.txt`, `agents.md`, die Sitemap und die UCP-Dateien.
