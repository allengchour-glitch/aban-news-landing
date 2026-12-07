#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""qa_e10_nackenkissen_bilder_0612.py — zwei Galeriebilder mit Heil-/Wirkaussage entfernen (06.12.2026, Landeseiten-QA Entscheid 10).

BEFUND (live gemessen 06.12. 23:30 UTC, beide Produkte ACTIVE mit je 5 Medien; Sichtung aller 10 Bilder):
  · Nackenkissen `memory-foam-nackenkissen-schmetterlingsform-619900`, Medium …787009 (Bild 2): Lifestyle-Foto mit «Restores the cervical spine to the normal
    curve» UND einer orange leuchtenden Wirbelsäulen-Grafik am Hals — kein Variantenbild, kein Hauptbild. Bleiben: Hauptbild + zwei Farb-Produktfotos + Massbild.
  · Haltungskorrektur `haltungskorrektur-fur-den-rucken-607000`, Medium …380993 (Bild 4): «Say goodbye to hunchback, suitable for both men and women.» —
    zugleich Variantenbild der fünf Varianten «Offene Schulter Korrektur Grau / S…2XL». Ersatz = Medium …544833 (Bild 9, Hauptbild, 1080×1080, graue Weste auf
    Blau, OHNE jeden Text). Bleiben: Bild 9, Bild 5/7/8 (Grössentabellen, Fremdtext ohne Ergebnisversprechen).
VERFAHREN (je Produkt, fail-closed — jede Schutzbedingung in `entscheide()`):
  1. frisch lesen; 2. Schutz: ACTIVE · Werbetest-Sperre · Bild noch da · nicht das Hauptbild · an ihm hängen GENAU die erwarteten Varianten · Ersatzbild READY ·
     danach mindestens 2 Bilder · die lokale Sicherung ist BYTE-GLEICH mit dem Live-Bild (sha256);
  3. Varianten vom alten auf das Ersatzbild umhängen (`google_variantenbild_overlay.umhaengen`: Lösen, Anhängen, Zurücklesen, bei Fehler Rückbau);
  4. altes Medium löschen (`productDeleteMedia`, nur eine QUITTIERTE Löschung zählt); 5. Rücklesen: Bild weg · Anzahl −1 · Hauptbild unverändert ·
     betroffene Varianten am Ersatz · alle übrigen Varianten unverändert · alle Medien READY.
Ledger `dropship/alle-aufgaben-0612/qa_e10_nackenkissen_bilder/ledger.jsonl` (+ die Haus-Zeile in `dropship/_bild_werbetext_entfernt.txt`).
Sicherung der Originale: NICHT im Repo, sondern `/tmp/claude-0/sicherung-0612/qa_e10_nackenkissen_bilder/<nummer>/<media-nummer>.jpg`; im Repo nur URL + sha256 (`vorher.json`).

  python3 automation/qa_e10_nackenkissen_bilder_0612.py --sichern      Originale laden, `vorher.json` schreiben (liest nur, schreibt nichts in den Shop)
  python3 automation/qa_e10_nackenkissen_bilder_0612.py                Trockenlauf: liest live, zeigt je Produkt die Entscheidung, schreibt NICHTS
  python3 automation/qa_e10_nackenkissen_bilder_0612.py --live         führt aus (Umhängen, Löschen, Rücklesen)
  python3 automation/qa_e10_nackenkissen_bilder_0612.py --pruefen      nur lesen: ist der Endzustand erreicht? (Exit 0 = ja)
  python3 automation/qa_e10_nackenkissen_bilder_0612.py --zurueck      lädt die gesicherten Originale wieder hoch, hängt die Varianten zurück, stellt die Position her
  python3 automation/qa_e10_nackenkissen_bilder_0612.py --selbsttest   Attrappen-Shop, Köder je Schutzbedingung, Mutationsprobe (kein Netz, schreibt nur in Wegwerf-Ordner)
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

ORDNER = os.environ.get("E10_ORDNER") or os.path.join(REPO, "dropship", "alle-aufgaben-0612", "qa_e10_nackenkissen_bilder")
SICHERUNG = os.environ.get("E10_SICHERUNG") or "/tmp/claude-0/sicherung-0612/qa_e10_nackenkissen_bilder"
ENTFERNT = os.environ.get("E10_ENTFERNT") or os.path.join(REPO, "dropship", "_bild_werbetext_entfernt.txt")
MANIFEST = os.path.join(ORDNER, "vorher.json")
LEDGER = os.path.join(ORDNER, "ledger.jsonl")
MID = "gid://shopify/MediaImage/"
VID = "gid://shopify/ProductVariant/"
MINDEST = 2            # so viele Bilder müssen nach dem Löschen mindestens bleiben (wie google_overlay_sichtung.galerie_plan)

