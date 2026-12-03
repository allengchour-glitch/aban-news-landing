#!/usr/bin/env python3
"""gps_titel_wache.py — «GPS» im Titel nur mit Beleg; Elektroreizgeräte für Hunde (02.12.2026, «verbessere alles gratis mögliche»).

ANLASS: 02.12. fand die Durchsicht aller 36 Haustier-Produkte mit «GPS» im Titel (Text + Fotos) 7 Bluetooth-/Find-My-/AirTag-Produkte als
«GPS-Halsband» (UWG Art. 3 Abs. 1 lit. b; Google «Misrepresentation»), 3 mit widersprüchlichem Lieferumfang und 2 Elektroreizgeräte
(«Elektronische Hundezaun-Anlage», «GPS-Halsband mit Sender» = Funkzaun-Empfänger mit Metallkontakt-Sonden). TSchV Art. 76 Abs. 2:
«Die Verwendung von Geräten, die elektrisieren, für den Hund sehr unangenehme akustische Signale aussenden oder mittels chemischer
Stoffe wirken, ist verboten» (Fedlex SR 455.1). Korrigiert mit automation/gps_ehrlich_0212.py; DIESE Wache fängt die NÄCHSTEN Importe.

ZÄHLT (liest live per GraphQL, schreibt nichts):
  · FALSCH      GPS im Titel (Tracker/Halsband/Anhänger/Locator/Haustier), Text belegt Bluetooth/AirTag/Find My/«Wo ist?»/NFC
                und KEIN Mobilfunk (4G/LTE/GSM/SIM/NB-IoT/Cat-M), Titel sagt nicht selbst «ohne GPS»/«für GPS-Tracker» → ⚠️.
  · ELEKTROREIZ Elektrozaun/Funkzaun/Reizhalsband/Metallkontakt-Sonden/Schockhalsband im Titel oder Text → ⚠️ (FIX=1: Entwurf +
                Tag compliance-elektroreiz-ch, höchstens 5 je Lauf).
  · PRÜFEN      Anti-Bell-/Ultraschall-/Sprüh-/Stachelhalsband (nur melden; Entscheid Mensch).
  · UNBELEGT    GPS-Titel ohne jeden Beleg (weder Mobilfunk noch Bluetooth) — nur Zahl, keine Warnung.
Zeile: «GPS-TITEL: n falsch · m Elektroreiz · k prüfen · u unbelegt (von N GPS-Titeln)». Bericht dropship/GPS-TITEL.md.
Aufruf: python3 automation/gps_titel_wache.py [--selbsttest]      FIX=1 draftet Elektroreiz-Treffer.
"""
import json, os, re, sys, html, time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
BERICHT = os.environ.get("GT_BERICHT") or os.path.join(REPO, "dropship", "GPS-TITEL.md")
FIX = os.environ.get("FIX") == "1"
FIX_MAX = 5

GPS_TITEL = re.compile(r"(?<![A-Za-zÄÖÜäöüß])GPS(?![A-Za-zÄÖÜäöüß])")
IM_UMFANG = re.compile(r"halsband|tracker|anh(ä|ae)nger|locator|ortungs?ger|haustier|hund|katze|\bpet\b|geschirr|kollektivset", re.I)
UHR_ETC = re.compile(r"uhr\b|watch|armband f(ü|ue)r senioren|drohne|quadrocopter|kamera|fahrradcomputer|navigations|anzeigeger|geschwindigkeits|detektor|auto|fahrzeug|motorrad|rucksack", re.I)
MOBILFUNK = re.compile(r"(?<![A-Za-z0-9])(4g|lte|gsm|gprs|2g|3g|nb-?iot|cat[- ]?m1?|fdd|tdd|esim)(?![A-Za-z0-9])|(?<![A-Za-z])sim(?![A-Za-z])|sim-?karte", re.I)
BLUETOOTH = re.compile(r"bluetooth|air-?tag|find[- ]?my|findmy|wo ist\?|«wo ist|apple[- ]?ger(ä|ae)te|mein ger(ä|ae)t finden|\bnfc\b|wireless tag", re.I)
TITEL_EHRLICH = re.compile(r"ohne\s+gps|kein\w*\s+gps|f(ü|ue)r\s+(einen\s+)?gps|gps-?tasche|nicht\s+enthalten", re.I)

