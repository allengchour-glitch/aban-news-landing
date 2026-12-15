#!/usr/bin/env python3
"""menue_unterkat_ordnen.py — Menü-Unterpunkte nach Relevanz ordnen und vorhandene Fachkollektionen als 3. Ebene einhängen (22.10.2026).

ANLASS (Betreiber-Screenshot der App «Elektronik & Technik», 22.10.): «so viele Produkte — kann man besser filtern oder Unterkategorien
erstellen?». GEMESSEN: Die App-Chips sind die Menü-Unterpunkte; unter «Technik & Gaming» standen «Lifestyle & Trends» (2'641 Produkte)
und «Elektronik-Kleinteile» vor den starken Gruppen, und 20+ fertige Fachkollektionen (Powerbanks 347, Lautsprecher 236, Mikrofone 286,
Tastaturen & Mäuse 296, Controller 216, Drohnen & FPV 305 …) hatten KEINEN Menüplatz — sie existierten nur für die Suche.

STAND 06.12.2026: Das Menü wurde 03.–06.12. neu gebaut (Hauptpunkte «Uhren», «Elektronik», «Gaming & Gadgets», «Auto & Motorrad» statt «Schmuck & Uhren» /
«Technik & Gaming»). Der PLAN trägt deshalb nur noch die vier Hauptpunkte mit Lücken (UNTERKATEGORIEN-ABDECKUNG.md: Uhren 38 %, Elektronik 27 %, Gaming 32 %,
Auto 27 % ohne Unterkollektion); die Einträge vom 22.10. (Beauty, Herren, Kinder & Haustier, Sport & Party) trafen das heutige Menü nicht mehr und hätten Beauty/Herren/
Sport ungefragt umgebaut — entfernt (sie stehen in der Git-Historie). Neue Einträge sind vom Typ COLLECTION mit resourceId (wie 513 von 526 Einträgen der 3. Ebene).
Einzelne Hauptpunkte: NUR="Uhren,Elektronik" (Komma-getrennt, Titel wie im Menü).
Schreib-Schutz: Das Menü wird unmittelbar vor dem Schreiben noch einmal gelesen; hat es sich seit dem Planen verändert (anderer Schreiber), bricht der Lauf ab (Exit 3),
statt dessen Änderung zu überschreiben — menuUpdate ersetzt den ganzen Baum.

Je Menüpunkt (Titel) im PLAN:
  reihenfolge  Handles in Sollreihenfolge; nicht genannte Unterpunkte folgen danach in alter Reihenfolge
  einhaengen   (Titel, Handle, Eltern-Handle): neuer Eintrag UNTER dem Eltern-Unterpunkt (3. Ebene) bzw. Eltern-Handle = None → 2. Ebene am Ende

Bedingungen je neuem Eintrag (sonst übersprungen und gemeldet, nichts wird veröffentlicht): ≥ MIN_AKTIV aktive Produkte, veröffentlicht im
Onlineshop UND im Headless-Kanal (sonst Link ins Leere bzw. «Kategorie nicht gefunden» in der App), noch nicht im Menü.

  python3 automation/menue_unterkat_ordnen.py              # DRY: zeigt Reihenfolge und Neuzugänge
  SCHARF=1 python3 automation/menue_unterkat_ordnen.py     # Sicherung nach dropship/, menuUpdate, Rücklesen (verlorene IDs, Reihenfolge)
  python3 automation/menue_unterkat_ordnen.py --selbsttest
  python3 automation/menue_unterkat_ordnen.py --zurueck DATEI   # Menü aus einer Sicherung wiederherstellen
"""
import json
import os
import sys
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
SCHARF = os.environ.get("SCHARF") == "1"
MIN_AKTIV = int(os.environ.get("MIN_AKTIV", "30"))
ONLINESHOP = "gid://shopify/Publication/301970915713"
HEADLESS = "gid://shopify/Publication/391626359175"