# Der Auftrag. Medien- und Varianten-Nummern sind die LIVE gemessenen vom 06.12.2026 (nie geraten, nie aus einer Antwort anderer Produkte).
AUFTRAG = [
    {"handle": "haltungskorrektur-fur-den-rucken-607000", "pid": "gid://shopify/Product/15503958737281",
     "weg": "70583005380993", "ersatz": "70583005544833",
     "varianten": ["67866223182215", "67866223214983", "67866223247751", "67866223280519", "67866223313287"],
     "grund": "«Say goodbye to hunchback, suitable for both men and women.» (Ergebnisversprechen im Bild)"},
    {"handle": "memory-foam-nackenkissen-schmetterlingsform-619900", "pid": "gid://shopify/Product/15524779327873",
     "weg": "70799445787009", "ersatz": "", "varianten": [],
     "grund": "«Restores the cervical spine to the normal curve» + orange Wirbelsäulen-Grafik (Heilaussage im Bild)"},
]


def sha(daten):
    return hashlib.sha256(daten).hexdigest()


def kurz(gid):
    return (gid or "").rsplit("/", 1)[-1]


def produktnr(handle):
    return handle.rsplit("-", 1)[-1]


def sicherungsdatei(handle, medianr):
    return os.path.join(SICHERUNG, produktnr(handle), f"{medianr}.jpg")


# ───────────────────────────────────────── reine Entscheidung (ohne Netz) ─────────────────────────────────────────

def entscheide(p, a, live_sha, sicherung_sha, gesperrt=False):
    """→ (urteil, grund). urteil ∈ «los» · «schon-erledigt» · «nicht-aktiv» · «sperre» · «verweigert». Nur «los» darf schreiben."""
    weg = MID + a["weg"]
    ids = [m["id"] for m in p["medien"]]
    if gesperrt:                                                                                # SCHUTZ-SPERRE
        return "sperre", "Werbetest-Sperre"
    if p["status"] != "ACTIVE":                                                                 # SCHUTZ-AKTIV
        return "nicht-aktiv", f"Status {p['status']}"
    if weg not in ids:
        return "schon-erledigt", "das Bild ist nicht mehr am Produkt"
    if weg == p["haupt"]:                                                                       # SCHUTZ-HAUPTBILD
        return "verweigert", "das Bild ist das Hauptbild"
    haengt = sorted(kurz(v["id"]) for v in p["varianten"] if v["media"] == weg)
    if haengt != sorted(a["varianten"]):                                                        # SCHUTZ-VARIANTEN
        return "verweigert", f"an dem Bild hängen {len(haengt)} Variante(n), erwartet {len(a['varianten'])} (Stand hat sich geändert)"
    if a["ersatz"]:
        er = next((m for m in p["medien"] if m["id"] == MID + a["ersatz"]), None)
        if er is None or er["status"] != "READY" or MID + a["ersatz"] == weg:                   # SCHUTZ-ERSATZ
            return "verweigert", "das Ersatzbild fehlt, ist nicht READY oder ist das alte Bild"
    if len(ids) - 1 < MINDEST:                                                                  # SCHUTZ-MINDEST
        return "verweigert", f"es blieben nur {len(ids) - 1} Bild(er) (Mindestzahl {MINDEST})"
    if not sicherung_sha or live_sha != sicherung_sha:                                          # SCHUTZ-SICHERUNG
        return "verweigert", "die lokale Sicherung fehlt oder ist nicht byte-gleich mit dem Live-Bild"
    return "los", ""


def nachpruefung(vorher, nachher, a):
    """Rücklesen nach dem Schreiben → Liste der Abweichungen (leer = Endzustand erreicht)."""
    weg, probleme = MID + a["weg"], []
    if weg in [m["id"] for m in nachher["medien"]]:
        probleme.append("das alte Bild steht noch am Produkt")
    if len(nachher["medien"]) != len(vorher["medien"]) - 1:
        probleme.append(f"Bildzahl {len(vorher['medien'])} → {len(nachher['medien'])} (erwartet −1)")
    if nachher["haupt"] != vorher["haupt"]:
        probleme.append("das Hauptbild hat sich geändert")
    if nachher["status"] != "ACTIVE":
        probleme.append(f"Status {nachher['status']}")
    erwartet = {VID + v for v in a["varianten"]}
    vor = {v["id"]: v["media"] for v in vorher["varianten"]}
    for v in nachher["varianten"]:
        soll = (MID + a["ersatz"]) if v["id"] in erwartet else vor.get(v["id"])
        if v["media"] != soll:
            probleme.append(f"Variante {kurz(v['id'])}: Bild {kurz(v['media'])} (erwartet {kurz(soll)})")
    if len(nachher["varianten"]) != len(vorher["varianten"]):
        probleme.append("die Variantenzahl hat sich geändert")
    schlecht = [kurz(m["id"]) for m in nachher["medien"] if m["status"] != "READY"]
    if schlecht:
        probleme.append("Medien nicht READY: " + ", ".join(schlecht))
    return probleme


# ───────────────────────────────────────── Shopify (Produktion) ─────────────────────────────────────────

