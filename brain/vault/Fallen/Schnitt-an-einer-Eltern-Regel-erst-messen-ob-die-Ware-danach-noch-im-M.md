---
tags: [falle, teuer-gelernt]
quelle: Sauber-Runde 22.10.2026, Gegenprüfung wf_3dad48bf-f67
gelernt: 2026-10-22
---
# Schnitt an einer Eltern-Regel: erst messen, ob die Ware danach noch im Menübaum steht

Der Filtergrenzen-Schnitt (Regel TYPE Uhren aus Schmuck & Uhren, TYPE Herrenschuhe aus Herren-Mode entfernt) hielt die Kollektionen unter 5000 Produkten, machte aber 221 Uhren und 9 Herrenschuhe unauffindbar (13 in keiner Menü-Kollektion): das Kind zählte nur Tag uhren bzw. schuhe+herren. Regel: vor jedem Schnitt productsCount(Regel -collection_id:<Menü-Teilbaum ohne Eltern>) = 0 verlangen (fail-closed), das Kind per ODER-Regel erweitern oder fehlende Tags nachtragen, die Wache meldet Waisen täglich (filtergrenze_reparieren.verwaist, filtergrenze_wache). Dazu: eine Liste in vier Kopien driftet (lizenz_figur_paritaet.py), eine Vorab-Quittung muss fail-closed sein, ein rm -rf Aufräumer braucht Fälle für leere Ordner, Unterordner und Symlinks.

**Nachtrag 08.12.2026 (Hub «Elektronik & Technik» 4'644 → 3'425, Waisen 0):** (1) Ein ODER-Satz mit einer 4'443er-Regel kommt nur durch Streichen dieser Regel unter 4'000 (966 Waisen) — der Weg ist ein UND-Umbau «Tag UND NICHT Familie», und waisenfrei ist er nur, wenn jede NICHT-Bedingung die positive Regel eines Kind-Menüpunkts spiegelt (`filtergrenze_wache.spiegel_befunde` prüft das täglich). (2) Die Admin-Suche kombiniert `tag:` nicht mit `collection_id:` → Waisen = «Produkte des Hubs ohne Kind» (`-collection_id:` je Kind) holen und die neue Regel clientseitig auswerten (`filtergrenze_reparieren.hub_waisen`). (3) Vor dem Schnitt fragen, WER die Regel zurückschreibt: der Hub hat keinen Tages-Schreiber und darf nie in `kategorie_rein_2.CFG`. (4) Warteschleifen auf «Zähler unter Grenze» sind wirkungslos, wenn der Zähler schon darunter steht — auf Spanne UND Stabilität warten. (5) Ein Selbsttest mit gemeinsamer, veränderbarer Vorlage macht alle späteren Mutanten vacuous «erkannt»: Vorlage je Aufruf frisch, und prüfen, WIE jeder Mutant erkannt wird. Belege: `dropship/elektronik-hub-0812/d_ausfuehrung.md`.

Verwandt: [[Hypothese-mit-Datum]]