PLAN = {
    # Elektronik: PC-Zubehör unter «PC & Computer», Haushalts-/Klimageräte unter «Smart Home & smarte Gadgets» (Doppelplatz mit «Wohnen & Garten» ist gewollt:
    # dieselben Produkte tragen das Tag `elektronik`, standen aber in keinem Elektronik-Chip). Nur Kollektionen ≥ 30 aktiv, im Onlineshop UND Headless veröffentlicht.
    "Elektronik": {
        "reihenfolge": [],
        "einhaengen": [
            ("PC-Komponenten & Speicher", "pc-komponenten", "pc-homeoffice"),
            ("Festplattengehäuse & Docks", "festplattengehaeuse-docks", "pc-homeoffice"),
            ("Ventilatoren & Kühlung", "ventilatoren", "smart-home-gadgets"),
            ("Luftreiniger, Heizlüfter & Entfeuchter", "luftreiniger-klimageraete", "smart-home-gadgets"),
            ("Luftbefeuchter", "luftbefeuchter-raumbefeuchter", "smart-home-gadgets"),
            ("Aroma & Diffuser", "sub-aroma-diffuser", "smart-home-gadgets"),
            ("Staubsauger & Zubehör", "staubsauger-zubehoer", "smart-home-gadgets"),
            ("Schädlingsabwehr & Insektenfallen", "schaedlingsabwehr-insektenschutz", "smart-home-gadgets"),
            ("Wecker", "wecker-radiowecker", "smart-home-gadgets"),
            ("Wanduhren & Tischuhren", "wanduhren-tischuhren", "smart-home-gadgets"),
            ("Nachtlichter & Ambiente-Licht", "nachtlichter-ambiente", "smart-home-gadgets"),
        ],
    },
    # Wohnen & Garten (Messung 14.12.2026: 930 von 3'853 = 24 % ohne Unterkollektion; Lücke stand v. a. in Küche 244 (NICHT als Chip: 2'666 Produkte = zu grob), Party & Deko 188, Geschirr/Tassen): vorhandene Fachkollektionen
    # doppelt einhängen (Doppelplatz gewollt). Nachmessung: unterkat_lauf.sh.
    "Wohnen & Garten": {
        "reihenfolge": [],
        "einhaengen": [
            ("Party & Deko", "party-deko-ch", None),
            ("Keramik & Porzellan", "tassen-kaffeebecher-keramik", None),
        ],
    },
    # Uhren: 1'153 von 2'974 (38 %) ohne Chip — meist unisex-Quarz-/Sport-/Armbanduhren ohne «Herren»/«Damen» im Titel. Vorhandene Fachkollektionen decken davon
    # ~250 (Holzuhren 72, Smartwatch-Armbänder 72, Smartwatches 46, Metallarmbänder 20, Fitness-Tracker 21 …); der grosse Rest braucht NEUE Kollektionen (Sport-, Quarz-,
    # Taschenuhren) — Messdaten vorher/nachher: dropship/alle-aufgaben-0612/unterkategorien_6_hauptkategorien/ (vorher_messung.json, nachher_messung.json).
    "Uhren": {
        "reihenfolge": [],
        "einhaengen": [
            ("Holzuhren", "holzuhren", None),
            ("Quarzuhren", "quarzuhren", None),
            ("Mechanische Uhren", "mechanische-uhren", None),
            ("Sportuhren", "sportuhren", None),
            ("Digitaluhren", "digitaluhren", None),
            ("Taschenuhren", "taschenuhren", None),
            ("Smartwatches", "smartwatches", "smartwatches-wearables"),
            ("Fitness-Tracker", "fitness-tracker-smartbands", "smartwatches-wearables"),
            ("Smartwatch-Armbänder", "uhrenarmbaender-smartwatch", "uhrenarmbaender"),
            ("Für Apple Watch", "armbaender-apple-watch", "uhrenarmbaender"),
            ("Metall- & Edelstahlarmbänder", "armbaender-metall-edelstahl", "uhrenarmbaender"),
            ("Lederarmbänder", "armbaender-leder", "uhrenarmbaender"),
            ("Silikonarmbänder", "armbaender-silikon", "uhrenarmbaender"),
        ],
    },
    # Gaming & Gadgets: 122 von 374 (32 %) ohne Chip, fast alles Gamepads. Die drei Controller-Teilkollektionen hängen unter «Controller & Gamepads»
    # (die Zwillings-Kollektion `gamepads-controller` bleibt draussen: gleicher Name in anderer Wortfolge wäre ein doppelter Chip).
    "Gaming & Gadgets": {
        "reihenfolge": [],
        "einhaengen": [
            ("Kabellos & Bluetooth", "controller-bluetooth-kabellos", "gaming-controller"),
            ("Für Handy & Tablet", "controller-handy-mobile", "gaming-controller"),
            ("Für PS, Xbox, Switch & PC", "controller-konsole-pc", "gaming-controller"),
        ],
    },
    # Auto & Motorrad: keine Fachkollektion mit ≥ 30 aktiven Produkten frei (Lendenkissen 28) — die Zeile bleibt als Wächter: ab 30 hängt der nächste Lauf sie ein.
    "Auto & Motorrad": {
        "reihenfolge": [],
        "einhaengen": [
            ("Lendenkissen & Lordosenstützen", "lendenstuetzen-rueckenkissen", "lenkradbezuege"),
        ],
    },
}