class Shop:
    """Dünne Hülle um die geprüften Funktionen aus google_variantenbild_overlay (Eimer-Etikette, Retry, Rückbau). Tests nutzen eine Attrappe."""
    Q = ('query($h:String!){p:productByIdentifier(identifier:{handle:$h}){id handle title status featuredMedia{id} '
         'media(first:100){nodes{id alt status ... on MediaImage{image{url width height}}}}}}')

    def __init__(self):
        import google_variantenbild_overlay as gvo
        self.g = gvo

    def lesen(self, handle):
        p = (self.g.gql(self.Q, {"h": handle}).get("data") or {}).get("p")
        if not p:
            raise RuntimeError(f"Produkt «{handle}» nicht gefunden")
        medien = [{"id": m["id"], "alt": m.get("alt") or "", "status": m.get("status"), "url": (m.get("image") or {}).get("url", ""),
                   "breite": (m.get("image") or {}).get("width"), "hoehe": (m.get("image") or {}).get("height")}
                  for m in p["media"]["nodes"]]
        vs = [{"id": v["id"], "title": v["title"], "media": v["media"]} for v in self.g.varianten_lesen(p["id"])]
        return {"id": p["id"], "handle": p["handle"], "title": p["title"], "status": p["status"],
                "haupt": (p.get("featuredMedia") or {}).get("id"), "medien": medien, "varianten": vs}

    def bytes(self, url):
        return subprocess.run(["curl", "-sL", "--max-time", "60", url], capture_output=True).stdout

    def umhaengen(self, pid, vids, alt, neu):
        return self.g.umhaengen(pid, vids, alt, neu)

    def loeschen(self, pid, mid):
        return bool(self.g.medium_entfernen(pid, mid))

    def anlegen(self, pid, daten, name, alt):
        src = self.g.hochladen(daten, name)
        if not src:
            return None
        d = self.g.gql('mutation($id:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$id,media:$m){media{id} mediaUserErrors{message}}}',
                       {"id": pid, "m": [{"originalSource": src, "mediaContentType": "IMAGE", "alt": alt[:250]}]})
        cr = (d.get("data") or {}).get("productCreateMedia") or {}
        mid = ((cr.get("media") or [{}])[0] or {}).get("id")
        if not mid or cr.get("mediaUserErrors"):
            return None
        status = "PROCESSING"
        for _ in range(20):
            time.sleep(3)
            status = ((self.g.gql('query($id:ID!){node(id:$id){... on MediaImage{status}}}', {"id": mid}).get("data") or {}).get("node") or {}).get("status") or status
            if status in ("READY", "FAILED"):
                break
        if status != "READY":
            self.g.medium_entfernen(pid, mid)
            return None
        return mid

    def verschieben(self, pid, mid, pos):
        d = self.g.gql('mutation($id:ID!,$m:[MoveInput!]!){productReorderMedia(id:$id,moves:$m){userErrors{field message}}}',
                       {"id": pid, "m": [{"id": mid, "newPosition": str(pos)}]})
        return not (((d.get("data") or {}).get("productReorderMedia") or {}).get("userErrors") or d.get("errors"))


# ───────────────────────────────────────── Ledger ─────────────────────────────────────────

def ledger_zeile(**f):
    os.makedirs(ORDNER, exist_ok=True)
    f["zeit"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(LEDGER, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(f, ensure_ascii=False) + "\n")


def ledger_lesen():
    if not os.path.exists(LEDGER):
        return []
    return [json.loads(z) for z in open(LEDGER, encoding="utf-8") if z.strip()]


def entfernt_zeile(pid, mid, url):
    os.makedirs(os.path.dirname(ENTFERNT) or ".", exist_ok=True)
    with open(ENTFERNT, "a", encoding="utf-8") as fh:
        fh.write("\t".join([pid, mid, url, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())]) + "\n")


# ───────────────────────────────────────── Läufe ─────────────────────────────────────────

def sichern(S, ausgabe=print):
    """Originale laden (nie überschreiben, bei vorhandener Datei nur vergleichen) und vorher.json schreiben. Liest nur."""
    os.makedirs(ORDNER, exist_ok=True)
    mani = {"stand": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "hinweis": "Medien-Dateien liegen NICHT im Repo (Pfad je Medium), hier nur URL + sha256",
            "produkte": []}
    for a in AUFTRAG:
        p = S.lesen(a["handle"])
        eintrag = {"handle": p["handle"], "id": p["id"], "titel": p["title"], "status": p["status"], "hauptbild": p["haupt"], "medien": [],
                   "varianten": [{"id": v["id"], "titel": v["title"], "bild": v["media"]} for v in p["varianten"]],
                   "auftrag": {"weg": MID + a["weg"], "ersatz": (MID + a["ersatz"]) if a["ersatz"] else "", "grund": a["grund"]}}
        for pos, m in enumerate(p["medien"]):
            daten = S.bytes(m["url"])
            if len(daten) < 1000:
                raise RuntimeError(f"{a['handle']}: Bild {kurz(m['id'])} nicht ladbar ({len(daten)} Byte)")
            datei = sicherungsdatei(a["handle"], kurz(m["id"]))
            os.makedirs(os.path.dirname(datei), exist_ok=True)
            if os.path.exists(datei):
                if sha(open(datei, "rb").read()) != sha(daten):
                    raise RuntimeError(f"{datei} existiert und weicht vom Live-Bild ab — nicht überschrieben")
            else:
                with open(datei, "wb") as fh:
                    fh.write(daten)
            eintrag["medien"].append({"position": pos, "id": m["id"], "alt": m["alt"], "url": m["url"], "breite": m["breite"], "hoehe": m["hoehe"],
                                      "sha256": sha(daten), "datei": datei})
            ausgabe(f"  gesichert {a['handle'][:44]:44} Pos {pos + 1} …{kurz(m['id'])} {len(daten)} Byte sha {sha(daten)[:12]}")
        mani["produkte"].append(eintrag)
    with open(MANIFEST, "w", encoding="utf-8") as fh:
        json.dump(mani, fh, ensure_ascii=False, indent=1)
    ausgabe(f"vorher.json geschrieben: {MANIFEST}")
    return mani


