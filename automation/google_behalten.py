#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""google_behalten.py — das Tag `google-behalten` für das Google-Schaufenster (04.12.2026).

ANLASS (Betreiber «weiter machen und kunde holen», 04.12.2026): Das Google-Schaufenster (Actions «gmc-schaufenster», nur auf main) wählt jede Nacht
Produkte vom Kanal «Google & YouTube» ab, damit die Merchant-Quote (150 000 Varianten) hält. Seine Rangfolge kannte weder Besuche noch Anlässe.
GEMESSEN 04.12.2026: 221 Produkte mit Besuchern aus Google (120 Tage, nur Menschen), 202 aktiv, 93 davon NICHT mehr auf dem Kanal (1 548 Varianten).
Die neue Stufe «Nachfrage/Anlass» im Schaufenster (PR #3331, `automation/lib/gmc_schaufenster.mjs`) liest zwei Tags: `nachfrage-liebling`
(setzt `nachfrage_liebling.py`) und `google-behalten` (setzt DIESES Skript). Ohne den PR sind die Tags wirkungslos.

WAS DIESES SKRIPT TUT (nur Tags, nur `tagsAdd`/`tagsRemove`, nie `productUpdate(tags:)`):
  Quelle 1  «Google-Besuch»: Produkte, deren Seite in den letzten TAGE (120) Tagen mindestens MIN_SITZ (1) echte Sitzung über Google hatte
            (utm_campaign = sag_organic = Gratis-Einträge, oder Google-Suche ohne utm; dieselben zwei Abfragen wie `google_nachfrage_wache.py`).
            Tags: `google-behalten` + `gb-google`.
  Quelle 2  «Anlass»: dropship/google_anlaesse.json — je Anlass ein Datumsfenster und Kollektionen; liegt heute im Fenster, tragen die Mitglieder
            (höchstens `max`, in der Reihenfolge der Kollektion) `google-behalten` + `gb-anlass-<id>`. Datei fehlt = keine Anlässe.
  Das Tag `google-behalten` gilt, solange mindestens ein Begründungs-Tag (`gb-…`) am Produkt steht; fällt der Grund weg, geht erst das
  Begründungs-Tag, und mit dem letzten auch `google-behalten`. Ein Tag `google-behalten` OHNE Begründungs-Tag setzt ein Mensch: das fasst
  das Skript nie an; wer es von Hand setzt UND das Skript gleichzeitig Gründe führen soll, setzt zusätzlich `gb-manuell` (dann bleibt
  `google-behalten`, auch wenn alle Gründe des Skripts fallen). Die 120 Tage sind die Hysterese (kein Flackern an der Schwelle).
  Nie getaggt wird: ein Produkt, das nicht ACTIVE ist, und eines, bei dem eine Titel-Hausregel greift (`google_kanal_luecke.grund`:
  Kostüm/Cosplay, Tabak, Klinge/Waffe, Heil-Schmuck, Sperr- und Risiko-Tags). Das Schaufenster kennt diese Titel-Regeln nicht, nur Tags.

SICHERUNGEN (alle fail-closed, nichts wird geschrieben, Meldung «ABBRUCH …»; FORCE=1 hebt die Mengen-Sicherungen bewusst auf):
  * Quelle 1 liefert weniger als QUELLE_MIN (20) Produkte → Abbruch (ein Lesefehler sähe sonst wie «keine Nachfrage mehr» aus und räumte alles ab)
  * mehr als MAX_ADD (400) neue Tags in einem Lauf · mehr als die Hälfte der eigenen Tags entfernen (ab 30) → Abbruch
  * Eimer-Etikette (`eimer_etikette.nachlauf`) nach jeder Antwort

BEDIENUNG
  python3 automation/google_behalten.py              # scharf (Aufseher, täglich)
  DRY=1 python3 automation/google_behalten.py        # Trockenlauf: nur Bericht, nichts geschrieben
  python3 automation/google_behalten.py --selbsttest # reine Funktionen (kein Netz)
Bericht: dropship/GOOGLE-BEHALTEN.md · Schluss: eine Zeile «FERTIG google_behalten: …» (die Aufseher-Schleife zählt sie als Tagesvollzug).
Wirkung: erst nach dem Merge von PR #3331 UND einem Handstart «aufnehmen» im Workflow «Google-Schaufenster» (Doku dropship/GMC-SCHAUFENSTER-2810.md auf main).
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

SHOP = "au3j0y-hq.myshopify.com"
GOOGLE = "gid://shopify/Publication/302872297857"
TAG = "google-behalten"
TAG_GOOGLE = "gb-google"
TAG_ANLASS = "gb-anlass-"
MANUELL = "gb-manuell"      # von Hand gesetzt: `google-behalten` bleibt, auch wenn alle Gründe des Skripts fallen
TAGE = int(os.environ.get("TAGE", "120"))
MIN_SITZ = int(os.environ.get("MIN_SITZ", "1"))
QUELLE_MIN = int(os.environ.get("QUELLE_MIN", "20"))
MAX_ADD = int(os.environ.get("MAX_ADD", "400"))
MAX_WEG_ANTEIL = 0.5
MAX_WEG_AB = 30
ANLASS_MAX_STANDARD = 400
ANLAESSE = os.environ.get("ANLAESSE") or os.path.join(REPO, "dropship", "google_anlaesse.json")
BERICHT = os.environ.get("BERICHT") or os.path.join(REPO, "dropship", "GOOGLE-BEHALTEN.md")
DRY = os.environ.get("DRY") == "1"
FORCE = os.environ.get("FORCE") == "1"
OHNE_PR = os.environ.get("OHNE_PR") == "1"      # schreibt auch, wenn die Schaufenster-Regel noch nicht auf main steht (nur bewusst)
STAND = os.environ.get("STAND") or os.path.join(REPO, "dropship", "_google_behalten_stand.json")
HANDLE_RE = re.compile(r"^[a-z0-9][a-z0-9_.\-]*$")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9\-]{1,29}$")
GID_RE = re.compile(r"^gid://shopify/Product/\d+$")


