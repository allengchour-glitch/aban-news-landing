#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""chatgpt_landeseiten_2712.py — die Landeseiten der ChatGPT-Besuche verbessern (27.12.2026).

MESSUNG (ShopifyQL 27.12. ~20:40 UTC, utm_source=chatgpt.com, Menschen, 90 T; Sitzungen/Absprung/Warenkörbe/Käufe): pc-gaming 19/74 %/0/0 ·
damen-jacken-kunstfell 18/39 %/4/1 · personalisierte-ketten 12/25 %/4/0 · kinder-familien-looks 12/25 %/2/0 · kochutensilien-sets 10/40 %/1/0 ·
kinder-familie-weihnachten 8/13 %/2/0. Die Zahlen sind klein; begründet sind die Änderungen mit dem, was am Handy (390 × 844) zu sehen ist:
der Kopf zeigt EINE Zeile (~42 Zeichen) und nirgends steht im ersten Bildschirm die Lieferzeit, auf fünf von sechs Seiten auch kein Preis.

SECHS TEILE (einzeln wählbar: NUR=kopf,tags,bild,reihe,seo,ratgeber):
  kopf      Erster Satz «Ab CHF x, Lieferung in 10–20 Werktagen.» auf den 6 Kollektionen, DE + FR. pc-gaming und kochutensilien-sets bekommen dazu
            die fehlende ganze FR-Beschreibung. Weihnachts-Looks: zeitloser Text + Weg zu den Looks für das ganze Jahr.
  tags      Artikel, bei denen nur Kinder- oder nur Erwachsenengrössen wählbar sind, aus den zwei Familien-Seiten nehmen (Regel familien_fehlt()
            aus kollektion_landing_1612.py; der Tageslauf MELDET sie nur).
  bild      Zwei gut bewertete Küchensets zeigen als Hauptbild nur einen Wender bzw. nur Griffe → vorhandenes Bild mit dem ganzen Set nach vorn.
  reihe     Vordere Plätze auf 4 Kollektionen (bewertete, bezahlbare, zeitlose Ware vorn). kochutensilien-sets erfüllt danach ko_top12().
  seo       Meta-Beschreibung mit Preis und Lieferzeit, DE + FR (5 Kollektionen).
  ratgeber  Rizinusöl-Ratgeber: Weg zum Produkt über dem ersten Absatz, Lieferzeit und Versand in der Produktkarte, Kartenbild 110 px fest, DE + FR.
KEINE Preisänderung, keine Bewertung erfunden, keine Verknappung, kein Rabatt.

WER SONST DORT SCHREIBT
  kollektion_landing_1612.py --wache (FIX=1, täglich): Einleitung der zwei Familien-Seiten.   koll_seo_1712.py --wache (FIX=1, täglich): Einleitung +
  SEO von personalisierte-ketten. Beide setzen IHREN Text wieder ein → sie müssen die Vorlagen aus DIESER Datei lesen (Patch
  dropship/chatgpt-landeseiten-2712/waechter.patch). Ohne Patch verweigert SCHARF=1 die drei Seiten (Teil kopf). «ab CHF» der übrigen drei Seiten und die Meta-Preise
  hält `FIX=1 --wache` dieser Datei aktuell.

  python3 automation/chatgpt_landeseiten_2712.py              # Probelauf: vorher/nachher je Feld, schreibt nichts
  SCHARF=1 python3 automation/chatgpt_landeseiten_2712.py     # Sicherung dropship/chatgpt-landeseiten-2712/sicherung.json, schreiben, zurücklesen
  python3 automation/chatgpt_landeseiten_2712.py --wache      # nur lesen, Exit 1 bei Befund; FIX=1 zieht «ab CHF» nach
  python3 automation/chatgpt_landeseiten_2712.py --sichern    # liest nur den Shop und schreibt sicherung.json — VOR waechter.patch, sonst sichert ein späterer Lauf den schon neuen Text
  python3 automation/chatgpt_landeseiten_2712.py --zurueck    # Probelauf des Rückwegs; mit SCHARF=1 ausführen. Vorher waechter.patch rückwärts (sonst schreiben die Tageswächter
                                                              # wieder die neuen Köpfe). Texte, die inzwischen jemand anderes geändert hat, bleiben stehen (ERZWINGE=1 überschreibt).
  python3 automation/chatgpt_landeseiten_2712.py --selbsttest # ohne Netz