def lauf(S, live, gesperrt_fn=None, ausgabe=print, nur=None):
    """Trockenlauf (live=False) oder Ausführung. nur = ein Handle (Tests). → Liste der Ergebnisse je Produkt."""
    if gesperrt_fn is None:
        import werbetest_sperre as wts
        gesperrt_fn = wts.gesperrt
    ergebnis = []
    for a in [x for x in AUFTRAG if nur in (None, x["handle"])]:
        h = a["handle"]
        p = S.lesen(h)
        weg = MID + a["weg"]
        m = next((x for x in p["medien"] if x["id"] == weg), None)
        live_sha = sha(S.bytes(m["url"])) if m else ""
        datei = sicherungsdatei(h, a["weg"])
        sich_sha = sha(open(datei, "rb").read()) if os.path.exists(datei) else ""
        urteil, grund = entscheide(p, a, live_sha, sich_sha, gesperrt=bool(gesperrt_fn(h)))
        ausgabe(f"{h[:50]:50} {urteil:14} {grund}" + ("" if urteil != "los" else f" · {len(a['varianten'])} Variante(n) → {kurz(a['ersatz']) or '-'} · dann …{a['weg'][-8:]} löschen"))
        if urteil != "los" or not live:
            ergebnis.append((h, urteil, grund))
            continue
        pos = [x["id"] for x in p["medien"]].index(weg)
        vids = [v["id"] for v in p["varianten"] if v["media"] == weg]
        basis = {"handle": h, "produkt": p["id"], "weg": weg, "ersatz": (MID + a["ersatz"]) if a["ersatz"] else "", "varianten": vids,
                 "position": pos, "url": m["url"], "sha256": live_sha, "alt": m["alt"], "grund": a["grund"]}
        if a["ersatz"]:
            ledger_zeile(art="begonnen-umhaengen", **basis)
            g, stand = S.umhaengen(p["id"], vids, weg, MID + a["ersatz"])
            if stand != "neu":                                                                  # SCHUTZ-UMHAENGEN
                ledger_zeile(art="abgebrochen", notiz=f"Umhängen: stand {stand} · {g}"[:300], **basis)
                ausgabe(f"  ⛔ {h}: Umhängen nicht bestätigt (stand {stand}: {g[:120]}) — NICHTS gelöscht")
                ergebnis.append((h, "abgebrochen", f"umhaengen {stand}"))
                continue
        if not S.loeschen(p["id"], weg):
            ledger_zeile(art="abgebrochen", notiz="Löschung nicht quittiert", **basis)
            ausgabe(f"  ⛔ {h}: Löschung nicht quittiert — Varianten stehen schon am Ersatzbild, das alte Bild ist noch da")
            ergebnis.append((h, "abgebrochen", "loeschen"))
            continue
        nachher = S.lesen(h)
        probleme = nachpruefung(p, nachher, a)
        ledger_zeile(art="geloescht" if not probleme else "geloescht-mit-abweichung", notiz="; ".join(probleme)[:300], **basis)
        entfernt_zeile(p["id"], weg, m["url"])
        ausgabe(f"  {'✅' if not probleme else '⚠️'} {h}: Bild gelöscht, {len(nachher['medien'])} Bilder übrig" + ("" if not probleme else " · " + "; ".join(probleme)))
        ergebnis.append((h, "geloescht" if not probleme else "abweichung", "; ".join(probleme)))
    return ergebnis


def pruefen(S, ausgabe=print):
    """Nur lesen. Endzustand: altes Bild weg, Varianten am Ersatz. → Liste der Abweichungen."""
    probleme = []
    for a in AUFTRAG:
        p = S.lesen(a["handle"])
        if MID + a["weg"] in [m["id"] for m in p["medien"]]:
            probleme.append(f"{a['handle']}: das Bild …{a['weg'][-8:]} ist noch da")
        if a["ersatz"]:
            falsch = [kurz(v["id"]) for v in p["varianten"] if kurz(v["id"]) in a["varianten"] and v["media"] != MID + a["ersatz"]]
            if falsch:
                probleme.append(f"{a['handle']}: Varianten {falsch} nicht am Ersatzbild")
        ohne = [kurz(v["id"]) for v in p["varianten"] if not v["media"]]
        if ohne:
            probleme.append(f"{a['handle']}: {len(ohne)} Variante(n) ohne Bild")
        if p["status"] != "ACTIVE":
            probleme.append(f"{a['handle']}: Status {p['status']}")
        ausgabe(f"{a['handle'][:50]:50} {len(p['medien'])} Bilder · Hauptbild …{kurz(p['haupt'])[-8:]} · {p['status']}")
    return probleme


