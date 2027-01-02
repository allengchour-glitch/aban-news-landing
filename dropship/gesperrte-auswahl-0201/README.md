# Ausführungen, die im Shop als ausverkauft gelten, obwohl der Lieferant sie führt
**2.1.2027.** Wer im Shop eine Farbe oder Grösse wählt und «Ausverkauft» liest, kauft nicht.
Das ist teurer als eine schlechte Beschreibung, weil der Kunde schon entschieden hatte.

## Der Befund
Vollmessung über den ganzen Katalog (Bulk, `vollstaendig` über die Objektzahl geprüft):

| | |
|---|---:|
| aktive Produkte | 65 881 |
| Ausführungen | 761 369 |
| **Produkte, bei denen KEINE Ausführung kaufbar ist** | **0** |
| **Produkte mit einzelnen gesperrten Ausführungen** | **421** |
| **gesperrte Ausführungen** | **1 342** |

Alle 1 342 sehen gleich aus: **Bestandsverfolgung an, Menge 0, Politik `DENY`.**
Im übrigen Katalog ist die Bestandsverfolgung **aus** — darum sind dort auch Ausführungen
mit Menge 0 kaufbar. Die 1 342 sind also kein Entscheid, sondern ein Importrest.

**Beleg am Einzelfall** (`huteball-fur-hunde-mit-griffen-45-cm-548482`): zwei Ausführungen,
beide mit Menge 0, beide beim Lieferanten mit **14 697 Stück** an Lager. Die eine verfolgt
keinen Bestand und ist kaufbar, die andere verfolgt ihn und ist gesperrt. Derselbe Artikel,
derselbe Lieferant, derselbe Bestand — nur ein Schalter unterscheidet sie.

## Warum nicht einfach alle freischalten
**Stichprobe von 20 beim Lieferanten: 9 sind voll lieferbar, 10 sind wirklich weg oder
ohne Bestand, 1 unklar.** Ein pauschales Freischalten würde also in rund der Hälfte der Fälle
Ware verkaufen, die niemand liefern kann — genau die Ursache der Erstattungen #1027 und #1042.
Darum wird **jede einzelne** der 1 342 Ausführungen beim Lieferanten nachgeschlagen
(`messen.mjs`, nur lesend, fortsetzbar) und nur freigegeben, was dort Bestand hat.

## Werkzeuge
- `messen.mjs <gesperrt.json> <aus.jsonl>` — schlägt Artikel und Bestand bei CJ nach.
  Eine Zeile je Ausführung, `lage` ist `gemessen`, `Ausfuehrung beim Lieferanten weg` oder
  `keine Lieferantendaten`. Bricht ab und setzt fort, ohne etwas doppelt zu fragen.
- `freigeben.mjs pruefen|schreiben|zurueck [anzahl]` — setzt `inventoryItem.tracked = false`
  für die Ausführungen mit Bestand, also genau den Schalter, den der Rest des Katalogs hat.
  Es überspringt, was inzwischen kaufbar ist, und liest das Ergebnis zurück.
  Sicherung in `sicherung.json`; `zurueck` stellt Politik und Verfolgung wieder her.

## 🚨 Zwei Fallen, die beim Messen zuschlugen
1. **Die Artikelnummer des Lieferanten ist nicht die der Ausführung.** `CJYD169874510JQ`
   findet CJ nur, wenn man die letzten vier Zeichen abschneidet (`CJYD1698745`). Mit der
   vollen Nummer meldete die erste Fassung **34 von 36 Bestsellern als «nicht gefunden»** —
   eine Zahl, die man nie glauben darf, statt einer Warnung vor dem eigenen Messgerät.
2. **CJ meldet Erfolg nicht mit einem festen Code.** Meine Abbruchbedingung `code===1600000`
   traf nie zu, darum fragte das Skript weiter und überschrieb den Treffer mit dem nächsten
   Fehlschlag. Richtig ist: **auf `r.data` prüfen, nicht auf den Code.**

## ✅ LIVE 2.1.2027: 258 Ausführungen in 57 Produkten wieder kaufbar
Jede der 1 342 gesperrten Ausführungen beim Lieferanten nachgeschlagen:

| Ergebnis | Ausführungen |
|---|---:|
| beim Lieferanten mit Bestand → **freigegeben** | **258** |
| beim Lieferanten mit Bestand 0 | 66 |
| Ausführung beim Lieferanten weg | 137 |
| keine Lieferantendaten (siehe unten) | 881 |

**Gegenprobe:** alle 258 einzeln frisch abgefragt — **258 kaufbar, 0 Fehlschläge.**
Grösste Fälle: Kord-Kleid 38 Ausführungen, kreative Sandalen 41, Beachschuhe für Kinder 27,
Sneaker 10, Retro-Deko 10. Mehrere davon sind ganze Grössenreihen: wer Grösse 40 wollte,
bekam «Ausverkauft», obwohl der Lieferant 8 215 Paar führt.

**Die Seite von aussen liess sich nicht prüfen** — der Shop drosselt unsere IP dauerhaft mit
HTTP 429. Geprüft ist der Admin-Stand (`availableForSale`), den die Storefront abbildet.

### Die 881 ohne Lieferantendaten, aufgeschlüsselt
- **492 tragen die Nummer einer anderen Quelle** (Fortura, Printful, «Selbst gestalten»).
  Dort ist der Bestand echt und die Sperre richtig: Fortura liefert aus einem Schweizer
  Lager mit zählbarem Bestand. **Nicht anfassen.**
- **389 haben eine CJ-Nummer, deren Artikel CJ nicht mehr findet.** Das Produkt ist beim
  Lieferanten weg; die Sperre ist richtig. Wer hier weiterarbeitet, prüft eher, ob das ganze
  Produkt noch in den Verkauf gehört, als die einzelne Ausführung.

### Ungemessen
Ob daraus Käufe werden. Die Ausführungen sind seit heute kaufbar; ein Urteil braucht
Bestellungen über mehrere Wochen. Ebenfalls ungemessen: ob der Lieferantenbestand bei jeder
der 258 am Liefertag noch steht — CJ nennt fast überall Fabrikbestand, nicht eigenes Lager,
und das bedeutet längere Laufzeiten.