def handle_von(i):
    u = (i.get("url") or "")
    return u.split("/collections/", 1)[1].split("?")[0].strip("/") if "/collections/" in u else None


def neu_ordnen(items, reihenfolge):
    """Sortiert die Geschwister nach `reihenfolge` (Handles); Unbekannte behalten ihre relative Reihenfolge und folgen danach."""
    pos = {h: n for n, h in enumerate(reihenfolge)}
    return sorted(items, key=lambda i: (pos.get(handle_von(i), len(pos)),))


def einhaengen(items, titel, handle, eltern, rid=None):
    """Hängt «titel» unter den Unterpunkt mit Handle `eltern` (3. Ebene, ans Ende der Enkel) bzw. ans Ende von `items`. Gibt True zurück, wenn gesetzt.
    Mit `rid` (Kollektions-GID) wird ein COLLECTION-Eintrag angelegt (wie die meisten Menüpunkte), sonst ein HTTP-Link."""
    eintrag = {"title": titel, "type": "HTTP", "url": f"/collections/{handle}", "items": []}
    if rid:
        eintrag = {"title": titel, "type": "COLLECTION", "resourceId": rid, "url": f"/collections/{handle}", "items": []}
    if eltern is None:
        items.append(eintrag)
        return True
    for i in items:
        if handle_von(i) == eltern:
            i.setdefault("items", []).append(eintrag)
            return True
    return False


def alle_handles(items, acc=None):
    acc = set() if acc is None else acc
    for i in items:
        h = handle_von(i)
        if h:
            acc.add(h)
        alle_handles(i.get("items") or [], acc)
    return acc


def pruefe_ziel(gql, handle):
    c = gql('query($h:String!){collectionByHandle(handle:$h){id publishedOnPublication(publicationId:"%s") hl: publishedOnPublication(publicationId:"%s")}}' % (ONLINESHOP, HEADLESS),
            {"h": handle})["collectionByHandle"]
    if not c:
        return None, "Kollektion fehlt", None
    n = gql('query($q:String!){productsCount(query:$q, limit:null){count}}', {"q": f"collection_id:{c['id'].split('/')[-1]} status:active"})["productsCount"]["count"]
    if n < MIN_AKTIV:
        return n, f"nur {n} aktive", c["id"]
    if not c["publishedOnPublication"]:
        return n, "nicht im Onlineshop veröffentlicht", c["id"]
    if not c["hl"]:
        return n, "nicht im Headless-Kanal (App)", c["id"]
    return n, None, c["id"]


def signatur(items):
    """Vergleichbarer Fingerabdruck eines Menübaums (ID, Titel, Typ, URL, Ressource, Kinder) — für den Schreib-Schutz."""
    return tuple((i.get("id"), i.get("title"), i.get("type"), i.get("url"), i.get("resourceId"), signatur(i.get("items") or [])) for i in items)


