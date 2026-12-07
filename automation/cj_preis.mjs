// cj_preis.mjs — EINE Preis- und Kostenrechnung für ALLE CJ-Importer.
//
// WARUM EINE DATEI:
// Am 22.08.2026 nachgezählt hatte JEDER Importer seine eigene Formel — und nur EINE davon
// war die korrigierte:
//   cj_category_fill.mjs   max(landed·1,4 · landed·1,167+8,2 · 16.90)   ✅ (Fix vom 20.08.)
//   cj_sku_import.mjs      max(u·m, 4.90), Fracht erst ab 0,4 kg       ⛔ Boden CHF 4.90
//   cj_trending_import.mjs landed = u·0,9 + 8 (pauschal), Boden 14.90   ⛔ Gewicht ignoriert
//   cj_gaps_import.mjs     max(9.90, usd·kurs·marge)                    ⛔ gar keine Fracht
// `cj_sku_import.mjs` steht in vier Runner-Aufrufen, legte also täglich Ware mit einem
// Boden an, den der Preisboden-Lauf vom 12.08. schon einmal bei 2'355 Produkten von Hand
// anheben musste. Ein Fix an einer Stelle heilt so nichts — dieselbe Geschwister-Lehre wie
// bei der viermal kopierten Farbtabelle und bei publishVerified().
//
// GRUNDLAGE DER ZAHLEN (gemessen, nicht geschätzt):
//   Fracht China→CH je ARTIKEL: $6.34 · $9.49 · $15.77 · $19.35 (Orders #1011, LX1013, LX1015).
//   CJ zerlegt Mehrfachbestellungen und berechnet jede Sendung einzeln — zwei Artikel sind
//   zwei Frachten. Die Fracht hängt am GEWICHT, nicht am Preis.
//   Umrechnung 0.9 statt Tageskurs 0.79: rechnet die Marge klein, nicht schön.

// ⚠️ 23.08.2026 — DER BODEN VON CHF 15 WAR FALSCH, und er verfälschte JEDE Margenrechnung
// im ganzen Katalog nach unten. Er stand auf einem Zirkelschluss: `cj_kosten_backfill.mjs`
// berechnet `unitCost` selbst mit genau dieser Formel, also war jede Kostenzahl per
// Konstruktion ≥ 15 — und diente dann als «Beleg» für den Boden.
//
// CJ live nach Frachtquoten gefragt (CN→CH, je 1 Stück) und gegen die Formel gerechnet:
//     20 g  gemessen  4.34 CHF | alter Boden 15.00  (Faktor 3,5 zu hoch)
//    270 g  gemessen  8.17 CHF | alter Boden 15.00
//    840 g  gemessen 16.38 CHF | Formel      17.09
//   1250 g  gemessen 25.22 CHF | Formel      23.77
// Die Regression über sechs Messpunkte ergibt `3.84 + 16.42·kg` (CHF) — der LINEARE Teil
// der Formel war also die ganze Zeit richtig, nur der Boden nicht. Zwei der vier eigenen
// Bestellmessungen liegen ebenfalls darunter (LX1013: $6.34 und $9.49 für zwei Sendungen).
//
// Neuer Boden CHF 5.00: knapp über dem gemessenen Minimum von 4.34, als Sicherheitsmarge.
// ⚠️ Am schweren Ende UNTERschätzt die Formel (23.77 gegen gemessene 25.22) — dort ist die
// konservative Rundung an anderer Stelle das Gegengewicht, und dort sitzt auch das echte
// Margenproblem, nicht bei der leichten Ware.
// ⚠️ CJ LIEFERT BEI MEHR-VARIANTEN-PRODUKTEN SPANNEN, KEINE ZAHLEN (27.08.2026).
// Beim «Mehrzweck-Organizer fürs Pult» (pid 2511301329441606400) antwortet CJ:
//     sellPrice "4.41-12.22"   ·   productWeight "1600.00-5000.00"
// Der bisherige Ausdruck `('' + usd).split('--')[0]` sucht ZWEI Bindestriche und trennt
// deshalb NIE; `parseFloat` bricht dann am ersten Bindestrich ab und liefert **4.41** und
// **1600** — also durchgehend die billigste und leichteste Variante.
// Gerechnet für dieses eine Produkt (Verkaufspreis CHF 39.90):
//     angenommen 1,6 kg / $4.41 → Kosten CHF 34.10  → +5.80
//     tatsächlich 5,0 kg / $12.22 → Kosten CHF 96.90 → **−57.00**
// Genommen wird deshalb die OBERE Grenze: sie beschönigt nie. Ein zu hoher Preis kostet
// einen Verkauf, ein zu tiefer kostet Geld bei jedem Verkauf.
const obereGrenze = w => {
  const teile = ('' + w).split(/[-–—]/).map(x => parseFloat(x)).filter(x => !isNaN(x));
  return teile.length ? Math.max(...teile) : 0;
};

