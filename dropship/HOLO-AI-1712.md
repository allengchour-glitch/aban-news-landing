# Holo AI (tryholo.ai): was es macht, wie man es nachbaut, was es kostet (17.12.2026)

Auftrag des Betreibers: «lerne wie holo ai profibsds zu machen, sonst kaufe ich es». Gelesen habe ich die Website, die Preisseite (live am 17.12.), alle 71 Hilfeseiten (`docs.tryholo.ai/llms.txt`, GitBook, Stand 15.12.2026), drei Reddit-Fäden (über Firecrawl/Fiber), den Promer-Testbericht (Sept. 2026) und 17 Beispiel-Anzeigen aus der Holo-Galerie. Gekauft, angelegt oder verbunden wurde nichts.
Die Vorarbeit vom 21.10. steht in `dropship/HOLO-AI-2026-10-21.md` (Name mehrdeutig; gemeint ist tryholo.ai).

**Kennzeichnung:** **GEMESSEN** = selbst abgerufen oder gezählt. **DOKU** = steht in Holos Hilfe-Center (Bedienanleitung, keine Werbung). **BEHAUPTUNG** = Werbung von Holo, ohne Beleg. **NUTZER** = unabhängige Erfahrungsberichte, nicht nachgeprüft. **SETZUNG** = meine Empfehlung.

---

## 0. Kurzfassung

