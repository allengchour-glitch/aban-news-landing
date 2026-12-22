#!/usr/bin/env python3
"""keramik_stein_wache.py — Keramik-Ware darf im Faktenblock nicht «Material: Stein» heissen (22.12.2026, dropship/keramik-stein-2212).

CJ führt Keramik, Porzellan und Steingut unter «Stone»; 102 aktive Produkte zeigten darum «Stein». Regel (stein_ist_keramik):
«Keramik» nur, wenn der CJ-Name (englisch) ODER der Titel Keramik sagt UND keiner echten Stein nennt; reine Optik zählt nicht als Stein.
Die Übersetzer nutzen dieselbe Regel: cj_specs.mjs steinIstKeramik (JS-Zwilling, Gleichlauf im Selbsttest), produkttext_duenn.py (importiert von hier).

  python3 automation/keramik_stein_wache.py --wache       liest nur (Bulk-Export ≤ 6 h), Exit 0 ok · 1 Befunde · 3 unklar
  python3 automation/keramik_stein_wache.py --selbsttest  Kanarien + Gegenproben + Gleichlauf JS (kein Netz)
  python3 automation/keramik_stein_wache.py --mutation    jede Bedingung einzeln ausgebaut → der Selbsttest muss rot werden
"""
import html, json, os, re, subprocess, sys, tempfile, time

HIER = os.path.dirname(os.path.abspath(__file__))
CJ_SPECS = os.environ.get("KS_CJ_SPECS") or os.path.join(HIER, "cj_specs.mjs")
CACHE = "/tmp/keramik_stein.jsonl"

KERAMIK_NAME = re.compile(r"\b(?:ceramics?|porcelain|stoneware|bone china|pottery)\b", re.I)
KERAMIK_TITEL = re.compile(r"keramik|keramisch|porzellan|steingut|steinzeug|bone china", re.I)
NUR_OPTIK = re.compile(r"\b(?:marbled?|stone|granite)[ -]?(?:pattern|texture|grain|look|style|effect)\b|(?:marmor|stein|granit)-?(?:optik|look|muster|design|struktur)", re.I)
ECHTER_STEIN = re.compile(r"\b(?:stones?|gemstones?|marble|granite|slate|agate|jade|onyx|terrazzo|cement|concrete|soapstone|limestone|sandstone|lava|rose quartz)\b|(?<!liechten)stein(?!gut|zeug|grau)|marmor|granit(?!grau)|achat|schiefer|zement|beton|rosenquarz", re.I)


def stein_ist_keramik(name_en, titel):
    n, t = str(name_en or ""), str(titel or "")
    if not KERAMIK_NAME.search(n) and not KERAMIK_TITEL.search(t):
        return False
    return not ECHTER_STEIN.search(NUR_OPTIK.sub(" ", f"{n} | {t}"))


MATERIAL_WERT = re.compile(r"\bmaterial(?: type)?\s*[:：]\s*([^\n]{2,60})", re.I)
WERT_TON = re.compile(r"^(?:purple (?:sand|clay)|yixing|zisha|clay\b)", re.I)
WERT_KERAMIK = re.compile(r"^(?:(?:high|low|temperature|quality|strengthened|reinforced|white|fine|glazed)[ -]){0,4}(?:ceramics?|porcelain|stoneware|bone china|pottery)\b", re.I)


def stein_ersatz(name_en, titel, beschreibung=""):
    """Was statt CJs «Stone» in die Zeile gehört: Keramik, Ton oder None (= Stein bleibt). CJs eigene Angabe «Material: Ceramic» im Text zählt."""
    if stein_ist_keramik(name_en, titel):
        return "Keramik"
    x = re.sub(r"&nbsp;", " ", re.sub(r"<[^>]+>", "\n", str(beschreibung or "")), flags=re.I)
    x = re.sub(r"([:：])\s+", r"\1 ", re.sub(r"[ \t\u00a0]+", " ", x))
    m = MATERIAL_WERT.search(x)
    w = re.split(r" [A-Z][A-Za-z ]*[:：]", m.group(1))[0].strip() if m else ""
    if not w or ECHTER_STEIN.search(NUR_OPTIK.sub(" ", w)):
        return None
    return "Ton" if WERT_TON.search(w) else "Keramik" if WERT_KERAMIK.search(w) else None


