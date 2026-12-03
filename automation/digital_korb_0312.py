#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""digital_korb_0312.py — Warenkorb mit NUR Geschenkkarte(n) rechnet keine Versandkosten mehr vor (03.12.2026, Top-Landeseiten-QA, Befund b3b-1).

BEFUND (Prüfer + eigene Messung): die digitale Geschenkkarte (isGiftCard, alle drei Varianten requires_shipping = false, «Zustellung per E-Mail … Ohne Versandkosten») zeigte im Warenkorb
«Aktuell CHF 25.00 + CHF 7.00 Versand = CHF 32.00», «Noch CHF 25.00 bis zum Gratis-Versand» und «Versand in der Schweiz CHF 7 · noch CHF 25.00 bis zum Gratisversand». Die Kasse rechnet bei
einem Korb ohne versandpflichtige Ware keinen Versand — der Warenkorb versprach also eine Rechnung, die es nicht gibt (Weihnachten: Geschenkkarten sind das Last-Minute-Geschenk).
Ursache: Versandbalken (layout/theme.liquid, JS) und Hinweis (snippets/cart-summary.liquid) fragen nie, ob überhaupt etwas versendet wird.

WAS ES TUT (zwei kleine Einfügungen, Marker LX-DIGITAL-0312): ist `cart.requires_shipping` falsch (nur digitale Ware), sagen Balken und Hinweis «Digitale Zustellung per E-Mail · keine Versandkosten»;
sonst bleibt alles wie vorher (Körbe mit Ware ändern sich nicht). Dieselben Zeilen stehen in den kanonischen Quellen warenkorb_einig.JS_NEU und warenkorb_gratisversand._VORLAGE, damit deren Wächter
(«Live = Soll») grün bleiben.
STUFE 2 (Marker LX-DIGITAL2-0312, gleicher Tag): gemischter Korb (Karte + Ware). GEMESSEN mit draftOrderCalculate (Shopify-eigene Ratenrechnung, nichts angelegt): Ware 17.90 + Karte 50 (67.90) → die Kasse
bietet nur «Standard 7.00» — digitale Ware zählt NICHT zur Gratis-Schwelle; der Balken sagte dort «Gratis-Versand gesichert» (falsche Zusage). Jetzt: nur die versandpflichtige Ware zählt
(«noch X Ware … Geschenkkarten zählen nicht mit»). Körbe ohne digitale Ware: unverändert (die bewachten Rechenzeilen bleiben unberührt, die neuen Zweige kommen davor).

  python3 automation/digital_korb_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/digital_korb_0312.py      # sichern, schreiben (erst cart-summary, dann Balken), zurücklesen
  SCHARF=1 python3 automation/digital_korb_0312.py --zurueck
  python3 automation/digital_korb_0312.py --pruefen     # eine Zeile «DIGITAL-KORB: …» (nur lesen)
  python3 automation/digital_korb_0312.py --selbsttest  # ohne Netz (Anker, Idempotenz, Rückweg, Übereinstimmung mit den kanonischen Quellen)
