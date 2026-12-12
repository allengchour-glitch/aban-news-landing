#!/usr/bin/env python3
"""seo_desc_kuerzen.py — kürzt SEO-Beschreibungen über 160 Zeichen auf ≤155 an einer Wort-/Satzgrenze.

WARUM: Google schneidet Snippets bei ~150–160 Zeichen; ein abgeschnittener Halbsatz «… Gratis-Versan»
wirkt unfertig. Gemessen 14.09.2026 (Bulk, aktive Produkte): 1'050 Beschreibungen >160, 985 davon 160–179.
Der Schnitt fällt bevorzugt auf ein Satzende («.» «·» «–»), sonst auf ein Wortende; nie mitten im Wort.
Beide SEO-Felder gemeinsam schreiben, Titel unverändert übernehmen und beide frisch gegenprüfen.
Fehlt eine sichere Wortgrenze, bleibt das Original erhalten. Fehler stoppen den Lauf.

  python3 automation/seo_desc_kuerzen.py --selbsttest
  DRY=1 python3 automation/seo_desc_kuerzen.py <ids.txt>
  python3 automation/seo_desc_kuerzen.py <ids.txt>
"""
import json, os, re, sys, time, urllib.request, urllib.error
SHOP = "au3j0y-hq.myshopify.com"; ZIEL = 155

try:  # 03.10.2026: Eimer-Etikette im gemeinsamen gql-Helfer (Regel «helfer-ohne-eimer»)
    from eimer_etikette import nachlauf as _nachlauf
except Exception:  # pragma: no cover
    def _nachlauf(d):
        return 0