ELEKTRO_STARK = re.compile(
    r"elektro[- ]?(schock|reiz)\w*|stromschlag|stromstoss|schock[- ]?halsband|shock[- ]?collar|e-?collar|reizstrom|"
    r"metall[- ]?kontakt[- ]?sonden|kontakt[- ]?sonden|"
    r"(trainings?|erziehungs|ausbildungs)[- ]?(halsband|collar)[^.<]{0,120}(schock|elektr|reiz|stromstoss|static|fernbedien|remote)", re.I)
ELEKTRO_ZAUN = re.compile(
    r"(elektronische[rn]?|elektro|funk|wireless|kabellos|virtuelle[rn]?|unsichtbare[rn]?|electronic|invisible)[- ]?(hunde[- ]?|dog[- ]?|pet[- ]?)?(zaun|fence)|"
    r"(zaun|fence)[- ]?(system|anlage)[^.<]{0,80}(halsband|collar|empf(ä|ae)nger|sender|receiver)", re.I)
# «Elektronischer Zaun» steht auch bei echten GPS-Trackern für die GEOFENCE (Alarm beim Verlassen eines Bereichs, kein Stromreiz).
ORTUNGSWORT = re.compile(r"\bgps\b|ortung|standort|geofenc|geo-?fence|\bapp\b|alarm|verfolg|tracker|locator|echtzeit|real-?time", re.I)
PRUEFEN = re.compile(r"anti-?bell\w*|bellstopp|bellkontroll\w*|rindenstopp|bark[- ]?(collar|control)|anti-?bark|ultraschall[- ]?(hunde|abwehr|trainer|halsband)|"
                     r"spr(ü|ue)h[- ]?halsband|stachel[- ]?halsband|w(ü|ue)rge[- ]?halsband", re.I)

Q = '''query($c:String,$q:String!){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor}
  nodes{id handle title status tags productType descriptionHtml}}}'''
Q_B = ('status:active (title:*zaun* OR title:*schock* OR title:*Erziehungshalsband* OR title:*Trainingshalsband* OR title:*Antibell* '
       'OR title:*Anti-Bell* OR title:*Bellstopp* OR title:*Elektrohalsband* OR title:*Reizstrom* OR title:*Stachelhalsband* OR title:*fence* OR title:*e-collar*)')
M_DRAFT = 'mutation($i:ProductUpdateInput!){productUpdate(product:$i){userErrors{field message}}}'
M_TAG = 'mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{field message}}}'


def klartext(h):
    t = re.sub(r"<[^>]+>", " ", html.unescape(h or ""))
    t = t.split("🛡️")[0]                       # Sorglos-Kasten und Fuss sind Vorlage, kein Produkttext
    return re.sub(r"\s+", " ", t)


def urteil_gps(titel, text):
    """→ (klasse, grund). klasse: aussen | ehrlich | ok | falsch | unbelegt"""
    if not GPS_TITEL.search(titel):
        return "aussen", ""
    if not IM_UMFANG.search(titel) or UHR_ETC.search(titel):
        return "aussen", "kein Tracker-/Haustier-Titel"
    if TITEL_EHRLICH.search(titel):
        return "ehrlich", "Titel sagt selbst «ohne GPS»/«für GPS-Tracker»/«GPS-Tasche»"
    m = bool(MOBILFUNK.search(text)); b = BLUETOOTH.search(text)
    if m:
        return "ok", "Mobilfunk belegt (" + MOBILFUNK.search(text).group(0) + ")"
    if b:
        return "falsch", "Text belegt «" + b.group(0) + "», kein Mobilfunk"
    return "unbelegt", "weder Mobilfunk noch Bluetooth im Text"


HUND = re.compile(r"hund|haustier|katze|welpe|\bdog\b|\bpet\b", re.I)


def urteil_elektro(titel, text):
    """→ ('hart'|'pruefen'|'', Treffer). Nur mit Hunde-/Haustier-Bezug: Weidezäune für Pferde/Rinder und Insektenvernichter sind erlaubt."""
    t = titel + " . " + text
    if not HUND.search(t):
        return "", ""
    m = ELEKTRO_STARK.search(t)
    if m:
        return "hart", m.group(0)
    m = ELEKTRO_ZAUN.search(t)
    if m and not ORTUNGSWORT.search(t):
        return "hart", m.group(0)
    m = PRUEFEN.search(t)
    if m:
        return "pruefen", m.group(0)
    return "", ""


