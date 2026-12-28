"""Setzt die gesetzlichen Warnhinweise bei Kinderspielzeug — und korrigiert falsche Altersgruppen.

DER BEFUND (12.08.2026): Von 1'817 aktiven kindergerichteten Produkten tragen **66 Spielwaren
mit bauartbedingten Kleinteilen keinen einzigen Warnhinweis** (Bausteine-Sets bis 321 Teile,
3D-Puzzles, Steckspiele, Perlen), 27 davon nicht einmal eine Altersangabe im Fliesstext.

Das schwerste Einzelrisiko sind **6 Magnetspielzeuge**, keines mit Hinweis. «Magnetische
Bausteine für Kids» (CHF 14.90) beschreibt im eigenen Text «kleine Partikel für feinmotorische
Übungen». Werden zwei Magnete verschluckt, ziehen sie sich durch die Darmwand hindurch an und
können sie durchtrennen — dafür schreibt EN 71-1 einen Warnhinweis zwingend vor. Das ist kein
Formfehler; daran sind Kinder gestorben.

DASS ES GEHT, BEWEIST DER EIGENE KATALOG: Die 21 BRUDER-Modelle tragen die vollständige
Warnung — «Achtung! Nicht für Kinder unter 36 Monaten geeignet. Erstickungsgefahr wegen
verschluckbarer Kleinteile» —, weil sie so im Fortura-Feed steht. Der Feed liefert den Text
also; der Importer wertet ihn nur bei 8 von 255 Fortura-Spielzeugen aus. Der Hinweis muss
nicht erfunden werden, er muss übernommen werden.

ZWEITER BEFUND: 319 Kinderprodukte tragen `age_group=adult` — «Kinder-Schutzhelm»,
«Velours-Decke für Baby», «Kinderrucksack Superleicht». Das ist im Google-Feed schlicht
falsch und sortiert Kinderware in Erwachsenen-Suchen. 532 tragen gar keine Altersgruppe.

⚠️ WAS NICHT ALS KINDERPRODUKT ZÄHLT: 158 Hunde- und Katzenspielzeuge tragen den Tag
`spielzeug`. Ein Kauspielzeug braucht keinen EN-71-Hinweis. Tierbedarf wird deshalb
ausdrücklich ausgenommen — ohne diese Ausnahme wäre fast jeder zehnte «Fund» ein Hund.

DRY=1 meldet nur.
"""
import json, os, re, subprocess, time

TOK = open("/tmp/cj_shop_token.txt").read().strip() if os.path.exists("/tmp/cj_shop_token.txt") else ""
DRY = os.environ.get("DRY") == "1"
EXPORT = os.environ.get("EXPORT", "/tmp/export.jsonl")
LEDGER = "dropship/_kinder_sicherheit.txt"

# ⚠️ ENG FASSEN. Der erste Entwurf nahm den Tag `spielzeug` und das Wort «Plüsch» als Beleg
# für ein Kinderprodukt und kam auf 417 fehlende Warnhinweise. Im Probelauf standen darunter:
# «Plüsch-Kapuzenjacke», «Warme Plüsch-Handschuhe für Damen», «Cremefarbener Plüsch-Sofabezug»,
# «Plüsch-Haargummi», «Elastischer Plüsch Hockerbezug» — **Plüsch ist hier der STOFF**, nicht
# das Kuscheltier. Und der Tag `spielzeug` klebt auch auf einem Garten-Wassersprinkler und
# einer Aufbewahrungsbox. Ein Warnhinweis «Nicht für Kinder unter 36 Monaten» auf einer
# Damenjacke macht den Shop unglaubwürdig und den echten Hinweis wertlos.
KIND_TAG = {"kinder", "baby-kids", "kinderschuhe", "kinderkostuem", "baby"}
KIND_TYP = {"Kinderschuhe", "Spielzeug & Spiele", "Kinder"}
KIND_TITEL = re.compile(r'\b(?:Kinder|Baby|Kleinkind|Kids)\b', re.I)
# ⚠️ 28.08.2026: «Baby» im Titel ist oft KEINE Altersangabe. Das Muster `\bBaby` (ohne Grenze am
# ENDE) hat «Babydoll-Kleid» — Damen-Dessous, Gr. S–2XL — und «Babyrosa» (eine FARBE) als
# Neugeborenen-Ware gemeldet; mit Grenze am Ende bleiben «Bush Baby» (Tierart Galago),
# «Hello Baby» (Ballon-Aufdruck) und «Baby Schriftzug-Print» (Aufdruck auf Damenware) übrig.
# Dieselbe Substring-Falle wie «IPL» in «L-IPL-iner». Solche Titel werden GAR NICHT bewertet.
BABY_FALSCHFREUND = re.compile(
    r'Babydoll|Babyrosa|Baby\s*-?\s*(?:Pink|Blau|Blue|Rosa)|Bush\s+Baby|Hello\s+Baby|'
    r'Baby\s+Schriftzug|Baby\s+Print', re.I)
