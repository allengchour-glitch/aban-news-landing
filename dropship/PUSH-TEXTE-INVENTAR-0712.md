# Inventar der Push-Texte (07.12.2026)

Anlass: «1055 push» (Betreiber 07.12.). Der Handy-Push ging seit dem 24.10. ins Leere; beim Neuaufbau des Kanals (geheimes ntfy-Thema)
wurde gefragt, **was dort überhaupt hineingeschrieben wird**. ntfy.sh ist ein öffentlicher Dienst, das Thema ist das einzige Geheimnis.
Erlaubt sind nach Auftrag nur: Bestellnummer, Betrag, Lieferland, Produktname und der Fehlergrund. Dieses Repo ist öffentlich:
unten stehen nur **Vorlagen** mit Platzhaltern in spitzen Klammern, keine echten Werte, kein Thema.

Stand: 07.12.2026 09:50 UTC, gelesen aus dem Arbeitsbaum (`automation/*.py`, nichts ausgeführt, nichts gesendet).

## Ergebnis (5 Zeilen)

1. **18 Aufrufausdrücke in 5 Dateien** (Zählung per `ast` und per `grep` gleich: 11 + 2 + 2 + 1 + 2). Davon sind **2 Weiterleitungen** ohne eigenen Text
   (`melde()` reicht an `_push()` durch) und **16 Aufrufstellen mit Text**.
2. Spalte «Kundenname/Adresse/E-Mail/Telefon»: **ja 0 · nein 13 · unklar 3**. Die drei «unklar» sind Fremd- bzw. Sammeltext, kein belegter Verstoss (s. unten).
3. **Keine Änderung an den fünf Aufrufern** — ein Verstoss ist nirgends belegt; «unklar» wird nicht geraten, sondern als offen gemeldet (Vorschläge unten, nicht angewendet).
4. Ausserhalb der engen Erlaubnisliste, aber keine Personendaten: Marge, CJ-Versandart/Laufzeit, CJ-Auftragsnummern (SD/LX), Sendungsnummer, SKU-Listen (Abschnitt «Felder»).
5. Wiederholbar: `python3 automation/push_kanal_wache.py --inventar` (statisch, Exit 3 bei bekanntem Personen-Platzhalter). Schweigen dort ist **kein Beweis** — der Scanner kennt nur Bezeichner wie `sa`, `cust`, `phone`, `shippingAddress`.

## Gegenprüfung der Zahl

| Datei | Fundstellen (`ast`) | Fundstellen (`grep`) |
|---|---:|---:|
| `cj_order_engine.py` | 11 (1 Weiterleitung Z.53 + 10 Texte) | 11 |
| `cj_fulfill_engine.py` | 2 (1 Weiterleitung Z.45 + 1 Text) | 2 |
| `cj_zahlung_offen.py` | 2 | 2 |
| `paket_waechter.py` | 1 | 1 |
| `handy_bot.py` | 2 | 2 |
| **zusammen** | **18** | **18** |

`grep`: `grep -n -E "(^|[^A-Za-z0-9_])(melde|_push|senden)\(" <Datei> | grep -v -E "^[0-9]+:\s*def "`. Andere Sender im Repo gibt es nicht
(`grep -rIl -E "ntfy|betreiber_push"` über `*.py/*.sh/*.mjs/*.js/*.yml`: nur diese fünf, `betreiber_push.py` selbst und `fixer_keepalive.sh`, der `handy_bot.py` startet; seit 07.12. nennen auch `engine_keepalive.sh` und `push_kanal_wache.py` «ntfy» — beide SENDEN nichts, die Wache fragt nur `GET https://ntfy.sh/`).

## Wie ein Text entsteht

`betreiber_push.senden(schluessel, titel, text, klick, prio, tags)` schickt `text` als Nachrichtentext, `titel` als Kopfzeile `Title`, `klick` als `Click`/`Actions`.
Der Schlüssel steht **nur im Ledger** `dropship/_betreiber_push.txt` (öffentliches Repo), nie in der Nachricht. Ohne Thema: kein Versand, Rückgabe `False`
(das ist die Lücke, die `PUSH-KANAL` jetzt meldet, siehe `dropship/PUSH-KANAL-WACHE-0712.md`).

## cj_order_engine.py — `melde(schluessel, titel, text, mit_link=True, **kw)` → `_push(…)` (Z.49–55)

