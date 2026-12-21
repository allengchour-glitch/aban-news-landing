#!/usr/bin/env python3
"""Gegenprobe des Gleichlauf-Tests: je Mutation eine Kopie (temp), Test MUSS rot werden (Exit ≠ 0)."""
import os, shutil, subprocess, tempfile
R = "/home/user/aban-news-landing"
DATEIEN = ["automation/erotik_regel.mjs", "automation/erotik_regel.py", "automation/erotik_gleichlauf_test.mjs",
           "automation/cj_sku_import.mjs", "automation/cj_category_fill.mjs", "automation/cj_trending_import.mjs",
           "data/erotik_regel.json", "data/erotik_kanarien.json"]
MUT = [
    ("JS ohne Kleinschreibung", "automation/erotik_regel.mjs", ".toLowerCase()\n", "\n"),
    ("JS ohne ä→ae", "automation/erotik_regel.mjs", ".replace(/ä/g, 'ae')", ""),
    ("JS ignoriert nur_mit", "automation/erotik_regel.mjs", "if (c.nurMit && !c.nurMit.test(text)) continue;", ""),
    ("JS ignoriert nicht", "automation/erotik_regel.mjs", "if (c.nicht && c.nicht.test(text)) continue;", ""),
    ("JS Text ohne Typ", "automation/erotik_regel.mjs", "text = tn + ' | ' + yn;", "text = tn;"),
    ("JS Einzelurteil ohne Tag-Bedingung", "automation/erotik_regel.mjs", "(!e.tagsAny.size || [...e.tagsAny].some((t) => tg.has(t)))", "true"),
    ("JS liefert nur true/false", "automation/erotik_regel.mjs", "return c.name + ':' + m[0];", "return 'x';"),
    ("PY ignoriert nicht", "automation/erotik_regel.py", "        if c[\"nicht\"] is not None and c[\"nicht\"].search(text):\n            continue\n", ""),
    ("Importer cat: Listen-Tor weg", "automation/cj_category_fill.mjs", "   { const eg=istErotik(nm,p.categoryName||''); if(eg){console.log(`  ⛔ erotik-tor pid=${p.pid} (${eg}) übersprungen: ${nm.slice(0,60)}`);continue;} }", ""),
    ("Importer trending: Ledger auch im DRY", "automation/cj_trending_import.mjs", "if(eg){ console.log('  ⛔ skip(erotik-tor) pid='+p.pid, eg, '|', title.slice(0,50), '|', nm.slice(0,50)); if(!DRY){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\\n'); done.add(String(p.pid)); } continue; }", "if(eg){ console.log('  ⛔ skip(erotik-tor) pid='+p.pid, eg, '|', title.slice(0,50), '|', nm.slice(0,50)); fs.appendFileSync(LEDGER,'cj:'+p.pid+'\\n'); done.add(String(p.pid)); continue; }"),
    ("Importer sku: Anlege-Tor ohne CJ-Namen", "automation/cj_sku_import.mjs", "cjName: d.productNameEn || '', cjKategorie: d.categoryName || '' });", "cjKategorie: d.categoryName || '' });"),
    ("Importer sku: Selbsttest ohne Erotik", "automation/cj_sku_import.mjs", "  const ero = eroKanarienFehler();", "  const ero = [];"),
    ("Importer cat: Tor nach DRY", "automation/cj_category_fill.mjs", "   { const eg=erotikTor({titel:title,", "   if(DRY){console.log(`  [DRY]x`);}\n   { const eg=erotikTor({titel:title,"),
    ("Regel: Kanarie umgedreht (Penispumpe soll false)", "data/erotik_kanarien.json", '"t": "Penispumpe mit Vakuumpumpe und Expander", "typ": "Sport & Outdoor", "tags": ["google-gesperrt-adult"], "soll": true', '"t": "Penispumpe mit Vakuumpumpe und Expander", "typ": "Sport & Outdoor", "tags": ["google-gesperrt-adult"], "soll": false'),
    ("Regel: Wortgrenze fetisch weg", "data/erotik_regel.json", '"bondage|bdsm|(?<![a-z0-9])fetis(?:ch|h)"', '"bondage|bdsm|fetis(?:ch|h)"'),
    ("Regel: facom-Ausnahme weg", "data/erotik_regel.json", '"nicht": "facom",', ''),
]
ok = 0
for name, datei, alt, neu in MUT:
    d = tempfile.mkdtemp(prefix="erotikgp-")
    for x in DATEIEN:
        os.makedirs(os.path.join(d, os.path.dirname(x)), exist_ok=True)
        shutil.copy(os.path.join(R, x), os.path.join(d, x))
    p = os.path.join(d, datei)
    s = open(p, encoding="utf-8").read()
    if alt not in s:
        print(f"  ?? Anker fehlt: {name}")
        shutil.rmtree(d); continue
    open(p, "w", encoding="utf-8").write(s.replace(alt, neu, 1))
    r = subprocess.run(["/opt/node22/bin/node", os.path.join(d, "automation/erotik_gleichlauf_test.mjs")], capture_output=True, text=True,
                       env={**os.environ, "REPO": d}, timeout=300)
    rot = r.returncode != 0
    ok += rot
    zeile = [z for z in r.stdout.splitlines() if "FEHLER" in z or "ABWEICHUNG" in z][:1]
    print(f"  {'ROT ✓' if rot else 'GRÜN ✗'}  {name}  {zeile[0][:110] if zeile else r.stdout.strip().splitlines()[-1][:110]}")
    shutil.rmtree(d)
print(f"GEGENPROBE: {ok}/{len(MUT)} Mutationen vom Test erkannt")
