#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ohrclip_titel_0612.py — «Ohrclip» im Titel nur noch dort, wo das Foto KEINEN Huggie und KEIN Leverback zeigt
(06.12.2026, Landeseiten-QA Entscheid 7 / B25 Stufe 2, Betreiber-Standard «Ja»; Auftrag `dropship/alle-aufgaben-0612/auftraege/qa_e7_ohrclip_titel.json`).

BEFUND: Sechs aktive Schmuck-Produkte trugen «Ohrclip» im Titel (CJ-Titel «Ear Clip»). Jedes Hauptfoto UND jedes Nebenbild wurde am 06.12. einzeln angesehen:
  · Ohrclips Set im Vintage-Stil          → dicke Huggie-Creolen mit Scharnier, zwei Fotos am Ohr: Reifen durch das Ohrloch. Der Text versprach «ohne Ohrlöcher» (falsch).
  · Wasser-Tropfen Ohrclips               → tropfenförmige Huggie-Creolen mit Klappverschluss, am Ohrläppchen getragen.
  · Blumen-Ohrclip · Damen                → kleine Huggie-Creole mit Blumen-Anhänger, Foto am Ohr: Reifen durch das Ohrloch.
  · Ohrclips mit bunten Zirkonia-Steinen  → Ohrhänger mit Klapp-Brisur (Leverback), alle 13 Fotos.
  · Moissanit Ohrclips mit gedrehtem Design → gedrehte Huggie-Creolen mit Scharnier (und Stecker-Variante), zwei Fotos am Ohr.
  · Schmetterling Ohrclip & Ohrhaken      → Ear-Cuff/Ear-Climber (Schmetterlinge am Ohrrand, kein Huggie, kein Leverback) → Titel und Text bleiben UNVERÄNDERT.

WAS ES TUT (je Produkt, nur wenn alle Schutzbedingungen halten):
  1. Titel: «Ohrclip(s)» → Creolen/Huggie-Creolen/Ohrhänger (Wort «Creolen» bzw. «Ohrhänger» bleibt im Titel, damit die Kategorie-Erkennung
     `kategorie_fein.py`/`titelprobe_fein.py` weiter «Earrings» findet). Der Handle (URL) bleibt unverändert.
  2. Beschreibung beginnt mit der Klarstellung «Ein Artikel mit der Bezeichnung Ohrclip ist nicht automatisch ohne Ohrloch tragbar, den Verschluss siehst du auf den
     Bildern.» (+ ein Satz, was es ist); das Wort «Ohrclip(s)» im Fliesstext folgt dem neuen Titel; Aussagen «ohne Ohrlöcher / keine Ohrlöcher erforderlich» werden
     umgedreht (sie widersprachen den Fotos). Fuss (Sorglos-Kasten, Cross-Sell, Marker `ls-var-v1`/`ls-xsell-v1`) bleibt unberührt.
  3. SEO-Titel und -Beschreibung folgen dem neuen Titel (dasselbe Wort, sonst steht «Ohrclips» weiter im Browser-Tab und in Google).
Nicht angefasst: Preis, Varianten, Bilder (auch deren Alt-Texte), Tags, Kollektionen, Kanäle, Theme. Keine FR-Übersetzung vorhanden (gemessen 06.12.: 0).

  python3 automation/ohrclip_titel_0612.py                 # Trockenlauf: zeigt je Produkt Alt → Neu, schreibt nichts
  SCHARF=1 python3 automation/ohrclip_titel_0612.py        # sichert (vorher.json, nie überschreiben), schreibt unter dem Text-Schloss, liest zurück
  SCHARF=1 python3 automation/ohrclip_titel_0612.py --zurueck   # stellt aus dem Ledger wieder her, aber nur, wo das Produkt noch genau so steht wie von uns geschrieben
  python3 automation/ohrclip_titel_0612.py --selbsttest    # Köder müssen ausschlagen (offline)
