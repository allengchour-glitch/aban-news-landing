# Netzstecker je Variante — Stand 2026-12-30

Waechter `automation/cj_stecker_pruefen.py --varianten` (taeglich im Aufseher). Klasse: aktive Produkte mit ≥ 2 Varianten, von denen mindestens eine einen fremden Stecker (US/UK/AU/CN/JP …) traegt.

- Produkte in der Klasse: **6** · Urteile: {'ok-gesperrt': 6}
- in diesem Lauf gesperrt: **0** Varianten · gedraftet: **0** · Fehler: 0
- Varianten OHNE Steckerkennung werden nie angefasst (welche Version CJ schickt, ist nicht belegt).
- Rueckweg je Produkt: `python3 automation/cj_stecker_pruefen.py --rueckweg <pid>` (Ledger `dropship/_cj_stecker_varianten.tsv`).

| Produkt | Urteil | EU | fremd | ohne Kennung |
|---|---|---|---|---|
| `15522128757121` Smarter Schuhtrockner mit Desinfektion | ok-gesperrt | 2 | CN:2 | 0 |
| `16615812432263` LED-Lichterkette Stern & Mond für Weihnachten | ok-gesperrt | 2 | US:4 | 4 |
| `16740935729543` Tischlampe mit gewelltem Schirm und gebogenem Stie | ok-gesperrt | 0 | CN:1 | 1 |
| `16800690274695` Nachtlicht mit Simuliertem Sonnenaufgang und Natur | ok-gesperrt | 4 | AU:6,UK:6,US:5 | 7 |
| `16826758758791` Elektrischer Tischgrill mit Temperaturregler | ok-gesperrt | 1 | CN:1 | 0 |
| `15493796921729` Adapter für Moppstiele mit US-Gewinde | ok-gesperrt | 0 | US:1 | 1 |
