#!/usr/bin/env python3
"""Gegenprobe der Erotik-Tests: je Mutation eine Kopie des Baus, der Test MUSS rot werden (Exit ≠ 0).

Geprüft wird EIN Befehl — `node automation/erotik_gleichlauf_test.mjs` (= Tageslauf EROTIK-TEST: Kanarien, Gleichlauf py=js, Regel-Mutationsprobe,
Wache-Selbsttest, Verdrahtung, Importer-Verhalten mit Attrappen, Durchsetzer-Selbsttest + -Mutation, Wache-Mutation).

AUFBAU DER KOPIE (wichtig für eigene Mutanten): ein Temp-Ordner mit automation/ und data/, in dem JEDER Eintrag ein Symlink auf das Repo ist —
ausser den Dateien in DATEIEN, die echt kopiert (und mutiert) werden. Nur so laufen die drei Importer in der Kopie: sie laden rund 60 Module
und Datendateien relativ zu ihrem eigenen Ort. Eine Kopie nur der Erotik-Dateien liesse den Verhaltenstest an fehlenden Modulen scheitern —
«rot» aus dem falschen Grund. REPO=<Kopie> zeigt den Python-Teilen den Ort.

  python3 dropship/erotik-tor-2112/gegenprobe_test.py            alle (6 gleichzeitig, ~4 min)
  python3 dropship/erotik-tor-2112/gegenprobe_test.py A B C      nur Mutanten, deren Name mit diesem Kürzel beginnt
  python3 dropship/erotik-tor-2112/gegenprobe_test.py --null     Kopie OHNE Mutation muss GRÜN sein (Gegenprobe des Aufbaus)
"""
import concurrent.futures
import os
import shutil
import subprocess
import sys
import tempfile

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NODE = "/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else "node"
PY, JS, DS = "automation/erotik_regel.py", "automation/erotik_regel.mjs", "automation/erotik_durchsetzen.py"
GL, VT = "automation/erotik_gleichlauf_test.mjs", "automation/erotik_importer_verhalten_test.mjs"
SKU, FILL, TREND = "automation/cj_sku_import.mjs", "automation/cj_category_fill.mjs", "automation/cj_trending_import.mjs"
REGEL, KAN = "data/erotik_regel.json", "data/erotik_kanarien.json"
GAPS, AUTOP, PREM = "automation/cj_gaps_import.mjs", "dropship/cj_autopilot.mjs", "automation/premium_import.mjs"
KORR, URT = "dropship/erotik-tor-2112/urteil_korrekturen.json", "dropship/erotik-tor-2112/urteil_erwachsen.json"
DATEIEN = [PY, JS, DS, GL, VT, SKU, FILL, TREND, REGEL, KAN, GAPS, AUTOP, PREM, KORR, URT]
MUT = [
    # ── Prüfer R1 (die überlebenden Mutanten der ersten Fassung) ──
    ("A  Regel: Einzelurteil – IRGENDEIN Tag genügt, py+js",
     [(PY, 'if tn == e["titel_n"] and (not e["tags_any"] or (tg & e["tags_any"])):', 'if tn == e["titel_n"] and (not e["tags_any"] or tg):'),
      (JS, "(!e.tagsAny.size || [...e.tagsAny].some((t) => tg.has(t)))", "(!e.tagsAny.size || tg.size > 0)")]),
    ("B  Durchsetzer: Standard ist nicht mehr Trockenlauf",
     [(DS, '    scharf = env.get("SCHARF") == "1"\n    ohne_urteil', '    scharf = env.get("SCHARF") != "0"\n    ohne_urteil')]),
    ("C  cj_category_fill: Anlege-Tor entschärft (Bedingung nie wahr), Protokolltext bleibt",
     [(FILL, "     if(eg){ console.log('  ⛔ skip(erotik-tor) pid='+p.pid,", "     if(eg&&process.env.EROTIK_TOR==='1'){ console.log('  ⛔ skip(erotik-tor) pid='+p.pid,")]),
    ("D  Wache fail-open: Shopify-Fehler meldet «ok»",
     [(PY, '        print(f"{WARN} EROTIK: unklar — Shopify {type(e).__name__}: {e}"[:200])\n        return 3', '        print("EROTIK: ok — 0 aktiv")\n        return 0')]),
    ("E  Durchsetzer: Deckel/PROBE in lauf() umgangen", [(DS, 'jetzt = plan(teile["setzen"], heute, probe, deckel)', 'jetzt = teile["setzen"]')]),
    ("F  Regel: Einzelurteil – Titel «beginnt mit» statt «gleich», py+js",
     [(PY, 'if tn == e["titel_n"] and', 'if tn.startswith(e["titel_n"]) and'), (JS, "if (tn === e.titelN &&", "if (tn.startsWith(e.titelN) &&")]),
    ("G  Durchsetzer: Rücklesen prüft die Tags nicht mehr", [(DS, '        tags_ok = all(t in (n.get("tags") or []) for t in TAGS)\n', '        tags_ok = True\n')]),
    ("H  Durchsetzer: Rückweg läuft ohne SCHARF=1 scharf",
     [(DS, '    if env.get("SCHARF") != "1":\n        print("TROCKENLAUF des Rückwegs — nichts geändert (SCHARF=1 führt aus)")\n        return 0\n', '')]),
    ("I  cj_sku_import: Listen-Tor entschärft", [(SKU, "if (eg) { console.log(`  ⛔ erotik-tor pid=${cand.pid}", "if (eg && 0) { console.log(`  ⛔ erotik-tor pid=${cand.pid}")]),
    ("K  Wache: Live-Gegenprüfung des Status weg",
     [(PY, '                if not p or p.get("status") != "ACTIVE":\n                    continue\n', '                if not p:\n                    continue\n')]),
    ("L  PY: Text ohne Typ", [(PY, 'text = tn + " | " + yn', 'text = tn')]),
    ("M  JS-Tor: englischer Name nur ohne deutschen Titel geprüft",
     [(JS, "return (cjName || cjKategorie) ? istErotikCj(cjName, cjKategorie) : '';", "return (!titel && (cjName || cjKategorie)) ? istErotikCj(cjName, cjKategorie) : '';")]),
    ("N  Regel: englisches «condom» fällt weg", [(REGEL, '"muster": "gleitgel|gleitmittel|[kc]ondom"', '"muster": "gleitgel|gleitmittel|kondom"')]),
    ("O  Durchsetzer: OHNE_URTEIL setzt jede Klasse", [(DS, '    if ohne_urteil and g.split(":", 1)[0] in STARK:', '    if ohne_urteil:')]),
    # ── Nachbesserung Runde 1: je Behebung eine Kopie ohne sie ──
    ("P1 JS: breite CJ-Liste im Tor weg (zerlegte Wörter gehen wieder durch)",
     [(JS, "  const m = k.cj.exec(norm(name) + ' | ' + norm(kategorie));\n  return m ? 'cj_name:' + m[0] : '';", "  return '';")]),
    ("P2 JS: Spreizung weg (py bleibt)", [(JS, "teile.push('(?<![a-z0-9])' + w.split('').join('[ -]?'));", "teile.push('(?<![a-z0-9])' + w);")]),
    ("P3 PY: CJ-Liste ohne Kategorie", [(PY, 'm = k["cj"].search(k["norm"](name) + " | " + k["norm"](kategorie))', 'm = k["cj"].search(k["norm"](name))')]),
    ("P4 cj_category_fill: Listen-Tor wieder mit der engen Regel", [(FILL, "{ const eg=istErotikCj(nm,p.categoryName||''); if(eg)", "{ const eg=erotikTor({titel:nm,typ:p.categoryName||''}); if(eg)")]),
    ("P5 cj_trending_import: Anlege-Tor ohne Detail-Namen", [(TREND, "cjName:[p.productNameEn,d?.productNameEn].filter(Boolean).join(' | '),", "cjName:p.productNameEn||'',")]),
    ("P6 cj_trending_import: Listen-Tor entschärft", [(TREND, "{ const eg=istErotikCj(nm,p.categoryName||''); if(eg){", "{ const eg=istErotikCj(nm,p.categoryName||''); if(eg&&0){")]),
    ("P7 cj_sku_import: Anlege-Tor entschärft", [(SKU, "    if (eg) { console.log('  ⛔ skip(erotik-tor) pid=' + pid,", "    if (eg && 0) { console.log('  ⛔ skip(erotik-tor) pid=' + pid,")]),
    ("P8 cj_sku_import: Anlege-Tor ohne Ledger", [(SKU, "skip(erotik-tor) pid=' + pid, eg, '|', title.slice(0, 50), '|', String(d.productNameEn || '').slice(0, 50)); fs.appendFileSync(LEDGER, 'cj:' + pid + '\\n'); continue; }",
       "skip(erotik-tor) pid=' + pid, eg, '|', title.slice(0, 50), '|', String(d.productNameEn || '').slice(0, 50)); continue; }")]),
    ("P9 Regel: gid-Treffer der Einzelurteile weg, py+js",
     [(PY, '            if gz and gz == e["gid"] and "ohne_gid" not in k["opt"]:\n                return "einzel:" + e["gid"]\n', ''),
      (JS, "      if (gz && gz === e.gid) return 'einzel:' + e.gid;\n", "")]),
    ("P10 Wache: Einzelurteile nicht mehr über die gid (live)",
     [(PY, '                g = ist_erotik(p["title"], p.get("productType"), p.get("tags"), None, p["id"])\n                if g:', '                g = ist_erotik(p["title"], p.get("productType"), p.get("tags"))\n                if g:')]),
    ("P11 Durchsetzer: nur ein Tag (Rückholer kennen ihn nicht)", [(DS, "TAGS = [TAG, TAG_RUECKHOLER] ", "TAGS = [TAG] ")]),
    ("P12 Durchsetzer: alte Form productUpdate(input:)",
     [(DS, 'M_UPDATE = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{field message}}}"', 'M_UPDATE = "mutation($p:ProductInput!){productUpdate(input:$p){userErrors{message}}}"')]),
    ("P13 Durchsetzer: Standardpfad wieder im Scratchpad", [(DS, 'JSON_STD = os.path.join(ORDNER, "trockenlauf.json")', 'JSON_STD = "/tmp/claude-0/x/scratchpad/erotik-2112/trockenlauf.json"')]),
    ("P14 Wache: eine Abfrage je Kandidat statt Sammelabfrage", [(PY, "for b in range(0, len(pruef), 50):", "for b in range(0, len(pruef), 1):")]),
    ("P15 Regel: Ausnahme «rasier» weg (Intimrasierer mit Akku-Ausdauer)", [(REGEL, '"nicht": "rasier",', '')]),
    ("P16 Regel: Ausnahme «badehaube» weg", [(REGEL, '"nicht": "kostuem|partydeko|badehaube|schwimm"', '"nicht": "kostuem|partydeko|schwimm"')]),
    ("P17 Regel: cj_name ohne «cock ring»", [(REGEL, "|cock ?(?:ring|cage|sleeve)s?", "")]),
    ("P18 Kanarie umgedreht: Partygag-Puppe soll Treffer sein", [(KAN, '"t": "Aufblasbare Frauenpuppe", "typ": "Spielzeug & Spiele", "tags": [], "soll": false', '"t": "Aufblasbare Frauenpuppe", "typ": "Spielzeug & Spiele", "tags": [], "soll": true')]),
    # ── Nachbesserung Runde 2 (Prüfer R2): je Behebung eine Kopie ohne sie ──
    ("S1 Regel: Einzelurteil «Intim-Pflegeserum für Frauen» weg", [(REGEL, '{"titel": "Intim-Pflegeserum für Frauen", "tags_any": ["intimpflege"], "gid": "15448824807809"', '{"titel": "Kein Produkt dieses Namens", "tags_any": ["intimpflege"], "gid": "1"')]),
    ("S2 Urteil: Korrektur stuft das Intim-Pflegeserum wieder als GRENZFALL ein", [(KORR, '"alt": "GRENZFALL",\n   "neu": "ERWACHSENEN-WARE"', '"alt": "GRENZFALL",\n   "neu": "GRENZFALL"')]),
    ("S3 Korrektur: «Date Night Würfel Spiel» ohne Massnahme", [(KORR, '"tags_dazu": [\n     "adult-nicht-bewerben"\n    ]', '"tags_dazu": []')]),
    ("S4 Regel py+js: gespreizte Wörter ohne linke Wortgrenze («c lit or»)",
     [(PY, 'links = "" if "ohne_links_gespreizt" in opt else "(?<![a-z0-9])"', 'links = ""'), (JS, "teile.push('(?<![a-z0-9])' + w.split('').join('[ -]?'));", "teile.push(w.split('').join('[ -]?'));")]),
    ("S5 Regel: cj_name ohne «men's energy … oil» (Potenzöl hinter neutralem Namen)", [(REGEL, "|(?:men['’]?s?|male) ?(?:energy|vitality|enlarge?ment|enhance(?:ment|r)?|potency|delay|erection) ?(?:care )?(?:oil|spray|cream|gel|serum)s?", "")]),
    ("S6 Regel: cj_name ohne Fesseln (restraints)", [(REGEL, "|(?:bed|bondage|door|wrist|ankle|thigh) ?restraints?", "")]),
    ("S7 Regel: Schutz «(?<!bottle )» weg", [(REGEL, "(?<!bottle )nipple", "nipple")]),
    ("S8 Regel: Handschellen ohne Paar-/Fessel-Bedingung (Polizei-Spielzeug gestoppt)", [(REGEL, "cuffs?(?=.*(?:couples?|lovers?|restraints?|bondage))", "cuffs?")]),
    ("S9 Regel: Ausnahme «beton|concrete» weg", [(REGEL, '"nicht": "beton|concrete",', '')]),
    ("S10 Durchsetzer: Entwurf auch ohne Sperr-Tags (alte Reihenfolge)", [(DS, '        if ue or not all(t in (n.get("tags") or []) for t in TAGS):   # ohne Sperr-Tag kein Entwurf', '        if False:   # ohne Sperr-Tag kein Entwurf')]),
    ("S11 Durchsetzer: Tags werden nie nachgeholt", [(DS, '            return "tag_nachholen", ', '            return "schon_entwurf", ')]),
    ("S12 Durchsetzer: GRENZFALL-Entschärfung trifft auch Entwürfe", [(DS, '    if p.get("status") != "ACTIVE":\n        return [], []\n', '')]),
    ("S13 Durchsetzer: Entschärfen ohne Rücklesen", [(DS, '        if ue or any(t in tg for t in weg) or not all(t in tg for t in dazu) or n.get("status") != p.get("status"):', '        if ue:')]),
    ("S14 Wache: nur 12 Treffer namentlich", [(PY, "        for g, t, w in rest[:60]:", "        for g, t, w in rest[:9]:")]),
    ("S15 Wache: GRENZFÄLLE der Korrektur-Liste nicht mehr genannt", [(PY, '                elif p["id"] in betreiber:\n                    offen[p["id"]] = p.get("title") or ""', '                elif p["id"] in betreiber:\n                    pass')]),
    ("S16 cj_gaps_import: Anlege-Tor entschärft", [(GAPS, "cjName: p.nameEn }); if (eg) {", "cjName: p.nameEn }); if (eg && 0) {")]),
    ("S17 cj_gaps_import: Listen-Tor weg", [(GAPS, "        { const eg = istErotikCj(p.productNameEn || '', p.categoryName || ''); if (eg) {", "        { const eg = ''; if (eg) {")]),
    ("S18 cj_autopilot: Anlege-Tor entschärft", [(AUTOP, "cjKategorie: d.categoryName || '' }); if (eg) {", "cjKategorie: d.categoryName || '' }); if (eg && 0) {")]),
    ("S19 premium_import: Tor entschärft", [(PREM, "{ const eg = istErotik(name, 'Premium'); if (eg) {", "{ const eg = istErotik(name, 'Premium'); if (eg && 0) {")]),
    ("S20 Kanarie umgedreht: «Date Night Würfel Spiel für Paare» soll Treffer sein", [(KAN, '"t": "Date Night Würfel Spiel für Paare", "typ": "Spielzeug & Spiele", "tags": [], "soll": false', '"t": "Date Night Würfel Spiel für Paare", "typ": "Spielzeug & Spiele", "tags": [], "soll": true')]),
    ("S21 Urteil: «Intim-Pflegeserum» fehlt in der Repo-Kopie UND in den Korrekturen",
     [(URT, '"gid": "gid://shopify/Product/15448824807809"', '"gid": "gid://shopify/Product/1"'), (KORR, '"alt": "GRENZFALL",\n   "neu": "ERWACHSENEN-WARE"', '"alt": "GRENZFALL",\n   "neu": "GRENZFALL"')]),
    # ── aus der ersten Fassung (16) ──
    ("Q1 JS ohne Kleinschreibung", [(JS, ".toLowerCase()\n", "\n")]),
    ("Q2 JS ohne ä→ae", [(JS, ".replace(/ä/g, 'ae')", "")]),
    ("Q3 JS ignoriert nur_mit", [(JS, "if (c.nurMit && !c.nurMit.test(text)) continue;", "")]),
    ("Q4 JS ignoriert nicht", [(JS, "if (c.nicht && c.nicht.test(text)) continue;", "")]),
    ("Q5 JS Text ohne Typ", [(JS, "text = tn + ' | ' + yn;", "text = tn;")]),
    ("Q6 JS Einzelurteil ohne Tag-Bedingung", [(JS, "(!e.tagsAny.size || [...e.tagsAny].some((t) => tg.has(t)))", "true")]),
    ("Q7 JS liefert nur ein Wort", [(JS, "return c.name + ':' + m[0];", "return 'x';")]),
    ("Q8 PY ignoriert nicht", [(PY, '        if c["nicht"] is not None and c["nicht"].search(text):\n            continue\n', "")]),
    ("Q9 cj_category_fill: Listen-Tor weg", [(FILL, "   { const eg=istErotikCj(nm,p.categoryName||''); if(eg){console.log(`  ⛔ erotik-tor pid=${p.pid} (${eg}) übersprungen: ${nm.slice(0,60)}`);continue;} }", "")]),
    ("Q10 cj_trending_import: Ledger auch im DRY", [(TREND, "if(!DRY){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\\n'); done.add(String(p.pid)); } continue; } }\n // Technik-Plausibilitaet", "fs.appendFileSync(LEDGER,'cj:'+p.pid+'\\n'); done.add(String(p.pid)); continue; } }\n // Technik-Plausibilitaet")]),
    ("Q11 cj_sku_import: Anlege-Tor ohne CJ-Namen", [(SKU, "cjName: d.productNameEn || '', cjKategorie: d.categoryName || '' });", "cjKategorie: d.categoryName || '' });")]),
    ("Q12 cj_sku_import: Selbsttest ohne Erotik", [(SKU, "  const ero = eroKanarienFehler();", "  const ero = [];")]),
    ("Q13 cj_category_fill: Tor nach DRY", [(FILL, "   { const eg=erotikTor({titel:title,", "   if(DRY){console.log(`  [DRY] CHF0 | ${title}`);continue;}\n   { const eg=erotikTor({titel:title,")]),
    ("Q14 Kanarie umgedreht (Penispumpe soll false)", [(KAN, '"t": "Penispumpe mit Vakuumpumpe und Expander", "typ": "Sport & Outdoor", "tags": ["google-gesperrt-adult"], "soll": true', '"t": "Penispumpe mit Vakuumpumpe und Expander", "typ": "Sport & Outdoor", "tags": ["google-gesperrt-adult"], "soll": false')]),
    ("Q15 Regel: Wortgrenze fetisch weg", [(REGEL, '"bondage|bdsm|(?<![a-z0-9])fetis(?:ch|h)"', '"bondage|bdsm|fetis(?:ch|h)"')]),
    ("Q16 Regel: facom-Ausnahme weg", [(REGEL, '"nicht": "facom",', '')]),
]