# --------------------------------------------------------------------------------------------------------------------
# Reine Funktionen (ohne Netz; --selbsttest und google_behalten_test.py prüfen sie)
# --------------------------------------------------------------------------------------------------------------------
def handle_aus_pfad(pfad):
    """«/products/<h>», «/fr/products/<h>?utm=…» → Handle (klein, entkodiert) oder None."""
    p = str(pfad or "")
    if "/products/" not in p:
        return None
    rest = p.split("/products/", 1)[1].split("?", 1)[0].split("#", 1)[0].strip("/")
    if not rest or "/" in rest:
        return None
    try:
        h = urllib.parse.unquote(rest).lower()
    except Exception:  # noqa: BLE001
        return None
    return h if HANDLE_RE.match(h) else None


def besuche_summieren(quellen, min_sitz=1):
    """quellen: Liste von Zeilenlisten [{landing_page_path, sessions}] → {handle: Sitzungen}, nur ab min_sitz."""
    summe = {}
    for zeilen in quellen:
        for z in zeilen or []:
            h = handle_aus_pfad(z.get("landing_page_path"))
            if not h:
                continue
            try:
                n = int(float(z.get("sessions") or 0))
            except (TypeError, ValueError):
                n = 0
            summe[h] = summe.get(h, 0) + n
    return {h: n for h, n in summe.items() if n >= min_sitz}


def ist_begruendung(tag):
    t = str(tag)
    return t == TAG_GOOGLE or (t.startswith(TAG_ANLASS) and ID_RE.match(t[len(TAG_ANLASS):]) is not None)