def zurueck(S, ausgabe=print):
    """Gelöschte Originale aus der Sicherung wieder hochladen (neue Media-ID!), Varianten zurückhängen, Position herstellen."""
    zeilen = ledger_lesen()
    fertig = 0
    fehler = 0
    for e in [z for z in zeilen if z["art"] in ("geloescht", "geloescht-mit-abweichung")]:
        spaeter = [z for z in zeilen if z["art"] == "zurueck" and z["weg"] == e["weg"] and z["zeit"] >= e["zeit"]]
        if spaeter:
            ausgabe(f"  schon zurück: {e['handle']} …{kurz(e['weg'])[-8:]}")
            continue
        datei = sicherungsdatei(e["handle"], kurz(e["weg"]))
        if not os.path.exists(datei) or sha(open(datei, "rb").read()) != e["sha256"]:   # SCHUTZ-RUECKWEG
            ausgabe(f"  ⛔ {e['handle']}: Sicherung fehlt oder weicht vom Ledger ab ({datei}) — nichts hochgeladen")
            fehler += 1
            continue
        p = S.lesen(e["handle"])
        # Wiederaufnahme: ein früher angelegtes Rückhol-Medium wiederverwenden, statt ein zweites hochzuladen
        vorh = [z for z in zeilen if z["art"] == "zurueck-medium" and z["weg"] == e["weg"] and z["zeit"] >= e["zeit"]]
        neu = vorh[-1]["neu"] if vorh and vorh[-1]["neu"] in [m["id"] for m in p["medien"]] else None
        if not neu:
            neu = S.anlegen(p["id"], open(datei, "rb").read(), f"{produktnr(e['handle'])}-{kurz(e['weg'])}.jpg", e.get("alt") or p["title"])
            if not neu:
                ausgabe(f"  ⛔ {e['handle']}: Hochladen/Anlegen gescheitert — nichts verändert")
                fehler += 1
                continue
            ledger_zeile(art="zurueck-medium", handle=e["handle"], weg=e["weg"], neu=neu)
        if e["varianten"] and e["ersatz"]:
            g, stand = S.umhaengen(p["id"], e["varianten"], e["ersatz"], neu)
            if stand != "neu":
                ausgabe(f"  ⛔ {e['handle']}: Varianten nicht zurückgehängt (stand {stand}: {g[:100]}) — Medium {kurz(neu)} bleibt, erneut --zurueck")
                fehler += 1
                continue
        S.verschieben(p["id"], neu, e["position"])
        ok_pos = False
        for _ in range(5):
            nach = S.lesen(e["handle"])
            if [m["id"] for m in nach["medien"]].index(neu) == e["position"]:
                ok_pos = True
                break
            time.sleep(3)
        ledger_zeile(art="zurueck", handle=e["handle"], weg=e["weg"], neu=neu, position=ok_pos, notiz="" if ok_pos else "Position nicht bestätigt")
        ausgabe(f"  ✅ {e['handle']}: Bild wieder da als …{kurz(neu)[-8:]}" + ("" if ok_pos else " (Position noch nicht bestätigt)"))
        fertig += 1
    ausgabe(f"ZURUECK: {fertig} wiederhergestellt · {fehler} Fehler")
    return 0 if not fehler else 1


# ───────────────────────────────────────── Selbsttest (Attrappe, kein Netz) ─────────────────────────────────────────

class Attrappe:
    """In-Memory-Shop mit denselben Methoden wie `Shop`. Schalter lassen einzelne Schritte scheitern."""

    def __init__(self, produkte, dateien):
        self.p = produkte            # handle -> dict wie von Shop.lesen
        self.dateien = dateien       # url -> bytes
        self.zaehler = 0
        self.schreibaufrufe = 0
        self.umhaengen_scheitert = False
        self.loeschen_scheitert = False

    def lesen(self, handle):
        import copy
        return copy.deepcopy(self.p[handle])

    def bytes(self, url):
        return self.dateien.get(url, b"")

    def umhaengen(self, pid, vids, alt, neu):
        self.schreibaufrufe += 1
        if self.umhaengen_scheitert:
            return "Attrappe: Anhängen gescheitert · zurückgebaut", "alt"
        for p in self.p.values():
            if p["id"] == pid:
                for v in p["varianten"]:
                    if v["id"] in vids and v["media"] == alt:
                        v["media"] = neu
        return "", "neu"

    def loeschen(self, pid, mid):
        self.schreibaufrufe += 1
        if self.loeschen_scheitert:
            return False
        for p in self.p.values():
            if p["id"] == pid:
                p["medien"] = [m for m in p["medien"] if m["id"] != mid]
        return True

    def anlegen(self, pid, daten, name, alt):
        self.schreibaufrufe += 1
        self.zaehler += 1
        mid = f"{MID}9{self.zaehler:013d}"
        url = f"https://cdn.test/{mid}.jpg"
        self.dateien[url] = daten
        for p in self.p.values():
            if p["id"] == pid:
                p["medien"].append({"id": mid, "alt": alt, "status": "READY", "url": url, "breite": 800, "hoehe": 800})
        return mid

    def verschieben(self, pid, mid, pos):
        self.schreibaufrufe += 1
        for p in self.p.values():
            if p["id"] == pid:
                m = next(x for x in p["medien"] if x["id"] == mid)
                p["medien"].remove(m)
                p["medien"].insert(int(pos), m)
        return True


