#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_sie_form_kollektionen_0612.py — drei französische Geschenk-Kollektionstexte von Du-Form («tu») auf Sie-Form («vous») (06.12.2026, Landeseiten-QA Entscheid 5 / E5).

ANLASS: `dropship/LANDESEITEN-QA-0312-BERICHT.md` Entscheid 5: Policies, Handübersetzungen und `fr_uebersetzen.py` siezen («vous»), nur drei Geschenk-Kollektionen (verfasst 24.–28.11.) duzten:
`premium-geschenke` (body_html 7 Du-Formen, meta_title 2, meta_description «Découvre»), `weihnachtspyjama-familie` (body_html 3, alle drei FR-Felder `outdated` — der deutsche Text hatte sich danach geändert)
und die Kollektion, deren Handle im Bericht «geschenke-bis-chf-30» hiess. GEKLÄRT 06.12.: der echte Handle beginnt mit dem Geschenk-Emoji, `🎁-geschenke-bis-chf-30`
(`/collections/%F0%9F%8E%81-geschenke-bis-chf-30`, 400 Produkte, Regel Tag geschenkwelt-unter30) — ohne Emoji liefert collectionByIdentifier null.

VERFAHREN wie `fr_handuebersetzung_kollektionen_0212.py`: der französische Text entsteht aus dem HEUTIGEN deutschen, indem nur Textstücke ersetzt werden (Tags, Kommentare, Klassen byte-gleich, interne Links
bekommen /fr), jedes Feld läuft durch `fr_uebersetzen.pruefe()` (Tag-Folge, Zahlen, href, «jours ouvrés» nur wo «Werktage»), zusätzlich die Du-Formen-Prüfung dieser Datei (`du_formen`).
Ein Befund schreibt NICHTS (fail-closed). Registriert wird mit dem aktuellen Digest (danach `outdated=false`), Rücklesen Pflicht. Eigenes Ledger, damit `--zurueck` nur DIESE Schritte
zurückdreht (nicht das Ledger vom 01.12.): `dropship/alle-aufgaben-0612/qa_e5_fr_sie_form/ledger.jsonl`; die Vorher-Werte stehen zusätzlich lesbar in `vorher.json` daneben.

  python3 automation/fr_sie_form_kollektionen_0612.py [--text]          Trockenlauf (liest live, prüft, schreibt NICHTS; --text zeigt den sichtbaren Text)
  python3 automation/fr_sie_form_kollektionen_0612.py --live            schreibt (nur Felder, deren FR sich ändert), liest zurück
  python3 automation/fr_sie_form_kollektionen_0612.py --pruefen         nur lesen: Du-Formen, outdated, Deutsch-Reste je Kollektion
  python3 automation/fr_sie_form_kollektionen_0612.py --zurueck         stellt die Vorher-Werte aus dem Ledger wieder her
  python3 automation/fr_sie_form_kollektionen_0612.py --selbsttest      Köder (ohne Netz)
