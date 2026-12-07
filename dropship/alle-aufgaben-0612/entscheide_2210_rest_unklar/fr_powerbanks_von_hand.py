#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sauber-Bilanz T1 (07.12.2026): Seitentitel/Meta/Text der zwei Powerbank-Kollektionen auf /fr/ von Hand uebersetzen.

ANLASS: `/fr/collections/powerbanks` hatte `<title>Powerbanks kaufen: Mini, magnetisch & Solar | LuxeStyle</title>` (deutsch), `/fr/collections/powerbanks-solar`
`Solar-Powerbanks online kaufen | LuxeStyle CH`. GEMESSEN (Admin): fr nur `title` vorhanden; body_html, meta_title, meta_description fehlen (beide Kollektionen).
Der Groq-Trockenlauf (`fr_uebersetzen.py c:powerbanks c:powerbanks-solar`) scheiterte am 07.12. ~00:50 UTC an «Groq-Tageskontingent aller Modelle/Schluessel erschoepft»
-> die Texte stehen hier von Hand (Sie-Form -> «vous», Schweizer Franzoesisch), die Pruefung ist die des Verfahrens (`fr_uebersetzen.pruefe`: Tag-Folge, Zahlen,
href nur mit /fr-Praefix, keine deutschen Woerter, Laenge, «jours ouvres» nur mit «Werktage»), Schreiben/Ruecklesen ueber `fr_uebersetzen.registrieren`.

  python3 fr_powerbanks_von_hand.py           # Trockenlauf: liest frisch, prueft, schreibt NICHTS
  python3 fr_powerbanks_von_hand.py --live    # schreibt nur, wenn ALLE Pruefungen leer sind; liest zurueck
Rueckweg: translationsRemove(resourceId, [body_html, meta_title, meta_description], [fr]) je Kollektion (vorher gab es diese drei Schluessel nicht).
"""
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "automation"))
import fr_uebersetzen as F  # noqa: E402

TEXTE = {
    "c:powerbanks": {
        "meta_title": "Batteries externes : mini, magnétiques & solaires | LuxeStyle",
        "meta_description": "Acheter une powerbank : mini, magnétique, avec câble ou solaire. Capacité en mAh et connectique en comparaison. Livraison gratuite en Suisse dès CHF 50 après rabais.",
        "body_html": """<p>Batteries mobiles pour recharger en déplacement : powerbanks de nombreuses capacités, magnétiques, sans fil, avec câble intégré ou avec cellule solaire.</p>