def _welt(wurzel):
    """Zwei Attrappen-Produkte nach dem Muster der echten (Medien-Nummern aus AUFTRAG), Dateien und Sicherungen in «wurzel»."""
    dateien, produkte = {}, {}

    def medium(nr, status="READY"):
        url = f"https://cdn.test/{nr}.jpg"
        dateien[url] = f"bild-{nr}".encode() * 200
        return {"id": MID + nr, "alt": f"alt {nr}", "status": status, "url": url, "breite": 800, "hoehe": 800}
    a1, a2 = AUFTRAG
    m1 = [medium(a1["ersatz"]), medium(a1["weg"]), medium("1111"), medium("2222"), medium("3333")]
    v1 = [{"id": VID + v, "title": f"Grau {v}", "media": MID + a1["weg"]} for v in a1["varianten"]]
    v1 += [{"id": VID + "555", "title": "Schwarz", "media": MID + "1111"}, {"id": VID + "556", "title": "Keel", "media": MID + "3333"}]
    produkte[a1["handle"]] = {"id": a1["pid"], "handle": a1["handle"], "title": "Haltung", "status": "ACTIVE", "haupt": MID + a1["ersatz"], "medien": m1, "varianten": v1}
    m2 = [medium("4444"), medium(a2["weg"]), medium("5555"), medium("6666"), medium("7777")]
    v2 = [{"id": VID + "801", "title": "A", "media": MID + "4444"}, {"id": VID + "802", "title": "B", "media": MID + "5555"}]
    produkte[a2["handle"]] = {"id": a2["pid"], "handle": a2["handle"], "title": "Kissen", "status": "ACTIVE", "haupt": MID + "4444", "medien": m2, "varianten": v2}
    S = Attrappe(produkte, dateien)
    for a in AUFTRAG:                       # lokale Sicherung = Live-Bytes
        for m in S.p[a["handle"]]["medien"]:
            d = sicherungsdatei(a["handle"], kurz(m["id"]))
            os.makedirs(os.path.dirname(d), exist_ok=True)
            open(d, "wb").write(S.dateien[m["url"]])
    return S


