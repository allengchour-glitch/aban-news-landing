#!/usr/bin/env python3
"""neuimport_titel.py — holprige Neuimport-Titel: Wache, Bestandsberichtigung, Rückweg, Selbsttest (22.12.2026).

Regel: automation/titel_grammatik.py (Zwilling automation/lib/titel_grammatik_tor.mjs, Daten data/titel_grammatik_regel.json).
Bericht: dropship/neuimport-titel-2212/BERICHT.md. Handles, Preise, Status, Kanäle werden nie angefasst.

  python3 automation/neuimport_titel.py --wache                        # nur lesen: «NEUIMPORT-TITEL: …» (48 h)
  python3 automation/neuimport_titel.py --plan EXPORT BESUCHE          # schreibt plan.jsonl (nur lesen), Deckel 200
  [SCHARF=1] [LAUFZEIT=550] python3 automation/neuimport_titel.py --schreiben   # plan.jsonl; ohne SCHARF Trockenlauf, nochmal = weiter
  [SCHARF=1] python3 automation/neuimport_titel.py --zurueck [--nur ID,ID]
  python3 automation/neuimport_titel.py --selbsttest | --mutation      # hermetisch, ohne Netz
"""
import datetime as dt, hashlib, html, json, os, re, sys, time, types

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import titel_grammatik as tg
import einwort_titel as et

ORDNER = os.path.join(REPO, "dropship", "neuimport-titel-2212")
PLAN = os.path.join(ORDNER, "plan.jsonl")
HAND = os.path.join(ORDNER, "hand.tsv")          # id<TAB>neuer Titel («-» = nicht ändern)<TAB>Grund
AUSSCHLUSS = os.path.join(REPO, "dropship", "einwort-titel-2212", "kontrollgruppe_google_titel.txt")
SPERRE = os.path.join(REPO, "dropship", "_seo_titel_einfrieren.tsv")
FAELLE = os.path.join(HIER, "lib", "titel_grammatik_faelle.json")
DECKEL = 200
TR_LESEN = 'query NT($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest value} translations(locale:"fr"){key value outdated}}}'
TR_SCHREIB = 'mutation NTR($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}'
FR_ERSATZ = [("Linen", "lin"), ("Bambuslin", "lin de bambou"), ("Lapel", "revers"), ("Steering Wheel", "volant")]


def vorschlag(titel):
    """Regelbasierter neuer Titel (oder derselbe)."""
    return tg.korrigieren(tg.ersetzen_englisch(titel) if tg.englisch(titel) else titel)


def kontrollgruppe(pid):
    """Versuch dropship/GOOGLE-TITEL-2112.md: sha1(pid) % 10 == 0."""
    return int(hashlib.sha1(str(int(pid.split("/")[-1])).encode()).hexdigest()[:8], 16) % 10 == 0


def gesperrte_ids(heute=None):
    heute = heute or time.strftime("%Y-%m-%d")
    ids = set()
    if os.path.exists(AUSSCHLUSS):
        ids |= set(re.findall(r"\d{13,}", open(AUSSCHLUSS).read()))
    if os.path.exists(SPERRE):
        for z in open(SPERRE, encoding="utf-8"):
            s = z.rstrip("\n").split("\t")
            if len(s) >= 2 and s[0].split("/")[-1].isdigit() and s[1] >= heute:
                ids.add(s[0].split("/")[-1])
    try:
        from titel_kauderwelsch_wache import AUSNAHMEN
        ids |= {a.split("/")[-1] for a in AUSNAHMEN}
    except Exception:
        pass
    return ids


def hand_lesen():
    h = {}
    if os.path.exists(HAND):
        for z in open(HAND, encoding="utf-8"):
            s = z.rstrip("\n").split("\t")
            if len(s) >= 2 and s[0].isdigit():
                h[s[0]] = s[1]
    return h


