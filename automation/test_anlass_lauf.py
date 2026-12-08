#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_anlass_lauf.py — der TAGESLAUF der Anlass-Wache gegen einen Stub-Shop (08.12.2026, Prüfer-Befund 7).

WARUM: Der alte Selbsttest der Wache prüfte nur Einzelfunktionen; main(), band_abgleich(), satz_abgleich() und die Verdrahtung liefen im Test NIE. Vier echte Verdrahtungs-
Fehler (main ohne `fest`, die alte 7-WT-Rechnung statt ist_schnell_zu_spaet, der Befund zur kaputten Zusage gestrichen, band_abgleich ohne «danach») blieben grün — und der Aufseher
startet SCHARF nur nach grünem Selbsttest. Dieses Modul lässt main() / main_band() Tag für Tag gegen einen Mini-Shop laufen (kein Netz, alle Ausgabedateien in einem Wegwerf-Ordner,
nie dropship/, nie der echte Shop) und prüft Band, Satz, Hinweis-Metafeld, Ledger und die französische Übersetzung.

  Tor zu / Tor offen / Zusage frei  ×  08.12., 15.12., 16.12., 21.12. (vor/nach 12 Uhr), 22.12., 23.12., 24.12., 25.12., 26.12.
  + Rückbau-Absturz (Tor offen, Lauf fällt aus), kaputte Zusage, leeres «danach», fehlender Block, verzögerte Übersetzungs-Quelle, Trockenlauf, Zeitgenau-Modus --band,
    Kassen-Regel-Wächter.