def anlass_gueltig(a):
    """Ein Eintrag aus google_anlaesse.json: (ok, Meldung). Pflicht: id, von, bis (ISO-Daten), kollektionen (Handles)."""
    if not isinstance(a, dict):
        return False, "kein Objekt"
    if not ID_RE.match(str(a.get("id", ""))):
        return False, f"id «{a.get('id')}» unzulässig (a-z, 0-9, Bindestrich, 2–30 Zeichen)"
    try:
        von = dt.date.fromisoformat(str(a.get("von")))
        bis = dt.date.fromisoformat(str(a.get("bis")))
    except ValueError:
        return False, "von/bis keine ISO-Daten (JJJJ-MM-TT)"
    if bis < von or (bis - von).days > 120:
        return False, "Fenster verkehrt oder länger als 120 Tage"
    ks = a.get("kollektionen")
    if not isinstance(ks, list) or not ks or not all(isinstance(k, str) and HANDLE_RE.match(k) for k in ks):
        return False, "kollektionen: Liste von Handles nötig"
    m = a.get("max", ANLASS_MAX_STANDARD)
    if not isinstance(m, int) or isinstance(m, bool) or not (1 <= m <= 1000):
        return False, "max: ganze Zahl 1–1000"
    return True, ""


def anlass_aktiv(a, heute):
    return dt.date.fromisoformat(a["von"]) <= heute <= dt.date.fromisoformat(a["bis"])