def plan(export, besuche, deckel=DECKEL):
    B = json.load(open(besuche, encoding="utf-8"))
    P = [p for p in (json.loads(z) for z in open(export, encoding="utf-8")) if "title" in p]
    ab = (dt.date.today() - dt.timedelta(days=14)).isoformat()
    sperr, hand, kand, raus = gesperrte_ids(), hand_lesen(), [], {}
    for p in P:
        pid = p["id"].split("/")[-1]
        besuch, neu14 = B.get(p["handle"], 0), p["createdAt"] >= ab
        if not (besuch or neu14):
            continue
        neu = hand.get(pid) or vorschlag(p["title"])
        if neu in (p["title"], "-"):
            continue
        grund = ("kontrollgruppe" if kontrollgruppe(pid) else "gesperrt" if pid in sperr else
                 "pod" if any(et.POD.match(t) for t in p.get("tags") or []) else None)
        if grund:
            raus[grund] = raus.get(grund, 0) + 1
            continue
        nur_strich = neu.replace("-", " ") == p["title"].replace("-", " ")
        kand.append((0 if pid in hand or not nur_strich else 1, -besuch, p["createdAt"], {
            "id": p["id"], "handle": p["handle"], "alt": p["title"], "neu": neu, "besuche": besuch, "neu14": neu14,
            "typ": p.get("productType"), "bild": ((p.get("featuredMedia") or {}).get("preview") or {}).get("image", {}).get("url"),
            "hand": pid in hand}))
    kand.sort(key=lambda k: (k[0], k[1], -int(k[2][:10].replace("-", ""))))
    os.makedirs(ORDNER, exist_ok=True)
    with open(PLAN, "w", encoding="utf-8") as f:
        for k in kand[:deckel]:
            f.write(json.dumps(k[3], ensure_ascii=False) + "\n")
    print(f"Kandidaten {len(kand)}, im Plan {min(len(kand), deckel)}, ausgeschlossen {raus}")


def alt_plan(alt, neu, medien):
    """et.alt_plan plus das Schema «<Titel> – Ansicht N» (ohne «| LuxeStyle»)."""
    out = et.alt_plan(alt, neu, medien)
    schon = {i for i, _, _ in out}
    for m in medien:
        s = re.match(re.escape(alt) + r"( – Ansicht \d+)$", m.get("alt") or "")
        if s and m["id"] not in schon:
            out.append((m["id"], m["alt"], neu + s.group(1)))
    return out


# ---------------------------------------------------------------- Französisch
def fr_plan(tr):
    """→ [(key, neuer Wert, digest, alter Wert)] für Titel/SEO-Titel: die vorhandene Übersetzung an den neuen Quelltext binden."""
    inhalt = {c["key"]: c for c in tr.get("translatableContent") or []}
    aus = []
    for t in tr.get("translations") or []:
        k = t["key"]
        if k not in ("title", "meta_title") or k not in inhalt or not t.get("value"):
            continue
        wert = t["value"]
        for a, b in FR_ERSATZ:
            wert = re.sub(r"\b%s\b" % a, b, wert, flags=re.I)
        aus.append((k, wert, inhalt[k]["digest"], t["value"]))
    return aus


def fr_schreiben(gql, pid):
    tr = gql(TR_LESEN, {"i": pid})["translatableResource"] or {}
    p = fr_plan(tr)
    if not p:
        return "", []
    r = gql(TR_SCHREIB, {"i": pid, "t": [{"locale": "fr", "key": k, "value": w, "translatableContentDigest": d} for k, w, d, _ in p]})["translationsRegister"]
    if r.get("userErrors"):
        return "FR: " + str(r["userErrors"])[:150], p
    nach = {t["key"]: t for t in (gql(TR_LESEN, {"i": pid})["translatableResource"] or {}).get("translations") or []}
    bad = [k for k, w, _, _ in p if (nach.get(k) or {}).get("value") != w or (nach.get(k) or {}).get("outdated")]
    return ("FR-Rücklesen: " + ",".join(bad)) if bad else "", p


