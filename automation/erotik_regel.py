#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""erotik_regel.py — Erotik-Ware nach Titel/Typ (21.12.2026, dropship/EROTIK-TOR-2112.md).

ANLASS (Messung 21.12.2026, Voll-Export 101'813 Produkte): 13 AKTIVE Erotik-Artikel im Shop (Bondage-Timer, Bondage-Harness,
Penispumpe, Potenzöle, Latex-Fetischhauben, Armbinder, Hentai-Sticker …), dazu 38 Entwürfe. Kein CJ-Importer hatte ein Anlege-Tor
gegen die Klasse; jede Welle (07.07., 02.08., 22./23.09.) wurde von Hand gedraftet, ein Tor kam nie dazu.

HAUSREGEL: Der Shop verkauft KEINE Erotik-Ware (Sexspielzeug, Fetisch-/Bondage-Ausrüstung, Erotik-Kostüme, Gleitmittel/Kondome,
explizit sexuelle Aufdrucke). Dessous, Reizwäsche, «sexy» Kleider, Fasnachtskostüme sind Mode bzw. GRENZFALL und NIE ein Treffer.
Im Zweifel GRENZFALL statt Entwurf.

EINE Regel: data/erotik_regel.json, Kanarien data/erotik_kanarien.json. JS-Zwilling für die Importer: automation/erotik_regel.mjs;
Gleichlauf py=js über den ganzen Titel-Korpus: automation/erotik_gleichlauf_test.mjs.

WARUM EIN EIGENES MODUL (nicht google_sperrliste.py wie ist_rauchzubehoer): google_sperrliste ist die Sperrliste des GOOGLE-KANALS
(«Nichts hier draften oder löschen»), jeder Google-Publizierer importiert sie. Erotik ist eine Klasse für den GANZEN Shop (Entwurf),
also eine andere Folge; ihr Ausschluss aus Google steht dort schon (ist_heikel: «dessous|reizw|erotik|18+», bewusst unverändert).
Ein eigenes Modul hält beide Regeln entkoppelt: eine kaputte Erotik-Datei bricht keinen Google-Publizierer.

  python3 automation/erotik_regel.py --kanarien        Kanarien (Exit 1 bei Fehler)
  python3 automation/erotik_regel.py --mutation        Mutationsprobe: je Schutzbedingung (Wortgrenze, Ausnahme «nicht»,
                                                       Kompositum «nur_mit», Tag-Bedingung eines Einzelurteils) eine Kopie ohne sie —
                                                       mindestens ein Kanarienvogel MUSS kippen; dazu jede Klasse, jede Treffer-
                                                       Alternative (ausser «mitbewacht»), jedes Einzelurteil, die Normierung
  python3 automation/erotik_regel.py --selbsttest      beides
  python3 automation/erotik_regel.py --korpus DATEI    Treffer im Export (jsonl: title, productType, tags, status) + Abgleich mit
                                                       dem Urteil (URTEIL=korpus_urteil.json, KORREKTUR=…); JSON=… schreibt die Liste
  python3 automation/erotik_regel.py --wache           aktive Produkte: Export /tmp/export.jsonl (EXPORT=…) + Neuanlagen seit dem
                                                       Export live, jeder Treffer live gegengeprüft; NUR LESEN. Exit 0 = 0 Treffer,
                                                       2 = Treffer (⚠️), 3 = unklar