def anlaesse_lesen(pfad, heute):
    """(aktive Anlässe, Meldungen). Fehlende Datei = keine Anlässe; ein kaputter Eintrag wird gemeldet und übersprungen, nie geraten."""
    if not os.path.exists(pfad):
        return [], []
    meld = []
    try:
        roh = json.load(open(pfad, encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        return [], [f"{os.path.basename(pfad)} nicht lesbar: {str(e)[:80]}"]
    aktiv = []
    ids = set()
    liste = roh.get("anlaesse") if isinstance(roh, dict) else None
    if liste is not None and not isinstance(liste, list):
        return [], [f"{os.path.basename(pfad)}: «anlaesse» muss eine Liste sein"]
    for a in liste or []:
        ok, m = anlass_gueltig(a)
        if not ok:
            meld.append(f"Anlass {a.get('id') if isinstance(a, dict) else '?'}: {m}")
            continue
        if a["id"] in ids:
            meld.append(f"Anlass {a['id']}: doppelt, übersprungen")
            continue
        ids.add(a["id"])
        if anlass_aktiv(a, heute):
            aktiv.append(a)
    return aktiv, meld


def plan_berechnen(soll, ist):
    """Welche Tags kommen dazu, welche gehen?
    soll: {gid: {Begründungs-Tags}} — wer jetzt `google-behalten` tragen soll (mit Begründung)
    ist:  {gid: {alle Tags}}        — Produkte, die jetzt `google-behalten` oder ein eigenes Begründungs-Tag tragen
    → {'add': {gid: [Tags]}, 'remove': {gid: [Tags]}}; Mensch-Tags (ohne Begründung) bleiben unberührt."""
    add, remove = {}, {}
    for gid, gruende in soll.items():
        haben = ist.get(gid, set())
        neu = sorted(({TAG} | set(gruende)) - haben)
        if neu:
            add[gid] = neu
    for gid, tags in ist.items():
        eigene = {t for t in tags if ist_begruendung(t)}
        if not eigene:
            continue                                    # Tag von Hand gesetzt (oder gar kein eigenes): nie anfassen
        gewollt = set(soll.get(gid, set()))
        weg = eigene - gewollt
        if gewollt or MANUELL in tags:
            weg_tags = sorted(weg)                      # es bleibt ein Grund (oder ein Mensch hält das Tag): nur die erloschenen Gründe gehen
        else:
            weg_tags = sorted(weg | ({TAG} if TAG in tags else set()))   # der letzte Grund ist weg: auch das Hauptmerkmal
        if weg_tags:
            remove[gid] = weg_tags
    return {"add": add, "remove": remove}


def sicherungen(plan, quelle_n, eigene_n, force=False):
    """Liste der Gründe, warum NICHT geschrieben wird (leer = erlaubt)."""
    gruende = []
    if quelle_n < QUELLE_MIN:
        gruende.append(f"quelle-zu-klein: nur {quelle_n} Produkte mit Google-Besuch gelesen (erwartet mindestens {QUELLE_MIN}); Lesefehler? Es wird nichts entfernt")
    if force:
        return gruende                                  # FORCE hebt nur die Mengen-Sicherungen auf, nie die Quellen-Sicherung
    if len(plan["add"]) > MAX_ADD:
        gruende.append(f"zu-viele-neue: {len(plan['add'])} Produkte bekämen das Tag (Grenze {MAX_ADD}; FORCE=1 hebt das bewusst auf)")
    weg = sum(1 for g, t in plan["remove"].items() if TAG in t)
    if eigene_n >= MAX_WEG_AB and weg > MAX_WEG_ANTEIL * eigene_n:
        gruende.append(f"zu-viele-weg: {weg} von {eigene_n} eigenen Tags würden fallen (Grenze {int(MAX_WEG_ANTEIL * 100)} %; FORCE=1 hebt das bewusst auf)")
    return gruende


def soll_bauen(besuche, anlass_ids, nach_handle, nach_gid, hausregel):
    """besuche: {handle: n}; anlass_ids: {anlass-id: [gid, …]}; nach_handle / nach_gid: {…: {id, handle, title, status, tags, aufGoogle}};
    hausregel(titel, tags) → Grund oder None.  → (soll {gid: {Begründungs-Tags}}, uebersprungen [(handle, Grund)])"""
    soll, uebersprungen = {}, []

    def zulaessig(p):
        if p.get("status") != "ACTIVE":
            return "nicht aktiv"
        g = hausregel(p.get("title") or "", p.get("tags") or [])
        return f"Hausregel: {g}" if g else None

    for h in sorted(besuche):
        p = nach_handle.get(h)
        if not p:
            uebersprungen.append((h, "nicht gefunden (gelöscht oder umbenannt)"))
            continue
        grund = zulaessig(p)
        if grund:
            uebersprungen.append((h, grund))
            continue
        soll.setdefault(p["id"], set()).add(TAG_GOOGLE)
    for aid in sorted(anlass_ids):
        for gid in anlass_ids[aid]:
            p = nach_gid.get(gid)
            if not p:
                continue
            grund = zulaessig(p)
            if grund:
                uebersprungen.append((p["handle"], f"{aid}: {grund}"))
                continue
            soll.setdefault(gid, set()).add(TAG_ANLASS + aid)
    return soll, uebersprungen


# --------------------------------------------------------------------------------------------------------------------
# Shopify
# --------------------------------------------------------------------------------------------------------------------
def gql(q, v=None):
    tok = open("/tmp/cj_shop_token.txt").read().strip()
    req = urllib.request.Request(f"https://{SHOP}/admin/api/2026-01/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json", "User-Agent": "google-behalten/1.0"})
    grund = ""
    for a in range(8):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=90))
            if d.get("data") is not None and not d.get("errors"):
                try:
                    from eimer_etikette import nachlauf
                    nachlauf(d)
                except Exception:  # noqa: BLE001
                    pass
                return d["data"]
            grund = str((d.get("errors") or [{}])[0].get("message", "keine Daten"))[:160]
        except Exception as e:  # noqa: BLE001
            grund = f"{type(e).__name__}: {e}"[:160]
        time.sleep(3 + 4 * a)
    raise RuntimeError(f"Shopify antwortet nicht ({grund}) — Lauf abgebrochen, nichts geschrieben oder nur Teile (idempotent)")


def lies_besuche():
    """{handle: Sitzungen} aus beiden Google-Quellen (ShopifyQL, nur Menschen)."""
    quellen = []
    for bed in ("utm_campaign = 'sag_organic'", "referrer_name = 'google' AND utm_source IS NULL"):
        q = ("FROM sessions SHOW sessions GROUP BY landing_page_path WHERE human_or_bot_session = 'human' AND landing_page_type = 'Product' "
             f"AND {bed} SINCE -{TAGE}d UNTIL today ORDER BY sessions DESC LIMIT 1000")
        t = gql('query($q:String!){shopifyqlQuery(query:$q){tableData{rows} parseErrors}}', {"q": q})["shopifyqlQuery"]
        if t.get("parseErrors"):
            raise RuntimeError(f"ShopifyQL: {str(t['parseErrors'])[:200]}")
        quellen.append((t.get("tableData") or {}).get("rows") or [])
    return besuche_summieren(quellen, MIN_SITZ)