BLOCK_RE = re.compile(r"<h4>\s*Produktdetails\s*</h4>\s*<ul>(.*?)</ul>", re.S)
TEXT_BELEG = re.compile(r"\b(?:aus|material:)\s+(?:[\w-]+\s+){0,2}(?:keramik|\w*porzellan|steingut|steinzeug|ceramic|ton|[\w-]+[-\u2011]ton|purpursand|lila sand)\b|keramikmaterial|purpursand|yixing|zisha|\btont[oö]pf|tonblumentopf", re.I)


def text_beleg(titel, h):
    """Der eigene Text (ohne Faktenblock) sagt Keramik/Ton und nennt nirgends echten Stein."""
    t = NUR_OPTIK.sub(" ", f"{titel or ''} | " + html.unescape(re.sub(r"<[^>]+>", " ", BLOCK_RE.sub(" ", h or ""))))
    return bool(TEXT_BELEG.search(t)) and not ECHTER_STEIN.search(t)


def material_zeile(h):
    """Werte der Material-Zeilen, NUR aus dem Faktenblock «Produktdetails» oder einer Detail-Tabelle (<th>Material</th>)."""
    tab = re.search(r"<th[^>]*>\s*Material\s*</th>\s*<td[^>]*>(.*?)</td>", h or "", re.S)
    if tab:
        return html.unescape(re.sub(r"<[^>]+>", " ", tab.group(1))).strip()
    m = BLOCK_RE.search(h or "")
    if not m:
        return ""
    w = re.findall(r"<li>\s*<(?:strong|b)>\s*[A-Za-zäöü]*[Mm]aterial\s*:\s*</(?:strong|b)>(.*?)</li>", m.group(1), re.S)
    return " / ".join(html.unescape(re.sub(r"<[^>]+>", " ", x)).strip() for x in w)


def befund(titel, h):
    return bool(re.search(r"\bStein\b", material_zeile(h))) and (stein_ist_keramik("", titel) or text_beleg(titel, h))


# (CJ-Name, Titel, soll Keramik)
KANARIEN = [
    ("Ceramic Coffee Mug", "Tasse mit Henkel", True),                     # nur der CJ-Name
    ("Coffee Mug", "Keramiktasse mit Henkel", True),                      # nur der Titel
    ("Bone Porcelain Plate", "Teller", True), ("Stoneware Mug", "Becher", True), ("", "Keramische Vase", True),
    ("", "Kaffeetasse aus Steinzeug", True), ("", "Steingut-Kaffeetasse", True), ("", "Keramikbecher in Steingrau", True),
    ("Marble Pattern Ceramic Mug", "Keramiktasse in Marmoroptik", True),  # Optik ist kein Stein
    ("Creative Ceramic Cup", "Keramiktasse", True),
    ("Coffee Mug", "Tasse mit Henkel", False),                            # kein Keramik-Wort
    ("Ceramic Vase With Marble Base", "Vase", False),                     # echter Stein im CJ-Namen
    ("Ceramic Vase", "Keramikvase mit Marmorsockel", False),              # echter Stein im Titel
    ("Ceramic Stone Bracelet", "Keramik-Armband", False), ("", "Keramik-Armband mit Natursteinen", False),
    ("Natural Stone Tray", "Tablett", False), ("Granite Mortar", "Mörser", False),
]
BLOCK = "<div class=\"ls-produktdetails\">\n<h4>Produktdetails</h4>\n<ul>\n<li>\n<strong>%s:</strong> %s</li>\n</ul>\n</div>"
# (CJ-Name, Titel, CJ-Beschreibung, soll)
ERSATZ = [("Coffee Cup", "Tasse", "<p>Product information:<br/>Material:&nbsp;Ceramic<br/>Style: Retro</p>", "Keramik"),
          ("Wireless Charger", "Tassenwärmer", "Production material: High temperature strengthened porcelain Input: 12V", "Keramik"),
          ("Purple Sand Flowerpot", "Blumentopf", "<p>Material: purple sand</p><p>Style: Classical</p>", "Ton"),
          ("Vase", "Vase", "Material: Yixing clay Weight: 3 kg", "Ton"), ("Stone Tray", "Tablett", "<b>Material:</b> Stone<br>Style: Nordic ceramic", None),
          ("Tray", "Tablett", "<b>Material:</b> Ceramic + marble base", None), ("Bowl", "Schale", "Material: Ceramic Color: marble white", "Keramik"),
          ("Bracelet", "Armband", "Style: ceramic look", None), ("Doll", "Figur", "Material: polymer clay", None),
          ("Set", "Set", "Material: aluminum, ceramic coating", None), ("Cup", "Tasse", "", None)]
