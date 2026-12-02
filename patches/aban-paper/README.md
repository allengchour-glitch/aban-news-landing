# Gewinnstatistik im ABAN-Papierdashboard

Der Patch setzt den Nettoertrag nach Kosten, offene Bewertung, Gebühren, Abschlusszahl, Trefferquote und Durchschnitt je Abschluss an den Anfang von „Trades & Ergebnis“. Die Trefferquote stammt aus den dauerhaft gespeicherten Strategieabschlüssen. Bei veralteten Kursen bleibt das geschlossene Ergebnis sichtbar. Offene Bewertungen ohne frischen Kurs erscheinen als „—“.

Der Patch benötigt einen bestehenden Checkout des Papierbots. Getestete Basis ist `3943e585c3f2d757e44d36cc5346b514131b4f37`. Die folgenden Befehle laufen im Stammverzeichnis dieses Checkouts. Dabei steht `/pfad/zum/profit-zahlen.patch` für die heruntergeladene Patchdatei.

```bash
git apply --check /pfad/zum/profit-zahlen.patch
git apply /pfad/zum/profit-zahlen.patch
```

Die mitgelieferten Tests prüfen gespeicherte Abschlüsse, Rundung, veraltete Kurse, Dienstausfall und die Darstellung bei 320 Pixeln Breite. Der Patch verändert die Anzeige und ergänzt ein Statusfeld der lokalen API. Er führt keine Handelsaufträge aus.