# ---------------------------------------------------------------- Schreiben
def schreiben(gql, zeilen, aktive, ordner=ORDNER, scharf=False, laufzeit=1e9, leise=False):
    sag = (lambda *a: None) if leise else (lambda *a: print(*a, flush=True))
    t0, z, vergeben = time.time(), {}, {}
    led = os.path.join(ordner, "ledger.tsv")
    fertig = {s[1] for s in (l.rstrip("\n").split("\t") for l in open(led, encoding="utf-8"))} if os.path.exists(led) else set()

    def zaehl(s, k, grund=""):
        z[s] = z.get(s, 0) + 1
        if s not in ("schon", "ok", "trocken"):
            sag(f"  ⛔ {s}: {k['alt']} → {k['neu']} {grund}")
    for k in zeilen:
        pid, alt, neu = k["id"], k["alt"], k["neu"]
        if pid in fertig:
            zaehl("schon", k); continue
        if time.time() - t0 > laufzeit:
            zaehl("rest", k); continue
        p = gql(et.LESEN, {"i": pid})["product"]
        if not p or p["title"] != alt:
            zaehl("live-titel-anders", k, f"live «{(p or {}).get('title')}»"); continue
        if p["status"] != "ACTIVE" or any(et.POD.match(t) for t in p["tags"]):
            zaehl("nicht-aktiv/pod", k); continue
        if len(neu) > 70 or tg.korrigieren(neu) != neu:
            zaehl("titelregel", k, "Länge oder noch Fehler"); continue
        nn = et.norm(neu)
        if nn != et.norm(alt):
            if aktive.get(nn, set()) - {pid} or vergeben.get(nn, pid) != pid:
                zaehl("dublette", k, "Export/Plan"); continue
            such = gql(et.SUCHEN, {"q": 'status:active title:"%s"' % re.sub(r'["\\]', "", neu)})["products"]["nodes"]
            if any(et.norm(x["title"]) == nn and x["id"] != pid for x in such):
                zaehl("dublette", k, "live"); continue
        vergeben[nn] = pid
        seo, alts = et.seo_neu(alt, neu, p["seo"]), alt_plan(alt, neu, p["media"]["nodes"])
        fr = fr_plan(gql(TR_LESEN, {"i": pid})["translatableResource"] or {})
        if not scharf:
            zaehl("trocken", k)
            sag(f"  {alt} → {neu}" + (" · SEO" if seo else "") + f" · {len(alts)} Alt · FR {[w for _, w, _, _ in fr]}"); continue
        with open(os.path.join(ordner, "sicherung.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"zeit": et.jetzt(), "id": pid, "handle": p["handle"], "titel": alt, "seo": p["seo"], "neu": neu, "seo_neu": seo, "alts": alts,
                                 "fr": [[key, o] for key, _, _, o in fr]}, ensure_ascii=False) + "\n")
            fh.flush(); os.fsync(fh.fileno())
        try:
            fehl = et.schreibe_shop(gql, pid, neu, seo, alts) or et.ruecklesen(gql, pid, p, neu, seo, alts)
            if not fehl:
                fehl = fr_schreiben(gql, pid)[0]
        except RuntimeError as e:
            fehl = str(e)[:150]
        with open(led, "a", encoding="utf-8") as fh:
            fh.write("\t".join([et.jetzt(), pid, alt, neu, "FEHLER " + fehl if fehl else "ok", "seo" if seo else "", str(len(alts)), f"fr{len(fr)}"]) + "\n")
        zaehl("fehler" if fehl else "ok", k, fehl)
        if "HANDLE" in fehl or z.get("fehler", 0) >= 5:
            sag("ABBRUCH"); break
    return z


def zurueck(gql, ordner=ORDNER, scharf=False, nur=None):
    z = et.zurueck(gql, ordner, scharf, nur)          # Titel, SEO, Alt-Texte
    if scharf:                                        # Französisch an den alten Quelltext binden
        for s in et.lies_jsonl(os.path.join(ordner, "sicherung.jsonl")):
            if not s.get("fr") or (nur and s["id"].split("/")[-1] not in nur):
                continue
            tr = gql(TR_LESEN, {"i": s["id"]})["translatableResource"] or {}
            inhalt = {c["key"]: c for c in tr.get("translatableContent") or []}
            if (inhalt.get("title") or {}).get("value") != s["titel"]:
                continue
            t = [{"locale": "fr", "key": k, "value": v, "translatableContentDigest": inhalt[k]["digest"]} for k, v in s["fr"] if k in inhalt]
            if t:
                gql(TR_SCHREIB, {"i": s["id"], "t": t})
    return z


# ---------------------------------------------------------------- Wache
def wache_zeile(neue, abgelehnt_h=48):
    g = [t for t in neue if tg.korrigieren(t) != t]
    e = [t for t in neue if tg.englisch(t)]
    warn = "⚠️ " if g else ""
    return (f"{warn}NEUIMPORT-TITEL: {len(g)} mit Grammatikfehler, {len(e)} mit englischem Rest von {len(neue)} Neuimporten {abgelehnt_h} h"
            + (" (" + " · ".join("«" + t[:45] + "»" for t in (g + e)[:4]) + ")" if g or e else ""))


def wache(gql):
    ab = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%SZ")
    neue, c = [], None
    while True:
        r = gql("query($q:String!,$c:String){products(first:250,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{title tags}}}",
                {"q": f"status:active created_at:>='{ab}'", "c": c})["products"]
        neue += [n["title"] for n in r["nodes"] if not any(et.POD.match(t) for t in n["tags"])]
        c = r["pageInfo"]["endCursor"]
        if not r["pageInfo"]["hasNextPage"]:
            break
    print(wache_zeile(neue))


