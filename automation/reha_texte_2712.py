#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""reha_texte_2712.py — Heil- und Reha-Versprechen an Trainingsgeräten, falsche Zielgruppe «für Babys» (27.12.2026).

ANLASS: Beim Nachlesen der Schuhtexte fiel «Schutzschuhe für Fussverletzungen» auf (laut CJ ein Gipsschuh, 1 Stück). Suche nach dem ZWECK im
ganzen Katalog (56 Treffer, 30 davon Tennisarmbänder): 6 Orthesen/Schienen → Entwurf (medizin_zweck.json, Regel «orthese-gips»), 14 Texte hier.
Schlimmster Fall: «Orthopädisches Schaumstoff-Kissen für Babys» ist ein Erwachsenen-Kissen (Bild: schlafende Frau; Text: «für Senioren,
Büroangestellte») und stand in drei Baby-Kollektionen.

  python3 automation/reha_texte_2712.py                    Probelauf
  SCHARF=1 python3 automation/reha_texte_2712.py           Sicherung → schreiben → zurücklesen
  SCHARF=1 python3 automation/reha_texte_2712.py --bildtexte   danach: alte Titel in den Bildtexten ersetzen
  SCHARF=1 python3 automation/reha_texte_2712.py --zurueck Rückweg aus dropship/reha-2712/sicherung.jsonl
