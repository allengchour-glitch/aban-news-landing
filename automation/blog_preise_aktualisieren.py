#!/usr/bin/env python3
"""blog_preise_aktualisieren.py — Preisangaben in Blogartikeln an den Live-Preis angleichen (taeglich).

WARUM (05.10.2026, Fix-12h Punkt 18, Nebenbefund): Die Ratgeber nennen an Produktlinks Preise — inline «(CHF 18.90)»
und in Produktkarten «CHF 76.90 (Stand 2026-09-24)». Gemessen 05.10. ueber alle 334 Artikel: 142 Preisangaben an
105 Produkten, 82 davon ausserhalb des Live-Preisbandes (54 TIEFER als live = die Leserin sieht einen Preis, den der
Shop nicht haelt; 28 hoeher). Ursache: Preissenkung 02.10. (−11 %), Preis-Verlustschutz, Lieferantenwechsel — die
Artikel wurden einmalig geschrieben. Hausregel «keine erfundenen Zahlen» gilt auch fuer alte Zahlen.

WAS: Fuer jeden <a href="/products/…"> mit Preis direkt im/nach dem Anker ODER in der Karte darunter:
  · Produkt ACTIVE: Preis ausserhalb [min, max] der Varianten → Zahl ersetzen (eine Variante: «CHF min»; mehrere und
    Text ohne «ab»: «ab CHF min»); «(Stand JJJJ-MM-TT)» direkt dahinter → heute. «Preise Stand TT.MM.JJJJ» im Artikel
    → heute, wenn im Artikel etwas geaendert wurde.
  · Produkt nicht ACTIVE/fehlt: NICHT anfassen (toter Link ist Sache von blog_linkziele_wache.py / Linkreparatur).
  · «unter CHF X» ist eine strenge Obergrenze. Konflikte oder unklare Ziele sperren den ganzen Artikel.
    Variantenlinks werden nur geprüft, nie auf den Mindestpreis einer anderen Ausführung umgeschrieben.
Standard = Trockenlauf mit Ausgabe; SCHARF=1 schreibt (articleUpdate) und fuehrt dropship/_blog_preise_ledger.tsv
(artikel, handle, alt, neu, datum) + Vorher-Bodies in dropship/_blog_preise_vorher/<handle>.html (einmal je Tag).
Ausgabe: Ampel «BLOG-PREISE: N abweichend in M Artikeln (K korrigiert) · P Preisangaben geprueft». Fehler → «unklar».
ENV: SCHARF (0) · LIMIT (Artikel je Lauf, 40) · AUSGABE (/tmp/blog_preise.json)
"""
import json, os, re, sys, time, datetime
from html import unescape
from math import isfinite
from urllib.parse import parse_qs

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seo_autopilot import gql, unter_chf, body_gleich, CHF_BETRAG, hoechster_betrag

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(REPO, "dropship", "_blog_preise_ledger.tsv")
VORHER_DIR = os.path.join(REPO, "dropship", "_blog_preise_vorher")
SCHARF = os.environ.get("SCHARF", "0") == "1"
LIMIT = int(os.environ.get("LIMIT", "40"))
AUSGABE = os.environ.get("AUSGABE", "/tmp/blog_preise.json")
HEUTE = datetime.date.today()
HEUTE_ISO = HEUTE.isoformat()
HEUTE_CH = HEUTE.strftime("%d.%m.%Y")

A_RE = re.compile(r'<a href="/products/([^"/#?]+)"[^>]*>([^<]*)</a>')
PREIS_RE = re.compile(r'(ab )?CHF (\d+\.\d\d)')
PRODUKT = re.compile(
    r'''<a\b[^>]*?\shref\s*=\s*["']?(?:(?:https?:)?//(?:www\.)?luxestyle\.ch)?'''
    r'''(?:/[a-z]{2}(?:-[a-z]{2})?)?/products/([^/#?"'\s>]+)/?(?:\?([^#'"\s>]*))?(?=[#\s'">])[^>]*>(.*?)</a>''', re.I | re.S)


