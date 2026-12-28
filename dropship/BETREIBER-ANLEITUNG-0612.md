> **Seite im Chat (nur du kannst sie öffnen, Haken werden gespeichert):** https://claude.ai/artifact/CuYactH1zoWnBhLJeajYYe — Quelle `dropship/betreiber-seite/items.json`, Bau `automation/betreiber_seite/klickliste_bauen.py` (Anleitung in `dropship/betreiber-seite/LIESMICH.md`).

# Betreiber-Anleitung 06.12.2026 (aus dem Workflow `wf_6e41ede8-734` + Nachträgen)

Erzeugt aus dem Inventar aller offenen Punkte; **nur was du selbst tun musst**. Die Seite im Chat zeigt die wichtigsten, hier steht alles. Stand 06.12.2026 15:00 UTC; was inzwischen erledigt ist, steht im Journal.

**Heute getan (Sitzung):** Index-Runde 8 (10 Links, Ledger +16), PR #3331 auf main-Stand gebracht, PR #3336 geschlossen (main hat die Zeitbombe selbst behoben), Groq-Konten gemessen (`GROQ-SCHLÜSSEL`-Ampel).


## Heute


### Groq auf «Developer» stellen (Text-KI für den Import) _(ca. 3 Min.)_

Deine fünf Groq-Schlüssel sind nur **zwei Konten**. Mehrere Konten gegen die Limits verbietet Groq (Sperre ohne Vorwarnung möglich), und ab **14.12.** gibt es gratis nur noch 100 Anfragen pro Tag und Modell. «Developer» hat **keine Grundgebühr**, rechnet nach Verbrauch ab und ist je Text voraussichtlich 2–3× günstiger als Kimi (Listenpreis, rund CHF 0.001 pro Produkt).


**Mein Vorschlag:** Ja, auf «Developer» stellen und ein Monatslimit von 20 USD setzen. Ich ändere nichts am Code; die Schlüssel bleiben dieselben.

1. https://console.groq.com/settings/billing öffnen (mit dem Konto, in dem die Schlüssel 1, 2, 4 und 5 liegen; unter «Settings → Organization» muss die Organisations-ID auf `…s9vb` enden).
2. «Upgrade» wählen, Zahlungsmittel eintragen (Kreditkarte oder SEPA).
3. Unter «Settings → Limits» ein **Spend Limit** setzen (Vorschlag 20 USD pro Monat).
4. Unten auf dieser Karte «Ja, umstellen» antippen. Ich messe danach selbst, ob die Limits gestiegen sind.