PRODUKT_FELDER = f'id handle title status tags gp: publishedOnPublication(publicationId:"{GOOGLE}")'


def lies_produkte(handles):
    """{handle: {id, handle, title, status, tags, aufGoogle}} (productByIdentifier, 20 je Anfrage)."""
    aus = {}
    hs = sorted(handles)
    for i in range(0, len(hs), 20):
        teil = hs[i:i + 20]
        q = "{ " + " ".join(f"p{k}: productByIdentifier(identifier:{{handle:{json.dumps(h)}}}) {{ {PRODUKT_FELDER} }}" for k, h in enumerate(teil)) + " }"
        d = gql(q)
        for k, h in enumerate(teil):
            p = d.get(f"p{k}")
            if p and GID_RE.match(p["id"]):
                aus[h] = {"id": p["id"], "handle": p["handle"], "title": p["title"], "status": p["status"], "tags": p["tags"] or [], "aufGoogle": bool(p.get("gp"))}
    return aus


def lies_anlass_produkte(a):
    """[gid, …] der Kollektionen eines Anlasses (Reihenfolge der Kollektion, höchstens a['max']); (Produkte nach gid, Meldungen)."""
    gids, produkte, meld = [], {}, []
    limit = a.get("max", ANLASS_MAX_STANDARD)
    for kh in a["kollektionen"]:
        nach = None
        for _ in range(10):
            d = gql(f'query($h:String!,$c:String){{ collectionByHandle(handle:$h){{ id products(first:100, after:$c){{ pageInfo{{hasNextPage endCursor}} nodes{{ {PRODUKT_FELDER} }} }} }} }}',
                    {"h": kh, "c": nach})
            k = d.get("collectionByHandle")
            if not k:
                meld.append(f"Kollektion «{kh}» gibt es nicht")
                break
            for p in k["products"]["nodes"]:
                if GID_RE.match(p["id"]) and p["id"] not in produkte:
                    produkte[p["id"]] = {"id": p["id"], "handle": p["handle"], "title": p["title"], "status": p["status"], "tags": p["tags"] or [], "aufGoogle": bool(p.get("gp"))}
                    gids.append(p["id"])
            if not k["products"]["pageInfo"]["hasNextPage"] or len(gids) >= limit:
                break
            nach = k["products"]["pageInfo"]["endCursor"]
    if len(gids) > limit:
        meld.append(f"{len(gids)} Mitglieder, nur die ersten {limit} zählen (max)")
    return gids[:limit], {g: produkte[g] for g in gids[:limit]}, meld


def lies_getaggte(anlass_ids):
    """{gid: set(Tags)} aller Produkte mit `google-behalten` oder einem eigenen Begründungs-Tag."""
    ist = {}
    abfragen = [f"tag:{TAG}", f"tag:{TAG_GOOGLE}"] + [f"tag:{TAG_ANLASS}{i}" for i in sorted(anlass_ids)]
    for ab in abfragen:
        nach = None
        for _ in range(20):
            d = gql('query($q:String!,$c:String){ products(first:250, after:$c, query:$q){ pageInfo{hasNextPage endCursor} nodes{ id handle status tags gp: publishedOnPublication(publicationId:"%s") } } }' % GOOGLE,
                    {"q": ab, "c": nach})["products"]
            for p in d["nodes"]:
                if GID_RE.match(p["id"]):
                    ist[p["id"]] = {"tags": set(p["tags"] or []), "handle": p["handle"], "status": p["status"], "aufGoogle": bool(p.get("gp"))}
            if not d["pageInfo"]["hasNextPage"]:
                break
            nach = d["pageInfo"]["endCursor"]
    return ist