"""
import fcntl, json, os, re, sys
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import heilversprechen_wache as hw  # noqa: E402
SCHARF = os.environ.get("SCHARF") == "1"
SICH = os.path.join(REPO, "dropship", "reha-2712", "sicherung.jsonl")
G = "gid://shopify/Product/"
Q = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title handle status tags descriptionHtml seo{title description}}}}"

# Feld «ersetze»: genaue Textstellen; «kopf»: ganzer Text vor dem Sorglos-Kasten bzw. den Produktdetails neu (nur Angaben aus Bild und bisherigem Text)
PLAN = {
 15509520712065: {"titel": "Schlafkissen mit 3D-Mulden für Kopf und Arme", "tags_weg": ["kat-kinder-baby", "sort-baby-kissen", "sort-baby-schlafen-kuscheln", "sort-kinder-baby"],
   "kopf": "<p>Dieses Schlafkissen für Erwachsene hat eingearbeitete Mulden für Kopf, Schulter und Arme. Wenn du auf der Seite oder auf dem Bauch schläfst, liegt der Arm in der seitlichen Vertiefung statt unter dem Kissen.</p>"
           "<h3>Das zeichnet es aus</h3><ul> <li>Masse: 30 × 48 × 10 cm</li> <li>Füllung aus Polystyrol-Schaumperlen</li> <li>Mehrere Farben</li> <li>Für Bett, Büro und Reise</li> </ul>"
           "<p>Nicht für Babys und Kleinkinder geeignet.</p>",
   "seo_d": "Schlafkissen für Erwachsene mit Mulden für Kopf, Schulter und Arme, 30 × 48 × 10 cm, mehrere Farben. Lieferung 10–20 Werktage, 30 Tage Rückgabe."},
 15501902512513: {"titel": "Gefütterte Herrenschuhe aus Leder mit Gummisohle",
   "kopf": "<p>Halbhohe Herrenschuhe aus zweilagigem Rindsleder, warm gefüttert und zum Schnüren. Die Gummisohle hat ein grobes Profil, der Absatz ist flach.</p>"
           "<h3>Das zeichnet es aus</h3><ul> <li>Obermaterial: Rindsleder</li> <li>Gummisohle mit Profil</li> <li>Grössen 38 bis 44</li> <li>In Braun und Khaki</li> </ul>",
   "seo_d": "Halbhohe Herrenschuhe aus Rindsleder, gefüttert, mit Gummisohle. Grössen 38–44 in Braun und Khaki. Lieferung 10–20 Werktage, 30 Tage Rückgabe."},
 16814870528391: {"titel": "Knie-Bandage mit Metallstützen und Klettgurten",
   "kopf": "<p>Schwarze Knie-Bandage aus Neopren für Sport und Alltag. Zwei Klettgurte halten sie oberhalb und unterhalb des Knies, die Kniescheibe bleibt durch die Öffnung frei.</p>"
           "<h3>Das zeichnet es aus</h3><ul> <li>Seitliche Metallstützen</li> <li>Zwei verstellbare Klettgurte</li> <li>Offene Kniescheibe</li> <li>Lieferumfang: 1 Bandage</li> </ul>"},
 15448784994689: {"ersetze": [("Ideal als Kompressionskleidungsstück nach Operationen oder für den täglichen Gebrauch, um eine schlankere Silhouette zu erzielen.", "Für den täglichen Gebrauch unter Kleidern und engen Hosen."),
                              ("<li>Ideal für die postoperative Kompression oder den Alltag</li>", "<li>Für den Alltag</li>")]},
 15523851764097: {"ersetze": [(" Das Gerät unterstützt die Rehabilitation von Bein- und Hüftverletzungen.", "")]},
 16612712350087: {"ersetze": [("Für das gezielte Training und die Rehabilitation der Beine zu Hause oder im Büro.", "Für das Training der Beine zu Hause oder im Büro.")],
                  "seo_d": "Pedaltrainer für die Beine, zu Hause oder im Büro. Magnetischer Widerstand, belastbar bis 130 kg. Lieferung 10–20 Werktage, 30 Tage Rückgabe."},
 16617694855559: {"ersetze": [("Für den Muskelaufbau und die Rehabilitation von Verletzungen ist dieser flexible Trainingsstab ein praktisches Gerät.", "Dieser flexible Trainingsstab ist für das Training von Händen und Armen gedacht."),
                              (" Er kann zur Unterstützung bei Beschwerden wie Tennis- oder Golferellenbogen eingesetzt werden.", "")],
                  "seo_d": "Flexibler Trainingsstab für Hände, Handgelenke, Unterarme und Schultern, ca. 500 g. Lieferung 10–20 Werktage, 30 Tage Rückgabe."},
 15455766544769: {"ersetze": [("Dieser Beinheber-Gurt unterstützt die Pflege von Menschen mit Hemiplegie oder Hüftgelenksproblemen. Er erleichtert das Anheben und Positionieren der Beine.", "Mit diesem Gurt mit Fussschlaufe hebst und bewegst du ein Bein mit den Händen, zum Beispiel beim Einsteigen ins Auto oder ins Bett.")]},
 16800063816071: {"ersetze": [("Nach einer Operation oder bei eingeschränkter Beweglichkeit hilft dir diese Anziehhilfe", "Wenn dir das Bücken schwerfällt, hilft dir diese Anziehhilfe")],
                  "seo_d": "Strumpfanziehhilfe mit Schaumstoffgriffen: Strümpfe und Socken anziehen, ohne dich zu bücken. Lieferung 10–20 Werktage, 30 Tage Rückgabe."},
 15497425617281: {"ersetze": [("ist ein spezialisiertes Fitnessgerät für Rehabilitation und Training zu Hause.", "ist ein Fitnessgerät für das Training zu Hause."),
                              (" und zu mobilisieren", ""), (" oder nach Verletzungen wieder fit zu werden", ""), ("Fitness- und Rehabilitationsbereich", "Fitnessbereich")],
                  "seo_d": "Schienbein- und Waden-Trainer für Hantelscheiben mit 25 oder 50 mm Loch, für das Training zu Hause. Lieferung 10–20 Werktage, 30 Tage Rückgabe."},
 16777998532999: {"ersetze": [("beim Klettern, Kraftsport oder zur Rehabilitation zuhause", "fürs Klettern, für Kraftsport und zuhause")],
                  "seo_d": "Für Hand- und Unterarmtraining beim Klettern, im Kraftsport und zuhause. 2 Griffbälle mit je 2 Bändern und 2 Haken."},
 16815240741255: {"ersetze": [("Ideal für Krafttraining und Rehabilitation.", "Für das Krafttraining."), ("<li>einsetzbar</li>", "")]},
 15450835714433: {"titel": "Dehnungsband mit Fussschlaufen für Yoga und Stretching",
                  "ersetze": [("Das Yoga Ligament Dehnungsband ist ein vielseitiges Trainingshilfsmittel, das speziell für Personen mit eingeschränkter Beweglichkeit oder zur Rehabilitation entwickelt wurde.", "Dieses Dehnungsband mit Fussschlaufe ist ein Trainingshilfsmittel für Yoga und Stretching."),
                              ("Ideal für das tägliche Training oder nach Verletzungen.", "Für das tägliche Training."), ("<li>Elastischer Massageeffekt, auch bei eingeschränktem Bewegungsumfang.</li>", "")]},
 16612764451207: {"ersetze": [(" Er kann auch beim Rehabilitationstraining eingesetzt werden.", ""), ("<li>Zur Körperhaltung und Formung</li>", "")]},
 15510917185921: {"titel": "Gewichtsmanschetten für Arme und Beine, 5 bis 10 kg", "ersetze": [("sind ideal für Rehabilitationsübungen, Lauftraining oder", "sind für Lauftraining, Gymnastik oder")],
                  "seo_d": "Gewichtsmanschetten von 5 bis 10 kg für Lauftraining, Gymnastik und Workout. Atmungsaktives Mesh. Lieferung 10–20 Werktage, 30 Tage Rückgabe."},
 15495068483969: {"titel": "Widerstandsbänder-Set für das Training zu Hause", "ersetze": [("Das elastische Rehabilitations-Trainingsset ist", "Dieses Set mit Widerstandsbändern ist"), ("auf Kraftaufbau, Flexibilität und Rehabilitation abzielen", "auf Kraft und Beweglichkeit abzielen"),
                              ("Ob für das tägliche Workout, zur Unterstützung nach Verletzungen oder einfach, um fit zu bleiben – dieses", "Ob für das tägliche Workout oder um fit zu bleiben – dieses"), ("<li>Vielseitiges Set für Rehabilitation und Fitness</li>", "<li>Vielseitiges Set für Fitness und Gymnastik</li>"), ("<li>Fördert Kraft, Flexibilität und Erholung</li>", "<li>Für Kraft und Beweglichkeit</li>")],
                  "seo_d": "Widerstandsbänder-Set aus TPE für das Training zu Hause, bis 82 kg Widerstand. Lieferung 10–20 Werktage, 30 Tage Rückgabe."},
 15520400933249: {"titel": "Nackenkissen in Knochenform, 23 × 14,5 × 10 cm", "ersetze": [("Dieses spezielle Physiotherapie-Kissen wurde entwickelt, um die Halswirbelsäule gezielt zu unterstützen und zu entlasten. Seine einzigartige Knochenform passt sich optimal an die Nackenpartie an und fördert eine korrekte Ausrichtung während des Liegens. Es ist als Einzelkissen konzipiert und eignet sich ideal für Personen, die gezielte Unterstützung für ihren Nacken suchen.", "Kleines Nackenkissen in Knochenform zum Liegen und Lesen. Die schmale Mitte liegt unter dem Nacken, die breiteren Enden halten den Kopf in der Mitte.")],
                  "seo_d": "Kleines Nackenkissen in Knochenform zum Liegen und Lesen, 23 × 14,5 × 10 cm, in Weiss und Schwarz. Lieferung 10–20 Werktage, 30 Tage Rückgabe."},
 15504106520961: {"titel": "Knie-Bandage mit seitlichen Stützen, links oder rechts", "ersetze": [("Diese Knie-Bandage wurde entwickelt, um dein Knie optimal zu unterstützen und zu schützen, insbesondere die vorderen Bänder. Sie ist ideal für sportliche Aktivitäten oder zur Unterstützung im Alltag.", "Diese Knie-Bandage gibt dem Knie beim Sport und im Alltag seitlichen Halt."), ("<li>Unterstützt die vorderen Kniebänder</li>", "")]},
}
VERBOTEN = re.compile(r"rehabilit|\breha\b|operation|postoperativ|heilungsprozess|hemipleg|tennis- oder golfer|zervikal|physiotherap|schutzschuh|für babys(?! und)|nach verletzungen", re.I)
ENDE = re.compile(r'<div class="ls-produktdetails"|<div style="background:#f7faf7')


def neu_bauen(n, p):
    d = n["descriptionHtml"]
    if "kopf" in p:
        m = ENDE.search(d)
        if not m:
            return None, "Sorglos-Kasten nicht gefunden"
        vorn = "<!-- ls-var-v1 -->" if d.lstrip().startswith("<!-- ls-var-v1 -->") else ""
        d = vorn + p["kopf"] + " " + d[m.start():]
    for alt, neu in p.get("ersetze", []):
        if alt not in d:
            return None, f"Stelle fehlt: {alt[:60]}"
        d = d.replace(alt, neu)
    e = {"id": n["id"], "descriptionHtml": re.sub(r"\s*<li>\s*</li>", "", d)}
    t = p.get("titel", n["title"])
    if t != n["title"]:
        e["title"] = t
    seo = {"title": f"{t} | LuxeStyle" if t != n["title"] else (n["seo"] or {}).get("title"), "description": p.get("seo_d", (n["seo"] or {}).get("description"))}
    if seo["description"] and n["title"] != t and n["title"] in seo["description"]:
        seo["description"] = seo["description"].replace(n["title"], t)
    if seo != n["seo"]:
        e["seo"] = seo
    m = VERBOTEN.search(re.sub(r"<[^>]+>", " ", e.get("title", t) + " . " + e["descriptionHtml"] + " . " + str(seo["description"] or "")))
    return (None, f"Versprechen noch da: {m.group(0)}") if m else (e, "")


def bildtexte():
    """Alter Titel im Bildtext → heutiger Titel (nur Produkte aus der Sicherung, deren Titel sich geändert hat)."""
    alt = {}
    for z in open(SICH, encoding="utf-8"):
        a = json.loads(z); alt.setdefault(a["id"], a["title"])
    ids, n, ok = list(alt), 0, 0
    for i in range(0, len(ids), 20):
        for x in hw.gql("query($i:[ID!]!){nodes(ids:$i){... on Product{id title media(first:50){nodes{id alt}}}}}", {"i": ids[i:i + 20]})["data"]["nodes"]:
            if not x or x["title"] == alt[x["id"]]:
                continue
            f = [{"id": m["id"], "alt": m["alt"].replace(alt[x["id"]], x["title"])} for m in x["media"]["nodes"] if alt[x["id"]] in (m.get("alt") or "")]
            n += len(f)
            for k in range(0, len(f) if SCHARF else 0, 25):
                r = hw.gql("mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){files{id alt} userErrors{message}}}", {"f": f[k:k + 25]})["data"]["fileUpdate"]
                ok += len(r["files"] or []) if not r["userErrors"] else 0
    print(f"BILDTEXTE: {n} fällig · {ok} geschrieben")
    return 0


def main():
    if "--bildtexte" in sys.argv:
        return bildtexte()
    mut = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id title tags descriptionHtml seo{title description}} userErrors{field message}}}"
    if "--zurueck" in sys.argv:
        for z in open(SICH, encoding="utf-8"):
            a = json.loads(z)
            if SCHARF:
                r = hw.gql(mut, {"p": {k: a[k] for k in ("id", "title", "descriptionHtml", "seo", "tags")}})["data"]["productUpdate"]
                print(a["title"], r["userErrors"] or "zurück")
        return 0
    with open("/tmp/lock_produkttext.lock", "w") as lk:
        if SCHARF:
            fcntl.flock(lk, fcntl.LOCK_EX)
        ns = {int(n["id"].rsplit("/", 1)[1]): n for n in hw.gql(Q, {"i": [G + str(i) for i in PLAN]})["data"]["nodes"] if n}
        ok = f = 0
        for i, p in PLAN.items():
            n = ns.get(i)
            if not n:
                print("fehlt", i); f += 1; continue
            e, warum = neu_bauen(n, p)
            if not e:
                print(f"  – {n['title'][:60]}: {warum}"); f += warum.startswith("Versprechen"); continue
            if p.get("tags_weg"):
                e["tags"] = [t for t in n["tags"] if t not in p["tags_weg"]]
            print(f"  {'✅' if SCHARF else '·'} {n['title'][:56]} → {e.get('title', '=')} | {','.join(k for k in e if k != 'id')}")
            if not SCHARF:
                ok += 1; continue
            with open(SICH, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(n, ensure_ascii=False) + "\n")
            r = hw.gql(mut, {"p": e})["data"]["productUpdate"]
            pr = r["product"] or {}
            if r["userErrors"] or pr.get("title") != e.get("title", n["title"]) or VERBOTEN.search(re.sub(r"<[^>]+>", " ", pr.get("descriptionHtml") or "")):
                print("    ⚠️", r["userErrors"] or "nicht zurückgelesen"); f += 1
            else:
                ok += 1
    print(f"REHA-TEXTE: {ok} {'geschrieben' if SCHARF else 'zu schreiben'} · {f} offen")
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main())
