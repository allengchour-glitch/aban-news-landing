#!/usr/bin/env python3
"""Startseitenzeile «Silvester» ins LIVE-Theme (16.12.2026, Betreiber «weiter verbessern bis jemand einkauft»). Abgeleitet von dropship/streetwear-0412/theme.py.

Die Startseite (sections/luxe-edit-home.liquid) kennt Bereichs-Reihen: lx_edit_groups = «Schlüssel|Sammlung|Pool-Endung». Eine Zeile bekommt vier Karten aus
startseite-pool-<Endung> (Fenster 12, alle vier Stunden ein anderes), Überschrift/Einleitung aus luxe_home.extra.<Schlüssel>_{eyebrow,heading,intro}.
Hier: Schlüssel silvester, Sammlung silvester-neujahr (37 Artikel Lager Schweiz), Pool startseite-pool-silvester, Platz 2 (nach Weihnachten).

  python3 dropship/silvester-1612/theme.py              Trockenlauf: Anker prüfen, JSON prüfen, Unterschiede zeigen (Vorgabe)
  LIVE=1 python3 dropship/silvester-1612/theme.py       Sicherung nach theme_backup/*.vor-silvester-1612, Schreiben, Rücklesen
  ZURUECK=1 LIVE=1 python3 …                             spielt die Sicherung zurück — nur, wenn die Live-Datei noch GENAU unserer Fassung entspricht (sonst Abbruch)
"""
import json, os, re, sys, time, hashlib, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
SHOP = os.environ.get("SHOPIFY_SHOP", "au3j0y-hq.myshopify.com")
TOKEN = (os.environ.get("SHOPIFY_ADMIN_TOKEN") or open("/tmp/cj_shop_token.txt").read()).strip()
LIVE, ZURUECK = os.environ.get("LIVE") == "1", os.environ.get("ZURUECK") == "1"
THEME = "gid://shopify/OnlineStoreTheme/214565814663"
MARKE = "vor-silvester-1612"
TEXTE = {
    "locales/de.json": ("31. Dezember", "Silvester-Party", "Glitzer-Jacken, Partybrillen, Ballons und Deko – aus dem Lager in der Schweiz, in 2–3 Werktagen bei dir."),
    "locales/fr.json": ("31 décembre", "Fête du Nouvel An", "Vestes pailletées, lunettes de fête, ballons et déco – expédiés depuis notre entrepôt en Suisse, chez vous en 2–3 jours ouvrables."),
    "locales/en.default.json": ("31 December", "New Year's Eve party", "Sequin jackets, party glasses, balloons and decorations – shipped from our Swiss warehouse in 2–3 working days."),
}
LIQUID = "sections/luxe-edit-home.liquid"
SNIPPET = "snippets/lx-rot-ok.liquid"
# Karte gültig? Die Sperrliste der Startseite enthält «rueckhol» (Massenrückholung 07.09., nicht einzeln geprüft). Wer einzeln gesichtet wurde, trägt «start-geprueft»
# und wird nur von DIESER Sperre befreit — jede andere Sperre (adult, compliance, google-policy-flag, …) gilt weiter.
ALT_SPERRE = "  {%- for s in stops -%}{%- if tagtext contains s -%}{%- assign ok = false -%}{%- endif -%}{%- endfor -%}"
NEU_SPERRE = "  {%- for s in stops -%}{%- if tagtext contains s -%}{%- if s == 'rueckhol' and tagtext contains 'start-geprueft' -%}{%- else -%}{%- assign ok = false -%}{%- endif -%}{%- endif -%}{%- endfor -%}"
ALT_GRUPPE = "christmas|weihnachten-2026|weihnachten,tech|"
NEU_GRUPPE = "christmas|weihnachten-2026|weihnachten,silvester|silvester-neujahr|silvester,tech|"