def gql(q, v=None):
    with open("/tmp/cj_shop_token.txt") as f:
        tok = f.read().strip()
    lesen = q.lstrip().startswith("query")
    for i in range(6 if lesen else 1):
        r = urllib.request.Request(f"https://{SHOP}/admin/api/2026-01/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                   headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=90) as response:
                d = json.load(response)
            _nachlauf(d)
        except (urllib.error.URLError, TimeoutError) as exc:
            if (not lesen or i == 5 or
                    (isinstance(exc, urllib.error.HTTPError) and exc.code != 429 and exc.code < 500)):
                raise
        else:
            if not isinstance(d, dict):
                raise RuntimeError("Ungültige Shopify-Antwort")
            if not d.get("errors"):
                return d
            if not lesen or not all((e.get("extensions") or {}).get("code") == "THROTTLED" for e in d["errors"]):
                raise RuntimeError("GraphQL-Fehler")
            if i == 5:
                raise RuntimeError("Leselimit erreicht")
        time.sleep(3 + 3 * i)


def kuerzen(s):
    s = re.sub(r"\s+", " ", s or "").strip()
    if len(s) <= 160:
        return s
    # Vollständigen Text prüfen, damit ein Dezimalpunkt kein Satzende wird.
    grenze = max((m.end() for m in re.finditer(r"[.!?](?=\s|$)|\s[·–—|](?=\s)", s)
                  if 70 <= m.end() <= ZIEL), default=0)
    # Am vollständigen Text erkennen, ob die geplante Grenze in einer Codezeile liegt.
    cut = grenze or s.rfind(" ", 0, ZIEL)
    for angebot in re.finditer(r"(?i)(?<!\S)(?:jetzt\s+)?[–−-]?\d+\s*%\s+mit\s+code\s+\S+", s):
        if angebot.start() < cut < angebot.end():
            cut = angebot.start()
            break
    if cut < 70:
        return s
    kurz = s[:cut].rstrip(" ,;:·–—|-")
    if len(kurz) < 70 or re.search(r"(?i)\b(?:CHF|Code)$", kurz):
        return s
    return kurz if grenze == cut or kurz.endswith((".", "!", "?", "…")) else kurz + "…"


def lesen(pid):
    d = gql('query($id:ID!){shop{myshopifyDomain currencyCode primaryDomain{host}} product(id:$id){id status seo{title description}}}', {"id": pid})
    data = d.get("data") or {}
    shop = data.get("shop") or {}
    p = data.get("product") or {}
    seo = p.get("seo") or {}
    if (d.get("errors") or shop.get("myshopifyDomain") != SHOP or shop.get("currencyCode") != "CHF"
            or (shop.get("primaryDomain") or {}).get("host") != "luxestyle.ch"
            or p.get("id") != pid or p.get("status") != "ACTIVE"
            or not all(k in seo and (seo[k] is None or isinstance(seo[k], str)) for k in ("title", "description"))):
        raise RuntimeError(f"Shop oder SEO-Daten unklar für {pid}, Abbruch")
    return seo


def lauf(ids, dry):
    n_ok = n_skip = 0
    for pid in dict.fromkeys(ids):
        seo = lesen(pid)
        alt = seo["description"] or ""
        neu = kuerzen(alt)
        if len(alt) <= 160 or neu == alt or not 0 < len(neu) <= ZIEL:
            n_skip += 1
            continue
        if dry:
            n_ok += 1
            if n_ok <= 8:
                print(f"  {len(alt)}→{len(neu)} {neu!r}")
            continue
        ziel = {"title": seo["title"], "description": neu}
        if lesen(pid) != seo:
            raise RuntimeError(f"SEO-Daten für {pid} zwischenzeitlich geändert. Abbruch vor dem Schreiben.")
        try:
            u = gql('mutation($i:ProductUpdateInput!){productUpdate(product:$i){product{id seo{title description}} userErrors{message}}}', {"i": {"id": pid, "seo": ziel}})
            r = (u.get("data") or {}).get("productUpdate") or {}
            p = r.get("product") or {}
            if u.get("errors") or r.get("userErrors") != [] or p.get("id") != pid or p.get("seo") != ziel:
                raise RuntimeError("Unvollständige Schreibbestätigung")
            if lesen(pid) != ziel:
                raise RuntimeError("SEO-Felder weichen ab")
        except Exception as exc:
            raise RuntimeError(f"Schreibstatus unklar für {pid}. Vor jedem weiteren Lauf separat prüfen.") from exc
        n_ok += 1
        time.sleep(0.3)
    print(f"{'DRY' if dry else 'GESCHRIEBEN'}: {n_ok} gekürzt · {n_skip} übersprungen · 0 Fehler")


def selbsttest():
    t = []
    a = "Maxi-Kleid «Aria» · Langarm, tailliert mit Gürtel – jetzt bei LuxeStyle CH bestellen. Gratis-Versand ab CHF 50, 30 Tage Rückgabe, Kauf auf Rechnung mit Klarna und TWINT."
    k = kuerzen(a); t.append(("Satzgrenze: endet mit Punkt, ≤155", k.endswith("bestellen.") and len(k) <= 155))
    b = "Wort " * 40
    k = kuerzen(b); t.append(("Wortgrenze mit Ellipse, ≤155", k.endswith("Wort…") and len(k) <= 155))
    t.append(("kurze bleibt unverändert", kuerzen("Kurz und gut.") == "Kurz und gut."))
    t.append(("genau 160 bleibt", kuerzen("x" * 160) == "x" * 160))
    t.append(("None-sicher", kuerzen(None) == ""))
    t.append(("idempotent", kuerzen(kuerzen(a)) == kuerzen(a)))
    c = "Elegantes langes Abendkleid im Meerjungfrau-Schnitt mit High-Slit & Schleppe – für Gala, Hochzeit & Ball. Jetzt bei LuxeStyle CH: Gratis-Versand ab CHF 50 · 30 Tage Rückgabe."
    k = kuerzen(c); t.append(("Grenze «–» oder «.» spät gewählt (>70)", len(k) >= 70 and len(k) <= 155 and not k.endswith("…")))
    ok = True
    for n, cnd in t:
        print(("✓ " if cnd else "✗ ") + n); ok &= cnd
    print("SELBSTTEST", "BESTANDEN" if ok else "FEHLGESCHLAGEN"); sys.exit(0 if ok else 1)

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "--selbsttest": selbsttest()
    with open(a[0]) as quelle:
        ids = [zeile.strip() for zeile in quelle if zeile.strip()]
    lauf(ids, os.environ.get("DRY") == "1")