`<Bestellnr>` = `o['name']` (Shopify-Bestellname, z. B. «#1055»; **nicht** der Kundenname — der stünde in `sa.get('name')`/`shippingAddress`, kommt in keinem Push-Text vor).
Link = CJ-Zahlliste (`https://cjdropshipping.com/mine/dropshipping/orderList?orderType=5`), wenn nicht anders vermerkt.

| Z. | Schlüssel | Titel | Text | interpoliert Kundenname/Adresse/E-Mail/Telefon |
|---:|---|---|---|---|
| 647 | `<Bestellnr>-tel` | `⚠️ Bestellung <Bestellnr>: Telefonnummer fehlt` | `CJ nimmt die Bestellung ohne Telefonnummer nicht an — bitte in Shopify ergänzen.` | **nein** — «Telefonnummer» ist nur das Wort; weder die Nummer der Kundschaft noch die Händler-Rückfallnummer steht im Text |
| 665 | `<Bestellnr>-ohneweg` | `⚠️ Bestellung <Bestellnr>: kein Bestellweg` | `Bezahlte Ware (<SKU-Liste, höchstens 120 Zeichen>) wird von keinem Automaten bestellt (nicht CJ, nicht Fortura, nicht Printful, nicht Prodigi) — bitte von Hand beim Lieferanten bestellen oder erstatten.` (kein Link) | **nein** — SKU = Warenkennung |
| 679 | `<Bestellnr>-gemischt` | `⚠️ Bestellung <Bestellnr>: gemischt` | `Enthält auch Nicht-CJ-Ware (<SKU-Liste, höchstens 120 Zeichen>) — bitte manuell aufteilen.` | **nein** |
| 696 | `<Bestellnr>-variante` | `⚠️ Bestellung <Bestellnr>: Variante nicht gefunden` | `<SKU>: <Fehlergrund aus vid_fuer(), höchstens 180 Zeichen>` | **nein** — Gründe aus `vid_fuer()` (Z.313–431) sind feste Sätze, SKU/vSKU, die gewählte Variante («Farbe / Grösse»), CJ-Variantenschlüssel und Ausnahme-Klasse; nie Name/Adresse |
| 702 | `<Bestellnr>-land` | `⚠️ Bestellung <Bestellnr>: Lieferland <CH/LI/…>` | `Nur CH und LI sind freigegeben — manuell prüfen.` | **nein** — nur der Ländercode (Lieferland ist erlaubt) |
| 712 | `<Bestellnr>-versand` | `⚠️ Bestellung <Bestellnr>: kein CJ-Versand nach <Landesname>` | `CJ bietet für diese Ware keine Versandoption nach <Landesname> — Kunde informieren oder erstatten.` | **nein** — Landesname aus der festen Tabelle `LAENDER` |
| 751 | `<Bestellnr>-anlage-unklar` | `⚠️ Bestellung <Bestellnr>: Anlage bei CJ unklar` | `createOrderV2 für LX<Nr> ohne lesbare Antwort — nicht bezahlen, bis cj_zahlung_offen geprüft hat (zeigt genau EINEN Auftrag LX<Nr> unter «Zu bezahlen»). Kein zweiter Versuch, damit kein Doppel entsteht.` (kein Link, Tag `warning`) | **nein** |
| 758 | `<Bestellnr>-abgelehnt` | `❌ Bestellung <Bestellnr>: CJ lehnt ab` | `<message aus der CJ-Antwort, höchstens 180 Zeichen>` | **unklar** — Fremdtext, siehe «Offen 1» |
| 769 | `LX<Nr>-doppelt-angelegt` | `⛔ DOPPELT bei CJ: LX<Nr> — NICHTS bezahlen` | `Für <Bestellnr> liegen <n> Aufträge bei CJ (<CJ-Auftragsnummern>). Nichts bezahlen, bis cj_zahlung_offen genau EINEN zum Bezahlen vorlegt; die anderen erst prüfen (Betrag/Artikel), dann in der CJ-Konsole löschen.` (kein Link, Tag `warning`) | **nein** |
| 775 | `LX<Nr>-angelegt` | `💳 Bestellung <Bestellnr> bezahlen: nur <SD-Nr> · $<Betrag USD>` | `CJ-Auftrag LX<Nr> (<SD-Nr>) liegt bezahlbereit im Warenkorb — nur <SD-Nr> bezahlen. Kunde zahlte CHF <Verkaufspreis>, Marge ≈ CHF <Marge>, Versand <CJ-Versandart> (<Tage> Tage). Tippen → CJ → Bestellungen → LX<Nr> → <SD-Nr> → Pay.` und, wenn die CJ-Liste nach der Anlage nicht lesbar war: ` (CJ-Liste nach der Anlage nicht lesbar — Doppel-Prüfung macht cj_zahlung_offen.)` | **nein** — Beträge, Marge, Versandart, CJ-Auftragsnummer: keine Personendaten, aber ausserhalb der engen Liste |

## cj_fulfill_engine.py — `melde(schluessel, titel, text)` → `_push(…, klick=None, tags="warning")` (Z.41–47)

| Z. | Schlüssel | Titel | Text | interpoliert Kundenname/Adresse/E-Mail/Telefon |
|---:|---|---|---|---|
| 345 | `<Bestellnr>-cj-<CJ-Status>` | `⚠️ Bestellung <Bestellnr>: CJ-Auftrag <CJ-Status>` | `LX<Nr> steht bei CJ auf <CJ-Status>, die bezahlte Bestellung <Bestellnr> ist in Shopify noch offen. ` + bei TRASH/CANCELLED: `Der Auftrag wird nie versandt — bitte bei CJ neu anlegen oder die Kundin erstatten.` — bei CLOSED: `CJ hat ihn abgeschlossen, die Versandmeldung an die Kundin fehlt — Tracking bei CJ nachsehen und in Shopify von Hand erfüllen (nichts wurde automatisch erfüllt).` | **nein** — `<Bestellnr>` ist der Schlüssel aus Ledger/CJ-Liste, `<CJ-Status>` ein Statuswort |

## cj_zahlung_offen.py — `senden(…)` direkt (Z.244–257)

Alle Felder stammen aus der CJ-Auftragsliste und sind **unsere eigenen** Kennungen (`orderNum`, `orderAmount`, `createDate`, `orderId`); die Adress-/Kundenfelder der Liste werden nicht gelesen.

| Z. | Schlüssel | Titel | Text | interpoliert Kundenname/Adresse/E-Mail/Telefon |
|---:|---|---|---|---|
| 247 | `<LX-Nr>-erinnerung-<JJJJ-MM-TT>` | `💳 Noch unbezahlt: <LX-Nr> · $<Betrag USD>` | `Liegt seit <Anlagedatum> im CJ-Warenkorb. Tippen → CJ → Bestellungen → <LX-Nr> → Pay.` und bei Doppel-Aufträgen ` ⚠️ <LX-Nr>: <n> Aufträge bei CJ — NUR diesen (<Stamm>, orderId <Id>) bezahlen, die anderen nie.` (Link CJ-Zahlliste, Prio `default`) | **nein** |
| 253 | `<LX-Nr>-doppelt-<CJ-orderId>` | `⛔ DOPPELT bei CJ: <LX-Nr> — NICHT bezahlen` | `Auftrag <CJ-orderId> ($<Betrag USD>, <Anlagedatum>): <Grund>. In der CJ-Konsole löschen.` mit `<Grund>` = `<LX-Nr> ist schon bezahlt (<Stamm>)` oder `zweiter Auftrag für <LX-Nr> (<Stamm>) — bezahlt wird nur <Stamm>` (kein Link, Tag `warning`) | **nein** |

## paket_waechter.py — `senden(…)` in `melden()` (Z.312–318)

| Z. | Schlüssel | Titel | Text | interpoliert Kundenname/Adresse/E-Mail/Telefon |
|---:|---|---|---|---|
| 315 | `paket-<Sendungsnr>-<Befund>` | `Paket <Bestellnr>: <Befund>` | `<Bestellnr> (<Sendungsnr>): <befund in Kleinschrift>. Entwürfe: dropship/paket-waechter/<Bestellnr ohne #>/ — Dispute nur du im CJ-Portal.` | **nein** — `<Befund>` ist `FRIST` oder `STILLSTAND`. Die Sendungsnummer ist keine der vier gefragten Angaben, liegt aber ausserhalb der engen Liste (siehe «Felder») |

## handy_bot.py — `bp.senden(…)` (Z.155 und Z.174)

Hier ist der **Text eine Variable** (`text`), zusammengesetzt aus den Ausgaben anderer Skripte. Der Scanner nennt beide Stellen «nicht statisch auflösbar»; darum **unklar**, auch wo der Zulieferer gelesen wurde.

| Z. | Schlüssel | Titel | Text | interpoliert Kundenname/Adresse/E-Mail/Telefon |
|---:|---|---|---|---|
| 155 | keiner (`None`: Antworten werden nicht dedupliziert, Prio `default`, Tag `robot`) | `LuxeStyle-Bot: <erste 30 Zeichen der Befehlsnachricht>` | `<Antwort>` = je nach Befehl: `status` → vier Skriptausgaben (s. u.) + `CJ-BESTAND: <Zahl> importiert` + `SOCIAL …`; `bestellungen` → `bestell_ampel.py`; `umsatz` → `UMSATZ (bezahlt) heute: <n> / CHF <x> · gestern … · 7 Tage …`; `social` → `SOCIAL heute: <n> Planungen …`; sonst die Hilfezeile | **unklar** — Titel = Echo dessen, was auf das Befehls-Thema geschrieben wird (vom Betreiber, aber fremdbestimmbar); Text siehe Zulieferer |
| 174 | `tagesbericht-<JJJJ-MM-TT>` (bei `--jetzt` keiner), Prio `default`, Tag `sunrise` | `LuxeStyle: Tagesbericht` | `<UMSATZ-Zeile>` · `<bestell_ampel>` · `<cj_zahlung_offen>` · `<SOCIAL-Zeile>` · `<betreiber_ampel oder «BETREIBER: nichts offen»>` · `Antworte mit «status», «umsatz» oder «hilfe» auf dem Befehls-Thema.` (je eine Zeile) | **unklar** — Zulieferer s. u. |

Zulieferer der Bot-Texte, **was geprüft wurde** (nur Lesen, nichts ausgeführt):

| Zulieferer | Inhalt | Geprüft |
|---|---|---|
| `bestell_ampel.py` | Bestellnummer, Alter, CHF-Summe, CJ-Status in Worten, Sendungsnummer (aus `dropship/_cj_order_watch_state.json`), LX/SD-Nummer, Zahllisten-Link, Fortura-Stand (Artikelnummern/Mengen), SKU, letzte Zeile des Bestell-Logs (höchstens 90 Zeichen), Zeile `FREUNDE` (Zähler; eine Empfehlung zählt nur als 3–6 Ziffern = Bestellnummer, `empfehlung()` mit `re.fullmatch`) | ganz gelesen: kein Name, keine Adresse, keine Mail, kein Telefon. Die Log-Zeilen der Bestell-Automaten (`print(`) tragen keine Kundenfelder (Feldsuche in beiden Dateien: keine Fundstelle) |
| `cj_zahlung_offen.py` | `CJ-ZAHLUNG: …` — Bestellnummern, Beträge, Guthaben | ganz gelesen: nichts Personenbezogenes |
| `motor_ampel.py` | `⛔ MOTOR STUERZT AB: <Logdatei> <n>× (<Datei:Zeile>)` | ganz gelesen: nichts Personenbezogenes |
| `handy_bot.py` selbst | `UMSATZ`/`SOCIAL`: Zähler, CHF-Summen | gelesen: nichts Personenbezogenes |
| `betreiber_ampel.py` | `BRAUCHT DICH: …` aus rund 60 Prüfungen (2'022 Zeilen) | **nur per Feldsuche** (`firstName`, `lastName`, `shippingAddress`, `billingAddress`, `defaultAddress`, `email`, `phone`, `displayName`, Autor/Absender/Betreff): einzige Fundstelle `customer{ id }` Z.1377 (Zählung für `GROW`, wird nicht ausgegeben); `iban_grep` gibt nur Dateipfade aus. **Nicht jede Prüfung Zeile für Zeile gelesen** — deshalb nicht «nein» |

## Felder ausserhalb der engen Erlaubnisliste (keine Personendaten, Entscheid beim Betreiber)

| Feld | Stelle | Warum es drinsteht |
|---|---|---|
| Marge ≈ CHF, Verkaufspreis, Versandart + Tage | `cj_order_engine.py` Z.775 | Entscheidungshilfe vor dem Bezahlen (Betreiber-Auftrag 07.10.) |
| CJ-Auftragsnummern (SD…/LX…), Stamm, orderId | Z.769, Z.775; `cj_zahlung_offen.py` Z.247/253 | der Betreiber bezahlt genau diese Nummer |
| Sendungsnummer | `paket_waechter.py` Z.315 | Nachfrage beim Spediteur; mit der Nummer ist der öffentliche Sendungsverlauf abrufbar |
| SKU-Listen | `cj_order_engine.py` Z.665/679/696 | Warenkennung statt Produktname |

Nichts davon wurde geändert. Wer die Liste enger fassen will (z. B. Marge nur im Chat), entscheidet das — es ändert den Nutzen der Meldung «bezahlen».

## Offen (nicht angewendet, kein Verstoss belegt)

1. **`cj_order_engine.py` Z.758: Fremdtext von CJ im Push.** `<message>` ist die Antwort der CJ-API auf `createOrderV2`. Die CJ-Dokumentation nennt `message` (String, bis 200 Zeichen)
   ohne Textliste; ein dokumentiertes Beispiel einer anderen Schnittstelle trägt eingebettete Werte («… minInventory fail, actual=0»). Echte Ablehnungstexte: **0 Stichproben** in Logs und Doku dieses Repos.
   Ob CJ bei einem Telefon- oder Adressfehler die Eingabe wiedergibt, ist **unbekannt** (nicht geraten). *Minimaler Vorschlag:* eine kleine Funktion, die E-Mail-Adressen und Ziffernfolgen mit Leer-/Trennzeichen
   (ab 7 Ziffern, auch mit `+`, Klammern, Bindestrich) durch «…» ersetzt, SD-/LX-Nummern (beginnen mit Buchstaben) aber stehen lässt; Test mit Köder «invalid phone <Ziffernfolge>». Nicht angewendet, weil `cj_order_engine.py` der Geldpfad ist und kein Fall vorliegt.
2. **`handy_bot.py`: zusammengesetzter Text.** Jede neue Zeile in `bestell_ampel.py`/`betreiber_ampel.py` landet ungeprüft auf ntfy.sh. Eine zentrale Prüfung vor dem POST in `betreiber_push.senden()` (E-Mail-/Telefonmuster) würde **alle** fünf Aufrufer abdecken —
   `betreiber_push.py` gehörte nicht zu den erlaubten Dateien dieses Auftrags. Vorsicht: ein naives Ziffernfilter zerstört SD-/Sendungsnummern; die Muster müssen `+41…`, `0041…`, `07x xxx xx xx` und `@` meinen, nicht jede lange Zahl.
3. **Beobachtungen ausserhalb der Push-Texte:**
   - `cj_order_engine.py` Z.643: der Standardwert für `FALLBACK_TEL` (Händler-Rückfallnummer) ist eine **Telefonnummer im Klartext im öffentlichen Repo**. Sie steht in keinem Push-Text. Vorschlag: Standardwert leeren und die Nummer als Umgebungsvariable `FALLBACK_TEL` setzen (Betreiber/Sitzung); die Ziffern werden hier absichtlich nicht wiederholt.
   - `handy_bot.py`: `status` und `--tagesbericht` rufen `cj_zahlung_offen.py` **ohne Argument** auf — das ist dessen `main()`: schreibt `dropship/CJ-ZAHLUNG-OFFEN.md` und sendet die Tageserinnerungen (Schlüssel je Tag). Der Docstring des Bots sagt «NUR LESEN».
   - `handy_bot.py` legt beim Beantworten eines Befehls die ersten 40 Zeichen der Befehlsnachricht in `dropship/_handy_bot.txt` ab (die Datei existiert noch nicht; sie wäre im öffentlichen Repo).
   - Ledger-Schlüssel enthalten Bestell- und (bei `paket_waechter`) Sendungsnummern; derzeit 0 Zeilen mit `paket-` im Ledger.

## Wiederholen

```
python3 automation/push_kanal_wache.py --inventar      # Aufrufstellen statisch zählen, Personen-Platzhalter melden (Exit 3)
python3 automation/push_kanal_wache.py --selbsttest    # darin: Köder-Quelle mit sa/cust/phone/shippingAddress MUSS anschlagen
python3 automation/push_kanal_wache.py --mutation      # Scanner-Mutanten (Personen-Erkennung aus, bp.senden/_push nicht gezählt) MÜSSEN erkannt werden
```

Der Scanner ist ein Alarm, kein Beweis: Er sieht Bezeichner im Aufruf, nicht die Herkunft von Variablen (`text` in `handy_bot.py`). Neue Aufrufstellen erscheinen in der Zählung; stimmt sie nicht mehr mit diesem Inventar überein (18), ist das Inventar zu erneuern.