def selbsttest():
    f = []
    def ok(c, msg):
        if not c: f.append(msg)
    # Kanarien GPS: beide Richtungen
    ok(urteil_gps("GPS-Halsband für Katzen", "Kompatibel mit Apple Find My Netzwerk")[0] == "falsch", "Find-My als GPS-Halsband")
    ok(urteil_gps("Smart GPS Tracker Halsband", "Version für Apple, Android. Bluetooth.")[0] == "falsch", "Bluetooth-Tracker")
    ok(urteil_gps("GPS-Tracker für Hunde", "4G Netz, SIM-Karte nötig, Bluetooth zur App")[0] == "ok", "4G + Bluetooth = echter Tracker")
    ok(urteil_gps("Halsband für GPS-Tracker mit Diebstahlschutz", "Bluetooth")[0] == "ehrlich", "Halsband FÜR Tracker")
    ok(urteil_gps("Katzen-Gurt mit Reflektion und GPS-Tasche", "")[0] == "ehrlich", "GPS-Tasche")
    ok(urteil_gps("Haustier-Tracker-Anhänger (ohne GPS)", "Bluetooth")[0] == "ehrlich", "ohne GPS im Titel")
    ok(urteil_gps("GPS-Halsband für Haustiere", "Akku 500 mAh")[0] == "unbelegt", "ohne jeden Beleg")
    ok(urteil_gps("Smartwatch mit GPS und Bluetooth-Telefonie", "Bluetooth")[0] == "aussen", "Uhr ist nicht Teil der Klasse")
    ok(urteil_gps("GPS-Drohne mit Kamera", "")[0] == "aussen", "Drohne")
    ok(urteil_gps("Haustier-Halsband mit gpsfrei-Muster", "Bluetooth")[0] == "aussen", "GPS nur als Wortteil")
    ok(urteil_gps("GPS-Tracker für Fahrzeuge", "Bluetooth")[0] == "aussen", "Fahrzeug-Tracker nicht Haustier-Klasse")
    # Kanarien Elektroreiz: beide Richtungen
    ok(urteil_elektro("Elektronische Hundezaun-Anlage", "")[0] == "hart", "Funkzaun")
    ok(urteil_elektro("GPS-Halsband für Haustiere mit Sender", "Drahtloser Sender Halsband-Empfänger Vier Metallkontakt-Sonden Testlicht")[0] == "hart", "Kontaktsonden")
    ok(urteil_elektro("Hunde Schockhalsband mit Fernbedienung", "")[0] == "hart", "Schockhalsband")
    ok(urteil_elektro("GPS-Tracker für Haustiere, wasserdicht", "4G, SIM, elektronischer Zaun: Alarm beim Verlassen des Bereichs, Echtzeit-Ortung")[0] == "", "Geofence am echten Tracker ist kein Reizgerät")
    ok(urteil_elektro("Wireless Electronic Fence System Training Collar", "innovative Lösung für Hundebesitzer")[0] == "hart", "englischer Funkzaun")
    ok(urteil_elektro("Trainingshalsband für Hunde mit Fernbedienung und Schockfunktion", "")[0] == "hart", "Trainingshalsband mit Reiz")
    ok(urteil_elektro("Verstellbares Trainingshalsband für Hunde", "Dieses Halsband im britischen Stil mit Zugleine aus Polyester")[0] == "", "gewöhnliches Halsband bleibt")
    ok(urteil_elektro("Faltbarer Hundezaun für den Garten", "Metallgitter, 8 Paneele")[0] == "", "mechanischer Zaun bleibt")
    ok(urteil_elektro("Welpenlaufstall Zaun", "Kunststoff")[0] == "", "Laufstall bleibt")
    ok(urteil_elektro("Outdoor UV Mückenvernichter", "Elektroschock-Gitter gegen Insekten")[0] == "", "Insektenvernichter ist kein Hundegerät")
    ok(urteil_elektro("Elektrozaun-Set für Pferde und Rinder", "Weidezaun, Solar")[0] == "", "Weidezaun für Nutztiere bleibt")
    ok(urteil_elektro("Anti-Bell-Halsband für Hunde mit Ultraschall", "")[0] == "pruefen", "Anti-Bell prüfen")
    ok(urteil_elektro("Hundeleine aus Nylon", "robust")[0] == "", "Leine")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  "); sys.exit(1)
    print("Selbsttest OK (24 Kanarien)")