// ⚠️ 07.12.2026 — PREIS-AUSREISSER AN DER QUELLE (Auftrag preis_ausreisser_importer_filter).
// `obereGrenze()` oben preist eine Spanne mit der OBEREN Zahl; die Gruppenfilter der Importer lasen aber nur die UNTERE
// («3.2 -- 390» zählte als 3.2). Solange die Auswahl-Pipeline das Produkt nicht in echte Varianten zerlegt (sie baut nur bis
// Spreizung 2×, sonst MANUELL), trägt die EINE Standardvariante den Höchstpreis: «Kissenbezug» CHF 441.90 bei EK 322 (der
// Nachbar 21.90), «Drehfutter» CHF 4'245.90 — im Shop, im Google-Feed, in jeder Kollektion.
// GEMESSEN 07.12.: 115 von 10'430 Produkten mit offener Auswahl hatten eine CJ-Spreizung ≥ 5× (97 davon unter CHF 100 Shoppreis,
// also ausserhalb der Wache preis_ausreisser_wache.py). Von den 3'538 Neuimporten der letzten 14 Tage trifft der Filter 26 (0,73 %,
// ~1,9/Tag, alle mit offener Auswahl). Echte Variantenprodukte (2'770 der 3'538) zeigen im Shop nur selten eine weite Spreizung: 21 mit
// ≥ 2×, 5 mit ≥ 3×, keines mit ≥ 5× (nur 2 der 21 liegen am Preisboden 16.90, der die Spreizung drückt) — der Filter kostet also
// höchstens einzelne Variantenprodukte. cj_sku_import hat seinen eigenen Deckel (MAXCHF 200); cj_gaps_import preist mit dem BILLIGSTEN
// Variantenpreis und hat einen Kostendeckel: beide brauchen den Filter nicht.
// `spannenFaktor` liest dieselben Zahlen wie `obereGrenze` (gleicher Trenner, gleiches parseFloat): obere / untere Zahl der
// Spanne, 0 wenn es keine Spanne ist («12.5», «», null, eine Zahl). Eine Null als untere Zahl zählt nicht (Preise sind > 0).
export const spannenFaktor = w => {
  if (typeof w === 'number') return 0;   // eine einzelne Zahl ist nie eine Spanne (und «1e-7» soll nicht am «-» zerfallen)
  const t = ('' + w).split(/[-–—]/).map(x => parseFloat(x)).filter(x => !isNaN(x) && x > 0);
  return t.length > 1 ? Math.max(...t) / Math.min(...t) : 0;
};
// SPANNE_MAX (Umgebungsvariable) = Faktor, ab dem ein Importer die Ware überspringt. Standard 5. «0» schaltet den Filter AUS
// (nur ausdrücklich); leer oder unlesbar («abc», «-3») fällt auf den Standard zurück — ein Tippfehler darf den Schutz nicht still
// abschalten.
export const SPANNE_MAX_STANDARD = 5;
export const spannenMax = (roh = process.env.SPANNE_MAX) => {
  const s = ('' + (roh ?? '')).trim();
  if (s === '') return SPANNE_MAX_STANDARD;
  const v = Number(s);
  return Number.isFinite(v) && v >= 0 ? v : SPANNE_MAX_STANDARD;
};
export const SPANNE_MAX = spannenMax();
// EINE Entscheidung für alle Importer: gibt den Faktor zurück, wenn die Spanne zu weit ist (wahr), sonst 0 (falsch).
export const spanneZuWeit = (w, max = SPANNE_MAX) => {
  const f = spannenFaktor(w);
  return max > 0 && f >= max ? f : 0;
};

// 24.11.2026 — VERSANDGEWICHT STATT NETTOGEWICHT. CJ liefert drei Gewichte: productWeight (Ware ohne Verpackung),
// packingWeight und variantWeight (das, wonach CJ die Fracht berechnet). Bestellung #1046 (Mini-Projektor): productWeight
// 100 g, packingWeight = variantWeight = 629 g; gerechnet wurde mit 100 g → Fracht CHF 5.03 statt ~11.4, Preis 31.90 statt
// ~41.90, Gewinn CHF 4. Jeder Aufrufer nimmt jetzt das GRÖSSTE der vorhandenen Gewichte (Spannen: obere Grenze).
export const versandGewicht = (...werte) => {
  const g = werte.map(w => (w == null || w === '' ? 0 : obereGrenze(w))).filter(x => x > 0);
  return g.length ? Math.max(...g) : 0;
};

