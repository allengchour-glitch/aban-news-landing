# LuxeStyle · Französischer Tassenhinweis auf 6.4.0

Privater Entwurf, 12.12.2026. Die Tasse mit 325 ml und der Variante 55777979629953 zeigte im französischen Editor den deutschen Hinweis zum Henkel. Der bisherige lokale FR-Entwurf 6.4.0 änderte zwar die Tasten, liess den Hinweis deutsch.

`fr-640-konsolidiert.patch` gilt einmalig in einer Arbeitskopie der unveränderten Basis `pod/v6/lspod-designer-v6-6.4.0.js` mit SHA-256 `e7e30bc231e6817f70e2cbd8089f57c82ad5ea7c285585709223798c16adb930`. Er enthält die bisherigen Übersetzungen und stabilen Bestellwerte. Der neue Unterschied sind zwei Zeilen. Die erste ergänzt den bereits für 6.4.2 geprüften französischen Satz im Eintrag `rundumdruck`. Die zweite wählt ihn bei französischer Sprache aus und bewahrt den bisherigen Rückfall für andere Hinweise. Kein allgemeiner Nachweis für andere Drucktechniken oder kundenspezifische Hinweistexte.

Den Patch separat von den bisherigen Dateien aufbewahren. Für eine Weiterentwicklung mit 6.4.2 bleibt die bestehende Portierung `fr-642-konsolidiert.patch` unverändert. Beide Wege getrennt testen. Die bestehende Versionsdatei in Produktion unverändert lassen. Bei späterer Freigabe sind neue Versionsdatei, Skriptadresse, Integritätswert, private Prüfung und öffentliche Gegenprobe erforderlich.

## Offline wiederholen

Im lokalen Repository muss die Revision `8b3ab325a67292cd6a5c498d08a744b9d4aa3a6e` mit Editor und Tassenkarten vorliegen. Die bisherigen Prüfmodule und Patches stammen aus `dropship/codex-social/antwort/pod-v640-fr/` auf `d5eb84e9b1405a6ccc03922c0b2559a6f5385e21`. Voraussetzung sind Chromium, Python mit Playwright, Node und Git. Das Foto ist die bereits vorliegende weisse Tasse, SHA-256 `58f409c6763e16f48a504c3d2d1704c18b291c882f5749c18fad184d50fdbbb4`. Hier sind keine Bilder oder vollständigen Editorscripte enthalten.

```sh
python -B pruefe_henkel.py /pfad/zum/bisherigen/pod-v640-fr /pfad/zur/tasse-01.jpg
```

Den absoluten Pfad zum Prüfer angeben, wenn die Ausführung aus dem Repository erfolgt. Der Test verwendet nur lokale Daten. Er prüft die Rücknahme des Patches, stellt den bisherigen Fehler nach und vergleicht die Ausgabe für den Aufdruck «Lune» mit der ursprünglichen Version. Einzelbefunde stehen in `test.log`.
