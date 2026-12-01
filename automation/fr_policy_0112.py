#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_policy_0112.py — die zwei veralteten französischen Rechtstexte (Versandbedingungen, AGB/CGV) auf den heutigen deutschen Stand bringen (01.12.2026).

ANLASS: `fr_stand.py` meldete «Policies veraltet 2». Gelesen 01.12. (DE heute gegen FR vom 05.10. blockweise): die französischen Versandbedingungen
  · versprachen «Depuis l'entrepôt UE : 2–7 jours ouvrables» (EU-Lager-Versprechen, am 30.11. widerlegt, DE längst entfernt),
  · nannten «Depuis l'entrepôt suisse : 1–2 jours ouvrables» (DE heute: «meist 2–3 Werktage»),
  · kannten Liechtenstein nicht (CHF 14.90, ohne Gratisversand, 15–45 Tage) — das Liefergebiet war nur «Suisse».
  Die CGV kannten das Liefergebiet CH+LI, das FAGG-Rücktrittsrecht (LI, 14 Tage), die Gewährleistungsfrist und den Abschnitt Geschenkkarten nicht.
Eine veraltete Rechtsangabe in der Sprache der Kundin ist schlimmer als keine.

Vorgehen wie beim Ratgeber (fr_artikel_rizinus_0112.py): die französische Fassung entsteht aus der AKTUELLEN deutschen, indem NUR die sichtbaren
Textknoten (in Reihenfolge) ersetzt werden; Tags bleiben byte-gleich, interne Links bekommen /fr. Prüfung = fr_uebersetzen.pruefe() (Tag-Folge, Zahlen,
href, Deutsch-Reste, Länge). Ledger-Zeilen tragen alt/neu/digest (Rückweg `fr_uebersetzen.py --zurueck`).

  python3 automation/fr_policy_0112.py [--live]