BABY_ECHT = re.compile(r'\b(?:Baby\w*|Neugeboren\w*|S[äa]ugling\w*)\b', re.I)
# Tierbedarf trägt dieselben Tags und ist kein Kinderprodukt.
TIER = re.compile(r'\b(?:Hunde?|Katzen?|Haustier|Pet|Kauspielzeug|Tierspielzeug|Vogel|Nager)\b',
                  re.I)
# Kleidung und Heimtextil aus Plüsch — nie ein Spielzeug.
STOFF = re.compile(r'Jacke|Mantel|Handschuh|Pullover|Shirt|Hose|M[üu]tze|Schal|Pantoffel|'
                   r'Hausschuh|Socke|Bezug|[ÜU]berwurf|Decke|Teppich|Kissen|Sofa|Hocker|'
                   r'Sessel|Haargummi|Scrunchie|Tasche|Rucksack|Vorhang|Bademantel', re.I)

# Bauarten mit verschluckbaren Kleinteilen.
KLEINTEILE = re.compile(r'Baustein|Bausatz|Bauklotz|Klemmbaustein|\d{2,}[- ]?teilig|'
                        r'\bPuzzle\b|Steckspiel|Perlen|Mosaik|Modellbau|Konstruktions|'
                        r'Sortierspiel|Steckwürfel|Legespiel', re.I)
# ⚠️ «Magnet» allein genügt nicht. Im Probelauf trafen ein «Kinder Velohelm mit MagnetBRILLE»
# (magnetisch angesetzte Visierscheibe) und eine «Kinder-Zahnbürste» (Magnethalterung/Ladung).
# Gefährlich sind lose Magnete zum SPIELEN, nicht jedes magnetische Bauteil.
MAGNET = re.compile(r'Magnet\w*\s*-?\s*(?:Baustein|Bauklotz|Bausteine|W[üu]rfel|Kugel|Stab|'
                    r'Bl[öo]cke|Puzzle|Spiel)|'
                    r'(?:Baustein|Bauklotz|Bausteine|Bl[öo]cke)\w*\s+magnetisch|'
                    r'\bmagnetische[rs]?\s+(?:Baustein|Bauklotz|Bausteine|Spielzeug|Bl[öo]cke)',
                    re.I)
# Ein Kuscheltier heisst so — oder «Plüsch» steht direkt vor einem Tier.
# 24.09.2026: «Plüsch Faultier» (Tier fehlte) und «Plüsch Berner Sennenhund» (Wort dazwischen) fielen durch — beide
# ohne Warnhinweis, während der Panda derselben Fortura-Gruppe ihn trug. Bis zu zwei Wörter zwischen «Plüsch» und Tier.
TIERE = (r'hund|b[äa]r|teddy|hase|katze|ente|koala|wolf|elefant|einhorn|affe|l[öo]we|tiger|alligator|krokodil|dino\w*|'
         r'pinguin|fuchs|schaf|robbe|sennenhund|maus|frosch|giraffe|panda|delfin|eule|faultier|alpaka|lama|igel|reh|'
         r'hirsch|kuh|pferd|pony|schwein|otter|waschb[äa]r|hai|krake|oktopus|schildkr[öo]te|drache|l[äa]mmchen|lamm|'
         r'k[äa]fer|biene|marienk[äa]fer|schimpanse|gorilla|zebra|nilpferd|nashorn|kamel|seehund|wal|papagei|huhn|'
         r'hamster|meerschweinchen|eichh[öo]rnchen|dackel|mops|husky|kaninchen|schnecke|raupe|fledermaus|flamingo')