"""
import copy
import fcntl
import json
import os
import re
import signal
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
ORDNER = os.path.join(REPO, "dropship", "alle-aufgaben-0612", "qa_e7_ohrclip_titel")
VORHER = os.path.join(ORDNER, "vorher.json")
LEDGER = os.path.join(ORDNER, "ledger.jsonl")
SCHLOSS = "/tmp/lock_produkttext.lock"          # EIN Schloss für alle Schreiber auf descriptionHtml (03.09.2026)
MARKER = "<!-- ls-var-v1 -->"
KLARSTELLUNG = "Ein Artikel mit der Bezeichnung Ohrclip ist nicht automatisch ohne Ohrloch tragbar, den Verschluss siehst du auf den Bildern."
TITEL_MAX = 70
KATEGORIE_WORT = re.compile(r"creole|ohrh[äa]nger|ohrring", re.I)   # damit kategorie_fein / titelprobe_fein «Earrings» weiter erkennen

# Je Produkt: Handle (Anker, IDs kommen aus der Antwort), alter und neuer Titel, Ersatz-Satz für die Einleitung, Text-Ersetzungen
# (jede Fundstelle MUSS genau 1x vorkommen) und die SEO-Wörter (alt → neu, je Feld genau 1x).
SPEC = [
    dict(handle="ohrclips-set-im-vintage-stil-609600",
         titel_alt="Ohrclips Set im Vintage-Stil", titel_neu="Huggie-Creolen Set im Vintage-Stil",
         extra="Diese Huggie-Creolen trägst du durch das Ohrloch.",
         text=[("Dieses stilvolle Ohrclips-Set ist die perfekte Ergänzung für jedes Outfit und bietet eine attraktive Alternative zu herkömmlichen Ohrringen. "
                "Das Set enthält zwei Paar Ohrclips, die ohne Ohrlöcher getragen werden können.",
                "Dieses stilvolle Huggie-Set ist die perfekte Ergänzung für jedes Outfit. "
                "Das Set enthält zwei Paar Huggie-Creolen, die durch das Ohrloch getragen werden."),
               ("<li>Set mit zwei Paar Ohrclips (Silber und Gold)</li>", "<li>Set mit zwei Paar Huggie-Creolen (Silber und Gold)</li>"),
               ("<li>Keine Ohrlöcher erforderlich</li>", "<li>Für Ohrlöcher (nicht zum Anklemmen)</li>")],
         seo=("Ohrclips Set im Vintage-Stil", "Huggie-Creolen Set im Vintage-Stil")),
    dict(handle="wasser-tropfen-ohrclips-hochwertige-ohrringe-620200",
         titel_alt="Wasser-Tropfen Ohrclips – Hochwertige Ohrringe", titel_neu="Wasser-Tropfen Huggie-Creolen – Hochwertige Ohrringe",
         extra="Diese Huggie-Creolen trägst du durch das Ohrloch.",
         text=[("Diese eleganten Ohrclips im europäischen und amerikanischen Stil", "Diese eleganten Huggie-Creolen im europäischen und amerikanischen Stil"),
               ("Ein Paar dieser hochwertigen Ohrclips wird in der Verpackung geliefert.", "Ein Paar dieser hochwertigen Huggie-Creolen wird in der Verpackung geliefert.")],
         seo=("Wasser-Tropfen Ohrclips", "Wasser-Tropfen Huggie-Creolen")),
    dict(handle="blumen-ohrclip-629200",
         titel_alt="Blumen-Ohrclip · Damen", titel_neu="Blumen-Ohrhänger · Damen",
         extra="Diesen Ohrhänger mit Huggie-Creole trägst du durch das Ohrloch.",
         text=[("Dieser Ohrclip ist aus Edelstahl gefertigt", "Dieser Ohrhänger ist aus Edelstahl gefertigt"),
               ("Der Ohrclip ist ideal für Frauen", "Der Ohrhänger ist ideal für Frauen")],
         seo=("Blumen-Ohrclip – Damen", "Blumen-Ohrhänger – Damen")),
    dict(handle="ohrclips-mit-bunten-zirkonia-steinen-604800",
         titel_alt="Ohrclips mit bunten Zirkonia-Steinen", titel_neu="Ohrhänger mit bunten Zirkonia-Steinen",
         extra="Diese Ohrhänger mit Klappverschluss (Leverback) trägst du durch das Ohrloch.",
         text=[("Diese stilvollen Ohrclips für Damen präsentieren sich", "Diese stilvollen Ohrhänger für Damen präsentieren sich"),
               ("diese Ohrclips eine ausgezeichnete Wahl", "diese Ohrhänger eine ausgezeichnete Wahl")],
         seo=("Ohrclips mit bunten Zirkonia-Steinen", "Ohrhänger mit bunten Zirkonia-Steinen")),
    dict(handle="moissanit-ohrclips-mit-gedrehtem-design-624600",
         titel_alt="Moissanit Ohrclips mit gedrehtem Design", titel_neu="Moissanit Huggie-Creolen mit gedrehtem Design",
         extra="Diese Huggie-Creolen trägst du durch das Ohrloch.",
         text=[("mit diesen eleganten Ohrclips", "mit diesen eleganten Huggie-Creolen"),
               ("Die Ohrclips sind aus Kupfer gefertigt", "Die Huggie-Creolen sind aus Kupfer gefertigt")],
         seo=("Moissanit Ohrclips mit gedrehtem Design", "Moissanit Huggie-Creolen mit gedrehtem Design")),
]
# Geprüft, aber bewusst NICHT geändert (Foto = Ear-Cuff/Ear-Climber, kein Huggie, kein Leverback).
UNVERAENDERT = {
    "schmetterling-ohrclip-ohrhaken-486336":
        "Fotos zeigen Ear-Cuffs/Ear-Climber (Schmetterlinge am Ohrrand, Draht über dem Ohr), weder Huggie noch Leverback — Titel und Text bleiben",
}

Q_LIVE = ('query($q:String!){ products(first:5, query:$q){ nodes{ id handle title status descriptionHtml seo{ title description } '
          'tags translations(locale:"fr"){ key outdated } } } }')
Q_SUCHE = 'query($q:String!){ products(first:6, query:$q){ nodes{ id handle title status } } }'
Q_NODES = 'query($i:[ID!]!){ nodes(ids:$i){ ... on Product{ id handle title descriptionHtml seo{ title description } } } }'
M_U = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id } userErrors{ field message } } }'


def ersetze_einmal(text, alt, neu):
    """Ersetzt `alt` durch `neu`, aber nur, wenn `alt` GENAU 1x vorkommt. Sonst ValueError (nichts wird geraten)."""
    n = text.count(alt)
    if n != 1:
        raise ValueError(f"Fundstelle {alt[:48]!r} kommt {n}x vor (erwartet 1)")
    return text.replace(alt, neu)


def einleitung_html(spec):
    return f"<p><strong>Wichtig:</strong> {KLARSTELLUNG} {spec['extra']}</p>"


def einsetzen(text, absatz):
    """Setzt den Absatz an den ANFANG der Beschreibung — hinter den Marker `ls-var-v1`, falls einer dasteht (er bleibt vorn)."""
    if text.startswith(MARKER):
        return MARKER + absatz + text[len(MARKER):]
    return absatz + text


def plan_produkt(live, spec):
    """Reine Planung (ohne Netz). live = {handle, title, descriptionHtml, seo{title,description}}.
    → ("aenderung", {title, descriptionHtml, seo{title,description}}) | ("schon_neu", None) | ("abbruch", Grund)."""
    if live.get("handle") != spec["handle"]:
        return "abbruch", f"Handle {live.get('handle')!r} ≠ {spec['handle']!r}"
    if live.get("title") == spec["titel_neu"] and KLARSTELLUNG in (live.get("descriptionHtml") or ""):
        return "schon_neu", None
    if live.get("title") != spec["titel_alt"]:
        return "abbruch", f"Titel weicht ab: {live.get('title')!r} (erwartet {spec['titel_alt']!r})"
    neu_t = spec["titel_neu"]
    if len(neu_t) > TITEL_MAX:
        return "abbruch", f"neuer Titel {len(neu_t)} Zeichen (> {TITEL_MAX})"
    if re.search(r"ohr-?clip", neu_t, re.I) or not KATEGORIE_WORT.search(neu_t):
        return "abbruch", "neuer Titel trägt noch «Ohrclip» oder kein Creolen/Ohrhänger/Ohrring-Wort"
    text = live.get("descriptionHtml") or ""
    try:
        for alt, neu in spec["text"]:
            text = ersetze_einmal(text, alt, neu)
        text = einsetzen(text, einleitung_html(spec))
        seo = live.get("seo") or {}
        sa, sn = spec["seo"]
        seo_t = ersetze_einmal(seo.get("title") or "", sa, sn)
        seo_d = ersetze_einmal(seo.get("description") or "", sa, sn)
    except ValueError as e:
        return "abbruch", str(e)
    rest = len(re.findall(r"ohr-?clip", text, re.I))
    if rest != 1:                      # genau der Klarstellungssatz darf das Wort noch tragen (fängt auch «Klarstellung steht schon im Text, Titel aber alt»: dann wären es 2x)
        return "abbruch", f"nach dem Umbau steht «Ohrclip» noch {rest}x im Text (erwartet 1 = Klarstellung)"
    if re.search(r"ohne ohrl(?:ö|oe)cher|keine ohrl(?:ö|oe)cher erforderlich|ohne ohrloch getragen werden", text, re.I):
        return "abbruch", "der Text behauptet weiter «ohne Ohrloch» (widerspricht dem Foto)"
    if len(text) > len(live.get("descriptionHtml") or "") + 1200:
        return "abbruch", "neuer Text unplausibel viel länger"
    return "aenderung", {"title": neu_t, "descriptionHtml": text, "seo": {"title": seo_t, "description": seo_d}}


def rueck_plan(live, zeile):
    """Rückweg nur, wenn das Produkt noch GENAU so steht, wie wir es geschrieben haben. → ("zurueck", vor) | ("abbruch", Grund)."""
    nach, vor = zeile["nach"], zeile["vor"]
    cur = {"title": live.get("title"), "descriptionHtml": live.get("descriptionHtml"), "seo": {"title": (live.get("seo") or {}).get("title"),
                                                                                              "description": (live.get("seo") or {}).get("description")}}
    if cur != nach:
        return "abbruch", "Produkt wurde seit unserem Schreiben geändert — nicht überschrieben"
    return "zurueck", vor


# ---------------------------------------------------------------------------------------------------------- Netz-Teil

def live_holen(gql, handle):
    d = gql(Q_LIVE, {"q": f"handle:{handle}"})["products"]["nodes"]
    treffer = [p for p in d if p["handle"] == handle]
    return treffer[0] if len(treffer) == 1 else None


def titel_eindeutig(gql, titel, handle):
    """Genau EIN Produkt (egal welcher Status) trägt diesen Titel exakt, und es ist das erwartete."""
    r = gql(Q_SUCHE, {"q": f'title:"{titel}"'})["products"]["nodes"]
    gleich = [p for p in r if p["title"] == titel]
    return len(gleich) == 1 and gleich[0]["handle"] == handle, [(p["handle"], p["status"]) for p in gleich]


def sicherung(gql, lives):
    """vorher.json schreiben — NIE überschreiben."""
    if os.path.exists(VORHER):
        return False
    os.makedirs(ORDNER, exist_ok=True)
    daten = {"stand": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
             "hinweis": "Rohstand VOR dem Schreiben (Titel, Beschreibung, SEO, Tags). Bilder liegen nicht im Repo.",
             "produkte": lives}
    tmp = VORHER + ".teil"
    json.dump(daten, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, VORHER)
    return True


class SchlossBelegt(Exception):
    pass


def schloss_nehmen(sekunden=240):
    f = open(SCHLOSS, "a")

    def _alarm(*_):
        raise SchlossBelegt(f"Text-Schloss {SCHLOSS} {sekunden} s belegt")
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(sekunden)
    try:
        fcntl.flock(f, fcntl.LOCK_EX)
    finally:
        signal.alarm(0)
    return f


def vergleiche(nodes, erwartet):
    """Reiner Vergleich (ohne Netz): nodes = {id: Antwort-Knoten}, erwartet = {id: {title, descriptionHtml, seo}} → Liste der Abweichungen."""
    ab = []
    for i, soll in erwartet.items():
        n = nodes.get(i)
        if not n:
            ab.append((i, "fehlt"))
            continue
        for k in ("title", "descriptionHtml"):
            if n[k] != soll[k]:
                ab.append((n["handle"], k))
        for k in ("title", "description"):
            if (n["seo"] or {}).get(k) != soll["seo"][k]:
                ab.append((n["handle"], "seo." + k))
    return ab


def zurueckgelesen(gql, erwartet):
    """erwartet = {id: {title, descriptionHtml, seo}} → (ok, Abweichungen). Liest frisch per nodes(ids:), bis zu 3 Versuche."""
    ab = []
    for versuch in range(3):
        nodes = {n["id"]: n for n in gql(Q_NODES, {"i": list(erwartet)})["nodes"] if n}
        ab = vergleiche(nodes, erwartet)
        if not ab:
            return True, []
        time.sleep(2)
    return False, ab


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql          # Retry + Drossel + Eimer-Nachlauf (eimer_etikette)
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    rc = 0
    if rueck:
        zeilen = [json.loads(z) for z in open(LEDGER, encoding="utf-8") if z.strip()] if os.path.exists(LEDGER) else []
        zeilen = [z for z in zeilen if z.get("art") == "geschrieben"]
        letzte = {}
        for z in zeilen:
            letzte[z["id"]] = z
        erwartet = {}
        lock = schloss_nehmen() if scharf else None
        for i, z in letzte.items():
            live = live_holen(gql, z["handle"])
            if not live:
                print(f"{z['handle']}: nicht gefunden — übersprungen")
                rc = rc or 3
                continue
            st, vor = rueck_plan(live, z)
            print(f"{z['handle'][:52]:52} {st}" + ("" if st == "zurueck" else f" — {vor}") + ("" if scharf or st != "zurueck" else "  (TROCKEN)"))
            if st != "zurueck":
                rc = rc or 3
                continue
            if scharf:
                r = gql(M_U, {"p": {"id": i, "title": vor["title"], "descriptionHtml": vor["descriptionHtml"], "seo": vor["seo"]}})["productUpdate"]
                if r["userErrors"]:
                    print("  FEHLER", r["userErrors"])
                    rc = rc or 2
                    continue
                erwartet[i] = vor
                with open(LEDGER, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "art": "zurueckgesetzt", "id": i, "handle": z["handle"]}, ensure_ascii=False) + "\n")
        if erwartet:
            ok, ab = zurueckgelesen(gql, erwartet)
            print(("RÜCKGELESEN ✓ " if ok else f"⚠️ RÜCKLESEN ABWEICHUNG {ab} ") + f"{len(erwartet)} Produkte")
            rc = rc or (0 if ok else 2)
        if lock:
            lock.close()
        return rc

    lives, plaene = {}, {}
    for spec in SPEC:
        live = live_holen(gql, spec["handle"])
        if not live:
            print(f"{spec['handle']}: Produkt nicht gefunden — übersprungen")
            rc = rc or 3
            continue
        lives[spec["handle"]] = live
        eind, wer = titel_eindeutig(gql, spec["titel_alt"], spec["handle"])
        st, daten = plan_produkt(live, spec)
        if st == "aenderung" and not eind:
            st, daten = "abbruch", f"Titel «{spec['titel_alt']}» nicht eindeutig bei genau diesem Produkt: {wer}"
        if live.get("translations"):
            print(f"  Hinweis: {len(live['translations'])} FR-Felder vorhanden — nach dem Schreiben auf outdated prüfen")
        print(f"{spec['handle'][:52]:52} [{live['status']}] {st}" + ("" if st != "abbruch" else f" — {daten}"))
        if st == "aenderung":
            print(f"    Titel: {live['title']!r} → {daten['title']!r}")
            print(f"    SEO:   {daten['seo']['title']!r}")
            plaene[spec["handle"]] = (live, daten)
        elif st == "abbruch":
            rc = rc or 3
    for h, grund in UNVERAENDERT.items():
        print(f"{h[:52]:52} unverändert — {grund[:90]}")
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt" + (f" ({len(plaene)} Produkte)" if plaene else ""))
        return rc
    if not plaene:
        print("nichts zu schreiben")
        return rc
    neu_gesichert = sicherung(gql, {h: lives[h] for h in lives})
    print("Sicherung vorher.json " + ("geschrieben" if neu_gesichert else "bestand schon (nicht überschrieben)"))
    lock = schloss_nehmen()
    erwartet = {}
    try:
        for h, (live, daten) in plaene.items():
            # unmittelbar vor dem Schreiben frisch lesen — hat sich seit der Planung etwas geändert, wird NICHT geschrieben
            jetzt = live_holen(gql, h)
            if not jetzt or jetzt["descriptionHtml"] != live["descriptionHtml"] or jetzt["title"] != live["title"]:
                print(f"{h}: hat sich seit der Planung geändert — übersprungen")
                rc = rc or 3
                continue
            r = gql(M_U, {"p": {"id": live["id"], "title": daten["title"], "descriptionHtml": daten["descriptionHtml"], "seo": daten["seo"]}})["productUpdate"]
            if r["userErrors"]:
                print(f"{h}: FEHLER {r['userErrors']}")
                rc = rc or 2
                continue
            erwartet[live["id"]] = daten
            vor = {"title": live["title"], "descriptionHtml": live["descriptionHtml"], "seo": {"title": live["seo"]["title"], "description": live["seo"]["description"]}}
            with open(LEDGER, "a", encoding="utf-8") as f:
                f.write(json.dumps({"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "art": "geschrieben", "id": live["id"], "handle": h,
                                    "vor": vor, "nach": daten}, ensure_ascii=False) + "\n")
            print(f"{h}: geschrieben")
    finally:
        lock.close()
    if erwartet:
        ok, ab = zurueckgelesen(gql, erwartet)
        print(("RÜCKGELESEN ✓ " if ok else f"⚠️ RÜCKLESEN ABWEICHUNG {ab} ") + f"{len(erwartet)} Produkte per nodes(ids:)")
        rc = rc or (0 if ok else 2)
    return rc


# ------------------------------------------------------------------------------------------------------- Selbsttest

def _fixture():
    """Synthetisches Produkt in der Form von «Ohrclips Set im Vintage-Stil» (Marker, Liste, Fuss)."""
    spec = SPEC[0]
    text = (MARKER + "<p>Dieses stilvolle Ohrclips-Set ist die perfekte Ergänzung für jedes Outfit und bietet eine attraktive Alternative zu herkömmlichen Ohrringen. "
            "Das Set enthält zwei Paar Ohrclips, die ohne Ohrlöcher getragen werden können. Ein Paar ist in Silber, das andere in Gold.</p><h3>Das zeichnet es aus</h3><ul>\n"
            "<li>Set mit zwei Paar Ohrclips (Silber und Gold)</li>\n<li>Vintage-Stil</li>\n<li>Keine Ohrlöcher erforderlich</li>\n</ul>\n"
            '<div style="background:#f7faf7">Sorglos</div><!-- ls-xsell-v1 --><p>mehr</p>')
    live = {"handle": spec["handle"], "title": spec["titel_alt"], "descriptionHtml": text,
            "seo": {"title": "Ohrclips Set im Vintage-Stil | LuxeStyle CH", "description": "Ohrclips Set im Vintage-Stil – bei LuxeStyle Schweiz. Gratis-Versand ab CHF 50."}}
    return spec, live


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:110]!r} ≠ {str(soll)[:110]!r}")

    spec, live = _fixture()
    st, d = plan_produkt(live, spec)
    gleich("Planung: Änderung", st, "aenderung")
    t = d["descriptionHtml"] if st == "aenderung" else ""
    gleich("Titel neu", d["title"] if st == "aenderung" else None, "Huggie-Creolen Set im Vintage-Stil")
    gleich("Marker bleibt ganz vorn", t.startswith(MARKER + "<p><strong>Wichtig:</strong> " + KLARSTELLUNG), True)
    gleich("Klarstellung steht genau 1x", t.count(KLARSTELLUNG), 1)
    gleich("«Ohrclip» steht genau 1x (= Klarstellung)", len(re.findall(r"ohr-?clip", t, re.I)), 1)
    gleich("falsche Aussage «ohne Ohrlöcher» ist weg", bool(re.search(r"ohne Ohrlöcher|Keine Ohrlöcher erforderlich", t)), False)
    gleich("Fuss (Sorglos-Kasten, Cross-Sell, Marker) unverändert", t.endswith('<div style="background:#f7faf7">Sorglos</div><!-- ls-xsell-v1 --><p>mehr</p>'), True)
    gleich("SEO-Titel folgt", d["seo"]["title"] if st == "aenderung" else None, "Huggie-Creolen Set im Vintage-Stil | LuxeStyle CH")
    gleich("SEO-Beschreibung folgt", (d["seo"]["description"] if st == "aenderung" else "")[:40], "Huggie-Creolen Set im Vintage-Stil – bei")
    # Idempotenz: auf das Ergebnis angewendet → «schon neu»
    live2 = copy.deepcopy(live)
    live2.update(title=d["title"], descriptionHtml=d["descriptionHtml"], seo=d["seo"])
    gleich("zweiter Lauf ändert nichts", plan_produkt(live2, spec)[0], "schon_neu")
    # Köder (müssen ABBRUCH geben)
    k = copy.deepcopy(live); k["descriptionHtml"] = k["descriptionHtml"].replace("<li>Vintage-Stil</li>", "<li>Vintage-Stil</li>\n<li>Set mit zwei Paar Ohrclips (Silber und Gold)</li>")
    gleich("Köder: Fundstelle 2x → Abbruch", plan_produkt(k, spec)[0], "abbruch")
    k = copy.deepcopy(live); k["descriptionHtml"] = k["descriptionHtml"].replace("<li>Keine Ohrlöcher erforderlich</li>", "")
    gleich("Köder: Fundstelle fehlt → Abbruch", plan_produkt(k, spec)[0], "abbruch")
    k = copy.deepcopy(live); k["title"] = "Ohrclips Set im Vintage-Stil XL"
    gleich("Köder: Titel weicht ab → Abbruch", plan_produkt(k, spec)[0], "abbruch")
    k = copy.deepcopy(live); k["descriptionHtml"] = k["descriptionHtml"].replace("<p>mehr</p>", "<p>Alle Ohrclips im Shop.</p>")
    gleich("Köder: drittes «Ohrclip» im Text → Abbruch", plan_produkt(k, spec)[0], "abbruch")
    k = copy.deepcopy(live); k["handle"] = "anderes-produkt-123456"
    gleich("Köder: falscher Handle → Abbruch", plan_produkt(k, spec)[0], "abbruch")
    k = copy.deepcopy(live); k["seo"] = {"title": "Etwas anderes | LuxeStyle CH", "description": live["seo"]["description"]}
    gleich("Köder: SEO-Titel ohne das Wort → Abbruch", plan_produkt(k, spec)[0], "abbruch")
    k = copy.deepcopy(live); k["seo"] = {"title": live["seo"]["title"], "description": "Etwas ganz anderes. Gratis-Versand ab CHF 50."}
    gleich("Köder: SEO-Beschreibung ohne das Wort → Abbruch", plan_produkt(k, spec)[0], "abbruch")
    k = copy.deepcopy(live); k["seo"] = {"title": live["seo"]["title"], "description": live["seo"]["description"] + " Ohrclips Set im Vintage-Stil"}
    gleich("Köder: SEO-Wort 2x → Abbruch", plan_produkt(k, spec)[0], "abbruch")
    k = copy.deepcopy(live); k["descriptionHtml"] = k["descriptionHtml"].replace("Keine Ohrlöcher erforderlich", "Keine Ohrlöcher erforderlich</li>\n<li>ohne Ohrlöcher tragbar")
    gleich("Köder: Behauptung «ohne Ohrlöcher» bleibt → Abbruch", plan_produkt(k, spec)[0], "abbruch")
    k = copy.deepcopy(live); k["descriptionHtml"] = KLARSTELLUNG + k["descriptionHtml"]
    gleich("Köder: Klarstellung steht schon, Titel alt → Abbruch", plan_produkt(k, spec)[0], "abbruch")
    s2 = dict(spec, titel_neu="Huggie-Creolen Set im Vintage-Stil " + "x" * 40)
    gleich("Köder: Titel über 70 Zeichen → Abbruch", plan_produkt(live, s2)[0], "abbruch")
    s3 = dict(spec, titel_neu="Ohrclips Set im Vintage-Stil Creolen")
    gleich("Köder: neuer Titel trägt noch «Ohrclips» → Abbruch", plan_produkt(live, s3)[0], "abbruch")
    s4 = dict(spec, titel_neu="Set im Vintage-Stil")
    gleich("Köder: neuer Titel ohne Ohrring-Wort → Abbruch", plan_produkt(live, s4)[0], "abbruch")
    s5 = dict(spec, extra="Diese Huggie-Creolen trägst du durch das Ohrloch. " + "Lorem ipsum dolor sit amet. " * 60)
    gleich("Köder: Einleitung unplausibel lang → Abbruch", plan_produkt(live, s5)[0], "abbruch")
    # Rückweg
    z = {"vor": {"title": live["title"], "descriptionHtml": live["descriptionHtml"], "seo": live["seo"]},
         "nach": {"title": d["title"], "descriptionHtml": d["descriptionHtml"], "seo": d["seo"]}}
    gleich("Rückweg: unverändert nach uns → zurück", rueck_plan(live2, z)[0], "zurueck")
    live3 = copy.deepcopy(live2); live3["descriptionHtml"] += "<p>fremd</p>"
    gleich("Köder: Rückweg bei fremder Änderung → Abbruch", rueck_plan(live3, z)[0], "abbruch")
    # Rücklesen: reiner Vergleich (Köder müssen ausschlagen)
    soll = {"gid://x/1": {"title": "T", "descriptionHtml": "<p>D</p>", "seo": {"title": "ST", "description": "SD"}}}
    node = {"id": "gid://x/1", "handle": "h", "title": "T", "descriptionHtml": "<p>D</p>", "seo": {"title": "ST", "description": "SD"}}
    gleich("Rücklesen: alles gleich → keine Abweichung", vergleiche({"gid://x/1": node}, soll), [])
    gleich("Köder Rücklesen: Titel anders", vergleiche({"gid://x/1": dict(node, title="X")}, soll), [("h", "title")])
    gleich("Köder Rücklesen: Beschreibung anders", vergleiche({"gid://x/1": dict(node, descriptionHtml="<p>X</p>")}, soll), [("h", "descriptionHtml")])
    gleich("Köder Rücklesen: SEO-Titel anders", vergleiche({"gid://x/1": dict(node, seo={"title": "X", "description": "SD"})}, soll), [("h", "seo.title")])
    gleich("Köder Rücklesen: SEO-Beschreibung anders", vergleiche({"gid://x/1": dict(node, seo={"title": "ST", "description": "X"})}, soll), [("h", "seo.description")])
    gleich("Köder Rücklesen: Produkt fehlt", vergleiche({}, soll), [("gid://x/1", "fehlt")])
    # Text-Schloss: frei → bekommt es; von anderem Halter belegt → SchlossBelegt nach der Frist (statt ewig zu hängen)
    import tempfile
    global VORHER, ORDNER, SCHLOSS
    alt_s = SCHLOSS
    with tempfile.TemporaryDirectory(prefix="ohrclip_l_") as tmp:
        SCHLOSS = os.path.join(tmp, "lock")
        frei = schloss_nehmen(1)
        gleich("Schloss: frei → bekommen", frei.closed, False)
        frei.close()
        halter = open(SCHLOSS, "a")
        fcntl.flock(halter, fcntl.LOCK_EX)
        try:
            schloss_nehmen(1)
            belegt = "kein Fehler"
        except SchlossBelegt:
            belegt = "SchlossBelegt"
        gleich("Köder Schloss: belegt → SchlossBelegt statt Hängen", belegt, "SchlossBelegt")
        halter.close()
    SCHLOSS = alt_s
    # Sicherung überschreibt nie
    alt_v, alt_o = VORHER, ORDNER
    with tempfile.TemporaryDirectory(prefix="ohrclip_t_") as tmp:
        ORDNER, VORHER = tmp, os.path.join(tmp, "vorher.json")
        gleich("Sicherung: erste schreibt", sicherung(None, {"a": 1}), True)
        gleich("Sicherung: zweite überschreibt NICHT", (sicherung(None, {"a": 2}), json.load(open(VORHER))["produkte"]), (False, {"a": 1}))
    VORHER, ORDNER = alt_v, alt_o
    # Datenvertrag der SPEC
    gleich("Handles eindeutig", len({s["handle"] for s in SPEC}), len(SPEC))
    gleich("alte Titel eindeutig", len({s["titel_alt"] for s in SPEC}), len(SPEC))
    gleich("alt ≠ neu", [s["handle"] for s in SPEC if s["titel_alt"] == s["titel_neu"]], [])
    gleich("neue Titel ≤ 70 Zeichen", [s["titel_neu"] for s in SPEC if len(s["titel_neu"]) > TITEL_MAX], [])
    gleich("kein neuer Titel trägt «Ohrclip»", [s["titel_neu"] for s in SPEC if re.search(r"ohr-?clip", s["titel_neu"], re.I)], [])
    gleich("jeder neue Titel trägt Creolen/Ohrhänger/Ohrring", [s["titel_neu"] for s in SPEC if not KATEGORIE_WORT.search(s["titel_neu"])], [])
    gleich("Schmetterling-Ear-Cuff ist NICHT in der SPEC", [s["handle"] for s in SPEC if "schmetterling" in s["handle"]], [])
    gleich("Schmetterling steht unter UNVERAENDERT", list(UNVERAENDERT), ["schmetterling-ohrclip-ohrhaken-486336"])
    gleich("Klarstellung wörtlich aus dem Auftrag", KLARSTELLUNG, "Ein Artikel mit der Bezeichnung Ohrclip ist nicht automatisch ohne Ohrloch tragbar, den Verschluss siehst du auf den Bildern.")
    gleich("jede Einleitung nennt das Ohrloch", [s["handle"] for s in SPEC if "Ohrloch" not in s["extra"]], [])
    gleich("kein neuer Text-Ersatz verspricht «ohne Ohrloch»", [s["handle"] for s in SPEC for _, nn in s["text"] if re.search(r"ohne Ohrl|keine Ohrl", nn, re.I)], [])
    gleich("kein Heil-/Gesundheitswort in Titel oder Einleitung", [s["handle"] for s in SPEC if re.search(r"heil|therap|schmerz|linder|medizin", s["titel_neu"] + s["extra"], re.I)], [])
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