def schreibe(plan):
    """tagsAdd/tagsRemove je Produkt; gibt (ok, Fehler) zurück. Idempotent: ein Abbruch verliert nichts, der nächste Lauf macht weiter."""
    ok = fehler = 0
    for art, mut in (("add", "tagsAdd"), ("remove", "tagsRemove")):
        for gid, tags in plan[art].items():
            try:
                e = gql('mutation($id:ID!,$t:[String!]!){%s(id:$id,tags:$t){userErrors{message}}}' % mut, {"id": gid, "t": tags})[mut]["userErrors"]
            except RuntimeError as ex:
                print(f"ABBRUCH nach {ok} Schreibungen: {ex}", flush=True)
                return ok, fehler + 1, True
            if e:
                fehler += 1
                print(f"  FEHLER {gid}: {e[0].get('message', '')[:120]}", flush=True)
            else:
                ok += 1
    return ok, fehler, False


# --------------------------------------------------------------------------------------------------------------------
def regel_aus_text(text):
    """Liest die Schaufenster-Regel (Text von automation/lib/gmc_schaufenster.mjs): trägt sie `google-behalten` in NACHFRAGE_TAGS?"""
    m = re.search(r"export const NACHFRAGE_TAGS\s*=\s*\[([^\]]*)\]", str(text or ""))
    return bool(m) and f"'{TAG}'" in m.group(1)


