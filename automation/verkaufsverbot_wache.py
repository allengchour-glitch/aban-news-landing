#!/usr/bin/env python3
"""verkaufsverbot_wache.py — Ware, die hier nicht verkauft werden darf, aus dem Verkauf: UV-Nagelgel, Zwanghalsbänder für Hunde, Laser für Tiere, Wachstumsseren für Wimpern, versteckte Medizin- und Nadelgeräte (28.12.2026).

BEFUND (GEMESSEN 28.12.): rund 160 UV-Gele standen im Verkauf, keines mit Inhaltsstoffen. TPO ist in Kosmetik seit 01.09.2025 verboten, ohne Abverkaufsfrist (BLV-Schreiben 18.07.2025); das Kantonslabor
Basel-Stadt sperrte 22 von 28 geprüften Gel-Lacken aus Schweizer Onlineshops. 14 Halsbänder und Leinen verstiessen gegen die Tierschutzverordnung (Art. 73 Abs. 2 Bst. b: Zughalsband ohne Stopp, Stachelhalsband;
Art. 76 Abs. 2: Geräte, die elektrisieren), sie hiessen «Halskette für Hunde». Drei Katzenspielzeuge warfen einen Laserstrahl ohne Angabe der Klasse (V-NISSG).

Dazu am 28.12. (Titel-Bild-Abgleich): «Handlicher Gesichtssprüher» war ein Inhaliergerät, «USB-Nagellampe» ein Laser gegen Nagelpilz, «Nähset» ein Set mit Skalpell.

REGEL in data/datenblatt_regel.json (Klassen siehe KLASSEN), ausgewertet von lib/datenblatt_tor.mjs. Die Importer prüfen damit den englischen UND den chinesischen Lieferantennamen,
dieser Wächter die deutschen Titel im Bestand. Was der Titel verschweigt, steht in dropship/verkaufsverbot-2812/*.tsv (Entscheid nach Bild und Lieferantentext).
    python3 automation/verkaufsverbot_wache.py --selbsttest
    python3 automation/verkaufsverbot_wache.py                                  # Trockenlauf über alle Titel
    SCHARF=1 CAP=20 python3 automation/verkaufsverbot_wache.py                  # Aufseher täglich: Tag + Entwurf (kein Wiederbeleber holt das zurück)
    SCHARF=1 python3 automation/verkaufsverbot_wache.py --liste DATEI.tsv       # je Zeile: Produkt-ID <Tab> Klasse <Tab> Grund
    python3 automation/verkaufsverbot_wache.py --zurueck ID,ID KLASSE           # nur mit Beleg (Sicherheitsbericht, Bild mit Stopp, Laserklasse 1): aktiv, Tag <klasse>-geprueft
Ledger dropship/_verkaufsverbot.tsv. Letzte Zeile = «VERKAUFSVERBOT: …».
"""
import collections
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from datenblatt_wache import pruefen  # noqa: E402
from fuellstoff_wache import M, Q, T, auf_entwurf  # noqa: E402

EXPORT = os.environ.get("EXPORT", "/tmp/versprechen_export.jsonl")
LEDGER = os.path.join(os.path.dirname(HIER), "dropship", "_verkaufsverbot.tsv")
CAP, SCHARF = int(os.environ.get("CAP", "20")), os.environ.get("SCHARF") == "1"
# Klasse → Tags beim Sperren. Der erste endet auf «-nicht-live» und schützt vor den Wiederbelebern (nicht_live.py).
KLASSEN = {"nagelgel": ["uv-nagelgel-nicht-live"], "hund-zwanghalsband": ["tierschutz-nicht-live", "tierschutz-tschv76"], "tier-laser": ["laserpointer-nicht-live", "laserpointer-v-nissg"],
           "wimpernserum": ["wimpernserum-nicht-live"], "skalpell": ["klinge-nicht-live"], "winkelschleifer-saege": ["sicherheit-nicht-live"], "gasgeraet": ["sicherheit-nicht-live"], "treibladung": ["sicherheit-nicht-live"], "chemie-ohne-etikett": ["chemie-ungeklaert-nicht-live"], "ipl-haarentfernung": ["medizinprodukt-nicht-live"],
           **{k: ["medizinprodukt-nicht-live"] for k in ("nadelgeraet", "inhalator", "hoergeraet", "ohr-endoskop", "ohr-reinigungsgeraet", "nagelpilz", "urinauffang", "spritze", "kontaktlinse")}}