def budgetziele(a):
    """Unabhängig von den schreibbaren Fundstellen auch aktuelle Preise und Varianten prüfen."""
    grenze = unter_chf(a.get("title"), a["handle"])
    if grenze is None:
        return None, []
    body = unescape(a.get("body") or "")
    ziele = []
    for m in PRODUKT.finditer(body):
        h, query, anker = m.groups()
        v = parse_qs(query or "", keep_blank_values=True).get("variant")
        variante = None if v is None else (v[0] if len(v) == 1 and re.fullmatch(r"[1-9][0-9]{0,19}", v[0]) else "?")
        # Kein Preis vom nächsten Link und kein Versandtext aus dem folgenden Absatz.
        nach = re.split(r'<a\b|</?p\b|</li>', body[m.end():m.end() + 400], 1, flags=re.I)[0]
        preis = CHF_BETRAG.search(re.sub(r"<[^>]*>", "", anker + " " + nach))
        ziele.append((h, variante, float(hoechster_betrag(preis)) if preis else None))
    return float(grenze), ziele


def geld(wert):
    if isinstance(wert, bool):
        return None
    try:
        zahl = float(wert)
    except (ValueError, TypeError, OverflowError):
        return None
    return zahl if isfinite(zahl) and zahl > 0 else None


def varianten_live(ids):
    """Exakte ID und zugehöriges Produkt prüfen. Nie auf die erste Variante zurückfallen."""
    ids = sorted("gid://shopify/ProductVariant/" + v for v in ids if v and v != "?")
    out = {}
    for i in range(0, len(ids), 10):
        teil = ids[i:i + 10]
        d = gql("query($ids:[ID!]!){nodes(ids:$ids){... on ProductVariant{id price availableForSale product{handle status}}}}", {"ids": teil})
        for p in d.get("nodes") or []:
            if p and p.get("id") in teil and p.get("availableForSale") is True and (p.get("product") or {}).get("status") == "ACTIVE":
                out[(p["product"].get("handle"), p["id"].split("/")[-1])] = geld(p.get("price"))
    return out


def pruefe_budget(a, budget, live, varianten):
    grenze, ziele = budget
    if grenze is None:
        return []
    meldungen = []
    for h, v, textpreis in ziele or [(None, None, None)]:
        lv = live.get(h)
        preis = varianten.get((h, v)) if v else (lv[1] if lv and lv[0] == "ACTIVE" else None)
        preis = geld(preis)
        if any(x is not None and x >= grenze for x in (textpreis, preis)):
            status = "Konflikt"
        elif preis is None or (not v and lv and (geld(lv[2]) is None or lv[2] >= grenze)):
            status = "unklar"
        else:
            continue
        meldungen.append(dict(artikel=a["handle"], produkt=h, variante=v, unter_chf=grenze,
                              text_chf=textpreis, live_chf=preis, status=status))
    return meldungen