def welt_faelle(m):
    """Nachgebauter Shop (Kollektionen + Hauptmenü) für pruefe_ziel() und main() — prüft Bedingungen, Schreib-Schutz und Rücklesen ohne Netz."""
    import copy, io, contextlib, tempfile, types
    f = []
    KOLL = {"n": ("gid://shopify/Collection/5", 40, True, True), "k": ("gid://shopify/Collection/6", 3, True, True),
            "o": ("gid://shopify/Collection/7", 40, False, True), "h": ("gid://shopify/Collection/8", 40, True, False),
            "a": ("gid://shopify/Collection/9", 40, True, True)}

    def welt(stoer=None):
        st = {"menu": {"id": "M", "title": "Hauptmenü", "handle": "main-menu", "items": [
            {"id": "1", "title": "Elektronik", "type": "HTTP", "url": "/collections/el", "items": [
                {"id": "2", "title": "B", "type": "COLLECTION", "url": "/collections/b", "resourceId": "rb", "items": []},
                {"id": "3", "title": "A", "type": "COLLECTION", "url": "/collections/a", "resourceId": "ra", "items": []}]}]},
              "lesungen": 0, "schreiben": 0, "naechste": 100}

        def gql(q, v=None):
            v = v or {}
            if "collectionByHandle" in q:
                k = KOLL.get(v["h"])
                return {"collectionByHandle": None if not k else {"id": k[0], "publishedOnPublication": k[2], "hl": k[3]}}
            if "productsCount" in q:
                cid = v["q"].split("collection_id:")[1].split()[0]
                return {"productsCount": {"count": next(k[1] for k in KOLL.values() if k[0].endswith("/" + cid))}}
            if "menuUpdate" in q:
                st["schreiben"] += 1

                def ids(its):
                    for i in its:
                        if not i.get("id"):
                            st["naechste"] += 1
                            i["id"] = str(st["naechste"])
                        ids(i.get("items") or [])
                its = copy.deepcopy(v["items"])
                ids(its)
                if stoer == "verliert":
                    for i in its[0]["items"]:        # Eintrag neu angelegt statt behalten: gleiche Zahl, gleiche Reihenfolge, nur die ID ist weg
                        if i["id"] == "2":
                            i["id"] = "999"
                st["menu"]["items"] = its
                return {"menuUpdate": {"menu": {"id": "M"}, "userErrors": []}}
            raise ValueError("unbekannte Abfrage")

        def lesen():
            st["lesungen"] += 1
            mm = copy.deepcopy(st["menu"])
            if stoer == "fremd" and st["lesungen"] == 2:
                mm["items"][0]["title"] = "Elektronik (fremd geändert)"
            return mm
        fake = types.ModuleType("kollektion_accessoires_fix")
        fake.gql, fake._menu_lesen = gql, lesen
        fake._zaehle_items = lambda its: sum(1 + fake._zaehle_items(i.get("items") or []) for i in its)
        fake._als_input = lambda its: copy.deepcopy(its)
        return st, fake, gql

    st, fake, gql = welt()
    soll = {"n": (40, None), "k": (3, "nur 3 aktive"), "o": (40, "nicht im Onlineshop veröffentlicht"), "h": (40, "nicht im Headless-Kanal (App)"), "x": (None, "Kollektion fehlt")}
    for h, (n, grund) in soll.items():
        r = m.pruefe_ziel(gql, h)
        if len(r) != 3 or r[:2] != (n, grund):
            f.append(f"H pruefe_ziel({h}) = {r}, soll {(n, grund)}")
    if m.pruefe_ziel(gql, "n")[2] != KOLL["n"][0]:
        f.append("H2 pruefe_ziel liefert die Kollektions-ID nicht")

    def lauf(stoer=None, scharf=True):
        st, fake, _ = welt(stoer)
        alt = (m.PLAN, m.SCHARF, m.REPO, m.MIN_AKTIV, sys.modules.get("kollektion_accessoires_fix"), list(sys.argv))
        tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(tmp, "dropship"))
        m.PLAN = {"Elektronik": {"reihenfolge": ["a", "b"], "einhaengen": [("Neu", "n", "a"), ("Klein", "k", None), ("A doppelt", "a", None)]}}
        m.SCHARF, m.REPO, m.MIN_AKTIV = scharf, tmp, 30
        sys.modules["kollektion_accessoires_fix"] = fake
        sys.argv = [sys.argv[0]]
        aus = io.StringIO()
        try:
            with contextlib.redirect_stdout(aus):
                rc = m.main()
        finally:
            m.PLAN, m.SCHARF, m.REPO, m.MIN_AKTIV, mod, sys.argv[:] = alt
            if mod is None:
                sys.modules.pop("kollektion_accessoires_fix", None)
            else:
                sys.modules["kollektion_accessoires_fix"] = mod
        return rc, st, aus.getvalue(), os.listdir(os.path.join(tmp, "dropship"))

    rc, st, aus, dateien = lauf()
    el = st["menu"]["items"][0]["items"]
    if rc != 0 or st["schreiben"] != 1:
        f.append(f"I1 Normallauf rc={rc} schreiben={st['schreiben']}")
    if [m.handle_von(i) for i in el] != ["a", "b"]:
        f.append(f"I2 Reihenfolge nach main {[m.handle_von(i) for i in el]}")
    if [m.handle_von(i) for i in el[0].get("items") or []] != ["n"] or m.alle_handles(el) != {"a", "b", "n"}:
        f.append(f"I3 Einhängen nach main: {m.alle_handles(el)} (k zu klein, a schon da)")
    if len(dateien) != 1:
        f.append(f"I4 keine Sicherung vor dem Schreiben: {dateien}")
    rc, st, _, _ = lauf(scharf=False)
    if rc != 0 or st["schreiben"]:
        f.append("I5 DRY hat geschrieben")
    rc, st, _, dateien = lauf("fremd")
    if rc != 3 or st["schreiben"]:
        f.append(f"I6 Schreib-Schutz: fremd geändertes Menü überschrieben (rc={rc})")
    rc, st, _, _ = lauf("verliert")
    if rc != 1:
        f.append(f"I7 Rücklesen übersieht verlorene ID (rc={rc})")
    return f