Aufruf: python3 automation/test_anlass_lauf.py   (Exit 0 = alles grün)   ·   aus der Wache: test_anlass_lauf.laufe(modul) → (Zahl der Prüfungen, [Fehlertexte])
"""
import contextlib
import copy
import datetime as dt
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

D = dt.date
THEME_ID = "gid://shopify/OnlineStoreTheme/999"
KASSEN_TEILE = ()      # setzt laufe(): die Zeilenstücke der Kassen-Rechnung aus dem Wache-Modul
SEKTION = "header_announcements_9jGBFp"
ALT_DE = "🎄 Geschenke ab Schweizer Lager: Plüsch & Spielzeug meist in 2–3 Werktagen bei dir (genaues Lieferdatum auf der Produktseite)"
ALT_FR = "🎄 Cadeaux depuis l’entrepôt suisse : peluches et jouets en général chez vous en 2–3 jours ouvrés (date de livraison exacte sur la fiche produit)"
LINK_DE = "/collections/spielzeug-ch-lager"
LINK_FR = "/fr/collections/spielzeug-ch-lager"
BLOECKE = [("ls_announce_3", "🇨🇭 Schweizer Shop · TWINT · Klarna (Rechnung)", ""),
           ("ls_announce_xmas", ALT_DE, LINK_DE),
           ("ls_announce_gk", "🎁 Geschenkkarte ab CHF 25 – kommt sofort per E-Mail, ideal für kurzfristige Geschenke", "/products/luxestyle-gutschein"),
           ("ls_announce_1", "Lieferung nur in die Schweiz & nach Liechtenstein", ""),
           ("ls_announce_2", "–10% auf deine erste Bestellung mit Code WELCOME10", ""),
           ("ls_announce_4", "Kostüme ab Schweizer Lager – für Partys und die Fasnacht ab 11.11. (Lieferdatum auf der Produktseite)", "/collections/kostueme-ch-lager"),
           ("ls_announce_5", "Mengenrabatt bei ausgewählten Artikeln", "")]
MUTATIONEN = ("collectionUpdate", "collectionReorderProducts", "themeFilesUpsert", "metafieldsSet", "metafieldsDelete", "translationsRegister", "tagsAdd", "tagsRemove")


def digest(t):
    return hashlib.sha256((t or "").encode("utf-8")).hexdigest()


class Shop:
    """Ein Mini-Shopify mit genau den Abfragen der Wache. Unbekannte Abfragen landen in self.unbekannt (der Test verlangt: leer)."""

    def __init__(self, tab, satz_live=True):
        self.aufrufe = []            # Namen der Mutationen, in Reihenfolge
        self.unbekannt = []
        self.metafeld = None
        self.fr_lag, self._fr_alt, self._fr_stehen = 0, None, 0
        self.fr_fehler = None         # Text → translationsRegister liefert userErrors
        self.fr_ignorieren = False    # translationsRegister antwortet ohne Fehler, speichert aber nichts
        self.kassen_teile_fehlen = []  # Zeilenstücke, die im product.json fehlen sollen
        self.colls = {}
        for h in self._handles(tab):
            ist_dauer = h in (tab.get("kaufbar_dauerhaft") or [])
            prods = []
            for i in range(30):
                schnell = i >= 18                               # die 12 Lager-Artikel stehen hinten → die Wache muss sortieren
                prods.append({"id": f"gid://shopify/Product/{h}-{i}", "title": f"{h} Artikel {i}", "status": "ACTIVE",
                              "tags": ["ch-lager", "profil-ch-lager"] if schnell else ["cj-real"], "productType": "", "options": [{"name": "Title"}],
                              "totalInventory": 20, "tracksInventory": True,
                              "variants": {"nodes": [{"sku": f"fortura-{i}" if schnell else f"CJ-{i}", "deliveryProfile": {"name": "CH-Lager" if schnell else "General profile"}}]}})
            self.colls[h] = {"id": f"gid://shopify/Collection/{h}", "title": h, "sortOrder": "MANUAL" if ist_dauer else "BEST_SELLING",
                             "descriptionHtml": f"<p>Beschreibung {h}.</p>", "products": prods}
        z = tab["anlaesse"]
        self.satz_text = next(a["satz"]["text"] for a in z if a["handle"] == "weihnachten-2026" and a.get("satz"))
        if satz_live:                                            # Stand des Live-Shops vom 08.12.: der datumlose Satz steht schon in beiden Kollektionen
            for h in ("spielzeug-ch-lager", "weihnachten-2026"):
                self.colls[h]["descriptionHtml"] += f'<p data-lux-anlass="weihnachten">{self.satz_text}</p>'
        self.theme = {"sections/header-group.json": self._kopfleiste(),
                      "templates/product.json": self._product_json()}
        self.fr = {}                                              # Schlüssel → {"value", "digest"}
        for k, c in self._inhalt().items():
            wert = ALT_FR if (".ls_announce_xmas.text:" in k) else (LINK_FR if ".ls_announce_xmas.link:" in k else "FR:" + c["value"])
            self.fr[k] = {"value": wert, "digest": c["digest"]}

    # ---- Aufbau
    @staticmethod
    def _handles(tab):
        hs = set()
        for a in tab["anlaesse"]:
            hs.add(a["handle"])
            hs.update(a.get("link_kandidaten") or [])
            hs.update((a.get("satz") or {}).get("kollektionen") or [])
        hs.update(tab.get("kaufbar_dauerhaft") or [])
        return sorted(hs)

    @staticmethod
    def _kopfleiste():
        bl = {b: {"type": "_announcement", "settings": {"text": t, "link": l, "font": "var(--font-subheading--family)"}, "blocks": {}} for b, t, l in BLOECKE}
        j = {"sections": {SEKTION: {"type": "header-announcements", "blocks": bl, "block_order": [b for b, _, _ in BLOECKE], "name": "t:names.announcement_bar", "settings": {"speed": 6}},
                          "andere": {"type": "x"}}, "order": [SEKTION, "andere"]}
        return "/* kopf */\n" + json.dumps(j, ensure_ascii=False, indent=2) + "\n"

    def _product_json(self):
        return "LUX-ANLASS-HINWEIS metafields.luxe.anlass_hinweis profil-ch-lager " + " ".join(t for t in KASSEN_TEILE if t not in self.kassen_teile_fehlen)

    def bloecke(self):
        raw = self.theme["sections/header-group.json"]
        j = json.loads(raw[raw.find("{", raw.find("*/")):])
        return j["sections"][SEKTION]

    def _inhalt(self):
        out = {}
        for b, blk in self.bloecke()["blocks"].items():
            for feld in ("text", "link"):
                v = blk["settings"].get(feld, "")
                if v:
                    out[f"section.sections/header-group.json.{SEKTION}.{b}.{feld}:{hashlib.sha1((b + feld).encode()).hexdigest()[:13]}"] = {"value": v, "digest": digest(v)}
        return out

    # ---- Zustand lesen (für die Prüfungen)
    def band(self, block="ls_announce_xmas"):
        bl = self.bloecke()["blocks"].get(block)
        return None if bl is None else (bl["settings"].get("text", ""), bl["settings"].get("link", ""))

    def block_entfernen(self, block="ls_announce_xmas"):
        """Was die Erinnerung am 25.12. (weihnachten_banner_0312.py --zurueck) tut: Block und block_order-Eintrag heraus."""
        raw = self.theme["sections/header-group.json"]
        k = raw.find("{", raw.find("*/"))
        j = json.loads(raw[k:])
        s = j["sections"][SEKTION]
        s["blocks"].pop(block, None)
        if block in s["block_order"]:
            s["block_order"].remove(block)
        self.theme["sections/header-group.json"] = raw[:k] + json.dumps(j, ensure_ascii=False, indent=2) + "\n"

    def fr_stand(self, block="ls_announce_xmas", feld="text"):
        """(Wert, outdated) der FR-Übersetzung, oder None."""
        for k, c in self._inhalt().items():
            if f".{block}.{feld}:" in k:
                t = self.fr.get(k)
                return None if t is None else (t["value"], t["digest"] != c["digest"])
        return None

    def satz(self, h):
        m = re.search(r'<p data-lux-anlass="weihnachten">(.*?)</p>', self.colls[h]["descriptionHtml"], re.S)
        return m.group(1) if m else None

    # ---- die Abfragen
    def gql(self, q, v=None):
        v = v or {}
        qs = " ".join(q.split())
        if "collectionByHandle" in qs and "descriptionHtml" in qs:
            c = self.colls.get(v["h"])
            return {"collectionByHandle": {"id": c["id"], "descriptionHtml": c["descriptionHtml"]} if c else None}
        if "collectionByHandle" in qs and "sortOrder" in qs:
            c = self.colls.get(v["h"])
            return {"collectionByHandle": {"id": c["id"], "title": c["title"], "sortOrder": c["sortOrder"]} if c else None}
        if "collection(id:$id)" in qs and "sortKey:COLLECTION_DEFAULT" in qs:
            c = next(x for x in self.colls.values() if x["id"] == v["id"])
            return {"collection": {"products": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": copy.deepcopy(c["products"])}}}
        if "collectionReorderProducts" in qs:
            self.aufrufe.append("collectionReorderProducts")
            c = next(x for x in self.colls.values() if x["id"] == v["id"])
            ids = [mv["id"] for mv in v["m"]]
            c["products"] = [p for i in ids for p in c["products"] if p["id"] == i] + [p for p in c["products"] if p["id"] not in ids]
            return {"collectionReorderProducts": {"job": {"id": "gid://shopify/Job/1", "done": True}, "userErrors": []}}
        if "job(id:$id)" in qs:
            return {"job": {"done": True}}
        if "collectionUpdate" in qs:
            self.aufrufe.append("collectionUpdate")
            i = v["i"]
            c = next(x for x in self.colls.values() if x["id"] == i["id"])
            if "sortOrder" in i:
                c["sortOrder"] = i["sortOrder"]
            if "descriptionHtml" in i:
                c["descriptionHtml"] = i["descriptionHtml"]
            return {"collectionUpdate": {"collection": {"descriptionHtml": c["descriptionHtml"]}, "userErrors": []}}
        if qs == "{ shop { id } }":
            return {"shop": {"id": "gid://shopify/Shop/1"}}
        if "metafield(namespace" in qs:
            return {"shop": {"metafield": copy.deepcopy(self.metafeld)}}
        if "metafieldsSet" in qs:
            self.aufrufe.append("metafieldsSet")
            self.metafeld = {"value": v["m"][0]["value"], "updatedAt": "2026-12-08T10:00:00Z"}
            return {"metafieldsSet": {"metafields": [{"key": "anlass_hinweis"}], "userErrors": []}}
        if "metafieldsDelete" in qs:
            self.aufrufe.append("metafieldsDelete")
            self.metafeld = None
            return {"metafieldsDelete": {"deletedMetafields": [{"key": "anlass_hinweis"}], "userErrors": []}}
        if "theme(id:$id)" in qs and "filenames" in qs:
            name = re.search(r'filenames:\["([^"]+)"\]', qs).group(1)
            inhalt = self.theme[name] if name != "templates/product.json" else self._product_json()
            return {"theme": {"role": "MAIN", "files": {"nodes": [{"body": {"content": inhalt}}]}}}
        if "themeFilesUpsert" in qs:
            self.aufrufe.append("themeFilesUpsert")
            f = v["files"][0]
            self._fr_alt = self._inhalt()
            self.theme[f["filename"]] = f["body"]["value"]
            self._fr_stehen = self.fr_lag
            return {"themeFilesUpsert": {"upsertedThemeFiles": [{"filename": f["filename"]}], "userErrors": []}}
        if "products(first:250, after:$c, query:$q)" in qs:
            return {"products": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": []}}
        if "translatableResource" in qs:
            if v.get("i") != f"gid://shopify/OnlineStoreThemeSectionGroup/header-group?theme_id={THEME_ID.rsplit('/', 1)[-1]}":
                self.unbekannt.append("translatableResource: falsche Ressource " + str(v.get("i")))
            inhalt = self._inhalt()
            if self._fr_stehen > 0:                                 # verzögerte Übersetzungs-Quelle: noch der alte Stand
                self._fr_stehen -= 1
                inhalt = self._fr_alt
            return {"translatableResource": {
                "translatableContent": [{"key": k, "value": c["value"], "digest": c["digest"]} for k, c in inhalt.items()],
                "translations": [{"key": k, "value": t["value"], "outdated": t["digest"] != (inhalt.get(k) or {}).get("digest")} for k, t in self.fr.items()]}}
        if "translationsRegister" in qs:
            self.aufrufe.append("translationsRegister")
            if v.get("i") != f"gid://shopify/OnlineStoreThemeSectionGroup/header-group?theme_id={THEME_ID.rsplit('/', 1)[-1]}":
                self.unbekannt.append("translationsRegister: falsche Ressource " + str(v.get("i")))
            if self.fr_fehler:
                return {"translationsRegister": {"userErrors": [{"message": self.fr_fehler, "field": ["translations"]}]}}
            inhalt = self._inhalt()
            if self.fr_ignorieren:
                return {"translationsRegister": {"userErrors": []}}
            for t in v["t"]:
                c = inhalt.get(t["key"])
                if c is None or c["digest"] != t["translatableContentDigest"] or t["locale"] != "fr":
                    return {"translationsRegister": {"userErrors": [{"message": "Translatable content hash is invalid", "field": ["translations", "0"]}]}}
            for t in v["t"]:
                self.fr[t["key"]] = {"value": t["value"], "digest": t["translatableContentDigest"]}
            return {"translationsRegister": {"userErrors": []}}
        self.unbekannt.append(qs[:80])
        return {}


class Umgebung:
    """Setzt die Modul-Globals der Wache auf Wegwerf-Pfade, schaltet das Warten ab und stellt alles wieder her."""

    def __init__(self, m, scharf=True, tor=None):
        self.m, self.scharf, self.tor = m, scharf, tor

    def __enter__(self):
        m = self.m
        self.ordner = tempfile.mkdtemp(prefix="anlass_lauf_")
        self.alt = {k: getattr(m, k) for k in ("SCHARF", "THEME", "LEDGER", "LEDGER_BAND", "LEDGER_SATZ", "LEDGER_ZUBEHOER", "LEDGER_FRONT", "BERICHT", "STAND_HINWEIS", "PROBE_TOR", "SICHERUNG_DIR")}
        for k, n in (("LEDGER", "sort.tsv"), ("LEDGER_BAND", "band.tsv"), ("LEDGER_SATZ", "satz.tsv"), ("LEDGER_ZUBEHOER", "zub.tsv"), ("LEDGER_FRONT", "front.tsv"),
                     ("BERICHT", "bericht.md"), ("STAND_HINWEIS", "hinweis.json"), ("PROBE_TOR", "tor.json")):
            setattr(m, k, os.path.join(self.ordner, n))
        m.SICHERUNG_DIR = self.ordner
        m.SCHARF, m.THEME = self.scharf, THEME_ID
        if self.tor is not None:
            open(m.PROBE_TOR, "w", encoding="utf-8").write(self.tor)
        self.sleep = m.time.sleep
        m.time.sleep = lambda s: None
        return self

    def __exit__(self, *a):
        for k, v in self.alt.items():
            setattr(self.m, k, v)
        self.m.time.sleep = self.sleep
        shutil.rmtree(self.ordner, ignore_errors=True)

    def ledger(self, name="LEDGER_BAND"):
        p = getattr(self.m, name)
        return [z.rstrip("\n").split("\t") for z in open(p, encoding="utf-8")] if os.path.exists(p) else []

    def bericht(self):
        p = self.m.BERICHT
        return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


class Pruefer:
    def __init__(self):
        self.n, self.fehler = 0, []

    def __call__(self, name, ist, soll):
        self.n += 1
        if ist != soll:
            self.fehler.append(f"{name}: {str(ist)[:200]!r} ≠ {str(soll)[:200]!r}")


def lauf(m, shop, tab, jetzt, modus="main"):
    """Ein Lauf der Wache → (Rückgabecode, Ausgabe-Text)."""
    puffer = io.StringIO()
    with contextlib.redirect_stdout(puffer):
        rc = m.main_band(gql=shop.gql, tab=tab, jetzt=jetzt) if modus == "band" else m.main(gql=shop.gql, tab=tab, jetzt=jetzt)
    return rc, puffer.getvalue()


def band_anlass(tab):
    return next(a for a in tab["anlaesse"] if a["handle"] == "weihnachten-2026" and a.get("band"))


def befund_zeilen(ausgabe):
    return [z for z in ausgabe.splitlines() if z.startswith("⚠️")]


# erwartete Texte: aus der Config (Wortlaut = Sache der Config), die DATEN aus der Kassen-Regel von Hand eingesetzt (Orakel, nicht aus dem Code der Wache)
FELDER_FREI = {"schnell_bis_text": "Mo, 21. Dez.", "schluss_text": "12 Uhr", "kassen_bis_text": "24. Dez.",
               "schnell_bis_text_fr": "lun. 21 déc.", "schluss_text_fr": "12 h", "kassen_bis_text_fr": "24 déc."}
FELDER_TOR = {"schnell_bis_text": "Di, 15. Dez.", "schluss_text": "12 Uhr", "kassen_bis_text": "18. Dez.",
              "schnell_bis_text_fr": "mar. 15 déc.", "schluss_text_fr": "12 h", "kassen_bis_text_fr": "18 déc."}


def erwartung(tab, gate):
    """gate zu | tor | frei → dict der erwarteten Texte je Phase."""
    b = next(a for a in tab["anlaesse"] if a["handle"] == "weihnachten-2026" and a.get("band"))
    cfg, satz = b["band"], b["satz"]
    felder = FELDER_FREI if gate == "frei" else FELDER_TOR
    datum = gate in ("tor", "frei")
    return {"end": (cfg["text_datum"].format(**felder) if datum else cfg["text"], cfg["link"]),
            "end_fr": (cfg["text_datum_fr"].format(**felder) if datum else cfg["text_fr"], fr_link(cfg["link"])),
            "danach": (cfg["danach"]["text"], cfg["danach"]["link"]),
            "danach_fr": (cfg["danach_fr"]["text"], cfg["danach_fr"]["link"]),
            "satz_end": satz["text_datum"].format(**felder) if datum else satz["text"],
            "schnell_bis": "20261221" if gate == "frei" else "20261215"}


def fr_link(l):
    return "/fr" + l if l.startswith("/") and not l.startswith("/fr/") else l


# Stichtage der Tagesfolge (Schweizer Zeit) und die Phase, die für jede Sperre gilt — VON HAND festgelegt (Kassen-Regel), nicht aus dem Code der Wache:
#   zu/tor: Endspurt bis Di 15.12. 12 Uhr (vorsichtige Kalibrierung 7 WT) · frei: bis Mo 21.12. 12 Uhr (Kassen-Tag) · danach bis zum 24.12. · ab 25.12. nach dem Anlass
TAGE = [(dt.datetime(2026, 12, 8, 10, 0), "end"), (dt.datetime(2026, 12, 15, 9, 0), "end"), (dt.datetime(2026, 12, 15, 14, 0), "p15n"),
        (dt.datetime(2026, 12, 16, 9, 0), "p16"), (dt.datetime(2026, 12, 21, 11, 0), "p21v"), (dt.datetime(2026, 12, 21, 12, 30), "danach"),
        (dt.datetime(2026, 12, 22, 9, 0), "danach"), (dt.datetime(2026, 12, 23, 9, 0), "danach"), (dt.datetime(2026, 12, 24, 9, 0), "danach"),
        (dt.datetime(2026, 12, 25, 8, 0), "nach"), (dt.datetime(2026, 12, 26, 8, 0), "nach")]


def phase(gate, kennung):
    if kennung in ("danach", "nach", "end"):
        return kennung
    if kennung == "p15n":                                  # Di 15.12. 14 Uhr: nach dem Bestellschluss der vorsichtigen Kalibrierung
        return "end" if gate == "frei" else "danach"
    if kennung in ("p16", "p21v"):                         # Mi 16.12. / Mo 21.12. 11 Uhr: nur mit freigegebener Zusage noch im Endspurt
        return "end" if gate == "frei" else "danach"
    raise ValueError(kennung)


def tagesfolge(m, pr, tab0, gate):
    """Die Tage 08.12.–26.12. nacheinander gegen DENSELBEN Shop (zustandsbehaftet wie in Wirklichkeit)."""
    tab = copy.deepcopy(tab0)
    tab["schnell_bis_zusage"]["2026-12-24"]["frei"] = (gate == "frei")
    tab["hinweisbox_datum"] = False
    e = erwartung(tab, gate)
    shop = Shop(tab)
    with Umgebung(m, tor='{"ok": true}' if gate == "tor" else None) as u:
        for jetzt, kennung in TAGE:
            ph = phase(gate, kennung)
            if ph == "nach" and shop.band() is not None and jetzt.day == 25:
                shop.block_entfernen()                          # 25.12. 07:00 UTC: die Erinnerung baut den Block aus (weihnachten_banner_0312.py --zurueck)
            rc, aus = lauf(m, shop, tab, jetzt)
            t = f"[{gate} {jetzt:%d.%m. %H:%M}]"
            if jetzt.day == 8:
                pr(f"{t} Reihenfolge: das Band wird VOR der Sortierung geschrieben (das Zeitlimit des Aufsehers darf es nicht verhindern)",
                   shop.aufrufe.index("themeFilesUpsert") < shop.aufrufe.index("collectionReorderProducts"), True)
            befunde = befund_zeilen(aus)
            pr(f"{t} sauberer Lauf ohne Befund", befunde, [])
            pr(f"{t} Rückgabecode 0", rc, 0)
            pr(f"{t} keine unbekannte Abfrage", shop.unbekannt, [])
            if ph == "end":
                pr(f"{t} Band = Endspurt-Text + Link", shop.band(), e["end"])
                pr(f"{t} FR-Band = Endspurt, nicht veraltet", shop.fr_stand("ls_announce_xmas", "text"), (e["end_fr"][0], False))
                pr(f"{t} FR-Link nicht veraltet", shop.fr_stand("ls_announce_xmas", "link"), (LINK_FR, False))
                for h in ("spielzeug-ch-lager", "weihnachten-2026"):
                    pr(f"{t} Satz {h} = Endspurt-Text", shop.satz(h), e["satz_end"])
            elif ph == "danach":
                pr(f"{t} Band = «danach»-Text (nie der Alt-Text)", shop.band(), e["danach"])
                pr(f"{t} FR-Band = «danach_fr», nicht veraltet", shop.fr_stand("ls_announce_xmas", "text"), (e["danach_fr"][0], False))
                pr(f"{t} FR-Link nicht veraltet", shop.fr_stand("ls_announce_xmas", "link"), (LINK_FR, False))
                for h in ("spielzeug-ch-lager", "weihnachten-2026"):
                    pr(f"{t} Satz {h} entfernt", shop.satz(h), None)
            else:
                pr(f"{t} Block nach dem Anlass entfernt, kein «fehlt»-Befund", shop.band(), None)
            # Hinweis-Metafeld (Hinweisbox): nie ein Datum (hinweisbox_datum false); nach dem Anlass gelöscht
            if ph == "nach":
                pr(f"{t} Metafeld nach dem Anlass gelöscht", shop.metafeld, None)
            else:
                mf = json.loads(shop.metafeld["value"])["hinweise"]
                w = next(x for x in mf if x["tag"] == "weihnachten")
                pr(f"{t} Hinweisbox zeigt kein Datum (mit_datum false)", [x["mit_datum"] for x in mf], [False] * len(mf))
                pr(f"{t} Hinweis: schnell_bis (Zahl) = {e['schnell_bis']}", w["schnell_bis"], e["schnell_bis"])
            # Bericht: «auch Schweizer Lager zu spät» (Verdrahtungs-Mutant: alte Rechnung statt ist_schnell_zu_spaet)
            zu_spaet = "auch Schweizer Lager zu spät" in u.bericht()
            if gate == "frei" and kennung in ("p16", "p21v"):
                pr(f"{t} Bericht: Lager NICHT «zu spät» (die Zusage trägt bis Mo 21.12.)", zu_spaet, False)
            if (gate == "frei" and kennung == "danach" and jetzt.day == 22) or (gate in ("zu", "tor") and kennung in ("p16", "p21v")):
                pr(f"{t} Bericht: Lager «zu spät»", zu_spaet, True)
        # Ledger am Ende: Band und FR je «vorher» + «zurueck»
        zeilen = [z for z in u.ledger() if z[1].startswith("weihnachten-2026:ls_announce_xmas")]
        arten = [(z[1].split(":")[-1] if z[1].endswith(":fr") else "de", z[2]) for z in zeilen]
        pr(f"[{gate}] Ledger Band: vorher + zurueck (de und fr)", sorted(arten), sorted([("de", "vorher"), ("de", "zurueck"), ("fr", "vorher"), ("fr", "zurueck")]))
        vorher = {("fr" if z[1].endswith(":fr") else "de"): z[3:] for z in zeilen if z[2] == "vorher"}
        pr(f"[{gate}] Ledger merkt den alten deutschen Stand", vorher.get("de"), [ALT_DE, LINK_DE])
        pr(f"[{gate}] Ledger merkt den alten französischen Stand", vorher.get("fr"), [ALT_FR, LINK_FR])
        for h in ("spielzeug-ch-lager", "weihnachten-2026"):
            sz = [z for z in u.ledger("LEDGER_SATZ") if z[1] == f"{h}:satz"]
            pr(f"[{gate}] Satz-Ledger {h}: zurueck (der Satz wurde entfernt)", [z[2] for z in sz][-1:], ["zurueck"])


def dauerhafte_faelle(m, pr, tab0):
    """Einzelfälle rund um den Tageslauf."""
    # ---- Rückbau-Absturz (Befund 6): Tor offen, der Lauf fällt vom 09.12. bis 25.12. aus → am 26.12. räumt er trotzdem ab
    tab = copy.deepcopy(tab0)
    shop = Shop(tab)
    with Umgebung(m, tor='{"ok": true}') as u:
        lauf(m, shop, tab, dt.datetime(2026, 12, 8, 10, 0))
        pr("Rückbau-Absturz: am 08.12. steht der Datums-Satz", "Di, 15. Dez., 12 Uhr" in (shop.satz("weihnachten-2026") or ""), True)
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 26, 8, 0))
        pr("Rückbau-Absturz: Tor OFFEN, Lauf 26.12.: kein «Rückbau gescheitert»", [z for z in befund_zeilen(aus) if "gescheitert" in z], [])
        pr("Rückbau-Absturz: der Satz ist nach dem Anlass weg (beide Kollektionen)", (shop.satz("spielzeug-ch-lager"), shop.satz("weihnachten-2026")), (None, None))
        pr("Rückbau-Absturz: das Band trägt «danach», nicht den Endspurt-Text", shop.band(), (band_anlass(tab)["band"]["danach"]["text"], LINK_DE))
        pr("Rückbau-Absturz: Rückgabecode 0", rc, 0)
    # ---- danach OHNE Ledger-«vorher» wirkt trotzdem (Befund 8)
    tab = copy.deepcopy(tab0)
    shop = Shop(tab)
    with Umgebung(m) as u:
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 18, 9, 0))        # erster Lauf überhaupt: schon nach dem Endspurt, kein «vorher» im Ledger
        pr("danach ohne Ledger: Band trägt «danach»", shop.band(), (band_anlass(tab)["band"]["danach"]["text"], LINK_DE))
        pr("danach ohne Ledger: FR trägt «danach_fr»", shop.fr_stand()[1], False)
        pr("danach ohne Ledger: Satz entfernt", shop.satz("weihnachten-2026"), None)
        pr("danach ohne Ledger: sauberer Lauf", befund_zeilen(aus), [])
        n = len(shop.aufrufe)
        lauf(m, shop, tab, dt.datetime(2026, 12, 19, 9, 0))                  # idempotent: zweiter Lauf schreibt am Band nichts
        pr("danach: zweiter Lauf ändert am Band nichts", [a for a in shop.aufrufe[n:] if a in ("themeFilesUpsert", "translationsRegister")], [])
    # ---- leeres «danach» (Befund 8): Befund, kein stiller Rückfall auf den Alt-Text
    for kaputt in ({}, None, {"text": "   "}):
        tab = copy.deepcopy(tab0)
        shop = Shop(tab)
        with Umgebung(m) as u:
            lauf(m, shop, tab, dt.datetime(2026, 12, 15, 9, 0))
            band_anlass(tab)["band"]["danach"] = kaputt
            rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 16, 9, 0))
            pr(f"danach {kaputt!r}: Befund «danach»", any("«danach»" in z for z in befund_zeilen(aus)), True)
            pr(f"danach {kaputt!r}: Rückgabecode 1", rc, 1)
            pr(f"danach {kaputt!r}: das Band fällt NICHT auf den Alt-Text zurück", "2–3 Werktagen" in shop.band()[0], False)
    tab = copy.deepcopy(tab0)
    del band_anlass(tab)["band"]["danach"]
    shop = Shop(tab)
    with Umgebung(m) as u:                                                   # kein «danach» in der Config → Altverhalten (Alt-Stand aus dem Ledger), ohne Befund
        lauf(m, shop, tab, dt.datetime(2026, 12, 15, 9, 0))
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 16, 9, 0))
        pr("kein «danach» in der Config: Alt-Stand kommt zurück", shop.band(), (ALT_DE, LINK_DE))
        pr("kein «danach» in der Config: der alte FR-Stand kommt mit zurück (frisch)", shop.fr_stand(), (ALT_FR, False))
    # ---- kaputte Zusage: genau EIN Befund (13 Anlass-Zeilen teilen das Datum), kein Datum, Lauf läuft weiter
    for name, mod, stichwort in (("Datum im Vorjahr", lambda t: t["schnell_bis_zusage"]["2026-12-24"].update(bis="2025-12-22", frei=True), "Tippfehler"),
                                 ("Eintrag als Text", lambda t: t["schnell_bis_zusage"].update({"2026-12-24": "2026-12-22"}), "kein Objekt"),
                                 ("schnell_bis_zusage als Text", lambda t: t.update(schnell_bis_zusage="x"), "kein Objekt"),
                                 ("Schlüssel ohne Anlass", lambda t: t["schnell_bis_zusage"].update({"2026-12-25": {"bis": "2026-12-20", "frei": True}}), "passt zu keinem Anlass")):
        tab = copy.deepcopy(tab0)
        mod(tab)
        shop = Shop(tab)
        with Umgebung(m) as u:
            rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 8, 10, 0))
            z = [x for x in befund_zeilen(aus) if "schnell_bis_zusage" in x]
            pr(f"Zusage kaputt ({name}): genau EIN Befund", len(z), 1)
            pr(f"Zusage kaputt ({name}): der Befund nennt die Ursache «{stichwort}»", stichwort in " ".join(z), True)
            pr(f"Zusage kaputt ({name}): Rückgabecode 1", rc, 1)
            pr(f"Zusage kaputt ({name}): kein Datum auf dem Band (vorsichtig)", shop.band(), (band_anlass(tab)["band"]["text"], LINK_DE))
    # ---- fehlender Block: vor dem Anlass Befund, nach dem Anlass erledigt (Befund 9)
    tab = copy.deepcopy(tab0)
    shop = Shop(tab)
    shop.block_entfernen()
    with Umgebung(m) as u:
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 10, 9, 0))
        pr("Block fehlt vor dem Anlass: Befund", any("ls_announce_xmas fehlt" in z for z in befund_zeilen(aus)), True)
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 26, 9, 0))
        pr("Block fehlt nach dem Anlass: erledigt, kein Befund", [z for z in befund_zeilen(aus) if "fehlt" in z], [])
        pr("Block fehlt nach dem Anlass: Rückgabecode 0", rc, 0)
    # ---- verzögerte Übersetzungs-Quelle: die Wache wartet, registriert mit dem frischen Digest (nicht dem alten)
    tab = copy.deepcopy(tab0)
    shop = Shop(tab)
    shop.fr_lag = 2
    with Umgebung(m) as u:
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 8, 10, 0))
        pr("FR-Quelle verzögert: FR am Ende frisch registriert", shop.fr_stand()[1], False)
        pr("FR-Quelle verzögert: sauberer Lauf", befund_zeilen(aus), [])
    # ---- FR-Registrierung scheitert → Befund, DE-Stand bleibt
    tab = copy.deepcopy(tab0)
    shop = Shop(tab)
    shop.fr_fehler = "Quota"
    with Umgebung(m) as u:
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 8, 10, 0))
        pr("FR-Fehler: Befund «FR»", any("FR" in z and "nicht registriert" in z for z in befund_zeilen(aus)), True)
        pr("FR-Fehler: Rückgabecode 1", rc, 1)
        shop.fr_fehler = None
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 9, 10, 0))      # nächster Lauf heilt (idempotent)
        pr("FR-Fehler: der nächste Lauf registriert nach", (shop.fr_stand()[1], befund_zeilen(aus)), (False, []))
    # ---- Trockenlauf (SCHARF aus): nichts wird geschrieben
    tab = copy.deepcopy(tab0)
    tab["schnell_bis_zusage"]["2026-12-24"]["frei"] = True
    shop = Shop(tab)
    with Umgebung(m, scharf=False) as u:
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 8, 10, 0))
        pr("Trockenlauf: keine einzige Schreib-Abfrage", [a for a in shop.aufrufe if a in MUTATIONEN], [])
        pr("Trockenlauf: Band unverändert (Alt-Text)", shop.band(), (ALT_DE, LINK_DE))
        pr("Trockenlauf: meldet «Band ≠ Soll» (Rückgabecode 1)", (rc, any("Band ≠ Soll" in z for z in befund_zeilen(aus))), (1, True))
        pr("Trockenlauf: keine Ledger-Zeile", u.ledger(), [])
    # ---- Zeitgenau-Modus --band: nur Band + Satz + FR, keine Sortierung, kein Metafeld, kein Tag-Abgleich
    tab = copy.deepcopy(tab0)
    tab["schnell_bis_zusage"]["2026-12-24"]["frei"] = True
    shop = Shop(tab)
    e = erwartung(tab, "frei")
    with Umgebung(m) as u:
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 21, 11, 59), modus="band")
        pr("--band 21.12. 11:59: Band = Endspurt mit Datum", shop.band(), e["end"])
        pr("--band 21.12. 11:59: FR frisch", shop.fr_stand(), (e["end_fr"][0], False))
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 21, 12, 0), modus="band")
        pr("--band 21.12. 12:00: Band = «danach» (zeitgenau zum Bestellschluss)", shop.band(), e["danach"])
        pr("--band 21.12. 12:00: FR = «danach_fr»", shop.fr_stand(), (e["danach_fr"][0], False))
        pr("--band: Satz entfernt", (shop.satz("spielzeug-ch-lager"), shop.satz("weihnachten-2026")), (None, None))
        pr("--band: nur Theme/Satz/FR geschrieben — keine Sortierung, kein Metafeld, kein Tag", sorted(set(shop.aufrufe) - {"themeFilesUpsert", "collectionUpdate", "translationsRegister"}), [])
        pr("--band: Rückgabecode 0 und Ausgabezeile", (rc, "ANLASS-BAND:" in aus and "ANLASS-DATUM:" in aus), (0, True))
        pr("--band: keine unbekannte Abfrage", shop.unbekannt, [])
    shop = Shop(tab)
    with Umgebung(m, scharf=False) as u:                                      # Trockenlauf des Zeitgenau-Modus
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 21, 12, 5), modus="band")
        pr("--band Trockenlauf: nichts geschrieben", [a for a in shop.aufrufe if a in MUTATIONEN], [])
        pr("--band Trockenlauf: meldet, dass SCHARF=1 umstellen würde", (rc, any("SCHARF=1" in z for z in befund_zeilen(aus))), (1, True))
    # ---- Kassen-Regel-Wächter: ein Datum steht auf der Seite, die Rechnung im Live-Theme hat sich geändert → Befund; ohne Datum kein Alarm
    tab = copy.deepcopy(tab0)
    tab["schnell_bis_zusage"]["2026-12-24"]["frei"] = True
    shop = Shop(tab)
    shop.kassen_teile_fehlen = [m.KASSEN_REGEL_TEILE[2]]
    with Umgebung(m) as u:
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 8, 10, 0))
        pr("Kassen-Wächter: Datum an + Regel geändert → Befund", any("Kassen-Rechnung" in z for z in befund_zeilen(aus)), True)
        pr("Kassen-Wächter: Rückgabecode 1", rc, 1)
    tab = copy.deepcopy(tab0)
    shop = Shop(tab)
    shop.kassen_teile_fehlen = [m.KASSEN_REGEL_TEILE[2]]
    with Umgebung(m) as u:
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 8, 10, 0))
        pr("Kassen-Wächter: kein Datum auf der Seite → kein Alarm", [z for z in befund_zeilen(aus) if "Kassen-Rechnung" in z], [])
    # ---- die Kopfleisten-Datei ist kaputt (kein JSON): der Lauf stürzt nicht ab, er meldet «gescheitert» (vor dem Anlass und im Rückbau nach dem Anlass)
    for tag, wo in ((dt.datetime(2026, 12, 8, 10, 0), "Band/Satz gescheitert"), (dt.datetime(2026, 12, 26, 8, 0), "Rückbau gescheitert")):
        tab = copy.deepcopy(tab0)
        shop = Shop(tab)
        shop.theme["sections/header-group.json"] = "{kaputt"
        with Umgebung(m) as u:
            rc, aus = lauf(m, shop, tab, tag)
            pr(f"Kopfleiste kaputt ({tag:%d.%m.}): Befund «{wo}», Rückgabecode 1", (rc, any(wo.split()[-2] in z and "gescheitert" in z for z in befund_zeilen(aus))), (1, True))
    # ---- --band: auch der Zeitgenau-Modus prüft die Kassen-Rechnung, sobald ein Datum auf der Seite steht
    tab = copy.deepcopy(tab0)
    tab["schnell_bis_zusage"]["2026-12-24"]["frei"] = True
    shop = Shop(tab)
    shop.kassen_teile_fehlen = [m.KASSEN_REGEL_TEILE[1]]
    with Umgebung(m) as u:
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 20, 9, 0), modus="band")
        pr("--band: Datum an + Kassen-Rechnung geändert → Befund", (rc, any("Kassen-Rechnung" in z for z in befund_zeilen(aus))), (1, True))
    # ---- Hinweisbox: das Datum braucht ZUSÄTZLICH den Schalter hinweisbox_datum (ihr Liquid trägt «(CH)» und «12 Uhr» nicht)
    for frei, hb, soll in ((True, False, False), (True, True, True), (False, True, False)):
        tab = copy.deepcopy(tab0)
        tab["schnell_bis_zusage"]["2026-12-24"]["frei"] = frei
        tab["hinweisbox_datum"] = hb
        shop = Shop(tab)
        with Umgebung(m) as u:
            lauf(m, shop, tab, dt.datetime(2026, 12, 8, 10, 0))
            mf = json.loads(shop.metafeld["value"])["hinweise"]
            pr(f"Hinweisbox-Datum: frei={frei}, hinweisbox_datum={hb} → mit_datum {soll}", {x["mit_datum"] for x in mf}, {soll})
    # ---- die Übersetzung wird still ignoriert (Antwort ohne Fehler, nichts gespeichert) → das Rücklesen merkt es
    tab = copy.deepcopy(tab0)
    shop = Shop(tab)
    shop.fr_ignorieren = True
    with Umgebung(m) as u:
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 8, 10, 0))
        pr("FR still ignoriert: Rücklesen schlägt an (Befund)", (rc, any("Rücklesen" in z for z in befund_zeilen(aus))), (1, True))
    # ---- FR-Trockenlauf: steht das Deutsche richtig und die Übersetzung ist veraltet, meldet der Trockenlauf es und schreibt nichts
    tab = copy.deepcopy(tab0)
    shop = Shop(tab)
    with Umgebung(m) as u:
        lauf(m, shop, tab, dt.datetime(2026, 12, 8, 10, 0))
        k = next(k for k in shop.fr if ".ls_announce_xmas.text:" in k)
        shop.fr[k]["digest"] = "veraltet"
        m.SCHARF = False
        n = len(shop.aufrufe)
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 8, 11, 0))
        pr("FR-Trockenlauf: «FR ≠ Soll» gemeldet", (rc, any("FR ≠ Soll" in z for z in befund_zeilen(aus))), (1, True))
        pr("FR-Trockenlauf: nichts geschrieben", [a for a in shop.aufrufe[n:] if a in MUTATIONEN], [])
        m.SCHARF = True
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 8, 12, 0))
        pr("FR-Heilung: SCHARF-Lauf registriert neu, danach sauber", (shop.fr_stand()[1], befund_zeilen(aus)), (False, []))
    # ---- Frisch-Start ohne vorhandenen Satz (Einfüge-Pfad), Zusage frei
    tab = copy.deepcopy(tab0)
    tab["schnell_bis_zusage"]["2026-12-24"]["frei"] = True
    shop = Shop(tab, satz_live=False)
    e = erwartung(tab, "frei")
    with Umgebung(m) as u:
        rc, aus = lauf(m, shop, tab, dt.datetime(2026, 12, 8, 10, 0))
        pr("Satz frisch eingefügt (beide Kollektionen)", (shop.satz("spielzeug-ch-lager"), shop.satz("weihnachten-2026")), (e["satz_end"], e["satz_end"]))
        pr("Satz frisch: Ledger «vorher» je Kollektion", sorted(z[1] for z in u.ledger("LEDGER_SATZ") if z[2] == "vorher"), ["spielzeug-ch-lager:satz", "weihnachten-2026:satz"])
        pr("Satz frisch: sauberer Lauf", befund_zeilen(aus), [])
        pr("Satz: das Datum nennt Schweiz, Uhrzeit und «laut Kasse»", all(x in shop.satz("weihnachten-2026") for x in ("in der Schweiz", "12 Uhr", "laut Kasse")), True)
        pr("Band-Text nennt (CH), 12 Uhr und «laut Kasse»", all(x in shop.band()[0] for x in ("(CH)", "12 Uhr", "laut Kasse")), True)
        pr("Band-Text ≤ 95 Zeichen", len(shop.band()[0]) <= 95, True)
        pr("Kein Eszett in Band und FR", ("ß" in shop.band()[0], "ß" in shop.fr_stand()[0]), (False, False))


def laufe(m):
    """Alle Fälle gegen das Wache-Modul m → (Zahl der Prüfungen, [Fehlertexte])."""
    global KASSEN_TEILE
    KASSEN_TEILE = tuple(m.KASSEN_REGEL_TEILE)
    pr = Pruefer()
    tab0 = json.load(open(m.TABELLE, encoding="utf-8"))
    for gate in ("zu", "tor", "frei"):
        tagesfolge(m, pr, tab0, gate)
    dauerhafte_faelle(m, pr, tab0)
    # --jetzt-Simulation nie mit SCHARF
    alt = m.SCHARF
    try:
        m.SCHARF = True
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                m._jetzt_aus_argv(["--jetzt=2026-12-21T12:05"])
            pr("--jetzt mit SCHARF=1 bricht ab", "kein Abbruch", "SystemExit(2)")
        except SystemExit as e:
            pr("--jetzt mit SCHARF=1 bricht ab (Exit 2)", e.code, 2)
        m.SCHARF = False
        pr("--jetzt ohne SCHARF: Simulationszeit", m._jetzt_aus_argv(["--band", "--jetzt=2026-12-21T12:05"]), dt.datetime(2026, 12, 21, 12, 5))
        pr("ohne --jetzt: keine Simulation", m._jetzt_aus_argv(["--band"]), None)
    finally:
        m.SCHARF = alt
    return pr.n, pr.fehler


if __name__ == "__main__":
    import importlib
    n, fehler = laufe(importlib.import_module("anlass_lieferzeit_wache"))
    for z in fehler:
        print("FEHL", z)
    print(f"TAGESLAUF-TEST: {n} Prüfungen, {len(fehler)} rot")
    sys.exit(1 if fehler else 0)