def frei_tag(klasse):
    return klasse + "-geprueft"


def klassen(titel):
    """[Titel] → [Klasse oder '']. Alle Titel in einem Aufruf (dieselbe Funktion wie im Importer)."""
    h = pruefen([{"id": str(k), "name": t or "", "text": ""} for k, t in enumerate(titel)])
    return [(h.get(str(k)) or {}).get("regel", "") if (h.get(str(k)) or {}).get("regel") in KLASSEN else "" for k in range(len(titel))]


def gesperrt(p, klasse):
    """Muss dieser Artikel raus? Nur aktive Ware, nie mit Prüf-Tag."""
    return bool(p and klasse and p.get("status") == "ACTIVE" and frei_tag(klasse) not in (p.get("tags") or []))


def liste_lesen(pfad):
    """TSV: ID, Klasse, Grund. Unbekannte Klasse oder ID ohne Ziffern = Abbruch (nie halb sperren)."""
    z = [x.rstrip("\n").split("\t") for x in open(pfad, encoding="utf-8") if x.strip() and not x.startswith("#")]
    falsch = [x for x in z if len(x) < 3 or not x[0].isdigit() or x[1] not in KLASSEN or not x[2].strip()]
    if falsch:
        raise SystemExit(f"VERKAUFSVERBOT: ABBRUCH, {len(falsch)} Zeilen unklar, z. B. {falsch[0]}")
    return {"gid://shopify/Product/" + x[0]: (x[1], x[2]) for x in z}


def selbsttest():
    faelle = [("UV-Nagellack-Set mit 6 Farben", "nagelgel"), ("Polygel-Set: 3 Tuben und 48 Schablonen", "nagelgel"), ("Transparentes Verlängerungsgel für Nägel", "nagelgel"), ("P-Kette für Hunde aus Edelstahl", "hund-zwanghalsband"),
              ("Infrarot Halsband mit Fernbedienung für Katzen", "tier-laser"), ("80W UV/LED Nagellampe für Gel-Nägel", ""), ("Press-on-Nägel mit Cat-Eye-Effekt", ""), ("Retrieverleine aus Nylon mit Zugstopp, 2,1 m", ""), ("Nagellack mit Glitzer", ""), ("Ätherische Öle Set – 14 Düfte", "chemie-ohne-etikett"), ("Glarifit Epoxidharz für DIY-Kreationen", "chemie-ohne-etikett"), ("Pinguin-Aromadiffusor mit Duftölen", ""), ("Nachtlicht aus Harz – warmes, weisses oder farbiges Licht", ""),
              ("Halsband für kleine Hunde", ""), ("Ohrreiniger mit Kamera für Android und PC", "ohr-endoskop"), ("Elektrisches Ohrspülgerät zur Ohrreinigung", "ohr-reinigungsgeraet"), ("Ohrenreiniger mit 8-teiligem Satz", ""), ("Nahtübungsset mit Silikonpad für Ausbildung", "skalpell"), ("Derma-Roller-Set mit 6 Aufsätzen", "nadelgeraet"), ("1ml Spritzen mit Kappen, 25er-Pack", "spritze"),
              ("Wiederaufladbarer Tonverstärker fürs Ohr", "hoergeraet"), ("Holzfrässcheibe für Winkelschleifer · 90 mm · 6 Zähne", "winkelschleifer-saege"), ("Reinigungsset für Hörgeräte", ""), ("Aroma Diffuser mit Ultraschall-Vernebler", ""), ("Hochdruck-Metall-Gartenspritze", ""), ("Wimpern- & Augenbrauenserum", "wimpernserum"), ("Wimpernzange mit Ersatzpolstern", ""), ("Mascara mit Bürste für lange Wimpern", ""), ("Katzenbrunnen mit Infrarotsensor", ""), ("Babytrage mit Gurt", ""), (None, "")]
    aus = klassen([t for t, _ in faelle])
    fehler = [f"{t}: {a or 'frei'} statt {s or 'frei'}" for (t, s), a in zip(faelle, aus) if a != s]
    p = {"status": "ACTIVE", "tags": ["cj-real"]}
    pruef = {"aktiv gesperrt": gesperrt(p, "nagelgel"), "Entwurf bleibt": not gesperrt({**p, "status": "DRAFT"}, "nagelgel"), "geprüft bleibt": not gesperrt({**p, "tags": ["nagelgel-geprueft"]}, "nagelgel"),
             "fremder Prüf-Tag zählt nicht": gesperrt({**p, "tags": ["tier-laser-geprueft"]}, "nagelgel"), "ohne Klasse": not gesperrt(p, ""), "gelöscht": not gesperrt(None, "nagelgel"),
             "Tags schützen vor Wiederbelebung": all(t[0].endswith("-nicht-live") for t in KLASSEN.values())}
    import tempfile
    for inhalt, gut in (("123\tnagelgel\tUV-Gel\n# Kommentar\n\n", True), ("123\tnagelgl\tUV-Gel\n", False), ("abc\tnagelgel\tx\n", False), ("123\tnagelgel\t\n", False), ("123\tnagelgel\n", False)):
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8") as f:
            f.write(inhalt)
        try:
            ok = liste_lesen(f.name) == {"gid://shopify/Product/123": ("nagelgel", "UV-Gel")}
        except SystemExit:
            ok = not gut
        pruef[f"Liste {inhalt!r}"] = ok
        os.unlink(f.name)
    fehler += [k for k, v in pruef.items() if not v]
    n = len(faelle) + len(pruef)
    print(f"verkaufsverbot_wache Selbsttest: {n - len(fehler)}/{n}")
    for x in fehler:
        print("  FAIL", x)
    return not fehler