"""
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import fr_uebersetzen as f  # noqa: E402

ORDNER = os.path.join(REPO, "dropship", "alle-aufgaben-0612", "qa_e5_fr_sie_form")
LEDGER = os.path.join(ORDNER, "ledger.jsonl")
VORHER = os.path.join(ORDNER, "vorher.json")
f.LEDGER = LEDGER          # registrieren()/zurueck() dieses Laufs schreiben/lesen NUR hier (nicht ins Ledger vom 01.12.)

H30 = "\U0001F381-geschenke-bis-chf-30"

# ---------- Du-Formen (2. Person Singular) im SICHTBAREN französischen Text ----------
_DU_PRON = re.compile(r"\b(?:tu|toi|te|ta|tes|tien(?:s|ne|nes)?)\b|\bt[’']", re.I)
_TON = re.compile(r"\bton\b", re.I)
_TON_NOMEN = re.compile(r"(?:\ben|\bun|\ble|\bau|\bdu|\bce|\bmême|\bdans le)\s+$", re.I)      # «en ton argenté» = Farbton, kein Possessivum
# Nur Imperative/Formen, die kein Hauptwort sind (nicht «commande», «offre», «garde», «reste», «mesure», «annonce», «compare»…: «À partir d’une commande» ist Sie-Form)
_DU_VERB = re.compile(r"\b(?:découvre|decouvre|pense|regarde|vérifie|verifie|choisis|commence|cherche|consulte|prends|ajoute|trouve|profite|contacte|"
                      r"prépare|essaie|vois|peux|veux|achète|retourne|clique)\b", re.I)


def sichtbar(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def du_formen(html):
    """Liste der verdächtigen Wörter (Pronomen/Possessiva/typische Imperative der 2. Person Singular) im sichtbaren Text. Leer = Sie-Form."""
    t = sichtbar(html or "")
    treffer = [m.group(0) for m in _DU_PRON.finditer(t)]
    treffer += [m.group(0) for m in _DU_VERB.finditer(t)]
    for m in _TON.finditer(t):
        if not _TON_NOMEN.search(t[:m.start()]):
            treffer.append(m.group(0))
    return treffer


# ---------- die drei Kollektionen: deutscher Textstück → französisches (Sie-Form) ----------
KOLLEKTIONEN = {
    "c:premium-geschenke": {
        "meta_title": "Idées cadeaux par personne et par budget | LuxeStyle Suisse",
        "meta_description": "Découvrez des cadeaux pour le Secret Santa au bureau, pour une invitation et pour les enfants à Noël. Pour un petit budget : des idées jusqu’à CHF 30.",
        "ersetze": [
            ('''Beim Wichteln im Büro steht das Budget oft schon fest. Bei einem Geschenk für ein Kind hilft die Altersempfehlung auf der Produktseite. Wähle, für wen du suchst, oder stöbere direkt bei den kleinen Geschenken bis CHF 30.''',
             '''Pour un Secret Santa au bureau, le budget est souvent déjà fixé. Pour un cadeau destiné à un enfant, l’âge conseillé indiqué sur la fiche produit vous aide. Choisissez pour qui vous cherchez, ou parcourez directement les petits cadeaux jusqu’à CHF 30.'''),
            ('''<strong>Für wen?</strong> <a href="/collections/geschenke-fuer-sie">Für Sie</a> · <a href="/collections/geschenke-fuer-ihn">Für Ihn</a> · <a href="/collections/geschenke-fuer-kinder">Für Kinder</a>''',
             '''<strong>Pour qui ?</strong> <a href="/fr/collections/geschenke-fuer-sie">Pour elle</a> · <a href="/fr/collections/geschenke-fuer-ihn">Pour lui</a> · <a href="/fr/collections/geschenke-fuer-kinder">Pour les enfants</a>'''),
            ('''<strong>Weitere Ideen:</strong> <a href="/collections/%F0%9F%8E%81-geschenke-bis-chf-30">Geschenkideen bis CHF 30</a> · <a href="/collections/kleine-geschenke-mitbringsel">Wichteln &amp; Mitbringsel</a> · <a href="/collections/weihnachten-2026">Weihnachtsdeko</a> · <a href="/collections/adventskalender">Adventskalender</a> · <a href="/blogs/ratgeber/weihnachtsgeschenke-2026-schweiz-ideen">Ratgeber zu Weihnachtsgeschenken 2026</a>''',
             '''<strong>Plus d’idées :</strong> <a href="/fr/collections/%F0%9F%8E%81-geschenke-bis-chf-30">Idées cadeaux jusqu’à CHF 30</a> · <a href="/fr/collections/kleine-geschenke-mitbringsel">Secret Santa &amp; petits cadeaux d’invité</a> · <a href="/fr/collections/weihnachten-2026">Décorations de Noël</a> · <a href="/fr/collections/adventskalender">Calendriers de l’Avent</a> · <a href="/fr/blogs/ratgeber/weihnachtsgeschenke-2026-schweiz-ideen">Guide : cadeaux de Noël 2026</a>'''),
            ('''Für ein persönliches Geschenk kannst du <a href="/pages/selbst-gestalten">eine Tasse oder ein T-Shirt mit deinem eigenen Foto gestalten</a>. Die Vorschau zeigt dir, wo dein Motiv auf dem gewählten Artikel sitzt.''',
             '''Pour un cadeau personnel, vous pouvez <a href="/fr/pages/selbst-gestalten">personnaliser une tasse ou un t-shirt avec votre propre photo</a>. L’aperçu vous montre où se place votre motif sur l’article choisi.'''),
            ('''<strong>Wenn der Termin näher rückt</strong> · Entdecke <a href="/collections/spielzeug-ch-lager">Spielzeug ab Schweizer Lager</a>. Den voraussichtlichen Liefertermin siehst du direkt beim Artikel. Der <a href="/products/plusch-panda-15-cm-fga25867?variant=55970886648193">15\u00a0cm grosse Plüschpanda</a> ist ein kleines Geschenk. Altersempfehlung: ab 3 Jahren.''',
             '''<strong>Quand l’échéance approche</strong> · Découvrez les <a href="/fr/collections/spielzeug-ch-lager">jouets en stock en Suisse</a>. La date de livraison prévue figure directement sur l’article. Le <a href="/fr/products/plusch-panda-15-cm-fga25867?variant=55970886648193">panda en peluche de 15\u00a0cm</a> est un petit cadeau. Âge conseillé : dès 3 ans.'''),
        ],
    },
    "c:weihnachtspyjama-familie": {
        "meta_title": "Pyjama de Noël pour la famille & couples | LuxeStyle",
        "meta_description": "Pyjamas de Noël assortis pour la famille et les couples, pour papa, maman, enfants et bébé : élan, carreaux, rayures. Livraison en Suisse et au Liechtenstein.",
        "ersetze": [
            ('''Familien-Weihnachtspyjama und Partner-Weihnachtspyjama: gleiche Pyjamas für die ganze Familie – für den Weihnachtsmorgen, das Familienfoto oder als Geschenk. Die Sets gibt es in Grössen für Papa, Mama, Kinder und Baby, meist im selben Muster: Elch, Karo, Streifen oder Weihnachtsbaum.''',
             '''Pyjamas de Noël pour la famille et pour les couples : des pyjamas identiques pour toute la famille – pour le matin de Noël, la photo de famille ou en cadeau. Les sets existent en tailles pour papa, maman, enfants et bébé, le plus souvent dans le même motif : élan, carreaux, rayures ou sapin de Noël.'''),
            ("<h2>Worauf achten?</h2>", "<h2>À quoi faut-il faire attention ?</h2>"),
            ('''<strong>Grösse:</strong> Jede Person wählt ihre eigene Grösse im Auswahlfeld («Papa M», «Mama S», «Kind 4Y»). Die Mass-Tabelle steht auf der Produktseite.''',
             '''<strong>Taille :</strong> chaque personne choisit sa propre taille dans le champ de sélection (« Papa M », « Mama S », « Kind 4Y »). Le tableau des mesures figure sur la fiche produit.'''),
            ('''<strong>Passform:</strong> Asiatische Konfektion fällt oft kleiner aus – im Zweifel eine Nummer grösser.''',
             '''<strong>Coupe :</strong> les tailles asiatiques sont souvent plus petites – en cas de doute, prenez une taille au-dessus.'''),
            ('''<strong>Material:</strong> Baumwolle und Baumwollmischungen sind atmungsaktiv, Fleece und Flanell wärmen mehr. Das Material steht bei jedem Set.''',
             '''<strong>Matière :</strong> le coton et les mélanges de coton sont respirants, le polaire et la flanelle tiennent plus chaud. La matière est indiquée pour chaque set.'''),
            ('''<strong>Lieferzeit:</strong> Die meisten Sets kommen per Direktversand in 10–20 Werktagen. Eine Lieferung vor Weihnachten ist im Direktversand nicht garantiert; das voraussichtliche Lieferfenster steht auf der Produktseite.''',
             '''<strong>Délai de livraison :</strong> la plupart des sets arrivent en expédition directe en 10–20 jours ouvrés. Une livraison avant Noël n’est pas garantie en expédition directe ; la fenêtre de livraison prévue figure sur la fiche produit.'''),
            ('''Rückgabe innerhalb von 30 Tagen, Bezahlung mit TWINT, Karte oder Klarna.''',
             '''Retour dans les 30 jours, paiement par TWINT, carte ou Klarna.'''),
            ("<h2>Häufige Fragen</h2>", "<h2>Questions fréquentes</h2>"),
            ('''<h3>Welche Weihnachtspyjamas gibt es?</h3><p>Familien-Sets und Partnerlook-Pyjamas, dazu einzelne Pyjama-Sets und Hausanzüge. Die Motive reichen von Rentier und Elch über Weihnachtsbaum und Weihnachtsmann bis zu Karo- und Streifenmustern.</p>''',
             '''<h3>Quels pyjamas de Noël y a-t-il ?</h3><p>Des sets familiaux et des pyjamas assortis pour couples, ainsi que des sets de pyjama individuels et des tenues d’intérieur. Les motifs vont du renne et de l’élan au sapin de Noël et au père Noël, jusqu’aux motifs à carreaux et à rayures.</p>'''),
            ('''<h3>Gibt es Pyjamas für Eltern und Kinder im gleichen Muster?</h3><p>Viele Sets sind als Familien- oder Partnerlook gedacht, einzelne nennen Eltern, Kinder, Mutter oder Tochter im Titel. Jede Person wählt ihre eigene Grösse im Auswahlfeld; die Mass-Tabelle steht auf der Produktseite.</p>''',
             '''<h3>Existe-t-il des pyjamas pour parents et enfants dans le même motif ?</h3><p>De nombreux sets sont conçus comme look famille ou look couple ; certains mentionnent parents, enfants, mère ou fille dans le titre. Chaque personne choisit sa propre taille dans le champ de sélection ; le tableau des mesures figure sur la fiche produit.</p>'''),
            ('''<h3>Aus welchem Material sind die Pyjamas?</h3><p>Einzelne Artikel nennen Flanell oder Bambus-Baumwolle im Titel; das Material der übrigen steht bei jedem Set auf der Produktseite.</p>''',
             '''<h3>En quelle matière sont les pyjamas ?</h3><p>Certains articles mentionnent la flanelle ou le coton de bambou dans le titre ; la matière des autres figure sur la fiche produit de chaque set.</p>'''),
            ('''<h3>Was kostet ein Weihnachtspyjama?</h3><p>Ab CHF 14.90 bis CHF 155.90, der mittlere Einstiegspreis liegt bei CHF 17.40, und fast alle Artikel starten unter CHF 25. Ab CHF 50 Bestellwert nach Abzug von Rabatten ist der Versand in die Schweiz gratis, darunter kostet er CHF 7.</p>''',
             '''<h3>Combien coûte un pyjama de Noël ?</h3><p>De CHF 14.90 à CHF 155.90 ; le prix d’entrée médian est de CHF 17.40, et presque tous les articles commencent à moins de CHF 25. À partir d’une commande de CHF 50 après déduction des rabais, la livraison en Suisse est gratuite ; en dessous, elle coûte CHF 7.</p>'''),
            ('''<h3>Wie lange dauert die Lieferung, und kommt der Pyjama vor Weihnachten?</h3><p>In die Schweiz rechnest du im Direktversand mit 10–20 Werktagen, nach Liechtenstein mit 15–45 Tagen. Massgeblich ist das Lieferdatum auf der Produktseite. Eine Lieferung vor Weihnachten ist im Direktversand nicht garantiert.</p>''',
             '''<h3>Combien de temps dure la livraison, et le pyjama arrive-t-il avant Noël ?</h3><p>Pour la Suisse, comptez en expédition directe 10–20 jours ouvrés, pour le Liechtenstein 15–45 jours. La date de livraison indiquée sur la fiche produit fait foi. Une livraison avant Noël n’est pas garantie en expédition directe.</p>'''),
            ('''<h3>Kann ich einen Pyjama zurückgeben?</h3><p>Ja, unbenutzt und in der Originalverpackung innert 30 Tagen ab Erhalt. Melde die Rückgabe per E-Mail an info@luxestyle.ch; die Rücksendekosten trägst du, ausser bei einem Mangel oder einer Falschlieferung.</p>''',
             '''<h3>Puis-je retourner un pyjama ?</h3><p>Oui, inutilisé et dans son emballage d’origine, dans un délai de 30 jours à compter de la réception. Annoncez le retour par e-mail à info@luxestyle.ch ; les frais de retour sont à votre charge, sauf en cas de défaut ou d’erreur de livraison.</p>'''),
        ],
    },
    "c:" + H30: {
        "meta_description": "Une tasse à papillons pour la pause café ou un bracelet tressé ? Découvrez de petits cadeaux jusqu’à CHF 30 et choisissez le modèle qui vous convient.",
        "ersetze": [
            ('''Was schenkt man jemandem, der die Kaffeepause liebt? Die <a href="/products/keramiktasse-mit-schmetterlingsmuster-632400?variant=67681398522247">helle Tasse mit Schmetterlingsmotiv</a> ist eine Idee. Soll es lieber Schmuck sein, schau dir das <a href="/products/geflochtenes-lederarmband-mit-edelstahl-628500?variant=67789671170439">goldfarbene, geflochtene Armband in 19 cm</a> an. Beide Links öffnen die beschriebene Ausführung.''',
             '''Qu’offrir à quelqu’un qui aime sa pause café ? La <a href="/fr/products/keramiktasse-mit-schmetterlingsmuster-632400?variant=67681398522247">tasse claire à motif de papillons</a> est une idée. Si vous préférez un bijou, regardez le <a href="/fr/products/geflochtenes-lederarmband-mit-edelstahl-628500?variant=67789671170439">bracelet tressé doré de 19 cm</a>. Les deux liens ouvrent le modèle décrit.'''),
            ('''Wenn du die Farbe oder Grösse wechselst, prüfe den Preis der gewählten Variante. Den voraussichtlichen Liefertermin findest du beim Artikel.''',
             '''Si vous changez de couleur ou de taille, vérifiez le prix de la variante choisie. La date de livraison prévue figure sur l’article.'''),
            ('''Suchst du für einen bestimmten Anlass? Entdecke <a href="/collections/kleine-geschenke-mitbringsel">Wichtelgeschenke und Mitbringsel</a> oder stöbere bei den Geschenken <a href="/collections/geschenke-fuer-sie">für sie</a>, <a href="/collections/geschenke-fuer-ihn">für ihn</a> und <a href="/collections/geschenke-fuer-kinder">für Kinder</a>.''',
             '''Vous cherchez pour une occasion précise ? Découvrez les <a href="/fr/collections/kleine-geschenke-mitbringsel">cadeaux de Secret Santa et petits cadeaux d’invité</a> ou parcourez les cadeaux <a href="/fr/collections/geschenke-fuer-sie">pour elle</a>, <a href="/fr/collections/geschenke-fuer-ihn">pour lui</a> et <a href="/fr/collections/geschenke-fuer-kinder">pour les enfants</a>.'''),
            ('''Zur Übersicht: <a href="/collections/premium-geschenke">Geschenke &amp; Weihnachten</a>''',
             '''Vue d’ensemble : <a href="/fr/collections/premium-geschenke">Cadeaux &amp; Noël</a>'''),
        ],
    },
}


def bauen(qu, spez):
    """Aus dem heutigen deutschen body_html entsteht der französische: jedes Textstück muss GENAU EINMAL vorkommen."""
    body = qu["body_html"]
    for de, fr in spez["ersetze"]:
        if body.count(de) != 1:
            raise SystemExit(f"Textstück nicht genau einmal im deutschen Body ({body.count(de)}×): {de[:70]!r}")
        body = body.replace(de, fr)
    out = {"body_html": body}
    for k in ("meta_title", "meta_description", "title"):
        if k in spez:
            out[k] = spez[k]
    return out


def befunde_von(qu, fr):
    b = {k: f.pruefe(k, qu[k], v) for k, v in fr.items() if k in qu and f.pruefe(k, qu[k], v)}
    for k, v in fr.items():
        d = du_formen(v)
        if d:
            b.setdefault(k, []).append(f"Du-Formen {sorted(set(d))}")
    return b


def lesen_alle():
    return {h: f.lesen(h) for h in KOLLEKTIONEN}


def sichern(ps):
    """vorher.json NUR beim ersten Lauf (nie überschreiben): deutsche Werte + Digest + französische Werte + outdated. Öffentliche Shoptexte, keine Secrets/Kundendaten."""
    if os.path.exists(VORHER):
        return
    os.makedirs(ORDNER, exist_ok=True)
    out = {}
    for h, p in ps.items():
        tr = {x["key"]: x for x in p["translations"]}
        out[h] = {"id": p["id"], "handle": p["handle"],
                  "de": {k: {"value": v["value"], "digest": v["digest"]} for k, v in p["_tc"].items() if k != "handle"},
                  "fr": {k: {"value": v["value"], "outdated": v["outdated"]} for k, v in tr.items()}}
    with open(VORHER, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("Vorher-Stand gesichert:", os.path.relpath(VORHER, REPO))


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        return selbsttest()
    if "--zurueck" in a:
        f.zurueck()
        return 0
    live = "--live" in a
    ps = lesen_alle()
    fehlend = [h for h, p in ps.items() if not p]
    if fehlend:
        print("⚠️ Kollektion nicht gefunden:", fehlend)
        return 2
    if "--pruefen" in a:
        schlecht = 0
        for h, p in ps.items():
            tr = {x["key"]: x for x in p["translations"]}
            for k in ("title", "meta_title", "meta_description", "body_html"):
                if k not in tr:
                    continue
                d = du_formen(tr[k]["value"])
                rest = f.DEUTSCH.findall(re.sub(r"<[^>]+>", " ", tr[k]["value"]))
                if d or tr[k]["outdated"] or len(rest) >= 3:
                    schlecht += 1
                print(("⚠️ " if (d or tr[k]["outdated"] or len(rest) >= 3) else "ok ") + f"{h.encode('unicode_escape').decode()[2:40]:<38} {k:<17} outdated={tr[k]['outdated']} Du-Formen={len(d)} {sorted(set(d))[:5]}")
        print(f"FERTIG: {schlecht} Felder mit Befund")
        return 1 if schlecht else 0
    if live:
        sichern(ps)
    n_felder = 0
    for h, spez in KOLLEKTIONEN.items():
        p = ps[h]
        qu = f.quelle(p)
        if not {"title", "meta_title", "meta_description", "body_html"} <= set(qu):
            print("⚠️ Felder der Quelle weichen ab:", h, sorted(qu))
            continue
        fr = bauen(qu, spez)
        tr = {x["key"]: x for x in p["translations"]}
        b = befunde_von(qu, fr)
        if b:
            print("⚠️", h.encode("unicode_escape").decode(), b)
            continue
        # nur schreiben, was sich ändert (oder veraltet ist)
        fr = {k: v for k, v in fr.items() if not (k in tr and tr[k]["value"] == v and not tr[k]["outdated"])}
        if "--text" in a:
            for k, v in fr.items():
                print("=====", h.encode("unicode_escape").decode()[2:40], k, "\n", sichtbar(v) if k == "body_html" else v, f"[{len(v)} Zeichen]")
        if not fr:
            print("nichts zu tun:", h.encode("unicode_escape").decode())
            continue
        n = f.registrieren(p, fr, live)
        n_felder += n if live else len(fr)
        print(("geschrieben+zurückgelesen " if live else "geprüft (trocken) ") + h.encode("unicode_escape").decode()[2:40], sorted(fr), "· Du-Formen vorher:",
              {k: len(du_formen(tr[k]["value"])) for k in fr if k in tr})
    print(f"FERTIG: {n_felder} Felder {'geschrieben' if live else 'geprüft'}")
    return 0


def selbsttest():
    f_, z = [], [0]

    def gl(n, ist, soll):
        z[0] += 1
        if ist != soll:
            f_.append(f"{n}: {ist!r} ≠ {soll!r}")
    # Köder: echte Du-Formen aus den drei Vorher-Texten müssen anschlagen
    gl("Köder tu/ton/te", sorted(set(x.lower() for x in du_formen("<p>Si tu changes de couleur, vérifie le prix. L’aperçu te montre ton motif.</p>"))), ["te", "ton", "tu", "vérifie"])
    gl("Köder Imperativ Découvre", du_formen("<p>Découvre des idées</p>"), ["Découvre"])
    gl("Köder -tu (cherches-tu)", [x.lower() for x in du_formen("<p>Pour qui cherches-tu un cadeau ?</p>")], ["tu"])
    gl("Köder t’ (Elision)", du_formen("<p>Je t’invite</p>"), ["t’"])
    gl("Köder Meta «tes proches / ton budget»", sorted(x.lower() for x in du_formen("Idées cadeaux pour tes proches, selon ton budget")), ["tes", "ton"])
    gl("Köder: «commande» (Hauptwort) schlägt NICHT an", du_formen("<p>À partir d’une commande de CHF 50, la livraison est gratuite.</p>"), [])
    # Sie-Form und Farbton dürfen NICHT anschlagen
    gl("Sie-Form sauber", du_formen("<p>Choisissez pour qui vous cherchez. Vérifiez le prix, vous pouvez personnaliser votre motif.</p>"), [])
    gl("Farbton «en ton argenté» ist kein Possessivum", du_formen("<p>Vous pouvez choisir de nombreuses bagues en ton argenté ou doré.</p>"), [])
    gl("Tags/Attribute zählen nicht", du_formen('<a href="/fr/collections/tu-te-ton">Pour elle</a>'), [])
    # alle neuen Texte sind frei von Du-Formen (Selbsttest ohne Netz: die französischen Seiten der Tabelle)
    for h, spez in KOLLEKTIONEN.items():
        for k in ("meta_title", "meta_description"):
            if k in spez:
                gl(f"{h[:26]} {k} ohne Du-Formen", du_formen(spez[k]), [])
        for de, fr in spez["ersetze"]:
            gl(f"{h[:26]} Stück ohne Du-Formen: {fr[:30]!r}", du_formen(fr), [])
            gl(f"{h[:26]} Stück ohne «ß»: {fr[:30]!r}", "ß" in fr, False)
    # bauen() ist fail-closed: ein Textstück, das nicht im Deutschen steht, bricht ab
    try:
        bauen({"body_html": "<p>Hallo</p>"}, {"ersetze": [("Gar nicht da", "x")]})
        gl("bauen: fehlendes Stück bricht ab", "keine Ausnahme", "SystemExit")
    except SystemExit:
        gl("bauen: fehlendes Stück bricht ab", True, True)
    try:
        bauen({"body_html": "<p>a</p><p>a</p>"}, {"ersetze": [("<p>a</p>", "x")]})
        gl("bauen: mehrfaches Stück bricht ab", "keine Ausnahme", "SystemExit")
    except SystemExit:
        gl("bauen: mehrfaches Stück bricht ab", True, True)
    # Prüfung schlägt an: «jours ouvrés» ohne Werktage im Original, Zahl geändert, Tag fehlt, href ohne /fr erlaubt, falscher href nicht
    de = '<p>Bis CHF 30. <a href="/collections/x">Mehr</a></p>'
    gl("pruefe: sauber", f.pruefe("body_html", de, '<p>Jusqu’à CHF 30. <a href="/fr/collections/x">Plus</a></p>'), [])
    gl("pruefe: Zahl geändert", "Zahlen weichen ab" in f.pruefe("body_html", de, '<p>Jusqu’à CHF 40. <a href="/fr/collections/x">Plus</a></p>'), True)
    gl("pruefe: Tag fehlt", "Tag-Folge weicht ab" in f.pruefe("body_html", de, "<p>Jusqu’à CHF 30. Plus</p>"), True)
    gl("pruefe: falscher href", "href weicht ab" in f.pruefe("body_html", de, '<p>Jusqu’à CHF 30. <a href="/fr/collections/y">Plus</a></p>'), True)
    gl("pruefe: «jours ouvrés» ohne Werktage", any(x.startswith("Frist-Zusatz") for x in f.pruefe("body_html", de, '<p>Jusqu’à CHF 30 en 5 jours ouvrés. <a href="/fr/collections/x">Plus</a></p>')), True)
    # Ledger-Umlenkung: dieser Lauf schreibt NICHT ins Ledger vom 01.12.
    gl("Ledger umgelenkt", os.path.basename(f.LEDGER), "ledger.jsonl")
    if f_:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f_))
        return 1
    print(f"SELBSTTEST OK: {z[0]}/{z[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
