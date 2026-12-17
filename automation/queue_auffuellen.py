#!/usr/bin/env python3
"""queue_auffuellen.py — füllt automation/cj_search_queue.txt mit neuen Suchbegriffen (06.12.2026, «cj produkten farmen 2027»).

Eingabe: JSON-Datei mit [{"term": "...", "kategorie": "...", "frist": "JJJJ-MM-TT"|"", "prio": 1-3, "grund": "..."}] (z. B. das Ergebnis des Workflows «cj-queue-2027»).
Ausgabe: eine Kommentarzeile je Kategorie-Block + je Begriff «search:<begriff>» ans ENDE der Queue (der Queue-Runner nimmt offene Zeilen von oben: erst die mit Frist, dann prio 1, 2, 3).

Schutz (alles gegen die Datei selbst, kein Netz):
  • Dubletten: gleicher Begriff (klein, Leerzeichen/Bindestriche/«s» am Wortende egal) in IRGENDEINEM Zustand der Queue (offen, #done, #ohne-treffer) → raus; #ohne-treffer zählt nur
    120 Tage (CJ-Sortiment ändert sich), #done immer.
  • Sperrklassen (Netz aus Lehren des Repos: Klingen/Waffen, Kostüme, Lizenzen, Nahrungsergänzung/Lebensmittel, Kosmetik zum Auftragen, Wirkversprechen, Erotik, Akkus/Powerbanks,
    Desinfektion, Vapes) → raus, der Grund steht im Bericht.
  • Form: englisch, 2–6 Wörter, nur Buchstaben/Ziffern/Bindestrich/Leerzeichen, keine «search:»-Vorsilbe im Begriff.
  • Höchstens 12 Begriffe je Kategorie (Streuung), insgesamt höchstens 200.

  python3 automation/queue_auffuellen.py <liste.json>             Trockenlauf (Bericht)
  python3 automation/queue_auffuellen.py <liste.json> --schreiben  hängt an cj_search_queue.txt an
  python3 automation/queue_auffuellen.py --zeile                  eine Zeile «CJ-QUEUE: …» für den Aufseher (engine_keepalive.sh)
  python3 automation/queue_auffuellen.py --selbsttest             Gegenprobe (Exit 0 = grün)
"""
import json, os, re, sys, datetime

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.environ.get("CJ_QUEUE_DATEI", os.path.join(REPO, "automation", "cj_search_queue.txt"))
OHNE_TREFFER_TAGE = 120
MAX_JE_KATEGORIE = 12
MAX_GESAMT = 200

# (Name, Muster, weich): «weich» = gilt nicht, wenn der Begriff ein Zubehör-/Werkzeugwort trägt («tea set», «coffee grinder», «perfume bottle», «foundation brush» sind harmlos)
SPERREN = [
    ("klinge/waffe", r"\b(knife|knives|blade|blades|dagger|sword|machete|katana|axe|hatchet|crossbow|slingshot|pepper spray|mace spray|taser|stun gun|brass knuckles?|nunchaku|handcuffs?|weapon|air ?gun|pistol|revolver|rifle|shotgun|firearm|bb gun|gel blaster|airsoft|bow and arrow)\b", False),
    ("kostüm", r"\b(costume|cosplay|fancy dress|halloween mask|masquerade)\b", False),
    ("lizenz/marke", r"\b(disney|pokemon|pok[eé]mon|marvel|hello kitty|nike|adidas|gucci|louis vuitton|chanel|iphone|ipad|airpods|macbook|apple (watch|pencil)|for apple|samsung|lego|barbie|elsa|olaf|spiderman|mickey|naruto|harry potter|star wars|minecraft|sanrio|supreme|rolex|dyson|stanley)\b", False),
    ("nahrung/ergänzung", r"\b(supplements?|vitamins?|protein powder|collagen|probiotics?|tea|coffee|snacks?|candy|chocolate|honey|olive oil|capsules?|gummies|slimming|weight loss|detox)\b", True),
    ("kosmetik zum auftragen", r"\b(serum|essence|cream|lotion|moisturizer|sunscreen|mascara|lipstick|foundation|eyeshadow|nail polish|perfume|fragrance|hair dye|shampoo|conditioner|face mask|sheet mask)\b", True),
    ("wirkversprechen", r"\b(posture corrector|magnetic therapy|pain relief|anti aging|anti wrinkle|acne|fat burning|cellulite|hair growth|breast enlargement|penis)\b", False),
    ("erotik", r"\b(sex|adult|erotic|vibrator|dildo|fetish|bdsm)\b", False),
    ("akku/powerbank", r"\b(power bank|powerbank|lithium|li-ion|battery pack|e-bike|ebike|hoverboard|electric scooter|e-scooter)\b", False),
    ("desinfektion/medizin", r"\b(disinfect\w*|sanitizer|sterilizer|medical|syringe|thermometer|blood pressure|glucose|ozone generator)\b", False),
    ("vape/tabak", r"\b(vape|e-cigarette|e cigarette|hookah|cigar|tobacco|rolling paper)\b", False),
]
SPERREN = [(n, re.compile(rx, re.I), weich) for n, rx, weich in SPERREN]
ZUBEHOER = re.compile(r"\b(set|holder|bottle|jar|grinder|maker|machine|brush|brushes|tool|tools|dispenser|storage|box|case|stand|rack|tray|mug|cup|pot|kettle|mold|mould|cutter|container|organizer|organiser|applicator|sponge|puff|stirrer|spoon|dipper|strainer|infuser|warmer|cooler|bag|pouch|dish|plate|bowl|whipper|siphon|frother|tumbler)\b", re.I)
FORM = re.compile(r"^[a-z0-9][a-z0-9\- ]{3,60}$")