PLUESCH = re.compile(r'Pl[üu]schtier|Kuscheltier|Stofftier|'
                     r'Pl[üu]sch(?:[- ]\w+){0,2}?[- ]?(?:' + TIERE + r')\b', re.I)
# 24.09.2026: «Kostüm Plüsch Faultier», «Halbmaske Plüsch Gorilla» — Plüsch-Verkleidung ist kein Kuscheltier.
VERKLEIDUNG = re.compile(r'Kost[üu]m|Maske|Overall|Onesie|Pyjama|Schlafanzug|Jumpsuit|Kigurumi|Verkleidung|Handpuppe|'
                         r'Mütze|Hut\b|Stirnband|Schl[üu]sselanh[äa]nger|Anh[äa]nger|Tasche|Rucksack|Kissen|Decke|Hausschuh', re.I)
KLEINKIND = re.compile(r"Grossteil|Gro(?:ss|ß)e? ?Baustein|f[üu]r Kleinkind|ab 1[,.]?5? Jahr|ab (?:12|18) Monat|Baby", re.I)
SCHUH = re.compile(r"Schuh|Sandale|Pumps|Stiefel|Sneaker|Ballerina|Finkli", re.I)
# Steht schon ein Hinweis drin, wird nichts angefügt.
HINWEIS_DA = re.compile(r'nicht f[üu]r Kinder unter|Erstickungsgefahr|Achtung!|'
                        r'unter 36 Monaten|verschluckbare', re.I)

WARNUNG_KLEIN = (
    '<p class="ls-warnhinweis" style="background:#fff6f6;border:1px solid #f0d4d4;'
    'border-radius:10px;padding:10px 14px;font-size:13px;margin:14px 0 0">'
    '⚠️ <strong>Achtung!</strong> Nicht für Kinder unter 36 Monaten geeignet. '
    'Erstickungsgefahr wegen verschluckbarer Kleinteile. Altersempfehlung: ab 3 Jahren.</p>')
WARNUNG_MAGNET = (
    '<p class="ls-warnhinweis" style="background:#fff6f6;border:1px solid #f0d4d4;'
    'border-radius:10px;padding:10px 14px;font-size:13px;margin:14px 0 0">'
    '⚠️ <strong>Achtung!</strong> Nicht für Kinder unter 36 Monaten geeignet. '
    'Erstickungsgefahr wegen verschluckbarer Kleinteile. '
    '<strong>Enthält Magnete:</strong> Werden zwei oder mehr Magnete verschluckt, können sie '
    'sich im Körper gegenseitig anziehen und schwere innere Verletzungen verursachen. '
    'In diesem Fall sofort ärztliche Hilfe suchen. Altersempfehlung: ab 3 Jahren.</p>')