def selbsttest():
    import types
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()

    def faelle(m):
        f = []
        I = lambda h: {"title": h, "url": f"/collections/{h}", "items": []}
        a = m.neu_ordnen([I("c"), I("x"), I("a"), I("y"), I("b")], ["a", "b", "c"])
        if [m.handle_von(i) for i in a] != ["a", "b", "c", "x", "y"]:
            f.append(f"A Reihenfolge {[m.handle_von(i) for i in a]}")
        items = [I("p"), I("q")]
        if not m.einhaengen(items, "Neu", "n1", "q") or m.handle_von(items[1]["items"][0]) != "n1" or items[0]["items"]:
            f.append("B 3. Ebene unter dem falschen Eltern-Punkt")
        if m.einhaengen(items, "Neu2", "n2", "gibtsnicht") or len(items) != 2:
            f.append("C unbekannter Eltern-Punkt darf nichts einhängen")
        if not m.einhaengen(items, "Neu3", "n3", None) or m.handle_von(items[-1]) != "n3":
            f.append("D Eltern=None soll ans Ende der 2. Ebene")
        if m.alle_handles(items) != {"p", "q", "n1", "n3"}:
            f.append(f"E alle_handles {m.alle_handles(items)}")
        col = [I("p")]
        m.einhaengen(col, "Neu", "n9", "p", "gid://shopify/Collection/9")
        e = col[0]["items"][0]
        if e.get("type") != "COLLECTION" or e.get("resourceId") != "gid://shopify/Collection/9" or m.handle_von(e) != "n9":
            f.append(f"F Eintrag mit ID: {e}")
        if m.einhaengen([I("p")], "Neu", "n8", None)  and m.einhaengen(col2 := [I("p")], "Neu", "n8", None) and col2[-1].get("type") != "HTTP":
            f.append("F2 ohne ID bleibt HTTP-Link")
        import copy
        a1 = [{"id": "1", "title": "A", "type": "COLLECTION", "url": "/collections/a", "resourceId": "r1", "items": [{"id": "2", "title": "B", "url": "/collections/b", "items": []}]}]
        if m.signatur(a1) != m.signatur(copy.deepcopy(a1)):
            f.append("G1 gleiche Bäume haben verschiedene Signatur")
        for name, ae in (("Titel", lambda t: t[0].update(title="X")), ("Kind-Titel", lambda t: t[0]["items"][0].update(title="X")), ("Kind fehlt", lambda t: t[0]["items"].pop()),
                         ("Kind neu", lambda t: t[0]["items"].append({"id": "3", "title": "C", "items": []})), ("Ressource", lambda t: t[0].update(resourceId="r2")),
                         ("Reihenfolge", lambda t: t.insert(0, t.pop()) if len(t) > 1 else t.append({"id": "9", "title": "Z", "items": []}))):
            b = copy.deepcopy(a1)
            ae(b)
            if m.signatur(b) == m.signatur(a1):
                f.append(f"G2 Signatur übersieht Änderung: {name}")
        f += welt_faelle(m)
        return f
    fehler = faelle(sys.modules[__name__])
    mut = [("Sortierung kehrt um", "key=lambda i: (pos.get(handle_von(i), len(" + "pos)),)", "key=lambda i: (-pos.get(handle_von(i), len(pos)),)"),
           ("falscher Eltern-Vergleich", "if handle_von(i) == " + "eltern:", "if handle_von(i) != eltern:"),
           ("3. Ebene wird 2. Ebene", "i.setdefault(\"items\", []).append(" + "eintrag)", "items.append(eintrag)"),
           ("Signatur ignoriert Kinder", "signatur(i.get(\"items\") " + "or []))", "())"),
           ("Headless egal", "if not c[" + "\"hl\"]:", "if False:"),
           ("Onlineshop egal", "if not c[" + "\"publishedOnPublication\"]:", "if False:"),
           ("Mindestzahl aus", "if n < " + "MIN_AKTIV:", "if False:"),
           ("Schreib-Schutz aus", "if signatur(frisch[" + "\"items\"]) != signatur(m[\"items\"]):", "if False:"),
           ("Doppel-Prüfung aus", "if handle in " + "drin_hier:", "if False:"),
           ("verlorene IDs ignoriert", "and not " + "verloren and", "and"),
           ("DRY schreibt", "if not " + "SCHARF:\n        return 0", "if False:\n        return 0"),
           ("Eintrag ohne resourceId", "if " + "rid:\n        eintrag = {\"title\": titel, \"type\": \"COLLECTION\"", "if False:\n        eintrag = {\"title\": titel, \"type\": \"COLLECTION\"")]
    erkannt = 0
    for name, alt, neu in mut:
        if quelle.count(alt) != 1:
            fehler.append(f"Mutant «{name}»: Stelle {quelle.count(alt)}× (soll 1×)")
            continue
        m = types.ModuleType("mutant")
        m.__file__ = os.path.abspath(__file__)
        exec(compile(quelle.replace(alt, neu), "mutant", "exec"), m.__dict__)
        try:
            if faelle(m):
                erkannt += 1
            else:
                fehler.append(f"Mutant «{name}» NICHT erkannt")
        except Exception:
            erkannt += 1
    if fehler:
        print("SELBSTTEST FEHLGESCHLAGEN:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK: 8 Fälle + Welt (pruefe_ziel 5, main 4 Läufe), {erkannt}/{len(mut)} Mutanten erkannt")
    return 0