FUELL = {"with", "for", "and", "the", "a", "an", "of", "in", "to"}


def norm(t):
    t = re.sub(r"[-_/]+", " ", str(t or "").lower())
    t = re.sub(r"[^a-z0-9 ]+", "", t)
    # 17.12.2026: Wortreihenfolge und Füllwörter egal («hot water bottle knitted cover» = «hot water bottle with knitted cover»,
    # «stackable shoe rack» = «shoe rack stackable»); der Prüfer fand 4 solche Dubletten, die der alte Vergleich durchliess.
    woerter = [w[:-1] if (len(w) > 3 and w.endswith("s") and not w.endswith("ss")) else w for w in t.split()]
    return " ".join(sorted(w for w in woerter if w not in FUELL))


def verlauf(pfad=None, heute=None):
    """→ (Menge normierter Begriffe, die gesperrt bleiben). #ohne-treffer nur 120 Tage, alles andere immer."""
    heute = heute or datetime.date.today()
    menge = set()
    try:
        zeilen = open(pfad or QUEUE, encoding="utf-8").read().splitlines()
    except OSError:
        return menge
    for z in zeilen:
        m = re.match(r"^#?(done|ohne-treffer)?\s*(\d{4}-\d\d-\d\d)?\s*search:(.+?)\s*$", z.strip())
        if not m:
            continue
        art, datum, term = m.group(1), m.group(2), m.group(3)
        if art == "ohne-treffer" and datum:
            try:
                if (heute - datetime.date.fromisoformat(datum)).days > OHNE_TREFFER_TAGE:
                    continue
            except ValueError:
                pass
        menge.add(norm(term))
    return menge


def pruefen(kand, bekannt):
    """→ (angenommen [Liste], abgelehnt [(term, grund)])"""
    ok, nein, gesehen, je_kat = [], [], set(bekannt), {}
    for k in kand:
        term = re.sub(r"^\s*search:\s*", "", str(k.get("term", "")).strip(), flags=re.I).lower()
        term = re.sub(r"\s+", " ", term)
        kat = (k.get("kategorie") or "sonstiges").strip().lower()
        grund = None
        if not FORM.match(term) or not 2 <= len(term.split()) <= 6:
            grund = "Form (englisch, 2–6 Wörter, nur Buchstaben/Ziffern/Bindestrich)"
        else:
            for n, rx, weich in SPERREN:
                if rx.search(term) and not (weich and ZUBEHOER.search(term)):
                    grund = "Sperrklasse: " + n
                    break
        if not grund and norm(term) in gesehen:
            grund = "Dublette (steht schon in der Queue)"
        if not grund and je_kat.get(kat, 0) >= MAX_JE_KATEGORIE:
            grund = f"Kategorie «{kat}» voll ({MAX_JE_KATEGORIE})"
        if not grund and len(ok) >= MAX_GESAMT:
            grund = f"Gesamtgrenze {MAX_GESAMT}"
        if grund:
            nein.append((term, grund))
            continue
        gesehen.add(norm(term))
        je_kat[kat] = je_kat.get(kat, 0) + 1
        ok.append({**k, "term": term, "kategorie": kat})
    return ok, nein


def ordnen(ok):
    """Frist zuerst (nächste zuerst), dann prio 1, 2, 3; sonst Eingangsreihenfolge."""
    def schl(ix_k):
        ix, k = ix_k
        f = (k.get("frist") or "").strip()
        return (0 if f else 1, f or "9999", int(k.get("prio") or 3), ix)
    return [k for _, k in sorted(enumerate(ok), key=schl)]


