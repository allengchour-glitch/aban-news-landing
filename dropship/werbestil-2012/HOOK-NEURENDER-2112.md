# Hook-Regeln im Neu-Render-Pfad (21.12.2026)

Klasse: `automation/reel/reel_neu_rendern.py` übernahm den Hook aus der alten Caption ungeprüft (Beispiel Yoga-Rückenstab «10 Minuten, jeden Tag» = Zahl ohne Beleg).
Korpus vorher: 867 Queue-Hooks, 187 rot nach Motor-Regel (82 falsche Warengruppe, 80 Trend-/Versprechenswörter, 66 unbelegte Zahlen, 9 zu lang); 1 davon im Neu-Render-Bereich.
Fix: `automation/reel/reel_hook.py` = Python-Port von `hookPruefen/hookFuer/hookVarianten/szenenHooks/anlassHook` der Engine; Gleichlauf-Test gegen den ECHTEN Engine-Code (2'380 Fälle, 0 Abweichungen) + Mutationsprobe je Schutzbedingung. Neu-Render: alter Hook besteht → bleibt; sonst Hook der Engine-Wahl; sonst leer. Caption-Hookzeile wird mitgezogen.
Wächter: `reel_hook.py --selbsttest` (Gleichlauf py=js, rot bei Regeländerung nur auf einer Seite) und `reel_neu_rendern.py --selbsttest` (Verdrahtung).
Offen (nicht blockierend): Grenze 40 Zeichen ist im Gleichlauf nicht belegt (kein 41er-Fall); 4 Queue-Zeilen ohne «Titel»-Caption tragen rote Hooks, werden aber vom Neu-Render ohnehin übersprungen.
Workflow wf_9129fb67-d7e (Bauer + Prüfer ok).