KT = "<p>Der Napf besteht aus Keramik.</p>"
SEITEN = [("Napf", "<p>Versand in die Schweiz und nach Liechtenstein.</p>" + KT + BLOCK % ("Material", "Stein"), True), ("Katzennapf", KT + BLOCK % ("Material", "Stein"), True), ("Topf", "<p>Handgefertigt aus Yixing-Ton.</p>" + BLOCK % ("Material", "Stein"), True),
          ("Napf", "<p>Keramik mit Sockel aus Marmor, aus Keramik.</p>" + BLOCK % ("Material", "Stein"), False),
          ("Uhr", "<p>Im Karton aus Beton-Optik.</p>" + BLOCK % ("Material", "Stein"), False),
          ("Keramikuhr", "<table><tr><th>Material</th>\n<td>Metall, Stein</td></tr></table>", True),
          ("Keramiktasse", BLOCK % ("Material", "Stein"), True), ("Keramik-Napf", BLOCK % ("Material", "Holz, Stein"), True),
          ("Keramikuhr", BLOCK % ("Armbandmaterial", "Stein"), True),
          ("Keramiktasse", BLOCK % ("Material", "Keramik"), False), ("Becher aus Steinzeug", BLOCK % ("Material", "Steinzeug"), False),
          ("Keramiktasse", "<ul><li><strong>Material:</strong> Stein</li></ul>", False), ("Keramiktasse", BLOCK % ("Stil", "Stein"), False),
          ("Marmor-Napf mit Keramikschale", BLOCK % ("Material", "Stein"), False), ("Tablett", BLOCK % ("Material", "Stein"), False)]


def js_urteile():
    code = ("const m=await import(process.argv[1]);const F=JSON.parse(process.argv[2]);"
            "console.log(JSON.stringify(F.map(([n,t,b])=>b!=null?m.steinErsatz(n,t,b):[m.steinIstKeramik(n,t),"
            "(m.specZeilen({productNameEn:n,materialNameEn:['Stone']},t).find(r=>r[0]==='Material')||[])[1]||null])))")
    r = subprocess.run(["/opt/node22/bin/node", "--input-type=module", "-e", code, "file://" + os.path.abspath(CJ_SPECS),
                        json.dumps([[n, t] for n, t, _ in KANARIEN] + [[n, t, b] for n, t, b, _ in ERSATZ])], capture_output=True, text=True, timeout=60)
    return json.loads(r.stdout) if r.returncode == 0 else None


def selbsttest():
    f = []
    for n, t, soll in KANARIEN:
        if stein_ist_keramik(n, t) != soll:
            f.append(f"py {n!r}/{t!r} soll {soll}")
    for t, h, soll in SEITEN:
        if befund(t, h) != soll:
            f.append(f"befund {t!r} {h[-60:]!r} soll {soll}")
    for n, t, b, soll in ERSATZ:
        if stein_ersatz(n, t, b) != soll:
            f.append(f"py-Ersatz {b[:40]!r} soll {soll}")
    js = js_urteile()
    if js is None:
        f.append("JS nicht ausführbar")
    else:
        for (n, t, soll), (u, zeile) in zip(KANARIEN, js):
            if u != soll:
                f.append(f"js {n!r}/{t!r} soll {soll}")
            # die Zeile selbst: nie «Keramik» ohne Beleg; mit Beleg nie «Stein»
            elif (soll and zeile == "Stein") or (not soll and zeile == "Keramik"):
                f.append(f"js-Zeile {n!r}/{t!r}: {zeile}")
        for (n, t, b, soll), u in zip(ERSATZ, js[len(KANARIEN):]):
            if u != soll:
                f.append(f"js-Ersatz {b[:40]!r} soll {soll}, ist {u}")
        if js[0][1] != "Keramik" or js[10][1] != "Stein":
            f.append(f"js-Zeile Grundfälle: {js[0][1]} / {js[10][1]}")
    n = len(KANARIEN) * 2 + len(SEITEN) + len(ERSATZ) * 2
    print(f"SELBSTTEST {'OK' if not f else 'FEHLER'} ({n} Fälle)" + ("" if not f else ": " + "; ".join(f[:6])))
    return not f


