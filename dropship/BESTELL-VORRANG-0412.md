# Bestell-Vorrang bei leerem CJ-Punkte-Topf (04.12.2026, Bestellung #1053)

**Klasse:** Eine BEZAHLTE Kundenbestellung kommt nicht bei CJ an, weil der Punkte-Topf leer ist. CJ-Punkte sind ein Eimer: Kapazität = Tagesmenge
(`pointsInfo.total` 93'861), Nachfluss = Tagesmenge / 86'400 s ≈ 1 Punkt/s. Grind-Runner, Kosten-Backfill, Kategorie-Füller, Lagerabgleich ziehen jeden
Punkt weg, sobald er nachfliesst; eine Bestellung braucht ~20 (product/query 10 + freightCalculate 10; createOrderV2, Zahlung, Tracking 0).

**Messung #1053:** bezahlt 16:03 UTC; 16:12 «erst 9 min alt», 16:17 und 16:23 scheiterte die Variantensuche («bei CJ nicht gefunden» — Fehlalarm, die Antwort trug
`16900500 Insufficient API points … Remaining: 0`, `data: null`); angelegt erst, nachdem 11 Verbraucher 2 Minuten angehalten waren (LX1053 = SD2612041623030642600, $17.03).
Verbrauch des Tages (`cj_punkte_anteil.py`): Kosten-Backfill 43 %, Kategorie-Füller 20 %, Ausgelistet-Sichtbar 12 %, Video-Index 11 %.

**Regel / Fix (alles in `automation/`, Selbsttests grün):**
1. `cj_order_engine.py`: `punkte_knapp()` / `PUNKTE_KNAPP` in allen vier Abfragen von `vid_fuer()` — «Punkte knapp» ist nie «nicht gefunden», keine Meldung «Variante nicht gefunden»;
   eine echte leere Antwort (Code 200) bleibt «nicht gefunden».
2. `cj_bestell_vorrang.sh [Sekunden|--weiter|--liste|--selbsttest]`: hält die Verbraucher per SIGSTOP an (Erkennung am Basisnamen der ersten 6 Argumente), der Wächter für den
   Wiederanlauf startet zuerst, höchstens 3 Läufe je Stunde (sonst Exit 3). Nie angehalten: Bestell-Runner/-Engine, Zahlungs-/Dispute-Wächter, `cj_takt`.
3. `cj_order_engine.py` ruft bei «Punkte knapp» (nicht DRY, nicht im Wiederholungslauf) `vorrang_und_wiederholen()`: 200 s anhalten, 90 s sammeln, Lauf EINMAL wiederholen
   (`CJ_VORRANG_WIEDERHOLT=1`), freigeben. Der Runner startet die Engine je Zyklus neu — kein Neustart nötig.
4. Wächter: `bestell_ampel.py` nennt zu «KEIN CJ-Auftrag» die letzte Engine-Zeile (`engine_grund()`, z. B. «Engine: CJ-Punkte knapp (16900500) — nächster Lauf») und warnt bei CJ-Ware
   nach 45 Minuten (vorher 2 Stunden; Printful/Fortura/von Hand bleiben bei 2 Stunden).

**Von Hand (falls der Automat nicht greift):** `bash automation/cj_bestell_vorrang.sh 200`, ~90 s warten, den nächsten Runner-Zyklus (alle 5 Min.) abwarten oder
`CLOUD_WARTE_MIN=5 python3 automation/cj_order_engine.py`, dann `bash automation/cj_bestell_vorrang.sh --weiter`. Eingefroren = Prozesszustand `T` in `ps`.

**Rückbau:** `git revert` der Commits «Bestellung #1053 …»; der Handlauf selbst hinterlässt nichts (SIGCONT).
**Offen (nur auf Anweisung):** feste Punkte-Reserve für Bestellungen im `cj_takt` (Python und Node); Betreiber-Frage zu den Verbrauchern selbst (Backfill 43 %).