<h2>Acheter une powerbank : ce qui compte</h2>
<ul>
<li>
<strong>Capacité :</strong> L'indication en mAh dit combien d'énergie les cellules peuvent stocker. Lors de la recharge, il y a des pertes : en général, environ 60 à 70 pour cent sont réellement utilisables. Une powerbank de 10'000 mAh recharge un smartphone moyen environ une à deux fois, une de 20'000 mAh logiquement plus souvent.</li>
<li>
<strong>Connectique :</strong> L'USB-C est la prise courante et recharge souvent aussi la powerbank elle-même plus rapidement. Les modèles à plusieurs sorties alimentent deux appareils ou plus en même temps ; la puissance par prise figure sur la page du produit, pour autant que le fournisseur l'indique.</li>
<li>
<strong>Puissance de charge :</strong> Pour une charge rapide, la powerbank, le câble et l'appareil doivent prendre en charge le même protocole, par exemple l'USB Power Delivery. S'il en manque un, l'appareil se recharge plus lentement.</li>
<li>
<strong>Format :</strong> Les mini-modèles tiennent dans la poche de la veste ; les modèles de 20'000 mAh et plus sont plus grands et plus lourds. Les powerbanks magnétiques se fixent aux téléphones dotés d'un anneau magnétique ou d'une coque adaptée ; les modèles avec câble intégré vous évitent le câble volant.</li>
<li>
<strong>Modèles solaires :</strong> La petite cellule solaire ne fournit que peu d'énergie ; elle sert de réserve de secours en plein air, mais pas de moyen de charge principal.</li>
</ul>
<h3>Une powerbank est-elle autorisée en avion ?</h3>
<p>Les powerbanks vont dans le bagage à main, pas dans la valise en soute. Jusqu'à 100 Wh, elles sont autorisées sans autorisation spéciale chez la plupart des compagnies aériennes ; à 3,7 V, environ 27'000 mAh correspondent à environ 100 Wh. Certaines compagnies limitent le nombre ou l'utilisation à bord : consultez donc avant le vol les règles de votre compagnie.</p>
<h3>Comment utiliser une powerbank en toute sécurité ?</h3>
<p>Protégez-la de la chaleur et de l'humidité, n'utilisez pas de powerbank présentant des dommages visibles ou un boîtier gonflé et ne la laissez pas charger sur des surfaces molles comme un lit ou un canapé. Les <a href="/fr/collections/ladekabel-datenkabel">câbles de charge</a>, les <a href="/fr/collections/ladegeraete-netzteile">blocs d'alimentation</a> et les <a href="/fr/collections/kabellos-laden">chargeurs sans fil</a> s'y associent bien.</p>
<h2>Questions fréquentes</h2><h3>Quelles powerbanks existe-t-il ?</h3><p>Il existe des powerbanks de format mini et ultra-fin, à charge magnétique ou sans fil, avec affichage numérique, des modèles solaires et des modèles outdoor. Les indications de capacité et de connectique figurent sur la page du produit, pour autant que le fournisseur les donne.</p><h3>Combien coûte une powerbank ?</h3><p>De CHF 16.90 à CHF 74.90 ; le prix d'entrée moyen est de CHF 24.90, et presque toutes les powerbanks démarrent sous CHF 50. À partir de CHF 50 de commande, après déduction des rabais, la livraison en Suisse est gratuite ; en dessous, elle coûte CHF 7.</p><h3>Quel est le délai de livraison ?</h3><p>Pour la Suisse, comptez 10 à 20 jours ouvrés en envoi direct, pour le Liechtenstein 15 à 45 jours. La date de livraison indiquée sur la page du produit fait foi.</p><h3>Puis-je retourner une powerbank ?</h3><p>Oui, non utilisée et dans son emballage d'origine, dans les 30 jours suivant la réception. Annoncez le retour par e-mail à info@luxestyle.ch ; les frais de renvoi sont à votre charge, sauf en cas de défaut ou d'erreur de livraison.</p><h3>Comment puis-je payer ?</h3><p>Avec TWINT, Klarna (achat sur facture), carte, PayPal ou Apple Pay.</p>
<!-- ls-verwandt --><p class="ls-verwandt-eltern">Retour à l'aperçu : <a href="/fr/collections/handy-zubehoer">Téléphone &amp; recharge</a></p><!-- /ls-verwandt -->""",
    },
    "c:powerbanks-solar": {
        "meta_title": "Acheter des powerbanks solaires en ligne | LuxeStyle CH",
        "meta_description": "Acheter des powerbanks solaires en ligne. Livraison en Suisse, livraison gratuite dès CHF 50 après rabais.",
        "body_html": "<p>Powerbanks solaires issues de notre sélection «Batteries externes».</p>",
    },
}


def main(live):
    rot, plan = 0, []
    for h, fr in TEXTE.items():
        p = F.lesen(h)
        if not p:
            print("NICHT GEFUNDEN", h)
            return 1
        q = F.quelle(p)
        schon = {x["key"] for x in p["translations"]}
        for feld, text in fr.items():
            if feld in schon:
                print("  uebersprungen (fr existiert schon):", h, feld)
                continue
            b = F.pruefe(feld, q.get(feld, ""), text)
            print("  %-20s %-17s DE %5d B -> FR %5d B | Befunde: %s" % (h, feld, len(q.get(feld, "")), len(text), b or "keine"))
            rot += 1 if b else 0
        plan.append((p, {k: v for k, v in fr.items() if k not in schon}))
    if rot:
        print("ROT:", rot, "Pruefung(en) -> nichts geschrieben")
        return 1
    if not live:
        print("Trockenlauf ok, nichts geschrieben")
        return 0
    zurueck = []
    for p, fr in plan:
        if not fr:
            continue
        n = F.registrieren(p, fr, True)
        print("geschrieben:", p["handle"], n, "Felder (Ruecklesen in registrieren() geprueft)")
        zurueck.append({"resourceId": p["id"], "handle": p["handle"], "keys": list(fr.keys())})
    json.dump(zurueck, open(os.path.join(HIER, "T1_powerbanks_zurueck.json"), "w"), ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main("--live" in sys.argv[1:]))