MUT_PY = [
    ("CJ-Name zählt nicht", "if not KERAMIK_NAME.search(n) and", "if"),
    ("Titel zählt nicht", "and not KERAMIK_TITEL.search(t):", ":"),
    ("Keramik-Beleg unnötig", "        return False\n    return not", "        pass\n    return not"),
    ("echter Stein egal", "return not ECHTER_STEIN.search(NUR_OPTIK.sub(\" \", f\"{n} | {t}\"))", "return True"),
    ("Stein nur im Titel geprüft", "f\"{n} | {t}\"))", "t))"),
    ("Stein nur im Namen geprüft", "f\"{n} | {t}\"))", "n))"),
    ("Optik zählt als Stein", "NUR_OPTIK.sub(\" \", f\"{n} | {t}\")", "f\"{n} | {t}\""),
    ("Steingrau/Steinzeug = Stein", "(?<!liechten)stein(?!gut|zeug|grau)|marmor|granit(?!grau)|achat|schiefer|zement|beton|rosenquarz\", re.I)\n\n\ndef", "stein|marmor|granit|achat|schiefer|zement|beton|rosenquarz\", re.I)\n\n\ndef"),
    ("auch ausserhalb des Faktenblocks", "re.compile(r\"<h4>\\s*Produktdetails\\s*</h4>\\s*<ul>(.*?)</ul>\"", "re.compile(r\"(.*)\""),
    ("jede Zeile gilt", "[A-Za-zäöü]*[Mm]aterial\\s*:", "[A-Za-zäöü]*\\s*:"),
    ("Steinzeug als Stein-Wert", "r\"\\bStein\\b\", material_zeile(h)", "r\"Stein\", material_zeile(h)"),
    ("befund ohne Keramik-Regel", "and (stein_ist_keramik(\"\", titel) or text_beleg(titel, h))", ""),
    ("Text-Beleg fehlt", " or text_beleg(titel, h)", ""),
    ("Text-Beleg trotz echtem Stein", "bool(TEXT_BELEG.search(t)) and not ECHTER_STEIN.search(t)", "bool(TEXT_BELEG.search(t))"),
    ("Tabelle nicht gelesen", "    if tab:", "    if False:"),
    ("CJ-Wert mit echtem Stein egal", "if not w or ECHTER_STEIN.search(NUR_OPTIK.sub(\" \", w)):", "if not w:"),
    ("CJ-Wert nicht am Anfang", "r\"^(?:(?:high", "r\"(?:(?:high"),
    ("CJ-Wert Ton fehlt", "\"Ton\" if WERT_TON.search(w) else ", ""),
]
MUT_JS = [
    ("JS: Beleg unnötig", "if(!KERAMIK_NAME.test(n) && !KERAMIK_TITEL.test(t)) return false;", ""),
    ("JS: CJ-Name zählt nicht", "!KERAMIK_NAME.test(n) && !KERAMIK_TITEL.test(t)", "!KERAMIK_TITEL.test(t)"),
    ("JS: Titel zählt nicht", "!KERAMIK_NAME.test(n) && !KERAMIK_TITEL.test(t)", "!KERAMIK_NAME.test(n)"),
    ("JS: echter Stein egal", "return !ECHTER_STEIN.test(`${n} | ${t}`.replace(NUR_OPTIK,' '));", "return true;"),
    ("JS: Optik zählt als Stein", "| ${t}`.replace(NUR_OPTIK,' ')", "| ${t}`"),
    ("JS: Zeile nutzt Regel nicht", "ersatz && String(m)", "false && String(m)"),
    ("JS: stone immer Ersatz", "ersatz && String(m).toLowerCase().trim()==='stone' ? ersatz", "String(m).toLowerCase().trim()==='stone' ? 'Keramik'"),
    ("JS: Beschreibung zählt nicht", "if(!w || ECHTER_STEIN.test(w.replace(NUR_OPTIK,' '))) return null;", "return null;"),
    ("JS: Wert mit echtem Stein egal", "if(!w || ECHTER_STEIN.test(w.replace(NUR_OPTIK,' '))) return null;", "if(!w) return null;"),
]