# 28.12.2026: Der Hinweis «nicht unter 36 Monaten» stand auf 16 Seiten neben «für Kleinkinder von null bis drei Jahren», «ab 18 Monaten», «von 1 bis 6 Jahren» (Lieferantentext).
# Ohne Prüfbericht gilt der strengere Satz: Altersangaben unter 3 Jahren im übrigen Text werden auf 3 angehoben. Beissringe, Schnullerketten und Ware «für Säuglinge» werden nur
# GEMELDET: Babyware mit verschluckbaren Kleinteilen ist kein Textfehler, sondern gehört beurteilt.
_WORT = {"null": 0, "einem": 1, "ein": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "acht": 8, "zehn": 10, "zwölf": 12, "achtzehn": 18, "vierundzwanzig": 24, "sechsunddreissig": 36}
_Z = r"(\d{1,2}|" + "|".join(_WORT) + ")"
ALTER_SPANNE = re.compile(r"(?<![\d.,])(von\s|zwischen\s)?" + _Z + r"(\s?(?:bis|[-–]|und)\s?)" + _Z + r"(\s|-)(Jahre?n?|Monate?n?)\b", re.I)
ALTER_AB_BIS = re.compile(r"\bab\s(?:einem\sAlter\svon\s)?" + _Z + r"\s(Jahr(?:en)?|Monat(?:en)?)(?:\sbis\s(?:zu\s)?(\d{1,2})\sJahren?)?\b", re.I)      # \s: die Text-KI setzt schmale Leerzeichen (U+202F)
KLEINKIND_WORT = re.compile(r"\bfür (?:Kleinkinder|Kleinkind|Babys? und Kleinkinder|Babys?)(?=\s(?:ab|von)\s)|\ban Kleinkinder(?=\s(?:ab|von)\s)", re.I)
# «Baumwoll-Set für Neugeborene – 22-teilig»: die Stückzahl machte ein Kleiderset zum Bausatz mit Erstickungswarnung (28.12.2026)
KLEIDUNG = re.compile(r"Neugeboren|Erstausstattung|Strampler|\bBody\b|Babybody|Kleid(?:er|ungs)-?[Ss]et|Baumwoll-Set|Söckchen|Unterwäsche|Bettwäsche", re.I)
BABYWARE = re.compile(r"Bei(?:ss|ß)ring|Schnuller|Zahnungshilfe|\bRassel|für (?:\w+ )?(?:Säuglinge|Neugeborene)", re.I)
WARN_ABSATZ = re.compile(r'<p class="ls-warnhinweis".*?</p>', re.S)


def _zahl(x):
    return _WORT[x.lower()] if x.lower() in _WORT else int(x)


def alter_angleichen(html):
    """Altersangaben unter 3 Jahren auf 3 Jahre anheben, den Warnhinweis selbst nicht anfassen. Zurück: (html, [«alt → neu»])."""
    if not re.search(r"nicht (?:geeignet )?für Kinder unter (?:36 Monaten|3 Jahren|drei Jahren)", html, re.I):
        return html, []
    was = []

    def spanne(m):
        a, b = _zahl(m[2]), _zahl(m[4]); monate = m[6].lower().startswith("monat")
        a3, b3 = (a / 12, b / 12) if monate else (a, b)
        if a3 >= 3 or b3 <= a3 or b3 > 18:
            return m[0]
        neu = "ab 3 Jahren" if b3 <= 3 else (f"{m[1] or ''}3{m[3]}{int(b3)}{m[5]}{'Jahre' + ('n' if m[6].lower().endswith('n') else '')}")
        was.append(f"{m[0]} → {neu}"); return neu

    def ab(m):
        a = _zahl(m[1]) / (12 if m[2].lower().startswith("monat") else 1)
        if a >= 3:
            return m[0]
        neu = ("Ab" if m[0][0] == "A" else "ab") + " 3 Jahren" + (f" bis {m[3]} Jahre" if m[3] else "")
        was.append(f"{m[0]} → {neu}"); return neu

    teile = re.split(r"(<p class=\"ls-warnhinweis\".*?</p>)", html, flags=re.S); aus = []
    for t in teile:
        if t.startswith('<p class="ls-warnhinweis"'):
            aus.append(t); continue
        n = len(was); t2 = ALTER_AB_BIS.sub(ab, ALTER_SPANNE.sub(spanne, t))
        if len(was) > n:
            t2 = KLEINKIND_WORT.sub(lambda m: ("an" if m[0][:2].lower() == "an" else m[0][:3]) + " Kinder", t2)
        aus.append(t2)
    return "".join(aus), was