- **Holo ist kein Zaubermodell.** Es ist eine Bedienoberfläche um ein Bildmodell von OpenAI («Powered by OpenAI», BEHAUPTUNG auf der Ad-Generator-Seite) und drei Zutaten: ein Markenprofil («Brand DNA»), eine Vorlagen-Galerie mit fremden Erfolgsanzeigen, nach Branche gefiltert («Clone», «Image Variations»), und ein Vorschlags-Schritt, der aus Referenzbild + Produkt + Markenprofil **mehrere Prompts** schreibt, aus denen man wählt (DOKU, jede Bildmethode hat genau diesen Ablauf).
- **Nachbauen geht.** Den Ablauf in §2 können wir mit vorhandenen Mitteln abbilden: Shopify-Produktdaten, Meta-Werbebibliothek über HYPD, Bildmodell, PIL für Text und Badges. Das Bildmodell ist der einzige Teil, der pro Bild Geld kostet. Was Holo zusätzlich hat, ist Bequemlichkeit (Klick-Oberfläche, Kalender, Meta-Start).
- **Kaufen lohnt sich für uns nicht** (SETZUNG): Die unabhängigen Stimmen sind deutlich schlechter als die Werbung. Genannt werden generische Ergebnisse, Schreibfehler in Nicht-Englisch, schwache Videos, Abo-Fallen, Probleme beim Kündigen und ein Fall von gekaperten Meta-Konten (§4). Dazu: Holo bedient Werbung nur auf Meta, und unser Meta-Konto steckt in der Identitätsprüfung (Aufgabe #96).

---

## 1. Was Holo genau macht

### 1.1 Eingabe (DOKU)
- **Website-URL beim Einstieg** → Holo liest die Seite und füllt die «Brand DNA»:
  - **Brand Identity:** Name, Website, Beschreibung, Sprache
  - **Visual Identity:** Farben, Logo, Schrift
  - **Voice & Audience:** Tonalität, Wunschkunde
  - Die Doku verlangt ausdrücklich, das Profil von Hand zu prüfen («Sometimes information may be … interpreted incorrectly») und empfiehlt, es mit ChatGPT zu schärfen.
- **Produktkatalog** («Products and services»): Name, Beschreibung, Bilder, optional per URL importiert; **ein Hauptprodukt mit Stern** steuert die Kampagnen. Holo nutzt die **Produktfotos direkt in den Anzeigen**, darum empfiehlt die Doku mehrere saubere Ansichten plus Lifestyle-Fotos.
- **Referenzbild** für jede Bildmethode: Produktfoto, eigener Upload, frühere Ergebnisse oder eine Holo-Vorlage.
- **Konkurrenten** (More → Competitors): Holo zieht deren **aktive Meta-Anzeigen** in eine Galerie. Ein Knopf «Clone» baut daraus eine eigene Fassung («recreate the idea or structure, not copy word for word»).

### 1.2 Ausgabe (DOKU)
| Bereich | Methoden laut Hilfe-Center (Stand 15.12.2026) |
|---|---|
| **Statische Bilder** | Create Image (Ideen-Stapel zum Durchwischen), URL to Image, Image Carousel, Image Variations, Clone, Translate Image (Text im Bild übersetzen, Layout bleibt) |
| **Video** | AI UGC (KI-Person spricht ein Skript, Avatar aus Bibliothek, Stimme fest), Create Video, Image to Video, URL to Video, Video Clone, Video Variations, Translate Video |
| **Formate** | Square (1:1), Feed (4:5), Story (9:16), Landscape (16:9), bei jeder Bildmethode wählbar |
| **Menge** | «Number of creatives» je Lauf; Starter 2 Bilder gleichzeitig, Scale 6 (Preisseite, GEMESSEN 17.12.) |
| **Texte** | Werbetexte, Social-Captions, E-Mails (Klaviyo/Mailchimp), SEO-Blog. Holo sagt 99+ Sprachen (BEHAUPTUNG) |
| **Bearbeiten** | in der Library per Chat («mehr Weissraum»); grössere Änderungen = neu generieren (Promer/Unite.AI) |
| **Meta Ads** | Seite + Werbekonto + Pixel verbinden (Admin-Recht nötig), Ziel/Budget/Zielgruppe im Chat, «Launch Campaign»; nur Meta, kein TikTok/Google; kein Boosten bestehender Posts, kein Startdatum (DOKU) |

---

## 2. Die Methode dahinter, Schritt für Schritt (zum Nachbauen)

Rekonstruiert aus den Hilfeseiten. Holo legt nicht offen, wie es intern arbeitet. Die Schritte unten beschreiben, was die Oberfläche sichtbar tut (DOKU), und wie wir es abbilden würden (SETZUNG).

### Schritt 1: Markenprofil als feste Datei
Holo: «Brand DNA» = drei Blöcke (Identität, Optik, Stimme+Publikum).
Nachbau: eine Datei `data/marke_luxestyle.json` mit
- Farben (Hex), Logo-Datei, Schrift (Theme-Fonts),
- Tonalität: du-Form, kurz, keine Floskeln (Hausregeln Groq-Texte),
- Wunschkundin: Schweiz/LI, Geschenkkäuferin, preisbewusst,
- **Pflicht-Fakten**, die in jede Anzeige dürfen: Gratisversand ab CHF 50 (nach Rabatt), CHF 4.90 darunter, 30 Tage Rückgabe, TWINT/Klarna,
- **Verbotsliste**: keine Heilversprechen, kein «Swiss Made»/«Schweizer Marke», keine erfundenen Bewertungen/Testimonials, keine Fremdmarken, keine Lieferzeit unter dem Tarif.
Holos Schwäche laut Nutzern ist genau dieser Schritt («a landing page rarely has enough depth», NUTZER). Unser Vorteil: Die Fakten und Verbote haben wir schon, über Monate gemessen.

### Schritt 2: Produktpaket
Holo: Name, Beschreibung, 3–8 Fotos (Freisteller + Lifestyle), ein Hauptprodukt.
Nachbau: aus Shopify (Titel, Preis, Varianten, Medien, Metafelder) + Faktenblock; Bilder nach `bild_formate.py` sortieren: Freisteller zuerst, Lifestyle getrennt.

### Schritt 3: Vorlagen-Bibliothek («Winning Ads»)
Holo: eine Galerie bewährter Anzeigen nach Branche, dazu die aktiven Meta-Anzeigen der Konkurrenz. «AI trained on millions of high-performance ads», «19,000+ ads analyzed» = BEHAUPTUNG ohne Methode.
Nachbau:
- Meta-Werbebibliothek CH über HYPD (`meta_ad_library_search`, `meta_ad_library_advertiser_ads`) oder Upspring/Adyntel über Firecrawl.
- **Signal für «Winner»:** Die Anzeige läuft lange (> 30 Tage aktiv). Meta zeigt keine Verkaufszahlen. Laufzeit ist das einzige öffentliche Erfolgszeichen und auch das, was Holos Konkurrenten-Seite hervorhebt («Ads that have been running for longer periods», DOKU).
- Jede Vorlage wird **in ein Layout-Muster übersetzt** (§5), nicht kopiert.

### Schritt 4: Prompt-Vorschläge statt Einzelprompt
Holo hat bei JEDER Methode denselben Kern: Referenz + Produkt + Markenprofil → «Get Prompts» → mehrere Vorschläge → wählen, ändern oder neu würfeln → erst dann generieren (DOKU).
Nachbau: ein Text-KI-Schritt schreibt pro Produkt **6 Konzept-Karten**. Jede Karte enthält:
1. Winkel (Nutzen, Problem, Geschenk, Preis, Social Proof, Vergleich),
2. Hook-Zeile (≤ 6 Wörter),
3. Unterzeile (≤ 12 Wörter),
4. Layout-Muster aus §5,
5. Szene für das Bildmodell nach Holos eigenem Prompting-Guide (unten),
6. Badge-Text und CTA.
Die Karten laufen danach gegen die Verbotsliste. Erst die geprüften Karten gehen ans Bildmodell.

**Holos Prompting-Guide (DOKU, «getting-started/prompting-guide»), wörtlich übernehmbar:**
1. Szene statt Asset beschreiben: «Create a visual showing [Szene]. The viewer should immediately feel [Gefühl].»
2. Perspektive festlegen: over-the-shoulder, flat lay, desk-level eye view, minimal studio shot.
3. Ästhetik mit 3–5 Adjektiven (clean, modern, professional / soft, minimal, elevated).
4. Licht + Stimmung immer angeben (soft natural window light, diffused daylight, warm neutral tones, subtle shadows).
5. Negativ-Liste («avoid clutter, loud colors, stock-photo poses, cartoon styles, busy backgrounds»).
6. Abstraktes mit Gegenständen erden («desk with laptop, notebook, coffee mug, negative space»).
7. «Feels like …» statt Markennamen.
8. Varianten verlangen, nicht Perfektion.
9. Eine Sache pro Korrektur ändern.

### Schritt 5: Bild erzeugen, Produkt echt lassen
- Holo setzt das **echte Produktfoto** in eine generierte Szene (DOKU: «product images are used directly in ads»).
- Nutzerklagen zeigen das Risiko: Das Modell erfindet trotzdem («completely unrelated AI-created visuals», NUTZER).
- Nachbau-Regel (SETZUNG):
  - Das Bildmodell malt **nur den Hintergrund und die Szene**.
  - Das Produkt wird als **freigestelltes Originalfoto darübergelegt** (PIL), nie vom Modell neu gezeichnet. Die Kundin soll bekommen, was sie sieht (Lehre Produkttreue).
  - **Text, Preis und Badges setzt immer PIL**, nie das Bildmodell. Grund: Holo-Nutzer klagen über verdrehte Wörter in Nicht-Englisch. Deutsch und Französisch per Bildmodell wären das gleiche Risiko.

### Schritt 6: Varianten-Matrix für A/B
Holo: «Image Variations», «Number of creatives», «Pump out unlimited variations for faster A/B testing» (BEHAUPTUNG).
Nachbau (SETZUNG), pro Produkt:
- **3 Winkel × 2 Layouts × 1 Hook-Variante = 6 Bilder** pro Format.
- Formate: 4:5 (Feed) und 9:16 (Story/Reel-Cover); 1:1 nur, wenn ein Kanal es verlangt.
- Auf Meta je Anzeigengruppe 3–6 Bilder, Budget gleich, nach 3–5 Tagen den schwächsten Winkel streichen und **eine** Sache am Sieger ändern (Holos Regel 9).
- Messung über UTM `utm_content=<winkel>-<layout>` und `tools/besucher_quellen.py`.

### Schritt 7: Tor vor dem Einsatz
Holo hat keins (Nutzer: Schreibfehler, Fantasie-Bilder). Bei uns gilt:
- `bild_heilversprechen.py`, `reel/fremdmarke.py`, `bildtext_pruefen.py`,
- Preis gegen Shopify,
- Kontaktbogen + Vision-Blick.

### Hook-Formeln (aus den 17 Galerie-Anzeigen abgezählt, GEMESSEN)
| Formel | Beispiel aus der Galerie | Häufigkeit (von 17) |
|---|---|---|
| Imperativ-Doppel «Verb X. Verb Y.» | «Build faster. Sell more.» (2×), «Plant a kiss. Get hydrated.», «Awaken your senses. Be present…» | 4 |
| Identität / Rolle | «Your new skincare BFF», «Build your second brain. Not a third inbox.», «Expert care for your unique skin» | 3 |
| Problem als Frage | «Zit emergency?» | 1 |
| Produkt-Name + Nutzen-Zeile | «Serif Square Coffee Table – Modular. Durable. Easy.», «The Rhode Mirror – A sleek, essential compact…», «The Welcome Kit – Clean routine. Zero waste.» | 3 |
| Zitat / Testimonial | Huel «The ultimate lunch upgrade…» mit Sternen; Jitter-Zitat mit Foto und Namen | 2 |
| Stimmung / Slogan | «Craft your calm», «Your life, effortlessly organized.», «Finally, one app for everything.» | 3 |
| Angebot | «Your website, ready for launch» + CTA | 1 |

Für LuxeStyle übertragen (SETZUNG, deutsch):
- Imperativ-Doppel: «Auspacken. Staunen.»
- Problem-Frage: «Kein Geschenk für Papi?»
- Produkt + 3 Wörter: «Herren-Automatikuhr – Gold. Mechanisch. CHF 43.90.»
- **Zitat/Testimonial NUR mit echter, freigegebener Bewertung.** Holos Jitter-Beispiel zeigt eine Person mit Namen und Funktion. Das wäre bei uns eine erfundene Bewertung und ist verboten (Hausregel, 901 ausgeblendet am 20.10.).

---

## 3. Preise, Abo, Credits (GEMESSEN Preisseite 17.12.2026, dazu DOKU «Credits»)

| Plan | Monatlich (Listenpreis) | 6 Monate, je Monat (Liste) | Aktion «Christmas Sale 60 %» 17.12. (6 Monate) | Credits/Monat | «Creations» |
|---|---|---|---|---|---|
| Starter | $48 (Promer Sept., Vorarbeit 21.10.) | $20.33 | **$8.13** (= $48.78 im Voraus) | 100 | 125 |
| Scale | $98 | $48.33 | **$19.33** (= $115.98 im Voraus) | 500 | 325 |
| Ultra | – (nur in der Doku) | – | – | 1'250 | – |

- **Credits (DOKU):**
  - Bild, E-Mail oder Blog erstellen oder bearbeiten = **2 Credits**.
  - Video ≈ **1,7 Credits/Sekunde** (10 s ≈ 17). Promer nannte im September 25 für 15 s.
  - **+5 Gratis-Credits an jedem Tag mit Login**, 24 h gültig.
  - «125 Creations» bei Starter setzt also **30 Logins im Monat** voraus. Ohne tägliches Einloggen bleiben 100 Credits = **50 Bilder** oder ~6 Zehn-Sekunden-Videos.
- **Übertrag:** Die Doku sagt, Monatsabos übertragen ungenutzte Credits, 6-Monats-/Jahresabos verfallen am Periodenende. Die Preisseite listet «Credit rollover» nur bei Scale. **Widerspruch, ungeklärt.**
- **Kein Gratis-Test** (Preisseite: «on purpose»).
- **Erstattung:** nur 7 Tage und nur, solange **kein einziger** Credit der Zahlung verbraucht ist, minus 5 % (Promer, Refund-Policy Sept.). Der erste Testlauf beendet also die Erstattung.
- **Dunkle Muster (GEMESSEN 17.12.):**
  - Countdown «Offer ends in 21:13:13» mit Ortsname aus der IP («🇬🇧 Maidstone Sale»).
  - Aktionen laufen fast immer (Sept. Black Friday 60 %, Dez. Christmas 60 %). Der Listenpreis ist nie der echte Preis, sondern der Anker.
- **Widerspruch Datenschutz:** Preisseite «Your data is never used to train AI models». In den Vertragstexten vom 21.10. stand Training mit Inputs/Outputs standardmässig (AGB §8.4, Datenschutz §6.1). Neu gelesen habe ich die AGB heute nicht.

---

## 4. Stärken und Schwächen laut unabhängigen Nutzern

**Wichtig:** Lob im Netz ist oft bezahlt (Affiliate 25 % für 12 Monate). Die Rangliste «I tried 32 AI ad generators» (Artturi Jalli) trägt einen Rabattcode und ist keine Messung. Der Promer-Test stammt von einem Konkurrenten. Holo bittet Kunden aktiv um Trustpilot-Bewertungen (Trustpilot-Kennzeichnung «invites customers»).

| | Quelle | Aussage |
|---|---|---|
| Zahl | Trustpilot (Promer Sept. 2026) | 4.4/5 bei 1'095 Bewertungen: 70 % 5★, 9 % 1★. Eigene Seite: 4.6 bzw. 4.9 «from 4,268 customers», ohne Plattform |
| + | Trustpilot-Zusammenfassung, Reddit r/SocialMediaMarketing (Jan. 2026) | einfacher Einstieg, Markenpassung nach dem DNA-Schritt, Planung über mehrere Kanäle spart Zeit, schneller Support |
| + | Reddit (Dez. 2025) | «gute Ausgangspunkte», die man in Canva nachpoliert |
| + | Reddit (Jan. 2026) | «Image memes are great», Organisation gut, «but a ChatGPT project will give similar results» |
| − | r/GrowthHacking, 60-Tage-Test (03.12.2026) | «content quality is low», Lock-in über Credits und Langzeitrabatte, «extremely hard to cancel» |
| − | r/FacebookAds (Nov. 2025–Nov. 2026, 67 Kommentare) | Nicht-Englisch: «fked up every single word in the ad». «Almost the same things every single time … Nano Banana 100× better». Bilder werden beim Neu-Generieren pixelig. Video unbrauchbar. Ein Video erfand trotz Anweisung fremde Bilder und verbrauchte alle Credits. Unlimited-Jahresplan nachträglich gestrichen. Abbuchung nach Kündigung. **Ein Nutzer meldet: Nach dem Verbinden wurden FB/IG gekapert und von Meta gesperrt** (Einzelfall, nicht belegt) |
| − | r/SocialMediaMarketing (Feb. 2026) | Kontingent nach dem Kauf gesenkt (80/Tag → ~250/Monat). Rabatt statt Test = man zahlt den Test |
| − | Trustpilot (Promer) | Credits gehen zu schnell aus (vor allem mit Video). Nach Abo-Ende war früherer Inhalt nicht mehr erreichbar |

**Fazit Nutzer:** Holo taugt für **schnelle englische Entwürfe**. Für deutsch-/französischsprachige Anzeigen mit echtem Produkt ist es schwach. Die stärkste Kritik betrifft das Geschäftsgebaren, nicht die Technik.

---

## 5. Beispiel-Layouts aus Holos eigener Galerie (GEMESSEN, 17 Bilder, 322×475 ≈ 4:5 bzw. 2:3)

Quelle: `tryholo.ai/use-cases/ad-generator`, Hero-Karussell. **BEHAUPTUNG:** «Generated with Holo». Gezeigt werden echte Marken (Huel, Curology, Rhode, Burrow, Bite, Brez …). Ob diese Marken Holo nutzen oder ob es Vorführstücke sind, ist offen.

| Muster | Aufbau | Textmenge | Badges/Extras | Hintergrund | Beispiele |
|---|---|---|---|---|---|
| **L1 Logo-Kopf + Nutzenliste** | Logo oben Mitte, Hook darunter, Produkt diagonal links, Häkchen-Liste rechts in halbtransparentem Kasten, CTA-Pille + Domain unten | Hook 4 Wörter + 6 Häkchen à 2–3 Wörter | ✓-Icons, «Shop now» | Produkttextur (Creme-Schmierer) auf Pastell | Blume |
| **L2 Bewertungskarte + Pfeile** | weisse Karte oben (Zitat + 4★ + Logo), Produkt in Aktion mittig, handschriftliche Pfeil-Annotationen | Zitat 8 Wörter, 3 Pfeilnotizen à 2–4 Wörter | runder Preis-Sticker «Starter Box $29.99» schwarz | hellgrau, freigestellt | Huel |
| **L3 Vollbild-Porträt + Grossschrift** | Person/Lifestyle füllt alles, kondensierte Versalien mittig-links, eine Unterzeile | 7 Wörter + 1 Satz | keine | Foto | o-p-e-n |
| **L4 Split oben Text / unten Foto** | obere Hälfte einfarbig mit Logo-Chip, Serifen-Headline, Unterzeile, CTA-Button; untere Hälfte Lifestyle-Foto | 9 Wörter + CTA | lila Button | Dunkelblau / Foto | Reflect |
| **L5 Headline + Person mit Gerät** | fette Zweizeiler-Headline oben links, Person mit Laptop rechts unten, Logo unten links | 4 Wörter | Logo | Foto, dunkel | Replo |
| **L6 Produkt-Freisteller zentriert, Minimal** | Produkt mittig gross, kurze Zeile + Logo unten oder oben, viel Weissraum | 3–5 Wörter | keine oder 1 Logo | heller Verlauf, Requisiten (Kirschen, Blüten) | Superlist, Brez, Bite, Hey Bud, Rhode |
| **L7 Experten-Porträt + Spalte mit 3 Beweiskarten** | Person (Arztkittel) links, rechte Spalte mit 3 weissen Karten (Titel + 1 Satz), CTA unten rechts | ~45 Wörter | Karten als «Beweise» | Lavendel | Curology |
| **L8 Problem-Frage + Produktfächer** | Logo, Frage in Versalien, 3 Packungen gefächert, Nutzenzeile, kleiner CTA + Domain | ~10 Wörter | «Limited Edition» | dunkles Violett mit Lichtreflex | Curology Patches |
| **L9 Testimonial-Karte** | grosse Anführungszeichen, Zitat in Karte, Foto + Name + Funktion unten | ~20 Wörter | Anführungszeichen-Grafik | dunkelgrau | Jitter |
| **L10 Feature-Leiste** | Logo, Headline, Unterzeile, Produktcollage, 3 Spalten «Feature + 1 Satz», CTA-Pille | ~45 Wörter | 3 Feature-Spalten | schwarz | Replo |
| **L11 Möbel-Raumfoto mit Textstreifen** | oben Weissfläche mit Marke + Produktname (Serif) + 3 Tugenden, unten Raumfoto | ~8 Wörter | keine | Raumfoto | Burrow |
| **L12 Illustration + Rahmen-CTA** | Illustration statt Foto, Headline oben links, CTA-Rahmen unten, Logo | ~10 Wörter | Sterne/Plus-Deko | Orange-Verlauf | Popsy |

**Muster über alle 17 (GEMESSEN):**
- **Textmenge:** 11 von 17 kommen mit **≤ 10 Wörtern** aus. Nur die Beweis-/Feature-Layouts (L7, L10) tragen ~45.
- **Logo:** auf 16 von 17 sichtbar.
- **CTA-Button:** auf 8 von 17. Bei Minimal-Layouts fehlt er.
- **Preis im Bild:** nur 1 von 17 (Huel-Sticker).
- **Badges:** selten, höchstens einer pro Anzeige (Preis-Sticker, «Limited Edition», Sterne).
- **Hintergründe:** entweder **Pastell-/Verlaufsfläche mit Freisteller + 1–2 Requisiten** oder **echtes Lifestyle-Foto**. Keine Collage mit vielen Elementen.

**Für LuxeStyle passend (SETZUNG):**
- **L1** (Nutzenliste): Wickel, Gadgets.
- **L2** (Sterne + Preis-Sticker): nur mit echter Bewertung, sonst ohne Karte.
- **L6** (Freisteller minimal): Uhren, Schmuck, Kristallset.
- **L8** (Problem-Frage): Geschenk-Anlässe.
- **L11** (Textstreifen + Raumfoto): Wohnen.
- **Nicht:** L7 (Arzt = Heilversprechen-Nähe) und L9 (erfundenes Testimonial).

---

## 6. Empfehlung (SETZUNG)

1. **Nicht kaufen.** Für unseren Fall (DE/FR, echtes Produkt, Hausregeln, nur Meta-Teil nutzbar und dort blockiert) bringt Holo wenig, was wir nicht selbst können. Das Risiko liegt beim Geschäftsgebaren: Abo-Falle, Erstattung nur ohne Nutzung, gemeldete Kontoprobleme.
2. **Nachbauen in einer Ausbaustufe:** Skript `automation/ads_statisch.py`.
   - Konzept-Karten aus Shopify + `marke_luxestyle.json`,
   - Layout-Vorlagen L1/L2/L6/L8/L11 in PIL,
   - Hintergrund per Bildmodell (Gemini-Bild-Gen gemäss Budgetregel 11, oder die verbundenen Higgsfield/Canva/Picsart-Konnektoren), Produkt als Originalfreisteller darüber,
   - Ausgabe 4:5 + 9:16,
   - Tor aus §2 Schritt 7.
   - Einsatz nur als **bezahlte Anzeige oder Karussell-Kachel**: Einzelbild-Posts und Bild-Storys bleiben laut Hausregel vom 01.12. aus.
3. **Wenn der Betreiber trotzdem testen will:**
   - höchstens 1 Monat Starter zum Aktionspreis,
   - **Meta nicht verbinden** (Kontosperr-Berichte),
   - kein AI UGC,
   - Ergebnisse durch unser Tor aus §2,
   - Kündigung sofort nach dem Kauf vormerken.

**Quellen:**
- tryholo.ai/pricing (live 17.12.2026)
- tryholo.ai/use-cases/ad-generator
- docs.tryholo.ai (71 Seiten, Stand 15.12.2026; v. a. create-content/image/*, more/brand-dna, more/competitors, getting-started/prompting-guide, account-and-billing/credits, ads/getting-started-with-ads, create-content/video/ai-ugc)
- promer.ai/blog/holo-ai-review (Sept. 2026, Konkurrent)
- reddit.com/r/FacebookAds/comments/1oxuf4j
- reddit.com/r/SocialMediaMarketing/comments/1ojsqrx
- reddit.com/r/GrowthHacking/comments/1ybsaqt
- Vorarbeit `dropship/HOLO-AI-2026-10-21.md`

---

## 7. Unabhängige Prüfung des Nachbaus (17.12.2026)

Geprüft: `automation/ads/anzeigen_studio.py`, beide Ordner unter `dropship/ads-studio/` (je 25 Bilder + Kurzvideo, Kontaktbögen und Einzelbilder angesehen), Selbsttest 31/31.

**Wo der Nachbau Holo erreicht oder schlägt:**
- **Layout und Typografie:** sauberes Raster, eine Headline-Schrift, Preis-Pille + CTA, Logo-Kopf. Das entspricht L1/L2/L6/L10 der Galerie. Text, Umlaute und CHF-Preise sind fehlerfrei, weil PIL sie setzt (Holos grösste Nutzerklage).
- **Fakten:** Jede Zeile stammt aus dem Faktenblatt (Uhr: Datum 3 Uhr, Mineralglas, 30 m nur Spritzwasser; Wickel: 24 × 48 cm, «Rizinusöl nicht enthalten»). Keine Heilversprechen am Wickel, keine Fremdmarke (Zifferblatt-Name wegretuschiert, Tor «sauber»), keine Bewertungskarte ohne echte Bewertungen, kein Vorher/Nachher. «Gratisversand CH ab CHF 50» nennt nur CH, also kein falsches LI-Versprechen; Lieferzeit 10–20 Werktage stimmt mit dem Tarif.
- **Menge und Tempo:** 25 Bilder in 3 Formaten + 1 Kurzvideo je Produkt in einem Lauf, ohne Credits. Holo Starter schafft 50 Bilder im Monat.

**Wo Holo vorn bleibt:**
- **Szenen:** Holo stellt das Produkt in KI-Szenen (Tisch, Licht, Requisiten). Bei uns ist der Hintergrund ein einfarbiger Verlauf, die Bilder wirken dadurch katalogartig. Das ist die einzige echte Lücke. Holo malt die Szene mit einem OpenAI-Bildmodell; dasselbe können wir mit Gemini-Bild oder Higgsfield, ohne Abo.
- **Varianten-Breite:** B und C unterscheiden sich nur im Text, Bildausschnitt und Anordnung bleiben gleich. Holo würfelt auch die Bildidee neu.
- **Avatare/UGC:** fehlen bei uns, sind aber nach Hausregel ohnehin tabu.

**Behobene Fehler:**
- **Callout-Linien zeigten auf die falsche Stelle** (Uhr: «Datum bei 3 Uhr» → Lünette, «Automatikwerk» → Armband, «Gliederarmband» → Gehäuse). Ursache: feste Randpunkte auf 22/52/80 % Höhe. Neu: `callout_punkte` in `einstellungen.json` (Anteil der Freisteller-Box). Die Uhr ist neu gerendert (`--nur-render --ohne-video`), Video-Eintrag und Kontaktbogen sind wiederhergestellt.

**Offen (nicht behoben):**
- Wickel-Callouts «Stoffeinlage»/«Wiederverwendbar» sind Eigenschaften ohne festen Ort. Besser wären Verschluss-Details («Klett», «Gummiband»).
- Kurzvideo Wickel: Die schwarze Ausführung steht auf schwarzem Grund und ist im Schlussbild kaum sichtbar.
- «Datum bei 3 Uhr» bricht unschön um («3 / Uhr»).

## Urteil

Holo **nicht kaufen**. Unser Nachbau ist bei Layout, Text, Fakten-Treue und Menge schon gleichwertig oder besser, und das auf Deutsch ohne Tippfehler. Die einzige echte Lücke sind KI-Hintergrundszenen. Die schliessen wir mit dem Bildmodell, das wir schon haben (Gemini-Bild/Higgsfield, wenige Rappen je Bild), statt mit Starter für $8.13/Monat im 6-Monats-Vorkauf ohne Erstattung nach dem ersten Credit. Mehr brächte Holo nur beim Meta-Start per Klick, und gerade der ist durch die Identitätsprüfung blockiert; Konto-Verbinden ist zudem wegen der Sperrberichte riskant.
