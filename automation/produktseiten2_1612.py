#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""produktseiten2_1612.py — 6 ChatGPT-Landeseiten wie eine kritische Kundin geprüft und chirurgisch korrigiert (16.12.2026).

Quelle jeder Angabe: CJ-Datenblatt (product/query) + die Grössentabellen-Bilder des Lieferanten (von Hand gelesen,
Bilder in der CJ-Beschreibung) + Herstellerbild der Tasche (38 × 30 × 9 cm). Nichts geschätzt.

  Haltungsgurt 614700  Heilversprechen weg («gesunde Körperhaltung», «Ausrichtung der Wirbelsäule»), Grösse nach Taillenumfang
  Umhängetasche 179072 «Eine Messenger Bag ist im Lieferumfang enthalten» (Übersetzungsrest) weg, Masse + Trageweise
  Langmantel 602100    Komma-Liste → Satz, «ca. 1.4 kg – 1.4 kg» → «ca. 1.4 kg», Masstabelle
  Bademantel 632900    verwies auf eine Masstabelle, die fehlte → Tabelle; Rohliste «Funktionen: …» weg
  Epoxy-Set be1690     Inhalt laut Lieferantenbild, «Harz nicht enthalten», «Orgonite, Pendel» weg
  Strickmantel 600600  Grammatik («eine gute Wahl, der dich»), Masstabelle

KLASSE: «ca. X kg – X kg (je nach Variante)» (cj_specs.gewichtText rundete beide Enden gleich) — Quelle in cj_specs.mjs
behoben; --klasse ersetzt den Text auf allen Seiten aus dem Voll-Export (/tmp/versprechen_export.jsonl).

  python3 automation/produktseiten2_1612.py              Trockenlauf
  SCHARF=1 python3 automation/produktseiten2_1612.py     schreiben (Sicherung dropship/_produktseiten_vor_1612/<handle>.json)
  SCHARF=1 python3 automation/produktseiten2_1612.py --klasse