"""
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import fr_uebersetzen as f  # noqa: E402

POLICIES = {
    "versand": "gid://shopify/ShopPolicy/50603786625",
    "agb": "gid://shopify/ShopPolicy/50587271553",
}

VERSAND = [
    "Conditions d'expédition",                                                                                     # 0
    "Vous trouverez ici tout ce qu'il faut savoir sur l'expédition de votre commande chez LuxeStyle – zone de livraison, frais, délais de livraison "
    "et ce qui se passe si, une fois, les choses ne se déroulent pas comme prévu. Nous donnons volontairement des indications réalistes, afin que vous "
    "sachiez à quoi vous en tenir.",                                                                               # 1
    "Zone de livraison",                                                                                           # 2
    "Nous livrons",                                                                                                # 3
    "en Suisse et au Liechtenstein",                                                                               # 4
    ". L'expédition vers d'autres pays (p. ex. dans l'UE ou aux États-Unis) n'est actuellement pas possible. Veuillez indiquer lors de la commande "
    "une adresse de livraison valide en Suisse ou au Liechtenstein.",                                              # 5
    "Frais d'expédition",                                                                                          # 6
    "Expédition standard gratuite à partir d'une valeur de commande de CHF 50.– après déduction des rabais",       # 7
    "(en Suisse).",                                                                                                # 8
    "Liechtenstein :",                                                                                             # 9
    "CHF 14.90 par commande, sans livraison gratuite.",                                                            # 10
    "Pour une valeur de commande (après déduction des rabais) inférieure à CHF 50.–, les frais d'expédition sont indiqués de manière transparente "
    "dans le panier et à la caisse, avant que vous ne validiez définitivement votre commande.",                    # 11
    "Délais de livraison",                                                                                         # 12
    "Nous livrons depuis différents entrepôts, et le délai de livraison dépend de la provenance de votre article. Chaque fiche produit indique le "
    "délai qui s'applique précisément à cet article :",                                                            # 13
    "Depuis l'entrepôt suisse (envoi express) :",                                                                  # 14
    "généralement",                                                                                                # 15
    "2&ndash;3 jours ouvrables",                                                                                   # 16
    " ; la date exacte figure sur la fiche produit et à la caisse.",                                               # 17
    "Impression à la commande",                                                                                    # 18
    "(articles personnalisés, posters, textiles) :",                                                               # 19
    "7&ndash;14 jours ouvrables",                                                                                  # 20
    ", production comprise.",                                                                                      # 21
    "Expédition directe depuis l'entrepôt du fournisseur",                                                         # 22
    "(la majeure partie de l'assortiment) :",                                                                      # 23
    "10&ndash;20 jours ouvrables",                                                                                 # 24
    ".",                                                                                                           # 25
    "Vers le Liechtenstein :",                                                                                     # 26
    "en règle générale",                                                                                           # 27
    "15–45 jours",                                                                                                 # 28
    "(ligne d'expédition propre, plus longue qu'en Suisse).",                                                      # 29
    "Les jours ouvrables vont du lundi au vendredi, à l'exception des jours fériés légaux. Les délais indiqués sont des valeurs indicatives et non "
    "des dates de livraison garanties. L'indication figurant sur la fiche produit fait foi.",                      # 30
    "Expédition directe depuis l'entrepôt du fournisseur",                                                         # 31
    "Remarque honnête : une grande partie de notre assortiment est expédiée directement depuis l'entrepôt de notre fournisseur &ndash; selon "
    "l'article, depuis l'UE ou d'outre-mer. Cela maintient nos prix équitables, mais implique les délais de",      # 32
    "10&ndash;20 jours ouvrables",                                                                                 # 33
    "indiqués ci-dessus et peut, dans certains cas, prendre encore",                                               # 34
    "plus de temps",                                                                                               # 35
    "&ndash; par exemple en cas de forte demande, de pénuries d'approvisionnement ou pendant les périodes de promotions et de fêtes.",   # 36
    "Si votre livraison devait être sensiblement retardée, nous vous informons",                                   # 37
    "proactivement par e-mail",                                                                                    # 38
    ". Vous n'avez donc pas besoin de nous relancer &ndash; nous vous contactons dès que nous savons que cela prendra plus de temps.",   # 39
    "Prestataires d'expédition",                                                                                   # 40
    "Pour la livraison, nous collaborons avec des prestataires d'expédition établis, en règle générale",          # 41
    "la Poste Suisse",                                                                                             # 42
    ",",                                                                                                           # 43
    "DHL",                                                                                                         # 44
    "ainsi que leurs entreprises partenaires. Le prestataire qui transporte votre envoi peut varier selon le produit et l'entrepôt.",    # 45
    "Suivi d'envoi",                                                                                               # 46
    "Dès que votre commande a été expédiée, vous recevez une",                                                     # 47
    "confirmation d'expédition par e-mail",                                                                        # 48
    ". Si elle est disponible pour l'envoi concerné, elle contient un lien vers le",                               # 49
    "suivi d'envoi (tracking)",                                                                                    # 50
    ", qui vous permet de consulter à tout moment le statut de votre livraison.",                                  # 51
    "Envois non distribuables",                                                                                    # 52
    "Veuillez vous assurer que votre adresse de livraison est complète et correcte. Si un envoi ne peut pas être distribué – par exemple en raison "
    "d'une adresse incomplète ou erronée, parce qu'il n'est pas retiré dans le délai au point de retrait ou parce que la réception a été refusée – "
    "le colis nous est retourné ou est renvoyé à l'expéditeur.",                                                   # 53
    "Dans un tel cas, nous vous contactons afin de clarifier la suite (nouvel envoi ou remboursement). Pour un nouvel envoi dû à une adresse erronée "
    "ou incomplète dont vous êtes responsable, des frais d'expédition peuvent à nouveau être facturés.",           # 54
    "Contact",                                                                                                     # 55
    "Vous avez des questions sur votre livraison ou sur le statut de l'expédition ? Écrivez-nous à tout moment – nous vous aidons volontiers :",   # 56
    "LuxeStyle",                                                                                                   # 57
    "Hühnerhubelstrasse 37, 3123 Belp, Suisse",                                                                    # 58
    "E-mail :",                                                                                                    # 59
    "info@luxestyle.ch",                                                                                           # 60
    "Téléphone : +41 79 538 28 14",                                                                                # 61
]

AGB = [
    "CONDITIONS GÉNÉRALES DE VENTE (CGV)",                                                                         # 0
    "État au 5 octobre 2026",                                                                                      # 1
    "1. CHAMP D'APPLICATION",                                                                                      # 2
    "Les présentes conditions générales de vente (CGV) s'appliquent à toutes les commandes passées via la boutique en ligne de LuxeStyle CH à l'adresse",   # 3
    "https://luxestyle.ch",                                                                                        # 4
    ". En passant une commande, vous acceptez les présentes CGV.",                                                 # 5
    "2. VENDEUR",                                                                                                  # 6
    "LuxeStyle CH",                                                                                                # 7
    "Titulaire : Alleng Chour",                                                                                    # 8
    "Hühnerhubelstrasse 37",                                                                                       # 9
    "3123 Belp, Suisse",                                                                                           # 10
    "E-mail : info@luxestyle.ch",                                                                                  # 11
    "Téléphone : 0795382814",                                                                                      # 12
    "3. CONCLUSION DU CONTRAT",                                                                                    # 13
    "La présentation des produits dans la boutique en ligne ne constitue pas une offre juridiquement contraignante, mais une invitation à commander. "
    "En cliquant sur le bouton « Acheter maintenant », vous passez une commande ferme pour les articles contenus dans votre panier.",   # 14
    "Le contrat de vente est conclu dès que nous acceptons votre commande par e-mail (confirmation de commande). Un accusé de réception automatique "
    "de la commande ne constitue pas encore une acceptation du contrat.",                                          # 15
    "4. PRIX ET PAIEMENT",                                                                                         # 16
    "Tous les prix s'entendent en francs suisses (CHF), TVA éventuelle comprise (dans la mesure où nous sommes assujettis à la TVA). Les frais "
    "d'expédition sont indiqués séparément à la caisse.",                                                          # 17
    "Moyens de paiement acceptés :",                                                                               # 18
    "carte de crédit (Visa, Mastercard, American Express), TWINT, PayPal, Klarna, Apple Pay, Google Pay (selon disponibilité).",   # 19
    "Le paiement s'effectue à l'avance ou par l'intermédiaire du prestataire de paiement choisi.",                 # 20
    "5. LIVRAISON",                                                                                                # 21
    "La livraison a lieu à l'adresse que vous avez indiquée en Suisse ou au Liechtenstein. Vous trouverez les détails sur les délais de livraison et "
    "les frais d'expédition dans nos",                                                                             # 22
    "conditions d'expédition",                                                                                     # 23
    ".",                                                                                                           # 24
    "En cas d'indisponibilité temporaire d'un produit, nous vous en informons sans délai. Les paiements déjà effectués sont remboursés immédiatement.",   # 25
    "6. RÉSERVE DE PROPRIÉTÉ",                                                                                     # 26
    "La marchandise livrée reste notre propriété jusqu'au paiement intégral.",                                     # 27
    "7. RETOUR",                                                                                                   # 28
    "Notre",                                                                                                       # 29
    "politique de retour",                                                                                         # 30
    " s'applique. Pour les clientes et clients en Suisse et au Liechtenstein, nous accordons volontairement un droit de retour de 30 jours. Pour les "
    "consommatrices et consommateurs au Liechtenstein, le droit de rétractation légal de 14 jours à compter de la réception de la marchandise, prévu "
    "par la loi sur les contrats à distance et hors établissement (FAGG), s'applique en outre. Pour les articles personnalisés, les règles particulières "
    "de la section « Articles personnalisés » de la politique de retour s'appliquent ; pour les articles fabriqués selon vos indications, il n'existe "
    "pas de droit de rétractation, y compris au Liechtenstein (art. 19 al. 1 let. c FAGG).",                       # 31
    "8. GARANTIE",                                                                                                 # 32
    "Les dispositions légales du Code suisse des obligations (CO art. 197 ss) s'appliquent. En cas de défaut, veuillez nous en informer dans un délai "
    "de 30 jours à compter de la réception de la marchandise à l'adresse info@luxestyle.ch. Pour les articles personnalisés, nous vous prions de "
    "nous le signaler dans un délai de 30 jours à compter de la réception (pour un colis qui n'arrive pas : jusqu'à 30 jours après la date de livraison "
    "prévue). Si vous ne découvrez un défaut que plus tard, nous vous prions de nous le signaler immédiatement après sa découverte. Vos droits légaux en cas "
    "de défaut demeurent réservés.",                                                                               # 33
    "9. RESPONSABILITÉ",                                                                                           # 34
    "Nous répondons sans limitation en cas d'intention et de négligence grave, ainsi que des dommages résultant d'une atteinte à la vie, à "
    "l'intégrité corporelle ou à la santé.",                                                                       # 35
    "Pour le surplus, notre responsabilité est limitée – dans la mesure permise par la loi – au dommage prévisible et typique du contrat. Toute "
    "responsabilité pour les dommages indirects, le manque à gagner ou les dommages consécutifs est exclue.",     # 36
    "10. PROTECTION DES DONNÉES",                                                                                  # 37
    "Vous trouverez des informations sur le traitement de vos données personnelles dans notre",                    # 38
    "politique de confidentialité",                                                                                # 39
    ".",                                                                                                           # 40
    "11. DROITS D'AUTEUR",                                                                                         # 41
    "Tous les contenus de la boutique (textes, images, logos, mises en page) sont protégés par le droit d'auteur. Toute utilisation en dehors des "
    "limites légales requiert notre accord écrit.",                                                                # 42
    "12. DISPOSITIONS FINALES",                                                                                    # 43
    "Le droit suisse s'applique, à l'exclusion de la Convention des Nations Unies sur les contrats de vente internationale de marchandises (CISG). "
    "Le for est à Berne (Suisse), sauf si des dispositions légales impératives prescrivent un autre for.",         # 44
    "Si une disposition des présentes CGV devait être nulle, la validité des autres dispositions n'en est pas affectée. La disposition nulle est "
    "remplacée par la réglementation légale.",                                                                     # 45
    "13. MODIFICATIONS DES CGV",                                                                                   # 46
    "Nous nous réservons le droit d'adapter les présentes CGV à tout moment. Pour les commandes existantes, la version en vigueur au moment de la "
    "commande s'applique.",                                                                                        # 47
    "Les présentes CGV ne constituent pas un conseil juridique. Pour des questions juridiques individuelles, veuillez vous adresser à un avocat.",   # 48
    "Cartes cadeaux",                                                                                              # 49
    "Les cartes cadeaux sont envoyées par e-mail et peuvent être utilisées sur luxestyle.ch pour tous les articles, également en plusieurs achats. "
    "Les cartes cadeaux n'expirent pas. Un paiement en espèces ou un remboursement du solde est exclu, sauf si la loi l'impose. Nous déclinons toute "
    "responsabilité en cas de perte de codes ; contactez info@luxestyle.ch, nous bloquerons le code et en émettrons un nouveau sur justificatif.",   # 50
]

TEXTE = {"versand": VERSAND, "agb": AGB}


def bauen(de, knoten):
    teile = re.split(r"(<[^>]+>)", de)
    out, n = [], 0
    for t in teile:
        if t.startswith("<") or not t.strip():
            out.append(t)
            continue
        if n >= len(knoten):
            raise SystemExit(f"mehr deutsche Textknoten als Übersetzungen (ab {n})")
        lead = t[:len(t) - len(t.lstrip())]
        trail = t[len(t.rstrip()):]
        out.append(lead + knoten[n] + trail)
        n += 1
    if n != len(knoten):
        raise SystemExit(f"Textknoten {n} ≠ Übersetzungen {len(knoten)}")
    body = "".join(out)
    # interne Links bekommen /fr (nur Pfade, die mit «/» beginnen und nicht schon /fr/ tragen)
    return re.sub(r'href="/(?!fr/)([^"]*)"', r'href="/fr/\1"', body)


def main():
    live = "--live" in sys.argv
    gql = f._gql()
    bericht, ok = [], True
    for name, rid in POLICIES.items():
        d = gql('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key value digest} translations(locale:"fr"){key value outdated}}}',
                {"i": rid})["t"]
        de = next(c for c in d["translatableContent"] if c["key"] == "body")
        alt = next((x for x in d["translations"] if x["key"] == "body"), None)
        fr = bauen(de["value"], TEXTE[name])
        befund = f.pruefe("body_html", de["value"], fr)
        print(f"{name}: DE {len(de['value'])} → FR {len(fr)} Zeichen · Befunde: {befund or 'keine'} · alt veraltet: {alt['outdated'] if alt else 'keine fr'}")
        if befund:
            ok = False
            continue
        os.makedirs("/tmp/fr_trocken", exist_ok=True)
        open(f"/tmp/fr_trocken/policy_{name}.html", "w", encoding="utf-8").write(fr)
        if not live:
            continue
        r = gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}',
                {"id": rid, "t": [{"key": "body", "value": fr, "locale": "fr", "translatableContentDigest": de["digest"]}]})["translationsRegister"]
        if r["userErrors"]:
            print("  FEHLER", r["userErrors"])
            ok = False
            continue
        with open(f.LEDGER, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"resourceId": rid, "handle": "policy:" + name, "key": "body", "alt": alt["value"] if alt else None, "neu": fr,
                                 "digest": de["digest"]}, ensure_ascii=False) + "\n")
        rl = next((x for x in gql('query($i:ID!){t:translatableResource(resourceId:$i){translations(locale:"fr"){key value outdated}}}',
                                  {"i": rid})["t"]["translations"] if x["key"] == "body"), None)
        gut = bool(rl and rl["value"] == fr and not rl["outdated"])
        print("  geschrieben + zurückgelesen:", "ja" if gut else "ABWEICHUNG")
        ok = ok and gut
    if not live:
        print("trocken — nichts geschrieben (--live schreibt); Ausgabe /tmp/fr_trocken/policy_*.html")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