def zeilen_bauen(ok, quelle, heute=None):
    heute = heute or datetime.date.today().isoformat()
    z = [f"# {heute} {quelle}: {len(ok)} neue Suchbegriffe (Frist zuerst, dann Priorität; Treffer gegen Bild/Kategorie prüfen — Relevanz-Tor des Importers entscheidet)"]
    for k in ok:
        z.append("search:" + k["term"])
    return z


def selbsttest():
    n = fehler = 0

    def pruefe(name, ist, soll):
        nonlocal n, fehler
        n += 1
        if ist != soll:
            fehler += 1
            print(f"FEHLER {name}: {ist!r} ≠ {soll!r}")

    heute = datetime.date(2026, 12, 6)
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        q = os.path.join(d, "q.txt")
        open(q, "w", encoding="utf-8").write("# Kopf\n#done search:ceramic candle holder set\n#ohne-treffer 2026-11-24 search:mace weapon\n#ohne-treffer 2026-05-01 search:old term gadget\nsearch:wax seal stamp kit\n")
        b = verlauf(q, heute)
        pruefe("#done zählt immer", norm("ceramic candle holder set") in b, True)
        pruefe("#ohne-treffer jung zählt", norm("mace weapon") in b, True)
        pruefe("#ohne-treffer alt (> 120 T) zählt nicht", norm("old term gadget") in b, False)
        pruefe("offene Zeile zählt", norm("wax seal stamp kit") in b, True)
        pruefe("Wortreihenfolge egal", norm("stackable shoe rack") == norm("shoe rack stackable"), True)
        pruefe("Füllwort egal", norm("hot water bottle knitted cover") == norm("hot water bottle with knitted cover"), True)
        pruefe("anderes Wort bleibt verschieden", norm("shoe rack stackable") == norm("shoe box stackable"), False)
        pruefe("Plural/Bindestrich-Gleichheit", norm("Ceramic Candle-Holders set") == norm("ceramic candle holder set"), True)
        kand = [
            {"term": "search:Heated Eyelash Curler", "kategorie": "Beauty", "prio": 2},
            {"term": "ceramic candle holders set", "kategorie": "Deko", "prio": 1},                  # Dublette (Plural)
            {"term": "kitchen knife set", "kategorie": "Küche", "prio": 1},                         # Klinge
            {"term": "pokemon plush toy", "kategorie": "Kinder", "prio": 1},                        # Lizenz
            {"term": "vitamin c serum", "kategorie": "Beauty", "prio": 1},                          # Ergänzung/Kosmetik
            {"term": "led strip lights usb", "kategorie": "Licht", "prio": 3, "frist": ""},
            {"term": "valentine heart necklace set", "kategorie": "Schmuck", "prio": 2, "frist": "2027-01-10"},
            {"term": "x", "kategorie": "Form", "prio": 1},                                          # Form
            {"term": "portable power bank slim", "kategorie": "Handy", "prio": 1},                  # Akku
            {"term": "heated eyelash curler", "kategorie": "Beauty", "prio": 1},                    # Dublette in der Eingabe
        ]
        ok, nein = pruefen(kand, b)
        pruefe("angenommen", [k["term"] for k in ok], ["heated eyelash curler", "led strip lights usb", "valentine heart necklace set"])
        grund = dict(nein)
        pruefe("Dublette erkannt", grund.get("ceramic candle holders set", "").startswith("Dublette"), True)
        pruefe("Klinge erkannt", grund.get("kitchen knife set", ""), "Sperrklasse: klinge/waffe")
        pruefe("Lizenz erkannt", grund.get("pokemon plush toy", ""), "Sperrklasse: lizenz/marke")
        pruefe("Ergänzung/Kosmetik erkannt", grund.get("vitamin c serum", "").startswith("Sperrklasse"), True)
        pruefe("Form erkannt", grund.get("x", "").startswith("Form"), True)
        pruefe("Akku erkannt", grund.get("portable power bank slim", ""), "Sperrklasse: akku/powerbank")
        pruefe("Dublette innerhalb der Eingabe", grund.get("heated eyelash curler", "").startswith("Dublette"), True)
        pruefe("Reihenfolge: Frist zuerst, dann Prio", [k["term"] for k in ordnen(ok)], ["valentine heart necklace set", "heated eyelash curler", "led strip lights usb"])
        harmlos = ["ceramic tea set", "manual coffee grinder", "mini hot glue gun", "apple slicer corer", "empty perfume spray bottle", "foundation makeup brush", "honey dipper wooden", "candy storage jar", "cream whipper dispenser"]
        okh, neinh = pruefen([{"term": h, "kategorie": "k" + str(i), "prio": 2} for i, h in enumerate(harmlos)], set())
        pruefe("harmlose Zubehörbegriffe passieren (kein Fehlalarm bei «tea set», «glue gun», «perfume bottle» …)", ([k["term"] for k in okh], neinh), (harmlos, []))
        hart = ["loose leaf tea", "vitamin c serum", "nail polish gel", "hunting knife folding", "air gun pellets", "cosplay wig anime"]
        okx, neinx = pruefen([{"term": h, "kategorie": "h" + str(i), "prio": 2} for i, h in enumerate(hart)], set())
        pruefe("echte Sperrfälle bleiben draussen", ([k["term"] for k in okx], len(neinx)), ([], len(hart)))
        open(q, "w", encoding="utf-8").write("# Kopf\n#done search:a b c\n")
        pruefe("leere Queue → ⚠️", zeile(q).startswith("⚠️ CJ-QUEUE: 0 offene") and "(1 erledigt)" in zeile(q), True)
        open(q, "w", encoding="utf-8").write("# Kopf\nsearch:alpha beta\nsearch:gamma delta\n#done search:a b c\n")
        pruefe("2 offene → knapp", zeile(q), "CJ-QUEUE: 2 offene Suchaufträge (1 erledigt) — wird knapp (unter 20)")
        pruefe("Datei fehlt", zeile(os.path.join(d, "fehlt.txt")), "CJ-QUEUE: Datei nicht lesbar")
        voll = [{"term": f"gadget number {i} thing", "kategorie": "gleich", "prio": 2} for i in range(20)]
        ok2, nein2 = pruefen(voll, set())
        pruefe("höchstens 12 je Kategorie", (len(ok2), len(nein2)), (MAX_JE_KATEGORIE, 8))
        z = zeilen_bauen(ok, "Test", "2026-12-06")
        pruefe("Zeilenform", (z[0].startswith("# 2026-12-06 Test: 3 neue"), z[1]), (True, "search:heated eyelash curler"))
        # Sperrlisten-Mutation: ein Muster entfernt → der Köder muss durchrutschen (Gegenprobe, dass der Test die Sperre wirklich misst)
        global SPERREN
        voll_s = SPERREN
        SPERREN = [(nm, rx, w) for nm, rx, w in SPERREN if nm != "klinge/waffe"]
        ok3, _ = pruefen([{"term": "kitchen knife set", "kategorie": "Küche", "prio": 1}], set())
        SPERREN = voll_s
        pruefe("Mutation: ohne Klingen-Sperre rutscht das Messer durch (Test misst die Sperre)", len(ok3), 1)
    print(f"{'SELBSTTEST OK' if not fehler else 'SELBSTTEST FEHLER'} (queue_auffuellen, {n} Prüfungen)")
    return 0 if not fehler else 1


