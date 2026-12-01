#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_artikel_rizinus_0112.py — Ratgeber «Rizinusöl-Wickel richtig anwenden» von Hand ins Französische (01.12.2026).

ANLASS: Meistbesuchte französische Landeseite der letzten 30 Tage (ShopifyQL, 14 von 88 Sitzungen auf /fr/…): /fr/blogs/ratgeber/
rizinusoel-wickel-anwendung-anleitung — der Artikel hatte KEINE fr-Übersetzung (Besucher lasen Deutsch). Er führt auf unser meistverkauftes
Produkt (Rizinusöl-Wickel). Groq-Tageskontingent war leer → von Hand.

Struktur garantiert: der französische Body entsteht aus dem deutschen, indem NUR die sichtbaren Textknoten (in Reihenfolge) ersetzt werden;
Tags, Styles, Bilder und Kommentare bleiben byte-gleich. Links bekommen /fr, Bild-alt-Texte und das JSON-LD (FAQPage) werden mit denselben
französischen Fragen/Antworten gefüllt. Medizinische Aussagen sind wortgetreu («Ritual, kein Heilmittel»), nichts hinzugefügt.

  python3 automation/fr_artikel_rizinus_0112.py [--live]
"""
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import fr_uebersetzen as f  # noqa: E402

HANDLE = "rizinusoel-wickel-anwendung-anleitung"
LEDGER = f.LEDGER

FAQ = [
    ("Qu'est-ce qu'une compresse à l'huile de ricin et à quoi sert-elle ?",
     "Une compresse à l'huile de ricin est un morceau de tissu imbibé d'huile de ricin et posé sur la peau. C'est un rituel de soin et de détente qui peut "
     "être agréable, par exemple chaud et calme. Ce n'est toutefois ni un remède, ni un dispositif médical, et cela ne remplace pas une consultation "
     "médicale en cas de troubles."),
    ("Quelle huile de ricin dois-je utiliser pour une compresse ?",
     "Pour une application sur la peau, choisissez une huile de ricin pressée à froid et non raffinée. L'huile pressée à froid conserve sa consistance "
     "typique, et l'huile non raffinée est jaunâtre avec une faible odeur de noisette. Veillez à ce qu'elle soit embouteillée en verre, ce qui facilite "
     "le versement et le nettoyage."),
    ("Comment utiliser correctement une compresse à l'huile de ricin ?",
     "Posez la compresse à plat, répartissez uniformément une à deux cuillères à soupe d'huile sur le côté intérieur, de sorte qu'elle soit humide mais "
     "sans dégouliner. Placez-la sur la peau, fermez-la sans serrer et reposez-vous 20 à 45 minutes, éventuellement avec une bouillotte par-dessus. "
     "Retirez ensuite les restes d'huile avec un tissu et rangez la compresse dans un sachet refermable ou un bocal."),
    ("Comment entretenir ma compresse à l'huile de ricin et quand ne faut-il pas l'utiliser ?",
     "Après environ 15 à 20 applications, lavez la compresse à la main avec du bicarbonate et une lessive douce et laissez-la sécher à l'air libre, car "
     "la couche PUL ne supporte pas la chaleur. Renoncez à l'application sur une peau blessée, irritée ou fraîchement opérée. Pendant la grossesse et "
     "l'allaitement, demandez d'abord un avis médical."),
]

# Textknoten 0..54 in Dokumentreihenfolge; Index 55 = JSON-LD (wird aus FAQ gebaut)
KNOTEN = [
    # 0
    "Les compresses à l'huile de ricin — « castor oil packs » en anglais — font depuis quelques années partie de nombreuses routines du soir. Le principe "
    "est simple : un peu d'huile sur un tissu, le tissu sur le ventre ou le cou, une demi-heure de repos. Mais quand on débute, on se pose toujours les "
    "mêmes trois questions : quelle huile, quelle compresse, et comment garder le tout propre. Ce guide y répond une par une.",
    "Vous trouverez ici la compresse réutilisable pour le ventre et la nuque :",   # 1
    "Voir la compresse à l'huile de ricin",                                         # 2
    "– l'huile n'est pas comprise dans la livraison.",                              # 3
    "Ce qu'est une compresse à l'huile de ricin — et ce qu'elle n'est pas",         # 4
    "Une compresse est un morceau de tissu imbibé d'huile de ricin et posé sur la peau. Rien de plus. C'est un",   # 5
    "rituel de soin et de détente",                                                 # 6
    ", pas un remède : les compresses à l'huile de ricin ne sont pas un dispositif médical, elles ne traitent aucune maladie et ne remplacent pas une "
    "consultation médicale. Si vous avez des troubles, votre place est chez le médecin, pas sous un tissu. Ce qu'une compresse peut faire, c'est être "
    "agréable — chaude, calme, une demi-heure sans écran.",                         # 7
    "L'huile : pressée à froid, non raffinée, en bouteille de verre",               # 8
    "L'huile de ricin est extraite des graines du ricin commun. Pour une application sur la peau, trois indications méritent un coup d'œil :",   # 9
    "Pressée à froid.",                                                             # 10
    "L'huile est obtenue sans chaleur et conserve ainsi sa consistance typique, légèrement collante.",   # 11
    "Non raffinée.",                                                                # 12
    "Une huile non purifiée est jaunâtre et dégage une faible odeur de noisette. Une huile totalement inodore et incolore a subi un traitement poussé.",   # 13
    "Bouteille en verre.",                                                          # 14
    "L'huile de ricin est épaisse et colle volontiers au plastique. Le verre permet de verser proprement et de se nettoyer sans résidu.",   # 15
    "Pour débuter, 60 ml suffisent. Selon la taille de la compresse, cela couvre environ dix à quinze applications, car le tissu retient l'huile et "
    "n'a pas besoin d'être réimbibé à chaque fois.",                                # 16
    "La compresse : pourquoi la matière est décisive",                              # 17
    "L'huile de ricin traverse presque tous les tissus et laisse des taches qui ne partent presque plus. C'est pourquoi les bonnes compresses se "
    "composent de deux couches :",                                                  # 18
    "À l'intérieur, du coton bio",                                                  # 19
    "— il absorbe l'huile et la restitue lentement à la peau.",                     # 20
    "À l'extérieur, du PUL",                                                        # 21
    "(laminé polyuréthane, la même matière que pour les couches lavables) — il protège le canapé, le lit et le pyjama de l'huile.",   # 22
    "Sans la couche extérieure, il faut mettre une serviette dessous, et celle-ci est perdue après trois applications. Les compresses réutilisables "
    "sont, pour cette raison précisément, plus pratiques que les lingettes jetables — et nettement moins chères sur une année.",   # 23
    "Ventre ou cou — deux formes",                                                  # 24
    "Pour le ventre, une compresse en forme de gilet a fait ses preuves : elle se noue, tient sans être retenue et ne glisse pas en position allongée. "
    "Pour la région du cou, il existe des compresses plus étroites, qui reposent librement et ne serrent rien. Si vous voulez essayer les deux, "
    "optez pour un set — c'est généralement moins cher que deux pièces séparées.",  # 25
    "Déroulement d'une application",                                                # 26
    "Poser la compresse à plat, côté intérieur vers le haut, et répartir uniformément une à deux cuillères à soupe d'huile. Elle doit être humide, "
    "sans dégouliner.",                                                             # 27
    "La poser sur la peau et la fermer sans serrer. Enfiler de vieux vêtements.",   # 28
    "Se reposer 20 à 45 minutes. Une bouillotte par-dessus rend le moment plus agréable.",   # 29
    "Retirer les restes avec un tissu ; si l'on veut, rincer à l'eau tiède.",       # 30
    "Ranger la compresse dans un sachet refermable ou un bocal — elle n'a pas besoin d'être lavée après chaque utilisation.",   # 31
    "Entretien et durée de conservation",                                           # 32
    "Après environ 15 à 20 applications, la compresse se lave à la main avec un peu de bicarbonate et une lessive douce, puis sèche à l'air libre — "
    "pas au sèche-linge, la couche PUL ne supporte pas la chaleur. L'huile elle-même se conserve environ un an, fermée et à l'abri de la lumière.",   # 33
    "Quand y renoncer",                                                             # 34
    "Pas sur une peau blessée, irritée ou fraîchement opérée. Pendant la grossesse et l'allaitement, demandez d'abord un avis médical. En cas de "
    "tendance aux allergies, testez une goutte dans le pli du coude 24 heures auparavant. Et encore une fois, car c'est la phrase la plus importante "
    "de ce texte : en cas de troubles, l'évaluation relève d'un cabinet médical.",  # 35
    "En bref",                                                                      # 36
    "Huile : pressée à froid, non raffinée, en bouteille de verre — 60 ml suffisent pour débuter.",   # 37
    "Compresse : coton bio à l'intérieur, PUL à l'extérieur, sinon le linge en souffre.",   # 38
    "Application : 20–45 minutes, puis retirer et conserver hermétiquement.",       # 39
    "C'est un rituel, pas un remède.",                                              # 40
    "👉 À découvrir dans la boutique :",                                            # 41
    "Compresse à l'huile de ricin réutilisable",                                    # 42
    "— compresse pour le ventre ou la nuque en tissu, avec boutons, velcro ou élastique, aussi en set (sans huile). Vous trouverez d'autres produits "
    "de soin sous",                                                                 # 43
    "Soins de la peau",                                                             # 44
    ".",                                                                            # 45
    "Questions fréquentes",                                                         # 46
    FAQ[0][0], FAQ[0][1],                                                           # 47, 48
    FAQ[1][0], FAQ[1][1],                                                           # 49, 50
    FAQ[2][0], FAQ[2][1],                                                           # 51, 52
    FAQ[3][0], FAQ[3][1],                                                           # 53, 54
    None,                                                                           # 55 JSON-LD
]

ALT = {
    "Rizinusöl-Wickel: Bauchwickel mit Knöpfen, Klett oder Gummiband, Nackenwickel und Set":
        "Compresse à l'huile de ricin : compresse ventre avec boutons, velcro ou élastique, compresse nuque et set",
    "Rizinusöl-Wickel in 3 Schritten: Einlage mit Öl beträufeln, um Bauch oder Nacken legen, Verschluss schliessen":
        "Compresse à l'huile de ricin en 3 étapes : imbiber l'insert d'huile, poser autour du ventre ou de la nuque, fermer",
}
HREF = {
    "/products/rizinusol-wickel-wiederverwendbar-bauch-nacken": "/fr/products/rizinusol-wickel-wiederverwendbar-bauch-nacken",
    "/collections/hautpflege": "/fr/collections/hautpflege",
}
TITEL = "Bien utiliser une compresse à l'huile de ricin : huile, matière et déroulement"
SUMMARY = "Quelle huile de ricin, quelle compresse, combien de temps — les trois questions du début, traitées sobrement. Sans promesse de guérison."


def fr_body(de):
    teile = re.split(r"(<[^>]+>)", de)
    out, n = [], 0
    for t in teile:
        if t.startswith("<") or not t.strip():
            out.append(t)
            continue
        lead = t[:len(t) - len(t.lstrip())]
        trail = t[len(t.rstrip()):]
        if n >= len(KNOTEN):
            raise SystemExit(f"mehr Textknoten als Übersetzungen ({n + 1})")
        if "FAQPage" in t:
            j = json.loads(t.strip())
            for i, q in enumerate(j["mainEntity"]):
                q["name"] = FAQ[i][0]
                q["acceptedAnswer"]["text"] = FAQ[i][1]
            neu = json.dumps(j, ensure_ascii=False)
        else:
            neu = KNOTEN[n]
            if neu is None:
                raise SystemExit(f"Knoten {n} hat keine Übersetzung")
        out.append(lead + neu + trail)
        n += 1
    if n != len(KNOTEN):
        raise SystemExit(f"Textknoten {n} ≠ Übersetzungen {len(KNOTEN)}")
    body = "".join(out)
    for a, b in ALT.items():
        if f'alt="{a}"' not in body:
            raise SystemExit(f"alt nicht gefunden: {a[:40]}")
        body = body.replace(f'alt="{a}"', f'alt="{b}"')
    for a, b in HREF.items():
        if f'href="{a}"' not in body:
            raise SystemExit(f"href nicht gefunden: {a}")
        body = body.replace(f'href="{a}"', f'href="{b}"')
    return body


def main():
    live = "--live" in sys.argv
    gql = f._gql()
    a = gql('query($q:String!){articles(first:1,query:$q){nodes{id handle body title summary translations(locale:"fr"){key value outdated}}}}',
            {"q": f"handle:{HANDLE}"})["articles"]["nodes"][0]
    tc = {x["key"]: x for x in gql('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key value digest}}}',
                                     {"i": a["id"]})["t"]["translatableContent"]}
    de = tc["body_html"]["value"]
    fr = {"title": TITEL, "body_html": fr_body(de), "summary_html": SUMMARY}
    # Struktur-Prüfung: die bewusst übersetzten alt-Texte werden für den Vergleich auf Deutsch zurückgesetzt (tags() normiert nur href)
    rueck = fr["body_html"]
    for a_de, a_fr in ALT.items():
        rueck = rueck.replace(f'alt="{a_fr}"', f'alt="{a_de}"')
    befund = {}
    b = f.pruefe("body_html", de, rueck)
    if b:
        befund["body_html"] = b
    # Titel/Zusammenfassung: nur Länge/Deutsch-Reste prüfen (Zahlen: keine)
    for k in ("title", "summary_html"):
        b = [x for x in f.pruefe("title", tc[k]["value"], fr[k]) if not x.startswith("Länge")]
        if b:
            befund[k] = b
    if befund:
        print("⚠️ Befunde:", befund)
        return 1
    os.makedirs("/tmp/fr_trocken", exist_ok=True)
    json.dump({"handle": HANDLE, "fr": fr}, open("/tmp/fr_trocken/artikel_rizinus.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not live:
        print("geprüft (trocken): Struktur/Zahlen/href ok; Ausgabe /tmp/fr_trocken/artikel_rizinus.json")
        return 0
    alt = {x["key"]: x["value"] for x in a["translations"]}
    eintr = [{"key": k, "value": v, "locale": "fr", "translatableContentDigest": tc[k]["digest"]} for k, v in fr.items()]
    r = gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}',
            {"id": a["id"], "t": eintr})["translationsRegister"]
    if r["userErrors"]:
        raise SystemExit(str(r["userErrors"])[:200])
    with open(LEDGER, "a", encoding="utf-8") as fh:
        for e in eintr:
            fh.write(json.dumps({"resourceId": a["id"], "handle": "artikel:" + HANDLE, "key": e["key"], "alt": alt.get(e["key"]), "neu": e["value"],
                                 "digest": e["translatableContentDigest"]}, ensure_ascii=False) + "\n")
    rl = {x["key"]: x for x in gql('query($i:ID!){t:translatableResource(resourceId:$i){translations(locale:"fr"){key value outdated}}}',
                                    {"i": a["id"]})["t"]["translations"]}
    fehler = [k for k, v in fr.items() if k not in rl or rl[k]["value"] != v or rl[k]["outdated"]]
    print("geschrieben+zurückgelesen" if not fehler else f"RÜCKLESEN WEICHT AB: {fehler}", len(fr), "Felder")
    return 0 if not fehler else 1


if __name__ == "__main__":
    sys.exit(main())