def selbsttest():
    W = WARNUNG_KLEIN; f = []
    def gl(name, ist, soll):
        if ist != soll: f.append(f"{name}: «{ist}» statt «{soll}»")
    for vor, nach in [
            ("<p>Es richtet sich an Kleinkinder von null bis drei Jahren.</p>", "<p>Es richtet sich an Kinder ab 3 Jahren.</p>"),
            ("<p>ein Spielzeug für Kleinkinder von 0 bis 3 Jahren.</p>", "<p>ein Spielzeug für Kinder ab 3 Jahren.</p>"),
            ("<p>die Fähigkeiten von Kindern ab 2 Jahren fördert</p>", "<p>die Fähigkeiten von Kindern ab 3 Jahren fördert</p>"),
            ("<p>für Kinder ab 18 Monaten geeignet.</p>", "<p>für Kinder ab 3 Jahren geeignet.</p>"),
            ("<p>Ab 18 Monaten fördert dieses Spielzeug</p>", "<p>Ab 3 Jahren fördert dieses Spielzeug</p>"),
            ("<p>es ist für Kinder von 1 bis 6 Jahren geeignet</p>", "<p>es ist für Kinder von 3 bis 6 Jahren geeignet</p>"),
            ("<p>Geeignet für Kinder ab einem Jahr.</p>", "<p>Geeignet für Kinder ab 3 Jahren.</p>"),
            ("<p>für Kinder ab 12 Monaten bis 14 Jahre geeignet</p>", "<p>für Kinder ab 3 Jahren bis 14 Jahre geeignet</p>"),
            ("<li>Alter: 1-3 Jahre</li>", "<li>Alter: ab 3 Jahren</li>"), ("<li>Alter: 18-36 Monate</li>", "<li>Alter: ab 3 Jahren</li>"),
            ("<li>Geeignet für Kinder von 6 bis 12 Jahren</li>", "<li>Geeignet für Kinder von 6 bis 12 Jahren</li>"), ("<p>ab 3 Jahren</p>", "<p>ab 3 Jahren</p>"),
            ("<p>ein Geschenk für Geburtstage, 2 bis 3 Stück, Garantie 2 Jahre, Laufzeit 1 bis 2 Stunden</p>", "<p>ein Geschenk für Geburtstage, 2 bis 3 Stück, Garantie 2 Jahre, Laufzeit 1 bis 2 Stunden</p>"),
            ("<p>Geeignet ab\u202f12\u202fMonaten, besteht das Set aus Holz, 0\u202f–\u202f3\u202fJahre</p>", "<p>Geeignet ab 3 Jahren, besteht das Set aus Holz, ab 3 Jahren</p>"),
            ("<p>für Kinder ab 36 Monaten</p>", "<p>für Kinder ab 36 Monaten</p>"), ("<p>seit 1 bis 20 Jahren am Markt</p>", "<p>seit 1 bis 20 Jahren am Markt</p>")]:
        gl(vor, alter_angleichen(vor + W)[0], nach + W)
    gl("ohne Hinweis unberührt", alter_angleichen("<p>ab 18 Monaten</p>"), ("<p>ab 18 Monaten</p>", []))
    gl("zweiter Lauf ändert nichts", alter_angleichen(alter_angleichen("<p>für Kleinkinder von 0 bis 3 Jahren, ab 12 Monaten bis 14 Jahre</p>" + W)[0] + "")[1], [])
    gl("Warnabsatz bleibt wortgleich", WARN_ABSATZ.findall(alter_angleichen("<p>ab 1 Jahr</p>" + WARNUNG_MAGNET)[0]), [WARNUNG_MAGNET])
    gl("Kleidung ist kein Bausatz", [bool(KLEIDUNG.search(x)) for x in ("Baumwoll-Set Frühling-Herbst für Neugeborene – 22-teilig", "Holzbausteine · 24-teilig", "Puppenhaus-Bausatz mit Kleiderschrank")], [True, False, False])
    gl("Babyware erkannt", [bool(BABYWARE.search(x)) for x in ("Schildkröten-Beissring mit Schnullerkette", "gedacht für Säuglinge", "Holzpuzzle für Kinder", "Geschenk für Babyparty")], [True, True, False, False])
    print("KINDER-SICHERHEIT: ok" if not f else "KINDER-SICHERHEIT FEHLER:\n  " + "\n  ".join(f)); return 1 if f else 0