"""
import html as _html, json, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
if HIER not in sys.path:
    sys.path.insert(0, HIER)
ORDNER = os.path.join(REPO, "dropship", "chatgpt-landeseiten-2712")
SICH = os.path.join(ORDNER, "sicherung.json")
QUITTUNG = os.path.join(REPO, "dropship", "_textbild_geprueft.txt")
TEILE = ("kopf", "tags", "bild", "reihe", "seo", "ratgeber")
GP = "gid://shopify/Product/"
MA, ME = "<!--lx-chatgpt-2712-->", "<!--/lx-chatgpt-2712-->"
BLOCK = re.compile(re.escape(MA) + r".*?" + re.escape(ME) + r"\n?", re.S)

V_DE = "Der Versand in die Schweiz kostet CHF 4.90, ab CHF 50 Bestellwert nach Abzug von Rabatten ist er gratis"
V_FR = "La livraison en Suisse coûte CHF 4.90 et elle est offerte dès CHF 50 de commande après déduction des rabais"

# ───────────── Teil kopf: eigene Blöcke (diese Datei ist der einzige Schreiber) ─────────────
KOPF = {
    "pc-gaming": {
        "zaehlt": r"maus|tastatur|headset|mikrofon", "zaehlt_nicht": r"sticker",
        "de": "<p>Ab CHF {ab}, Lieferung in 10–20 Werktagen. Zubehör für deinen Gaming-PC: Mäuse, Tastaturen, Headsets, Mikrofone und Mauspads. " + V_DE + ".</p>",
        "fr": "<p>Dès CHF {ab}, livraison en 10 à 20 jours ouvrables. Accessoires pour votre PC de jeu : souris, claviers, casques, micros et tapis de souris. " + V_FR + ".</p>",
    },
    "kochutensilien-sets": {
        "zaehlt": r"set\b|teilig|\d+er", "zaehlt_nicht": r"back|schüssel|ofenhandschuh",
        "de": "<p>Ab CHF {ab}, Lieferung in 10–20 Werktagen. Küchenhelfer-Sets aus Silikon, Holz oder Edelstahl. " + V_DE + ".</p>",
        "fr": "<p>Dès CHF {ab}, livraison en 10 à 20 jours ouvrables. Sets d’ustensiles de cuisine en silicone, en bois ou en acier inoxydable. " + V_FR + ".</p>",
    },
    "damen-jacken-kunstfell": {
        "zaehlt": r".", "zaehlt_nicht": r"(?!)",
        "de": "<p>Ab CHF {ab}, Lieferung in 10–20 Werktagen. Fell- und Plüschjacken für Damen, kurz bis lang. " + V_DE + ".</p>",
        "fr": "<p>Dès CHF {ab}, livraison en 10 à 20 jours ouvrables. Vestes effet fourrure et en peluche pour femme, courtes ou longues. " + V_FR + ".</p>",
    },
}

# ───────────── Vorlagen für die zwei Tageswächter (sie lesen sie von hier, s. waechter.patch) ─────────────
LANDING_INTRO = {   # kollektion_landing_1612.INTRO.update(…) — Platzhalter {ab}, {xmas_de}, {xmas_fr} wie dort
    "kinder-familien-looks": {
        "de": ("<p><strong>Ab CHF {ab}, Lieferung in 10–20 Werktagen.</strong> Partnerlook für Eltern und Kinder: Der Preis gilt meist für ein Teil in einer Grösse. "
               "Für jede Person wählst du die eigene Grösse im Auswahlfeld (zum Beispiel «Mama M» oder «Kinder 2Y») und legst sie einzeln in den Warenkorb, die "
               "Masstabelle steht auf der Produktseite. " + V_DE + ". Die Artikel kommen im Direktversand{xmas_de}, das voraussichtliche Lieferdatum steht bei jedem Artikel.</p>"),
        "fr": ("<p><strong>Dès CHF {ab}, livraison en 10 à 20 jours ouvrables.</strong> Looks assortis pour parents et enfants : le prix s’entend le plus souvent pour une "
               "pièce dans une taille. Choisissez la taille de chaque personne dans le sélecteur (par exemple maman M ou enfant 2 ans) et ajoutez-la séparément au panier ; "
               "le guide des tailles figure sur la fiche produit. " + V_FR + ". Les articles arrivent en envoi direct{xmas_fr}, la date de livraison estimée figure sur chaque article.</p>"),
    },
    "kinder-familie-weihnachten": {
        "de": ("<p><strong>Ab CHF {ab}, Lieferung in 10–20 Werktagen.</strong> Weihnachts-Partnerlooks für das nächste Fest: Pyjamas, Hausanzüge und Hoodies im gleichen "
               "Muster für Eltern und Kinder. Für jede Person wählst du die eigene Grösse im Auswahlfeld und legst sie einzeln in den Warenkorb. " + V_DE + ". Die Looks "
               "kommen im Direktversand{xmas_de}.</p>"),
        "fr": ("<p><strong>Dès CHF {ab}, livraison en 10 à 20 jours ouvrables.</strong> Looks de Noël assortis pour la prochaine fête : pyjamas, ensembles d’intérieur et "
               "sweats à capuche au même motif pour parents et enfants. Choisissez la taille de chaque personne dans le sélecteur et ajoutez-la séparément au panier. " + V_FR +
               ". Les looks arrivent en envoi direct{xmas_fr}.</p>"),
    },
}
KETTEN = {          # koll_seo_1712.PLAN["personalisierte-ketten"].update(…) — Text und Meta der Live-Fassung vom 27.12. 09:49 UTC, Lieferzeit neu vorn
    "de": ("<p><strong>Ab CHF {ab}, Lieferung in 10–20 Werktagen.</strong> Personalisierte Ketten mit deinem Buchstaben: Bei den meisten Modellen wählst du ihn direkt auf "
           "der Produktseite, und das Foto wechselt mit. " + V_DE + ".</p>"),
    "fr": ("<p><strong>Dès CHF {ab}, livraison en 10 à 20 jours ouvrables.</strong> Colliers personnalisés avec votre lettre : pour la plupart des modèles, vous la choisissez "
           "directement sur la page du produit, et la photo change avec votre choix. " + V_FR + ".</p>"),
    "titel": "Personalisierte Ketten mit Buchstaben | LuxeStyle CH",
    "meta": "Halsketten mit deinem Buchstaben ab CHF {ab}: direkt auf der Seite wählen, das Foto wechselt mit. Versand Schweiz CHF 4.90, ab CHF 50 gratis.",
}
FREMD = {"kinder-familien-looks": "kollektion_landing_1612", "kinder-familie-weihnachten": "kollektion_landing_1612", "personalisierte-ketten": "koll_seo_1712"}

# feste Satz-Ersetzungen im Rest des Textes (müssen genau 1× da sein, sonst Abbruch für diese Kollektion)
SAETZE = {
    "kinder-familien-looks": {
        "de": [(" Dazu viele Weihnachts-Looks.</p>", " Motive für das nächste Fest stehen bei den <a href=\"/collections/kinder-familie-weihnachten\">Weihnachts-Looks</a>.</p>")],
        "fr": [(", dont de nombreux looks de Noël.</p>", ". Les motifs pour la prochaine fête se trouvent sous <a href=\"/fr/collections/kinder-familie-weihnachten\">Looks de Noël</a>.</p>")],
    },
    "kinder-familie-weihnachten": {
        "de": [("<p>Weihnachts-Looks aus unserer Auswahl «Familien-Looks» für Kinder.</p>",
                "<p>Partnerlooks für das ganze Jahr, ohne Weihnachtsmotiv, findest du bei den <a href=\"/collections/kinder-familien-looks\">Familien-Looks</a>.</p>")],
        "fr": [("<p>Looks de Noël issus de notre sélection « Looks de famille » pour enfants.</p>",
                "<p>Pour des looks assortis toute l’année, sans motif de Noël, voyez les <a href=\"/fr/collections/kinder-familien-looks\">Looks de famille</a>.</p>")],
    },
}
# ganze FR-Beschreibung, wo sie fehlt (Übersetzung des DE-Textes vom 27.12.2026; Beträge, Überschriften und Links müssen zum DE-Text passen, sonst Abbruch)
FR_BODY = {
    "pc-gaming": """<p>Vous trouvez ici des accessoires de jeu pour PC, pour la saisie, la communication et le son : souris, claviers, micros et casques. Choisissez d’abord le type de produit, puis comparez les connexions et la version exacte avec votre ordinateur.</p>
<h2>Quel équipement cherchez-vous ?</h2><ul>
<li>
<strong>Souris et clavier :</strong> vérifiez la forme, la connexion et, pour les claviers, la disposition des touches indiquée expressément. L’éclairage et les fonctions des touches valent pour chaque modèle.</li>
<li>
<strong>Micro :</strong> comparez les connexions décrites, le montage et les pièces comprises.</li>
<li>
<strong>Casque :</strong> regardez les fonctions audio et micro indiquées ainsi que la liaison avec l’ordinateur.</li>
</ul>
<h2>À comparer avant de choisir</h2><p>Un port sur l’ordinateur et une prise de même forme ne garantissent pas à eux seuls une compatibilité complète. Ce sont les appareils, les systèmes et les fonctions indiqués pour l’article concerné qui comptent. S’il existe plusieurs variantes, lisez si vous choisissez une couleur, un modèle ou un set, et comparez le contenu de la livraison indiqué.</p>
<p>Accès direct : <a href="/fr/collections/tastaturen">claviers</a>, <a href="/fr/collections/mikrofone">micros</a> et <a href="/fr/collections/gaming-headsets">casques de jeu</a>. Vous trouvez d’autres types de produits dans la <a href="/fr/collections/gaming">vue d’ensemble Gaming</a>.</p>
<h2>Questions fréquentes</h2><h3>Quels articles de jeu pour PC y a-t-il ?</h3><p>Le groupe le plus grand est celui des tapis de souris, dont certains chargent le smartphone. S’y ajoutent des casques de jeu, des souris, des claviers et des micros, quelques manettes et des accessoires pour consoles. Beaucoup de souris, de claviers et de casques sont sans fil ou en Bluetooth, d’autres sont filaires ; plusieurs ont un éclairage RGB.</p><h3>À quoi faire attention pour une souris, un clavier ou un casque ?</h3><p>À la connexion (câble, sans fil ou Bluetooth), à l’éclairage et, pour les claviers, à la disposition des touches indiquée sur l’article. La page du produit montre, avec les appareils et les connexions indiqués, si un article convient à votre ordinateur.</p><h3>Combien coûtent les accessoires de jeu pour PC ?</h3><p>De CHF 15.90 à CHF 128.90, le prix d’entrée médian est de CHF 23.40, et presque tous les articles commencent sous CHF 50. Dès CHF 50 de commande après déduction des rabais, la livraison en Suisse est gratuite ; en dessous, elle coûte CHF 4.90.</p><h3>Quel est le délai de livraison ?</h3><p>En Suisse, comptez 10 à 20 jours ouvrables en envoi direct, au Liechtenstein 15 à 45 jours. La date de livraison indiquée sur la page du produit fait foi.</p><h3>Puis-je retourner un article ?</h3><p>Oui, non utilisé et dans son emballage d’origine, dans les 30 jours suivant la réception. Annoncez le retour par e-mail à info@luxestyle.ch ; les frais de retour sont à votre charge, sauf en cas de défaut ou d’erreur de livraison.</p><h3>Comment puis-je payer ?</h3><p>Avec TWINT, Klarna (achat sur facture), carte, PayPal ou Apple Pay.</p>""",
    "kochutensilien-sets": """<p>Sets d’ustensiles et sets de cuillères de cuisine pour remuer, retourner et servir. Beaucoup de sets sont en silicone, certains avec un manche en bois. S’y ajoutent des sets en acier inoxydable et des ustensiles en bois, par exemple en teck ou en acacia, ainsi que des spatules à l’unité. Il existe de petits sets de 5 à 7 pièces, des moyens de 10 à 12 et des grands de 20 pièces et plus. Certains sets comprennent un support ou un pot de rangement, d’autres se suspendent. Vous trouvez aussi des bols mélangeurs, des gants de four et des sets de pâtisserie.</p><p><strong>Comment choisir :</strong> regardez d’abord vos poêles et vos casseroles. Certains sets sont prévus, selon l’article, pour des ustensiles à revêtement antiadhésif. Vérifiez ensuite le contenu du set : spatule, louche, écumoire, fouet, pinceau ou pince ne sont pas toujours compris. Demandez-vous si les ustensiles doivent tenir dans un support, être suspendus ou aller dans un tiroir. Certains articles indiquent une température maximale pour la matière. Le nombre de pièces et les couleurs figurent sur chaque article.</p>