def merken(gid, klasse, aktion, titel):
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write("\t".join([time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), gid.split("/")[-1], klasse, aktion, titel]) + "\n")


def main():
    if "--selbsttest" in sys.argv:
        return 0 if selbsttest() else 1
    if not selbsttest():
        print("VERKAUFSVERBOT: ABBRUCH, Selbsttest rot")
        return 1
    from kaufwille_zeile import gql
    if "--zurueck" in sys.argv:
        ids, klasse = sys.argv[sys.argv.index("--zurueck") + 1:][:2]
        for i in ids.split(","):
            g = "gid://shopify/Product/" + i.strip()
            gql(T % "tagsRemove", {"i": g, "t": KLASSEN[klasse]}); gql(T % "tagsAdd", {"i": g, "t": [frei_tag(klasse)]})
            print(i, gql(M, {"p": {"id": g, "status": "ACTIVE"}})["productUpdate"])
            merken(g, klasse, "zurueck", "")
        return 0
    hand, n = {}, 0
    if "--liste" in sys.argv:
        hand = liste_lesen(sys.argv[sys.argv.index("--liste") + 1])
        ids, cap = list(hand), 10 ** 6
    else:
        z = {}
        for l in open(EXPORT, encoding="utf-8"):
            try:
                p = json.loads(l)
            except ValueError:
                continue
            if p.get("title") and "descriptionHtml" in p:
                z[p["id"]] = p["title"]
        n, cap = len(z), CAP
        if n < 40000:
            print(f"VERKAUFSVERBOT: ABBRUCH, Export unvollständig ({n} Produkte)")
            return 1
        ids = [i for i, k in zip(z, klassen(list(z.values()))) if k]
    weg, fehler, offen = collections.Counter(), 0, collections.Counter()
    for a in range(0, len(ids), 50):
        ps = [p for p in gql(Q, {"i": ids[a:a + 50]})["nodes"] if p]
        kl = [hand[p["id"]][0] for p in ps] if hand else klassen([p["title"] for p in ps])
        for p, k in zip(ps, kl):
            if not gesperrt(p, k):
                continue
            wer = f"{p['id'].split('/')[-1]} {k}: {p['title'][:80]}"
            if not SCHARF or sum(weg.values()) >= cap:
                offen[k] += 1
                print("  " + wer)
                continue
            ok, was = auf_entwurf(gql, p["id"], KLASSEN[k])
            weg[k] += ok
            fehler += not ok
            merken(p["id"], k, ("entwurf: " + (hand[p["id"]][1] if hand else "Titel")) if ok else "FEHLER", p["title"])
            print(("  → Entwurf " + wer) if ok else f"  FEHLER {wer} {was}")
    s = lambda c: str(sum(c.values())) + (" (" + ", ".join(f"{k} {v}" for k, v in c.most_common()) + ")" if c else "")
    print(f"VERKAUFSVERBOT: {s(weg)} auf Entwurf, {s(offen)} offen" + (f" · ⚠️ {fehler} Fehler" if fehler else "") + (f" · {len(ids)} aus der Liste" if hand else f" ({n} Titel gelesen)"))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