def alle(q):
    from chatgpt_landeseiten_wache import gql
    c = None; out = []
    while True:
        d = gql(Q, {"c": c, "q": q})["products"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        c = d["pageInfo"]["endCursor"]


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    print("START " + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))       # Aufseher-Marke (letzter_lauf), nur als erste Zeile
    try:
        a = alle("status:active title:*GPS*")
        b = alle(Q_B)
    except Exception as e:
        print(f"GPS-TITEL: unklar — {str(e)[:120]}")
        print("FERTIG")
        return 1
    nach = {"falsch": [], "unbelegt": [], "ehrlich": [], "ok": []}
    gps_n = 0
    for p in a:
        k, g = urteil_gps(p["title"], klartext(p["descriptionHtml"]))
        if k == "aussen":
            continue
        gps_n += 1
        nach[k].append((p["handle"], p["title"], g))
    hart, pruefen = [], []
    gesehen = set()
    for p in a + b:
        if p["handle"] in gesehen:
            continue
        gesehen.add(p["handle"])
        k, g = urteil_elektro(p["title"], klartext(p["descriptionHtml"]))
        if k == "hart":
            hart.append((p, g))
        elif k == "pruefen":
            pruefen.append((p["handle"], p["title"], g))
    gedraftet = []
    if FIX:
        for p, g in hart[:FIX_MAX]:
            from chatgpt_landeseiten_wache import gql
            gql(M_DRAFT, {"i": {"id": p["id"], "status": "DRAFT"}})
            gql(M_TAG, {"id": p["id"], "t": ["compliance-elektroreiz-ch"]})
            gedraftet.append(p["handle"])
            time.sleep(0.4)
    z = (f"GPS-TITEL: {len(nach['falsch'])} falsch · {len(hart)} Elektroreiz · {len(pruefen)} prüfen · {len(nach['unbelegt'])} unbelegt "
         f"(von {gps_n} GPS-Titeln im Haustier-/Tracker-Umfang; {len(nach['ehrlich'])} ehrlich, {len(nach['ok'])} mit Mobilfunk-Beleg)")
    if nach["falsch"] or hart:
        z += " ⚠️"
    print(z)
    if gedraftet:
        print("  Entwurf (FIX=1):", ", ".join(gedraftet))
    rest = []
    rest.append("# GPS-Titel-Wache — Stand " + time.strftime("%d.%m.%Y %H:%M UTC", time.gmtime()))
    rest.append("\n" + z + "\n")
    rest.append("Regel: Titel mit «GPS» (Tracker/Halsband/Anhänger/Locator/Haustier) braucht Mobilfunk-Beleg (4G/LTE/GSM/SIM) im Text, oder der Titel sagt selbst «ohne GPS».")
    rest.append("Korrigiert am 02.12.2026 mit `automation/gps_ehrlich_0212.py` (Sicherung `dropship/sicherung-0212/gps_ehrlich_vorher.json`, `--zurueck`).")
    rest.append("Elektroreizgeräte für Hunde: TSchV Art. 76 Abs. 2 (Fedlex SR 455.1). Unklare Fälle: Tag `gps-unklar-0212`.")
    rest.append("CJ-Abfrage am 03.12.2026 (Routine «GPS-unklar»): 623600 = Find-My-Tracker mit «Finder ×1» im Karton → ehrlich umgeschrieben und aktiv; 622200 bei CJ ausgelistet (1602002, Tags `cj-entfernt`) → Entwurf; "
                "622300 bleibt Entwurf (Packliste «Plastic Collar ×1» gegen Bilder mit Wireless-Tag, 22.5–33.5 cm = Katze). Details: Journal 03.12. 🪙, Skript `gps_ehrlich_0212.py` (`ENTWURF`).\n")
    for titel, liste in (("FALSCH (Bluetooth/Find-My als GPS verkauft)", nach["falsch"]), ("Elektroreiz (hart)", [(p["handle"], p["title"], g) for p, g in hart]),
                         ("Prüfen (Anti-Bell/Ultraschall/Sprüh/Stachel)", pruefen), ("Unbelegt (nur Zahl)", nach["unbelegt"])):
        rest.append(f"## {titel}: {len(liste)}")
        for h, t, g in liste[:40]:
            rest.append(f"- `{h}` — {t} — {g}")
        rest.append("")
    if os.environ.get("GT_KEIN_BERICHT") != "1":
        open(BERICHT, "w", encoding="utf-8").write("\n".join(rest))
    print("FERTIG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
