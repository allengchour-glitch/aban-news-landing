#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gesperrt_entwurf_0712.py — E4: die drei gesperrten «Selbst gestalten»-Produkte (Dad-Cap, Bügeltransfer, Magnet) auf DRAFT + 301 auf /collections/selbst-gestalten (07.12.2026, Betreiber «entscheide alles selber»;
Entscheid 4 der Landeseiten-QA vom 03.12., Standard: «Entwurf mit 301 auf /collections/selbst-gestalten bis zur technischen Freigabe»).

BEFUND (Admin-API, 07.12.2026 ~22:55 UTC, frisch gelesen): alle drei Produkte stehen ACTIVE und tragen den Sperrkasten «Personalisierung derzeit nicht bestellbar» (`data-lspod-blocked`, `lx-v63-editor … mode=blocked`;
Grund laut Kasten: Druckdatenübergabe/Stickplatzierung/Produktion CH nicht bestätigt). Die serverseitige Sperre vom 11.11. (`dropship/sperre-verfuegbar-1111/`) ist NICHT mehr wirksam: alle 5 Varianten stehen auf
`availableForSale = true` und `inventoryPolicy = CONTINUE` — ein direkter Warenkorb-Link würde die Ware annehmen, obwohl die Seite «nicht bestellbar» sagt; das JSON-LD des Bügeltransfers meldet «InStock» (CHF 35.90).
Dazu die Sackgassen aus der QA: der Magnet steht auf Platz 6 von 18 in `/collections/selbst-gestalten`, der Bügeltransfer ist ChatGPT-Landeseite (5 Sitzungen/30 T), «30 Tage Rückgabe» neben dem Sperrkasten.
Kein Editor-Produkt: keines der drei trägt `lspod-designer` (pod_editor_qa.mjs erkennt Dad-Cap und Magnet ausdrücklich NICHT als Editor), die 15 geprüften Editor-Produkte bleiben unberührt.

WAS ES TUT (je Produkt, nur solange der Sperrkasten in der Beschreibung steht — fehlt er, ist das Produkt entsperrt und wird NICHT angefasst):
  1. Vorbedingungen am frischen Produkt: erwartete ID, Handle, Sperr-Marker, kein Editor (`lspod-designer`), Status ACTIVE.
  2. Sicherung (Status, Tags, Kanäle, Varianten-Kaufbarkeit, vorhandene Weiterleitungen) nach dropship/e4-gesperrt-0712/sicherung/ — exklusiv angelegt, wird nie überschrieben.
  3. ZUERST die Weiterleitung /products/<handle> → /collections/selbst-gestalten (solange das Produkt lebt, greift sie nicht; so gibt es nie eine 404-Lücke), DANN Status DRAFT. Eine gleiche Weiterleitung wird nicht
     doppelt angelegt, eine mit anderem Ziel nie überschrieben, andere Weiterleitungen nie angefasst. (Die Französische Adresse /fr/products/… folgt der deutschen Weiterleitung von selbst, gemessen am
     Beispiel adventskalender-geschenkbox-603200.)
  4. Rücklesen: Status per `nodes(ids:)`, Weiterleitung per `urlRedirects(query:"path:…")` mit EXAKTEM Pfad-/Ziel-Vergleich, Gegenprobe mit einem Pfad, den es nicht gibt (muss 0 liefern).
  Der Kanal-Zustand bleibt (ein DRAFT behält seine Kanäle; der Dad-Cap steht weiter nur im Onlineshop, Tag `editor-gesperrt-nicht-live` bleibt) — die täglichen Wächter `sperr_verfuegbar.mjs`/`dad_cap_kanaele.mjs` (PRUEFEN) lesen
  per Handle auch Entwürfe und bleiben unverändert grün.

  python3 automation/gesperrt_entwurf_0712.py                  # Trockenlauf: liest und zeigt den Plan
  SCHARF=1 python3 automation/gesperrt_entwurf_0712.py         # Sicherung, Weiterleitung, DRAFT, Rücklesen
  SCHARF=1 python3 automation/gesperrt_entwurf_0712.py --zurueck   # Status wie vorher (ACTIVE) und die EIGENEN Weiterleitungen löschen
  python3 automation/gesperrt_entwurf_0712.py --pruefen        # eine Zeile «GESPERRT-ENTWURF: …» (nur lesen; Exit 1, wenn ein gesperrtes Produkt wieder aktiv oder ohne Weiterleitung ist)
  python3 automation/gesperrt_entwurf_0712.py --selbsttest     # ohne Netz: Plan-Fälle, Nachbau-Shop mit Fehlereinspritzung