"""
import json, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
from kaufwille_zeile import gql  # noqa: E402
from masstabelle_schreiben import block_html  # noqa: E402

SCHARF = os.environ.get("SCHARF") == "1"
SICHER = os.path.join(REPO, "dropship", "_produktseiten_vor_1612")
TRUST = '<div style="background:#f7faf7'
Q = ('query($h:String!){productByHandle(handle:$h){id handle title descriptionHtml seo{title description}'
     ' translations(locale:"fr"){key value}}}')
M = ('mutation($i:ProductInput!){productUpdate(input:$i){product{descriptionHtml seo{description}} userErrors{message}}}')
DUP = re.compile(r'ca\. (\d+(?:\.\d+)? (?:kg|g)) – \1 \(je nach Variante\)')


def tab(spalten, werte, messart="umfang"):
    return block_html({"spalten": spalten, "werte": werte, "reihe": list(werte), "messart": messart, "anzeige": {}})


GURT_TAB = ('<div class="ls-masstabelle"><h4>📏 Grösse nach Taillenumfang (cm, laut Hersteller)</h4>'
            '<table><thead><tr><th>Grösse</th><th>Taillenumfang</th></tr></thead><tbody>'
            '<tr><td>S</td><td>65–80</td></tr><tr><td>M</td><td>80–95</td></tr>'
            '<tr><td>L</td><td>95–110</td></tr><tr><td>XL</td><td>110–120</td></tr></tbody></table>'
            '<p>Rückenteil ca. 28 cm hoch. Miss deinen Taillenumfang mit einem Massband; liegst du zwischen zwei Grössen, '
            'nimm die grössere.</p></div><!--/ls-masstabelle-->')

AENDERUNGEN = {
    "haltungskorrektur-gurt-fur-rucken-und-schulter-614700": {
        "ersetze": [
            (r"<p>Dieser Haltungskorrektur-Gurt unterstützt dich dabei.*?angenehm zu tragen macht\.</p>",
             "<p>Dieser Haltungsgurt erinnert dich im Alltag, im Büro oder beim Sport daran, aufrecht zu sitzen und zu stehen. "
             "Die gepolsterten Träger ziehen die Schultern sanft nach hinten, die Klettverschlüsse lassen sich einfach "
             "nachstellen. Er ist unisex, in Schwarz und in vier Grössen erhältlich und besteht aus Polyesterfaser und Nylon. "
             "Der Gurt ist kein Medizinprodukt: Bei Rückenbeschwerden frag bitte deine Ärztin oder deinen Arzt.</p>"),
            (r"<ul>\s*<li>Unterstützt eine aufrechte Sitz- und Stehposition</li>.*?</ul>",
             "<ul>\n<li>Erinnert dich an eine aufrechte Sitz- und Stehhaltung</li>\n"
             "<li>Zieht die Schultern sanft nach hinten</li>\n"
             "<li>Gepolsterte Schulterträger, mit Klettverschluss verstellbar</li>\n"
             "<li>Unisex, Farbe Schwarz</li>\n<li>Material: Polyesterfaser und Nylon</li>\n</ul>"),
        ],
        "tabelle": GURT_TAB,
    },
    "umhangetasche-aus-rindsleder-und-canvas-179072": {
        "ersetze": [
            (r"<p>Diese Umhängetasche ist praktisch für den Alltag.*?im Lieferumfang enthalten\.</p>",
             "<p>Diese Umhängetasche im Messenger-Stil verbindet festes Canvas mit Klappe, Riemen und Eckbesätzen aus "
             "Rindsleder. Das Hauptfach schliesst mit Reissverschluss; innen gibt es ein Reissverschlussfach, ein Handyfach "
             "und ein Fach für Dokumente, aussen auf der Rückseite eine weitere Reissverschlusstasche. Du trägst sie am "
             "Tragegriff oder am verstellbaren Schultergurt mit Karabinern. Das Material ist eher fest, die Tasche behält "
             "ihre Form. Masse laut Hersteller: ca. 38 × 30 × 9 cm.</p>"),
            (r"<ul>\s*<li>Aus Rindsleder und Canvas gefertigt</li>.*?</ul>",
             "<ul>\n<li>Canvas mit Klappe und Riemen aus Rindsleder</li>\n"
             "<li>Hauptfach mit Reissverschluss, Reissverschlusstasche auf der Rückseite</li>\n"
             "<li>Innen: Reissverschlussfach, Handyfach und Dokumentenfach</li>\n"
             "<li>Tragegriff und verstellbarer Schultergurt</li>\n"
             "<li>Erhältlich in Armeegrün, Braun und Dunkelgrau</li>\n</ul>"),
            (r"<strong>Gewicht:</strong> ca\. 1\.1 kg</li>",
             "<strong>Gewicht:</strong> ca. 1.1 kg</li><li><strong>Masse:</strong> ca. 38 × 30 × 9 cm (B × H × T)</li>"),
        ],
        "seo": "Umhängetasche im Messenger-Stil aus Canvas und Rindsleder, ca. 38 × 30 × 9 cm, mit Handy- und Dokumentenfach. "
               "Lieferung in die Schweiz.",
    },
    "schwarzer-langmantel-mit-fellkragen-602100": {
        "ersetze": [
            (r"<p>Für den Winter in der Stadt\..*?Verfügbar in S, M, L, XL, XXL\.</p>",
             "<p>Langer, wattierter Steppmantel in Schwarz für kalte Tage in der Stadt. Er ist über 100 cm lang, locker "
             "geschnitten und hat Seitentaschen. Der Kragen aus Kunstfell lässt sich abnehmen. Obermaterial und Füllung sind "
             "aus 100 % Polyester. Erhältlich in S bis XXL; die Masse je Grösse stehen in der Tabelle unten.</p>"),
            (r"<li>Weiches Kunstfell</li>", "<li>Abnehmbarer Kragen aus weichem Kunstfell</li>\n<li>Wattiert, über 100 cm lang</li>"),
            (r"<li>Abnehmbarer Kragen</li>\n?", ""),
            (r"ca\. 1\.4 kg – 1\.4 kg \(je nach Variante\)", "ca. 1.4 kg"),
        ],
        "tabelle": tab(["Brustumfang", "Länge"], {"S": [108, 107], "M": [112, 108], "L": [118, 109], "XL": [124, 110], "XXL": [130, 111]}),
    },
    "warmes-fleece-pyjama-set-mit-kapuze-632900": {
        "ersetze": [
            (r"Er ist in den Farben Pink, hellem Leopardenmuster und dunklem Leopardenmuster erhältlich",
             "Er ist in Rosa mit weissem Leomuster, hellem Leopardenmuster und dunklem Leopardenmuster erhältlich"),
            (r"Bitte beachte, dass asiatische Grössen tendenziell kleiner ausfallen\. Wähle im Zweifelsfall die grössere Grösse "
             r"und prüfe die Masstabelle sorgfältig, um eine optimale Passform zu gewährleisten\.",
             "Die Grössen fallen eher klein aus: Vergleiche die Masse in der Tabelle unten und wähle im Zweifel eine Grösse grösser."),
            (r"<li>Erhältlich in Pink, hellem und dunklem Leopardenmuster</li>",
             "<li>Erhältlich in Rosa mit weissem Leomuster, hellem und dunklem Leopardenmuster</li>"),
            (r"<li>Funktionen: Lässig, Schlafen, Zuhause, Wärme, Komfort</li>", "<li>Kapuze mit kleinen Öhrchen, Bindegürtel 180 cm</li>"),
        ],
        "tabelle": tab(["Länge", "Brust", "Schulterbreite", "Ärmellänge"],
                       {"S": [108, 55, 43, 58], "M": [110, 57, 44, 59], "L": [112, 60, 45.5, 60.2], "XL": [114, 63, 47, 61.4]},
                       messart="flach"),
    },
    "83-teiliges-silikon-giessformen-epoxy-set-be1690": {
        "ersetze": [
            (r"<p>Dieses umfangreiche Set für Epoxidharz-Kunsthandwerk.*?Lebensdauer deiner Formen verlängert\.</p>",
             "<p>Mit diesem 83-teiligen Set giesst du Anhänger, Kugeln, Armreife und kleine Deko-Objekte aus Epoxidharz, zum "
             "Beispiel mit getrockneten Blüten oder Glitzer. Laut Lieferantenbild sind dabei: Silikonformen in vielen Formen "
             "(Anhänger, Kugel, Ring, Säulen), eine Box mit 12 Glitzerfarben, je 5 Messlöffel, Rührstäbchen und Pipetten, "
             "50 Ösenschrauben in Gold und Silber, ein Handbohrer mit Aufsätzen und ein Aufbewahrungsbeutel. Das Silikon ist "
             "flexibel, die fertigen Stücke lösen sich leicht, und die Formen lassen sich einfach reinigen. "
             "Epoxidharz und Härter sind nicht enthalten.</p>"),
            (r"<ul>\s*<li>Umfassendes 83-teiliges Set für Epoxidharz-Projekte\.</li>.*?</ul>",
             "<ul>\n<li>Silikonformen für Anhänger, Kugel, Ring und Säulen</li>\n"
             "<li>12 Glitzerfarben in einer Box (Farben zufällig)</li>\n"
             "<li>Werkzeug: Messlöffel, Rührstäbchen, Pipetten, Handbohrer</li>\n"
             "<li>50 Ösenschrauben in Gold und Silber für Anhänger</li>\n"
             "<li>Epoxidharz und Härter nicht enthalten</li>\n</ul>"),
        ],
        "seo": "83-teiliges Set mit Silikon-Giessformen, Glitzer und Werkzeug für Anhänger und Deko aus Epoxidharz "
               "(Harz nicht enthalten). Lieferung in die Schweiz.",
    },
    "langer-strickmantel-mit-kapuze-und-steppfutter-600600": {
        "ersetze": [
            (r"<p>Für kühle Tage ist dieser lange Strickmantel eine gute Wahl, der dich warmhält\. Er ist extra lang geschnitten, "
             r"mit einer Länge von über 100 cm\.",
             "<p>Dieser lange Strickmantel hält dich an kühlen Tagen warm. Er ist extra lang geschnitten, je nach Grösse "
             "101 bis 105 cm."),
        ],
        "tabelle": tab(["Brust", "Schulterbreite", "Länge", "Ärmellänge"],
                       {"S": [112, 56, 101, 48], "M": [116, 57, 103, 48], "L": [120, 58, 105, 50]}, messart="unklar"),
        "seo": "Langer Strickmantel mit Kapuze, Steppfutter und grossen Taschen, 101–105 cm lang, aus 100 % Polyester. "
               "Lieferung in die Schweiz.",
    },
}


def einsetzen(html_alt, block):
    neu = re.sub(r'<div class="ls-masstabelle">.*?</table>\s*<p>.*?</p>\s*</div>(?:<!--/ls-masstabelle-->)?', "", html_alt, flags=re.S)
    for anker in ('<div class="ls-produktdetails"', TRUST):
        i = neu.find(anker)
        if i >= 0:
            return neu[:i] + block + "\n" + neu[i:]
    return neu + block


def sichern(p):
    pfad = os.path.join(SICHER, p["handle"] + ".json")
    if not os.path.exists(pfad):
        json.dump(p, open(pfad, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def schreiben(p, neu, seo=None):
    i = {"id": p["id"], "descriptionHtml": neu}
    if seo:
        i["seo"] = {"title": p["seo"]["title"], "description": seo}
    r = gql(M, {"i": i})
    r = r.get("data", r)["productUpdate"]
    return r


def einzel():
    for h, plan in AENDERUNGEN.items():
        d = gql(Q, {"h": h}); p = d.get("data", d)["productByHandle"]
        alt = p["descriptionHtml"]; neu = alt
        for muster, ersatz in plan["ersetze"]:
            neu2, n = re.subn(muster, lambda m, e=ersatz: e, neu, count=1, flags=re.S)
            if n == 0 and ersatz not in neu:
                print(f"  ✗ {h}: Muster fehlt: {muster[:60]}");
            neu = neu2
        if plan.get("tabelle"):
            neu = einsetzen(neu, plan["tabelle"])
        fr = [t["key"] for t in p["translations"] if t["key"] in ("body_html", "meta_description")]
        print(f"{h}: {len(alt)} → {len(neu)} Zeichen, FR betroffen: {fr or 'keine'}")
        if not SCHARF:
            continue
        sichern(p)
        r = schreiben(p, neu, plan.get("seo"))
        zur = (r.get("product") or {}).get("descriptionHtml") or ""
        ok = not r["userErrors"] and (not plan.get("tabelle") or "ls-masstabelle" in zur) and "Messenger Bag ist im" not in zur
        print(f"  {'✓' if ok else '✗'} geschrieben {r['userErrors'] or ''}")
        time.sleep(0.5)


def klasse():
    ziele = []
    for l in open("/tmp/versprechen_export.jsonl"):
        o = json.loads(l)
        if DUP.search(o.get("descriptionHtml") or ""):
            ziele.append(o["handle"])
    print(f"Klasse «ca. X – X (je nach Variante)»: {len(ziele)} Seiten im Export")
    ok = fr_n = 0
    for h in ziele:
        d = gql(Q, {"h": h}); p = d.get("data", d)["productByHandle"]
        if not p:
            continue
        alt = p["descriptionHtml"]; neu = DUP.sub(lambda m: f"ca. {m.group(1)}", alt)
        frb = [t for t in p["translations"] if t["key"] == "body_html"]
        if frb and re.search(r"(\d+(?:[.,]\d+)? (?:kg|g)) – \1", frb[0]["value"]):
            fr_n += 1
        if neu == alt or not SCHARF:
            continue
        sichern(p)
        r = schreiben(p, neu)
        if not r["userErrors"] and not DUP.search((r.get("product") or {}).get("descriptionHtml") or ""):
            ok += 1
        time.sleep(0.3)
    print(f"  geschrieben {ok}/{len(ziele)}{'' if SCHARF else ' (TROCKEN)'} · FR-Text mit derselben Doppelung: {fr_n}")


if __name__ == "__main__":
    os.makedirs(SICHER, exist_ok=True)
    klasse() if "--klasse" in sys.argv else einzel()