export const fracht = grams => {
  const kg = obereGrenze(grams) / 1000;
  return Math.max(5, 3.4 + 16.3 * kg);
};

// VOLLE Stückkosten: Ware + ganze Fracht. Die CHF 7, die der Kunde für den Versand zahlt,
// sind ERLÖS und stehen in der Bestellung — sie gehören nicht in die Stückkosten, sonst
// rechnet sich die Marge schön.
export const kosten = (usd, grams) => {
  const u = obereGrenze(usd);
  return (u * 0.9 + fracht(grams)).toFixed(2);
};

// Verkaufspreis. Der Preis muss die vollen Kosten tragen UND dem automatischen
// «2+ Artikel −10 %» standhalten: gefordert ist p·0,9 ≥ Kosten·1,05, also p ≥ Kosten·1,167.
// Der Boden von 16.90 ist die Untergrenze, unter der auch die leichteste Ware nicht mehr
// trägt — «relativer Boden ist kein Boden» (Lehre 12.08.2026).
// ⚠️ 04.10.2026 — DER IMPORTER LAG UNTER DEM BODEN DES VERLUSTSCHUTZES. Gemessen an 837
// Neuimporten eines Tages: 521 (62 %) hatten eine Variante unter dem Mindestpreis, den
// `preis_verlustschutz.py` seit dem Betreiber-Entscheid vom 02.10. («15 % Reserve») verlangt —
// im Median 5 % zu tief (z. B. EK 16.31 → Preis 19.90, Boden 20.90). Zwei Gründe:
//   1. Diese Formel rechnete den Versanderlös von CHF 7 ein (`fracht − 7`) und 10 % Rabatt;
//      der Verlustschutz rechnet mit GRATISVERSAND (ab CHF 50, Bündelrabatt) und 15 % Rabatt,
//      Zahlungsgebühr 2,9 % + 0.30 und 1,5 % Währung (tools/marge_wahrheit.py).
//   2. `Math.floor(p) + 0.90` rundete AB (20.95 → 20.90) — unter den eigenen Boden.
// Der Tagesläufer hätte es gehoben, nur sieht er Neuware erst mit dem nächsten Voll-Export
// (≤ 3 Tage alt) — bis dahin stand sie zu billig. Jetzt gilt derselbe Boden an der QUELLE,
// und gerundet wird AUF .90, nie darunter.
const GEB_P = 0.029, GEB_F = 0.30, FX = 0.015, RABATT_RESERVE = 0.15;   // = marge_wahrheit.py + preis_verlustschutz.py
export const bodenVerlustschutz = kostenVoll => (kostenVoll + GEB_F) / (1 - GEB_P - FX) / (1 - RABATT_RESERVE);
const aufNeunzig = p => {
  const b = Math.floor(p) + 0.90;
  return (b >= p - 1e-9 ? b : b + 1.0).toFixed(2);
};

export const chf = (usd, grams) => {
  const u = obereGrenze(usd);
  const gap = Math.max(0, fracht(grams) - 7);   // vom Preis zu deckende Fracht-LÜCKE
  const landed = u * 0.9 + gap;
  const p = Math.max(landed * 1.4, landed * 1.167 + 8.2, 16.90, bodenVerlustschutz(parseFloat(kosten(usd, grams))));
  return aufNeunzig(p);
};

// Gewicht für Shopify. Leeres Objekt, wenn CJ nichts liefert — ein `weight: 0` waere ein
// ungueltiger Input, und ein geratenes Gewicht waere schlimmer als gar keines.
// ⚠️ Das Gewicht war IMMER bekannt (die Frachtrechnung oben liest es) und wurde bis zum
// 22.08.2026 in allen Importern weggeworfen: von 45'741 aktiven Produkten trugen 45'700
// gar kein Gewicht. Ohne Gewicht ist keine gewichtsbasierte Versandregel moeglich — und
// die Frage, welche Ware im Mehrfachkorb Geld kostet, ist nicht beantwortbar.
export const gewicht = grams => {
  const g = obereGrenze(grams);
  return g > 0 ? { measurement: { weight: { value: g, unit: 'GRAMS' } } } : {};
};