def lade_artikel():
    Q = """query($c:String){articles(first:50,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle title body}}}"""
    out, c = [], None
    while True:
        d = gql(Q, {"c": c})["articles"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        c = d["pageInfo"]["endCursor"]
    return out


def preise_live(handles):
    live = {}
    hs = sorted(handles)
    for i in range(0, len(hs), 10):
        teil = hs[i:i + 10]
        q = "query(" + ",".join(f"$h{j}:String!" for j in range(len(teil))) + "){" + "".join(
            f" p{j}:productByIdentifier(identifier:{{handle:$h{j}}}){{status priceRangeV2{{minVariantPrice{{amount currencyCode}} maxVariantPrice{{amount currencyCode}}}}}}"
            for j in range(len(teil))) + "}"
        d = gql(q, {f"h{j}": h for j, h in enumerate(teil)})
        for j, h in enumerate(teil):
            p = d.get(f"p{j}")
            band = (p or {}).get("priceRangeV2") or {}
            mn = geld((band.get("minVariantPrice") or {}).get("amount"))
            mx = geld((band.get("maxVariantPrice") or {}).get("amount"))
            chf = all((band.get(k) or {}).get("currencyCode") == "CHF" for k in ("minVariantPrice", "maxVariantPrice"))
            live[h] = (p.get("status"), mn, mx) if p and chf and mn is not None and mx is not None and mx >= mn else None
    return live


def fundstellen(body):
    """Liefert [(handle, start, ende, hat_ab, preis)] der Preisangabe, die zu einem Produktlink gehoert."""
    aus = []
    for m in A_RE.finditer(body):
        h = m.group(1)
        # a) Preis im Ankertext oder direkt dahinter «(CHF x)»
        mi = re.search(r'\((ab )?CHF (\d+\.\d\d)\)', m.group(2))
        if mi:
            aus.append((h, m.start(2) + mi.start(), m.start(2) + mi.end(), bool(mi.group(1)), float(mi.group(2)), "inline"))
            continue
        nach = body[m.end():m.end() + 400]
        mi = re.match(r'\s*(\((ab )?CHF (\d+\.\d\d)\))', nach)       # Klammer-Spanne OHNE das Leerzeichen davor
        if mi:
            aus.append((h, m.end() + mi.start(1), m.end() + mi.end(1), bool(mi.group(2)), float(mi.group(3)), "inline"))
            continue
        # b) Karte: Anker schliesst den Titel-Div, Preis in einem der naechsten Divs (vor dem Knopf)
        if nach.startswith("</div>"):
            feld = re.split(r'<a\b', nach, 1, flags=re.I)[0]
            mk = PREIS_RE.search(feld)
            if mk:
                aus.append((h, m.end() + mk.start(), m.end() + mk.end(), bool(mk.group(1)), float(mk.group(2)), "karte"))
    return aus


def neuer_text(alt_text, hat_ab, mn, mx):
    if abs(mn - mx) < 0.005:
        kern = f"CHF {mn:.2f}"
    else:
        kern = f"ab CHF {mn:.2f}"
    if alt_text.startswith("("):
        return f"({kern})"
    return kern


def gegenlesen(a, erwartet):
    d = gql('query($id:ID!){shop{primaryDomain{host} currencyCode} node(id:$id){... on Article{id handle title body}}}', {"id": a["id"]})
    artikel = d.get("node") or {}
    shop = d.get("shop") or {}
    if (shop.get("currencyCode") != "CHF" or (shop.get("primaryDomain") or {}).get("host") != "luxestyle.ch"
            or any(artikel.get(f) != a.get(f) for f in ("id", "title", "handle"))
            or not body_gleich(artikel.get("body"), erwartet)):
        raise RuntimeError(f"Shop oder Artikelstand unklar für {a['handle']}. Vor weiterer Änderung prüfen.")


def main():
    t0 = time.time()
    arts = lade_artikel()
    alle = {a["id"]: fundstellen(a["body"] or "") for a in arts}
    budgets = {a["id"]: budgetziele(a) for a in arts}
    handles = {h for fs in alle.values() for h, *_ in fs}
    handles.update(h for _, ziele in budgets.values() for h, v, _ in ziele if not v)
    live = preise_live(handles)
    varianten = varianten_live({v for _, ziele in budgets.values() for _, v, _ in ziele if v})
    warnungen = []
    n_preise = sum(len(fs) for fs in alle.values())
    abweichend, plan = [], {}
    for a in arts:
        sperren = pruefe_budget(a, budgets[a["id"]], live, varianten)
        if sperren:
            warnungen.extend(sperren)
            continue
        fs = alle[a["id"]]
        if not fs:
            continue
        body = a["body"]
        aend = []
        for h, s, e, hat_ab, preis, art in sorted(fs, key=lambda x: -x[1]):   # von hinten, Offsets bleiben gueltig
            lv = live.get(h)
            if not lv or lv[0] != "ACTIVE":
                continue
            _, mn, mx = lv
            if mn - 0.005 <= preis <= mx + 0.005 and (hat_ab or abs(mn - mx) < 0.005):
                continue
            alt_text = body[s:e]
            neu = neuer_text(alt_text, hat_ab, mn, mx)
            abweichend.append((a["handle"], h, alt_text, neu, art))
            # «(Stand JJJJ-MM-TT)» direkt dahinter mitziehen
            rest = body[e:e + 30]
            ms = re.match(r' \(Stand \d{4}-\d{2}-\d{2}\)', rest)
            if ms:
                body = body[:s] + neu + f" (Stand {HEUTE_ISO})" + body[e + ms.end():]
            else:
                body = body[:s] + neu + body[e:]
            aend.append((h, alt_text, neu))
        if aend:
            body = re.sub(r'Preise Stand \d{2}\.\d{2}\.\d{4}', f"Preise Stand {HEUTE_CH}", body)
            plan[a["id"]] = (a, body, aend)
    art_ab = len({x[0] for x in abweichend})
    korrigiert = 0
    if SCHARF and plan:
        os.makedirs(VORHER_DIR, exist_ok=True)
        M = "mutation($id:ID!,$b:HTML!){articleUpdate(id:$id,article:{body:$b}){userErrors{field message} article{id}}}"
        for a, body, aend in list(plan.values())[:LIMIT]:
            gegenlesen(a, a["body"])
            h = a["handle"]
            vp = os.path.join(VORHER_DIR, f"{h}.{a['id'].split('/')[-1]}.{HEUTE_ISO}.html")
            if not os.path.exists(vp):
                with open(vp, "w", encoding="utf-8") as f:
                    f.write(a["body"] or "")
            try:
                r = gql(M, {"id": a["id"], "b": body}, versuche=1)
            except RuntimeError:
                gegenlesen(a, body)
                raise
            ue = r["articleUpdate"]["userErrors"]
            if ue:
                print("FEHLER", h, ue)
                continue
            if ue != [] or (r["articleUpdate"].get("article") or {}).get("id") != a["id"]:
                raise RuntimeError("Schreibantwort unvollständig. Artikel kontrollieren.")
            gegenlesen(a, body)
            korrigiert += len(aend)
            with open(LEDGER, "a", encoding="utf-8") as f:
                for ph, alt, neu in aend:
                    f.write(f"{h}\t{ph}\t{alt}\t{neu}\t{HEUTE_ISO}\n")
            time.sleep(0.4)
    with open(AUSGABE, "w", encoding="utf-8") as f:
        json.dump({"stand": HEUTE_ISO, "preisangaben": n_preise, "abweichend": abweichend, "live": live,
                   "preisgrenzen": warnungen}, f, ensure_ascii=False, indent=0)
    for w in warnungen:
        print("PREISGRENZE", json.dumps(w, ensure_ascii=False))
    konflikte = sum(w["status"] == "Konflikt" for w in warnungen)
    print(f"BLOG-PREISE: {len(abweichend)} abweichend in {art_ab} Artikeln ({korrigiert} korrigiert{'' if SCHARF else ', TROCKENLAUF'}) "
          f"· {n_preise} Preisangaben an {len(handles)} Produkten in {len(arts)} Artikeln "
          f"· Preisgrenzen {konflikte} Konflikte, {len(warnungen) - konflikte} unklar · {int(time.time() - t0)} s")
    if not SCHARF:
        for x in abweichend[:60]:
            print("  ", x)
    print("FERTIG")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"BLOG-PREISE: unklar ({type(e).__name__}: {str(e)[:140]})")
        print("FERTIG: abgebrochen")
    sys.exit(0)
