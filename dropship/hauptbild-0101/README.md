# Hauptbild vorziehen — 1.1.2027

Google nimmt als `image_link` eines Angebots das **erste Bild** des Produkts (oder, wo es eines
gibt, das Bild der Variante). Trägt es Werbetext, sperrt das Merchant Center das Angebot mit
`image_unwanted_overlays` — «Beschränkt die Sichtbarkeit in Liechtenstein und Schweiz».

**GEMESSEN (Lauf 53190501711, nur lesend):** 42 Angebote sind so gesperrt. Alle 42 sind vom Typ
`Product`, **kein einziges hat ein Variantenbild** — Google nimmt also immer das erste
Produktbild. 41 davon sind ACTIVE, eines DRAFT (dort ist nichts zu tun).

**Die 41 Hauptbilder habe ich selbst angesehen** (Admin-API `media(first:50)`, dann
`curl -A "Mozilla/5.0" "<cdn-url>&width=400"` und `montage` als Kontaktbogen — das geht, obwohl
`/products/<handle>.js` mit 429 antwortet). Ergebnis: **12 mit Werbetext, 29 in Ordnung.**

## Warum vorziehen und nicht löschen
Bei mehreren der zwölf hängen die Werbebilder als **Variantenbilder** an Ausführungen. Sie zu
lösen würde diesen Varianten ihr Bild nehmen. Darum schiebt dieser Lauf nur ein sauberes Foto
auf Position 1 (`productReorderMedia`): Google bekommt ein sauberes Bild, und **Galerie und
Variantenzuordnung bleiben vollständig**.

## Die zehn, die laufen
Je Produkt steht im Plan das gewählte saubere Bild als **Kennung** (nicht als Position — eine
Position zeigt nach jeder Umstellung auf ein anderes Bild). Gründe: Collagen mit aufgelegtem
«x1»/«L»/«XL», Masslinien, englische Infografiken, Werbesätze, fremde Markenbilder.

## Zwei ohne sauberes Bild — nichts angefasst
- **Ladegerät für Elektrowerkzeug-Akku:** alle sechs Bilder tragen Overlay, und sie zeigen
  Modellnummer und Optik einer fremden Marke. Gehört dem Besitzer gemeldet.
- **Silikon Yoga Rad:** alle fünf Bilder tragen Farbwörter; der Text steht neben dem Produkt,
  ein Beschnitt wäre nötig.

## Bedienung
Workflow **«Hauptbild vorziehen 01.01.2027»**, Handstart, Modi `pruefen` (Vorgabe),
`schreiben`, `zurueck`. Die Sicherung (alte Reihenfolge je Produkt) liegt im Repo als
`sicherung.json` und wird vom Workflow als Startwert übernommen, sonst könnte kein späterer
Lauf zurücknehmen.

**Gemessen:** Tests 19 Prüfungen (laufen in `deploy-check`), Mutationsprobe 10 von 10 erkannt.
Der Lauf ist idempotent: steht das saubere Bild schon vorn, meldet er «schon erledigt».

## ✅ LIVE am 1.1.2027, 20:0x–20:2x UTC
Trockenlauf 53192024170 (10 zu tun), Schreiblauf **53192147758**, Gegenprobe **53192350574:
10 von 10 «schon erledigt»**. Die zehn Zielbilder habe ich vor dem Schreiben noch einmal als
Kontaktbogen angesehen: alle zehn sind saubere Produktfotos.
Sicherung (alte Reihenfolge je Produkt) liegt als `sicherung.json` im Repo.
**Rücknahme:** Modus `zurueck`.

**🚨 Fehler, den erst der Betrieb zeigte:** `productReorderMedia` läuft als Job weiter. Beim
Futterspender meldete die Nachprüfung nach 2,5 s «Bildzahl hat sich geändert: 12 vorher,
11 jetzt» — mitten im Job fehlte ein Bild. Die Gegenprobe zeigte 12 Bilder und das saubere Foto
vorn: **die Änderung war richtig, nur zu früh gelesen.** Der Code liest jetzt bis zu sechsmal im
Abstand von 3 s nach. Lehre: nach einer Mutation, die einen `job` zurückgibt, ist ein einzelnes
Rücklesen kein Beweis — weder für Erfolg noch für Misserfolg.

**Ungemessen:** wann Google neu abruft und die Sperre fällt (erst die nächste Merchant-Messung
zeigt es), und ob die Sperre überhaupt nur am ersten Bild hing.
