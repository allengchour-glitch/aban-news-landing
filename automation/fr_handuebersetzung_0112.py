#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_handuebersetzung_0112.py — zwei von Hand übersetzte Produkte (01.12.2026), registriert über fr_uebersetzen.registrieren().

ANLASS: Die zwei letzten Bestellungen über /fr/-Produktseiten (#1046 Mini-Projektor, #1052 Memory-Foam-Nackenkissen) betrafen Produkte
OHNE jede französische Übersetzung (gemessen 01.12.). Groq-Tageskontingent war an dem Tag leer → von Hand, Struktur garantiert:
der französische body_html entsteht aus dem deutschen, indem NUR Textstücke ersetzt werden (Tags/Styles/Links bleiben byte-gleich).

  python3 automation/fr_handuebersetzung_0112.py [--live]
"""
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import fr_uebersetzen as f  # noqa: E402

GEMEINSAM = [
    ("<strong>🛡️ Sorglos shoppen:</strong> ✅ Geprüfte Angaben · 🚚 Lieferung 10–20 Werktage · 🔄 30 Tage Rückgabe · 🇨🇭 Schweizer Shop · 💳 TWINT, Karte &amp; Klarna.",
     "<strong>🛡️ Achetez l'esprit tranquille :</strong> ✅ Informations vérifiées · 🚚 Livraison 10–20 jours ouvrés · 🔄 30 jours de retour · 🇨🇭 Boutique suisse · 💳 TWINT, carte &amp; Klarna."),
    ("<strong>🛍️ Das könnte dir auch gefallen:</strong>", "<strong>🛍️ Cela pourrait aussi vous plaire :</strong>"),
    ("Bestseller</a>", "Best-sellers</a>"),
    ('href="/collections/bestseller-premium-heroes"', 'href="/fr/collections/bestseller-premium-heroes"'),
    ("<h3>Das zeichnet es aus</h3>", "<h3>Ses atouts</h3>"),
    ("<h4>Produktdetails</h4>", "<h4>Détails du produit</h4>"),
    ("<strong>Gewicht:</strong>", "<strong>Poids :</strong>"),
]

PRODUKTE = {
    "memory-foam-nackenkissen-schmetterlingsform-619900": {
        "title": "Oreiller cervical à mémoire de forme, forme papillon",
        "product_type": "Maison & Déco",
        "meta_title": "Oreiller cervical à mémoire de forme, forme papillon | LuxeStyle CH",
        "meta_description": "Cet oreiller cervical en forme de papillon soutient vos cervicales pendant le sommeil. Poids : env. 1,3 kg.",
        "ersetze": GEMEINSAM + [
            ("Dieses Nackenkissen in Schmetterlingsform stützt deine Halswirbelsäule beim Schlafen. Es ist für eine Person geeignet und kann im "
             "Schlafzimmer, Hotel oder Wohnheim verwendet werden. Das Kissen besteht aus Polyurethan-Memory-Schaum und ist in verschiedenen "
             "Ausführungen wie Kationischem Stoff in Dunkelgrau oder Air-Layer-Stoff in Grau und Weiss erhältlich. Die Herstellung erfolgt im "
             "Double Edge-Cutting Verfahren. Geliefert wird ein Kissen.",
             "Cet oreiller cervical en forme de papillon soutient vos cervicales pendant le sommeil. Il convient à une personne et peut être utilisé "
             "dans la chambre, à l'hôtel ou en résidence étudiante. L'oreiller est en mousse à mémoire de forme en polyuréthane et existe en "
             "plusieurs versions, par exemple en tissu cationique gris foncé ou en tissu Air-Layer gris et blanc. Il est fabriqué selon le procédé "
             "de découpe à double bord. Un oreiller est livré."),
            ("<li>Stützt die Halswirbelsäule</li>", "<li>Soutient les cervicales</li>"),
            ("<li>Aus Polyurethan-Memory-Schaum</li>", "<li>En mousse à mémoire de forme en polyuréthane</li>"),
            ("<li>Für eine Person geeignet</li>", "<li>Convient à une personne</li>"),
            ("<li>In verschiedenen Stoffen verfügbar</li>", "<li>Disponible en plusieurs tissus</li>"),
            (" ca. 1.3 kg", " env. 1,3 kg"),
            ('<a href="/collections/wohnen-dekoration">Wohnen &amp; Deko</a>', '<a href="/fr/collections/wohnen-dekoration">Maison &amp; Déco</a>'),
        ],
    },
    "mini-projektor-1080p-yg300-kompakt-leicht-e96804": {
        "title": "Mini-projecteur 1080p YG300 – compact et léger",
        "product_type": "Électronique",
        "meta_title": "Mini-projecteur 1080p YG300 – compact et léger | LuxeStyle CH",
        "meta_description": "Idéal pour les petites pièces ou en déplacement : ce mini-projecteur diffuse films, présentations ou images en haute qualité. Matière : plastique.",
        "ersetze": GEMEINSAM + [
            ("Für kleine Räume oder unterwegs eignet sich dieser Mini-Projektor, um Filme, Präsentationen oder Bilder in hoher Qualität zu zeigen. "
             "Er wiegt nur 300\u202fg und ist dadurch extrem handlich. Der 1080p LED-Projektor kann über einen Powerbank betrieben werden, sodass du ihn "
             "auch ohne Stromanschluss nutzen kannst. Das Design ist kompakt und lässt sich problemlos in einer Tasche verstauen.",
             "Idéal pour les petites pièces ou en déplacement, ce mini-projecteur permet de diffuser films, présentations ou images en haute qualité. "
             "Il ne pèse que 300\u202fg et reste donc extrêmement maniable. Ce projecteur LED 1080p peut fonctionner avec une batterie externe : vous pouvez "
             "donc l'utiliser même sans prise de courant. Son design compact se range sans problème dans un sac."),
            ("<li>LED-Lichtquelle</li>", "<li>Source lumineuse LED</li>"),
            ("<li>Powerbank-kompatibel</li>", "<li>Compatible avec une batterie externe</li>"),
            ("<li>Kompakte Grösse</li>", "<li>Format compact</li>"),
            ("<li>Einfache Aufstellung</li>", "<li>Installation facile</li>"),
            ("<strong>Material:</strong> Kunststoff", "<strong>Matière :</strong> Plastique"),
            (" ca. 100 g", " env. 100 g"),
            ('<a href="/collections/trends-gadgets">Trends &amp; Gadgets</a>', '<a href="/fr/collections/trends-gadgets">Tendances &amp; Gadgets</a>'),
        ],
    },
}


def bauen(qu, spez):
    body = qu["body_html"]
    for de, fr in spez["ersetze"]:
        if de not in body:
            raise SystemExit(f"Textstück nicht im deutschen Body: {de[:60]!r}")
        body = body.replace(de, fr)
    out = {k: spez[k] for k in ("title", "product_type", "meta_title", "meta_description")}
    out["body_html"] = body
    return out


def main():
    live = "--live" in sys.argv
    for h, spez in PRODUKTE.items():
        p = f.lesen(h)
        if not p or p["status"] != "ACTIVE":
            print("nicht aktiv:", h)
            continue
        qu = f.quelle(p)
        fr = bauen(qu, spez)
        befund = {k: f.pruefe(k, qu[k], v) for k, v in fr.items() if f.pruefe(k, qu[k], v)}
        if befund:
            print("⚠️", h, befund)
            continue
        n = f.registrieren(p, fr, live)
        print(("geschrieben+zurückgelesen " if live else "geprüft (trocken) ") + h, len(fr), "Felder", n if live else "")


if __name__ == "__main__":
    main()