def regel_auf_main():
    """True = die Stufe «Nachfrage/Anlass» steht auf origin/main (PR gemergt), False = noch nicht, None = nicht lesbar."""
    import subprocess
    try:
        subprocess.run(["git", "-C", REPO, "fetch", "-q", "origin", "main"], timeout=120, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        txt = subprocess.run(["git", "-C", REPO, "show", "origin/main:automation/lib/gmc_schaufenster.mjs"], capture_output=True, text=True, timeout=60, check=True).stdout
    except Exception:  # noqa: BLE001
        return None
    return regel_aus_text(txt)


def hausregel(titel, tags):
    from google_kanal_luecke import grund  # noqa: PLC0415 (schwerer Import erst hier; --selbsttest braucht ihn nicht)
    return grund(titel, tags)


def rueckkehr_offen(getaggt_aktiv_nicht_google):
    """Wie viele getaggte, aktive Produkte liegen nicht auf Google UND stehen im Manifest des Schaufensters (= `aufnehmen` steht aus)?"""
    try:
        from google_sperrliste import schaufenster_ids, id_zahl
        ab = schaufenster_ids()
    except Exception as e:  # noqa: BLE001
        return None, str(e)[:100]
    return sum(1 for gid in getaggt_aktiv_nicht_google if id_zahl(gid) in ab), ""


def stand_schreiben(stand):
    try:
        open(STAND, "w", encoding="utf-8").write(json.dumps(stand, ensure_ascii=False, sort_keys=True) + "\n")
    except OSError:
        pass


def bericht_schreiben(ctx):
    zeilen = [f"# Google behalten — Stand {ctx['jetzt']}", "",
              f"Tag `{TAG}` für das Google-Schaufenster (Stufe «Nachfrage/Anlass», PR #3331). Skript `automation/google_behalten.py`, Quelle: ShopifyQL ({TAGE} Tage, nur Menschen) und `dropship/google_anlaesse.json`.", "",
              f"**{ctx['soll_n']} Produkte sollen das Tag tragen** (Google-Besuch {ctx['google_n']}, Anlass {ctx['anlass_n']}) · neu {ctx['add_n']} · weg {ctx['weg_n']} · nicht getaggt wegen Hausregel/Status {len(ctx['uebersprungen'])} · "
              f"Rückkehr offen (nicht auf Google, im Manifest): {ctx['offen'] if ctx['offen'] is not None else 'unbekannt'} · {'Trockenlauf' if DRY else 'geschrieben'}", ""]
    if ctx["meldungen"]:
        zeilen += ["## Meldungen", ""] + [f"- {m}" for m in ctx["meldungen"]] + [""]
    if ctx["uebersprungen"]:
        zeilen += ["## Nicht getaggt (Hausregel oder Status)", ""] + [f"- `{h}`: {g}" for h, g in ctx["uebersprungen"][:60]] + [""]
    zeilen += ["## Anlässe heute", ""] + ([f"- {a['id']} ({a['von']} bis {a['bis']}): {n} Produkte" for a, n in ctx["anlass_zeilen"]] or ["- keine aktiv"]) + [""]
    if ctx["offen_liste"]:
        zeilen += ["## Rückkehr offen (Handstart «aufnehmen» im Workflow «Google-Schaufenster»)", ""] + [f"- `{h}`" for h in ctx["offen_liste"][:60]] + [""]
    open(BERICHT, "w", encoding="utf-8").write("\n".join(zeilen) + "\n")


def main():
    global DRY
    jetzt = dt.datetime.now(dt.timezone.utc)
    heute = jetzt.date()
    meld = []
    auf_main = regel_auf_main()
    if not DRY and not OHNE_PR and auf_main is not True:
        # Ohne die Schaufenster-Regel auf main wären die Tags wirkungslos (und 194 Produkte würden grundlos aktualisiert): nur Trockenlauf und Bericht.
        DRY = True
        meld.append("Schaufenster-Stufe «Nachfrage/Anlass» steht noch nicht auf main (PR #3331)" if auf_main is False else "origin/main nicht lesbar: Regelstand unbekannt")
        meld[-1] += ": nur Trockenlauf, keine Tags geschrieben (OHNE_PR=1 schreibt trotzdem)"
    print(f"START {jetzt:%Y-%m-%dT%H:%MZ} google_behalten · {TAGE} T · ≥{MIN_SITZ} Sitzung · {'TROCKEN' if DRY else 'SCHARF'}{' · FORCE' if FORCE else ''}", flush=True)
    aktive, m = anlaesse_lesen(ANLAESSE, heute)
    meld += m
    alle_anlass_ids = set(a["id"] for a in aktive)
    try:
        roh = json.load(open(ANLAESSE, encoding="utf-8")) if os.path.exists(ANLAESSE) else {}
        liste = roh.get("anlaesse") if isinstance(roh, dict) else None
        for a in liste if isinstance(liste, list) else []:
            if isinstance(a, dict) and ID_RE.match(str(a.get("id", ""))):
                alle_anlass_ids.add(a["id"])           # auch beendete Anlässe: ihre Begründungs-Tags müssen abgeräumt werden
    except Exception:  # noqa: BLE001
        pass
    besuche = lies_besuche()
    print(f"  Google-Besuch: {len(besuche)} Produkte (Handles mit ≥{MIN_SITZ} Sitzung in {TAGE} Tagen)", flush=True)
    nach_handle = lies_produkte(besuche.keys()) if besuche else {}
    nach_gid = {p["id"]: p for p in nach_handle.values()}
    anlass_ids, anlass_zeilen = {}, []
    for a in aktive:
        gids, prod, mm = lies_anlass_produkte(a)
        meld += [f"{a['id']}: {x}" for x in mm]
        anlass_ids[a["id"]] = gids
        anlass_zeilen.append((a, len(gids)))
        nach_gid.update(prod)
    soll, uebersprungen = soll_bauen(besuche, anlass_ids, nach_handle, nach_gid, hausregel)
    ist_roh = lies_getaggte(alle_anlass_ids)
    ist = {g: v["tags"] for g, v in ist_roh.items()}
    plan = plan_berechnen(soll, ist)
    eigene_n = sum(1 for g, t in ist.items() if any(ist_begruendung(x) for x in t))
    stopp = sicherungen(plan, len(besuche), eigene_n, FORCE)
    google_n = sum(1 for s in soll.values() if TAG_GOOGLE in s)
    anlass_n = sum(1 for s in soll.values() if any(x.startswith(TAG_ANLASS) for x in s))
    nicht_google = [g for g in soll if not nach_gid.get(g, {}).get("aufGoogle", True)]
    offen, offen_fehler = rueckkehr_offen(nicht_google)
    if offen_fehler:
        meld.append(f"Manifest des Schaufensters nicht lesbar: {offen_fehler}")
    print(f"  soll {len(soll)} (Google {google_n}, Anlass {anlass_n}) · ist {len(ist)} · neu {len(plan['add'])} · weg {sum(1 for t in plan['remove'].values())} · übersprungen {len(uebersprungen)}", flush=True)
    stand = {"stand": f"{jetzt:%Y-%m-%dT%H:%MZ}", "regel_auf_main": auf_main, "trocken": DRY, "soll": len(soll), "google": google_n, "anlass": anlass_n, "neu": len(plan["add"]),
             "weg": len(plan["remove"]), "uebersprungen": len(uebersprungen), "rueckkehr_offen": offen}
    ctx = {"jetzt": f"{jetzt:%Y-%m-%d %H:%M} UTC", "soll_n": len(soll), "google_n": google_n, "anlass_n": anlass_n, "add_n": len(plan["add"]),
           "weg_n": len(plan["remove"]), "uebersprungen": uebersprungen, "meldungen": meld, "anlass_zeilen": anlass_zeilen, "offen": offen,
           "offen_liste": sorted(nach_gid[g]["handle"] for g in nicht_google)[:200]}
    stand_schreiben({**stand, "abbruch": [x.split(":")[0] for x in stopp]})
    if stopp:
        for s in stopp:
            print(f"ABBRUCH {s}", flush=True)
        ctx["meldungen"] = meld + [f"ABBRUCH {s}" for s in stopp]
        bericht_schreiben(ctx)
        print(f"PAUSE google_behalten: {len(stopp)} Sicherung(en) haben angeschlagen, nichts geschrieben (Aufseher kühlt eine Stunde; FORCE=1 hebt die Mengen-Sicherungen bewusst auf)", flush=True)
        sys.exit(2)
    if DRY:
        bericht_schreiben(ctx)
        print(f"FERTIG google_behalten (Trockenlauf): soll {len(soll)}, neu {len(plan['add'])}, weg {len(plan['remove'])}, Rückkehr offen {offen if offen is not None else '?'}", flush=True)
        return
    ok, fehler, abgebrochen = schreibe(plan)
    bericht_schreiben(ctx)
    if abgebrochen:
        print("PAUSE google_behalten: Shopify antwortete nicht mehr, der nächste Lauf macht idempotent weiter", flush=True)
        sys.exit(4)
    if fehler:
        print(f"TEIL google_behalten: geschrieben {ok}, Fehler {fehler}", flush=True)
        print("PAUSE google_behalten: einzelne Produkte schlugen fehl, der nächste Lauf versucht sie erneut", flush=True)
        sys.exit(1)
    print(f"FERTIG google_behalten: soll {len(soll)} (Google {google_n}, Anlass {anlass_n}), geschrieben {ok}, Rückkehr offen {offen if offen is not None else '?'}", flush=True)
    sys.exit(0)


def selbsttest():
    import google_behalten_test
    return google_behalten_test.main()


def fremde_argumente(argv):
    """Alles ausser `--selbsttest`. 07.12.2026 (Routine-Runde, GEMESSEN): die Schalter dieses Skripts sind Umgebungsvariablen (DRY=1);
    ein Argument wie `--ampel` oder `--help` war deshalb KEIN Trockenlauf, sondern startete den scharfen Lauf (zweimal in einer Minute,
    3 Tags entfernt — die Wirkung des Tageslaufs, aber ungewollt). Ein fremdes Argument bricht jetzt ab, bevor etwas geschrieben wird."""
    return [a for a in argv[1:] if a != "--selbsttest"]


if __name__ == "__main__":
    _fremd = fremde_argumente(sys.argv)
    if _fremd:
        print(f"google_behalten: unbekannte Argumente {_fremd} — Schalter sind Umgebungsvariablen (DRY=1 = Trockenlauf), erlaubt ist nur --selbsttest. "
              "NICHTS geschrieben.", file=sys.stderr)
        sys.exit(2)
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        print(f"PAUSE google_behalten: {type(e).__name__}: {str(e)[:200]} — nichts oder nur Teile geschrieben (idempotent), der Aufseher kühlt eine Stunde", flush=True)
        sys.exit(4)