Links: [Groq Abrechnung](https://console.groq.com/settings/billing) · [Groq Bedingungen (AUP)](https://console.groq.com/docs/legal/ai-policy)


_Danach prüfe ich:_ Die Ampelzeile «GROQ-SCHLÜSSEL» nennt beim Konto «Developer ✓» (Limit laut Groq-Doku 500'000/Tag, bei uns noch nie beobachtet) statt «Gratis» (heute 1'000/Tag, ab 14.12. laut Groq-Mail 100/Tag); nach deinem «Ja» messe ich es sofort selbst (Befehl `groq_schluessel_status.mjs --tarif-messen`), sonst misst es der Aufseher einmal am Tag selbst. Das Zweitkonto (Schlüssel 3) lasse ich bis zu deiner Antwort unverändert.


### Etsy-Rechnung CHF 1.26 bezahlen _(ca. 2 Min.)_

Sonst sperrt Etsy das Konto (Frist 22.12.).

1. Am PC oder Handy im Browser https://www.etsy.com/your/account/billing öffnen (anmelden) und prüfen, ob die NEUE Kreditkarte (seit 13.10.) hinterlegt ist; sonst «Update your card on file» und die neue Karte eintragen.
2. https://www.etsy.com/your/bill/payments öffnen (Etsy-Mail-Link). Alternativ: Shop Manager → Finances → Payment account.
3. Unter «Amount due» auf «Pay now» tippen, den Betrag (CHF 1.26) wählen, die Zahlart wählen, «Submit Payment» antippen.
4. Fragt die Bank nach einer Bestätigung (Banking-App/SMS), bestätigen.
5. Optional: Autobilling aktivieren, dann zieht Etsy offene Beträge am 1. des Monats selbst ab (Hilfe: «enroll in autobilling»).

_Danach prüfe ich:_ Sitzung: Gmail-Suche from:etsy.com seit 06.12. (Zahlungsbestätigung, keine neue «WICHTIG»-Mail); Betreiber sieht «Amount due 0».


### Google-Schaufenster (PR #3331) mergen _(ca. 2 Min.)_

Ändert nur Regeldatei, Tests und Doku; wirkt erst nach «aufnehmen» (bis 196 Randprodukte verlassen den Google-Kanal, 87 mit Besuchen kommen zurück). **Ich habe den Zweig schon auf den Stand von main gebracht; PR #3336 (alter Zeitbomben-Fix) habe ich geschlossen, weil main ihn selbst behoben hat.** Frist 27.12.

1. https://github.com/allengchour-glitch/aban-news-landing/pull/3331 öffnen und ganz nach unten scrollen.
2. Prüfpunkt «tests» muss grün sein (die drei «Workers Builds …» dürfen rot sein, sie sind auch auf main rot). Ist er noch gelb: 5 Minuten warten.
3. «Ready for review» antippen, dann «Merge pull request» und «Confirm merge».

Links: [PR #3331](https://github.com/allengchour-glitch/aban-news-landing/pull/3331)


_Danach prüfe ich:_ Ich prüfe, dass der PR gemergt ist, die Aktion gmc-schaufenster erfolgreich läuft (höchstens 78'000 Varianten) und messe am 17.12. die Besuche der zurückgeholten Produkte.


### Google-Index: 10 Seiten beantragen (Runde 8) _(ca. 10 Min.)_

Je Link: Search Console öffnet die Seite → «Indexierung beantragen» → Test abwarten (1–2 Min.). Bei «Kontingent überschritten» stoppen. Die Seiten stehen schon im Verzeichnis, die nächste Runde nimmt sie nicht noch einmal.

1. Jeden der zehn Links öffnen, «Indexierung beantragen» antippen, den Test abwarten, nächster Link.
2. Kommt «Kontingent überschritten»: aufhören, den Rest nimmt die nächste Runde.

Links: [1. Klemmbausteine-Weihnachtsratgeber](https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=cil4tM06qwIPnD-Ah3mHgQ&utm_medium=link&utm_source=api) · [2. Satin-Kleider](https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=oDxqO6WaiTgpjMGktiKd7Q&utm_medium=link&utm_source=api) · [3. Geschenkideen](https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=ifx4tqkYEQ_vHALX1ZUe7Q&utm_medium=link&utm_source=api) · [4. Herrenuhr-Guide](https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=YAjqSMXFCqFXgvf8NkVqPA&utm_medium=link&utm_source=api) · [5. Winterjacken](https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=E0NPfU0eWlHFtuRv0eRKQA&utm_medium=link&utm_source=api) · [6. Herren-Jeans Loose](https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=vVDhvnmXNcWYUhva1ap7Pw&utm_medium=link&utm_source=api) · [7. Smartwatches](https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=TS9SrvmINr3AOc1XPFB6qQ&utm_medium=link&utm_source=api) · [8. Hoodies-Ratgeber](https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=w9g8ak_xrnv7CR3c9AKrcA&utm_medium=link&utm_source=api) · [9. Rizinusöl](https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=a3heQ--Mx3hJXdDfFPPOUg&utm_medium=link&utm_source=api) · [10. Halskrausen](https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=oMw732Muq5NUKrHuyJlPow&utm_medium=link&utm_source=api)


_Danach prüfe ich:_ Nachmessung am 09.12. (Index-Status der zehn Seiten).


### Meta: Identitätsprüfung des Werbekontos _(ca. 5 Min.)_

Ohne sie liefert keine Meta-Anzeige aus (Werbetest CHF 100, Konto 1009159934884793).

1. Am Handy im Browser mit dem Facebook-Login anmelden, dem das Werbekonto «Luxestyle.ch» (1009159934884793) gehört, dann öffnen: https://business.facebook.com/latest/settings/authorizations_verifications?verification_type=GENERIC_UNIVERSAL_REGULATORY&verification_tab=business_portfolio . Erwartet: Seite «Autorisierungen und Verifizierungen». Wirkt sie abgeschnitten: Browser-Menü «Desktop-Website» oder PC nehmen (Meta verlangt die Verifizierung teils am Computer).
2. Das Werbekonto «Luxestyle.ch» wählen und den Status lesen: «Wird überprüft», «Verifizierung erfolgreich», «Weitere Informationen erforderlich», «Verifizierung nicht erfolgreich» oder nur die Schaltfläche «Verifizierung starten».
3. «Wird überprüft»: nichts tun, nichts nochmals einreichen. Meta aktualisiert normalerweise innerhalb von 2 Werktagen (spätestens Di 08.12.). Weiter mit Schritt 6.
4. Nur «Verifizierung starten»: antippen, «Dich selbst verifizieren» wählen (Einzelunternehmen ohne Handelsregister = Person), Land «Schweiz», Ausweisart wählen, Ausweisfoto hochladen, «Senden». Name/Adresse müssen genau zum Ausweis passen. Captcha oder Code per SMS/Anruf ausführen, falls verlangt. «Eine Organisation verifizieren» nur, wenn Firmenunterlagen vorliegen.
5. «Weitere Informationen erforderlich» oder «nicht erfolgreich»: die Erklärung im Status lesen, das Problem beheben (meist Name/Adresse passen nicht zum Ausweis, Foto unleserlich) und neu einreichen; dieselben Angaben unverändert nochmals zu senden ändert meist nichts. Hilfe: https://www.facebook.com/business/help/1002318563746662/
6. Der Sitzung schreiben: «Meta verifiziert» (Status «Verifizierung erfolgreich») oder den Status-Wortlaut mit Einreichdatum bzw. Screenshot. Die Sitzung macht dann genau einen Anzeigen-Versuch.
7. Alternativer Einstieg nur am Computer: Werbeanzeigenmanager -> Werbeeinstellungen -> «Verifizierungen und Werbetransparenz»: https://adsmanager.facebook.com/adsmanager/manage/advertising_settings/beneficiary_payer

```
Meta verifiziert   (oder: Meta Status: <Wortlaut>, eingereicht am <TT.MM.>)
```


_Danach prüfe ich:_ Betreiber-Wort oder Status-Screenshot; danach list_meta_ads zeigt in Gruppe 120254915757720202 die neue Anzeige (nach dem Einschalten ACTIVE), preview_meta_ad rendert sie, meta_campaign_insights (heute) zeigt nach 2-3 h Impressionen > 0, …


### Stunden-Routine wieder einschalten _(ca. 2 Min.)_

Steht seit 26.10. auf AUS; sie startet tote Prozesse nach einem Neustart.

1. Am Handy oder PC https://claude.ai/code/routines öffnen (mit dem Konto angemeldet, das die Routinen angelegt hat).
2. In der Liste die Routine «LuxeStyle Aufseher-Keepalive (stündlich) — Grind AN seit 01.10. (4 Runner, Grow aktiv)» antippen (steht auf pausiert/aus).
3. Oben auf der Detailseite den Ein/Aus-Schalter einschalten (laut Claude-Doku: «on/off switch at the top of the page to pause or resume the schedule»).
4. Prüfen: Die Seite zeigt wieder einen nächsten Lauf (Minute :07 der nächsten Stunde).

_Danach prüfe ich:_ Sitzung: get_trigger trig_01Uy3zVefXbzCZn9Dr2qvkwh zeigt enabled true und next_run_at in der Zukunft; nach der nächsten vollen Stunde last_fired_at jünger als 26.10. (Commit-Autor luxe-keepalive im git log).


### Kaufmessung einbauen (eigenes Pixel) _(ca. 10 Min.)_

Google Ads und GA4 sehen heute keinen einzigen Kauf (0 in 28 Tagen). Ein eingefügtes Pixel behebt beides, ist mit einem Klick («Trennen») rückgängig und ändert weder Theme noch Google-Konten.

1. Entscheid (Standard: JA zu Weg B, dem eigenen Pixel). Gründe: ein Einfügen, mit einem Klick («Trennen») rückgängig, ändert weder Theme noch Google-Konten und behebt GA4 UND «Kauf» zugleich; bei 3 Käufen pro 7 Tage zählt jede Bestellung. Weg A (Verkaufskanäle > Google & YouTube mit dem Ads-Konto 719-826-3241 neu verbinden) ist Shopifys eigener Weg, setzt aber voraus, dass das Google-Konto der App Administrator von 719-826-3241 ist (nicht gemessen), stellt die App von AW-18174567886 um (Folgen für die Merchant-Center-/Feed-Verknüpfung nicht gemessen) und sendet GA4 nichts, solange GA4 nicht zusätzlich in der App verbunden wird. Weg A nur nehmen, wenn Weg B im Echtkauf scheitert.
2. Vorher prüfen (1 Minute, schützt vor Doppelzählung): Shopify-Admin > Verkaufskanäle > Google & YouTube > Einstellungen, Abschnitt zu Google Analytics. Ist dort eine Property verbunden, melde es mir und ändere nichts. Ist nichts verbunden (so gemessen), verbinde GA4 dort NICHT: Klick 1 der Anleitung vom 05.12. entfällt wegen dieses Pixels.
3. Öffne https://admin.shopify.com/store/au3j0y-hq/settings/customer_events (Menü: Einstellungen > Kundenereignisse), am besten am PC. Sichtbar: die Reiter «Partner-Pixel» und «Eigene Pixel». Im Reiter «Eigene Pixel» nachsehen: Gibt es dort schon ein Pixel mit Google-, GA4- oder gtag-Code (per API nicht lesbar, nicht gemessen)? Dann KEIN zweites anlegen, sondern es mir melden.
4. Auf «Eigenes Pixel hinzufügen» tippen, als Namen LuxeStyle Kaufmessung eintragen, «Pixel hinzufügen» bestätigen.
5. Im Code-Feld alles Vorhandene löschen und den Einfüge-Text dieser Karte vollständig einfügen (alles markieren, kopieren, kein Zeichen ändern). Den Bereich «Kundendatenschutz» NICHT ändern (Standard bleibt).
6. Oben rechts «Speichern», danach «Verbinden». Sichtbar danach: beim Pixel LuxeStyle Kaufmessung der Status «Verbunden».
7. Test ohne Bestellung: auf Handy oder PC https://luxestyle.ch/?lxtest=1 öffnen und 10 Sekunden warten. Dann in Google Analytics (Property luxestyle) Berichte > Echtzeit öffnen (https://analytics.google.com/analytics/web/#/p561291627/realtime/overview), Karte «Ereignisanzahl nach Ereignisname»: lx_pixel_test muss mit 1 erscheinen (bis 1 Minute Verzögerung; alternativ Verwalten > DebugView). Erscheint nichts: Status «Verbunden» prüfen, Werbeblocker ausschalten, dann mir melden.
8. Mir «Kaufmessung verbunden» schreiben. Mehr musst du nicht tun: Ich prüfe lesend, sobald die nächste echte Bestellung eintrifft, und melde, ob sie in GA4 und im Ads-Konto angekommen ist (Rückweg jederzeit: Pixel > «Trennen»).

```
/* LuxeStyle Kaufmessung v1 (Stand 06.12.2026)
   Wo: Shopify-Admin > Einstellungen > Kundenereignisse > Eigene Pixel > Pixel hinzufuegen
   Was: sendet NUR den abgeschlossenen Kauf (checkout_completed) an
        1) Google Analytics 4: Ereignis "purchase" an G-YJXJVC5KRX (Datenstrom luxestyle.ch)
        2) Google Ads: Conversion "Kauf" an AW-18193126949/FqGnCJOgvJodEKWslOND (Konto 719-826-3241)
   Bewusst NICHT enthalten: page_view, view_item, add_to_cart, begin_checkout. Die Google-App liefert die
   Seitenaufrufe schon; die Pixel-Sandbox hat keine Cookies, jede dort gesendete Seite waere in GA4 eine neue Sitzung.
   Doppelzaehlschutz: transaction_id = Shopify-Bestell-ID (GA4 und Google Ads erkennen denselben Kauf wieder).
   Aus-Schalter: Kundenereignisse > dieses Pixel > "Trennen". Der Code bleibt gespeichert. */

const GA4_ID = 'G-YJXJVC5KRX';
const ADS_ID = 'AW-18193126949';
const ADS_LABEL = 'FqGnCJOgvJodEKWslOND';
const GA4_SENDEN = true;   // false = GA4 aus
const ADS_SENDEN = true;   // false = Google Ads aus (z. B. wenn der Kauf spaeter aus GA4 in Google Ads importiert wird)
const LOG = false;         // true = jede gesendete Nutzlast in die Browser-Konsole schreiben (nur zum Testen)
const SITE = 'https://luxestyle.ch';

window.dataLayer = window.dataLayer || [];
function gtag() { window.dataLayer.push(arguments); }

// gtag.js laden (Shopify-Umschreibung von <script src=...>, siehe Hilfe "Creating custom pixel code")
const skript = document.createElement('script');
skript.async = true;
skript.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA4_ID;
document.head.appendChild(skript);

gtag('js', new Date());
// Shopify startet dieses Pixel nur, wo die Einstellung "Kundendatenschutz" es erlaubt (CH: ohne Einwilligung; LI/EWR: erst nach Zustimmung).
gtag('consent', 'default', { ad_storage: 'granted', analytics_storage: 'granted', ad_user_data: 'granted', ad_personalization: 'granted' });

function zahl(m) {
  const v = (m !== null && typeof m === 'object') ? m.amount : m;
  const n = Number(v);
  return isFinite(n) ? n : 0;
}
function rund(n) { return Math.round(n * 100) / 100; }
function ziffern(id) { return String(id === undefined || id === null ? '' : id).replace(/^gid:\/\/shopify\/[A-Za-z]+\//, ''); }
async function cookie(name) {
  try { const v = await browser.cookie.get(name); return v ? String(v) : ''; } catch (e) { return ''; }
}
// _ga = "GA1.1.<zahl>.<zahl>"  ->  client_id "<zahl>.<zahl>" (so bleibt der Kauf beim bekannten GA4-Nutzer)
function gaKlient(c) { const t = String(c || '').split('.'); return t.length >= 4 ? t[2] + '.' + t[3] : ''; }
// _gcl_aw = "GCL.<sekunden>.<gclid>"; nur Klicks der letzten 30 Tage (= Rueckschaufenster der Aktion "Kauf")
function gclidAusCookie(c) {
  const t = String(c || '').split('.');
  if (t.length < 3 || t[0] !== 'GCL') return '';
  const alterSek = Date.now() / 1000 - Number(t[1]);
  return (alterSek >= 0 && alterSek <= 30 * 86400) ? t.slice(2).join('.') : '';
}
function melde(was, nutzlast) { if (LOG) console.log('LX Kaufmessung', was, JSON.stringify(nutzlast)); }

analytics.subscribe('checkout_completed', async (event) => {
  try {
    const co = event && event.data && event.data.checkout;
    if (!co) return;
    const bestellId = ziffern((co.order && co.order.id) || co.token || event.id);
    const waehrung = co.currencyCode || (co.totalPrice && co.totalPrice.currencyCode) || 'CHF';
    const versand = zahl(co.shippingLine && co.shippingLine.price);
    const steuer = zahl(co.totalTax);
    const gesamt = zahl(co.totalPrice);
    const wert = rund(co.subtotalPrice ? zahl(co.subtotalPrice) : Math.max(0, gesamt - versand - steuer)); // ohne Versand, ohne Steuer
    if (!bestellId || !(wert > 0)) { melde('uebersprungen', { bestellId: bestellId, wert: wert }); return; }

    const marke = 'lx_kauf_' + bestellId;
    let schon = false;
    try { schon = !!(await browser.localStorage.getItem(marke)); } catch (e) {}
    if (schon) return;

    const positionen = (co.lineItems || []).map((li, i) => {
      const v = (li && li.variant) || {};
      const p = v.product || {};
      const menge = Math.max(1, Number(li && li.quantity) || 1);
      const zeile = zahl(li && li.finalLinePrice);   // nach Rabatt, ganze Zeile
      const o = {
        item_id: 'shopify_ZZ_' + ziffern(p.id) + '_' + ziffern(v.id),   // gleiche Kennung wie im Google-Merchant-Feed
        item_name: p.title || (li && li.title) || '',
        price: zeile > 0 ? rund(zeile / menge) : rund(zahl(v.price)),
        quantity: menge,
        index: i
      };
      if (v.title && v.title !== 'Default Title') o.item_variant = v.title;
      if (p.type) o.item_category = p.type;
      return o;
    });
    const kupon = (co.discountApplications || []).map((d) => d && d.title).filter(Boolean).join(',').slice(0, 100);
    const neu = co.order && co.order.customer ? co.order.customer.isFirstOrder : null;

    const klient = gaKlient(await cookie('_ga'));
    const gclid = gclidAusCookie(await cookie('_gcl_aw'));

    if (GA4_SENDEN) {
      const konfig = {
        send_page_view: false,
        page_title: 'Bestellung abgeschlossen',
        page_location: SITE + '/bestellung-abgeschlossen' + (gclid ? '?gclid=' + encodeURIComponent(gclid) : '')
      };
      if (klient) konfig.client_id = klient;
      const kauf = { send_to: GA4_ID, transaction_id: bestellId, value: wert, currency: waehrung, tax: rund(steuer), shipping: rund(versand), items: positionen };
      if (kupon) kauf.coupon = kupon;
      if (neu === true || neu === false) kauf.customer_type = neu ? 'new' : 'returning';
      gtag('config', GA4_ID, konfig);
      gtag('event', 'purchase', kauf);
      melde('GA4 purchase', kauf);
    }
    if (ADS_SENDEN) {
      const conv = { send_to: ADS_ID + '/' + ADS_LABEL, value: wert, currency: waehrung, transaction_id: bestellId };
      if (neu === true || neu === false) conv.new_customer = neu;
      gtag('config', ADS_ID, { send_page_view: false });
      gtag('event', 'conversion', conv);
      melde('Ads conversion', conv);
    }
    try { await browser.localStorage.setItem(marke, String(Date.now())); } catch (e) {}
  } catch (fehler) {
    console.error('LX Kaufmessung: Fehler', fehler);
  }
});

// Selbsttest ohne Bestellung: nur Aufrufe mit ?lxtest=1 in der Adresse senden ein GA4-Testereignis (Admin > DebugView).
analytics.subscribe('page_viewed', (event) => {
  try {
    const q = (event && event.context && event.context.document && event.context.document.location && event.context.document.location.search) || '';
    if (!/[?&]lxtest=1(&|$)/.test(q)) return;
    gtag('config', GA4_ID, { send_page_view: false, debug_mode: true, page_location: SITE + '/lxtest', page_title: 'LX Pixel-Test' });
    gtag('event', 'lx_pixel_test', { send_to: GA4_ID, debug_mode: true, pixel_version: 'kaufmessung-v1' });
    melde('Testereignis lx_pixel_test', {});
  } catch (fehler) {
    console.error('LX Kaufmessung (Test): Fehler', fehler);
  }
});
```


_Danach prüfe ich:_ (a) Test: Du siehst lx_pixel_test sofort in der GA4-Echtzeit; ich bestätige am Folgetag mit Opus ga4_report (dimension event, days 2): lx_pixel_test >= 1 (Standardberichte hinken bis zu 24 h nach; ga4_realtime liefert heute nur aktive Nutzer nach Land, keine …


### Google Ads: YouTube-Abos nicht als Kauf zählen _(ca. 3 Min.)_

Eine Aktion steht noch auf «primär» und verfälscht die Berichte (Klick 1 war nur halb erledigt).

1. Am PC (am Handy: Browser-Menü «Desktop-Website») https://ads.google.com/aw/conversions?__c=7198263241 öffnen; öffnet sich das Konto nicht direkt: https://ads.google.com und das Konto 719-826-3241 wählen.
2. Linkes Menü «Ziele» (in der Hilfe «Zielvorhaben») -> «Conversions» -> «Zusammenfassung».
3. In der Tabelle das Ziel mit der Aktion «YouTube channel subscriptions» suchen und «Ziel bearbeiten» (bzw. die Aktion antippen und «Einstellungen bearbeiten») wählen.
4. Bei «Optimierung der Conversion-Aktion» (älter «Ziel- und Aktionsoptimierung») von «Primär» auf «Sekundär (nur beobachten)» stellen, danach «Fertig» und «Speichern».
5. Kontrolle: in der Zusammenfassung zeigt «YouTube channel subscriptions» in der Spalte «Primäre Aktion» «Nein», «Kauf» weiterhin «Ja». «YouTube follow-on views» ist schon sekundär: nichts tun.

_Danach prüfe ich:_ google_ads_query FROM conversion_action: include_in_conversions_metric = false für 7704161997, «Kauf» (7840141331) bleibt true.


### Google-Index: 4 Geschenkkarten-Seiten beantragen _(ca. 5 Min.)_

Geschenkkarten und Last-Minute-Ideen sind bis etwa 24.12. verkaufsrelevant.

1. Am Handy oder PC https://search.google.com/search-console öffnen und mit dem Google-Konto anmelden, dem die Property luxestyle.ch gehört.
2. Den ersten der vier Direktlinks aus dem Kasten unten öffnen (er zeigt die URL-Prüfung der Seite pages/geschenkkarte-schweiz). Geht ein Link nicht: im Suchfeld oben die Adresse der Seite einfügen und Enter (Hilfe: «Prüfen Sie die Seiten-URL»).
3. Auf der Prüfergebnisseite lesen, was bei «Seitenindexierung» steht (erwartet: «Gefunden – zurzeit nicht indexiert» oder «URL ist Google nicht bekannt»).
4. «Indexierung beantragen» antippen und warten, bis der Live-Test fertig ist (1–2 Minuten). Erwartet: «Indexierung beantragt». Kommt «Kontingent überschritten» oder eine Fehlermeldung: STOPP, nicht wiederholen, im Chat melden.
5. Dasselbe mit den drei übrigen Links (nur diese 4 URLs, nicht mehr).

```
https://luxestyle.ch/pages/geschenkkarte-schweiz
https://luxestyle.ch/pages/last-minute-geschenkideen-2026
https://luxestyle.ch/products/luxestyle-gutschein
https://luxestyle.ch/pages/warm-durch-den-winter

Direktlinks zur URL-Prüfung (Reihenfolge wie oben):
https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=GynOpI4-nKNPU_bAdsemZw
https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=3KtboMs_S29IJYCtupe2nQ
https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=vH6TADsVkulgpOmHJolsiQ
https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=Dbdh_mvjSq9zZv9H80pEDA
```


_Danach prüfe ich:_ Sitzung: OpenSEO inspect_urls nach 1–3 Tagen für dieselben 4 URLs (coverageState wechselt von «Gefunden – zurzeit nicht indexiert»/«URL ist Google nicht bekannt» auf indexiert); die 4 URLs werden in dropship/_gsc_index_angefragt.tsv eingetragen; Erinnerung …


## Diese Woche


### Ausgleichskasse Bern: Antwort senden (Entwurf liegt bereit) _(ca. 5 Min.)_

Die Kasse führt dich seit 10.06.2026 als Selbständigerwerbenden (Onlineshop und Handel) und verlangt bis 31.01.2027: Kundenquittungen, Belege über Auslagen, Lieferantenrechnungen, Werbematerial, eine Aufstellung der Einnahmen und Ausgaben vom 10.06. bis 31.12.2026 und eine ab 01.01.2027 (Brief vom 09.07.2026; Absender Team Region 3; Name, Adresse und AHV-Nummer gehören nicht ins Repo). Die erste Antwort (zwei Rückfragen: gilt dieselbe Anmeldung auch für die Webseite abannews, UID-Meldung ans BFS) steht als Gmail-Entwurf bereit, der Empfänger ist eingesetzt.

1. Gmail öffnen → «Entwürfe» → «Ihr Schreiben vom 09.07.2026 (Anmeldung Selbständigerwerbende) – Unterlagen und zwei Rückfragen» antippen.
2. Unten Vorname Nachname, Adresse und AHV-Nummer aus dem Brief einsetzen, die Zeile «Hinweis (vor dem Senden löschen) …» löschen, senden.
3. Anhänge im Januar (Betreiber-Wunsch 07.12. «das Anhängen von Shopify»): (a) Kundenquittungen: Shopify-Admin am PC → Bestellungen → Nummer → «Drucken» → «Bestellseite drucken» → «Als PDF speichern», fünf verschiedene Kunden und Monate: #1005, #1014, #1020, #1034, #1050; (b) Belege über Auslagen: Admin → Einstellungen → Abrechnung → Rechnungsverlauf, je Rechnung ab Juni «PDF herunterladen»; (c) Excel «Aufstellung Einnahmen/Ausgaben» (Zwischenstand 07.12. wurde geschickt; Endfassung baut die Sitzung am 02.01. mit `tools/ak_bern_aufstellung.py --kopf <Datei ausserhalb des Repos>`, nie ins Repo; ohne gelbe Zeilen: die Sitzung trägt alle Posten aus den Belegen ein, du musst dafür nichts ausfüllen); (d) CJ-Belege und Werbematerial: Sitzung legt die Liste bereit; alles an eine Antwort auf die erste Mail hängen und bis Freitag 29.01.2027 senden (der 31.01. ist ein Sonntag).
4. Bestätigt die Kasse die UID-Meldung: Mail an uid@bfs.admin.ch, Betreff «Ticket 982485 – Anmeldebestätigung Ausgleichskasse», Text «Guten Tag, wie von Ihnen am 30.11. empfohlen, sende ich Ihnen die Anmeldebestätigung der Ausgleichskasse des Kantons Bern (Anhang). Bitte weisen Sie mir die UID zu. Freundliche Grüsse [Name]».

_Danach prüfe ich:_ Sitzung: Mail-Check (Zoho zuerst, dann Gmail) auf die Antwort der Kasse; Erinnerungen 02.01.2027 (Belege-Mappe bauen) und 25.01.2027 (Januar-Aufstellung, Versand bis Fr 29.01.); Suche im UID-Register https://www.uid.admin.ch/ nach LuxeStyle; bis zur UID bleiben Impressum und Rechtstexte bei «keine UID».

### Shop-Autopilot: Region auf «Schweiz» stellen _(ca. 3 Min.)_

Steht auf «Alle Regionen»; Messung am 09.12.

1. https://admin.shopify.com/store/au3j0y-hq öffnen -> linkes Menü «Growth» -> «Autopilot».
2. Abschnitt «Guardrails»: Zeile Regionen (Target regions) lesen.
3. Steht «Alle Regionen»: «Edit» -> «Schweiz» (Liechtenstein dazu, falls wählbar) -> «Save». Erwartet: die Zeile zeigt danach «Schweiz». Steht schon «Schweiz»: nichts ändern.
4. Screenshot der Guardrails-Zeile an die Sitzung.

```
Autopilot Region = <Schweiz / Schweiz + Liechtenstein / Alle Regionen>
```


_Danach prüfe ich:_ Betreiber-Screenshot der Guardrails (Admin-API liefert den Autopiloten nicht); 09.12. Nachmessung Kanal «Shop».


### Shop-Autopilot: CAC-Vorschlag beantworten _(ca. 2 Min.)_

Vorschlag 12 → 16 (Zielbestellwert 35) wartet auf Antwort.

1. Nur nach einem Ja: https://admin.shopify.com/store/au3j0y-hq öffnen -> «Growth» -> «Autopilot».
2. Abschnitt «Guardrails» -> «Edit».
3. CAC von 12.00 auf 16.00 und Ziel-ROAS von 3x auf 2.2 setzen (hat die Seite ein Feld für den Zielbestellwert: 35), «Save». Erwartet: die Zeile zeigt die neuen Werte; laufende Kampagnen bleiben, neue Taktiken nutzen sie.
4. Screenshot der Guardrails an die Sitzung; die Sitzung wendet die Stopp-Regel bei der Nachmessung an.

```
Autopilot gesetzt am <TT.MM.>: CAC = 16.00, Ziel-ROAS = 2.2
```


_Danach prüfe ich:_ Screenshot der Guardrails; 3 und 7 Tage später ShopifyQL sales_channel «Shop» (Bestellungen, Umsatz) und Ausgaben/ROAS aus dem Autopilot-Screenshot; Stopp-Regel anwenden.


### Gemini-Gratisschlüssel für die Text-KI (Alternative zu Groq «Developer») _(ca. 5 Min.)_

Nur nötig, wenn du bei Groq nicht aufrüstest; vor dem 14.12.

1. Am PC oder Handy https://aistudio.google.com/apikey öffnen, mit einem Google-Konto anmelden, Nutzungsbedingungen akzeptieren.
2. Wichtig: ein NEUES Projekt ohne Abrechnung verwenden, nicht das Projekt mit dem Prepaid-Guthaben. «Create API key» antippen und «in new project» wählen (Beschriftung nicht aus der Hilfe belegt). Hat dein Google-Konto schon Cloud-Projekte, legt AI Studio keines automatisch an: dann in AI Studio Dashboard → Projects → «Import projects» ein neues, abrechnungsfreies Projekt holen (laut Hilfe braucht ein importiertes Projekt evtl. eine Verifizierung). KEINE Zahlungsart hinterlegen.
3. Den Schlüssel kopieren (beginnt mit AQ. oder AIza). Nirgends in den Chat einfügen.
4. In der Claude-App bzw. auf claude.ai bei dieser Sitzung oben in der Titelleiste das Menü der Cloud-Umgebung öffnen → «Edit» → Bereich für Umgebungsvariablen → zwei Einträge hinzufügen (Text unten) → speichern.
5. In AI Studio https://aistudio.google.com/rate-limit öffnen, die Tageslimite (RPD) für gemini-3.5-flash-lite ablesen und die Zahl in den Chat schreiben (die Hilfe nennt keine festen Werte).
6. Meldet die Sitzung später Fehler 401, im Chat melden: Ursache wäre der Schlüsseltyp «Authorization» (Forum), dann sucht die Sitzung die Lösung.

```
GEMINI_API_KEY_TEXT = (hier den Schlüssel aus Schritt 3 einfügen)
GEMINI_TEXT_MODEL = gemini-3.5-flash-lite
```


_Danach prüfe ich:_ Sitzung: env | grep -c GEMINI_API_KEY_TEXT = 1 (Wert nie anzeigen); Importer-Logs zeigen «Text via gemini-gratis»; /tmp/gemini_frei_leer.json fehlt oder trägt nur einen Tageslimit-Merker; node automation/groq_text_gemini_test.mjs grün; Ampel «GROQ-KONTINGENT» …


### Landeseiten-QA: fünf Entscheide _(ca. 5 Min.)_ — Puppen bleiben, Rechtstexte ja, Theme-Satz ja, Elektronik-Filter «wenn sehr professionell, sonst selber» — DELEGIERT 07.12.2026 ~22:35 UTC (Betreiber «entscheide alles selber und mache alles selber fix sehr professionell alles»; Stand im Journal)

Elf Punkte, davon fünf brauchen dein Wort.

1. Du musst nur fünf Fragen beantworten, jeweils mit ja, nein oder dem Buchstaben. Die Standardvorschläge stehen unten und sind im Kopiertext schon eingetragen.
2. E1 Sterne: ja heisst: sichtbarer Herkunftshinweis am Bewertungs-Widget, Sterne für Google (aggregateRating) aus, bis 10 echte Käuferbewertungen vorliegen, und die ausgeblendeten 1–3-Sterne-Bewertungen wieder zeigen. Standard ja (Begründung im Punkt sterne_hinweis_entscheid).
3. E2 Personalisierungsware: rund 206 Artikel versprechen Name, Buchstaben, Foto oder Gravur, der Shop hat aber kein Eingabefeld, bisher 0 Bestellungen. A = diese Artikel in den Entwurf, B = Eingabefeld bauen (Projekt), C = Wunsch nach dem Kauf per Mail klären. Standard A. Achtung: das verkleinert den Katalog (dein Satz vom 14.09.), darum brauche ich dein Wort.
4. E3 Französischer Editor: ja nur, wenn jemand die 157 französischen Dialogtexte gegenliest (rechtlich relevante Bestätigungstexte), sonst nein. Standard nein, bis ein Gegenleser da ist.
5. E4 Gesperrte Selbst-gestalten-Produkte (Dad-Cap, Bügeltransfer, Magnet): ja heisst Entwurf mit Weiterleitung auf /collections/selbst-gestalten, bis die Druckdatei-Übergabe technisch bestätigt ist. Standard ja.
6. E8 Rizinus-Gewinnerseite: ja heisst: nur den Fehler 'Schwarz führt in Nicht verfügbar' beheben (automatisch auf eine verfügbare Ausführung wechseln), vorher und nachher im Echtlauf prüfen; der Rest der Seite bleibt. Standard ja.
7. Sende der Sitzung den Satz unten und ändere nur das Wort, wo du anders entscheidest.

```
QA-Entscheide: 1 ja · 2 A · 3 nein · 4 ja · 8 ja
```


_Danach prüfe ich:_ Die Sitzung liest nach der Umsetzung zurück: E1 Hinweis und aggregateRating-Zeile im Live-Theme (Admin-API theme.files) und den Stand der 1–3-Sterne; E2 productsCount(tag:personalisierung-ohne-upload-0312 AND status:active) gleich 0; E4 beide Seiten DRAFT und …


### Einkaufspreis-Obergrenze für CJ-Ware — ENTSCHIEDEN 07.12.2026 ~22:30 UTC: «EK-Deckel nein» (Betreiber: «egal habe KK die ich immer zahlen kann»; kein Deckel, nichts ändert sich, die vier Sperrgut-Produkte bleiben)
_(Karte von der Klickliste genommen; die folgenden Schritte sind erledigt/hinfällig.)_

40 Preis-Ausreisser, davon zehn Preisfehler.

1. Entscheide, ob es eine Obergrenze für den Einkaufspreis geben soll (Einstand inklusive Fracht, je Variante). Grund: CJ verlangt bei teurer Ware Vorauszahlung, und jede Bestellung braucht ohnehin deinen Klick in der CJ-Konsole.
2. Standardvorschlag: JA, CHF 150, nur für CJ-Ware (Schweizer Lager bleibt unberührt). Zahlen: 40 Treffer, 30 gingen neu in den Entwurf, 5 blieben aktiv (alle unter CHF 150), 3 sind schon Entwurf, 2 Schweizer-Lager-Artikel bleiben. Bei CHF 250 wären es nur 12 Treffer, bei CHF 400 nur 6.
3. Antworte der Sitzung im Chat mit einem dieser Sätze: «EK-Deckel 150 ja», «EK-Deckel 250 ja» oder «EK-Deckel nein» (den ersten kannst du unten kopieren).
4. Mehr ist nicht zu tun: Die Sitzung repariert zuerst die 10 Preisfehler, zeigt dir dann die Liste der Entwürfe und schreibt erst nach Sicherung.

_Danach prüfe ich:_ Nach dem Lauf liest die Sitzung PREIS-AUSREISSER.md neu (aktive Treffer sinken von 37 auf höchstens 7), zählt productsCount(query: tag:ek-deckel-0612 AND status:draft) = 30 und liest 5 Stichproben zurück (Status DRAFT, Tag gesetzt, Ledger-Eintrag).


### Microsoft-Ads-Konto steht auf «Pending» _(ca. 3 Min.)_

CHF 100 einbezahlt, Kampagnen laufen noch nicht; Messung 12.12.

1. Am PC (am Handy: Browser-Menü «Desktop-Website») https://ads.microsoft.com öffnen, mit dem Microsoft-Login des Werbekontos anmelden, oben im Konto-Wähler «LuxeStyle» (G1203U3V) wählen. Erwartet: Startseite mit einem Hinweisbanner zum Kontostatus; Wortlaut notieren oder Screenshot.
2. Linkes Menü: auf «Billing» zeigen und «Payment methods» wählen. Erwartet: mindestens eine Zahlungsmethode mit Markierung «Primary». Fehlt jede: «Add card» -> Land der Rechnungsadresse -> Kartennummer, Ablaufdatum, Sicherheitscode, Name, Adresse -> «Save» (erste Karte wird automatisch primär).
3. Im Menü «Billing» die Seite mit Guthaben/Zahlungsverlauf öffnen (je nach Ansicht «Billing summary», «Payment history» oder «Add funds»): Sind die CHF 100 verbucht oder noch unterwegs? Zahlart und Datum notieren.
4. Sind Zahlungsmethode und Guthaben in Ordnung und das Konto bleibt über 10 Minuten danach «Pending»: Microsoft-Support kontaktieren (Hilfe-Symbol «?» oben rechts, oder https://go.microsoft.com/fwlink?LinkId=398371) und schreiben: Account G1203U3V (customer 254980113) stays Pending although payment method and CHF 100 funds are in place, please activate.
5. Optional: linkes Menü «Settings» -> «Account verifications»: steht dort «Not verified» oder «Action required» (nur bei ausgewählten Werbetreibenden vorhanden), dem Hinweis folgen und den Wortlaut melden.
6. Der Sitzung die Ergebnisse von Schritt 1-3 schreiben (Text unten ausfüllen).

```
Microsoft Konto G1203U3V: Banner = <Wortlaut>; Zahlungsmethode = <Karte / PayPal / Überweisung / keine>; Einzahlung CHF 100 am <TT.MM.> = <verbucht / unterwegs / nicht sichtbar>; Status jetzt = <Pending / Active>
```


_Danach prüfe ich:_ list_microsoft_accounts zeigt status ACTIVE (lifecycle Active); 1-2 h später microsoft_performance_report (heute) mit Zeilen > 0; Shopify-Messung Sa 12.12. und Sa 19.12. (Task 101).


### TikTok-Werbekonto: Vertrag/Zahlung abschliessen _(ca. 5 Min.)_

Seit 67 Tagen «Vertrag offen», Guthaben 0.

1. Nur wenn TikTok-Werbung wirklich starten soll: https://ads.tiktok.com öffnen, mit dem TikTok-for-Business-Login des Konnektors anmelden (Shop-Postfach mit «info» vor dem @ der Domain luxestyle.ch), oben rechts das Werbekonto «Luxestyle_adv» (7691398659300179974) wählen.
2. Menü «Account Settings» -> «Account Info»: dort steht laut TikTok-Hilfe der Freigabestatus. Wortlaut oder Screenshot der Sitzung schicken.
3. Steht sinngemäss «contract has not taken effect» oder «account under review»: Kontoprüfung bzw. Einspruch beantragen (Hilfe: https://ads.tiktok.com/help/article/request-account-review) und den Wortlaut melden.
4. Zahlungsmethode: der Sitzung «tiktok zahlung» schreiben; sie öffnet die TikTok-Zahlungskarte (payment_setup_ui für Konto 7691398659300179974, BC 7691398566996197382). Dort den Link zur TikTok-Zahlungsverwaltung antippen, Karte eintragen, danach «fertig» schreiben.
5. Ohne Startwunsch: nichts tun.

_Danach prüfe ich:_ advertiser_info_get(7691398659300179974): status nicht mehr STATUS_CONTRACT_PENDING (erwartet STATUS_ENABLE); payment_portfolio_get total_number >= 1; bc_balance_get liefert statt Fehler 40002 einen Betrag.


### Hetzner-Agent «BOT STILL»: zwei Zeilen auf dem Server _(ca. 5 Min.)_

Gemessen 07.12.2026: der Klon des Agenten (`/opt/luxe-agent/repo`) fehlte seit dem 03.11. (`luxe-auftrag: cd: … No such file or directory`); Platte 35 %, Schreibzugang zu GitHub ✅. `server/server-wiederbeleben.sh` legt den Klon jetzt selbst schlank an (`luxe-agent-schlank.sh`: depth 1, sparse, passender Chromium) und lässt den Wächter-Timer aus (Betreiber-Entscheid «Agent ja, Wächter nein»; bewusst an: `WAECHTER=1`).

1. Server-Console (root) öffnen, die zwei Zeilen unten eingeben (Zeile 1 holt das Skript, Zeile 2 startet es).
2. Bis zu 5 Minuten warten. Am Ende muss «✅ Timer des Agenten läuft» stehen.
3. Meldet der Bericht «could not read Username» oder «Push-Probe fehlgeschlagen»: STOPP, die letzten 10 Zeilen in den Chat (keine Token). Dann liefert die Sitzung die Token-Schritte (`server/token-setzen.sh`).

```
curl -fsSL -o /dev/shm/wb.sh "raw.githubusercontent.com/allengchour-glitch/aban-news-landing/claude/luxestyle-status-tztnn1/server/server-wiederbeleben.sh?z=2"
bash /dev/shm/wb.sh
```

_Danach prüfe ich:_ in etwa 10 Minuten erscheint ein Commit «Bot-Puls» von luxe-agent (`git log --author=luxe-agent`), `auftraege/_puls.json` letzter_lauf jünger als 2 h, erste Quittungen in `auftraege/erledigt`; die Aufseher-Zeile «BOT STILL» verschwindet von selbst.

### Trustpilot: Land auf «Switzerland» stellen _(ca. 2 Min.)_

Steht auf «United States».

1. Am PC oder Handy https://business.trustpilot.com öffnen und mit dem Konto anmelden, das das Profil beansprucht hat. (Im Papierkorb lag am 25.11. die Mail «Activate your Trustpilot account»; falls das Konto nie aktiviert wurde, zuerst aktivieren.)
2. Einstellungen → «Public profile settings» → «Profile page» (Direktlink: https://businessapp.b2b.trustpilot.com/company-settings).
3. Den Bereich mit den Kontaktdaten («Contact info») aufklappen und das Land bzw. den Markt auf «Switzerland» stellen.
4. «Save and publish» antippen.
5. Gibt es dort kein änderbares Länderfeld: den Text unten an den Trustpilot-Support schicken (https://help.trustpilot.com → «Contact us»).

```
Hello, our business profile luxestyle.ch (claimed in November 2026) shows 'United States' under Contact info. The business is run in Switzerland (Belp, canton of Bern) and sells to Switzerland and Liechtenstein only. Please change the listed country/market of the profile to Switzerland. Thank you.
```


_Danach prüfe ich:_ Sitzung: Firecrawl-Scrape von https://www.trustpilot.com/review/luxestyle.ch; «Contact info» zeigt Switzerland/Schweiz (kann einige Stunden dauern).


### Sterne-Hinweis an importierten Bewertungen: ja/nein _(ca. 2 Min.)_ — DELEGIERT 07.12.2026 ~22:35 UTC (Betreiber «entscheide alles selber und mache alles selber fix sehr professionell alles»; Stand im Journal)

Herkunftshinweis und aggregateRating für Google bis 10.

1. Entscheide drei Dinge: (1) Herkunftshinweis am Bewertungs-Widget («Bewertungen aus dem Lieferanten-Katalog, nicht von Kundinnen unseres Shops»), (2) Sterne im Google-Ergebnis (aggregateRating) ausschalten, bis 10 echte Käuferbewertungen da sind, (3) die ausgeblendeten 1–3-Sterne-Bewertungen wieder zeigen, damit der Hinweis keine Rosinenauswahl mit Etikett ist.
2. Standardvorschlag: (1) ja, (2) ja, (3) ja. Preis: die angezeigten Sterne sinken bei vielen Produkten von 5.0 auf etwa 3.3 bis 4.3 und die Google-Sterne verschwinden; Gewinn: kein Verstoss gegen Googles Review-Richtlinie und keine irreführende Auswahl (UWG). Stufe 3 (importierte Sterne ganz ausblenden) nein, ausser du willst keine Lieferantentexte zeigen.
3. Antworte der Sitzung im Chat mit dem Satz unten (ändere ja in nein, wo du anders entscheidest).
4. Danach baut die Sitzung zuerst den Hinweis (Wortlaut zum Gegenlesen vorgelegt) und schaltet die Sterne-Zeile ab; die 1–3-Sterne werden erst nach deinem Ja zu (3) sichtbar.

```
Sterne: Hinweis ja · aggregateRating aus ja · 1-3 Sterne wieder zeigen ja
```


_Danach prüfe ich:_ Die Sitzung liest product-information.liquid und product.json über die Admin-API zurück (Marke für den Hinweis, 'if false and' in der aggregateRating-Zeile), prüft per WebFetch auf zwei Produktseiten, dass der Hinweis steht und das JSON-LD kein …


### Kaufleiste am Handy: zweiter Tipp direkt in den Warenkorb? _(ca. 1 Min.)_ — ja — DELEGIERT 07.12.2026 ~22:35 UTC (Betreiber «entscheide alles selber und mache alles selber fix sehr professionell alles»; Stand im Journal)

Entscheid ja/nein.

1. Frage: Soll am Handy der zweite Tipp auf die Kaufleiste die angezeigte Ausführung in den Warenkorb legen? Standardvorschlag: JA, mit der Ausführung im Knopftext.
2. Begründung: Ohne das kann eine Besucherin mit vorgewählter Ausführung die Leiste nie zum Einlegen bringen (sie springt immer wieder zur Auswahl); bei 77 Prozent Handy-Anteil ist das die einzige bekannte Sackgasse im Kaufweg.
3. Antworte der Sitzung im Chat mit dem Satz unten.

_Danach prüfe ich:_ Die Sitzung liest die Datei zurück (Marke), prüft im Echtbrowser mit pruefen_live.mjs, dass Tipp 1 zur Auswahl springt und Tipp 2 den Warenkorb von 0 auf 1 setzt, und dass die Gewinnerseite und Editor-Produkte unverändert bleiben.


### Startseite: Herrenuhr als zehnten Hero-Pin? _(ca. 1 Min.)_ — ja — DELEGIERT 07.12.2026 ~22:35 UTC (Betreiber «entscheide alles selber und mache alles selber fix sehr professionell alles»; Stand im Journal)

Platz 3 ist leer.

1. Frage: Soll Platz 3 der Hero-Reihe (die gedraftete NIBOSI-Uhr) durch eine andere Herrenuhr ersetzt werden? Standardvorschlag: JA, wegen der Uhren-Bestellungen und der drei laufenden Uhren-Tests.
2. Die Sitzung wählt die Uhr nach den vier Kriterien (aktiv, CJ-geprüft, ohne Marken- oder Wasserversprechen, mit Bestellung) und zeigt dir den Namen vor dem Einbau.
3. Antworte der Sitzung im Chat mit dem Satz unten.

_Danach prüfe ich:_ Die Sitzung liest templates/index.json über die Admin-API zurück (9 Handles, alle ACTIVE) und prüft per WebFetch, dass die Reihe 'Trends entdecken' 9 Karten inklusive Uhr zeigt.


### Judge.me: Bewertungsanfrage nach Lieferung einschalten — ✅ ERLEDIGT 07.12.2026 (die Anfragen liefen schon)

**Stand 07.12.2026 (Betreiber-Screenshot der Judge.me-Übersicht, deutsche Oberfläche):** «Gesendet» 27 (+575 % ggü. Vorperiode; 27 mit gelieferten, 0 mit nicht gelieferten E-Mails), «Ausstehend» 9 (0 wartet auf Planung, 9 geplant), «Nicht gesendet» 3 (3 übersprungen, 0 fehlgeschlagen). Es war nichts umzustellen; die Antwortquote ist klein (2 echte Bewertungen bei 27+ Anfragen). `dropship/_judgeme_anfrage_an.txt` trägt ein Schätzdatum (untere Schranke), damit die Ampel «ECHTE BEWERTUNGEN» nicht mehr «noch nicht bestätigt» meldet. Die Schritte darunter bleiben als Nachschlagewerk (Menü bei ihm deutsch: «Bewertungen», «Analysen», «Einstellungen», «Ressourcen»).

Nur 2 echte Bewertungen von 36 Käufern.

1. Judge.me öffnen > «Reviews» > «Review requests» > Reiter «Sent»: Datum der ersten gesendeten Anfrage notieren.
2. Nur wenn «Sent» leer ist: «Settings» > «Request scheduling» > «Timing» > «Domestic orders» > «Send requests for domestic orders» einschalten, Auslöser «Fulfilled», 21 «Days», «Save».
3. Das Ergebnis der Sitzung melden (Satz im Punkt judgeme_anfrage_unbestaetigt).

```
Judge.me Anfragen: Sent-Reiter hat ... Einträge, erste am ...
```


_Danach prüfe ich:_ Datum in dropship/_judgeme_anfrage_an.txt, echte_bewertungen_wache.py zeigt faellig_nach_anfrage über 0.


### Shopify-Kasse: Trinkgeld aus, Crypto aus, TWINT nach vorn _(ca. 5 Min.)_

Kleine Einstellungen mit Wirkung auf den Kauf.

1. Trinkgeld aus: Shopify-App am Handy > Menü > Einstellungen > Kasse (am Rechner https://admin.shopify.com/settings/checkout). Im Abschnitt «Tipping» den Schalter «Show tipping options at checkout» ausschalten, «Save» tippen. Es wirkt nach bis zu 30 Sekunden.
2. E-Mail-Marketing nicht vorauswählen: gleiche Seite, Abschnitt «Marketing opt-in»: «Email» einschalten (oder angehakt lassen), «Regions you choose» wählen, «Edit» tippen, KEINE Region auswählen, «Save». Danach ist das Häkchen nie vorausgewählt.
3. USDC: Einstellungen > Zahlungen > Abschnitt Shopify Payments > «Manage» > «More actions» > «Manage payment methods». Im Bereich «Crypto» «USDC» ausschalten. Findest du den Eintrag nicht, ist nichts zu tun.
4. TWINT an die erste Stelle: nicht machen (Standard nein). Es bräuchte eine zusätzliche App mit weiten Rechten für die Zahlarten-Reihenfolge; heute ist keine installiert. Die Sitzung schlägt vor, TWINT in der Kasse so zu lassen, wie Shopify es sortiert.
5. PayPal-Test (2 Minuten, nicht bezahlen): am Handy einen Artikel in den Warenkorb legen, «Zur Kasse», PayPal wählen bis die PayPal-Seite erscheint, dann abbrechen. Notiere, ob die PayPal-Seite lädt.
6. Schicke der Sitzung je einen Screenshot der Seite «Kasse» (Abschnitte Tipping und Marketing opt-in) und das Ergebnis des PayPal-Tests.

_Danach prüfe ich:_ Die Sitzung liest die Screenshots (Schalter Tipping aus, Marketing opt-in ohne Region) und prüft mit WebFetch auf /cart und per Admin-API paymentSettings, dass keine Zahlart verloren ging; die Schalter selbst sind per API nicht lesbar.


## Später (ohne Zeitdruck)


### Altes TikTok-Werbekonto 7646349875793182738 (Historie, Pixel) liegt im BC eines anderen Logins und ist nicht erreichbar (`tiktok_altkonto`)

1. Mit dem ANDEREN TikTok-for-Business-Login (laut CLAUDE.md das, dem das alte Business Center 7640770639476817938 gehört; vermutlich das private Google-Konto des Betreibers, nicht bestätigt) auf https://business.tiktok.com/ anmelden. Erwartet: Business-Center-Übersicht mit dem Werbekonto «LuxeStyle CH Ads». Geht der Login nicht mehr: abbrechen und der Sitzung «altes TikTok-Konto aufgegeben» schreiben.
2. Linkes Menü «Users» -> «Add Members». Im Feld «Email Address» die Adresse des Konnektor-Logins eintragen (das Shop-Postfach mit «info» vor dem @ der Domain luxestyle.ch), Name bestätigen.
3. Rolle «Standard» wählen, Finanzrolle «None», «Next». Bei «Grant access» Werbekonto 7646349875793182738 und Pixel D8EKVR3C77U6KT5BTBD0 anhaken, «Save». Verlangt TikTok eine Identitätsbestätigung (Code per SMS/Mail): ausführen.
4. Im Shop-Postfach die Einladungsmail öffnen und annehmen. Kommt nichts an: im alten BC unter «Users» die Adresse anklicken -> «Resend request».

### Shop-Autopilot: Region «Alle Regionen» statt Schweiz (Screenshot 05.12.) und ausstehende SEO-Aktion «Produkt-SEO verbessern» nicht blind genehmigen (fasst … (`autopilot_region_und_seo_aktion`)

> **Stand 07.12.2026 ~17:55 UTC:** Region «Schweiz» ist gesetzt (Betreiber-Screenshot, Stufe «Volle Autonomie», CAC 12, ROAS 3, Budget CHF 162/CHF 0). Offen: der untere Teil der Seite (Ausstehende Aktionen, Aktivität) als zweiter Screenshot; Karte `autopilot_screenshot` der Klickliste.

Termin: 2026-12-09 (09:07 UTC, Erinnerung trig_01Y7my7jdSo4Rs8gDhx2jvKr)

1. Shopify-Admin öffnen: https://admin.shopify.com/store/au3j0y-hq (am Handy: Shopify-App). Erwartet: Admin-Startseite von LuxeStyle.
2. Linkes Menü «Growth» -> «Autopilot». Erwartet: Abschnitte Budget, Guardrails, Permissions, Channels, Pending actions, Activity.
3. Abschnitt «Guardrails», Zeile Regionen (Target regions): steht «Alle Regionen», dann «Edit» -> «Schweiz» (Liechtenstein dazu, falls wählbar) -> «Save»; steht schon «Schweiz», nichts ändern.
4. Abschnitt «Pending actions»: die Aktion «Produkt-SEO verbessern» (englisch «Improve your product SEO titles/descriptions») antippen; Sidekick zeigt den Vorschlag. NICHT «Approve» tippen. Screenshot der vorgeschlagenen Titel/Beschreibungen an die Sitzung. Nicht gewünscht: «Dismiss».
5. Die ganze Autopilot-Seite (Budget, Guardrails mit Ziel-ROAS und Region, Channels, Pending actions) als Screenshot an die Sitzung, damit am 09.12. mit dem richtigen Stand nachgemessen wird.

```
Autopilot Region = <Schweiz / Schweiz + Liechtenstein / Alle Regionen>; SEO-Aktion = <verworfen / nicht angefasst, Screenshot folgt>
```


### Chrome-Agent 02.12.: Microsoft Merchant Center, Bing AI Performance, Brave-Meldung (Schritte 2, 3, 6), kein Rücklauf (`chrome_0212_mmc_bing_brave`)

1. Bing AI Performance (am PC, 5 Min.): https://www.bing.com/webmasters öffnen, mit dem Microsoft-Login anmelden, Website «luxestyle.ch» wählen, im Menü «AI Performance» öffnen (Public Preview; fehlt der Eintrag, der Sitzung «AI Performance nicht verfügbar» melden).
2. Zeitraum so gross wie möglich wählen. Notieren (Screenshot genügt): Total Citations, Average Cited Pages, die 10 meistzitierten URLs, die 10 Grounding Queries im Wortlaut.
3. Brave (auch am Handy, ohne Konto): https://search.brave.com öffnen, Suche site:luxestyle.ch, Trefferzahl notieren.
4. https://search.brave.com/submit-url öffnen und nacheinander jede der 8 URLs aus dem Einfügetext ins Feld einfügen, «Submit» tippen, die Bestätigung je URL notieren (bei 404 überspringen). Verlangt das Formular Konto, Zahlung oder ein Captcha, das du nicht lösen willst: stoppen und melden.
5. Microsoft Merchant Center: Schritte stehen unter dem Punkt microsoft_merchant_0_produkte.
6. Alles als nummerierte Antwort (Schritt 1-4) in den Chat schreiben.

```
https://luxestyle.ch/pages/geschenkkarte-schweiz
https://luxestyle.ch/products/luxestyle-gutschein
https://luxestyle.ch/pages/warm-durch-den-winter
https://luxestyle.ch/collections/kuscheldecken-winter
https://luxestyle.ch/products/thermo-strumpfhose-mit-fleece-futter-065536
https://luxestyle.ch/collections/damen-jacken-kunstfell
https://luxestyle.ch/collections/pc-gaming
https://luxestyle.ch/collections/weihnachten-2026
```


### Microsoft Merchant Center: Store genehmigt, aber 0 aktive Produkte - «Nachsehen ab 29.11.» nie nachgemessen (`microsoft_merchant_0_produkte`)

1. Am PC (am Handy: Browser-Menü «Desktop-Website») https://ads.microsoft.com öffnen, anmelden, Menü «Tools» -> «Merchant Center» -> Store «LuxeStyle CH» (Nr. 50042597) wählen. Erwartet: Store-Status «Approved». Anderer Status: Wortlaut notieren.
2. Linkes Menü «Summary» -> Reiter «Product issues»: Zahlen genehmigt / abgelehnt / in Prüfung notieren.
3. Linkes Menü «Settings» -> Reiter «Product listings»: Schalter «Show free Product Listings in the shopping tab» muss AN sein; ist er AUS: einschalten (kostenlos, umkehrbar) und vorher/nachher melden.
4. Linkes Menü «Feeds»: den Feed mit Produkten öffnen. Prüfen: Destinations = «Online product ads», Target regions enthält «Switzerland», Status «Run»; dann «Update feed».
5. Reiter «Import»: gibt es einen geplanten Import? Nein: «New import» -> mit dem Google-Konto anmelden, das Merchant Center 5797470070 verwaltet (Admin) -> «When»: wöchentlich (oder täglich) -> bei «Find and replace string in URL» Suchen: utm_source=google, Ersetzen: utm_source=bing -> Benachrichtigung «nur bei Problemen» -> «Next» -> «Save». Ja: Name, Rhythmus und Datum des letzten Laufs notieren.
6. Reiter «Product performance»: Impressionen und Klicks der letzten 30 Tage notieren.
7. Screenshots von «Summary», «Feeds» und «Import» an die Sitzung.

```
Suchen: utm_source=google   Ersetzen: utm_source=bing
```


### TikTok-Pixel im neuen Werbekonto Luxestyle_adv (`tiktok_pixel`)

1. Entscheid (Standard: NEIN, nichts tun). Nur wenn du TikTok-Werbung wirklich starten willst, schreib «TikTok Pixel ja» und nenne das Tagesbudget; ohne Budget im Testplan (Deckel CHF 270) rate ich ab.
2. Nur bei Ja, Konto freischalten: https://ads.tiktok.com öffnen, mit dem Login anmelden, der das Konto Luxestyle_adv besitzt, und unter Abrechnung/Zahlung den Vertrag abschliessen. Sichtbar danach: Kontostatus nicht mehr «Vertrag ausstehend». Zahlungsmittel nur selbst eintragen, ich zahle nichts.
3. Nur bei Ja, Pixel anlegen: in TikTok Ads Manager unter Assets > Events > Web-Events ein Pixel namens LuxeStyle im Konto Luxestyle_adv erstellen und die Einrichtung über Shopify wählen (Shopify-Admin > Verkaufskanäle > TikTok > Konto und Pixel wählen). Die Bezeichnungen der Oberfläche können abweichen (nicht geprüft). Danach keine Kampagne, kein Budget, nichts anderes anklicken.
4. Mir «TikTok-Pixel angelegt» schreiben. Ich lese pixel_list_get (mindestens 1 Pixel mit Code) und kläre mit dir, ob der alte Theme-Pixel D8EKVR3C77U6KT5BTBD0 ersetzt wird, damit keine Käufe doppelt gemeldet werden.

### Search Console: 7 nicht indexierte Seiten ohne Indexierungsantrag (heute: 1 indexiert, 3 Anträge sinnvoll, 3 bewusst nicht) (`index_antraege_gsc_7_ohne_antrag`)

1. Am PC oder Handy im Browser mit dem Google-Konto anmelden, das die Search Console für luxestyle.ch besitzt.
2. Diesen Link öffnen (URL-Prüfung für /collections/smartwatches-wearables): https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=6BTxekuiXpg2taCny1ClyA&utm_medium=link&utm_source=api . Sichtbar: «URL ist Google nicht bekannt» (englisch «URL is unknown to Google»).
3. Auf «INDEXIERUNG BEANTRAGEN» tippen (englisch «Request indexing»); ein Live-Test läuft etwa 1 Minute. Sichtbar danach: die Meldung «Indexierung beantragt». Kommt «Kontingent überschritten», aufhören und morgen weitermachen.
4. Dasselbe mit /collections/herren-jacken: https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=otal6dYAeqVeTHLbiQbrVA&utm_medium=link&utm_source=api
5. Und mit /collections/herren-shirts: https://search.google.com/search-console/inspect?resource_id=https://luxestyle.ch/&id=tEAcXVcdFyoHmeBpGFVNlg&utm_medium=link&utm_source=api
6. Die drei Produktseiten (tasse-zum-selbstgestalten, gps-ortungsgerat-fur-fahrzeuge-623800, mini-fotodrucker-c75644) NICHT beantragen; shirt-zum-selbstgestalten ist schon indexiert.
7. Mir «3 beantragt» (oder welche) schreiben; ich trage sie im Ledger ein und messe frühestens nach 3 Tagen.

### ChatGPT-Business-Profil (Business Hub) beanspruchen — optional (`chatgpt_business_profil_optional`)

1. Entscheid (Standard: NEIN, nichts tun). Nur bei «ChatGPT-Profil ja» weiter.
2. Am PC https://chatgpt.com/business-hub öffnen und anmelden (am besten mit dem ChatGPT-Konto, das zu info@luxestyle.ch gehört).
3. Nach «LuxeStyle» suchen und den Treffer mit der Website luxestyle.ch wählen, das verwaltende ChatGPT-Konto bestätigen. Gibt es keinen Treffer und erscheint «Unternehmen hinzufügen»: Website https://luxestyle.ch eintragen, den Namen so schreiben, wie Kundinnen ihn kennen (LuxeStyle).
4. Verifikationsweg wählen: «Shopify store» > «Connect Shopify» (Berechtigungen lesen, im Shop anmelden) ODER «Business email» > «Get code» (der Code kommt an info@luxestyle.ch, im Postfach ablesen, NIE an Dritte weitergeben) ODER «Website domain» (verlangt einen DNS-Eintrag).
5. Persona nur, wenn verlangt: eigenen Ausweis verwenden, Name und Adresse genau wie im Impressum. Verlangt die Maske eine Handelsregister- oder Steuernummer (der Shop hat keine), STOPPEN, nichts erfinden und mir melden. Wichtig: Nach der Freigabe ist das Profil sofort öffentlich und nicht mehr löschbar.
6. NIE «Ads-Konto», «Pixel», «Kampagne» oder «Sponsor» anklicken und kein Zahlungsmittel hinterlegen; keinen Produktfeed hochladen (laut Gedächtnis gilt das Feed-Programm nur für US/CA/MX, nicht neu geprüft).
7. Nach der Freigabe-E-Mail von OpenAI: Business Hub > Business > Profil öffnen und die Felder mit dem Einfüge-Text dieser Karte füllen.
8. Mir «ChatGPT-Profil fertig» schreiben. Nach 7 Tagen die Einblicke (Erwähnungen, Website-Klicks) als Zahlen oder Bild schicken.

```
About / Beschreibung:
LuxeStyle aus Belp (Schweiz) ist ein Online-Shop für Mode, Schmuck, Beauty, Technik, Wohnen und Geschenke. Wir liefern in die Schweiz und nach Liechtenstein. Bezahlen mit TWINT, Klarna, Karte, PayPal oder Apple Pay.

Kategorie: Online-Shop / Mode & Accessoires
Website: https://luxestyle.ch
E-Mail: info@luxestyle.ch

Lieferung:
Schweiz: Gratis-Versand ab CHF 50 nach Rabatt, sonst Versandkosten laut Warenkorb. Liechtenstein: CHF 14.90, ohne Gratis-Versand. Lieferzeit ab Schweizer Lager meist 2–3 Werktage, Druck auf Bestellung 7–14 Werktage, ab Lieferantenlager 10–20 Werktage, nach Liechtenstein 15–45 Tage.

Rückgabe:
30 Tage ab Erhalt, ausser selbst gestaltete Artikel. Details: https://luxestyle.ch/policies/refund-policy

(Quelle dropship/CHATGPT-PROFIL-TEXTE.md, Stand 26.11.2026; vor dem Einfügen mit den aktuellen Shop-Richtlinien vergleichen.)
```


### Chrome-Agent-Nachtrag 03.12. (7 Lese-Schritte): auf 2 Handgriffe verkürzen (Abbruch-Mail prüfen, optional FR-Kasse) (`chrome_0312_nachtrag_7_schritte`)

1. Am Handy oder PC https://admin.shopify.com/apps/shopify-messaging/automations öffnen (Shopify-Admin → Apps → Messaging → Automations).
2. In der Liste die Automation «Abandoned checkout» bzw. «Abandoned checkout emails by Shopify» suchen und notieren: Status (an/aus), «Send to» (wer bekommt sie), «Send after» (Wartezeit). Nichts ändern.
3. https://admin.shopify.com/checkouts öffnen (Bestellungen → Abandoned checkouts) und in den letzten 10 Zeilen die Spalte «Email status» ansehen (zeigt, ob Shopify wirklich Erinnerungs-Mails sendet).
4. Die Angaben in 3 Zeilen in den Chat schreiben (Vorlage unten).
5. Optional (Schritt 3 des Auftrags, FR-Kasse): am Handy https://luxestyle.ch/fr/ öffnen, einen Artikel in den Warenkorb, Kasse bis zur Zahlungsseite, NICHT bezahlen. Jede deutsche Stelle (Lieferart, Datum, Zahlarten, Links, Fehlermeldungen) wörtlich in den Chat; Warenkorb danach leeren. Bei Zahlungsforderung, SMS-Code oder Ausweisprüfung sofort STOPP.
6. Entscheid nach Schritt 2: Läuft die Shopify-Automation UND sendet sie an alle Kunden («All customers»), im Chat «shopify abbruch aus» schreiben (Standard: aus lassen, weil Klaviyo die Abbruch-Mail an Abonnenten schon sendet; sonst Doppelmails und fehlende Einwilligung).

```
Abbruch-Mail Shopify: AN/AUS; Empfänger: …; Wartezeit: …
Email-Status der letzten 10 Abbrüche: …
FR-Kasse (falls gemacht): Sprache …; deutsche Stellen: …
```


### Shopify: Werbe-Banner «Good/Critical» schliessen; App «SMART Checkout Rules» bei 0 Regeln deinstallieren (`shopify_banner_und_smart_checkout_rules`)

1. Am PC oder Handy https://admin.shopify.com/settings/payments öffnen → «Payment method customizations»: Steht dort ein aktiver Eintrag? Dann STOPP und im Chat melden.
2. https://admin.shopify.com/settings/checkout öffnen → Bereich «Checkout rules»: Steht dort eine aktive Regel? Dann STOPP und im Chat melden.
3. Beide Listen leer oder inaktiv: https://admin.shopify.com/settings/apps öffnen, die App «SMART Checkout Rules» antippen und deinstallieren (bestätigen). Ist sie nicht in der Liste: schon erledigt.
4. Banner «Good/Critical» (Bereich «Werbung»/Marketing im Admin): mit dem Schliessen-Kreuz wegklicken (Oberfläche nicht gemessen; rein kosmetisch).

### Klaviyo-Konto: Währung von USD auf CHF stellen (Sprache de-CH ist bei Klaviyo nicht wählbar) (`klaviyo_waehrung_locale`)

1. https://www.klaviyo.com/settings/account/organization öffnen (Konto-Einstellungen) und anmelden. Alternativ: unten links auf den Kontonamen tippen → Settings → General → Account.
2. Kachel «Account currency» suchen, im Auswahlfeld «CHF» wählen (fehlt CHF in der Liste: im Chat melden).
3. Das Häkchen darunter (Symbol auch in Flow-Mails, Entwürfen, geplanten Kampagnen, Vorlagen ändern) angehakt lassen.
4. «Save» antippen.
5. Sprache und Zeitzone nicht ändern.

### Klaviyo: zweite Willkommens-Mail von Hand bauen (3 Tage Pause, Vorlage «Welcome T+3d · Discovery») und 2 Profile umhängen (`klaviyo_willkommen_handgriffe`)

1. Klaviyo öffnen (https://www.klaviyo.com) → Flows → «Welcome Series» antippen (live, 1 Mail).
2. Unter der ersten Mail auf das «+» tippen → «Time Delay» → 3 Tage einstellen → bestätigen.
3. Darunter wieder «+» → «Email» → als Vorlage «LuxeStyle · Welcome T+3d · Discovery» wählen (unter gespeicherte Vorlagen).
4. Betreff, Absender (LuxeStyle CH, info@luxestyle.ch) und die Vorschau ansehen, eine Test-Mail an dich selbst senden.
5. Steht die neue Mail im Status «Draft»/Entwurf, auf «Live» stellen und den Flow speichern.
6. Listen: «Lists & Segments» → «Email List» öffnen → die 2 Profile markieren → «Add to list» → «Newsletter Subscribers». Dadurch bekommen sie die Willkommens-Mail (gewollt).

```
Vorlage: LuxeStyle · Welcome T+3d · Discovery (ID TfiTHF)
Verzögerung: 3 Tage
Umhängen: Email List → Newsletter Subscribers (2 Profile)
```


### Betreiber-PC «MSI» ist für Cloud-Sitzungen nicht erreichbar (Remote-Control-Ordner «not_available») (`pc_msi_nicht_verfuegbar`)

1. (Nur falls du die Brücke doch willst.) Am PC «MSI» die Claude-Desktop-App öffnen und auf die neueste Version aktualisieren (Windows braucht eine neuere Version, damit Ordner angeboten werden).
2. In der App: Einstellungen → Claude Code → Remote Control: prüfen, dass «aban-news-landing» und «luxestyle-dashboard» als für Cloud-Sitzungen freigegeben stehen (Menüpfad laut Werkzeug-Doku).
3. Der Ordner liegt nicht in einem versteckten Verzeichnis (Name beginnt nicht mit einem Punkt); die App bleibt offen, der PC nicht im Standby.

### PC: Windows-Aufgabe «LuxeMarketing» deaktivieren (ruft Skript vom eingefrorenen Altzweig auf) (`pc_luxemarketing_aufgabe`)

1. Am PC «MSI»: Windows-Suche → «Aufgabenplanung» (Task Scheduler) öffnen.
2. Links «Aufgabenplanungsbibliothek» anklicken und in der Liste die Aufgabe «LuxeMarketing» suchen (täglich 10:00).
3. Rechtsklick auf «LuxeMarketing» → «Deaktivieren». Alternative: Windows-Suche «PowerShell» → Rechtsklick → «Als Administrator ausführen» → die Zeile aus dem Kasten unten einfügen → Enter.
4. Prüfen: Spalte «Status» zeigt «Deaktiviert» (PowerShell zeigt State Disabled).

```
Disable-ScheduledTask -TaskName 'LuxeMarketing'
```


### Discord-Webhook aus der hängenden Sitzung «Weekly billing audit» löschen (statt neu erzeugen) (`discord_webhook_rotieren`)

1. Discord öffnen (App oder discord.com), mit dem Konto anmelden, das den Webhook angelegt hat; den Server wählen, in dem er eingerichtet wurde (nicht bekannt: im Zweifel alle eigenen Server prüfen).
2. Servereinstellungen → «Integrationen» (Integrations) → Webhooks (Discord-Hilfe: «Open your Server Settings and head into the Integrations tab»).
3. Jeden Webhook öffnen, der zum Billing-Audit/Social-Autopost gehört oder dir unbekannt ist, und löschen («Delete Webhook»; die Beschriftung des Löschknopfs steht nicht in der gelesenen Hilfeseite).

### TikTok-Entwickler-Apps «luxe» und «LuxeStyle Publisher»: Secrets standen im Chat, abgelehnte App löschen bzw. Secret zurücksetzen (`tiktok_dev_app_secrets`)

1. https://developers.tiktok.com öffnen, anmelden (Konto, das die Apps angelegt hat) → «Developer Portal» → «Manage apps».
2. App «luxe» öffnen: Der Abschnitt «Credentials» zeigt Client key/Client secret. Dort nach «Delete app» bzw. «Reset/Regenerate client secret» suchen (Name nicht aus der Doku belegt).
3. «luxe» (abgelehnt) löschen. Bei «LuxeStyle Publisher»: nur löschen oder Secret zurücksetzen, wenn du die App nicht mehr brauchst.

### Shopify-Admin-Kleinklicks aus COWORK-BEFEHL-0312: Trinkgeld aus, Marketing-Vorauswahl aus, USDC aus (Rest später oder nie) (`shopify_kleinklicks_0312`)

1. https://admin.shopify.com/settings/checkout öffnen. Bereich «Tipping»: «Show tipping options at checkout» abwählen.
2. Auf derselben Seite den Bereich «Marketing» (E-Mail): die Vorauswahl der Einwilligung für die Schweiz bzw. alle Regionen ausschalten. «Save» antippen.
3. https://admin.shopify.com/settings/payments öffnen → bei «Shopify Payments» auf «Manage» → Zahlarten: «Crypto: USDC» (USD Coin) abwählen. Findest du keinen Schalter dafür: abbrechen und im Chat melden.
4. Optional (2 Min.): am Handy luxestyle.ch → Artikel → Kasse → PayPal wählen → auf der PayPal-Seite angekommen abbrechen, NICHT bezahlen; melden, ob etwas hakt.
5. Block E (nur nach der Messung am 09.12.): https://admin.shopify.com/settings/notifications → «Bestellbestätigung» → Code bearbeiten → vorher den ganzen Code als Sicherung kopieren → Block E aus https://github.com/allengchour-glitch/aban-news-landing/blob/claude/luxestyle-status-tztnn1/dropship/freunde-0212/mail-texte.txt (ab Zeile 24) vor dem schliessenden body-Tag einfügen.

```
kasse eingestellt: trinkgeld aus, marketing-vorauswahl aus, usdc aus
```


### Zwei Aufträge für «Claude in Chrome» (02.12./03.12.) ohne Rücklauf: Standard nicht als Ganzes ausführen lassen (`chrome_agent_auftraege_0212_0312`)

1. GSC-Indexierung für 4 URLs: Eintrag gsc_antrag_geschenkkarten (5 Min., heute).
2. Abbruch-Mail prüfen: Eintrag chrome_0312_nachtrag_7_schritte, Schritte 1–4 (5 Min.).
3. Kassentest Geschenkkarte (nicht bezahlen): am Handy https://luxestyle.ch/products/luxestyle-gutschein → Betrag «CHF 25», Empfänger-E-Mail info@luxestyle.ch → «In den Warenkorb» → «Zur Kasse»; in der Kasse KEINE Mail und KEINE Zahlungsdaten eintragen. Notieren: (a) steht eine Lieferzeit/Versandkosten für die reine Karte (Wortlaut)? (b) welche Lieferart? (c) welche Zahlarten? Warenkorb danach leeren.
4. Microsoft: https://ads.microsoft.com → Tools → Merchant Center → Store «LuxeStyle CH» → Pages → Settings → Reiter «Product listings»: Schalter «Show free Product Listings in the shopping tab». Steht er auf AUS, einschalten (kostenlos, umkehrbar) und «vorher/nachher» melden.
5. Pinterest-Profiltext: https://www.pinterest.com/ → Konto → Profil bearbeiten → «Über dich»: Wortlaut vorher in den Chat. Steht dort «CHF 65» oder eine andere Schwelle als 50, durch den Text unten ersetzen; sonst nichts ändern.
6. Alles andere aus beiden Aufträgen streichen; die Sitzung misst es selbst.
7. Willst du trotzdem den Chrome-Agenten: in Google Chrome (nicht Brave) https://claude.com/claude-in-chrome → «Add to Chrome» → mit dem Claude-Konto anmelden → Erweiterung anheften → verlangte Rechte erlauben; dann den Auftrag aus dropship/COWORK-BEFEHL-0312.md einfügen und die Rückmeldung als nummerierte Liste in den Chat geben.

```
Kleiner Schweizer Shop aus Belp: Geschenke, Schmuck, Wohnen und Gadgets. Gratis-Versand ab CHF 50 nach Rabatt. Geschenkkarte sofort per E-Mail.
```


### Hetzner-Wächter (luxe-waechter) steht seit 16.10. (51 Tage): Standard aus lassen, getrennt vom Agenten (bot_still) (`hetzner_waechter_still_51t`)

1. Nur nötig, wenn du den Server wiederbelebst (Eintrag bot_still, Schritte 2–6): das Skript schaltet den Wächter-Timer automatisch mit an.
2. In der Hetzner-Konsole als root die zwei Zeilen aus dem Kasten unten eintippen: die erste schaltet den Wächter-Timer ab, die zweite zeigt die laufenden Timer.
3. In der Ausgabe darf «luxe-waechter.timer» nicht mehr als aktiv erscheinen; «luxe-agent.timer» soll laufen.
4. Willst du den Wächter doch haben (nicht empfohlen): im Chat «waechter an» schreiben; die Sitzung prüft vorher den CJ-Punkteverbrauch und streckt die Cloud-Routine.

```
systemctl disable --now luxe-waechter.timer
systemctl list-timers --all --no-pager
```


### 75 offene PRs: nur den Dependabot-PR #3358 schliessen, den Rest liegen lassen (`pr_halde_75_offen`)

1. https://github.com/allengchour-glitch/aban-news-landing/pull/3358 öffnen.
2. Ganz unten beim Kommentarfeld «Close pull request» antippen (NICHT «Merge pull request»).
3. Kehrt Dependabot immer wieder mit demselben PR zurück, kann ein Kommentar mit dem Befehl aus dem Kasten unten helfen (GitHub-Doku: schliesst den PR und verhindert weitere PRs für diese Hauptversion; bei Gruppen-PRs gelten die Befehle je Abhängigkeit).
4. #3356 optional: https://github.com/allengchour-glitch/aban-news-landing/pull/3356: sind die Prüfpunkte grün (Workers Builds dürfen rot sein), «Merge pull request» → «Confirm merge» (nur Entwicklungswerkzeuge, kein Einfluss auf den Shop). Standard: liegen lassen.

### 9 UV-/Ozon-Geräte mit der Aussage nur im Text: Kanalfrage (Klasse entscheidet am Titel) (`text_faelle_kanal`)

1. Frage: Sollen die 9 Geräte, bei denen UV oder Ozon nur im Text steht, so behandelt werden wie die 44 mit UV oder Ozon im Titel? Standardvorschlag: JA, in zwei Stufen nach Wirkaussage.
2. Stufe 1, raus aus den Werbekanälen (Onlineshop bleibt kaufbar): UV-Reinigungsbox für Make-up-Pinsel, Kabelloser UV-Milbenentferner, UV-Reinigungsgerät für Zahnspangen und Prothesen, UV-Desinfektionstasche für Babyflaschen. Grund: Wirkaussage (desinfiziert, Bakterien) oder Körper- und Babykontakt bei UV-C und Ozon, Google verlangt Belege für solche Aussagen.
3. Stufe 2, im Kanal lassen, aber den Wirksatz im Text streichen: Mobiler UV-Luftbefeuchter, Intelligenter Saugroboter, Ice-Blaster-Becher, Mattenreiniger. Der USB-Mini-Luftreiniger fürs Auto bleibt unverändert.
4. Antworte der Sitzung im Chat mit dem Satz unten oder mit «UV-Fälle: nein» (dann bleibt alles wie heute).

### Kassentest mit reiner Geschenkkarte am Handy (nicht bezahlen): was sieht die Kundin? (`chrome_0212_kassentest_geschenkkarte`)

1. Öffne am Handy (am besten im privaten Tab) https://luxestyle.ch/products/luxestyle-gutschein.
2. Wähle den Betrag «CHF 25». Trage als Empfänger-E-Mail-Adresse info@luxestyle.ch ein und tippe «In den Warenkorb legen».
3. Schau dir die Seitenleiste des Warenkorbs und danach https://luxestyle.ch/cart an. Notiere: Steht dort eine Lieferzeit, ein Lieferdatum, Versandkosten oder ein Balken «noch CHF … bis zum Gratis-Versand»? Mache einen Screenshot.
4. Tippe «Zur Kasse». Trage KEINE E-Mail und KEINE Zahlungsdaten ein. Notiere die Lieferart (oder dass keine erscheint) und die angebotenen Zahlarten (Liste). Mache einen Screenshot der Kasse.
5. Falls das Feld für Rabattcodes ohne E-Mail sichtbar ist: gib WELCOME10 ein und tippe «Anwenden». Notiere die Meldung.
6. Verlasse die Kasse, leere den Warenkorb (Warenkorb öffnen, «Entfernen») und schicke der Sitzung die zwei Screenshots und deine Notizen. Es wird nichts bezahlt.

```
Kassentest Geschenkkarte: Warenkorb zeigt = ... ; Kasse Lieferart = ... ; Zahlarten = ... ; Lieferzeit oder Datum sichtbar: ja/nein ; WELCOME10 = ...
```


### Rechtsurteil Hunde-P-Ketten (TSchV Art. 76): 7 Produkte aktiv (4 gemeldete plus 3) (`p_ketten_urteil`)

**✅ ERLEDIGT 28.12.2026:** Alle Halsbänder ohne Zugstopp, Stachelhalsbänder und reinen Kettenleinen sind aus dem Verkauf (14 Artikel, TSchV Art. 73 und 76, `dropship/verkaufsverbot-2812/tierschutz.tsv`). Drei Stoffhalsbänder und vier Retrieverleinen haben einen Zugstopp und bleiben. Neue Ware sperrt das Import-Tor, den Bestand prüft `verkaufsverbot_wache.py` täglich. Du musst nichts entscheiden.

1. Entscheide, ob die Ketten-Halsbänder vorsorglich in den Entwurf gehen. Standardvorschlag: JA, die 4 reinen Ketten und Korrekturketten (Hundehalsband P-Kette, Reflektierendes P-Kettenhalsband, P-Kette aus Edelstahl, Halblederhalsband mit Edelstahl-Kette) in den Entwurf; die 2 Nylon-Leinen und das Rindsleder-Halsband bleiben aktiv, bis geklärt ist, ob ein Stopp eingebaut ist (die Sitzung liest dazu die CJ-Daten).
2. Grund: Ein Zughalsband ohne Stopp ist nach Auskunft der Tierschutzstellen in der Schweiz verboten, ein Verstoss trifft dich als Verkäufer (Ruf, Tierschutz, mögliche Anzeige); der Umsatz der Produkte ist nicht gemessen und klein.
3. Optional, wenn du ein verbindliches Urteil willst: schreibe dem Bundesamt für Lebensmittelsicherheit und Veterinärwesen (Fachinformation Hunde: https://www.blv.admin.ch/de/hunde) oder dem Kantonstierärztlichen Dienst deines Kantons und frage, ob Slip-Ketten und Halbwürger ohne Stopp nach Art. 76 TSchV verkauft werden dürfen.
4. Antworte der Sitzung im Chat mit dem Satz unten oder mit «P-Ketten: nein».

### Judge.me: Bewertungsanfragen nach Lieferung (Stand klären, Datenschutz-Absatz entscheiden) (`judgeme_anfrage_einschalten`)

1. Öffne Judge.me: im Shopify-Admin links «Apps» > «Judge.me Product Reviews».
2. Nur ansehen, nichts ändern: «Reviews» > «Review requests». Tippe oben auf den Reiter «Sent». Stehen dort Einträge? Notiere das Datum der ersten und die Zahl; schau auch in «Skipped» und «Failed» nach dem Grund.
3. Wenn «Sent» Einträge hat: die Anfragen laufen schon (Judge.me-Standard). Ändere nichts und schicke der Sitzung nur das Datum der ersten gesendeten Anfrage.
4. Wenn «Sent» leer ist: «Settings» > «Request scheduling» > im Bereich «Timing» auf «Domestic orders» > «Send requests for domestic orders» einschalten > «Order trigger»: «Fulfilled» > «Send review request after»: 21 «Days» > «Save». Sind die Felder grau und gesperrt, läuft die Anfrage über Klaviyo: dann nichts ändern und der Sitzung schreiben.
5. Datenschutz: antworte «Datenschutz Judge.me ja», damit die Sitzung den Absatz unten in die Datenschutzerklärung einsetzt (nur du kannst bestätigen, dass Judge.me wirklich Anfragen versendet).
6. Standard für die zwei Zusatzfragen: Anfragen für die 11 früher gelieferten Bestellungen nachholen: nein (das sind Mails in deinem Namen, erst nach den ersten echten Antworten entscheiden). Foto-Anreiz mit Rabatt: nein vorerst (Google verlangt klare Offenlegung bei belohnten Bewertungen, Trustpilot untersagt Anreize).

```
Bewertungen: Nach Ihrem Kauf laden wir Sie per E-Mail ein, das Produkt zu bewerten. Dafür übermitteln wir Ihren Namen, Ihre E-Mail-Adresse und die Bestelldaten an unseren Auftragsverarbeiter Judge.me (Judge.me Ltd.); die Verarbeitung kann auch ausserhalb der Schweiz und der EU stattfinden. Bewertungen erscheinen mit abgekürztem Namen im Shop. Der Einladung können Sie jederzeit über den Link in der E-Mail widersprechen.
```


### Shop-App: 'Store gestalten' (Kollektionslisten, Logo, Hintergrundbild) und Screenshot 'Ineligible products' (`shop_app_store_gestalten`)

1. Öffne im Shopify-Admin (am Rechner, am Handy ist es mühsam) links «Verkaufskanäle» > «Shop» > im Bereich «Store» «Customize» (englisch «Sales channels > Shop > Store > Customize»).
2. Oben im Auswahlfeld «Shop Store home» wählen. Klicke «Header»: unter «Logo» «Select image» ein quadratisches Logo (mindestens 512 px, PNG oder SVG, transparent) wählen; unter «Background» > «Media» ein Bild 1080 x 1170 px wählen. «Save».
3. Zurück zur Auswahl: Bereich «Collection list» antippen. Im Feld «Heading» einen Titel eintragen (zum Beispiel «Beliebte Kategorien»). «Edit collection list»: die Kollektionen in dieser Reihenfolge wählen (höchstens 10): Uhren, Smartwatches, Weihnachten 2026, Geschenke für Sie, Geschenke für Ihn, Geschenkideen unter CHF 30, Schuhe, Wohnen & Dekoration, Blitzversand Schweiz, Gerade im Trend.
4. Jede Kollektion antippen und über «Select image» ein Cover-Bild setzen (ohne Cover erscheint sie in Shop nicht). «Save».
5. Dann im Shop-Kanal den Katalog öffnen (laut Datei: «Catalog» > «Ineligible products») und je einen Screenshot der Gründe an die Sitzung schicken. Menünamen vorher kurz prüfen, sie sind aus der Datei und nicht bestätigt.

```
Uhren, Smartwatches, Weihnachten 2026, Geschenke für Sie, Geschenke für Ihn, Geschenkideen unter CHF 30, Schuhe, Wohnen & Dekoration, Blitzversand Schweiz, Gerade im Trend
```


### Optional: Block E (Freunde-Aktion) in die Shopify-Bestellbestätigung einsetzen (`block_e_bestellbestaetigung`)

1. Standardvorschlag: erst nach der Messung am 09.12. entscheiden (0 Einlösungen bisher, der Block erreicht nur etwa 7 Käuferinnen pro Woche). Wenn du ihn trotzdem jetzt willst, gehe so vor:
2. Shopify > Einstellungen > Benachrichtigungen > «Customer notifications» > «Order confirmation» > «Edit code».
3. Kopiere den gesamten Code zuerst in eine Textdatei oder Notiz als Sicherung (die Hilfe nennt keine Exportfunktion).
4. Suche im Feld «Email body (HTML)» die Zeile mit </body> und füge den Block unten DIREKT DAVOR ein.
5. Tippe «Preview», dann «Send test email» (geht an dein Admin-Konto), prüfe am Handy Darstellung und den Link «Meinen Einladungslink erstellen», dann «Save». Bei Fehlern: «Revert to» oder die gesicherte Fassung zurückkopieren.

```
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:24px 0;border-top:1px solid #e5e0d8"><tr><td style="padding:18px 20px;font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.5;color:#2c2c2c"><strong>Kennst du jemanden, der gern bei uns bestellen würde?</strong><br>Wer mit deinem Link zum ersten Mal bestellt, spart CHF 5 (ab CHF 55 Warenwert). Du bekommst CHF 5, sobald die Bestellung angekommen ist.<br><a href="{{ shop.url }}/pages/freunde-einladen?ref={{ order.order_number }}" style="color:#8b7355">Meinen Einladungslink erstellen</a></td></tr></table>
```


### Judge.me 'Review requests' nie bestätigt: 28 fällige Bestellungen, nur 2 echte Bewertungen von 36 Käufern (`judgeme_anfrage_unbestaetigt`)

1. Judge.me öffnen (Shopify-Admin > Apps > Judge.me Product Reviews) > «Reviews» > «Review requests» > Reiter «Sent». Datum der ersten gesendeten Anfrage und die Zahl notieren; bei leerem Reiter «Skipped» und «Failed» ansehen.
2. Sind Anfragen gesendet worden: nichts ändern, nur das Datum der Sitzung schicken. Sind keine gesendet worden: «Settings» > «Request scheduling» > «Timing» > «Domestic orders» einschalten, Auslöser «Fulfilled», 21 «Days», «Save» (Details im Punkt judgeme_anfrage_einschalten).
3. Antworte der Sitzung mit dem Satz unten.

```
Judge.me Anfragen: Sent-Reiter hat ... Einträge, erste am ...
```


### Judge.me: 119 Importer-Bewertungen nach dem Import-Stopp noch sichtbar, Entscheid 'ausblenden' (`judgeme_nach_stopp_sichtbar`)

1. Frage: Sollen die 119 noch sichtbaren Importer-Bewertungen (erfundene Absender, nur 4–5 Sterne) ausgeblendet werden? Standardvorschlag: JA. Ausblenden ist umkehrbar (curated=ok), Löschen gibt es nur im Judge.me-Admin und geschieht nicht.
2. Preis: die angezeigten Sterne einzelner Produkte sinken etwas; Gewinn: keine unechten Bewertungen mehr im Shop, passend zu den 1191 schon ausgeblendeten.
3. Antworte der Sitzung im Chat mit dem Satz unten.

### Baustein 'Sorglos shoppen: Geprüfte Angaben …' steht weiter in den Produkttexten (jetzt 55137) (`block_geprueft_angaben_53000`)

1. Frage: Soll der Baustein aus allen rund 55000 Produkttexten entfernt werden? Standardvorschlag: NEIN für den Bestand, JA nur für neue Produkte (Importer-Zeile).
2. Begründung in Zahlen: Microsoft hat den Store seit 26.11. genehmigt; die Kundin sieht den Baustein auf der Produktseite nicht; 55137 Schreibvorgänge kosten Tage im geteilten Shopify-Eimer ohne gemessenen Nutzen; Fehlerrisiko im Text.
3. Antworte der Sitzung im Chat mit dem Satz unten (oder 'Baustein Bestand: ja', dann plant die Sitzung die Batches).

### 93 veraltete FR-Übersetzungen: Entscheid Gemini-Textschlüssel / Translate & Adapt / Rückfall (`fr_uebersetzungen_93_veraltet`)

1. Standardvorschlag: JA, Gemini-Gratis-Schlüssel anlegen (5 Minuten, kostenlos). Danach arbeitet die Sitzung die 93 plus 57 neuen Texte ab. Alternativen: Shopify 'Translate & Adapt' (die Hilfe nennt nur die automatische Übersetzung und das wöchentliche Auto-sync in manchen Ländern, Kosten und Menüpfade sind dort nicht lesbar) oder gar nichts tun (die alten FR-Texte bleiben sichtbar).
2. Öffne am Handy https://aistudio.google.com/apikey und melde dich mit deinem Google-Konto an (Nutzungsbedingungen akzeptieren).
3. Tippe «Create API key» (neue Nutzer bekommen ein Standardprojekt). Wähle ein Projekt OHNE Abrechnung. Kopiere den Schlüssel.
4. Öffne die Umgebungs-Einstellungen dieser Sitzung (Umgebungsmenü in der Titelleiste der Sitzung > «Edit»). Lege dort eine Umgebungsvariable mit dem Namen GEMINI_API_KEY_TEXT an und füge den Schlüssel als Wert ein; wird «Network secrets» angeboten, ist der Eintrag als Variable trotzdem richtig, weil die Skripte die Variable lesen. Füge den Schlüssel NIE in den Chat ein.
5. Schreibe der Sitzung nur: «Gemini-Schlüssel eingetragen». Er wirkt nach dem nächsten Container-Neustart (bis zu 1 Stunde).

### Bild-Reels (aus Bildern gebautes Video): als Format ERLAUBT (ja); auf Instagram/Facebook weiter NEIN (Standard). Kein manueller Schalter: die Sperre rechnet … (`bild_reels`)

Termin: 2026-12-09 (YouTube-Stichprobe n >= 10 entscheidet; dann Facebook-Frage mit neuen Zahlen)

1. Wenn du den Standard willst (Bild-Reels nur auf TikTok und YouTube, auf Instagram/Facebook nur Video-Reels aus dem Lieferantenvideo): tu nichts. Dann ändert sich nichts.
2. Willst du Facebook zusätzlich öffnen: Claude-App (oder claude.ai/code) öffnen -> Sitzung «Luxestyle status» -> den Satz unten ins Nachrichtenfeld einfügen und senden.
3. Die Sitzung baut dann die Trennung (Instagram bleibt aus) und meldet «Facebook-Bild-Reel geplant» mit der Metricool-Nummer. Prüfen: app.metricool.com -> Planung/Kalender -> beim nächsten Instagram/Facebook-Reel-Termin steht ein Eintrag NUR bei Facebook mit einer Videodatei «bildreel_...».

```
Bild-Reels: Instagram nein, Facebook ja (nach dem YouTube-Urteil am 09.12. umsetzen)
```


### TikTok-Bio-Link (anklickbares Feld «Links») nicht gesetzt: heute nicht setzbar (569 Follower statt 1'000; kein CH-Firmendokument für das Business-Konto). … (`tiktok_bio_link`)

Termin: Neubewertung bei 1'000 Followern oder sobald ein CH-Firmendokument vorliegt (kein fester Termin; Follower-Wachstum 30 T netto 0)

1. Standard: nichts tun. «luxestyle.ch/tt» steht schon im Bio-Text und leitet auf die Kollektion «aus TikTok und Instagram» (gemessen 301 -> 200). Das anklickbare Feld gibt es laut TikTok erst ab 1'000 Followern oder mit verifiziertem Business-Konto.
2. Berechtigung prüfen (30 Sekunden, nur ansehen): TikTok-App -> unten «Profil» -> «Profil bearbeiten». Gibt es eine Zeile «Links» mit «Hinzufügen»? Nein: noch nicht berechtigt, hier aufhören. Ja: weiter mit Schritt 3.
3. Link setzen: bei «Links» auf «Hinzufügen» tippen, den Text unten einfügen, den Anweisungen folgen und speichern. Danach muss unter Name/Bio ein anklickbarer Link stehen.
4. Nur wenn du ein Firmendokument hast (Handelsregister-Auszug, MWST-Bescheinigung oder amtliche Registrierungs-/Gründungsbescheinigung; evtl. UID-Auszug von uid.admin.ch, ob TikTok ihn annimmt ist nicht belegt): TikTok-App -> Profil -> Menü (drei Striche oben rechts) -> «Einstellungen und Datenschutz» -> «Konto» -> «Business-Verifizierung» -> den Schritten folgen, Dokument als PDF/Foto hochladen (laut TikTok bis zu 5 Werktage Prüfung); danach Schritt 2-3.
5. Optionaler Test, ob der Bio-TEXT in der App anklickbar ist (im Web ist er es nicht): Profil öffnen, auf «luxestyle.ch/tt» im Bio-Text tippen. Öffnet sich die Kollektion, ist nichts weiter nötig; passiert nichts, ist der Text nur zum Abtippen.
6. Der Sitzung kurz melden: «Link gesetzt», «noch nicht berechtigt» oder «Bio-Text ist klickbar».

### Social-Vorlauf (Metricool 7 Tage voraus) seit 25.10. aus; Entscheid «rollierend weiter?» nie gegeben. Standard: NEIN, jetzt nicht. Achtung: das Schalter-Wort … (`social_vorlauf_rollierend`)

Termin: 2026-12-20 (Neubewertung, wenn >= 21 postbare Reels und >= 3 Karussell-Sets im Vorrat stehen)

1. Standard (nein): nichts tun. Der Autopilot postet wie bisher (letzte 24 h: 8 von 9 Posts).
2. Willst du das 7-Tage-Netz trotzdem: Claude-App (oder claude.ai/code) öffnen -> Sitzung «Luxestyle status» -> den Satz unten einfügen und senden (eine der beiden Zeilen).
3. Die Sitzung stellt dann das Datum um (nicht das Wort «rollierend»), passt das Raster an den heutigen Takt an, testet und meldet «Vorlauf an: N Slots».
4. Prüfen: app.metricool.com -> Planung/Kalender: für die nächsten 7 Tage stehen Einträge auf TikTok (4 je Tag), YouTube (3), Instagram/Facebook (2) und Pinterest.

```
Entweder: Vorlauf: ja, 7 Tage rollierend (Raster an den Takt anpassen)
Oder: Vorlauf: nein, bleibt aus
```


### BigBuy: Eingang der Wallet-Auszahlung (Ticket HT60802, fällig bis 23.10.) ist nicht belegt — Betreiber muss Bank und BigBuy-Konto ansehen (`bigbuy_rueckzahlung_eingang`)

Termin: 2026-12-11

1. Standardvorschlag: JA, diese Woche prüfen (5 Minuten). EUR 1'000 sind mehr als der gesamte Umsatz der letzten 30 Tage (CHF 574 in 15 Bestellungen) und seit 59 Tagen ohne Nachweis.
2. Handy: E-Banking-App deiner Bank öffnen -> das Konto, das du bei BigBuy für Auszahlungen angegeben hast -> Umsätze/Buchungen -> Zeitraum ab 08.10.2026.
3. Nach einem Eingang von EUR 1'000.00 (oder dem CHF-Betrag, den die Bank daraus gemacht hat) suchen; Absender BigBuy bzw. All 4 Business, Verwendungszweck mit 966388 oder HT60802. Datum und Betrag notieren, oder «nichts».
4. Zusätzlich im BigBuy-Konto: https://www.bigbuy.eu im Browser öffnen, anmelden (dein Konto wurde mit Google-Anmeldung eingerichtet) -> Control Panel -> Wallet -> Bewegungen. Steht die Auszahlung unter «Transactions Confirmed» (ausgeführt) oder noch unter «Pending Movements» (nicht ausgeführt)? Ein Screenshot reicht.
5. Eingang da: der Sitzung schreiben «BigBuy EUR 1'000 am TT.MM. eingegangen». Damit ist der Punkt erledigt.
6. Eingang nicht da: der Sitzung schreiben «BigBuy nicht angekommen» (sie sendet den Text unten als Antwort auf HT60802 über Gmail), oder selbst: Gmail-App -> Suche HT60802 -> Mail öffnen -> Antworten -> Text einfügen -> Senden. KEIN neues Ticket eröffnen (BigBuy schliesst Doppel-Tickets). Ist HT60802 inzwischen geschlossen: https://www.bigbuy.eu/en/contact -> Kundenbereich -> geschlossene Anfragen -> HT60802 wieder öffnen.

```
Subject: Re: HT60802 – RETIRADA ID 966388 – EUR 1,000.00 not received

Dear BigBuy team,

Customer no. 966388. On 8 October 2026 you confirmed in ticket HT60802 that the balance of my Wallet (EUR 1,000.00) was transferred to my bank account and would be credited within a maximum of 15 days. That period ended on 23 October 2026. I have not received the money, and the confirmation e-mail you announced never arrived. In my Control Panel (Wallet) the withdrawal currently shows as: [Transactions Confirmed / Pending Movements – please fill in].

Please send me (1) the transfer proof with date, amount and the last four digits of the account it was sent to, and (2) if the transfer failed or was returned, execute the payout again to the bank account stored in my BigBuy account. I am answering in the original ticket as you asked, instead of opening a new one.

Thank you and kind regards
LuxeStyle CH – customer no. 966388
```


### CJ-Erstattungen USD 70.75 (#1017 25.54, LX1046 35.54, LX1042 9.67) als erledigt gemeldet, aber nicht im CJ-Wallet — Eingang bei Karte/PayPal prüfen (`cj_erstattungen_nicht_im_wallet`)

Termin: 2026-12-14

1. Standardvorschlag: JA, prüfen (ca. 10 Minuten). USD 70.75 sind etwa 10 % des Umsatzes der letzten 30 Tage (CHF 574); kein Eilfall, aber ohne Prüfung bleibt unbelegt, ob das Geld je ankam. Nur Lesen, nichts bezahlen, nichts ändern.
2. Am Handy im Browser https://cjdropshipping.com öffnen und mit dem CJ-Konto anmelden, mit dem du Bestellungen bezahlst.
3. Wallet öffnen: https://app.cjdropshipping.com/myCJ.html#/myCJWallet (alternativ im CJ-Menü «My CJ» -> «Wallet»). Dort die Buchungsliste ansehen: gibt es Gutschriften über 25.54, 9.67 oder 35.54 USD (um den 22.09., 24.11., 30.11.) oder Abbuchungen, die sie aufgebraucht haben? Notiere, was du siehst (auch «nichts»). Die genaue Beschriftung der Liste ist nicht gemessen.
4. Dispute-Liste öffnen: https://cjdropshipping.com/newmycj/dispute/list -> je Fall (LX1046, LX1042, #1017) die Zeile antippen: dort steht der Status und, ob «Back in balance» (Wallet) oder «Return to the original way» (ursprüngliche Zahlung) gewählt war.
5. Karte/PayPal prüfen: in PayPal «Aktivitäten» bzw. in der Kreditkarten-App nach Gutschriften von CJ / CJDROPSHIPPING suchen: USD 35.54 (oder CHF-Gegenwert) ab 30.11., USD 9.67 ab 24.11., USD 25.54 ab 23.09.
6. Der Sitzung in einer Zeile antworten, zum Beispiel «35.54 ja am 04.12. / 9.67 nein / 25.54 war im Wallet und ist verbraucht». Mehr nicht.
7. Fehlt nach dem 14.12. noch eine Gutschrift (Kartenrückbuchungen brauchen einige Werktage; der Richtwert ist nicht von CJ belegt), sendet die Sitzung den englischen Text unten an den CJ-Support; du musst dann nichts tun.

```
Subject: Refunds shown as 'processed' – please confirm where they were paid (LX1046, LX1042, #1017)

Hello CJ Support,

please confirm for each refund below where the money was paid out (CJ wallet or original payment method) and send us the transaction date/reference:

1) Dispute SH2611300332224514400, our order LX1046 (CJ order SD2611240711180655600), USD 35.54 – your mail of 30 Nov 2026 says the original payment was refunded. Nothing has arrived on our card/PayPal as of [date].
2) Dispute SH2611241026044482600, our order LX1042, USD 9.67 – refund 'Processed' on 24 Nov 2026.
3) Dispute SH2609221642351280900, our order #1017, USD 25.54 – 'Processed' on 23 Sep 2026; you told us on 18 Sep that it would go to the CJ wallet.

The CJ wallet currently shows only USD 9.08 (LX1047). Please reply by mail; no new dispute is needed.

Thank you
LuxeStyle CH
```


### Spocket Pro (USD 59.99/Monat, 24 bei Jahreszahlung): Betreiber-Entscheid offen — Standardvorschlag NEIN (`spocket_pro_entscheid`)

1. Standardvorschlag: NEIN, jetzt nicht. Gründe mit Zahlen: (1) Engpass ist Verkehr (rund 1'300 Sitzungen und 15 Bestellungen in 30 Tagen), nicht das Sortiment (250 Spocket-Produkte gegen etwa 58'000 aktive); (2) Einfuhrabgaben bei der Zustellung sind eine Preisüberraschung für Schweizer Kundinnen; (3) ein zweiter, ungewachter Bestellweg; (4) diese Woche sind schon bis CHF 270 für Anzeigen-Tests gebunden.
2. Wenn du dem Vorschlag folgst: der Sitzung nur «Spocket nein» schreiben. Die Sitzung schliesst den Punkt im Journal; bei Spocket ist kein Klick nötig.
3. Nur falls du trotzdem testen willst (7 Tage gratis, nur der monatliche Plan): https://www.spocket.co/pricing öffnen -> Tab «Monthly» -> Karte «Professional» -> «Start for FREE» -> Konto anlegen und den Shopify-Shop verbinden.
4. Direkt nach dem Start im Kalender «Spocket kündigen» auf Tag 6 eintragen. Kündigen: Spocket-App -> Settings (linke Leiste) -> Membership -> «Cancel».
5. Im Test prüfen und der Sitzung melden: (a) Katalogfilter «Versand nach Schweiz»: wie viele Produkte in Uhren/Haustier/Geschenke; (b) Lieferzeit und wer verzollt; (c) Marge gegen CJ.

### NEU gefunden: Fortura-Rechnungen 1041116 (CHF 216.20, fällig 02.08.) und 1051158 (CHF 24.30, fällig 09.11.) — Zahlstand nicht belegt (`fortura_rechnungen_zahlstand`)

1. Standardvorschlag: JA, kurz prüfen (2 Minuten). Fortura ist der einzige Lieferant mit Schweizer Lager, und die Rechnungen laufen mit 10 Tagen Zahlungsziel; ein stiller Verzug wäre gerade jetzt, wo der Server ausfällt, unnötig.
2. Handy: E-Banking-App öffnen -> Zahlungen/Umsätze -> nach «Fortura» suchen, Zeitraum ab 23.07.2026.
3. Prüfen: ist die Zahlung über CHF 216.20 (Rechnung 1041116) und die über CHF 24.30 (Rechnung 1051158) abgebucht?
4. Beide da: der Sitzung «Fortura-Rechnungen bezahlt» schreiben, mehr nicht.
5. Eine fehlt: den Zoho-Posteingang von info@luxestyle.ch öffnen -> Mail «Rechnung zum Auftrag 1051158» (bzw. 1041116) -> PDF öffnen -> im E-Banking «QR-Rechnung scannen» -> Betrag prüfen -> Zahlung selbst freigeben (die Sitzung zahlt nie).

### Sechs Entscheide mit Standard «nein»: Ricardo, local.ch, search.ch, Trusted Shops, Trustpilot-Sterne-Widget, US-Markt (`standard_nein_entscheide`)

1. Öffne die Chat-Sitzung mit Claude, in der du sonst schreibst (Handy-App oder claude.ai).
2. Lies die eine Zeile im Einfügetext: sie enthält alle sechs Entscheide, schon mit «nein» vorbelegt.
3. Bist du einverstanden, schreibe nur: Standard ok. Willst du einen Punkt doch, schreibe seinen Namen und «ja», zum Beispiel: Trusted Shops ja.
4. Bei «ja» bekommst du von der Sitzung eine Klickanleitung für genau diesen Punkt. Konto, Vertrag und Zahlungsangaben gibst nur du ein.

```
Standard ok: Ricardo nein · local.ch nein · search.ch nein · Trusted Shops nein · Trustpilot-Sterne-Widget nein · US-Markt nein.
Abweichung (Beispiel): Trusted Shops ja.
```


### ChatGPT: Testkauf in der ChatGPT-App (optional) und Business-Profil beanspruchen (optional) (`chatgpt_optionale_betreiberschritte`)

1. Testkauf am Handy: ChatGPT-App öffnen (angemeldet).
2. Neue Unterhaltung starten und eintippen: Rizinusöl Wickel Schweiz kaufen. Senden.
3. In der Antwort die Karte oder den Link von luxestyle.ch antippen. Beobachten: Öffnet sich die Seite und lädt sie zügig?
4. Auf der Produktseite «In den Warenkorb» tippen, dann «Zur Kasse».
5. In der Kasse bis zur Zahlungsauswahl gehen, aber NICHT bezahlen. Notieren: Sind TWINT, Karte, PayPal und Klarna sichtbar? Kommt unter CHF 50 ein Versandzuschlag von CHF 7.00 überraschend?
6. Dieselbe Kette im normalen Handy-Browser (Safari oder Chrome) auf luxestyle.ch wiederholen und Unterschiede notieren.
7. In den Chat schreiben: Testkauf: hakt bei ___ (oder: Testkauf: alles ok).
8. NUR bei Ja zum Business-Profil, am Computer: https://chatgpt.com/business-hub öffnen, anmelden (am besten mit einem Konto auf info@luxestyle.ch), nach LuxeStyle suchen, Treffer wählen, bestätigen (Code per E-Mail, SMS, DNS-Eintrag oder über den Shopify-Shop).
9. NUR bei Ja: «Verify with Persona»: Ausweis hochladen, Name und Adresse genau wie im Impressum, keine UID erfinden. NIE «Ads», «Pixel», «Kampagne» oder «Sponsor» anklicken und kein Zahlungsmittel hinterlegen.

```
Testkauf: ja, mache ich heute. Business-Profil: nein, zurückgestellt bis 18.12.
(Falls doch: Business-Profil ja.)
```


### COWORK-BEFEHL Punkte C-H (22.09.): E Absender-E-Mail offen, F und H3 erledigt, H4 Entscheid, C/D/G überholt oder nicht gemessen (`cowork_c_h_restpunkte`)

1. Öffne in Shopify die Benachrichtigungen: https://admin.shopify.com/store/au3j0y-hq/settings/notifications (Menüpfad: Einstellungen → Benachrichtigungen).
2. Im Abschnitt «Absender-E-Mail» muss info@luxestyle.ch stehen. Steht dort etwas anderes: eintragen, «Speichern», dann im Posteingang info@ (Zoho) die Mail von Shopify öffnen und den Link antippen (24 Stunden gültig).
3. Im selben Abschnitt auf «E-Mail-Domain-Authentifizierung» (Email domain authentication) tippen und den Status lesen. «Authenticated» = fertig, melde das im Chat. «Needs setup», «Invalid DNS» oder «Update recommended» = weiter mit Schritt 4.
4. Auf «Manuelle Einrichtung» (Manual setup) tippen. Shopify zeigt eine Tabelle mit CNAME-Einträgen (Typ, Name, Wert). Trage jede Zeile ein, die Anzahl kann variieren. Name und Wert je lange drücken und kopieren.
5. Namecheap öffnen: https://ap.www.namecheap.com/domains/list/ → anmelden → Domain luxestyle.ch → «Manage» → Reiter «Advanced DNS» → «Add New Record» → Typ «CNAME Record».
6. «Host» = nur der Teil des Namens vor .luxestyle.ch, «Value» = der Wert von Shopify, TTL «Automatic». Mit dem Haken speichern («Save All Changes»). Für jede Zeile der Shopify-Tabelle wiederholen.
7. Vorhandene Einträge nicht ändern oder löschen: _dmarc (v=DMARC1; p=none), SPF/TXT und die MX-Zeilen für Zoho müssen bleiben.
8. Zurück in Shopify auf «Ich habe die DNS-Einträge aktualisiert» (I updated DNS records) tippen. Der Status wechselt auf «Propagating» und nach Minuten bis höchstens 48 Stunden auf «Authenticated».
9. Test: Einstellungen → Benachrichtigungen → «Bestellbestätigung» → «Testmail senden». In info@ prüfen, dass der Absender info@luxestyle.ch zeigt und nicht store+…@shopifyemail.com.

```
E: mache ich heute (Absender-Domain bei Shopify und Namecheap).
F: nichts tun.
H3: WELCOME10 behalten.
H4: Helm-Entwürfe bleiben Entwurf; für die 23 aktiven Kinderhelme CJ-Nachweis anfragen ja.
```


### Datenschutzerklärung nennt laufende Dienste nicht (Judge.me, Klaviyo, Clarity, TikTok-Pixel, UpPromote) und hat 25 ß (`datenschutz_dienste_nicht_genannt`)

1. Lies den Abschnitt im Einfügetext auf dem Handy. Er nennt nur Dienste, die wir im Shop als laufend gemessen haben.
2. Prüfe zusätzlich, welche Pixel wirklich laufen: Shopify-Admin → Einstellungen → Kundenereignisse (https://admin.shopify.com/store/au3j0y-hq/settings/customer_events). Schreibe in den Chat, welche Einträge dort stehen (zum Beispiel Facebook & Instagram, Google & YouTube, TikTok, Pinterest).
3. Beantworte eine Frage: Nutzt du das Partnerprogramm (UpPromote) aktiv? Wenn nein, schalten wir die App-Einbettung ab, statt sie in die Erklärung aufzunehmen.
4. Antworte im Chat «Datenschutz ja» (oder mit Änderungen). Die Sitzung sichert den alten Text, prüft die Anbieter-Sitze und setzt den Abschnitt ein (Shopify → Einstellungen → Richtlinien → Datenschutzerklärung).
5. Kontrolle danach: https://luxestyle.ch/policies/privacy-policy öffnen und im Browser «Auf Seite suchen» nach «Weitere Dienste» benutzen.

```
<h3>Weitere Dienste auf dieser Website</h3>
<p>Neben Shopify setzen wir die folgenden Dienste ein. Wir nennen jeweils Zweck, Daten und Empfänger. Wo Daten ins Ausland gelangen, nennen wir das Land; fehlt dort ein angemessenes Datenschutzniveau, stützen wir uns auf Standardvertragsklauseln oder auf deine Einwilligung.</p>
<ul>
<li><strong>Kundenbewertungen (Judge.me Ltd, London, Vereinigtes Königreich):</strong> Wenn du eine Bewertung abgibst, übermitteln wir Name, E-Mail-Adresse und Bestellangaben an Judge.me. Die Bewertung wird auf unseren Produktseiten angezeigt. Grundlage ist unser berechtigtes Interesse an echten Kundenbewertungen.</li>
<li><strong>E-Mail-Versand (Klaviyo, Inc., USA):</strong> Für Newsletter sowie Warenkorb- und Bestellmails übermitteln wir deine E-Mail-Adresse, deinen Namen und Angaben zu Warenkorb und Bestellung an Klaviyo. Newsletter erhältst du nur mit deiner Einwilligung und kannst dich jederzeit über den Abmeldelink abmelden.</li>
<li><strong>Webanalyse (Microsoft Clarity, Microsoft, USA):</strong> Clarity zeichnet auf, wie die Website genutzt wird (Klicks, Mausbewegungen, Scrollen, Gerät), und erstellt daraus Auswertungen. Wir nutzen sie, um die Website zu verbessern (berechtigtes Interesse).</li>
<li><strong>Werbemessung (TikTok-Pixel, TikTok Technology Limited, Irland, und TikTok Information Technologies UK Limited, Vereinigtes Königreich):</strong> Nur nach deiner Zustimmung im Cookie-Banner lädt der TikTok-Pixel und meldet Seitenaufrufe, Warenkorb und Käufe an TikTok, damit wir die Wirkung von Werbung messen können. Dabei können Daten in Länder ausserhalb der Schweiz gelangen.</li>
<li><strong>Partnerprogramm (UpPromote, UpPromote Technology Joint Stock Company, Server in den USA):</strong> Kommst du über einen Partner-Link zu uns, speichert UpPromote ein Cookie und ordnet den Kauf dem Partner zu. Dafür verarbeitet UpPromote Bestelldaten aus unserem Shop.</li>
<li><strong>Kanäle von Facebook, Instagram, Google, TikTok und Pinterest:</strong> Findest du uns über diese Kanäle, gelten zusätzlich deren Datenschutzerklärungen.</li>
</ul>
<p>Du kannst der Bearbeitung jederzeit widersprechen: Eine kurze Nachricht an <a href='mailto:info@luxestyle.ch'>info@luxestyle.ch</a> genügt.</p>

Hinweis für die Sitzung: Der Punkt UpPromote bleibt nur, wenn das Partnerprogramm aktiv ist. Zusätzlich überall ß durch ss ersetzen (einschliesslich, gemäss, ausserhalb, Massnahmen, rechtmässige, Verstösse, ausserdem, Sicherheitsmassnahmen, Rechtmässigkeit).
```


### Mobilnummer des Betreibers steht in 6 Rechtstexten, die Kontaktseite sagt «keine Telefon-Hotline» (`telefonnummer_widerspruch`)

1. Entscheide: Nummer öffentlich lassen oder entfernen. Empfehlung: entfernen.
2. Die Sitzung sichert die sechs Texte, ersetzt die Zeile durch den Ersatztext aus dem Einfügetext und liest zurück.
3. Kontrolle am Handy: https://luxestyle.ch/policies/contact-information, /policies/legal-notice und /policies/terms-of-service öffnen und im Browser «Auf Seite suchen» nach den ersten Ziffern deiner Nummer suchen: kein Treffer.
4. Willst du erreichbar bleiben: schreibe «Geschäftsnummer ja» und richte eine separate Nummer oder Weiterleitung ein, bevor sie eingetragen wird.

```
Du-Form (Kontaktseite, AGB-Kontakt): Telefon: Eine Telefon-Hotline gibt es bewusst nicht. Schreib uns per E-Mail an info@luxestyle.ch oder über das Kontaktformular; du bekommst eine schriftliche Antwort.
Sie-Form (Impressum, falls dort förmlich geschrieben wird): Telefon: Eine Telefon-Hotline gibt es bewusst nicht. Schreiben Sie uns per E-Mail an info@luxestyle.ch oder über das Kontaktformular; Sie erhalten eine schriftliche Antwort.
```


### Stimme, Avatar, Musik (Betreiber 21.12.2026 «suno.ai elvenlabs und heygen, du darfst alles brauchen für mehr verkäufe», «alles einrichten mit anleitung und link») (`stimme_elevenlabs`, `avatar_heygen`, `musik_suno_drive`, `stimme_azure_gratis`)
- **ElevenLabs:** API-Schlüssel auf elevenlabs.io (Profil → API Keys) erstellen, dann in claude.ai/code → Umgebung «Standard-Cloud-Umgebung» → Bearbeiten → Network secrets: Host `api.elevenlabs.io`, Kopfzeile `xi-api-key`, ohne «Bearer». Gratis-Plan = keine kommerzielle Lizenz (Hilfe-Center ElevenLabs, geprüft 21.12.) → ohne bezahlten Plan nur Hörproben; Werbung erst ab Plan Starter (Betreiber-Entscheid).
- **HeyGen:** Schlüssel auf platform.heygen.com/api-keys, Network secret Host `api.heygen.com`, Kopfzeile `X-Api-Key`. API-Guthaben separat vom App-Abo, kein Gratis-Guthaben seit Februar 2026 (HeyGen-Hilfe, geprüft 21.12.); ohne Guthaben nur Auflisten. Erster Avatar-Clip wird dem Betreiber vor Veröffentlichung gezeigt.
- **Suno:** keine Schnittstelle → Lieder (WAV/MP3) in den Drive-Ordner «LuxeStyle Musik (für Reels)» https://drive.google.com/drive/folders/1ygbZYokclJeYuT52ynfUIG_KNQtFM20d (am 21.12. von der Sitzung angelegt). Nur Lieder, die seit dem Pro-Abo (20.12.2026 13:55 UTC) entstanden sind (Suno-Hilfe: kein rückwirkendes Werberecht für Gratis-Lieder).
- **Azure (optional, gratis):** Schlüssel antwortet 401 (gemessen 21.12.); neuer Schlüssel im Azure-Portal (Speech, Switzerland North, Tarif F0) → Umgebungsvariable `AZURE_SPEECH_KEY` ersetzen; wirkt nach dem nächsten Container-Neustart.
- **Danach (Sitzung):** `tools/medien_eingang.py` (im Bau, Workflow wf_b5c30a3d-703) prüft zweimal täglich über den Proxy, ob ein Schlüssel ankommt, und holt neue Drive-Lieder (Ledger `dropship/_medien_eingang.tsv`).