def gql(q, v=None, tries=8):
    for i in range(tries):
        r = urllib.request.Request(f"https://{SHOP}/admin/api/2025-10/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                   headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOKEN})
        d = json.load(urllib.request.urlopen(r, timeout=90))
        if any((e.get("extensions") or {}).get("code") == "THROTTLED" for e in d.get("errors", [])):
            time.sleep(3 * (i + 1)); continue
        return d
    return d


def hole(fn):
    d = gql('query($t:ID!,$f:String!){ theme(id:$t){ role files(first:1, filenames:[$f]){ nodes{ body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }', {"t": THEME, "f": fn})
    t = d["data"]["theme"]
    if t["role"] != "MAIN": sys.exit(f"ABBRUCH: Theme {THEME} ist nicht mehr das veröffentlichte (Rolle {t['role']})")
    return t["files"]["nodes"][0]["body"]["content"]


def sha(s): return hashlib.sha256(s.encode()).hexdigest()[:16]


def aendern(fn, alt):
    if fn == SNIPPET:
        if alt.count(ALT_SPERRE) != 1: sys.exit(f"ABBRUCH: Sperr-Zeile in {SNIPPET} kommt {alt.count(ALT_SPERRE)}× vor (erwartet 1)")
        if "start-geprueft" in alt: sys.exit("ABBRUCH: Ausnahme steht schon im Snippet")
        return alt.replace(ALT_SPERRE, NEU_SPERRE)
    if fn == LIQUID:
        if alt.count(ALT_GRUPPE) != 1: sys.exit(f"ABBRUCH: Anker für lx_edit_groups kommt {alt.count(ALT_GRUPPE)}× vor (erwartet 1)")
        if "silvester|silvester-neujahr" in alt: sys.exit("ABBRUCH: Zeile steht schon im Theme")
        return alt.replace(ALT_GRUPPE, NEU_GRUPPE)
    ey, he, ei = TEXTE[fn]
    if '"silvester_heading"' in alt: sys.exit(f"ABBRUCH: {fn} trägt die Schlüssel schon")
    m = list(re.finditer(r'^([ \t]*)"mens_eyebrow"\s*:', alt, re.M))
    if len(m) != 1: sys.exit(f"ABBRUCH: {fn}: «mens_eyebrow» {len(m)}× (erwartet 1)")
    ein = m[0].group(1)
    block = "".join(f'{ein}{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},\n' for k, v in (("silvester_eyebrow", ey), ("silvester_heading", he), ("silvester_intro", ei)))
    neu = alt[:m[0].start()] + block + alt[m[0].start():]
    def als_json(t):  # Theme-Sprachdateien beginnen mit einem /* … */-Kommentarblock
        return json.loads(re.sub(r'^\s*/\*.*?\*/', '', t, count=1, flags=re.S))
    als_json(alt)  # die Vorlage selbst muss lesbar sein, sonst sagt der Fehler unten nichts
    j = als_json(neu)  # gültiges JSON?
    assert j["luxe_home"]["extra"]["silvester_heading"] == he, "Schlüssel liegt nicht unter luxe_home.extra"
    return neu


def schreiben(fn, inhalt):
    d = gql('mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){ themeFilesUpsert(themeId:$t, files:$f){ upsertedThemeFiles{ filename } userErrors{ field message } } }',
            {"t": THEME, "f": [{"filename": fn, "body": {"type": "TEXT", "value": inhalt}}]})
    r = d["data"]["themeFilesUpsert"]
    if r["userErrors"]: sys.exit(f"ABBRUCH beim Schreiben von {fn}: {r['userErrors']}")
    return r["upsertedThemeFiles"]


def main():
    dateien = [LIQUID] + list(TEXTE)
    alt = {fn: hole(fn) for fn in dateien}
    neu = {fn: aendern(fn, alt[fn]) for fn in dateien} if not ZURUECK else {}
    if not ZURUECK:
        for fn in dateien:
            print(f"{fn}: {len(alt[fn])} → {len(neu[fn])} Zeichen (+{len(neu[fn]) - len(alt[fn])})")
        print("Zeile:", NEU_GRUPPE.split(',')[1], "| Texte:", {k: v[1] for k, v in TEXTE.items()})
    if not LIVE:
        print("Trockenlauf — nichts geschrieben."); return
    sdir = os.path.join(REPO, "theme_backup")
    os.makedirs(sdir, exist_ok=True)
    if ZURUECK:
        stand = json.load(open(os.path.join(HIER, "stand.json")))
        for fn in dateien:
            jetzt = hole(fn)
            if sha(jetzt) != stand[fn]["neu"]: sys.exit(f"ABBRUCH: {fn} hat sich seit unserer Änderung verändert (Prüfsumme) — nicht überschrieben")
        for fn in dateien:
            orig = open(os.path.join(sdir, fn.replace("/", "__") + "." + MARKE), encoding="utf-8").read()
            schreiben(fn, orig); print("zurückgespielt:", fn)
        return
    stand = {}
    for fn in dateien:
        open(os.path.join(sdir, fn.replace("/", "__") + "." + MARKE), "w", encoding="utf-8").write(alt[fn])
        stand[fn] = {"alt": sha(alt[fn]), "neu": sha(neu[fn])}
    json.dump(stand, open(os.path.join(HIER, "stand.json"), "w"), indent=1)
    print("Sicherung nach theme_backup/ geschrieben:", [fn.replace('/', '__') + '.' + MARKE for fn in dateien])
    for fn in dateien:
        print("geschrieben:", fn, schreiben(fn, neu[fn]))
    time.sleep(3)
    for fn in dateien:
        ok = hole(fn) == neu[fn]
        print("Rücklesen", fn, "gleich" if ok else "ABWEICHUNG")
        if not ok: sys.exit(2)


if __name__ == "__main__":
    main()
