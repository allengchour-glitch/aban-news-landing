# Tore: Tabak-Lücke 19.12.2026 (dropship/TABAK-LUECKE-1912.md)

- [ ] T1: Regel erkennt Kräutermühle/Grinder und lässt Gewürz-/Pfeffer-/Kaffeemühle aus; Mutationsprobe je Bedingung grün
    PRUEFUNG: python3 automation/rauchzubehoer_mutationsprobe.py | tail -1 | grep -q "FERTIG: OK" && python3 -c "import sys;sys.path.insert(0,'automation');import google_sperrliste as g;assert g.ist_heikel('Vierteilige Kräutermühle aus Aluminium') and not g.ist_heikel('Gewürzmühle aus Keramik');print('TOR-OK')"
    ERWARTET: TOR-OK
- [ ] T2: Gleichlauf py=js und Verdrahtung der drei Importer
    PRUEFUNG: /opt/node22/bin/node automation/rauchzubehoer_gleichlauf_test.mjs | tail -1 | grep -q "FERTIG: OK" && echo TOR-OK
    ERWARTET: TOR-OK
- [ ] T3: Durchsetzer-Kanarien (inkl. Rauchzubehör) grün
    PRUEFUNG: python3 automation/google_sperrtags_durchsetzen.py --kanarien | grep -c "0 Fehler" | grep -q "^[5-9]" && echo TOR-OK
    ERWARTET: TOR-OK
- [ ] T4: Bericht und Journal liegen vor
    PRUEFUNG: test -s dropship/TABAK-LUECKE-1912.md && grep -q "TABAK-LUECKE-1912" GEDAECHTNIS-JOURNAL.md && echo TOR-OK
    ERWARTET: TOR-OK
- [ ] T5: Die vier Bestandstreffer (2 Aschenbecher, Kräutermühle, Tabakmühle) sind nach dem scharfen Durchsetzer-Lauf draussen
    HAND: nächste Sitzung nach dem täglichen scharfen Lauf: DRY=1 python3 automation/google_sperrtags_durchsetzen.py → «Rauchzubehör-Regel: 0»
