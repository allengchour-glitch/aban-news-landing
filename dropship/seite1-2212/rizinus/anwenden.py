"""Lücken im Rizinus-Ratgeber schliessen (22.12.2026). Ohne SCHARF=1 nur Prüfung."""
import json, os
from lib import *

L = "/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung"


def einmal(text, alt, neu):
    assert text.count(alt) == 1, (alt[:70], text.count(alt))
    return text.replace(alt, neu)


NACHT_DE = """<h2 id="ueber-nacht">Rizinusöl-Wickel über Nacht: so bereitest du dich vor</h2>
<p>Wenn du den Wickel über Nacht tragen möchtest, plane vor allem für die Flecken:</p>
<ul>
  <li>Teste das Öl 24 Stunden vorher an einer kleinen Hautstelle.</li>
  <li>Nimm nur so viel Öl, dass die Einlage feucht ist, nicht triefend.</li>
  <li>Leg ein altes Leintuch oder Badetuch unter dich und zieh alte Kleidung an.</li>
  <li>Schliess den Wickel locker, er soll nicht einschnüren.</li>
  <li>Schlaf nicht mit Wärmflasche oder Heizkissen auf dem Wickel.</li>
  <li>Nimm am Morgen die Ölreste mit einem Tuch ab und bewahr den Wickel im Beutel oder Glas auf.</li>
</ul>
<p>Für den ersten Versuch sind 20 bis 45 Minuten am Abend der einfachere Einstieg. Reagiert die Haut gereizt, nimm den Wickel sofort ab.</p>

"""
NACHT_FR = """<h2 id="ueber-nacht">La compresse à l'huile de ricin pendant la nuit : comment vous préparer</h2>
<p>Si vous voulez garder la compresse toute la nuit, pensez surtout aux taches :</p>
<ul>
  <li>Testez l'huile 24 heures auparavant sur une petite zone de peau.</li>
  <li>Mettez juste assez d'huile pour que la compresse soit humide, sans dégouliner.</li>
  <li>Placez un vieux drap ou une serviette sous vous et portez de vieux vêtements.</li>
  <li>Fermez la compresse sans serrer.</li>
  <li>Ne dormez pas avec une bouillotte ou un coussin chauffant sur la compresse.</li>
  <li>Le matin, retirez les restes d'huile avec un tissu et rangez la compresse dans un sachet ou un bocal.</li>
</ul>
<p>Pour un premier essai, 20 à 45 minutes le soir sont plus simples. Si la peau s'irrite, retirez la compresse immédiatement.</p>

"""
F_DE = "Muss ich den Wickel vor dem ersten Gebrauch waschen?"
A_DE = "Der Lieferant gibt weder eine Waschanleitung noch eine Vorbehandlung an. Wenn du den Wickel vor der ersten Anwendung reinigen möchtest, ist eine kurze Handwäsche in lauwarmem Wasser mit mildem Waschmittel der schonende Weg. Lass ihn vollständig trocknen, bevor Öl darauf kommt. Ob Farbe und Form dabei gleich bleiben, können wir nicht zusagen."
F_FR = "Faut-il laver la compresse avant la première utilisation ?"
A_FR = "Le fournisseur n'indique ni consigne de lavage ni préparation. Si vous souhaitez la nettoyer avant la première application, un court lavage à la main à l'eau tiède avec une lessive douce est la solution la plus douce. Laissez-la sécher complètement avant d'y mettre de l'huile. Nous ne pouvons pas garantir que la couleur et la forme restent identiques."


def ratgeber(t, marke, nacht, f, a):
    t = einmal(t, marke, nacht + marke)
    t = einmal(t, '<script type="application/ld+json">', f'<h3>{f}</h3><p>{a}</p><script type="application/ld+json">')
    i = t.index('<script type="application/ld+json">') + len('<script type="application/ld+json">')
    j = t.index("</script>", i)
    ld = json.loads(t[i:j])
    ld["mainEntity"].append({"@type": "Question", "name": f, "acceptedAnswer": {"@type": "Answer", "text": a}})
    return t[:i] + json.dumps(ld, ensure_ascii=False) + t[j:]