def gql(q, v=None):
    with open("/tmp/_ks.json", "w") as f:
        f.write(json.dumps({"query": q, "variables": v or {}}))
    for _ in range(6):
        r = subprocess.run(["curl", "-s", "--max-time", "60",
                            "https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json",
                            "-H", "X-Shopify-Access-Token: " + TOK,
                            "-H", "Content-Type: application/json",
                            "--data-binary", "@/tmp/_ks.json"], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
            if d.get("data") is not None:
                return d
        except Exception:
            pass
        time.sleep(6)
    # ⚠️ 05.09.2026: Hier stand `return {}`. Faellt die Anmeldung aus (die Custom-App
    # war weg), kann der Aufrufer ein leeres Dict nicht von einer geglueckten Mutation
    # ohne userErrors unterscheiden — er quittiert dann Arbeit, die nie stattfand.
    # Ein lauter Abbruch ist hier richtig: eine falsche Quittung ueberspringt den Fall
    # fuer immer, ein Absturz nur diesen Lauf.
    raise RuntimeError("Shopify antwortet nicht (alle Versuche erschoepft) — Lauf abgebrochen, damit nichts falsch quittiert wird")


def ist_kind(p):
    t = p["title"]
    if TIER.search(t):
        return False
    tags = {x.lower() for x in (p.get("tags") or [])}
    if tags & {"haustier", "pet", "hund", "katze"}:
        return False
    if STOFF.search(t) and not KIND_TITEL.search(t):
        return False            # Plüschjacke, Sofabezug, Haargummi — Stoff, kein Spielzeug
    return bool(tags & KIND_TAG or (p.get("productType") or "") in KIND_TYP
                or KIND_TITEL.search(t))


LIVE_Q = ("status:active AND (product_type:'Spielzeug & Spiele' OR product_type:Kinder OR product_type:Kinderschuhe "
          "OR tag:spielzeug OR tag:kinder OR tag:baby-kids OR tag:baby OR tag:pluesch OR tag:kinderkostuem "
          "OR tag:kinderschuhe OR title:*Plüsch* OR title:*Kuscheltier*)")


def quelle():
    """24.09.2026: QUELLE=live (Standard) liest die Kandidaten direkt aus Shopify statt aus /tmp/export.jsonl — der
    Export trug heute das Kosten-Format (kein status/descriptionHtml), und ein Export ist nie aktueller als sein
    Bauzeitpunkt. EXPORT bleibt als QUELLE=export für Probeläufe."""
    if os.environ.get("QUELLE", "live") == "export":
        for zeile in open(EXPORT):
            yield json.loads(zeile)
        return
    cur = None
    while True:
        d = gql('query($c:String,$q:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} '
                'nodes{id title status tags productType descriptionHtml '
                'mf:metafields(namespace:"mm-google-shopping",first:10){nodes{key value}}}}}', {"c": cur, "q": LIVE_Q})
        pr = d["data"]["products"]
        for n in pr["nodes"]:
            yield n
        if not pr["pageInfo"]["hasNextPage"]:
            return
        cur = pr["pageInfo"]["endCursor"]
        time.sleep(0.5)


def main():
    warnen, alter, kleinkind, widerspruch, babyware = [], [], [], [], []
    for p in quelle():
        if p["status"] != "ACTIVE" or not ist_kind(p):
            continue
        t, html = p["title"], (p.get("descriptionHtml") or "")
        mf = {m["key"]: m["value"] for m in ((p.get("mf") or {}).get("nodes") or [])}

        if not HINWEIS_DA.search(html):
            if MAGNET.search(t) or MAGNET.search(html[:1200]):
                warnen.append((p["id"], t, html, WARNUNG_MAGNET, "Magnete"))
            elif SCHUH.search(t) or KLEIDUNG.search(t):
                pass            # 24.09.: «Mädchen Sandalen mit Perlen» — Schuhe sind kein Spielzeug (Perlen = Zierde)
            elif KLEINTEILE.search(t + html[:1200]) or (PLUESCH.search(t) and not VERKLEIDUNG.search(t)):
                if KLEINKIND.search(t):
                    kleinkind.append(t)   # 24.09.: «Grossteile Bauklötze» — der Hinweis würde dem Produkt widersprechen
                else:
                    warnen.append((p["id"], t, html, WARNUNG_KLEIN, "Kleinteile"))

        elif not SCHUH.search(t):
            klar = re.sub(r"<[^>]+>", " ", WARN_ABSATZ.sub(" ", html))
            if "36 Monaten geeignet" in html and BABYWARE.search(t + " " + klar):
                babyware.append((p["id"], t))
            elif alter_angleichen(html)[1]:
                widerspruch.append((p["id"], t, alter_angleichen(html)[1]))

        # ⚠️ age_group NUR anfassen, wo die Ware zweifelsfrei für Kinder ist. Der Tag
        # `spielzeug` allein reicht nicht: er klebt auch auf einem Garten-Wassersprinkler und
        # einer Aufbewahrungsbox, und «kids» wäre dort genauso falsch wie das heutige «adult».
        eindeutig = (KIND_TITEL.search(t)
                     or (p.get("productType") or "") in {"Kinderschuhe", "Kinder"}
                     or {"kinderschuhe", "baby-kids", "kinderkostuem"}
                     & {x.lower() for x in (p.get("tags") or [])})
        if not eindeutig:
            continue
        if BABY_FALSCHFREUND.search(t):
            continue                       # «Baby» ist hier Farbe, Tierart oder Aufdruck
        ag = mf.get("age_group")
        # ⚠️ KEIN `newborn` mehr aus einem blossen Titelwort. Google definiert newborn als
        # «bis 3 Monate»; Lauflernschuhe («geeignet für die ersten Schritte») und ein Kostüm
        # in Gr. 104 sind das nie. Ohne Grössenbeleg ist `toddler` (1–5 J.) die belegbare
        # Untergrenze — die feine Zuordnung aus der Grössenleiter macht
        # automation/newborn_altersgruppe.py.
        neu_ag = "toddler" if BABY_ECHT.search(t) else "kids"
        if ag != neu_ag and ag not in ("toddler", "infant", "newborn"):
            alter.append((p["id"], t, ag, neu_ag))

    print(f"Warnhinweis fehlt: {len(warnen)}  |  age_group falsch/fehlend: {len(alter)}  |  "
          f"Kleinkind-Spielzeug mit Kleinteil-Wort (nur gemeldet): {len(kleinkind)}  |  Altersangabe widerspricht dem Hinweis: {len(widerspruch)}  |  "
          f"Babyware mit Kleinteil-Hinweis (nur gemeldet): {len(babyware)}", flush=True)
    for _, t, was in widerspruch[:40 if DRY else 5]:
        print(f"   [Alter] {t[:52]} · {'; '.join(was)[:120]}", flush=True)
    for gid, t in babyware[:20 if DRY else 5]:
        print(f"   [Babyware?] {gid.split('/')[-1]} {t[:58]}", flush=True)
    for t in kleinkind[:10]:
        print(f"   [Kleinkind?] {t[:58]}", flush=True)
    for _, t, _, _, art in warnen[:14 if DRY else 5]:
        print(f"   [{art:<10}] {t[:58]}", flush=True)
    print("   age_group:", flush=True)
    for _, t, ag, neu in alter[:6 if DRY else 3]:
        print(f"     {str(ag):<8} → {neu:<8} {t[:48]}", flush=True)
    if DRY:
        with open("/tmp/kinder_sicherheit_liste.txt", "w") as fh:
            for gid, t, _, _, art in warnen:
                fh.write(f"{art}\t{gid}\t{t}\n")
        return

    done = set()
    if os.path.exists(LEDGER):
        done = {l.split("\t")[0] for l in open(LEDGER)}
    f = open(LEDGER, "a")
    n1 = 0
    # 24.09.2026: Text-Sperre (nie blockierend warten) + frisch lesen vor dem Schreiben. Vorher wurde das HTML aus dem
    # Export zurückgeschrieben — jede Textänderung seit dem Export wäre überschrieben worden.
    import fcntl
    sperre = open("/tmp/lock_produkttext.lock", "w")
    try:
        fcntl.flock(sperre, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("PAUSE: Text-Sperre belegt — nächster Lauf", flush=True)
        return
    for gid, t, _alt_html, warnung, art in warnen:
        if gid + "\tw" in done:
            continue
        frisch = (gql('query($id:ID!){product(id:$id){descriptionHtml status}}', {"id": gid})["data"]["product"] or {})
        html = frisch.get("descriptionHtml") or ""
        if frisch.get("status") != "ACTIVE" or HINWEIS_DA.search(html):
            continue
        r = gql('mutation($i:ProductInput!){productUpdate(input:$i){product{descriptionHtml} userErrors{message}}}',
                {"i": {"id": gid, "descriptionHtml": html + warnung}})
        if "ls-warnhinweis" not in (((r.get("data") or {}).get("productUpdate") or {}).get("product") or {}).get("descriptionHtml", ""):
            print(f"  ⛔ Rücklesen ohne Hinweis: {t[:50]}", flush=True)
            continue
        if ((r.get("data") or {}).get("productUpdate") or {}).get("userErrors"):
            continue
        n1 += 1
        f.write(f"{gid}\tw\t{art}\t{t}\n")
        if n1 % 50 == 0:
            f.flush()
            print(f"  … {n1}/{len(warnen)}", flush=True)
        time.sleep(0.3)

    n3 = 0
    for gid, t, _ in widerspruch:
        frisch = (gql('query($id:ID!){product(id:$id){descriptionHtml status}}', {"id": gid})["data"]["product"] or {})
        neu, was = alter_angleichen(frisch.get("descriptionHtml") or "")
        if frisch.get("status") != "ACTIVE" or not was:
            continue
        with open("dropship/_kinder_alter_vorher.jsonl", "a", encoding="utf-8") as fh:      # Rückweg: alter Text je Produkt
            fh.write(json.dumps({"id": gid, "titel": t, "was": was, "vorher": frisch["descriptionHtml"]}, ensure_ascii=False) + "\n")
        r = gql('mutation($i:ProductInput!){productUpdate(input:$i){product{descriptionHtml} userErrors{message}}}', {"i": {"id": gid, "descriptionHtml": neu}})
        zur = (((r.get("data") or {}).get("productUpdate") or {}).get("product") or {}).get("descriptionHtml", "")
        if alter_angleichen(zur)[1] or "3 Jahren" not in zur:
            print(f"  ⛔ Altersangabe nicht übernommen: {t[:50]}", flush=True); continue
        n3 += 1; f.write(f"{gid}\tk\t{'; '.join(was)[:160]}\t{t}\n"); time.sleep(0.3)

    n2 = 0
    stapel = []
    for gid, t, _, neu in alter:
        if gid + "\ta" in done:
            continue
        stapel.append((gid, neu))
        if len(stapel) == 25:                 # metafieldsSet: harte Grenze von 25
            n2 += ag_schreiben(stapel, f)
            stapel = []
    if stapel:
        n2 += ag_schreiben(stapel, f)
    f.flush()
    print(f"FERTIG: {n1} Warnhinweise gesetzt, {n2} Altersgruppen korrigiert, {n3} Altersangaben an den Hinweis angeglichen")


def ag_schreiben(stapel, f):
    felder = [{"ownerId": gid, "namespace": "mm-google-shopping", "key": "age_group",
               "type": "single_line_text_field", "value": neu} for gid, neu in stapel]
    r = gql('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m)'
            '{userErrors{message}}}', {"m": felder})
    if ((r.get("data") or {}).get("metafieldsSet") or {}).get("userErrors"):
        return 0
    for gid, neu in stapel:
        f.write(f"{gid}\ta\t{neu}\n")
    f.flush()
    time.sleep(0.4)
    return len(stapel)


if __name__ == "__main__":
    import sys
    sys.exit(selbsttest()) if "--selbsttest" in sys.argv else main()