"""
import copy
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))


def _repo():
    """Wie google_sperrliste._repo(): die Datei kann als /tmp-Spiegelkopie laufen — gültig nur ein Ordner mit data/ UND automation/."""
    for k in (os.environ.get("REPO"), os.path.dirname(HIER), os.getcwd(), "/home/user/aban-news-landing"):
        if k and os.path.isdir(os.path.join(k, "data")) and os.path.isdir(os.path.join(k, "automation")):
            return k
    return os.path.dirname(HIER)


REPO = _repo()
REGEL_PFAD = os.path.join(REPO, "data", "erotik_regel.json")
KANARIEN_PFAD = os.path.join(REPO, "data", "erotik_kanarien.json")
REGEL = json.load(open(REGEL_PFAD, encoding="utf-8"))   # fehlt die Datei: Absturz (fail-closed), kein stilles «nie Erotik»
LOOKAROUND = re.compile(r"\(\?<?[!=][^()]*\)")


def norm(s):
    """Klein, ß→ss, ä→ae, ö→oe, ü→ue — sonst nichts (Zwilling: erotik_regel.mjs norm())."""
    s = "" if s is None else str(s)
    return s.lower().replace("ß", "ss").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")


def _tags(tags):
    if tags is None:
        return set()
    if isinstance(tags, str):
        tags = tags.split(",")
    return {norm(t).strip() for t in tags if t is not None}


def baue(regel=None, normf=None):
    """Kompiliert die Regel (oder eine mutierte Kopie). normf: nur für die Mutationsprobe."""
    r = REGEL if regel is None else regel
    kl = []
    for name, k in r.get("klassen", {}).items():
        kl.append({"name": name, "muster": re.compile(k["muster"]),
                   "nur_mit": re.compile(k["nur_mit"]) if k.get("nur_mit") else None,
                   "nicht": re.compile(k["nicht"]) if k.get("nicht") else None})
    nf = normf or norm
    ez = [{"titel_n": nf(e["titel"]), "tags_any": {norm(t) for t in (e.get("tags_any") or [])}, "gid": str(e["gid"])}
          for e in r.get("einzel", [])]
    return {"klassen": kl, "einzel": ez, "norm": nf}


_KOMP = baue()


def ist_erotik(titel, typ="", tags=None, komp=None):
    """Treffer «klasse:wort» bzw. «einzel:<gid>» oder "" — Titel + Typ (+ Tags nur für Einzelurteile). Beschreibung zählt nie."""
    k = komp or _KOMP
    nf = k["norm"]
    tn, yn = nf(titel), nf(typ)
    text = tn + " | " + yn
    for c in k["klassen"]:
        m = c["muster"].search(text)
        if not m:
            continue
        if c["nur_mit"] is not None and not c["nur_mit"].search(text):
            continue
        if c["nicht"] is not None and c["nicht"].search(text):
            continue
        return c["name"] + ":" + m.group(0)
    if k["einzel"]:
        tg = _tags(tags)
        for e in k["einzel"]:
            if tn == e["titel_n"] and (not e["tags_any"] or (tg & e["tags_any"])):
                return "einzel:" + e["gid"]
    return ""


def kanarien():
    """[(titel, typ, tags, soll, quelle)] aus data/erotik_kanarien.json."""
    d = json.load(open(KANARIEN_PFAD, encoding="utf-8"))
    return [(k["t"], k.get("typ", ""), k.get("tags", []), bool(k["soll"]), k.get("q", "")) for k in d["kanarien"]]


def kanarien_fehler(komp=None, kan=None):
    kan = kanarien() if kan is None else kan
    return [k for k in kan if bool(ist_erotik(k[0], k[1], k[2], komp)) != k[3]]


def top_alternativen(p):
    teile, tiefe, cur, esc, klasse = [], 0, "", False, False
    for ch in p:
        if esc:
            cur += ch; esc = False; continue
        if ch == "\\":
            cur += ch; esc = True; continue
        if ch == "[" and not klasse:
            klasse = True
        elif ch == "]" and klasse:
            klasse = False
        elif not klasse and ch == "(":
            tiefe += 1
        elif not klasse and ch == ")":
            tiefe -= 1
        if ch == "|" and tiefe == 0 and not klasse:
            teile.append(cur); cur = ""
        else:
            cur += ch
    teile.append(cur)
    return teile


def mutationen():
    """[(name, regel_kopie, normf, art)] — art «pflicht»: mindestens ein Kanarienvogel MUSS kippen; «mitbewacht»: darf NICHT allein kippen."""
    out = []
    mitb = REGEL.get("mitbewacht", {})

    def kopie():
        return copy.deepcopy(REGEL)
    for name, k in REGEL["klassen"].items():
        r = kopie(); del r["klassen"][name]
        out.append((f"Klasse «{name}» aus", r, None, "pflicht"))
        alts = top_alternativen(k["muster"])
        for i, a in enumerate(alts):
            if len(alts) > 1:
                r = kopie(); r["klassen"][name]["muster"] = "|".join(x for j, x in enumerate(alts) if j != i)
                out.append((f"{name}: Treffer «{a}» aus", r, None, "mitbewacht" if a in mitb else "pflicht"))
            for lk in LOOKAROUND.findall(a):
                r = kopie(); ohne = a.replace(lk, "", 1)
                r["klassen"][name]["muster"] = "|".join(ohne if j == i else x for j, x in enumerate(alts))
                out.append((f"{name}: Wortgrenze {lk} an «{a}» aus", r, None, "pflicht"))
        for feld in ("nur_mit", "nicht"):
            if not k.get(feld):
                continue
            r = kopie(); del r["klassen"][name][feld]
            out.append((f"{name}: «{feld}» ganz aus", r, None, "pflicht"))
            falts = top_alternativen(k[feld])
            if len(falts) > 1:
                for i, a in enumerate(falts):
                    r = kopie(); r["klassen"][name][feld] = "|".join(x for j, x in enumerate(falts) if j != i)
                    out.append((f"{name}: {feld} «{a}» aus", r, None, "pflicht"))
                    for lk in LOOKAROUND.findall(a):
                        r = kopie(); r["klassen"][name][feld] = "|".join(a.replace(lk, "", 1) if j == i else x for j, x in enumerate(falts))
                        out.append((f"{name}: {feld} Wortgrenze {lk} an «{a}» aus", r, None, "pflicht"))
    for i, e in enumerate(REGEL.get("einzel", [])):
        r = kopie(); del r["einzel"][i]
        out.append((f"Einzelurteil {e['gid']} aus", r, None, "pflicht"))
        if e.get("tags_any"):
            r = kopie(); r["einzel"][i]["tags_any"] = []
            out.append((f"Einzelurteil {e['gid']}: Tag-Bedingung {e['tags_any']} aus", r, None, "pflicht"))
    out.append(("Normierung ohne Kleinschreibung", kopie(),
                lambda s: ("" if s is None else str(s)).replace("ß", "ss").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue"), "pflicht"))
    out.append(("Normierung ohne Umlaut-Abbildung", kopie(), lambda s: ("" if s is None else str(s)).lower(), "pflicht"))
    return out


def mutationsprobe(laut=True):
    kan = kanarien()
    fehl = kanarien_fehler(kan=kan)
    if laut:
        print(f"Kanarien: {len(kan)}, falsch: {len(fehl)}")
        for k in fehl[:20]:
            print(f"  FEHLER «{k[0]}» [{k[1]}] erwartet {k[3]} ({k[4]})")
    if fehl:
        print("FERTIG: Mutationsprobe nicht gelaufen — erst die Kanarien grün machen")
        return 1
    nicht_erkannt, mitb_falsch, n = [], [], 0
    for name, r, nf, art in mutationen():
        n += 1
        rot = kanarien_fehler(baue(r, nf), kan)
        if art == "pflicht" and not rot:
            nicht_erkannt.append(name)
        if art == "mitbewacht" and rot:
            mitb_falsch.append(name)
    # mitbewacht: jeder Eintrag steht in einer Klasse und trifft seinen benannten (echten) Kanarienvogel
    alle_alts = {a for k in REGEL["klassen"].values() for a in top_alternativen(k["muster"])}
    beleg = []
    kan_titel = {(k[0]): k for k in kan if k[3]}
    for a, t in REGEL.get("mitbewacht", {}).items():
        if a not in alle_alts:
            beleg.append(f"«{a}» steht in keiner Klasse")
        elif t not in kan_titel:
            beleg.append(f"«{a}»: Beleg-Kanarienvogel «{t[:50]}» fehlt (oder soll ≠ true)")
        elif not re.search(a, norm(t) + " | " + norm(kan_titel[t][1])):
            beleg.append(f"«{a}» trifft seinen Beleg «{t[:50]}» nicht")
    # Gegenprobe der Probe: eine leere und eine alles treffende Regel MÜSSEN auffallen
    leer = copy.deepcopy(REGEL); leer["klassen"] = {}; leer["einzel"] = []
    alles = copy.deepcopy(REGEL); alles["klassen"] = {"alles": {"muster": ""}}
    selbst = [x for x, r in (("leere Regel", leer), ("alles-Regel", alles)) if not kanarien_fehler(baue(r), kan)]
    if laut:
        for x in nicht_erkannt:
            print(f"  NICHT ERKANNT (kein Kanarienvogel kippt): {x}")
        for x in mitb_falsch:
            print(f"  MITBEWACHT, ABER ALLEIN ENTSCHEIDEND (aus «mitbewacht» nehmen): {x}")
        for x in beleg:
            print(f"  MITBEWACHT OHNE BELEG: {x}")
        for x in selbst:
            print(f"  SELBSTTEST DER PROBE: {x} blieb unbemerkt")
        print(f"Mutationen: {n}, nicht erkannt: {len(nicht_erkannt)}, mitbewacht {len(REGEL.get('mitbewacht', {}))} "
              f"(falsch eingeordnet {len(mitb_falsch)}, ohne Beleg {len(beleg)}), Selbstprobe {2 - len(selbst)}/2")
    f = len(nicht_erkannt) + len(mitb_falsch) + len(beleg) + len(selbst)
    print("FERTIG:", "OK" if not f else f"{f} Fehler")
    return 1 if f else 0


def kanarien_cli():
    kan = kanarien()
    f = kanarien_fehler(kan=kan)
    for k in f:
        print(f"  FEHLER «{k[0]}» [{k[1]}] erwartet {k[3]} ({k[4]})")
    q = {}
    for k in kan:
        q[k[4]] = q.get(k[4], 0) + 1
    print(f"KANARIEN {len(kan) - len(f)}/{len(kan)} ({', '.join(f'{a} {b}' for a, b in sorted(q.items()))})")
    return 1 if f else 0


# ── Urteil (Korpus-Messung 21.12.) ───────────────────────────────────────────────────────────────────────────────────────
URTEIL_STD = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/erotik-2112/korpus_urteil.json"
URTEIL_REPO = os.path.join(REPO, "dropship", "erotik-tor-2112", "urteil_erwachsen.json")
KORREKTUR_STD = os.path.join(REPO, "dropship", "erotik-tor-2112", "urteil_korrekturen.json")


def gid_zahl(g):
    return str(g or "").rsplit("/", 1)[-1]


def urteil_laden(pfad=None, korrektur=None):
    """{gid_zahl: urteil} aus korpus_urteil.json (alle Urteile) — fehlt die Datei, die Repo-Kopie (nur ERWACHSENEN-WARE).
    Korrekturen (dropship/erotik-tor-2112/urteil_korrekturen.json) gewinnen. Rückgabe (urteile, quelle)."""
    pfad = pfad or os.environ.get("URTEIL") or URTEIL_STD
    urt, quelle = {}, ""
    if os.path.exists(pfad):
        for x in json.load(open(pfad, encoding="utf-8")):
            urt[gid_zahl(x["gid"])] = x["urteil"]
        quelle = pfad
    elif os.path.exists(URTEIL_REPO):
        for x in json.load(open(URTEIL_REPO, encoding="utf-8"))["produkte"]:
            urt[gid_zahl(x["gid"])] = "ERWACHSENEN-WARE"
        quelle = URTEIL_REPO
    korrektur = korrektur or os.environ.get("KORREKTUR") or KORREKTUR_STD
    if os.path.exists(korrektur):
        for x in json.load(open(korrektur, encoding="utf-8"))["korrekturen"]:
            urt[gid_zahl(x["gid"])] = x["neu"]
    return urt, quelle


def korpus(datei):
    urt, quelle = urteil_laden()
    treffer, n = [], 0
    with open(datei, encoding="utf-8") as f:
        for z in f:
            if not z.strip():
                continue
            x = json.loads(z)
            n += 1
            g = ist_erotik(x.get("title"), x.get("productType"), x.get("tags"))
            if g:
                treffer.append({"gid": gid_zahl(x["id"]), "titel": x.get("title"), "status": x.get("status"), "typ": x.get("productType"),
                                "grund": g, "urteil": urt.get(gid_zahl(x["id"]), "—")})
    abw = [t for t in treffer if t["urteil"] != "ERWACHSENEN-WARE"]
    erw = {g for g, u in urt.items() if u == "ERWACHSENEN-WARE"}
    getroffen = {t["gid"] for t in treffer}
    fehlt = sorted(erw - getroffen)
    print(f"KORPUS {datei}: {n} Produkte, {len(treffer)} Treffer ({sum(1 for t in treffer if t['status'] == 'ACTIVE')} aktiv), "
          f"Urteil {quelle} ({len(erw)} ERWACHSENEN-WARE)")
    for t in abw:
        print(f"  ABWEICHUNG {t['gid']} «{t['titel'][:60]}» {t['status']} {t['grund']} — Urteil {t['urteil']}")
    for g in fehlt:
        print(f"  NICHT GETROFFEN {g} (Urteil ERWACHSENEN-WARE)")
    if os.environ.get("JSON"):
        json.dump(treffer, open(os.environ["JSON"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"FERTIG: Abweichungen {len(abw)}, nicht getroffen {len(fehlt)}")
    return 1 if abw or fehlt else 0


# ── Wache (nur lesen) ────────────────────────────────────────────────────────────────────────────────────────────────────
WARN = "\u26a0\ufe0f"
EXPORT_MAX_H = 50


def wache():
    sys.path.insert(0, HIER)
    exp = os.environ.get("EXPORT", "/tmp/export.jsonl")
    if not os.path.exists(exp):
        print(f"{WARN} EROTIK: unklar — kein Export {exp} (hype_export_bauen.py baut ihn täglich)")
        return 3
    alter_h = (time.time() - os.path.getmtime(exp)) / 3600
    if alter_h > EXPORT_MAX_H:
        print(f"{WARN} EROTIK: unklar — Export {exp} ist {alter_h:.0f} h alt (> {EXPORT_MAX_H} h)")
        return 3
    kand, n = {}, 0
    try:
        with open(exp, encoding="utf-8") as f:
            for z in f:
                if not z.strip():
                    continue
                x = json.loads(z)
                if x.get("status") != "ACTIVE":
                    continue
                n += 1
                if ist_erotik(x.get("title"), x.get("productType"), x.get("tags")):
                    kand[x["id"]] = x.get("title")
    except (ValueError, KeyError) as e:
        print(f"{WARN} EROTIK: unklar — Export nicht lesbar ({type(e).__name__}: {e})"[:200])
        return 3
    if n < 1000:
        print(f"{WARN} EROTIK: unklar — Export trägt nur {n} aktive Produkte (falsches Format?)")
        return 3
    try:
        from kaufwille_zeile import gql
        seit = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(exp) - 3600))   # 1 h Überlappung
        q = ("query($c:String,$q:String){products(first:250,after:$c,query:$q){pageInfo{hasNextPage endCursor} "
             "nodes{id title productType tags status}}}")
        neu, cur = 0, None
        while True:
            d = gql(q, {"c": cur, "q": f"status:active AND created_at:>'{seit}'"})["products"]
            for p in d["nodes"]:
                neu += 1
                if ist_erotik(p["title"], p.get("productType"), p.get("tags")):
                    kand[p["id"]] = p["title"]
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
        treffer = []
        for gid in kand:
            p = gql("query($id:ID!){product(id:$id){id title productType tags status}}", {"id": gid}).get("product")
            if p and p.get("status") == "ACTIVE":
                g = ist_erotik(p["title"], p.get("productType"), p.get("tags"))
                if g:
                    treffer.append((gid_zahl(gid), p["title"], g))
    except Exception as e:
        print(f"{WARN} EROTIK: unklar — Shopify {type(e).__name__}: {e}"[:200])
        return 3
    stand = time.strftime("%d.%m. %H:%M", time.gmtime(os.path.getmtime(exp)))
    if treffer:
        bsp = "; ".join(f"{g} «{t[:45]}» ({w})" for g, t, w in treffer[:3])
        print(f"{WARN} EROTIK: {len(treffer)} aktiv — {bsp} → python3 automation/erotik_durchsetzen.py (Trockenlauf)")
        for g, t, w in treffer[3:12]:
            print(f"   {g} «{t[:60]}» ({w})")
        return 2
    print(f"EROTIK: ok — 0 aktiv ({n} aktive im Export {stand} UTC + {neu} Neuanlagen live, {len(kand)} Kandidaten gegengeprüft)")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--kanarien" in a:
        sys.exit(kanarien_cli())
    if "--mutation" in a:
        sys.exit(mutationsprobe())
    if "--selbsttest" in a:
        r1 = kanarien_cli()
        r2 = mutationsprobe()
        sys.exit(1 if r1 or r2 else 0)
    if "--korpus" in a:
        sys.exit(korpus(a[a.index("--korpus") + 1]))
    if "--wache" in a:
        sys.exit(wache())
    print(__doc__)