# ---------------------------------------------------------------- Selbsttest
def pruefe_faelle(mod):
    """→ Liste der Abweichungen der Kanarien gegen das Modul mod."""
    bad = []
    for ein, soll, engl in json.load(open(FAELLE, encoding="utf-8")):
        ist = mod.korrigieren(mod.ersetzen_englisch(ein) if mod.englisch(ein) else ein)
        if ist != soll or mod.englisch(ein) != engl:
            bad.append((ein, ist, soll, mod.englisch(ein)))
    return bad


class Attrappe(et.Attrappe):
    """Zusätzlich Übersetzungen."""
    def __call__(self, q, v):
        if "NT(" in q:
            p = self.p[v["i"]]
            return {"translatableResource": {"translatableContent": [{"key": "title", "digest": "d" + p["title"], "value": p["title"]}],
                                            "translations": [dict(t) for t in p.get("fr", [])]}}
        if "NTR(" in q:
            p = self.p[v["i"]]
            for t in v["t"]:
                ok = t["translatableContentDigest"] == "d" + p["title"]
                p["fr"] = [{"key": t["key"], "value": t["value"], "outdated": not ok}]
            return {"translationsRegister": {"userErrors": []}}
        return super().__call__(q, v)


def selbsttest():
    import tempfile
    n, rot = [0], [0]

    def ok(name, x):
        n[0] += 1
        if not x:
            rot[0] += 1; print("✗", name)
    for b in pruefe_faelle(tg):
        ok("Kanarie " + repr(b), False)
    n[0] += len(json.load(open(FAELLE, encoding="utf-8")))
    ok("Kontrollgruppe ~10 %", 50 < sum(kontrollgruppe(str(15000000000001 + 2 * i)) for i in range(1000)) < 150)
    with tempfile.TemporaryDirectory() as d:
        s = Attrappe(d)
        i = s.neu(1, "Grosses Reisetasche", {"title": "Grosses Reisetasche | LuxeStyle", "description": "Grosses Reisetasche – bei uns"},
                  alts=["Grosses Reisetasche – Bild 2 | LuxeStyle"], fr=[{"key": "title", "value": "Grand sac Linen", "outdated": False}])
        k = [{"id": i, "alt": "Grosses Reisetasche", "neu": "Grosse Reisetasche"}]
        z = schreiben(s, k, {}, d, scharf=False, leise=True)
        ok("Trockenlauf schreibt nicht", z.get("trocken") == 1 and s.schreibt == 0 and s.p[i]["title"] == "Grosses Reisetasche")
        ok("Dublette", schreiben(s, k, {"grosse reisetasche": {"gid://shopify/Product/99"}}, d, scharf=True, leise=True).get("dublette") == 1)
        z = schreiben(s, k, {}, d, scharf=True, leise=True)
        p = s.p[i]
        ok("geschrieben: Titel, Alt, SEO-Text, Handle gleich", z.get("ok") == 1 and p["title"] == "Grosse Reisetasche" and p["handle"] == "h1"
           and p["media"]["nodes"][0]["alt"].startswith("Grosse Reisetasche") and p["seo"]["description"].startswith("Grosse Reisetasche"))
        ok("FR folgt und ist aktuell", p["fr"][0]["value"] == "Grand sac lin" and not p["fr"][0]["outdated"])
        ok("Sicherung vor dem Schreiben", s.ohne_sicherung == 0)
        ok("zweiter Lauf tut nichts", schreiben(s, k, {}, d, scharf=True, leise=True) == {"schon": 1})
        zurueck(s, d, True)
        ok("zurück: Titel + SEO + Alt + FR", p["title"] == "Grosses Reisetasche" and p["seo"]["description"] == "Grosses Reisetasche – bei uns"
           and p["media"]["nodes"][0]["alt"].startswith("Grosses Reisetasche") and p["fr"][0]["value"] == "Grand sac Linen")
    ok("Alt «– Ansicht N»", alt_plan("Weite Hose", "Weite Hose Blau", [{"id": "1", "alt": "Weite Hose – Ansicht 2"}, {"id": "2", "alt": "Weite Hose von hinten"}])
       == [("1", "Weite Hose – Ansicht 2", "Weite Hose Blau – Ansicht 2")])
    ok("Wache warnt", wache_zeile(["Grosses Reisetasche", "Tasche"]).startswith("⚠️ NEUIMPORT-TITEL: 1"))
    ok("Wache ruhig", wache_zeile(["Grosse Reisetasche"]).startswith("NEUIMPORT-TITEL: 0"))
    print(f"SELBSTTEST {n[0] - rot[0]}/{n[0]}")
    return 1 if rot[0] else 0