TITEL = "Rizinusöl-Wickel Anleitung: über Nacht, Dauer & Öl"
META_FR_T = "Compresse à l'huile de ricin : mode d'emploi, nuit, durée"
META_FR_D = "Combien de temps, à quelle fréquence, aussi la nuit ? Quelle huile, quelle compresse, chaleur et entretien : le déroulement pas à pas, expliqué sobrement."

s = stand()
assert s["prod"]["status"] == "ACTIVE"
de = ratgeber(s["art_de"], "<h2>Pflege und Haltbarkeit</h2>", NACHT_DE, F_DE, A_DE)
fr = ratgeber(s["art_fr"]["body_html"]["value"], "<h2>Entretien et durée de conservation</h2>", NACHT_FR, F_FR, A_FR)
pde = einmal(s["prod_de"], "Teste das Öl vorher an einer kleinen Hautstelle.</p>",
             f'Teste das Öl vorher an einer kleinen Hautstelle. Mehr dazu: <a href="{L}#ueber-nacht">Rizinusöl-Wickel über Nacht vorbereiten</a>.</p>')
pfr = einmal(s["prod_fr"]["body_html"]["value"], "Testez d'abord l'huile sur une petite zone de peau.</p>",
             f'Testez d\'abord l\'huile sur une petite zone de peau. En savoir plus : <a href="/fr{L}#ueber-nacht">préparer la compresse pour la nuit</a>.</p>')
assert not s["redirects"]
if os.environ.get("SCHARF") != "1":
    print("TROCKEN ok · Titel", len(TITEL), "Zeichen")
    raise SystemExit(0)
if not os.path.exists(os.path.join(HIER, "sicherung.json")):
    json.dump(s, open(os.path.join(HIER, "sicherung.json"), "w"), ensure_ascii=False, indent=1)

art_body(de)
fr_setzen(ART, {"body_html": fr})
art_titel(TITEL)
fr_setzen(ART, {"meta_title": META_FR_T, "meta_description": META_FR_D})
prod_body(pde)
fr_setzen(PID, {"body_html": pfr})
ok(q("mutation($r:UrlRedirectInput!){urlRedirectCreate(urlRedirect:$r){userErrors{field message}}}",
     {"r": {"path": PFAD, "target": ZIEL}})["urlRedirectCreate"])

n = stand()
pr = {
    "Ratgeber DE Abschnitt+Frage": 'id="ueber-nacht"' in n["art_de"] and F_DE in n["art_de"] and n["art_de"].count(F_DE) == 2,
    "Ratgeber DE ld+json": '<script type="application/ld+json">' in n["art_de"],
    "Ratgeber FR aktuell": 'id="ueber-nacht"' in n["art_fr"]["body_html"]["value"] and not n["art_fr"]["body_html"]["outdated"],
    "Titel": n["art_titel"] == TITEL,
    "FR Meta": n["art_fr"].get("meta_title", {}).get("value") == META_FR_T and n["art_fr"].get("meta_description", {}).get("value") == META_FR_D,
    "Produkt DE": "#ueber-nacht" in n["prod_de"],
    "Produkt FR aktuell": "#ueber-nacht" in n["prod_fr"]["body_html"]["value"] and not n["prod_fr"]["body_html"]["outdated"],
    "Produkt Titel/SEO/Status unverändert": all(n["prod"][k] == s["prod"][k] for k in ("title", "seo", "status", "handle")),
    "Weiterleitung": [(r["path"], r["target"]) for r in n["redirects"]] == [(PFAD, ZIEL)],
}
for k, v in pr.items():
    print(("ok   " if v else "FEHL ") + k)
json.dump({"art_de": n["art_de"], "art_titel": n["art_titel"], "art_fr": n["art_fr"]["body_html"]["value"],
           "prod_de": n["prod_de"], "prod_fr": n["prod_fr"]["body_html"]["value"]}, open(os.path.join(HIER, "geschrieben.json"), "w"), ensure_ascii=False, indent=1)
raise SystemExit(0 if all(pr.values()) else 1)