Rückweg ohne Skript: theme_backup/layout__theme.liquid.vor-digital-0312 und theme_backup/snippets__cart-summary.liquid.vor-digital-0312 per themeFilesUpsert zurückschreiben.
"""
import hashlib
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-DIGITAL-0312"

B_DATEI = "layout/theme.liquid"
B_SICH = os.path.join(REPO, "theme_backup", "layout__theme.liquid.vor-digital-0312")
B_ANKER = "    if(chl){el.innerHTML='🎉 <strong>Gratis-Versand in der Schweiz</strong> · Ware ab Schweizer Lager · Du zahlst <strong>CHF '+end+'</strong>';}\n"
B_NEU = ("    if(cart.requires_shipping===false){el.innerHTML='📧 <strong>Digitale Zustellung per E-Mail</strong> · keine Versandkosten · Du zahlst <strong>CHF '+(tot/100).toFixed(2)+'</strong>';} /* " + MARKER + ": nur Geschenkkarte(n) im Korb → keine Versandrechnung */\n"
         "    else if(chl){el.innerHTML='🎉 <strong>Gratis-Versand in der Schweiz</strong> · Ware ab Schweizer Lager · Du zahlst <strong>CHF '+end+'</strong>';}\n")

S_DATEI = "snippets/cart-summary.liquid"
S_SICH = os.path.join(REPO, "theme_backup", "snippets__cart-summary.liquid.vor-digital-0312")
S_ANKER = "        {%- if lux_alle_chlager -%}\n          <span>🚚 <strong>Gratis-Versand in der Schweiz</strong> · Ware ab Schweizer Lager</span>\n"
S_NEU = ("        {%- if cart.requires_shipping == false -%}\n          <span>📧 <strong>Digitale Zustellung per E-Mail</strong> · keine Versandkosten</span>{%- comment -%} " + MARKER + ": nur Geschenkkarte(n) im Korb {%- endcomment -%}\n"
         "        {%- elsif lux_alle_chlager -%}\n          <span>🚚 <strong>Gratis-Versand in der Schweiz</strong> · Ware ab Schweizer Lager</span>\n")

# ---- Stufe 2: gemischter Korb (Karte + Ware) --------------------------------------------------------------------------------------------
MARKER2 = "LX-DIGITAL2-0312"
from warenkorb_einig import TARIF as _TARIF, BREITE as _BREITE, TEXT_SCHWELLE as _TEXT  # noqa: E402  (eine Quelle für Zahlen und Text)
B2_DIG = ("    var dig=0;(cart.items||[]).forEach(function(i){if(i.requires_shipping===false)dig+=(i.final_line_price||0);}); /* " + MARKER2 + ": digitale Ware (Geschenkkarte) zaehlt nicht zur Gratis-Schwelle — "
          "gemessen 03.12. (draftOrderCalculate): Ware 17.90 + Karte 50 → Kasse nur «Standard 7.00» */\n")
B2_ERSTE = B_NEU.split("\n")[0] + "\n"            # die Zeile des digitalen Zweigs (Stufe 1)
B2_ZWEITE = B_NEU.split("\n")[1] + "\n"            # «else if(chl){…»
B2_MISCH = ("    else if(dig>0){var totS=tot-dig; /* " + MARKER2 + ": Karte + Ware: nur die Ware zaehlt */\n"
            f"      if(totS>={_TARIF}){{el.innerHTML='🎉 <strong>Gratis-Versand gesichert</strong> · Geschenkkarte nicht eingerechnet · Du zahlst <strong>CHF '+(tot/100).toFixed(2)+'</strong>';}}\n"
            f"      else{{el.innerHTML='🚚 Noch <strong>CHF '+(({_TARIF}-totS)/100).toFixed(2)+'</strong> Ware bis zum Gratis-Versand ({_TEXT}, Geschenkkarten zählen nicht mit)'+\n"
            f"      '<div class=\"track\"><div class=\"fill\" style=\"width:'+Math.min(100,Math.round(totS/{_BREITE}*100))+'%\"></div></div>'+\n"
            "      '<div style=\"margin-top:6px;color:#5b5346\">Aktuell CHF '+(tot/100).toFixed(2)+' + CHF '+(VERSAND/100).toFixed(2)+' Versand = <strong style=\"color:#2b2b2b\">CHF '+((tot+VERSAND)/100).toFixed(2)+'</strong></div>';}}\n")
S2_UNLESS = "    {%- unless cart == empty -%}\n      {%- assign lux_kein_mr = true -%}"
S2_UNLESS_NEU = ("    {%- unless cart == empty -%}\n"
                 "      {%- comment -%} " + MARKER2 + ": digitale Ware (Geschenkkarte) zählt nicht zur Gratis-Schwelle (gemessen 03.12.: Ware 17.90 + Karte 50 → Kasse nur «Standard 7.00»). {%- endcomment -%}\n"
                 "      {%- assign lux_dig = 0 -%}{%- for lux_di in cart.items -%}{%- unless lux_di.requires_shipping -%}{%- assign lux_dig = lux_dig | plus: lux_di.final_line_price -%}{%- endunless -%}{%- endfor -%}\n"
                 "      {%- assign lux_kein_mr = true -%}")
S2_ELSIF = "        {%- elsif lux_alle_chlager -%}\n          <span>🚚 <strong>Gratis-Versand in der Schweiz</strong> · Ware ab Schweizer Lager</span>\n"
S2_MISCH = ("        {%- elsif lux_dig > 0 -%}\n"
            "          {%- assign lux_dtot = cart.total_price | minus: lux_dig -%}\n"
            f"          {{%- if lux_dtot >= {_TARIF} -%}}\n"
            "            <span>🚚 <strong>Gratisversand inklusive</strong> · Geschenkkarte nicht eingerechnet</span>\n"
            "          {%- else -%}\n"
            f"            <span>🚚 Versand in der Schweiz CHF 7 · noch <strong>{{{{ {_TARIF} | minus: lux_dtot | money }}}}</strong> Ware bis zum Gratisversand ({_TEXT}, Geschenkkarten zählen nicht mit)</span>\n"
            "          {%- endif -%}\n")

# Stufen: je Datei eine Liste von (alt, neu) — «neu» enthält immer «alt»; die Stufe gilt als eingebaut, wenn ihr Marker im Text steht
STUFEN = {
    S_DATEI: [("LX-DIGITAL-0312", [(S_ANKER, S_NEU)]),
              (MARKER2, [(S2_UNLESS, S2_UNLESS_NEU), (S2_ELSIF, S2_MISCH + S2_ELSIF)])],
    B_DATEI: [("LX-DIGITAL-0312", [(B_ANKER, B_NEU)]),
              (MARKER2, [(B2_ERSTE, B2_DIG + B2_ERSTE), (B2_ZWEITE, B2_MISCH + B2_ZWEITE)])],
}
PLAN = [  # Schreibreihenfolge: erst der Hinweis (Liquid, serverseitig), dann der Balken (JS)
    {"name": S_DATEI, "sich": S_SICH},
    {"name": B_DATEI, "sich": B_SICH},
]


def patchen(inhalt, name):
    """Alle Stufen der Datei der Reihe nach einbauen (Marker da → Einfügungen prüfen, sonst Anker prüfen und ersetzen). ValueError = fail-closed."""
    gemeldet = []
    for marker, paare in STUFEN[name]:
        if marker in inhalt:
            for alt, neu in paare:      # eine spätere Stufe darf Zeilen dazwischen setzen — darum jede Zeile einzeln, nicht den zusammenhängenden Block
                fehlt = [z for z in neu.split("\n") if z.strip() and z not in inhalt]
                if fehlt:
                    raise ValueError(f"{marker} vorhanden, aber Zeile(n) der Einfügung fehlen (von Hand geändert?): {fehlt[0][:70]!r}")
            continue
        for alt, neu in paare:
            if inhalt.count(alt) != 1:
                raise ValueError(f"{marker}: Anker steht {inhalt.count(alt)}× (erwartet 1): {alt[:60]!r}")
        for alt, neu in paare:
            inhalt = inhalt.replace(alt, neu, 1)
        gemeldet.append(marker + " eingefügt")
    return inhalt, "; ".join(gemeldet)


def entpatchen(inhalt, name):
    gemeldet = []
    for marker, paare in reversed(STUFEN[name]):
        if marker not in inhalt:
            continue
        for alt, neu in reversed(paare):
            if inhalt.count(neu) != 1:
                raise ValueError(f"Rückbau {marker}: Einfügung steht {inhalt.count(neu)}× (von Hand geändert?)")
            inhalt = inhalt.replace(neu, alt, 1)
        gemeldet.append(marker + " entfernt")
    return inhalt, "; ".join(gemeldet)


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")

    def wirft(name, fn):
        n[0] += 1
        try:
            fn()
            f.append(f"{name}: kein Fehler (ValueError erwartet)")
        except ValueError:
            pass
    import warenkorb_einig as we
    import warenkorb_gratisversand as wg
    # 1) Übereinstimmung mit den kanonischen Quellen (die Wächter vergleichen Live gegen sie)
    for name, quelle in ((B_DATEI, we.JS_NEU), (S_DATEI, wg.BLOCK)):
        gleich(f"{name}: kanonische Quelle trägt beide Stufen", (MARKER in quelle, MARKER2 in quelle), (True, True))
        roh, m = entpatchen(quelle, name)
        gleich(f"{name}: Quelle ohne Einfügungen hat keinen Marker", (MARKER in roh, MARKER2 in roh), (False, False))
        gleich(f"{name}: Rundlauf (ohne Einfügungen → wieder eingebaut = Quelle)", patchen(roh, name)[0] == quelle, True)
    # 2) Mechanik an synthetischen Dateien mit den echten Ankern
    for name, alts in ((B_DATEI, [a for _, ps in STUFEN[B_DATEI] for a, _ in ps][:1] + [B2_ZWEITE]),
                       (S_DATEI, [S_ANKER, S2_UNLESS])):
        pass
    doc_b = "vorher\n" + B_ANKER + "nachher\n"
    doc_s = "vorher\n" + S2_UNLESS + "\nmitte\n" + S_ANKER + "nachher\n"
    for name, doc in ((B_DATEI, doc_b), (S_DATEI, doc_s)):
        p1, m1 = patchen(doc, name)
        gleich(f"{name}: Einbau meldet beide Stufen", m1.count("eingefügt"), 2)
        gleich(f"{name}: zweiter Lauf unverändert", patchen(p1, name), (p1, ""))
        gleich(f"{name}: Rückweg = Ausgang (Byte für Byte)", entpatchen(p1, name)[0] == doc, True)
        gleich(f"{name}: Rückweg zweimal: nichts zu tun", entpatchen(entpatchen(p1, name)[0], name), (doc, ""))
        wirft(f"{name}: Anker fehlt", lambda: patchen("nichts\n", name))
        wirft(f"{name}: Einfügung von Hand geändert", lambda: entpatchen(p1.replace("Digitale Zustellung", "Zustellung"), name))
    # Stufe 1 live, Stufe 2 fehlt (der echte Zwischenstand von heute): Einbau ergänzt nur Stufe 2
    doc_b1 = doc_b.replace(B_ANKER, B_NEU)
    p2, m2 = patchen(doc_b1, B_DATEI)
    gleich("Balken: nur Stufe 2 wird ergänzt, wenn Stufe 1 schon live ist", (m2, MARKER2 in p2), (MARKER2 + " eingefügt", True))
    # 3) Inhalte
    gleich("Balken: digitaler Zweig nur bei requires_shipping===false, Mischzweig nur bei dig>0", ("cart.requires_shipping===false" in B_NEU, "else if(dig>0)" in B2_MISCH), (True, True))
    gleich("Balken: bestehende Zweige bleiben (else if(chl)", "else if(chl)" in B2_ZWEITE, True)
    gleich("Hinweis: Mischzweig rechnet mit Ware ohne Karte und sagt es", ("lux_dtot" in S2_MISCH, "Geschenkkarten zählen nicht mit" in S2_MISCH), (True, True))
    gleich("Hinweis: Tags ausgeglichen (Stufe 1+2)", (S_NEU + S2_UNLESS_NEU + S2_MISCH).count("{%") == (S_NEU + S2_UNLESS_NEU + S2_MISCH).count("%}"), True)
    gleich("Hinweis: if/endif im Mischzweig ausgeglichen", S2_MISCH.count("{%- if ") + S2_MISCH.count("{%- elsif ") * 0 == S2_MISCH.count("{%- endif"), True)
    gleich("kein ß in neuen Texten", any("ß" in x for x in (B_NEU, B2_MISCH, S_NEU, S2_MISCH)), False)
    gleich("Schwelle und Text aus EINER Quelle (warenkorb_einig)", (str(_TARIF) in B2_MISCH and _TEXT in B2_MISCH, str(_TARIF) in S2_MISCH and _TEXT in S2_MISCH), (True, True))
    # 4) Rechenregel (Referenz der Quelle) gegen die gemessenen Kassenfälle
    gleich("Kanarien digital aus der Quelle", we.kanarien(still=True), True)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def _gql():
    from kaufwille_zeile import gql
    return gql


def lesen(th, name):
    nd = _gql()('query($i:ID!,$n:[String!]!){theme(id:$i){files(filenames:$n){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "n": [name]})["theme"]["files"]["nodes"]
    if not nd:
        raise SystemExit(f"{name}: live nicht lesbar")
    return nd[0]["body"]["content"], nd[0]["checksumMd5"]


def schreiben(th, name, inhalt):
    r = _gql()("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "files": [{"filename": name, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {name}: {r['userErrors']}")


def zeile():
    from main_theme import gid
    th = gid()
    stand = {}
    for p in PLAN:
        c = lesen(th, p["name"])[0]
        stand[p["name"].split("/")[-1]] = ("Stufe 1+2" if (MARKER in c and MARKER2 in c) else "Stufe 1" if MARKER in c else None)
    teil = " · ".join(f"{k} {v or 'nicht live'}" for k, v in stand.items())
    return f"DIGITAL-KORB: {teil}" + (" ⚠️ nur halb eingebaut" if len(set(stand.values())) > 1 else "")


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--pruefen" in argv:
        try:
            print(zeile())
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"DIGITAL-KORB: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    from main_theme import gid
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    th = gid(frisch=True)
    arbeit = []
    for p in PLAN:
        raw, md5_0 = lesen(th, p["name"])
        try:
            neu, meld = (entpatchen if zur else patchen)(raw, p["name"])
        except ValueError as e:
            print(f"ABBRUCH (fail-closed) in {p['name']}: {e}")
            return 3
        print(f"{p['name']}: md5 {md5_0} · {meld or 'nichts zu tun'} ({len(raw)} → {len(neu)} Zeichen)")
        if meld:
            arbeit.append((p, raw, md5_0, neu))
    if not arbeit:
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    if not zur:
        for p, raw, md5_0, neu in arbeit:
            if not os.path.exists(p["sich"]):
                open(p["sich"], "w", encoding="utf-8").write(raw)
                print("Sicherung:", os.path.relpath(p["sich"], REPO))
    for p, raw, md5_0, neu in (arbeit if not zur else list(reversed(arbeit))):
        _, md5_1 = lesen(th, p["name"])
        if md5_1 != md5_0:
            print(f"ABBRUCH: {p['name']} hat sich geändert ({md5_0} → {md5_1}) — erneut starten")
            return 4
        schreiben(th, p["name"], neu)
        ok = False
        for _ in range(8):
            time.sleep(2.5)
            raw3, md5_3 = lesen(th, p["name"])
            ok = raw3 == neu
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{p['name']} md5 {md5_0} → {md5_3}")
        if not ok:
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