def selbsttest():
    import copy
    fehler, n = [], [0]

    def soll(bed, text):
        n[0] += 1
        if not bed:
            fehler.append(text)
    global ORDNER, SICHERUNG, ENTFERNT, MANIFEST, LEDGER
    alt_pfade = (ORDNER, SICHERUNG, ENTFERNT, MANIFEST, LEDGER)
    stille = lambda *_a, **_k: None  # noqa: E731
    try:
        with tempfile.TemporaryDirectory() as wurzel:
            def frisch(name):
                global ORDNER, SICHERUNG, ENTFERNT, MANIFEST, LEDGER
                w = os.path.join(wurzel, name)
                ORDNER, SICHERUNG, ENTFERNT = os.path.join(w, "ordner"), os.path.join(w, "sicherung"), os.path.join(w, "entfernt.txt")
                MANIFEST, LEDGER = os.path.join(ORDNER, "vorher.json"), os.path.join(ORDNER, "ledger.jsonl")
                return _welt(w)
            kein = lambda _h: False  # noqa: E731
            a1, a2 = AUFTRAG

            # 1) Gutfall: Umhängen + Löschen + Rücklesen, Hauptbild/übrige Varianten unverändert
            S = frisch("gut")
            vor = S.lesen(a1["handle"])
            erg = lauf(S, True, kein, stille)
            soll([e[1] for e in erg] == ["geloescht", "geloescht"], f"Gutfall: Ergebnis {erg}")
            nach = S.lesen(a1["handle"])
            soll(MID + a1["weg"] not in [m["id"] for m in nach["medien"]], "Gutfall 607000: altes Bild noch da")
            soll(all(v["media"] == MID + a1["ersatz"] for v in nach["varianten"] if kurz(v["id"]) in a1["varianten"]), "Gutfall 607000: Varianten nicht am Ersatz")
            soll([v["media"] for v in nach["varianten"][-2:]] == [v["media"] for v in vor["varianten"][-2:]], "Gutfall 607000: fremde Varianten verändert")
            soll(len(S.lesen(a2["handle"])["medien"]) == 4, "Gutfall 619900: Bildzahl nicht 4")
            soll(not pruefen(S, stille), "Gutfall: --pruefen meldet Abweichung")
            soll([z["art"] for z in ledger_lesen()] == ["begonnen-umhaengen", "geloescht", "geloescht"] and len(open(ENTFERNT).read().splitlines()) == 2, f"Gutfall: Ledger/Haus-Zeile falsch: {[z['art'] for z in ledger_lesen()]}")
            # Idempotenz: zweiter Lauf schreibt nichts
            s0 = S.schreibaufrufe
            erg = lauf(S, True, kein, stille)
            soll([e[1] for e in erg] == ["schon-erledigt"] * 2 and S.schreibaufrufe == s0, f"Idempotenz: {erg}")
            # 2) Rückweg stellt Medium, Varianten und Position wieder her
            rc = zurueck(S, stille)
            wieder = S.lesen(a1["handle"])
            neu1 = [z for z in ledger_lesen() if z["art"] == "zurueck" and z["handle"] == a1["handle"]]
            soll(rc == 0 and len(neu1) == 1, f"Rückweg: rc {rc}, Zeilen {len(neu1)}")
            soll(len(wieder["medien"]) == len(vor["medien"]), "Rückweg 607000: Bildzahl nicht wie vorher")
            soll([m["id"] for m in wieder["medien"]].index(neu1[0]["neu"]) == 1, "Rückweg 607000: Position 2 nicht hergestellt")
            soll(all(v["media"] == neu1[0]["neu"] for v in wieder["varianten"] if kurz(v["id"]) in a1["varianten"]), "Rückweg 607000: Varianten nicht zurück")
            soll(S.dateien[next(m["url"] for m in wieder["medien"] if m["id"] == neu1[0]["neu"])] == open(sicherungsdatei(a1["handle"], a1["weg"]), "rb").read(),
                 "Rückweg: hochgeladene Bytes ≠ Sicherung")
            soll(zurueck(S, stille) == 0 and len([z for z in ledger_lesen() if z["art"] == "zurueck"]) == 2, "Rückweg: zweiter Aufruf legt Doppel an")

            # 3) Köder: jede Schutzbedingung MUSS verweigern — und dabei NICHTS schreiben, NICHTS löschen
            zaehl = [0]

            def koeder(name, a_nr, aendere=None, sicherung_kaputt=False, sperre=False, erwartet="verweigert"):
                zaehl[0] += 1
                S = frisch(f"k{zaehl[0]}")
                a = AUFTRAG[a_nr]
                if aendere:
                    aendere(S.p[a["handle"]])
                if sicherung_kaputt:
                    open(sicherungsdatei(a["handle"], a["weg"]), "wb").write(b"anders")
                erg = lauf(S, True, lambda _h: sperre, stille, nur=a["handle"])
                soll(erg[0][1] == erwartet, f"Köder «{name}»: Urteil {erg[0][1]} (erwartet {erwartet})")
                soll(S.schreibaufrufe == 0, f"Köder «{name}»: es wurde trotzdem geschrieben")
                soll(MID + a["weg"] in [m["id"] for m in S.lesen(a["handle"])["medien"]], f"Köder «{name}»: das Bild wurde gelöscht")
                return S
            koeder("Hauptbild", 1, lambda p: p.__setitem__("haupt", MID + a2["weg"]))
            koeder("fremde Variante am Kissenbild", 1, lambda p: p["varianten"][0].__setitem__("media", MID + a2["weg"]))
            koeder("sechste Variante am Haltungsbild", 0, lambda p: p["varianten"][-1].__setitem__("media", MID + a1["weg"]))
            koeder("eine Variante fehlt am Haltungsbild", 0, lambda p: p["varianten"][0].__setitem__("media", MID + "1111"))
            koeder("Ersatz nicht READY", 0, lambda p: [m.__setitem__("status", "PROCESSING") for m in p["medien"] if m["id"] == MID + a1["ersatz"]])
            koeder("Ersatz fehlt", 0, lambda p: p.__setitem__("medien", [m for m in p["medien"] if m["id"] != MID + a1["ersatz"]]))
            koeder("zu wenige Bilder", 1, lambda p: p.__setitem__("medien", [m for m in p["medien"] if m["id"] in (MID + a2["weg"], MID + "4444")]))
            koeder("Sicherung abweichend", 1, sicherung_kaputt=True)
            koeder("Sicherung fehlt", 1, lambda p: os.remove(sicherungsdatei(a2["handle"], a2["weg"])))
            koeder("nicht aktiv", 1, lambda p: p.__setitem__("status", "DRAFT"), erwartet="nicht-aktiv")
            koeder("Werbetest-Sperre", 1, sperre=True, erwartet="sperre")
            # Gegenprobe: derselbe Aufbau OHNE Änderung läuft durch (der Köder-Aufbau selbst ist nicht der Grund der Verweigerung)
            S = frisch("gegenprobe")
            erg = lauf(S, True, lambda _h: False, stille, nur=a2["handle"])
            soll(erg[0][1] == "geloescht" and MID + a2["weg"] not in [m["id"] for m in S.lesen(a2["handle"])["medien"]], f"Gegenprobe Kissen: {erg}")
            # Trockenlauf schreibt nie
            S = frisch("trocken")
            lauf(S, False, kein, stille)
            soll(S.schreibaufrufe == 0 and not os.path.exists(LEDGER), "Trockenlauf hat geschrieben")
            # Umhängen scheitert → NICHT löschen
            S = frisch("umh")
            S.umhaengen_scheitert = True
            erg = lauf(S, True, kein, stille, nur=a1["handle"])
            soll(erg[0][1] == "abgebrochen" and MID + a1["weg"] in [m["id"] for m in S.lesen(a1["handle"])["medien"]], f"Köder Umhängen scheitert: {erg[0]}")
            # Löschung nicht quittiert → abgebrochen, kein «geloescht» im Ledger
            S = frisch("loesch")
            S.loeschen_scheitert = True
            erg = lauf(S, True, kein, stille)
            soll([e[1] for e in erg] == ["abgebrochen", "abgebrochen"] and not [z for z in ledger_lesen() if z["art"] == "geloescht"], f"Köder Löschung: {erg}")
            # Rücklesen findet Abweichung (Attrappe verändert nebenbei das Hauptbild)
            vor = _welt(os.path.join(wurzel, "nach")).lesen(a2["handle"])
            nach = copy.deepcopy(vor)
            nach["medien"] = [m for m in nach["medien"] if m["id"] != MID + a2["weg"]]
            soll(not nachpruefung(vor, nach, a2), "Nachprüfung: Gutfall meldet Abweichung")
            nach2 = copy.deepcopy(nach)
            nach2["haupt"] = MID + "9999"
            soll(any("Hauptbild" in x for x in nachpruefung(vor, nach2, a2)), "Nachprüfung übersieht Hauptbild-Änderung")
            nach3 = copy.deepcopy(vor)
            soll(any("steht noch" in x for x in nachpruefung(vor, nach3, a2)), "Nachprüfung übersieht stehendes Bild")
            nach4 = copy.deepcopy(nach)
            nach4["varianten"][0]["media"] = MID + "0000"
            soll(any("Variante" in x for x in nachpruefung(vor, nach4, a2)), "Nachprüfung übersieht verschobene Variante")
            # Rückweg verweigert bei veränderter Sicherung
            S = frisch("rw")
            lauf(S, True, kein, stille)
            open(sicherungsdatei(a2["handle"], a2["weg"]), "wb").write(b"manipuliert")
            soll(zurueck(S, stille) == 1 and len(S.lesen(a2["handle"])["medien"]) == 4, "Köder Rückweg: manipulierte Sicherung wurde hochgeladen")
    finally:
        ORDNER, SICHERUNG, ENTFERNT, MANIFEST, LEDGER = alt_pfade
    print(f"SELBSTTEST: {n[0]} Prüfungen, {len(fehler)} Fehler")
    for f in fehler:
        print("  ✗", f)
    return 1 if fehler else 0