<h2>Questions fréquentes</h2><h3>En quelle matière sont les sets d’ustensiles de cuisine ?</h3><p>Le plus souvent en silicone, certains sets ont un manche en bois. S’y ajoutent des sets en acier inoxydable et des ustensiles en bois, par exemple en teck ou en acacia.</p><h3>Combien de pièces compte un set ?</h3><p>Le nombre de pièces figure dans le titre : les petits sets ont 5 à 7 pièces, les moyens 10 à 12, les grands 20 et plus. La page du produit montre quels ustensiles sont compris (spatule, louche, écumoire, fouet, pince).</p><h3>Les sets conviennent-ils aux poêles à revêtement antiadhésif ?</h3><p>Certains sets l’indiquent expressément dans le titre ou dans la description. Chaque article précise s’il convient à vos ustensiles et quelle est la température maximale pour la matière.</p><h3>Combien coûte un set d’ustensiles de cuisine ?</h3><p>De CHF 15.90 à CHF 72.90, le prix d’entrée médian est de CHF 34.90, et presque tous les sets commencent sous CHF 50. Dès CHF 50 de commande après déduction des rabais, la livraison en Suisse est gratuite ; en dessous, elle coûte CHF 4.90.</p><h3>Quel est le délai de livraison ?</h3><p>En Suisse, comptez 10 à 20 jours ouvrables en envoi direct, au Liechtenstein 15 à 45 jours. La date de livraison indiquée sur la page du produit fait foi.</p><h3>Puis-je retourner un set ?</h3><p>Oui, non utilisé et dans son emballage d’origine, dans les 30 jours suivant la réception. Annoncez le retour par e-mail à info@luxestyle.ch ; les frais de retour sont à votre charge, sauf en cas de défaut ou d’erreur de livraison.</p>
<!-- ls-verwandt --><p class="ls-verwandt-eltern">Vue d’ensemble : <a href="/fr/collections/kuechenhelfer-vorrat">Ustensiles de cuisine &amp; rangement</a></p><!-- /ls-verwandt -->""",
}

# ───────────── Teil seo ─────────────
SEO = {
    "pc-gaming": {"de": "PC-Gaming-Zubehör ab CHF {ab}: Mäuse, Tastaturen, Headsets, Mikrofone und Mauspads. Lieferung in 10–20 Werktagen, gratis ab CHF 50 nach Rabatt.",
                  "fr": "Accessoires de jeu pour PC dès CHF {ab} : souris, claviers, casques et micros. Livraison en 10 à 20 jours ouvrables, gratuite dès CHF 50 après rabais."},
    "kochutensilien-sets": {"de": "Küchenhelfer-Sets ab CHF {ab} aus Silikon, Holz oder Edelstahl. Lieferung in 10–20 Werktagen, Versand CHF 4.90, gratis ab CHF 50 nach Rabatt.",
                            "fr": "Sets d’ustensiles de cuisine dès CHF {ab}, en silicone, bois ou acier inoxydable. Livraison en 10 à 20 jours ouvrables, gratuite dès CHF 50 après rabais."},
    "damen-jacken-kunstfell": {"de": "Fell- und Plüschjacken für Damen ab CHF {ab}: kurze Jacken, Parkas und lange Mäntel. Lieferung in 10–20 Werktagen, gratis ab CHF 50 nach Rabatt.",
                               "fr": "Vestes effet fourrure et en peluche pour femme dès CHF {ab}, courtes ou longues. Livraison en 10 à 20 jours ouvrables, gratuite dès CHF 50 après rabais."},
    "kinder-familien-looks": {"de": "Partnerlook für Eltern und Kinder ab CHF {ab} pro Teil: Pyjamas, Pullover und T-Shirts. Lieferung in 10–20 Werktagen, gratis ab CHF 50 nach Rabatt.",
                              "fr": "Looks assortis parents-enfants dès CHF {ab} la pièce : pyjamas, pulls, t-shirts. Livraison en 10 à 20 jours ouvrables, gratuite dès CHF 50 après rabais."},
    "kinder-familie-weihnachten": {"de": "Weihnachts-Partnerlooks ab CHF {ab} pro Teil: Pyjamas und Hoodies für Eltern und Kinder. Lieferung in 10–20 Werktagen, gratis ab CHF 50 nach Rabatt.",
                                   "fr": "Looks de Noël assortis dès CHF {ab} la pièce, pour parents et enfants. Livraison en 10 à 20 jours ouvrables, gratuite dès CHF 50 après rabais."},
}

# ───────────── Teil reihe (vorn = Reihenfolge ab Platz 1; spaeter = auf diesen Platz zurück) ─────────────
REIHE = {
    "pc-gaming": {"vorn": ["Gaming-Maus A867", "Creative Gaming-Headset mit Beleuchtung", "USB-Gaming-Tastatur AK-600", "USB-Mikrofon SF-666R", "Kabelloses Over-Ear-Gaming-Headset",
                           "Gaming-Mauspad XXL mit Motiv", "HK8100 Kabellose", "Kabelgebundene Gaming-Maus", "RGB Computer-Mikrofon für Live-Calls", "XXL-Mauspad mit LED-Rand",
                           "Gaming Headset mit Mikrofon für PS4, PC & TV", "RGB-Tastatur mit Kabel und Bluetooth"],
                  "spaeter": [("Tuner K1", 40), ("USB-Gaming-Maus X3", 41)]},
    "kochutensilien-sets": {"vorn": ["24-teiliges Silikon Küchenhelfer-Set", "Küchenhelfer-Set Teakholz", "6-teiliges Kochbesteck-Set aus Edelstahl", "7-teiliges Küchenhelfer-Set mit Aufhängeösen",
                                     "Marmoriertes Silikon Küchenhelfer-Set", "5-teiliges Küchenhelfer-Set aus Akazienholz", "Küchenhelfer-Set aus Edelstahl", "12-teiliges Küchenhelfer-Set mit drehbarem",
                                     "23-teiliges Silikon-Küchenhelfer-Set", "Küchenhelfer aus Holz – 7-teiliges Set", "Küchenutensilien-Set aus Edelstahl", "Küchenhelfer-Set mit ergonomischem Griff"],
                            "spaeter": []},
    "kinder-familien-looks": {"vorn": ["Elastischer Pyjama für Kinder & Erwachsene", "Cartoon Mutter-Tochter T-Shirt", "Herz-Print Pyjama-Set", "Partnerlook Pullover für Mutter und Tochter",
                                       "Partnerlook T-Shirt für die ganze Familie", "Partnerlook-Pullover für Mutter und Tochter", "Familien-Outfits für Eltern und Kinder", "Familien-Sweatshirts und Baby-Onesies",
                                       "Sweatshirt mit Bärchen", "Bambus-Baumwoll-Pyjama", "Partnerlook-Outfits für die ganze Familie", "Pyjama-Set aus Baumwollgaze", "Mama & Sohn Matching-Kleidung",
                                       "Partnerlook Herbst Sweatshirts", "Pullover für Mutter und Kind im Camouflage", "Damen- und Kind-Freizeitanzug", "Familien-Outfits im Partnerlook"],
                              "spaeter": []},
    "kinder-familie-weihnachten": {"vorn": ["Karierter Weihnachts-Pyjama im Familien-Look, Einzelset", "Gestreifter Weihnachtspyjama im Familien-Partnerlook", "Weihnachts-Pyjama-Set für die ganze Familie",
                                            "Weihnachtspyjama für die ganze Familie", "Weihnachts-Elch Pyjama", "Weihnachts-Homewear", "Weihnachts-Hausanzug", "Weihnachts-Partnerlook", "Karierter Familien-Pyjama mit Rentier",
                                            "Gestreifter Weihnachtspyjama für die Familie", "Dino-Weihnachtsbaum-Pyjama", "Weihnachts-Pyjama für die ganze Familie", "Weihnachtliches Familien-Outfit",
                                            "Weihnachtspyjama im Norweger-Muster", "Weihnachts-Loungewear", "Weihnachts Pyjama-Sets", "Weihnachts-Hoodie", "Weihnachts Pyjama-Set mit Elch-Muster"],
                                   "spaeter": []},
}

# ───────────── Teil bild: (Produkt, gesehenes Erstbild, neues Erstbild) ─────────────
BILD = [("15508411351425", "70614549234049", "70614549201281", "24-teiliges Silikon-Set: einzelner Wender → alle Teile"),
        ("15508464533889", "70615410147713", "77830151471495", "6-teiliges Kochbesteck-Set: nur Griffe → alle 6 Teile (Gold = erste Variante; das Silber-Bild zeigt nur 5)")]

# ───────────── Teil ratgeber ─────────────
ARTIKEL = "gid://shopify/Article/1002487841153"
WICKEL = "/products/rizinusol-wickel-wiederverwendbar-bauch-nacken"
RMA = "<!--lx-wickel-direkt-2712-->"
# Link «ab CHF» OHNE ?variant=: die Karten-Variante 66048961446279 (Set Bauch + Nacken) kostet CHF 22.90, nicht den ab-Preis (Prüfung 27.12.).
RATGEBER = {
    "de": {"oben": RMA + '<p>Direkt zum Produkt: <a href="' + WICKEL + '">Rizinusöl-Wickel ab CHF {ab}</a>, Lieferung in die Schweiz in 10–20 Werktagen.</p>\n',
           "karte": ("Das Öl ist nicht im Lieferumfang. Lieferung in die Schweiz und nach Liechtenstein.",
                     "Lieferzeit Schweiz 10–20 Werktage, Versand CHF 4.90, ab CHF 50 nach Abzug von Rabatten gratis. Das Öl ist nicht im Lieferumfang. Lieferung in die Schweiz und nach Liechtenstein.")},
    "fr": {"oben": RMA + '<p>Directement au produit : <a href="/fr' + WICKEL + '">compresses à l\'huile de ricin dès CHF {ab}</a>, livraison en Suisse en 10 à 20 jours ouvrables.</p>\n',
           "karte": ("L'huile n'est pas comprise dans la livraison. Livraison en Suisse et au Liechtenstein.",
                     "Délai pour la Suisse 10 à 20 jours ouvrables, livraison CHF 4.90, gratuite dès CHF 50 après déduction des rabais. L'huile n'est pas comprise dans la livraison. Livraison en Suisse et au Liechtenstein.")},
}
R_BILD = ('width="110" height="110" style="border-radius:8px;object-fit:contain;background:#fff"',
          'width="110" height="110" style="width:110px;min-width:110px;height:110px;border-radius:8px;object-fit:contain;background:#fff"')


# ───────────── reine Funktionen ─────────────
def chf(x):
    return f"{x:.2f}"


def norm(s):
    return re.sub(r">\s+<", "><", re.sub(r"\s+", " ", (s or "").replace("\u00a0", " "))).strip()


def klar(s):
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def preise(s):
    return sorted(re.findall(r"CHF (\d+(?:\.\d\d)?)", klar(s)))


BETRAG = re.compile(r"CHF[ \u00a0\u202f]?(\d+(?:\.\d\d)?)")


def betraege_angleichen(de, fr):
    """FR übernimmt die Beträge aus DE, Stelle für Stelle. Anlass 27.12.2026: faq_preise_nachziehen.py pflegt nur DE, FR blieb bei den alten
    Zahlen. Nur bei gleicher Anzahl und wenn mindestens zwei Drittel der Stellen schon gleich sind — sonst ist die Reihenfolge eine andere."""
    a, b = BETRAG.findall(de or ""), BETRAG.findall(fr or "")
    if len(a) != len(b) or a == b or 3 * sum(x == y for x, y in zip(a, b)) < 2 * len(a):
        return fr
    it = iter(a)
    return BETRAG.sub(lambda m: m[0][:m.start(1) - m.start()] + next(it), fr)


def ab_preis(mit, muster=".", nicht="(?!)"):
    pr = [float(p["priceRangeV2"]["minVariantPrice"]["amount"]) for p in mit if p["status"] == "ACTIVE" and re.search(muster, p["title"], re.I) and not re.search(nicht, p["title"], re.I)]
    return min(pr) if pr else None


def tausche(text, paare, wo):
    """Jeder Alt-Satz genau 1× (oder Neu-Satz schon da); sonst ValueError → Objekt wird nicht geschrieben."""
    for alt, neu in paare:
        if neu in text:
            continue
        if text.count(alt) != 1:
            raise ValueError(f"{wo}: Anker {text.count(alt)}× «{klar(alt)[:60]}»")
        text = text.replace(alt, neu, 1)
    return text


def zuege(ids, vorn, spaeter=()):
    """Rein: Zugliste für collectionReorderProducts (nacheinander angewandt). spaeter zuerst, dann vorn 0…n."""
    m = [{"id": i, "newPosition": str(min(pl - 1, len(ids) - 1))} for i, pl in spaeter if i in ids]
    return m + [{"id": i, "newPosition": str(k)} for k, i in enumerate(vorn)]


def umsortiert(ids, moves):
    ids = list(ids)
    for m in moves:
        ids.remove(m["id"]); ids.insert(int(m["newPosition"]), m["id"])
    return ids


def finde(mit, anfang):
    """Produkt über Titelanfang; genau EIN aktiver Treffer, sonst None (dann fehlt der Platz und wird gemeldet)."""
    t = [p for p in mit if p["title"].startswith(anfang) and p["status"] == "ACTIVE"]
    genau = [p for p in t if p["title"] == anfang]
    t = genau or t
    return t[0] if len(t) == 1 else None


def ratgeber_neu(body, s, ab):
    r = RATGEBER[s]
    body = tausche(body, [r["karte"], R_BILD], f"Ratgeber {s}")
    oben = r["oben"].format(ab=chf(ab))
    if RMA in body:
        return re.sub(re.escape(RMA) + r"<p>.*?</p>\n?", lambda _: oben, body, count=1, flags=re.S)
    return oben + body.lstrip("\n")


# ───────────── Netz ─────────────
Q_K = ('query($h:String!,$c:String){collectionByHandle(handle:$h){id handle title sortOrder descriptionHtml seo{title description} products(first:100,after:$c,sortKey:COLLECTION_DEFAULT){'
       'pageInfo{hasNextPage endCursor} nodes{id handle title status tags mediaCount{count} options{name values} priceRangeV2{minVariantPrice{amount}} variants(first:30){nodes{availableForSale}}}}}}')
Q_T = 'query($id:ID!){translatableResource(resourceId:$id){translatableContent{key digest value} translations(locale:"fr"){key value outdated}}}'
M_K = 'mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{id} userErrors{field message}}}'
M_T = 'mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{field message}}}'
M_TX = 'mutation($id:ID!,$k:[String!]!){translationsRemove(resourceId:$id,translationKeys:$k,locales:["fr"]){userErrors{field message}}}'
M_R = 'mutation($id:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$id,moves:$m){job{id} userErrors{field message}}}'
M_TA = 'mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{field message}}}'
M_TR = 'mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{field message}}}'
M_B = 'mutation($id:ID!,$m:[MoveInput!]!){productReorderMedia(id:$id,moves:$m){userErrors{field message}}}'
Q_B = 'query($id:ID!){product(id:$id){title status featuredMedia{id} media(first:20){nodes{id ... on MediaImage{status image{width height}}}}}}'
M_A = 'mutation($id:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$id,article:$a){article{id} userErrors{field message}}}'
Q_A = 'query($i:ID!,$h:String!){article(id:$i){body} productByHandle(handle:$h){status priceRangeV2{minVariantPrice{amount}}}}'


def ruf(gql, m, v, feld):
    r = gql(m, v)[feld]
    if r["userErrors"]:
        raise RuntimeError(f"{feld}: {json.dumps(r['userErrors'], ensure_ascii=False)}")
    return r


def koll(gql, h):
    aus, c, kopf = [], None, None
    while True:
        d = gql(Q_K, {"h": h, "c": c})["collectionByHandle"]
        if kopf is None:
            kopf = {k: d[k] for k in ("id", "handle", "title", "sortOrder", "descriptionHtml", "seo")}
        aus += d["products"]["nodes"]
        if not d["products"]["pageInfo"]["hasNextPage"]:
            return kopf, aus
        c = d["products"]["pageInfo"]["endCursor"]


def fr_lesen(gql, gid):
    d = gql(Q_T, {"id": gid})["translatableResource"]
    return {c["key"]: c["digest"] for c in d["translatableContent"]}, {t["key"]: t for t in d["translations"]}


def fr_schreiben(gql, gid, werte):
    dig, _ = fr_lesen(gql, gid)            # Prüfsumme NACH dem DE-Schreiben
    ruf(gql, M_T, {"id": gid, "t": [{"key": k, "locale": "fr", "value": v, "translatableContentDigest": dig[k]} for k, v in werte.items()]}, "translationsRegister")


def patch_da(modul):
    return "chatgpt_landeseiten_2712" in open(os.path.join(HIER, modul + ".py"), encoding="utf-8").read()


def kopf_soll(h, de, fr, mit):
    """→ (ab, DE neu, FR neu). FR None = keine Übersetzung vorhanden → ganze FR_BODY."""
    if h in KOPF:
        k = KOPF[h]
        ab = ab_preis(mit, k["zaehlt"], k["zaehlt_nicht"])
        b = {s: MA + k[s].format(ab=chf(ab)) + ME + "\n" for s in ("de", "fr")}
        if not fr:
            rest_de = BLOCK.sub("", de, count=1)
            form = lambda t: (preise(t), len(re.findall("<h[23]>", t)), sorted(re.findall(r'href="([^"]+)"', t)))
            if h not in FR_BODY or form(rest_de) != form(betraege_angleichen(rest_de, FR_BODY[h]).replace('"/fr/', '"/')):
                raise ValueError(f"{h}: DE-Text hat sich geändert, die FR-Fassung passt nicht mehr (Beträge/Überschriften/Links)")
        rest_fr = betraege_angleichen(BLOCK.sub("", de, count=1), BLOCK.sub("", fr, count=1) if fr else FR_BODY[h])
        return ab, b["de"] + BLOCK.sub("", de, count=1), b["fr"] + rest_fr
    ab = ab_preis(mit)
    if h == "personalisierte-ketten":
        import koll_seo_1712 as s17
        m = re.compile(re.escape(s17.MA) + r".*?" + re.escape(s17.ME), re.S)
        if len(m.findall(de)) != 1:
            raise ValueError(f"{h}: Block koll-seo-1712 nicht genau 1×")
        de2 = m.sub(lambda _: s17.MA + KETTEN["de"].format(ab=chf(ab)) + s17.ME, de)
        erster = re.match(r"\s*(?:<!--/?lx-koll-seo-1712-->)?\s*<p>.*?</p>", fr, re.S)
        if not erster or "CHF" not in erster.group(0):
            raise ValueError(f"{h}: FR-Kopf nicht erkannt")
        return ab, de2, KETTEN["fr"].format(ab=chf(ab)) + fr[erster.end():]
    import datetime as dt
    import kollektion_landing_1612 as kl
    kl.INTRO[h] = {**kl.INTRO[h], **LANDING_INTRO[h]}
    heute = dt.date.today()
    de2 = kl.mit_intro(tausche(de, SAETZE[h]["de"], f"{h} de"), kl.intro_soll(h, "de", ab, heute))
    fr2 = kl.mit_intro(tausche(fr, SAETZE[h]["fr"], f"{h} fr"), kl.intro_soll(h, "fr", ab, heute))
    return ab, de2, fr2


def plan(gql, teile):
    """Alles lesen, alles rechnen, nichts schreiben. → {'koll': {...}, 'tags': [...], 'bild': [...], 'ratgeber': {...}, 'fehler': [...]}"""
    import kollektion_landing_1612 as kl
    aus = {"koll": {}, "tags": [], "bild": [], "ratgeber": None, "fehler": []}
    for h in list(KOPF) + list(FREMD):
        k, mit = koll(gql, h)
        dig, tr = fr_lesen(gql, k["id"])
        fr = (tr.get("body_html") or {}).get("value")
        e = {**k, "fr": fr, "fr_meta": (tr.get("meta_description") or {}).get("value"), "ids": [p["id"] for p in mit]}
        raus = []
        if h in kl.FAMILIE:
            for p in mit:
                g = kl.familien_fehlt([v for o in p["options"] for v in o["values"]])
                if g in ("nur-kinder", "nur-erwachsene") and kl.FAMILIE[h] in p["tags"]:
                    raus.append(p["id"])
                    aus["tags"].append({"h": h, "id": p["id"], "titel": p["title"], "status": p["status"], "grund": g, "tag": kl.FAMILIE[h], "platz": e["ids"].index(p["id"]) + 1})
        bleibt = [p for p in mit if p["id"] not in raus] if "tags" in teile else mit
        try:
            e["ab"], e["de_neu"], e["fr_neu"] = kopf_soll(h, k["descriptionHtml"], fr, bleibt)
        except ValueError as x:
            aus["fehler"].append(str(x)); e["ab"], e["de_neu"], e["fr_neu"] = None, k["descriptionHtml"], fr
        if h in SEO and e["ab"]:
            e["meta_neu"], e["fr_meta_neu"] = (SEO[h][s].format(ab=chf(e["ab"])) for s in ("de", "fr"))
        if h in REIHE:
            vorn, fehlt = [], []
            for t in REIHE[h]["vorn"]:
                p = finde(bleibt, t)
                (vorn.append(p["id"]) if p and any(v["availableForSale"] for v in p["variants"]["nodes"]) else fehlt.append(t))
            spaeter = [(finde(bleibt, t)["id"], pl) for t, pl in REIHE[h]["spaeter"] if finde(bleibt, t)]
            basis = [p["id"] for p in bleibt]
            spaeter = [(i, pl) for i, pl in spaeter if basis.index(i) < 24]   # steht er schon weiter hinten, bleibt er dort (zweiter Lauf schreibt nichts)
            e["zuege"] = zuege(basis, vorn, spaeter)
            e["ids_neu"] = umsortiert(basis, e["zuege"])
            e["vorn"] = vorn
            if fehlt:
                aus["fehler"].append(f"{h}: nicht (eindeutig) gefunden oder nicht kaufbar: {', '.join(fehlt)}")
            if h == kl.KO_HANDLE:
                nach = {p["id"]: p for p in bleibt}
                top = [p["id"] for p in kl.ko_top12([nach[i] for i in e["ids_neu"]])]
                if top != e["ids_neu"][:12]:
                    aus["fehler"].append(f"{h}: neue Top 12 erfüllt ko_top12() nicht — der Tageswächter würde melden")
        e["titel_von"] = {p["id"]: (p["title"], p["priceRangeV2"]["minVariantPrice"]["amount"], p["status"]) for p in mit}
        aus["koll"][h] = e
    for pid, alt, neu, warum in BILD:
        p = gql(Q_B, {"id": GP + pid})["product"]
        ist = (p["featuredMedia"] or {}).get("id", "").split("/")[-1]
        ziel = next((m for m in p["media"]["nodes"] if m["id"].endswith("/" + neu)), None)
        ok = p["status"] == "ACTIVE" and ist == alt and ziel and ziel.get("status") == "READY" and min(ziel["image"]["width"], ziel["image"]["height"]) >= 500
        aus["bild"].append({"id": GP + pid, "titel": p["title"], "alt": alt, "neu": neu, "warum": warum, "stand": "tun" if ok else ("schon" if ist == neu else f"überspringen (Erstbild ist {ist})")})
    d = gql(Q_A, {"i": ARTIKEL, "h": WICKEL.split("/")[-1]})
    _, tr = fr_lesen(gql, ARTIKEL)
    ab = float(d["productByHandle"]["priceRangeV2"]["minVariantPrice"]["amount"])
    r = {"de": d["article"]["body"], "fr": tr["body_html"]["value"], "ab": ab}
    try:
        r["de_neu"], r["fr_neu"] = ratgeber_neu(r["de"], "de", ab), ratgeber_neu(r["fr"], "fr", ab)
    except ValueError as x:
        aus["fehler"].append(str(x)); r["de_neu"], r["fr_neu"] = r["de"], r["fr"]
    aus["ratgeber"] = r
    return aus


def zeige(p, teile):
    def kopfzeile(s):
        return klar(re.split("</p>", s or "", maxsplit=1)[0])
    for h, e in p["koll"].items():
        print(f"\n===== {h}")
        if "kopf" in teile and e["ab"]:
            print(f"  KOPF DE vorher : {kopfzeile(e['descriptionHtml'])[:150]}")
            print(f"  KOPF DE nachher: {kopfzeile(e['de_neu'])}")
            print(f"  KOPF FR vorher : {kopfzeile(e['fr'])[:150] if e['fr'] else 'FEHLT (Seite /fr zeigt deutschen Text)'}")
            print(f"  KOPF FR nachher: {kopfzeile(e['fr_neu'])}")
            for s, a, n in (("DE", e["descriptionHtml"], e["de_neu"]), ("FR", e["fr"] or "", e["fr_neu"])):
                print(f"  Text {s}: {len(a)} → {len(n)} Zeichen")
            for s in ("de", "fr"):
                for a, n in SAETZE.get(h, {}).get(s, []):
                    print(f"  SATZ {s.upper()}: «{klar(a)}» → «{klar(n)}»")
            if h in FREMD:
                print(f"  Tageswächter {FREMD[h]}.py liest die Vorlage aus dieser Datei: {'ja' if patch_da(FREMD[h]) else 'NEIN → SCHARF verweigert diese Seite (erst Patch)'}")
        if "seo" in teile and "meta_neu" in e:
            print(f"  META DE vorher : {e['seo']['description']}\n  META DE nachher: {e['meta_neu']} ({len(e['meta_neu'])})")
            print(f"  META FR vorher : {e['fr_meta'] or 'FEHLT'}\n  META FR nachher: {e['fr_meta_neu']} ({len(e['fr_meta_neu'])})")
        if "reihe" in teile and "zuege" in e:
            print(f"  REIHE {len(e['zuege'])} Züge" + (f", Sortierung {e['sortOrder']} → MANUAL" if e["sortOrder"] != "MANUAL" else ""))
            akt = [i for i in e["ids"] if e["titel_von"][i][2] == "ACTIVE"][:12]
            neu = [i for i in e["ids_neu"] if e["titel_von"][i][2] == "ACTIVE"][:12]
            for n, (a, b) in enumerate(zip(akt, neu), 1):
                f = lambda i: f"{e['titel_von'][i][0][:44]} {e['titel_von'][i][1]}"
                print(f"   {n:2}. {f(a):<54} → {f(b)}")
    if "tags" in teile:
        print(f"\n===== TAGS ({len(p['tags'])})")
        for t in p["tags"]:
            print(f"  Platz {t['platz']:>2} {t['h']}: −{t['tag']} [{t['grund']}] {t['titel']}")
    if "bild" in teile:
        print("\n===== HAUPTBILD")
        for b in p["bild"]:
            print(f"  [{b['stand']}] {b['warum']}: Media {b['alt']} → {b['neu']}")
    if "ratgeber" in teile:
        r = p["ratgeber"]
        print("\n===== RATGEBER rizinusoel-wickel-anwendung-anleitung")
        for s in ("de", "fr"):
            print(f"  {s.upper()} oben vorher : {klar(r[s])[:110]}\n  {s.upper()} oben nachher: {klar(r[s + '_neu'])[:170]}")
            print(f"  {s.upper()} Karte vorher : {RATGEBER[s]['karte'][0]}\n  {s.upper()} Karte nachher: {RATGEBER[s]['karte'][1]}")
            print(f"  {s.upper()} Kartenbild: {R_BILD[0][24:]} → {R_BILD[1][24:]} · Text {len(r[s])} → {len(r[s + '_neu'])} Zeichen")
    print("\nFEHLER: " + (" | ".join(p["fehler"]) if p["fehler"] else "keine"))


def sichern(neu):
    """Erststand bleibt je Feld stehen; ein zweiter Lauf ergänzt nur, was noch fehlt. Atomar."""
    os.makedirs(ORDNER, exist_ok=True)
    alt = json.load(open(SICH, encoding="utf-8")) if os.path.exists(SICH) else {}
    for k, v in neu.items():
        alt.setdefault(k, v)
    with open(SICH + ".tmp", "w", encoding="utf-8") as f:
        json.dump(alt, f, ensure_ascii=False, indent=1); f.flush(); os.fsync(f.fileno())
    os.replace(SICH + ".tmp", SICH)


def eintraege(p, teile):
    """Rein: alles, was SCHARF ändern würde, als Sicherungs-Einträge (Vorher-Stand; «*_neu» nur, um beim Rückweg fremde Änderungen zu erkennen)."""
    s = {}
    if "tags" in teile:
        s.update({f"tag:{t['h']}:{t['id']}": t for t in p["tags"]})
    if "bild" in teile:
        s.update({f"bild:{b['id']}": b for b in p["bild"] if b["stand"] == "tun"})
    for h, e in p["koll"].items():
        if "kopf" in teile and e["ab"] and (norm(e["de_neu"]) != norm(e["descriptionHtml"]) or norm(e["fr_neu"]) != norm(e["fr"])):
            s[f"text:{h}"] = {"id": e["id"], "de": e["descriptionHtml"], "fr": e["fr"], "de_neu": e["de_neu"], "fr_neu": e["fr_neu"]}
        if "seo" in teile and "meta_neu" in e and (e["seo"]["description"] != e["meta_neu"] or e["fr_meta"] != e["fr_meta_neu"]):
            s[f"seo:{h}"] = {"id": e["id"], "titel": e["seo"]["title"], "de": e["seo"]["description"], "fr": e["fr_meta"], "de_neu": e["meta_neu"], "fr_neu": e["fr_meta_neu"]}
        if "reihe" in teile and "zuege" in e and e["ids_neu"] != [i for i in e["ids"] if i in set(e["ids_neu"])]:
            s[f"reihe:{h}"] = {"id": e["id"], "sortOrder": e["sortOrder"], "ids": e["ids"]}
    r = p["ratgeber"]
    if "ratgeber" in teile and (r["de_neu"] != r["de"] or r["fr_neu"] != r["fr"]):
        s["ratgeber"] = {k: r[k] for k in ("de", "fr", "de_neu", "fr_neu")}
    return s


def text_schreiben(gql, e, h):
    ruf(gql, M_K, {"i": {"id": e["id"], "descriptionHtml": e["de_neu"]}}, "collectionUpdate")
    fr_schreiben(gql, e["id"], {"body_html": e["fr_neu"]})
    k, _ = koll_kopf(gql, h)
    _, tr = fr_lesen(gql, e["id"])
    if norm(k["descriptionHtml"]) != norm(e["de_neu"]) or norm(tr["body_html"]["value"]) != norm(e["fr_neu"]) or tr["body_html"]["outdated"]:
        raise RuntimeError(f"{h}: Zurücklesen Text weicht ab")


def koll_kopf(gql, h):
    d = gql('query($h:String!){collectionByHandle(handle:$h){id sortOrder descriptionHtml seo{title description} products(first:40,sortKey:COLLECTION_DEFAULT){nodes{id}}}}', {"h": h})["collectionByHandle"]
    return d, [p["id"] for p in d["products"]["nodes"]]


def seo_schreiben(gql, e, h):
    ruf(gql, M_K, {"i": {"id": e["id"], "seo": {"title": e["seo"]["title"], "description": e["meta_neu"]}}}, "collectionUpdate")   # beide Felder: SEOInput ersetzt
    fr_schreiben(gql, e["id"], {"meta_description": e["fr_meta_neu"]})
    k, _ = koll_kopf(gql, h)
    if k["seo"]["description"] != e["meta_neu"] or k["seo"]["title"] != e["seo"]["title"]:
        raise RuntimeError(f"{h}: Zurücklesen SEO weicht ab")


def warte_reihe(gql, h, soll):
    for _ in range(12):
        time.sleep(4)
        if koll_kopf(gql, h)[1][:len(soll)] == soll:
            return True
    return False


def bild_warten(gql, pid, soll):
    for _ in range(8):
        time.sleep(3)
        if gql(Q_B, {"id": pid})["product"]["featuredMedia"]["id"].endswith(soll):
            return
    raise RuntimeError("Zurücklesen: Erstbild noch nicht umgestellt")


def scharf(gql, p, teile):
    fehler = 0
    def tun(name, f):
        nonlocal fehler
        try:
            f(); print(f"  ok   {name}")
        except Exception as x:                       # ein Objekt scheitert → die übrigen laufen, Exit 3 am Ende
            fehler += 1; print(f"  FEHLER {name}: {x}")
    sichern(eintraege(p, teile))                     # alles VOR dem ersten Schreiben; ein früherer Stand (--sichern) bleibt stehen
    for t in (p["tags"] if "tags" in teile else []):
        tun(f"Tag weg {t['titel'][:50]}", lambda t=t: ruf(gql, M_TR, {"id": t["id"], "t": [t["tag"]]}, "tagsRemove"))
    for b in (p["bild"] if "bild" in teile else []):
        if b["stand"] != "tun":
            print(f"  —    Bild {b['titel'][:40]}: {b['stand']}"); continue
        def bild(b=b):
            with open(QUITTUNG, "a", encoding="utf-8") as q:   # VOR dem Umsortieren: sonst dreht textbild_fix zurück
                q.write(f"{b['id']}\tgid://shopify/MediaImage/{b['neu']}\n")
            ruf(gql, M_B, {"id": b["id"], "m": [{"id": f"gid://shopify/MediaImage/{b['neu']}", "newPosition": "0"}]}, "productReorderMedia")
            bild_warten(gql, b["id"], b["neu"])
        tun(f"Hauptbild {b['titel'][:40]}", bild)
    for h, e in p["koll"].items():
        if "kopf" in teile and e["ab"] and (norm(e["de_neu"]) != norm(e["descriptionHtml"]) or norm(e["fr_neu"]) != norm(e["fr"])):
            if h in FREMD and not patch_da(FREMD[h]):
                fehler += 1; print(f"  FEHLER {h}: {FREMD[h]}.py kennt die neue Vorlage nicht (erst waechter.patch anwenden) — nicht geschrieben")
            else:
                tun(f"Text {h}", lambda e=e, h=h: text_schreiben(gql, e, h))
        if "seo" in teile and "meta_neu" in e and (e["seo"]["description"] != e["meta_neu"] or e["fr_meta"] != e["fr_meta_neu"]):
            tun(f"SEO {h}", lambda e=e, h=h: seo_schreiben(gql, e, h))
        if "reihe" in teile and "zuege" in e and e["ids_neu"] != [i for i in e["ids"] if i in set(e["ids_neu"])]:
            def reihe(e=e, h=h):
                if e["sortOrder"] != "MANUAL":
                    ruf(gql, M_K, {"i": {"id": e["id"], "sortOrder": "MANUAL"}}, "collectionUpdate"); time.sleep(5)
                ruf(gql, M_R, {"id": e["id"], "m": e["zuege"]}, "collectionReorderProducts")
                if not warte_reihe(gql, h, e["vorn"]):
                    raise RuntimeError("Zurücklesen: Reihenfolge nach 48 s noch nicht wie Soll")
            tun(f"Reihe {h}", reihe)
    r = p["ratgeber"]
    if "ratgeber" in teile and (r["de_neu"] != r["de"] or r["fr_neu"] != r["fr"]):
        tun("Ratgeber", lambda: artikel_schreiben(gql, r["de_neu"], r["fr_neu"]))
    print(f"SCHARF fertig, {fehler} Fehler. Sicherung: {SICH}")
    return 3 if fehler else 0


def artikel_schreiben(gql, de, fr):
    ruf(gql, M_A, {"id": ARTIKEL, "a": {"body": de}}, "articleUpdate")
    fr_schreiben(gql, ARTIKEL, {"body_html": fr})
    ist = gql('query($i:ID!){article(id:$i){body}}', {"i": ARTIKEL})["article"]["body"]
    _, tr = fr_lesen(gql, ARTIKEL)
    if norm(ist) != norm(de) or norm(tr["body_html"]["value"]) != norm(fr) or tr["body_html"]["outdated"]:
        raise RuntimeError("Zurücklesen Ratgeber weicht ab")


def ohne_preis(s):
    return re.sub(r"CHF [\d.]+", "CHF", norm(s))


def text_ist(gql, typ, k, v):
    """Live-Stand (DE, FR) des gesicherten Textes."""
    if typ == "ratgeber":
        return gql('query($i:ID!){article(id:$i){body}}', {"i": ARTIKEL})["article"]["body"], (fr_lesen(gql, ARTIKEL)[1].get("body_html") or {}).get("value")
    kopf, _ = koll_kopf(gql, k.split(":", 1)[1])
    tr = fr_lesen(gql, v["id"])[1]
    return (kopf["descriptionHtml"], (tr.get("body_html") or {}).get("value")) if typ == "text" else (kopf["seo"]["description"], (tr.get("meta_description") or {}).get("value"))


def text_zurueck(gql, typ, k, v):
    de, fr = text_ist(gql, typ, k, v)
    if norm(de) == norm(v["de"]) and norm(fr) == norm(v["fr"]):
        print("    schon im alten Stand"); return
    bekannt = lambda ist, s: ohne_preis(ist) in (ohne_preis(v[s]), ohne_preis(v.get(s + "_neu")))
    if not (bekannt(de, "de") and bekannt(fr, "fr")) and os.environ.get("ERZWINGE") != "1":
        raise RuntimeError("Text wurde inzwischen von anderer Stelle geändert — nicht überschrieben (ERZWINGE=1 erzwingt)")
    if typ == "ratgeber":
        return artikel_schreiben(gql, v["de"], v["fr"])
    feld = "body_html" if typ == "text" else "meta_description"
    ruf(gql, M_K, {"i": {"id": v["id"], **({"descriptionHtml": v["de"]} if typ == "text" else {"seo": {"title": v["titel"], "description": v["de"]}})}}, "collectionUpdate")
    fr_schreiben(gql, v["id"], {feld: v["fr"]}) if v["fr"] else ruf(gql, M_TX, {"id": v["id"], "k": [feld]}, "translationsRemove")
    de, fr = text_ist(gql, typ, k, v)
    if norm(de) != norm(v["de"]) or norm(fr) != norm(v["fr"]):
        raise RuntimeError("Zurücklesen weicht ab")


def reihe_zurueck(gql, k, v, tags):
    h = k.split(":", 1)[1]
    if v["sortOrder"] != "MANUAL":
        ruf(gql, M_K, {"i": {"id": v["id"], "sortOrder": v["sortOrder"]}}, "collectionUpdate")
        if koll_kopf(gql, h)[0]["sortOrder"] != v["sortOrder"]:
            raise RuntimeError("Zurücklesen: Sortierung weicht ab")
        return
    muss = {t["id"] for t in tags if t["h"] == h}      # eben wieder getaggte Artikel erscheinen in der Smart Collection verzögert
    for _ in range(15):
        da = {p["id"] for p in koll(gql, h)[1]}
        if muss <= da:
            break
        time.sleep(4)
    ids = [i for i in v["ids"] if i in da]
    for a in range(0, len(ids), 250):
        ruf(gql, M_R, {"id": v["id"], "m": [{"id": i, "newPosition": str(a + j)} for j, i in enumerate(ids[a:a + 250])]}, "collectionReorderProducts")
        time.sleep(8)
    if not warte_reihe(gql, h, ids[:40]):
        raise RuntimeError("Zurücklesen: Reihenfolge nach 48 s noch nicht wie vorher")
    if muss - da:
        raise RuntimeError(f"{len(muss - da)} wieder getaggte Artikel noch nicht in der Kollektion — Lauf wiederholen")


def zurueck(gql, teile, ernst):
    if not os.path.exists(SICH):
        print("Keine Sicherung — es wurde noch nichts scharf geschrieben."); return 0
    s = json.load(open(SICH, encoding="utf-8"))
    art = {"tag": "tags", "text": "kopf"}
    rang = {"tag": 0, "reihe": 2}                    # Tags zuerst, Reihenfolge zuletzt
    n = f = 0
    if "kopf" in teile and any(patch_da(m) for m in set(FREMD.values())):
        print("⚠️ waechter.patch ist noch eingespielt: die Tageswächter schreiben die neuen Köpfe wieder hinein → vorher `git apply -R dropship/chatgpt-landeseiten-2712/waechter.patch`")
        if ernst:
            return 3
    zurueck_tags = [v for k, v in s.items() if k.startswith("tag:")] if "tags" in teile else []
    for k, v in sorted(s.items(), key=lambda kv: rang.get(kv[0].split(":")[0], 1)):
        typ = k.split(":")[0]
        if art.get(typ, typ) not in teile:
            continue
        n += 1; print(("zurück " if ernst else "würde zurücksetzen ") + k)
        if not ernst:
            continue
        try:
            if typ == "tag":
                ruf(gql, M_TA, {"id": v["id"], "t": [v["tag"]]}, "tagsAdd")
                if v["tag"] not in gql("query($id:ID!){product(id:$id){tags}}", {"id": v["id"]})["product"]["tags"]:
                    raise RuntimeError("Zurücklesen: Tag fehlt")
            elif typ == "bild":
                with open(QUITTUNG, "a", encoding="utf-8") as q:
                    q.write(f"{v['id']}\tgid://shopify/MediaImage/{v['alt']}\n")
                ruf(gql, M_B, {"id": v["id"], "m": [{"id": f"gid://shopify/MediaImage/{v['alt']}", "newPosition": "0"}]}, "productReorderMedia")
                bild_warten(gql, v["id"], v["alt"])
            elif typ == "reihe":
                reihe_zurueck(gql, k, v, zurueck_tags)
            else:
                text_zurueck(gql, typ, k, v)
        except Exception as x:
            f += 1; print(f"  FEHLER {k}: {x}")
    if ernst and not f and set(teile) == set(TEILE):
        os.replace(SICH, SICH.replace(".json", time.strftime("_zurueck_%Y%m%dT%H%MZ.json", time.gmtime())))
    print(f"--zurueck: {n} Objekte, {f} Fehler" + ("" if ernst else " (Probelauf, SCHARF=1 schreibt)"))
    return 3 if f else 0


def wache(gql, fix):
    """Nur Blöcke, die schon stehen: «ab CHF» stimmt, FR frisch und mit denselben Beträgen. FIX=1 zieht Kopf-Block und Meta nach."""
    bef, n = [], 0
    p = plan(gql, TEILE)
    for h, e in p["koll"].items():
        if h in KOPF:
            if MA not in (e["descriptionHtml"] or ""):
                bef.append(f"{h}: Kopf-Block fehlt"); continue
            if norm(e["de_neu"]) != norm(e["descriptionHtml"]) or norm(e["fr_neu"]) != norm(e["fr"]):
                if fix:
                    text_schreiben(gql, e, h); n += 1
                else:
                    bef.append(f"{h}: Kopf veraltet (soll ab CHF {chf(e['ab'])})")
        if "meta_neu" in e and (e["seo"]["description"] != e["meta_neu"] or e["fr_meta"] != e["fr_meta_neu"]):
            gleiche_form = re.sub(r"CHF [\d.]+", "", e["seo"]["description"] or "") == re.sub(r"CHF [\d.]+", "", e["meta_neu"])
            if fix and gleiche_form:                      # nie gegen eine fremde Neufassung schreiben
                seo_schreiben(gql, e, h); n += 1
            else:
                bef.append(f"{h}: Meta weicht ab")
        if h not in KOPF and e["fr"] and preise(e["fr"]) != preise(e["descriptionHtml"]):   # KOPF-Seiten gleicht kopf_soll schon an
            neu = betraege_angleichen(e["descriptionHtml"], e["fr"])
            if fix and preise(neu) == preise(e["descriptionHtml"]):
                fr_schreiben(gql, e["id"], {"body_html": neu}); n += 1
            else:
                bef.append(f"{h}: Beträge DE und FR verschieden")
    bef += [f"{t['h']}: {t['grund']} «{t['titel'][:40]}»" for t in p["tags"] if t["status"] == "ACTIVE"] + p["fehler"]
    print(f"CHATGPT-LANDESEITEN-2712: {len(p['koll'])} geprüft · {n} nachgezogen · {len(bef)} Befunde" + (" ⚠️ " + " · ".join(bef[:5]) if bef else ""))
    return 1 if bef else 0


VERBOTEN = re.compile(r"ß|!|\b(beste[nr]?|perfekte?n?|günstigste|hochwertig\w*|premium|garantiert|blitz\w*|schnell\w*|nur noch|parfait\w*|meilleur\w*)\b", re.I)


def selbsttest():
    f = []
    def g(n, ist, soll=True):
        if ist != soll:
            f.append(f"{n}: {ist!r} ≠ {soll!r}")
    alle = {**{h: {s: KOPF[h][s] for s in ("de", "fr")} for h in KOPF}, **LANDING_INTRO, "personalisierte-ketten": KETTEN}
    for h, t in alle.items():
        for s in ("de", "fr"):
            x = klar(t[s].format(ab="15.90", xmas_de="", xmas_fr=""))
            g(f"{h}/{s} vorn", x.startswith("Ab CHF 15.90, Lieferung in 10–20 Werktagen." if s == "de" else "Dès CHF 15.90, livraison en 10 à 20 jours ouvrables."))
            g(f"{h}/{s} Versand", "CHF 4.90" in x and "CHF 50" in x)
            g(f"{h}/{s} verboten", VERBOTEN.search(x) is None)
        g(f"{h} Beträge DE=FR", preise(t["de"].format(ab="15.90", xmas_de="", xmas_fr="")), preise(t["fr"].format(ab="15.90", xmas_de="", xmas_fr="")))
    for h, t in SEO.items():
        for s in ("de", "fr"):
            g(f"seo {h}/{s} ≤155 ({len(t[s].format(ab='15.90'))})", len(t[s].format(ab="15.90")) <= 155)
            g(f"seo {h}/{s} verboten", VERBOTEN.search(t[s]) is None)
        g(f"seo {h} 50 in beiden", all("CHF 50" in t[s] and "10" in t[s] for s in ("de", "fr")))
    for h, b in FR_BODY.items():
        g(f"fr_body {h} kein ß", "ß" in b, False)
        for tag in ("p", "h2", "h3", "ul", "li", "a", "strong"):
            g(f"fr_body {h} <{tag}>", len(re.findall(rf"<{tag}[ >]", b)), b.count(f"</{tag}>"))
    g("angleichen: 2 von 6 neu", betraege_angleichen("CHF 4.90 CHF 9 CHF 23.90 CHF 50. CHF 50 CHF 4.90.", "CHF 15.90 à CHF 9, CHF 23.40; CHF 50. CHF 50 CHF 4.90."), "CHF 4.90 à CHF 9, CHF 23.90; CHF 50. CHF 50 CHF 4.90.")
    g("angleichen: andere Reihenfolge bleibt", betraege_angleichen("CHF 1 CHF 2 CHF 3", "CHF 3 CHF 1 CHF 2"), "CHF 3 CHF 1 CHF 2")
    g("angleichen: andere Anzahl bleibt", betraege_angleichen("CHF 1 CHF 2", "CHF 1"), "CHF 1")
    ids = list("abcdef")
    g("vorn", "".join(umsortiert(ids, zuege(ids, ["d", "b"]))), "dbacef")
    g("spaeter hinten", umsortiert(ids, zuege(ids, ["d"], [("a", 5)])).index("a") >= 4)
    g("spaeter zu gross", umsortiert(ids, zuege(ids, [], [("a", 99)]))[-1], "a")
    P = lambda t, pr=10, s="ACTIVE": {"title": t, "status": s, "priceRangeV2": {"minVariantPrice": {"amount": str(pr)}}}
    k = KOPF["pc-gaming"]
    g("Sticker zählt nicht", ab_preis([P("Sticker «Gaming-Headset»", 4.9), P("Gaming-Maus", 15.9), P("Maus Entwurf", 5, "DRAFT")], k["zaehlt"], k["zaehlt_nicht"]), 15.9)
    g("finde eindeutig", finde([P("Set A"), P("Set AB")], "Set A")["title"], "Set A")
    g("finde mehrdeutig", finde([P("Set A1"), P("Set A2")], "Set A"), None)
    for s in ("de", "fr"):
        roh = "\n<p>Alt</p>" + RATGEBER[s]["karte"][0] + "</span><br>" + R_BILD[0]
        eins = ratgeber_neu(roh, s, 16.9)
        g(f"ratgeber {s} idempotent", ratgeber_neu(eins, s, 16.9), eins)
        g(f"ratgeber {s} Preis zieht nach", "CHF 17.90" in ratgeber_neu(eins, s, 17.9) and ratgeber_neu(eins, s, 17.9).count(RMA) == 1)
        import wickel_kombi_2212 as w
        g(f"ratgeber {s} Wickel-Kombi-Anker heil", RATGEBER[s]["karte"][1].endswith(RATGEBER[s]["karte"][0]) and w.TEXTE[s][1][0].startswith(RATGEBER[s]["karte"][0]))
        g(f"ratgeber {s} ab-Preis ohne Varianten-Link", "variant=" in RATGEBER[s]["oben"], False)
    g("ohne_preis", ohne_preis("Ab CHF 15.90, x"), ohne_preis("Ab CHF 16.90,  x"))
    try:
        tausche("x", [("fehlt", "neu")], "t"); g("fehlender Anker bricht ab", False)
    except ValueError:
        pass
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else "OK"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    teile = tuple(t for t in os.environ.get("NUR", ",".join(TEILE)).split(",") if t in TEILE)
    ernst = os.environ.get("SCHARF") == "1"
    if "--wache" in argv:
        return wache(gql, os.environ.get("FIX") == "1")
    if "--zurueck" in argv:
        return zurueck(gql, teile, ernst)
    if selbsttest():
        return 1
    p = plan(gql, teile)
    zeige(p, teile)
    if "--sichern" in argv:
        if p["fehler"]:
            print("NICHT gesichert (Fehler oben)"); return 3
        e = eintraege(p, teile); sichern(e)
        print(f"GESICHERT (Shop nur gelesen): {len(e)} Objekte → {SICH}")
        return 0
    if not ernst:
        print("PROBELAUF — nichts geschrieben (SCHARF=1 schreibt)")
        return 0
    return scharf(gql, p, teile)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