def main():
    from kollektion_accessoires_fix import _menu_lesen, _als_input, _zaehle_items, gql
    if "--zurueck" in sys.argv:
        sich = json.load(open(sys.argv[sys.argv.index("--zurueck") + 1], encoding="utf-8"))
        r = gql('mutation($id:ID!,$t:String!,$h:String,$items:[MenuItemUpdateInput!]!){menuUpdate(id:$id,title:$t,handle:$h,items:$items){menu{id} userErrors{field message}}}',
                {"id": sich["id"], "t": sich["title"], "h": sich["handle"], "items": _als_input(sich["items"])})["menuUpdate"]
        print("ZURÜCK:", r["userErrors"] or "ok")
        return 1 if r["userErrors"] else 0
    m = _menu_lesen()
    vorher = _zaehle_items(m["items"])
    items = _als_input(m["items"])
    neu_n = 0
    nur = {t.strip() for t in os.environ.get("NUR", "").split(",") if t.strip()}
    for titel_punkt, plan in PLAN.items():
        if nur and titel_punkt not in nur:
            continue
        punkt = next((i for i in items if i["title"].strip() == titel_punkt), None)
        if not punkt:
            print(f"  ⛔ Menüpunkt «{titel_punkt}» nicht gefunden"); continue
        punkt["items"] = neu_ordnen(punkt["items"], plan["reihenfolge"])
        print(f"«{titel_punkt}» Reihenfolge: " + " › ".join((handle_von(i) or i["title"]) for i in punkt["items"]))
        drin_hier = alle_handles(punkt["items"])    # Doppelplatz in einem ANDEREN Hauptpunkt ist gewollt (Smartwatches unter Technik UND Uhren)
        for titel, handle, eltern in plan["einhaengen"]:
            if handle in drin_hier:
                print(f"  = «{titel}» steht schon unter «{titel_punkt}»"); continue
            n, grund, rid = pruefe_ziel(gql, handle)
            if grund:
                print(f"  ⏭️ «{titel}» ({handle}): {grund} — nicht verlinkt"); continue
            if einhaengen(punkt["items"], titel, handle, eltern, rid):
                neu_n += 1
                print(f"  + «{titel}» ({n} aktiv) → {'unter ' + eltern if eltern else 'Ebene 2 am Ende'}")
            else:
                print(f"  ⛔ Eltern-Unterpunkt {eltern} nicht gefunden (für «{titel}»)")
        punkt["items"] = neu_ordnen(punkt["items"], plan["reihenfolge"])   # Ebene-2-Neuzugänge (z. B. Smart Home) an ihren Sollplatz
    print(f"Menü vorher: {vorher} Einträge · geplant: +{neu_n}" + ("" if SCHARF else " · DRY"))
    if not SCHARF:
        return 0
    if neu_n == 0 and all(neu_ordnen(p["items"], PLAN[p["title"].strip()]["reihenfolge"]) == p["items"] for p in items if p["title"].strip() in PLAN):
        print("Nichts zu ändern — nichts geschrieben."); return 0
    frisch = _menu_lesen()                       # Schreib-Schutz: menuUpdate ersetzt den ganzen Baum — hat ein anderer Schreiber das Menü seit dem Lesen geändert, abbrechen
    if signatur(frisch["items"]) != signatur(m["items"]):
        print("  ⛔ Das Menü hat sich seit dem Lesen verändert (anderer Schreiber) — nichts geschrieben, Lauf neu starten."); return 3
    sich = os.path.join(REPO, "dropship", f"menu_backup_{datetime.now(timezone.utc):%Y-%m-%d_%H%M}_vor_unterkat_ordnen.json")
    json.dump(m, open(sich, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("  Sicherung:", os.path.relpath(sich, REPO))
    r = gql('mutation($id:ID!,$t:String!,$h:String,$items:[MenuItemUpdateInput!]!){menuUpdate(id:$id,title:$t,handle:$h,items:$items){menu{id} userErrors{field message}}}',
            {"id": m["id"], "t": m["title"], "h": m["handle"], "items": items})["menuUpdate"]
    if r["userErrors"]:
        print("  ⛔ menuUpdate:", r["userErrors"]); return 1
    n = _menu_lesen()
    nachher = _zaehle_items(n["items"])

    def ids(its, acc):
        for i in its:
            acc.add(i["id"]); ids(i.get("items") or [], acc)
        return acc
    verloren = ids(m["items"], set()) - ids(n["items"], set())
    reihe = {}
    for punkt in n["items"]:
        if punkt["title"].strip() in PLAN:
            reihe[punkt["title"].strip()] = [handle_von(i) for i in punkt["items"]]
    soll_reihe = {t: [h for h in PLAN[t]["reihenfolge"] if h in reihe.get(t, [])] for t in reihe}
    ist_reihe = {t: [h for h in reihe[t] if h in PLAN[t]["reihenfolge"]] for t in reihe}
    ok = nachher == vorher + neu_n and not verloren and soll_reihe == ist_reihe
    print(f"Menü nachher: {nachher} (vorher {vorher}, erwartet {vorher + neu_n}) · verlorene IDs: {len(verloren)} · Reihenfolge {'ok' if soll_reihe == ist_reihe else 'ABWEICHEND'}")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    sys.exit(main())