# Mutationsprobe: jede Schutzbedingung (Zeile mit «# SCHUTZ-…») wird einzeln auf «if False:» gestellt — der Selbsttest MUSS dann scheitern.
SCHUTZ = ("SCHUTZ-SPERRE", "SCHUTZ-AKTIV", "SCHUTZ-HAUPTBILD", "SCHUTZ-VARIANTEN", "SCHUTZ-ERSATZ", "SCHUTZ-MINDEST", "SCHUTZ-SICHERUNG",
          "SCHUTZ-UMHAENGEN", "SCHUTZ-RUECKWEG")


def mutiere(quelle, marker):
    """Quelltext mit ausgebauter Schutzzeile `marker` — oder ValueError, wenn die Zeile nicht genau einmal als `if …:   # marker` vorkommt."""
    zeilen = quelle.split("\n")
    treffer = [i for i, z in enumerate(zeilen) if re.match(r"^\s*if .*:\s+# " + re.escape(marker) + r"\s*$", z)]
    if len(treffer) != 1:
        raise ValueError(f"{marker}: {len(treffer)} Schutzzeilen (muss genau 1 sein)")
    i = treffer[0]
    zeilen[i] = re.sub(r"^(\s*)if .*?:(\s+# )", r"\1if False:\2", zeilen[i])
    return "\n".join(zeilen)


def mutationsprobe():
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    schlecht = []
    with tempfile.TemporaryDirectory() as tmp:
        for marker in SCHUTZ:
            try:
                mutant = mutiere(quelle, marker)
            except ValueError as e:
                schlecht.append(str(e))
                continue
            datei = os.path.join(tmp, f"mutant_{marker}.py")
            open(datei, "w", encoding="utf-8").write(mutant)
            env = dict(os.environ, E10_ORDNER=os.path.join(tmp, "o"), E10_SICHERUNG=os.path.join(tmp, "s"), E10_ENTFERNT=os.path.join(tmp, "e.txt"))
            r = subprocess.run([sys.executable, "-I", datei, "--selbsttest-ohne-mutation"], capture_output=True, text=True, env=env, timeout=180)
            if r.returncode == 0:
                schlecht.append(f"{marker}: Mutante ÜBERLEBT (Selbsttest bleibt grün) — Schutz ungeprüft")
            else:
                print(f"  Mutante «{marker}» gefangen (Exit {r.returncode}): {(r.stdout.strip().splitlines() or ['?'])[-1][:110]}")
    print(f"MUTATIONSPROBE: {len(SCHUTZ)} Mutanten, {len(schlecht)} überlebt")
    for x in schlecht:
        print("  ✗", x)
    return 1 if schlecht else 0


def main(argv):
    if "--selbsttest-ohne-mutation" in argv:
        return selbsttest()
    if "--selbsttest" in argv:
        rc = selbsttest()
        return mutationsprobe() or rc
    S = Shop()
    if "--sichern" in argv:
        sichern(S)
        return 0
    if "--zurueck" in argv:
        return zurueck(S)
    if "--pruefen" in argv:
        pr = pruefen(S)
        for x in pr:
            print("  ✗", x)
        print("ENDZUSTAND " + ("ERREICHT" if not pr else "NICHT erreicht"))
        return 1 if pr else 0
    live = "--live" in argv
    print(f"START {time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())} · {'LIVE' if live else 'TROCKEN'}")
    erg = lauf(S, live)
    return 0 if all(e[1] in ("geloescht", "schon-erledigt", "los") or not live and e[1] == "los" for e in erg) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