def mutation():
    ich = open(os.path.abspath(__file__), encoding="utf-8").read()
    kopf, rest = ich.split("\n# (CJ-Name, Titel, soll Keramik)", 1)        # nur den Regelteil mutieren, nie die Liste selbst
    js = open(CJ_SPECS, encoding="utf-8").read()
    offen = []
    with tempfile.TemporaryDirectory() as d:
        for i, (name, a, b) in enumerate(MUT_PY + MUT_JS):
            ist_js = i >= len(MUT_PY)
            quelle = js if ist_js else kopf
            if quelle.count(a) != 1:
                offen.append(f"{name}: Stelle {quelle.count(a)}×"); continue
            env = dict(os.environ, KS_CJ_SPECS=os.path.abspath(CJ_SPECS))
            skript = os.path.join(d, f"w{i}.py")
            if ist_js:
                p = os.path.join(d, f"s{i}.mjs"); open(p, "w", encoding="utf-8").write(js.replace(a, b)); env["KS_CJ_SPECS"] = p
                open(skript, "w", encoding="utf-8").write(ich)
            else:
                open(skript, "w", encoding="utf-8").write(kopf.replace(a, b) + "\n# (CJ-Name, Titel, soll Keramik)" + rest)
            r = subprocess.run([sys.executable, skript, "--selbsttest"], capture_output=True, text=True, env=env, timeout=90)
            if r.returncode != 1 or "SELBSTTEST FEHLER" not in r.stdout:
                offen.append(f"{name}: überlebt (Exit {r.returncode})")
    n = len(MUT_PY) + len(MUT_JS)
    print(f"MUTATIONSPROBE: {n - len(offen)} von {n} erkannt" + ("" if not offen else " · " + "; ".join(offen)))
    return not offen


def export():
    if os.path.exists(CACHE) and time.time() - os.path.getmtime(CACHE) < 6 * 3600:
        return True
    sys.path.insert(0, HIER)
    os.environ.setdefault("BULK_MIN_FREI", str(600 * 1024 * 1024))   # Export ≈ 120 MB; 1,5 GiB Standard wäre auf der engen Platte fast immer «unklar»
    from seo_autopilot import gql
    from bulk_laden import bulk_laden
    r = gql('mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}',
            {"q": '{products(query:"status:active"){edges{node{id handle title descriptionHtml}}}}'})["bulkOperationRunQuery"]
    if not r["bulkOperation"]:
        return False
    for _ in range(100):
        time.sleep(5)
        b = gql("query($i:ID!){node(id:$i){... on BulkOperation{status url}}}", {"i": r["bulkOperation"]["id"]})["node"]
        if b["status"] not in ("CREATED", "RUNNING"):
            return b["status"] == "COMPLETED" and bulk_laden(b["url"], CACHE)
    return False


def wache():
    try:
        ok = export()
    except Exception as e:
        print(f"KERAMIK-STEIN: unklar (Export: {type(e).__name__} {str(e)[:80]})"); return 3
    if not ok:
        print("KERAMIK-STEIN: unklar (Export nicht fertig)"); return 3
    n = stein = 0; treffer = []
    for z in open(CACHE, encoding="utf-8"):
        p = json.loads(z); n += 1
        h = p.get("descriptionHtml") or ""
        stein += bool(re.search(r"\bStein\b", material_zeile(h)))
        if befund(p.get("title"), h):
            treffer.append(p["handle"])
    if not os.environ.get("KS_BEHALTEN"):
        os.remove(CACHE)                                             # 116 MB nicht liegen lassen
    if n < 1000:
        print(f"KERAMIK-STEIN: unklar (nur {n} Produkte)"); return 3
    if treffer:
        print(f"⚠️ KERAMIK-STEIN: {len(treffer)} Keramik-Titel mit «Material: Stein» (z. B. {', '.join(treffer[:3])}) → dropship/keramik-stein-2212/"); return 1
    print(f"KERAMIK-STEIN: ok · {n} aktive, {stein} mit Material «Stein», keines davon Keramik"); return 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(0 if selbsttest() else 1)
    if "--mutation" in sys.argv:
        sys.exit(0 if mutation() else 1)
    if "--wache" in sys.argv:
        sys.exit(wache())
    print(__doc__)