def zeile(pfad=None):
    """CJ-QUEUE: offene Suchaufträge. Leer = der Queue-Runner fällt auf den blinden Kategorie-Fill zurück (viele Seiten ohne Neues, Punkte verbrannt) → ⚠️."""
    try:
        zl = open(pfad or QUEUE, encoding="utf-8").read().splitlines()
    except OSError:
        return "CJ-QUEUE: Datei nicht lesbar"
    offen = [z for z in zl if z.strip() and not z.lstrip().startswith("#")]
    erledigt = sum(1 for z in zl if z.startswith("#done"))
    if not offen:
        return f"⚠️ CJ-QUEUE: 0 offene Suchaufträge ({erledigt} erledigt) — Auffüllen: Begriffe sammeln (Workflow cj-queue, Trends/Lücken/Saison) und `python3 automation/queue_auffuellen.py <liste.json> --schreiben`"
    return f"CJ-QUEUE: {len(offen)} offene Suchaufträge ({erledigt} erledigt)" + (" — wird knapp (unter 20)" if len(offen) < 20 else "")


def main():
    if "--zeile" in sys.argv:
        print(zeile())
        return
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(2)
    daten = json.load(open(args[0], encoding="utf-8"))
    kand = daten.get("liste") if isinstance(daten, dict) else daten
    kand = kand or []
    ok, nein = pruefen(kand, verlauf())
    ok = ordnen(ok)
    print(f"{len(kand)} Kandidaten → {len(ok)} angenommen, {len(nein)} abgelehnt")
    for t, g in nein:
        print(f"  ✗ {t} — {g}")
    for k in ok:
        print(f"  ✓ {k['term']}  [{k['kategorie']}{' · Frist ' + k['frist'] if k.get('frist') else ''}]")
    if "--schreiben" in sys.argv and ok:
        quelle = os.environ.get("QUEUE_QUELLE", "queue_auffuellen.py")
        with open(QUEUE, "a", encoding="utf-8") as f:
            f.write("\n".join(zeilen_bauen(ok, quelle)) + "\n")
        print(f"→ {len(ok)} Zeilen an {QUEUE} angehängt")


if __name__ == "__main__":
    main()