def kopie():
    d = tempfile.mkdtemp(prefix="erotikgp-")
    for ordner in ("automation", "data"):
        os.makedirs(os.path.join(d, ordner))
        for e in os.scandir(os.path.join(R, ordner)):
            os.symlink(e.path, os.path.join(d, ordner, e.name))
    # Runde 2: dropship/erotik-tor-2112/ (Urteil + Korrekturen) und dropship/cj_autopilot.mjs gehören zum Bau — ohne sie überspringt der Test
    # den Datenabgleich und die Verdrahtung von cj_autopilot (sichtbar), die Mutanten S2/S3/S18/S21 blieben dann grün.
    os.makedirs(os.path.join(d, "dropship", "erotik-tor-2112"))
    for e in os.scandir(os.path.join(R, "dropship", "erotik-tor-2112")):
        if e.is_file():
            os.symlink(e.path, os.path.join(d, "dropship", "erotik-tor-2112", e.name))
    os.symlink(os.path.join(R, AUTOP), os.path.join(d, AUTOP))
    for x in DATEIEN:
        z = os.path.join(d, x)
        os.unlink(z)
        shutil.copy(os.path.join(R, x), z)
    return d


def einer(name, aend):
    d = kopie()
    try:
        for datei, alt, neu in aend:
            p = os.path.join(d, datei)
            s = open(p, encoding="utf-8").read()
            if alt not in s:
                return name, None, f"Anker fehlt in {datei}"
            open(p, "w", encoding="utf-8").write(s.replace(alt, neu, 1))
        r = subprocess.run([NODE, os.path.join(d, GL)], capture_output=True, text=True, env={**os.environ, "REPO": d}, timeout=900)
        z = [x.strip() for x in (r.stdout + r.stderr).splitlines() if "FEHLER" in x or "ABWEICHUNG" in x]
        return name, r.returncode != 0, (z[0][:150] if z else (r.stdout.strip().splitlines() or ["?"])[-1][:150])
    finally:
        shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    arg = sys.argv[1:]
    if "--null" in arg:
        n, rot, z = einer("Null (ohne Mutation)", [])
        print(f"  {'GRÜN ✓' if not rot else 'ROT ✗'}  Kopie ohne Mutation: {z}")
        sys.exit(1 if rot else 0)
    wahl = [(n, a) for n, a in MUT if not arg or n.split()[0] in arg]
    ok = fehlt = 0
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        for name, rot, z in ex.map(lambda m: einer(*m), wahl):
            if rot is None:
                fehlt += 1
                print(f"  ?? {name}: {z}", flush=True)
                continue
            ok += rot
            print(f"  {'ROT ✓' if rot else 'GRÜN ✗'}  {name}  {z}", flush=True)
    print(f"GEGENPROBE: {ok}/{len(wahl)} Mutationen vom Test erkannt" + (f", {fehlt} Anker fehlen" if fehlt else ""))
    sys.exit(0 if ok == len(wahl) else 1)