MUTATIONEN = [
    ("Nominativ-Endung vertauscht", 'NOMINATIV = {"m": "er", "f": "e", "n": "es", "pl": "e"}', 'NOMINATIV = {"m": "es", "f": "e", "n": "er", "pl": "e"}'),
    ("Dativ-Endung vertauscht", 'DATIV = {"m": "em", "f": "er"', 'DATIV = {"m": "er", "f": "em"'),
    ("Dativ auch grossgeschrieben (Kalender)", 'if z and (fall == "nom" or kern[0].islower()):', "if z:"),
    ("zweites Nomen ignoriert", "or _zweites_nomen(toks, i)", ""),
    ("Stoppwörter weg", "len(st) < 3 or st in ADJ_NIE or", "len(st) < 3 or"),
    ("Endstück-Stopp weg", " or st.endswith(ADJ_NIE_ENDE)", ""),
    ("Kompositum: erstes statt letztes Glied", 'last = t.split("-")[-1]', 'last = t.split("-")[0]'),
    ("Mehrdeutig trotzdem ändern", "            if len(erlaubt) != 1:\n                continue\n", ""),
    ("Dativ Plural ohne -n", 'if fall == "dat" and "pl" in g and', 'if False and'),
    ("kein Adverb davor", "if not adjektive and i == start and roh == kern", "if False and roh == kern"),
    ("und-Kette aus", 'if kern.lower() == "und" and adjektive:', "if False:"),
    ("Kopplung ohne Kleidungsprüfung", 'if any(n.endswith(k) for k in R["kleidung_endstueck"]) else m.group(0)', "if True else m.group(0)"),
    ("Kopplung aus", "    titel = koppeln(titel)\n", ""),
    ("Anführungszeichen zählen", 'for w in re.findall(r"[A-Za-zÄÖÜäöüß’\']+", re.sub(r"«[^»]*»|\\"[^\\"]*\\"|„[^“]*“", " ", titel or "")):',
     'for w in re.findall(r"[A-Za-zÄÖÜäöüß’\']+", titel or ""):'),
    ("Linen-Kompositum aus", 'elif k.startswith(("linen", "bambuslin")) and len(k) > 7 and', "elif False and"),
    ("Linen auch vor Nicht-Textil", '.lstrip("en").startswith(LINEN_DANACH)', ""),
    ("Adverb mit Komma", "and roh == kern ", ""),
    ("Linen-Ersatz ohne Bindestrich", '"Leinen-" + m.group(1).upper()', '"Leinen" + m.group(1)'),
    ("Nomen klein erlaubt", "not toks[i][:1].isupper() or ", ""),
    ("Nomen als Adjektiv (Gebetskette Set)", " and not (tok[:1].isupper() and kopf(tok))", ""),
]


def mutation():
    quelle = open(os.path.join(HIER, "titel_grammatik.py"), encoding="utf-8").read()
    ueber = 0
    for name, alt, neu in MUTATIONEN:
        if quelle.count(alt) != 1:
            print("⛔ Mutation passt nicht zum Code:", name, quelle.count(alt)); ueber += 1; continue
        m = types.ModuleType("mut"); m.__file__ = os.path.join(HIER, "titel_grammatik.py")
        exec(compile(quelle.replace(alt, neu), m.__file__, "exec"), m.__dict__)
        if not pruefe_faelle(m):
            print("✗ überlebt:", name); ueber += 1
    print(f"MUTATION {len(MUTATIONEN) - ueber}/{len(MUTATIONEN)} getötet")
    return 1 if ueber else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--mutation" in a:
        sys.exit(mutation())
    if "--plan" in a:
        plan(a[a.index("--plan") + 1], a[a.index("--plan") + 2]); sys.exit(0)
    from seo_autopilot import gql
    scharf = os.environ.get("SCHARF") == "1"
    if "--wache" in a:
        wache(gql)
    elif "--zurueck" in a:
        print(zurueck(gql, ORDNER, scharf, set(a[a.index("--nur") + 1].split(",")) if "--nur" in a else None))
    elif "--schreiben" in a:
        aktive = {}
        for r in et.lies_jsonl(os.environ.get("EXPORT") or "/tmp/export.jsonl"):
            if "title" in r and r.get("status", "ACTIVE") == "ACTIVE":
                aktive.setdefault(et.norm(r["title"]), set()).add(r["id"])
        print(schreiben(gql, et.lies_jsonl(PLAN), aktive, ORDNER, scharf, float(os.environ.get("LAUFZEIT") or 1e9)))
    else:
        print(__doc__)