STAND (LIVE 07.12.2026, 23:36 UTC): alle drei auf DRAFT, drei Weiterleitungen (/products/<handle> → /collections/selbst-gestalten) angelegt und per `urlRedirects` zurückgelesen, Gegenprobe (Pfad, den es nicht gibt) 0.
Kundensicht (WebFetch): alle drei Adressen zeigen die Kollektionsseite «Selbst gestalten – personalisierte Geschenke Schweiz», `/fr/products/magnet-zum-selbstgestalten` die französische («Cadeaux à personnaliser …»);
`/products/buegeltransfer-selbst-gestalten.js` vorher Produkt-JSON mit `available: true`, nachher HTTP 404. «Selbst gestalten» listet aktiv 16 statt 18 Produkte (Magnet und Dad-Cap raus). pod_editor_qa.mjs vorher/nachher 15 (14 V6), 0 Befunde.
Wächter `sperr_verfuegbar.mjs` zählt einen Entwurf nicht mehr als kaufbar (siehe Nachtrag in dropship/sperre-verfuegbar-1111/README.md).

WICHTIG für die Freigabe der Gestaltung: ZUERST `SCHARF=1 … --zurueck` (Produkt wieder ACTIVE, Weiterleitung weg), DANN die Rücknahme aus dropship/sperre-verfuegbar-1111/README.md und der Editor-Rollout (das
Rollout-Werkzeug erwartet Status ACTIVE). Dateien: dropship/e4-gesperrt-0712/ (sicherung/, ledger.json). Umlenkung für Tests: E4_ORDNER=<Wegwerf-Ordner>.
"""
import contextlib
import datetime as dt
import io
import json
import os
import re
import shutil
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

ORDNER = os.environ.get("E4_ORDNER") or os.path.join(REPO, "dropship", "e4-gesperrt-0712")
NACH = "/collections/selbst-gestalten"
UNSINN_PFAD = "/products/zzz-gibt-es-nicht-0712"
# (Handle, erwartete Produkt-ID) — an der Live-Shop-Abfrage vom 07.12.2026 abgelesen; stimmt die ID nicht, wird nichts geschrieben.
PRODUKTE = (
    ("dad-cap-selbst-gestalten", "gid://shopify/Product/15422849188225"),
    ("buegeltransfer-selbst-gestalten", "gid://shopify/Product/15423895830913"),
    ("magnet-zum-selbstgestalten", "gid://shopify/Product/15427217195393"),
)
SPERR_MARKER = "data-lspod-blocked"
EDITOR_MARKER = "lspod-designer"

Q_PRODUKT = '''query($h:String!){ productByHandle(handle:$h){ id handle title status tags descriptionHtml
  variants(first:20){ nodes{ id sku availableForSale inventoryPolicy } }
  resourcePublicationsV2(first:30){ nodes{ isPublished publication{ id catalog{ title } } } } } }'''
Q_NODES = 'query($i:[ID!]!){ nodes(ids:$i){ ... on Product{ id handle status } } }'
Q_REDIR = 'query($q:String!){ urlRedirects(first:20, query:$q){ nodes{ id path target } } }'
M_REDIR = 'mutation($in:UrlRedirectInput!){ urlRedirectCreate(urlRedirect:$in){ urlRedirect{ id path target } userErrors{ field message } } }'
M_REDIR_WEG = 'mutation($id:ID!){ urlRedirectDelete(id:$id){ deletedUrlRedirectId userErrors{ field message } } }'
M_STATUS = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id status } userErrors{ field message } } }'


def api_standard():
    from kaufwille_zeile import gql
    return gql


def jetzt():
    return dt.datetime.now(dt.timezone.utc)


def pfad_von(handle):
    return f"/products/{handle}"


def redirects_fuer(api, handle):
    """Weiterleitungen mit EXAKT diesem Pfad (die Suche ist ein Filter, kein Vergleich: der Pfad wird danach nochmals exakt verglichen)."""
    p = pfad_von(handle)
    return [r for r in (api(Q_REDIR, {"q": f"path:{p}"}) or {}).get("urlRedirects", {}).get("nodes", []) if r.get("path") == p]


def lesen(api, handle):
    return (api(Q_PRODUKT, {"h": handle}) or {}).get("productByHandle")


def plan(p, erwartete_id, redirects, zurueck=False):
    """Rein (ohne Netz): Liste der Schritte für ein Produkt.  p = productByHandle-Antwort oder None; redirects = Weiterleitungen mit EXAKT dem Pfad des Produkts.
    → (schritte, skip)  skip = Grund, warum das Produkt nicht angefasst wird (dann schritte == [])."""
    if not p:
        return [], "Produkt nicht gefunden"
    if p.get("id") != erwartete_id:
        return [], f"ID weicht ab ({p.get('id')} ≠ {erwartete_id}) — nichts schreiben"
    pfad = pfad_von(p["handle"])
    gleich = [r for r in redirects if r["path"] == pfad and r["target"] == NACH]
    fremd = [r for r in redirects if r["path"] == pfad and r["target"] != NACH]
    if zurueck:
        schritte = []
        if p["status"] != "ACTIVE":
            schritte.append("ACTIVE setzen")
        schritte += [f"Weiterleitung löschen ({r['id']})" for r in gleich]
        return (schritte or ["schon zurückgesetzt — nichts tun"]), None
    beschr = p.get("descriptionHtml") or ""
    if EDITOR_MARKER in beschr:
        return [], "trägt den Editor (lspod-designer) — gehört nicht in den Entwurf"
    if SPERR_MARKER not in beschr:
        return [], "Sperrkasten fehlt — das Produkt ist entsperrt, nicht anfassen"
    schritte = []
    if fremd:
        schritte.append(f"⚠️ Weiterleitung mit anderem Ziel ({fremd[0]['target']}) vorhanden — nicht überschrieben")
    elif gleich:
        schritte.append("Weiterleitung vorhanden (gleiches Ziel) — nicht doppelt anlegen")
    else:
        schritte.append(f"Weiterleitung {pfad} → {NACH} anlegen")
    schritte.append("schon DRAFT" if p["status"] == "DRAFT" else "DRAFT setzen")
    return schritte, None


def fehler_text(r, feld):
    return ((r or {}).get(feld) or {}).get("userErrors") or []


def _json_lesen(pfad, standard):
    try:
        with open(pfad, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return standard


def _json_schreiben(pfad, obj, exklusiv=False):
    """Atomar (erst .teil, dann os.replace). exklusiv=True überschreibt nie (FileExistsError)."""
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    if exklusiv and os.path.exists(pfad):
        raise FileExistsError(pfad)
    tmp = pfad + ".teil"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, pfad)


def freier_pfad(pfad):
    """Hängt -2, -3 … an, wenn die Datei schon existiert: eine Sicherung wird nie überschrieben, auch nicht bei zwei Läufen in derselben Sekunde."""
    wurzel, endung = os.path.splitext(pfad)
    kandidat, i = pfad, 1
    while os.path.exists(kandidat):
        i += 1
        kandidat = f"{wurzel}-{i}{endung}"
    return kandidat


def zustand(api, handle, erwartete_id):
    """Alles, was Plan und Sicherung brauchen: frisches Produkt + exakte Weiterleitungen."""
    p = lesen(api, handle)
    return p, redirects_fuer(api, handle)


def sicherung_eintrag(p, redirects):
    return {
        "id": p["id"], "handle": p["handle"], "titel": p["title"], "status_vorher": p["status"], "tags_vorher": list(p.get("tags") or []),
        "kanaele_vorher": [{"id": n["publication"]["id"], "titel": (n["publication"].get("catalog") or {}).get("title", "")}
                           for n in (p.get("resourcePublicationsV2") or {}).get("nodes", []) if n.get("isPublished")],
        "varianten_vorher": [{"id": v["id"], "sku": v.get("sku"), "kaufbar": v.get("availableForSale"), "policy": v.get("inventoryPolicy")} for v in (p.get("variants") or {}).get("nodes", [])],
        "weiterleitungen_vorher": [{"id": r["id"], "path": r["path"], "target": r["target"]} for r in redirects],
    }


def ausfuehren(api, ordner=None, log=print, pause=0.3):
    """SCHARF. → (rc, [handles geschrieben]). Nichts wird geschrieben, wenn ein Produkt die Vorbedingungen verletzt (ID/Editor) — ein entsperrtes Produkt wird nur übersprungen."""
    ordner = ordner or ORDNER
    zustaende = {}
    for h, pid in PRODUKTE:
        p, red = zustand(api, h, pid)
        schritte, skip = plan(p, pid, red)
        if skip and ("ID weicht ab" in skip or "Editor" in skip or "nicht gefunden" in skip):
            log(f"⛔ ABBRUCH {h}: {skip}")
            return 3, []
        zustaende[h] = (p, red, schritte, skip)
    stempel = jetzt().strftime("%Y%m%dT%H%M%SZ")
    sich = freier_pfad(os.path.join(ordner, "sicherung", f"{stempel}-vorher.json"))
    _json_schreiben(sich, {"zeit": jetzt().isoformat(), "nach": NACH, "produkte": [sicherung_eintrag(p, red) for (p, red, _, skip) in zustaende.values() if p]}, exklusiv=True)
    log(f"  Sicherung: {os.path.relpath(sich, REPO) if sich.startswith(REPO) else sich}")
    ledger_pfad = os.path.join(ordner, "ledger.json")
    ledger = _json_lesen(ledger_pfad, {})
    rc, geschrieben = 0, []
    for h, pid in PRODUKTE:
        p, red, schritte, skip = zustaende[h]
        if skip:
            log(f"  {h}: übersprungen — {skip}")
            continue
        eintrag = ledger.get(pid, {"handle": h, "status_vorher": p["status"], "redirect_id": None, "redirect_war_da": bool([r for r in red if r["target"] == NACH]), "zeit": jetzt().isoformat()})
        if any(s.startswith("Weiterleitung /products/") for s in schritte):
            r = api(M_REDIR, {"in": {"path": pfad_von(h), "target": NACH}})
            e = fehler_text(r, "urlRedirectCreate")
            if e:
                log(f"  FEHLER Weiterleitung {h}: {e} — Produkt bleibt ACTIVE (kein Entwurf ohne Weiterleitung)")
                rc = 2
                continue
            eintrag["redirect_id"] = r["urlRedirectCreate"]["urlRedirect"]["id"]
            eintrag["redirect_war_da"] = False
        if "DRAFT setzen" in schritte:
            e = fehler_text(api(M_STATUS, {"p": {"id": pid, "status": "DRAFT"}}), "productUpdate")
            if e:
                log(f"  FEHLER Status {h}: {e} — die Weiterleitung steht (greift erst, wenn das Produkt nicht mehr lebt)")
                rc = 2
                ledger[pid] = eintrag
                continue
        ledger[pid] = eintrag
        geschrieben.append(h)
        log(f"  {h}: " + " · ".join(schritte))
        time.sleep(pause)
    _json_schreiben(ledger_pfad, ledger)
    return rc, geschrieben


def pruefen_ergebnis(api, handles=None):
    """Messung mit Gegenprobe. → dict je Handle {status, weiterleitung_ok} + 'unsinn' (Anzahl Weiterleitungen für einen Pfad, den es nicht gibt, muss 0 sein)."""
    aus = {}
    for h, pid in PRODUKTE:
        if handles and h not in handles:
            continue
        p = lesen(api, h)
        red = redirects_fuer(api, h)
        aus[h] = {"status": (p or {}).get("status"), "id_ok": bool(p) and p.get("id") == pid,
                  "weiterleitung_ok": any(r["target"] == NACH for r in red), "weiterleitungen": [(r["path"], r["target"]) for r in red], "weiterleitung_ids": [r["id"] for r in red]}
    aus["unsinn"] = len([r for r in (api(Q_REDIR, {"q": f"path:{UNSINN_PFAD}"}) or {}).get("urlRedirects", {}).get("nodes", []) if r.get("path") == UNSINN_PFAD])
    return aus


def zurueck(api, scharf=False, ordner=None, log=print, pause=0.3):
    """Status wie vorher, die EIGENEN Weiterleitungen (aus ledger.json) löschen; vorgefundene fremde bleiben."""
    ordner = ordner or ORDNER
    ledger = _json_lesen(os.path.join(ordner, "ledger.json"), {})
    if not ledger:
        log("Rückweg: kein ledger.json (oder leer) — nichts zu tun.")
        return 0, []
    rc, fertig = 0, []
    for h, pid in PRODUKTE:
        alt = ledger.get(pid)
        if not alt:
            continue
        p = lesen(api, h)
        red = redirects_fuer(api, h)
        schritte, _ = plan(p, pid, red, zurueck=True)
        meins = [r for r in red if r["target"] == NACH and r["id"] == alt.get("redirect_id")]
        schritte = [s for s in schritte if not s.startswith("Weiterleitung löschen")] + [f"Weiterleitung löschen ({r['id']})" for r in meins]
        if not [s for s in schritte if not s.startswith("schon zurückgesetzt")]:
            schritte = ["schon zurückgesetzt — nichts tun"]
        log(f"  {h}: " + " · ".join(schritte) + ("" if scharf else "  (TROCKEN)"))
        if not scharf or schritte == ["schon zurückgesetzt — nichts tun"]:
            continue
        if "ACTIVE setzen" in schritte:
            e = fehler_text(api(M_STATUS, {"p": {"id": pid, "status": alt.get("status_vorher", "ACTIVE")}}), "productUpdate")
            if e:
                log(f"  FEHLER Status {h}: {e}")
                rc = 2
                continue
        for r in meins:
            e = fehler_text(api(M_REDIR_WEG, {"id": r["id"]}), "urlRedirectDelete")
            if e:
                log(f"  FEHLER Weiterleitung löschen {h}: {e}")
                rc = 2
        fertig.append(h)
        time.sleep(pause)
    if scharf and fertig:
        m = pruefen_ergebnis(api, fertig)
        pids = dict(PRODUKTE)
        ok = all(m[h]["status"] == ledger[pids[h]].get("status_vorher", "ACTIVE") and ledger[pids[h]].get("redirect_id") not in m[h]["weiterleitung_ids"] for h in fertig)
        log(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN ABWEICHEND ") + ", ".join(f"{h}: {m[h]['status']}, Weiterleitungen {m[h]['weiterleitungen']}" for h in fertig))
        rc = rc or (0 if ok else 2)
    return rc, fertig


# ── Selbsttest ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
class Nachbau:
    """Mini-Shop: Produkte + Weiterleitungen im Speicher. fehler = {'urlRedirectCreate': {1}, 'productUpdate': {2}} → der n-te Aufruf liefert userErrors."""

    def __init__(self, produkte, redirects=None, fehler=None):
        self.p = {x["id"]: dict(x) for x in produkte}
        self.r = {x["id"]: dict(x) for x in (redirects or [])}
        self.fehler = fehler or {}
        self.zaehler = {}
        self.protokoll = []
        self._nr = 100

    def _fehl(self, name):
        self.zaehler[name] = self.zaehler.get(name, 0) + 1
        return self.zaehler[name] in self.fehler.get(name, set())

    def __call__(self, q, v=None):
        v = v or {}
        if "productByHandle" in q:
            x = next((y for y in self.p.values() if y["handle"] == v["h"]), None)
            if not x:
                return {"productByHandle": None}
            x = dict(x)
            x["variants"] = {"nodes": [{"id": "gid://v/1", "sku": "S", "availableForSale": True, "inventoryPolicy": "CONTINUE"}]}
            x["resourcePublicationsV2"] = {"nodes": [{"isPublished": True, "publication": {"id": "gid://pub/1", "catalog": {"title": "Channel Catalog 1 for Online Store"}}}]}
            return {"productByHandle": x}
        if "urlRedirects" in q:
            m = re.search(r"path:(\S+)", v["q"])
            return {"urlRedirects": {"nodes": [dict(r) for r in self.r.values() if not m or r["path"] == m.group(1)]}}
        if "urlRedirectCreate" in q:
            self.protokoll.append(("urlRedirectCreate", v["in"]["path"]))
            if self._fehl("urlRedirectCreate"):
                return {"urlRedirectCreate": {"urlRedirect": None, "userErrors": [{"field": "path", "message": "Fehler eingespritzt"}]}}
            self._nr += 1
            rid = f"gid://shopify/UrlRedirect/{self._nr}"
            self.r[rid] = {"id": rid, "path": v["in"]["path"], "target": v["in"]["target"]}
            return {"urlRedirectCreate": {"urlRedirect": dict(self.r[rid]), "userErrors": []}}
        if "urlRedirectDelete" in q:
            self.protokoll.append(("urlRedirectDelete", v["id"]))
            if self._fehl("urlRedirectDelete"):
                return {"urlRedirectDelete": {"deletedUrlRedirectId": None, "userErrors": [{"field": "id", "message": "Fehler eingespritzt"}]}}
            self.r.pop(v["id"], None)
            return {"urlRedirectDelete": {"deletedUrlRedirectId": v["id"], "userErrors": []}}
        if "productUpdate" in q:
            self.protokoll.append(("productUpdate", v["p"]["id"], v["p"]["status"]))
            if self._fehl("productUpdate"):
                return {"productUpdate": {"product": None, "userErrors": [{"field": "status", "message": "Fehler eingespritzt"}]}}
            self.p[v["p"]["id"]]["status"] = v["p"]["status"]
            return {"productUpdate": {"product": {"id": v["p"]["id"], "status": v["p"]["status"]}, "userErrors": []}}
        raise AssertionError("Nachbau: unbekannte Abfrage " + q[:60])


def _prod(handle, pid, status="ACTIVE", beschr='<div data-lspod-blocked>gesperrt</div>'):
    return {"id": pid, "handle": handle, "title": handle, "status": status, "tags": ["x"], "descriptionHtml": beschr}


def selbsttest():
    fehler, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append(f"{name}: {str(ist)[:120]!r} ≠ {str(soll)[:120]!r}")

    h, pid = PRODUKTE[2]
    ok = _prod(h, pid)
    # Plan-Fälle
    gleich("Plan frisch: Weiterleitung + DRAFT", plan(ok, pid, []), ([f"Weiterleitung {pfad_von(h)} → {NACH} anlegen", "DRAFT setzen"], None))
    gleich("Plan: gleiche Weiterleitung nicht doppelt", plan(ok, pid, [{"id": "r1", "path": pfad_von(h), "target": NACH}])[0], ["Weiterleitung vorhanden (gleiches Ziel) — nicht doppelt anlegen", "DRAFT setzen"])
    gleich("Plan: fremdes Ziel wird nicht überschrieben", plan(ok, pid, [{"id": "r2", "path": pfad_von(h), "target": "/collections/anderes"}])[0][0].startswith("⚠️ Weiterleitung mit anderem Ziel"), True)
    gleich("Plan: schon DRAFT → nur Weiterleitung", plan(_prod(h, pid, "DRAFT"), pid, [])[0], [f"Weiterleitung {pfad_von(h)} → {NACH} anlegen", "schon DRAFT"])
    gleich("Plan: entsperrt (kein Marker) → nicht anfassen", plan(_prod(h, pid, beschr="<p>frei</p>"), pid, [])[1], "Sperrkasten fehlt — das Produkt ist entsperrt, nicht anfassen")
    gleich("Plan: Editor im Text → nicht anfassen", "Editor" in (plan(_prod(h, pid, beschr='<div class="lspod-designer"></div><div data-lspod-blocked></div>'), pid, [])[1] or ""), True)
    gleich("Plan: falsche ID → nichts schreiben", "ID weicht ab" in (plan(_prod(h, "gid://shopify/Product/1"), pid, [])[1] or ""), True)
    gleich("Plan: Produkt fehlt", plan(None, pid, [])[1], "Produkt nicht gefunden")
    gleich("Plan zurück: ACTIVE + eigene Weiterleitung löschen", plan(_prod(h, pid, "DRAFT"), pid, [{"id": "r1", "path": pfad_von(h), "target": NACH}], zurueck=True)[0], ["ACTIVE setzen", "Weiterleitung löschen (r1)"])
    gleich("Plan zurück: fremde Weiterleitung bleibt", plan(_prod(h, pid, "DRAFT"), pid, [{"id": "r2", "path": pfad_von(h), "target": "/x"}], zurueck=True)[0], ["ACTIVE setzen"])
    gleich("Ziel und Handles", (NACH, [x[0] for x in PRODUKTE]), ("/collections/selbst-gestalten", ["dad-cap-selbst-gestalten", "buegeltransfer-selbst-gestalten", "magnet-zum-selbstgestalten"]))
    # Nachbau-Shop, hermetisch
    echt_vorher = sorted(os.listdir(ORDNER)) if os.path.isdir(ORDNER) else None
    tmps = []
    try:
        def neu(**kw):
            t = tempfile.mkdtemp(prefix="e4test-")
            tmps.append(t)
            return Nachbau([_prod(a, b) for a, b in PRODUKTE], **kw), t
        shop, t = neu()
        rc, fertig = ausfuehren(shop, ordner=t, log=lambda *a: None, pause=0)
        gleich("scharf: rc 0, 3 geschrieben", (rc, len(fertig)), (0, 3))
        gleich("alle DRAFT, 3 Weiterleitungen auf die Kollektion", (all(x["status"] == "DRAFT" for x in shop.p.values()), sorted((r["path"], r["target"]) for r in shop.r.values())),
               (True, sorted((pfad_von(a), NACH) for a, _ in PRODUKTE)))
        gleich("Reihenfolge je Produkt: ZUERST Weiterleitung, DANN Status", [x[0] for x in shop.protokoll[:2]], ["urlRedirectCreate", "productUpdate"])
        m = pruefen_ergebnis(shop)
        gleich("Messung: alle DRAFT + Weiterleitung, Gegenprobe 0", ([m[a]["status"] for a, _ in PRODUKTE], [m[a]["weiterleitung_ok"] for a, _ in PRODUKTE], m["unsinn"]), (["DRAFT"] * 3, [True] * 3, 0))
        sj = json.load(open(os.path.join(t, "sicherung", os.listdir(os.path.join(t, "sicherung"))[0]), encoding="utf-8"))
        gleich("Sicherung: Status vorher, Kanäle, Varianten-Kaufbarkeit", (sj["produkte"][0]["status_vorher"], len(sj["produkte"][0]["kanaele_vorher"]), sj["produkte"][0]["varianten_vorher"][0]["kaufbar"]), ("ACTIVE", 1, True))
        n_vorher = len(shop.r)
        # zweiter scharfer Lauf auf bereits erledigtem Stand: keine doppelte Weiterleitung, zweite Sicherung statt Überschreiben
        rc2, f2 = ausfuehren(shop, ordner=t, log=lambda *a: None, pause=0)
        gleich("zweiter Lauf: rc 0, keine zweite Weiterleitung, zwei Sicherungen nebeneinander", (rc2, len(shop.r), len(os.listdir(os.path.join(t, "sicherung")))), (0, n_vorher, 2))
        gleich("zweiter Lauf lässt das Ledger (Status vorher ACTIVE, eigene Weiterleitung) unverändert", (json.load(open(os.path.join(t, "ledger.json")))[PRODUKTE[0][1]]["status_vorher"],
               json.load(open(os.path.join(t, "ledger.json")))[PRODUKTE[0][1]]["redirect_war_da"]), ("ACTIVE", False))
        # Rückweg
        rc3, f3 = zurueck(shop, scharf=True, ordner=t, log=lambda *a: None, pause=0)
        gleich("Rückweg: rc 0, 3 zurück, ACTIVE, keine Weiterleitung mehr", (rc3, len(f3), all(x["status"] == "ACTIVE" for x in shop.p.values()), len(shop.r)), (0, 3, True, 0))
        gleich("Rückweg zweiter Lauf: nichts mehr", zurueck(shop, scharf=True, ordner=t, log=lambda *a: None, pause=0)[1], [])
        # Fehler beim Anlegen der Weiterleitung: Produkt bleibt ACTIVE (kein Entwurf ohne Weiterleitung)
        shop2, t2 = neu(fehler={"urlRedirectCreate": {2}})
        rc4, f4 = ausfuehren(shop2, ordner=t2, log=lambda *a: None, pause=0)
        gleich("Fehler bei der 2. Weiterleitung: rc 2, dieses Produkt bleibt ACTIVE, die anderen sind DRAFT",
               (rc4, shop2.p[PRODUKTE[1][1]]["status"], shop2.p[PRODUKTE[0][1]]["status"], shop2.p[PRODUKTE[2][1]]["status"]), (2, "ACTIVE", "DRAFT", "DRAFT"))
        # Fehler beim Status: Weiterleitung steht, Produkt ACTIVE, rc 2
        shop3, t3 = neu(fehler={"productUpdate": {1}})
        rc5, f5 = ausfuehren(shop3, ordner=t3, log=lambda *a: None, pause=0)
        gleich("Fehler beim Status: rc 2, erstes Produkt ACTIVE mit Weiterleitung", (rc5, shop3.p[PRODUKTE[0][1]]["status"], any(r["path"] == pfad_von(PRODUKTE[0][0]) for r in shop3.r.values())), (2, "ACTIVE", True))
        # Vorgefundene gleiche Weiterleitung: nicht doppelt, beim Rückweg NICHT gelöscht (war nicht unsere)
        vorh = [{"id": "gid://shopify/UrlRedirect/7", "path": pfad_von(PRODUKTE[0][0]), "target": NACH}]
        shop4, t4 = neu(redirects=vorh)
        rc6, f6 = ausfuehren(shop4, ordner=t4, log=lambda *a: None, pause=0)
        gleich("vorhandene gleiche Weiterleitung: nicht doppelt (3 Weiterleitungen, nicht 4)", len(shop4.r), 3)
        rc7, f7 = zurueck(shop4, scharf=True, ordner=t4, log=lambda *a: None, pause=0)
        gleich("Rückweg lässt die vorgefundene Weiterleitung stehen (2 eigene gelöscht, 1 bleibt)", (sorted(r["id"] for r in shop4.r.values()), rc7), (["gid://shopify/UrlRedirect/7"], 0))
        # Fremde Weiterleitung mit anderem Ziel: nicht überschrieben
        fremd = [{"id": "gid://shopify/UrlRedirect/8", "path": pfad_von(PRODUKTE[1][0]), "target": "/collections/anderes"}]
        shop5, t5 = neu(redirects=fremd)
        ausfuehren(shop5, ordner=t5, log=lambda *a: None, pause=0)
        gleich("fremde Weiterleitung unverändert", shop5.r["gid://shopify/UrlRedirect/8"]["target"], "/collections/anderes")
        # Editor-Produkt unter den dreien: Abbruch OHNE jeden Schreibvorgang
        eds = [_prod(*PRODUKTE[0]), _prod(PRODUKTE[1][0], PRODUKTE[1][1], beschr='<div class="lspod-designer"></div><div data-lspod-blocked></div>'), _prod(*PRODUKTE[2])]
        shop6 = Nachbau(eds)
        t6 = tempfile.mkdtemp(prefix="e4test-")
        tmps.append(t6)
        rc8, f8 = ausfuehren(shop6, ordner=t6, log=lambda *a: None, pause=0)
        gleich("Editor-Produkt: Exit 3, nichts geschrieben", (rc8, shop6.protokoll, len(shop6.r), os.path.exists(os.path.join(t6, "sicherung"))), (3, [], 0, False))
        # Entsperrtes Produkt wird übersprungen, die anderen laufen
        ents = [_prod(*PRODUKTE[0]), _prod(PRODUKTE[1][0], PRODUKTE[1][1], beschr="<p>frei</p>"), _prod(*PRODUKTE[2])]
        shop7 = Nachbau(ents)
        t7 = tempfile.mkdtemp(prefix="e4test-")
        tmps.append(t7)
        rc9, f9 = ausfuehren(shop7, ordner=t7, log=lambda *a: None, pause=0)
        gleich("entsperrtes Produkt bleibt ACTIVE, die anderen zwei DRAFT", (rc9, shop7.p[PRODUKTE[1][1]]["status"], f9), (0, "ACTIVE", [PRODUKTE[0][0], PRODUKTE[2][0]]))
        # Messgerät-Gegenprobe: ein Pfad ohne Weiterleitung liefert 0
        gleich("Gegenprobe Unsinn-Pfad = 0", pruefen_ergebnis(Nachbau([_prod(a, b) for a, b in PRODUKTE]))["unsinn"], 0)
    finally:
        for d in tmps:
            shutil.rmtree(d, ignore_errors=True)
    echt_nachher = sorted(os.listdir(ORDNER)) if os.path.isdir(ORDNER) else None
    gleich("Hermetik: der echte Ordner dropship/e4-gesperrt-0712 wurde vom Test nicht verändert", echt_nachher, echt_vorher)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(fehler) if fehler else f"OK ({n[0]} Prüfungen)"))
    return 1 if fehler else 0


# ── Hauptprogramm ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    api = api_standard()
    scharf = os.environ.get("SCHARF") == "1"
    if "--zurueck" in argv:
        rc, _ = zurueck(api, scharf=scharf)
        if not scharf:
            print("TROCKEN — SCHARF=1 schreibt")
        return rc
    if "--pruefen" in argv:
        m = pruefen_ergebnis(api)
        schlecht = [h for h, _ in PRODUKTE if m[h]["status"] == "ACTIVE" or not m[h]["id_ok"] or not m[h]["weiterleitung_ok"]]
        # entsperrte Produkte sind kein Befund: wer wieder aktiv ist UND keinen Sperr-Marker mehr trägt, wurde absichtlich freigegeben
        frei = []
        for h in list(schlecht):
            p = lesen(api, h)
            if p and p["status"] == "ACTIVE" and SPERR_MARKER not in (p.get("descriptionHtml") or ""):
                frei.append(h)
                schlecht.remove(h)
        print("GESPERRT-ENTWURF: " + ("alle 3 gesperrten Selbst-gestalten-Produkte stehen als Entwurf und leiten auf /collections/selbst-gestalten" if not schlecht and not frei else
              (f"{len(schlecht)} Abweichung(en): " + ", ".join(schlecht) if schlecht else "") + (f" · freigegeben (Sperrkasten weg): {', '.join(frei)}" if frei else "")))
        return 1 if schlecht else 0
    zu = {}
    for h, pid in PRODUKTE:
        p, red = zustand(api, h, pid)
        schritte, skip = plan(p, pid, red)
        zu[h] = (p, red, schritte, skip)
        print(f"{h}: " + (f"übersprungen — {skip}" if skip else " · ".join(schritte)))
        if p:
            print(f"    Status {p['status']} · Kanäle {len([x for x in (p.get('resourcePublicationsV2') or {}).get('nodes', []) if x.get('isPublished')])} · Varianten kaufbar "
                  f"{[v['availableForSale'] for v in (p.get('variants') or {}).get('nodes', [])]} · Policy {[v['inventoryPolicy'] for v in (p.get('variants') or {}).get('nodes', [])]} · Weiterleitungen {[(r['path'], r['target']) for r in red]}")
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt (Sicherung → Weiterleitung → DRAFT → Rücklesen)")
        return 0
    rc, geschrieben = ausfuehren(api)
    m = pruefen_ergebnis(api)
    for h, pid in PRODUKTE:
        z = zu[h]
        if z[3]:
            continue
        soll_ok = m[h]["status"] == "DRAFT" and m[h]["weiterleitung_ok"] and m[h]["id_ok"]
        print(f"RÜCKGELESEN {'✓' if soll_ok else '⚠️'} {h}: {m[h]['status']}, Weiterleitungen {m[h]['weiterleitungen']}")
        if not soll_ok:
            rc = rc or 2
    print(f"Gegenprobe (Pfad, den es nicht gibt): {m['unsinn']} Weiterleitungen {'✓' if m['unsinn'] == 0 else '⚠️'}")
    return rc if m["unsinn"] == 0 else (rc or 2)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
