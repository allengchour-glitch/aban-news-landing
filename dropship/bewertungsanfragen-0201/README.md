# Bewertungsanfragen an frühere Käufer

2.1.2027, einmalig, auf das ausdrückliche Ja des Besitzers.

## Warum überhaupt

Der Shop hat 17 015 Bewertungen, aber fast alle sind **importierte Lieferanten**bewertungen.
Darum sind die Sterne im JSON-LD seit dem 7.12.2026 bewusst abgeschaltet
(Googles Review-Richtlinien, UWG Art. 3) und kommen erst bei **zehn echten
Käuferbewertungen** zurück. Am 7.12. waren es zwei.

## GEMESSEN: die Automatik läuft bereits

Die einzige echte Bewertung im Shop trägt `source: "new-rre-flow"` und `imported: false` —
sie ist also die Antwort auf eine **automatische Anfrage-Mail von Judge.me**. Die Anfragen
gehen folglich schon raus, und die 41 Mails von heute sind eine **Erinnerung**, keine
Erstanfrage. Das ändert nichts daran, dass sie erlaubt und üblich ist, gehört aber zur
Wahrheit über die Wirkung.

## Die Empfängerliste

| | |
|---|---:|
| Bestellungen im Shop | 71 |
| geliefert, bezahlt, nicht storniert, nicht erstattet | 53 |
| verschiedene Adressen (jüngste Bestellung zählt) | 48 |
| davon mit eigener, nicht importierter Bewertung | −2 |
| Produkt der Bestellung steht nicht mehr aktiv | −5 |
| **angeschrieben** | **41** |

**41 von 41 hat Judge.me mit `{"message":"success"}` bestätigt.** Protokoll in
`protokoll.json` — es hält Bestellnummer, Produkt und Ergebnis fest, **keine Adresse**:
dieses Repo ist öffentlich.

## Der Weg, den es gibt, und der, den es nicht gibt

`POST https://judge.me/api/orders/send_manual_review_request` — **ohne `/v1/`**. Die
naheliegende Fassung `https://judge.me/api/v1/orders/send_manual_review_request` liefert
eine HTML-Fehlerseite mit HTTP 404, und ein `review_requests`-Endpunkt existiert nicht.
Pflichtfelder: `api_token`, `shop_domain`, `reviewer_name`, `reviewer_email`,
`shopify_product_id`, `product_handle`, `quantity`, `fulfilled_at`, `processed_at` —
die zwei Daten im Format **TT/MM/JJJJ**, nicht ISO.

Vor dem echten Lauf an einer reservierten Adresse (`test@example.com`, nimmt keine Post an)
geprüft: HTTP 200, `{"message":"success"}`.

## Gegenprobe des Filters

`reviewer_email` wird vom Bewertungs-Endpunkt **wirklich ausgewertet** und nicht still
ignoriert: eine Fantasieadresse liefert 0 Treffer, eine echte genau ihre 2. Ohne diese
Gegenprobe hätte «0 Treffer» für jede Adresse bedeutet, dass niemand herausfällt.

## Befehle

```
node anfragen.mjs pruefen   # Empfängerliste bauen und zählen, nichts senden
node anfragen.mjs senden    # senden und Protokoll schreiben
```

Eine gesendete Mail lässt sich nicht zurücknehmen. `pruefen` ist die einzige Sicherung.
