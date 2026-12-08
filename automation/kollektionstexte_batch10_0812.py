#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kollektionstexte_batch10_0812.py — Kaufberatung + SEO-Titel/-Meta für neun grosse Kollektionen (Batch 10, Folgeaufgabe 6, 08.12.2026).

ANLASS: dropship/alle-aufgaben-0612/FOLGEAUFGABEN.md Punkt 6: neu-eingetroffen, konsolen-zubehoer, smartwatches-anruf, konsolen-zubehoer-ladestationen, usb-lade-rucksaecke,
tisch-nachttischlampen, elektronik-handy, drohnen-mit-kamera-4k, nagellampen-fraeser — alle mit 89–182 Produkten und einem Kopf von 6–32 Wörtern. Verfahren wie der Zufallsversuch 07.12.
(automation/kollektionstexte_1207.py), aber OHNE Kontrollgruppe: alle Handles der Auftragsliste werden geschrieben. DIESES SKRIPT IST DÜNN: Tore, Belegprüfung, Einsetzen, Schutzblöcke
kommen UNVERÄNDERT aus kollektionstexte_1207 (dort bleiben Daten, Ledger und die 86 Kontroll-Kollektionen unberührt), Verbotslisten je Warengruppe aus elektronik_seo_0512 (HUB, SPIEL, LICHT).

ZUSATZ-TORE (jedes im --selbsttest mit Kanarienvogel UND Mutationsprobe; Tabellen und Regexe stehen oberhalb der Marke «ENDE DER TORE», nur dort wird mutiert):
  (a) FRISCHE — für neu-eingetroffen (Tag «neuheit» wird von den Importern gesetzt und nie entfernt, Reihenfolge MANUAL, nur die ersten 24 Karten rotiert ein Tageslauf): keine Zusage zu
      Häufigkeit oder Aktualität (täglich, wöchentlich, stündlich, laufend, ständig, jeden Tag, immer frisch, aktuell, topaktuell, brandneu … 29 Zeilen mit Wortgrenzen; «laufende Meter»,
      «im laufenden Betrieb», «für den täglichen Gebrauch» bleiben erlaubt) plus HUB_VERBOTEN aus elektronik_seo_0512 (kuratiert, beliebt, Hype …).
  (b) LINKS — nie auf die eigene Kollektion und nie auf die Kontrollgruppe von zuteilung.json (86); ZUSÄTZLICH nicht auf die 80 behandelten (ein Link nur in EINE Gruppe verzerrte den
      Vergleich; Schalter BEHANDELTE_LINKS_ERLAUBT). Fehlt zuteilung.json oder ist sie leer, bricht alles ab (fail-closed).
  (c) alle Tore aus 1207 unverändert (Form, Wörter, Sie-Form, Hype, Zusagen, Gesundheit, Marken, Risiko, Beleg, Links, SEO-Endungen).
  (d) GRUPPEN je Warengruppe: Konsolen (Plattformnamen, die MARKEN in 1207 nicht kennt: PS5, Switch, Steam Deck …; Original-/Lizenz-Zusagen), Drohnen (SPIEL aus 0512 + «echte 4K», ohne
      Registrierung …), Lampen (LICHT aus 0512), Wearables (Blutdruck, EKG, Diagnose …), Handy (weitere Marken, «passt für alle»), Rucksack (Powerbank «inklusive»), Nagel (schonend, Salon …).
  (e) BELEG_ZUSATZ — Merkmalswörter der Elektronik (GPS, NFC, WLAN, 4K, HDMI, OLED, IP67 …) nur mit Beleg in ≥ 2 aktiven Titeln/Tags, wie die Belegpflicht in 1207.

Daten: dropship/kollektionstexte-batch10-0812/ — AUFTRAG.json (Handles, je Handle Zahlen, Kopf, Schutzblöcke, Nachbarn, zugelassene Belegwörter, Hinweise), pakete/<handle>.json
(Mitglieder-Paket im Format von 1207, Stichprobe bis 250 aktive), texte/<handle>.json ({handle, abschnitt_html, seo_title, seo_meta}), kollektionen_bekannt.json ({handle: Produkte}),
vorher.json (Altwerte, wird beim ersten Schreiben angelegt, nie überschrieben), indexnow_liste.txt. Stand: dropship/_kollektionstexte_batch10_stand.json.

  python3 automation/kollektionstexte_batch10_0812.py --selbsttest        # Kanarienvögel, Mutationsprobe, Fake-Shop-Läufe, 1207-Selbsttest; ohne Netz, schreibt nur in Wegwerf-Ordner
  python3 automation/kollektionstexte_batch10_0812.py --pruefen [pfad]    # alle Tore gegen die Pakete, ohne Netz (Exit 1 bei Fund)
  python3 automation/kollektionstexte_batch10_0812.py --duplikate         # 5-Wort-Folgen: untereinander UND gegen die 80 Texte von 1207 und die Texte von elektronik_seo_0512
  python3 automation/kollektionstexte_batch10_0812.py --auftrag-bauen     # liest live (nur lesend): Pakete, kollektionen_bekannt.json, AUFTRAG.json neu bauen — VOR dem Schreiben der Texte
  python3 automation/kollektionstexte_batch10_0812.py                     # Trockenlauf: liest live, schreibt nichts
  SCHARF=1 python3 automation/kollektionstexte_batch10_0812.py            # schreibt ALLE Handles der Auftragsliste (NUR=a,b engt ein), liest zurück, Ledger, IndexNow-Liste
  SCHARF=1 python3 automation/kollektionstexte_batch10_0812.py --zurueck  # Altwerte zurück; hat ein anderer Schreiber seither etwas geändert, wird nur unser Abschnitt entfernt
  python3 automation/kollektionstexte_batch10_0812.py --wache             # täglich lesend: Abschnitt genau 1×, Schutzblöcke heil (Exit 1 + Zeile mit ⚠️ bei Fund, 2 bei «unklar»)
Letzte Zeile jedes Laufs: «KOLL-TEXTE-BATCH10: …».
"""
import collections
import contextlib
import datetime as dt
import io
import json
import os
import re
import sys
import tempfile
import time
import types

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import kollektionstexte_1207 as k          # Tore, Belegprüfung, einsetzen, Schutzblöcke — UNVERÄNDERT
import elektronik_seo_0512 as e5           # Verbotslisten je Warengruppe (HUB, SPIEL, LICHT)
import kollektionstexte_paket as kp        # Paket-Erzeuger (nur lesend)

NAME = "KOLL-TEXTE-BATCH10"
HANDLES = ["neu-eingetroffen", "konsolen-zubehoer", "smartwatches-anruf", "konsolen-zubehoer-ladestationen", "usb-lade-rucksaecke", "tisch-nachttischlampen",
           "elektronik-handy", "drohnen-mit-kamera-4k", "nagellampen-fraeser"]
SOLL = {"konsolen-zubehoer": 182, "smartwatches-anruf": 177, "konsolen-zubehoer-ladestationen": 165, "usb-lade-rucksaecke": 139, "tisch-nachttischlampen": 110,
        "elektronik-handy": 99, "drohnen-mit-kamera-4k": 93, "nagellampen-fraeser": 89}          # Zahlen der Folgeaufgabe 6 (neu-eingetroffen: «selbst messen»)
MAX_AKTIV = MAX_TITEL = 250                                                                      # 1207: 60/40 — die Seiten tragen 89–182 Produkte, das Format bleibt gleich
STAND = os.path.join(REPO, "dropship", "_kollektionstexte_batch10_stand.json")
WARN = "⚠️"                                                                            # «⚠️» mit Variationsselektor — so beginnen Zeilen, die der Aufseher als Befund wertet

# ───────────────────────────── Zusatz-Tore (Batch 10) ─────────────────────────────
BEHANDELTE_LINKS_ERLAUBT = False
HILFS_KOLLEKTION = kp.KEIN_LINKZIEL
FRISCHE_HANDLES = ("neu-eingetroffen",)
IDIOM_TAEGLICH = re.compile(r"\b(?:im|für\s+den|für\s+die|zum|beim)\s+täglich\w*\s+(?:Gebrauch|Einsatz|Nutzung|Alltag|Leben|Bedarf)\b", re.I)
# (Name, Regex-Teil mit Wortgrenzen, Beispielsatz). Der Selbsttest verlangt: das Beispiel wird NUR von seiner eigenen Zeile gefangen, und ohne die Zeile (Mutante) kommt es durch.
FRISCHE_ZEILEN = [
    ("täglich", r"\btäglich\w*|\btagtäglich\w*", "Täglich kommen Artikel dazu."),
    ("wöchentlich", r"\bwöchentlich\w*", "Wöchentlich kommen Artikel dazu."),
    ("monatlich", r"\bmonatlich\w*", "Monatlich kommen Artikel dazu."),
    ("stündlich", r"\bstündlich\w*|\bminütlich\w*", "Stündlich kommen Artikel dazu."),
    ("jeden Tag", r"\bjede[nmrs]?\s+(?:Tag|Woche|Monat|Stunde|Morgen|Abend|Nacht|Wochenende|Montag|Dienstag|Mittwoch|Donnerstag|Freitag|Samstag|Sonntag)\b", "Jeden Tag kommen Artikel dazu."),
    ("montags", r"\b(?:montags|dienstags|mittwochs|donnerstags|freitags|samstags|sonntags|werktags)\b", "Montags kommen Artikel dazu."),
    ("Tag für Tag", r"\b(?P<zeit>Tag|Woche|Monat)\s+für\s+(?P=zeit)\b", "Woche für Woche kommen Artikel dazu."),
    ("alle paar Tage", r"\balle\s+(?:paar|zwei|drei|vier|fünf|sechs|sieben|zehn|\d+)\s+(?:Tage|Wochen|Stunden|Monate)\b", "Alle paar Tage kommen Artikel dazu."),
    ("mehrmals pro", r"\b(?:mehrmals|einmal|zweimal|dreimal|viermal)\s+(?:pro|am|im|in\s+der)\b", "Mehrmals pro Woche kommen Artikel dazu."),
    ("rund um die Uhr", r"\brund\s+um\s+die\s+Uhr\b|\b24\s*/\s*7\b|\bTag\s+und\s+Nacht\b", "Rund um die Uhr kommen Artikel dazu."),
    ("laufend", r"\blaufend\b", "Neue Artikel kommen laufend dazu."),
    ("fortlaufend", r"\bfortlaufend\w*", "Das Sortiment wird fortlaufend ergänzt."),
    ("laufende Ergänzung", r"\blaufende[nmrs]?\s+(?:Aktualisierung|Ergänzung|Erweiterung|Update|Neuzugänge|Neuheiten|Zugänge)\w*", "Mit laufenden Ergänzungen wächst die Auswahl."),
    ("ständig", r"\bständig\w*", "Ständig kommen Artikel dazu."),
    ("dauernd", r"\bdauernd\w*", "Dauernd kommen Artikel dazu."),
    ("permanent", r"\bpermanent\w*", "Permanent kommen Artikel dazu."),
    ("kontinuierlich", r"\bkontinuierlich\w*|\bunaufhörlich\w*|\bpausenlos\w*", "Kontinuierlich kommen Artikel dazu."),
    ("regelmässig", r"\bregelmässig\w*", "Regelmässig kommen Artikel dazu."),
    ("stets", r"\bstets\b", "Es kommen stets Artikel dazu."),
    ("immer wieder", r"\bimmer\s+(?:wieder|neu\w*|das\s+neu\w*|auf\s+dem\s+neu\w*)", "Immer wieder kommen Artikel dazu."),
    ("frisch", r"\bfrisch\w*|\b(?:druck|tau|ofen)frisch\w*", "Frische Artikel kommen dazu."),
    ("aktuell", r"\w*aktuell\w*|\baktualisier\w*|\baktualität\w*", "Aktuelle Artikel kommen dazu."),
    ("brandneu", r"\b(?:brand|nagel)neu\w*", "Brandneue Artikel kommen dazu."),
    ("neueste", r"\bneu(?:e)?st(?:e|en|er|em|es)?\b", "Die neuesten Artikel stehen hier."),
    ("up to date", r"\bup[\s-]*to[\s-]*date\b", "Hier bleibst du up to date."),
    ("gerade eingetroffen", r"\bgerade\s+(?:eingetroffen|neu|erst|angekommen|hereingekommen|reingekommen)\b|\bsoeben\b|\beben\s+erst\b", "Gerade eingetroffen sind diese Artikel."),
    ("kürzlich", r"\bkürzlich\b|\bjüngst\w*|\bvor\s+kurzem\b|\bneulich\b", "Kürzlich sind diese Artikel gekommen."),
    ("jetzt neu", r"\b(?:heute|gestern|jetzt)\s+neu\b|\bab\s+sofort\s+neu\b", "Jetzt neu im Sortiment."),
    ("dieses Jahr", r"\bdiese[nrms]?\s+(?:Woche|Monat|Saison|Jahr(?:es)?)\b", "Die Auswahl dieser Saison steht hier."),
]

KONSOLE_RE = re.compile(r"\bps\s?(?:[1-5]|vita|portal)\b|\bpsp\b|\bswitch\b|\bjoy-?con\w*|\bwii\b|\bgame\s?boy\b|\bgba\b|\bgamecube\b|\bn64\b|\bsteam\s?deck\b|\brog\s?ally\b|\boculus\b|\braspberry\b|\bdualsense\b|\bdualshock\b|\bsega\b|\batari\b|\bfamicom\b|\boffiziell\w*|\blizenzier\w*|\boriginal\w*", re.I)
DROHNE_RE = re.compile(e5.SPIEL_VERBOTEN.pattern + r"|\b(?:echte|native|wahre)[nrms]?\s+(?:4k|8k|uhd)\b|\bultra-?hd\b|\bkinoqualität\b|\bprofi-?qualität\b|\bprofessionell\w*|\bohne\s+(?:registrierung|führerschein|anmeldung|genehmigung|bewilligung)\b|\berlaubnisfrei\w*|\büberall\s+fliegen\b", re.I)
LICHT_RE = e5.LICHT_VERBOTEN
WEARABLE_RE = re.compile(r"blutdruck|\bekg\b|\becg\b|blutzucker|glukose|\bfieber\w*|körpertemperatur|diagnos\w*|atemaussetzer|apnoe|medizinprodukt\w*|\bmedical\b|klinisch\w*|\b(?:genau\w*|präzis\w*|exakt\w*)\s+(?:messung\w*|messwert\w*|werte|daten|ergebnis\w*)", re.I)
HANDY_RE = re.compile(r"\b(?:galaxy|pixel|redmi|oppo|vivo|realme|oneplus|motorola|nokia|magsafe|airpods)\b|\bfür\s+alle\s+(?:handys?|smartphones?|handymodelle|modelle)\b|\bpasst\s+(?:auf|zu|an|für)\s+(?:jedes|alle)\b", re.I)
RUCKSACK_RE = re.compile(r"powerbank\s+(?:inklusive|inbegriffen|enthalten|im\s+lieferumfang)|\b(?:integrierte[rnms]?|eingebaute[rnms]?|inklusive)\s+(?:powerbank|akku)\b|\bmit\s+(?:powerbank|integriertem\s+akku|eingebautem\s+akku)\b|diebstahl(?:schutz|sicher\w*)|\beinbruchsicher\w*", re.I)
NAGEL_RE = re.compile(r"schmerz(?:frei|los)|\b(?:haut)?schonend\w*|ungefährlich\w*|gefahrlos\w*|\bsalon\w*|studioqualität|\bprofessionell\w*|\bprofi\b|nagelpilz|\bpilz\w*|desinfi\w*|\bsteril\w*", re.I)
GRUPPEN = {   # name: (Handles, Regex, Meldung)
    "konsole": (("konsolen-zubehoer", "konsolen-zubehoer-ladestationen"), KONSOLE_RE, "Plattform-/Markenname oder Original-Zusage bei Konsolen-Zubehör"),
    "drohne": (("drohnen-mit-kamera-4k",), DROHNE_RE, "Sicherheits-/Prüfzeichen-, 4K- oder Rechtszusage bei Drohnen"),
    "licht": (("tisch-nachttischlampen",), LICHT_RE, "Gesundheits-/Augenversprechen bei Lampen"),
    "wearable": (("smartwatches-anruf",), WEARABLE_RE, "Mess-/Gesundheitsversprechen bei Smartwatches"),
    "handy": (("elektronik-handy",), HANDY_RE, "weiterer Handy-Markenname oder Passt-für-alle-Zusage"),
    "rucksack": (("usb-lade-rucksaecke",), RUCKSACK_RE, "Powerbank-/Akku-Zusage oder Diebstahlschutz-Zusage beim Rucksack"),
    "nagel": (("nagellampen-fraeser",), NAGEL_RE, "Schon-/Schmerz-/Salon-Zusage bei Nagelgeräten"),
}
BELEG_ZUSATZ = ["gps", "nfc", "wlan", "wifi", "4k", "8k", "uhd", "hdmi", "amoled", "oled", "lcd", "4g", "5g", "lte", "esim", "ip67", "ip68", "fpv", "rgb", "e27", "e14"]    # ganze Wörter
BELEG_ZUSATZ_STAMM = ["touchscreen", "hindernis", "bürstenlos", "gimbal", "dimmbar", "powerbank"]                                                                   # Wortanfänge


def sicht(html, st, sm):
    """Sichtbarer Text wie in kollektionstexte_1207.pruefe(): Abschnitt ohne Tags, SEO-Titel, SEO-Meta ohne den festen Schlusssatz (Linkadressen zählen nicht)."""
    return k.text(html) + " " + st + " " + sm.replace(k.GRATIS, "")


def frische_regex(zeilen=None):
    return re.compile("|".join(f"(?:{p})" for _, p, _ in (FRISCHE_ZEILEN if zeilen is None else zeilen)), re.I)


FRISCHE_RE = frische_regex()


def frische_fehler(handle, sichttext):
    """(a) Neuheiten-Seite: keine Zusage zu Häufigkeit oder Aktualität, kein Kuratier-/Beliebtheitswort (HUB aus 0512)."""
    if handle not in FRISCHE_HANDLES:
        return []
    s = IDIOM_TAEGLICH.sub(" ", sichttext)
    f = []
    m = FRISCHE_RE.search(s)
    if m:
        f.append(f"Häufigkeits-/Aktualitätszusage «{m.group(0)}» (neu-eingetroffen: Tag bleibt, Reihenfolge von Hand — nichts davon ist zugesagt)")
    m = e5.HUB_VERBOTEN.search(s)
    if m:
        f.append(f"Kuratier-/Beliebtheitsaussage im Sammelregal «{m.group(0)}»")
    return f


def gruppen_fehler(handle, sichttext):
    """(d) Verbotslisten je Warengruppe."""
    f = []
    for name, (handles, rx, was) in GRUPPEN.items():
        if handle in handles:
            m = rx.search(sichttext)
            if m:
                f.append(f"{was}: «{m.group(0)}»")
    return f


def _wort_rx(w, stamm):
    return re.compile(r"(?<![a-zäöüß0-9])" + re.escape(w) + ("" if stamm else r"(?![a-zäöüß0-9])"))


def beleg_zusatz_fehler(txt, paket):
    """(e) Merkmalswörter der Elektronik nur mit Beleg in ≥ 2 aktiven Titeln oder Tags (Rechenweise wie kollektionstexte_1207.beleg_fehler)."""
    titel, tags = k.beleg_menge(paket)
    low = txt.lower()
    fehl = []
    for w, stamm in [(w, False) for w in BELEG_ZUSATZ] + [(w, True) for w in BELEG_ZUSATZ_STAMM]:
        rx = _wort_rx(w, stamm)
        if rx.search(low):
            n = sum(1 for t in titel if rx.search(t)) + sum(1 for t in tags if rx.search(t))
            if n < 2:
                fehl.append(w)
    return ["Merkmal ohne Beleg in ≥ 2 aktiven Titeln/Tags: " + ", ".join(fehl)] if fehl else []


def link_fehler(html, handle, kontrolle, behandelt, behandelte_erlaubt=BEHANDELTE_LINKS_ERLAUBT):
    """(b) Links nie auf die eigene Kollektion, nie auf die Kontrollgruppe des Zufallsversuchs 1207 (und nicht auf die behandelten, solange der Schalter aus ist)."""
    p = k.Pruefer()
    p.feed(html)
    f = []
    for href in p.links:
        m = re.match(r"^/collections/([a-z0-9\-]+)$", href)
        if not m:
            continue
        h = m.group(1)
        if h == handle:
            f.append("Link auf die eigene Kollektion")
        elif h in kontrolle:
            f.append(f"Link auf Kollektion der Kontrollgruppe 1207: «{h}» (der Zufallsversuch bleibt sauber)")
        elif h in behandelt and not behandelte_erlaubt:
            f.append(f"Link auf behandelte Kollektion 1207: «{h}» (ein Link nur in eine Gruppe verzerrt den Vergleich)")
        elif HILFS_KOLLEKTION.match(h):
            f.append(f"Link auf Hilfs-Kollektion «{h}» (Startseiten-Reihe oder Rabatt-Sammlung, kein Ziel für Kundinnen)")
    return f


def pruefe_batch10(t, paket, bekannte, sperre, behandelte_erlaubt=BEHANDELTE_LINKS_ERLAUBT):
    """Alle Tore: 1207 unverändert + Zusatz-Tore. t = {handle, abschnitt_html, seo_title, seo_meta}; sperre = {«kontrolle»: set, «behandelt»: set}. → Liste von Fehlern."""
    f = k.pruefe(t, paket, bekannte)
    h = (t.get("handle") or "").strip()
    html, st, sm = (t.get("abschnitt_html") or "").strip(), (t.get("seo_title") or "").strip(), (t.get("seo_meta") or "").strip()
    if not h or not html or not st or not sm:
        return f
    f = [x for x in f if x != "Link auf die eigene Kollektion"]          # meldet link_fehler() selbst
    s = sicht(html, st, sm)
    f += link_fehler(html, h, sperre["kontrolle"], sperre["behandelt"], behandelte_erlaubt)
    f += frische_fehler(h, s)
    f += gruppen_fehler(h, s)
    if paket is not None:
        f += beleg_zusatz_fehler(s, paket)
    return list(dict.fromkeys(f))


# ═══════════════════════ ENDE DER TORE — ab hier wird nicht mutiert ═══════════════════════
class Pfade:
    def __init__(self, ordner=None, stand=STAND, zuteilung=k.ZUTEILUNG):
        self.ordner = ordner or os.path.join(REPO, "dropship", "kollektionstexte-batch10-0812")
        self.texte = os.path.join(self.ordner, "texte")
        self.pakete = os.environ.get("PAKETE") or os.path.join(self.ordner, "pakete")
        self.auftrag = os.path.join(self.ordner, "AUFTRAG.json")
        self.ledger = os.path.join(self.ordner, "vorher.json")
        self.indexnow = os.path.join(self.ordner, "indexnow_liste.txt")
        self.bekannt = os.path.join(self.ordner, "kollektionen_bekannt.json")
        self.stand = stand
        self.zuteilung = zuteilung


def lade_sperre(P):
    """{kontrolle, behandelt} aus zuteilung.json des Zufallsversuchs. Fail-closed: fehlt die Datei oder ist eine Liste leer, gibt es keinen Lauf."""
    try:
        z = json.load(open(P.zuteilung, encoding="utf-8"))
        s = {"kontrolle": set(z["kontrolle"]), "behandelt": set(z["behandelt"])}
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise ValueError(f"zuteilung.json nicht lesbar ({type(e).__name__}: {str(e)[:80]}) — ohne die Kontrollgruppe kein Lauf")
    if not s["kontrolle"] or not s["behandelt"]:
        raise ValueError("zuteilung.json: Kontrollgruppe oder behandelte Gruppe leer — ohne sie kein Lauf")
    return s


def lade_auftrag(P):
    return json.load(open(P.auftrag, encoding="utf-8"))


def lade_bekannt(P):
    if not os.path.exists(P.bekannt):
        raise ValueError(f"{os.path.basename(P.bekannt)} fehlt — erst --auftrag-bauen (liest live, nur lesend)")
    return json.load(open(P.bekannt, encoding="utf-8"))


def lade_paket(P, h):
    p = os.path.join(P.pakete, f"{h}.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def jetzt():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def shop(q, v=None):
    from kaufwille_zeile import gql           # gemeinsamer Helfer: Eimer-Etikette, Geduld, wirft laut (nie ein leeres Ergebnis)
    return gql(q, v)


Q10 = ('query($h:String!){ c:collectionByHandle(handle:$h){ id handle descriptionHtml seo{ title description } '
       f'pub: publishedOnPublication(publicationId:"{kp.PUB}") }} }}')
M10 = k.M


def kopf_von(html):
    return k.teile(html or "")[0]


def struktur_auffaellig(html):
    """Grund, eine Kollektion NICHT in den Batch zu nehmen, wenn ihr Text eine Struktur hat, die das Einsetzen nicht sicher beherrscht — sonst None."""
    h = html or ""
    auf, zu = h.count("<!-- ls-verwandt -->"), h.count("<!-- /ls-verwandt -->")
    if auf != zu or auf > 1:
        return f"Schutzblock «ls-verwandt» unausgeglichen oder doppelt ({auf}× auf, {zu}× zu)"
    if h.count("<!--gd2-->") > 1 or len(k.FAQ_RE.findall(h)) > 1:
        return "Schutzblock gd2 oder «Häufige Fragen» doppelt"
    return None


def schutz_status(html):
    h = html or ""
    return {"vorhanden": bool(k.TAIL_RE.search(h)), "lieferzeit_zeile": bool(re.search(r"🚚 Lieferzeit auf jeder Produktseite", h)), "gd2": "<!--gd2-->" in h,
            "faq": bool(k.FAQ_RE.search(h)), "ls_verwandt": "<!-- ls-verwandt -->" in h}


def kopf_hinweis(handle, html):
    """Zusagen, Hype-Wörter oder Emojis, die schon im KOPF stehen (bleibt unverändert, gehört dem Altbestand): nur melden, nie ändern. Je Art bis zu vier verschiedene Treffer."""
    kopf = k.text(kopf_von(html))
    fund = []
    arten = [("Hype-Wort", k.HYPE), ("Emoji", k.EMOJI), ("Zusage/Preis/Land", k.ZUSAGEN)]
    if handle in FRISCHE_HANDLES:
        arten.insert(0, ("Häufigkeits-/Aktualitätszusage", FRISCHE_RE))
    for name, rx in arten:
        treffer = list(dict.fromkeys(m.group(0).strip().lower() for m in rx.finditer(IDIOM_TAEGLICH.sub(" ", kopf) if name.startswith("Häufigkeit") else kopf)))
        if treffer:
            fund.append(f"{name} " + ", ".join(f"«{t}»" for t in treffer[:4]))
    return ("Kopf trägt " + "; ".join(fund) + " — bleibt unverändert (Kopfersatz ist nicht Teil dieses Verfahrens)") if fund else None


def beleg_zugelassen(paket):
    """{Wort: Zahl der Titel/Tags} der Belegwörter aus 1207 (BELEG_WOERTER) und dem Zusatz (BELEG_ZUSATZ), die ≥ 2× belegt sind — genau so rechnet das Tor."""
    titel, tags = k.beleg_menge(paket)
    out = {}
    for w in k.BELEG_WOERTER:
        rx = re.compile(r"(?<![a-zäöüß])" + re.escape(w))
        n = sum(1 for t in titel if rx.search(t)) + sum(1 for t in tags if rx.search(t))
        if n >= 2:
            out[w] = n
    for w, stamm in [(w, False) for w in BELEG_ZUSATZ] + [(w, True) for w in BELEG_ZUSATZ_STAMM]:
        rx = _wort_rx(w, stamm)
        n = sum(1 for t in titel if rx.search(t)) + sum(1 for t in tags if rx.search(t))
        if n >= 2:
            out[w] = n
    return dict(sorted(out.items(), key=lambda x: (-x[1], x[0])))


# ───────────────────────────── Prüfen, Dubletten ─────────────────────────────
def cmd_pruefen(P, pfad=None, ausgabe=print):
    sperre, bek = lade_sperre(P), lade_bekannt(P)
    auftrag = set(lade_auftrag(P)["handles"]) if os.path.exists(P.auftrag) else None
    texte = k.lade_texte(pfad or P.texte)
    schlecht = 0
    for t in texte:
        h = t.get("handle", "")
        fehler = pruefe_batch10(t, lade_paket(P, h), bek, sperre)
        if auftrag is not None and h not in auftrag:
            fehler.append("Handle steht nicht in AUFTRAG.json (SCHARF schriebe nur Auftrags-Handles)")
        if lade_paket(P, h) is None:
            fehler.append("kein Paket (pakete/<handle>.json) — Belegprüfung unmöglich")
        if fehler:
            schlecht += 1
            ausgabe(f"✗ {h}: " + " | ".join(fehler))
        else:
            ausgabe(f"✓ {h} ({k.woerter(t['abschnitt_html'])} Wörter)")
    fehlen = sorted(auftrag - {t.get("handle") for t in texte}) if auftrag is not None else []
    ausgabe(f"{NAME}: PRÜFEN {len(texte)} Texte · {schlecht} mit Fund" + (f" · ohne Text: {', '.join(fehlen)}" if fehlen else ""))
    return 1 if schlecht else 0


def funfwort_folgen(html):
    w = re.findall(r"[a-zäöü0-9]+", k.text(html).lower())
    return {" ".join(w[i:i + 5]) for i in range(len(w) - 4)}


def duplikat_paare(korpus, schwelle=6):
    """korpus = {name: html}; → [(a, b, n)] mit n ≥ schwelle gleichen 5-Wort-Folgen."""
    folgen = {n: funfwort_folgen(h) for n, h in korpus.items()}
    namen = sorted(folgen)
    return [(a, b, len(folgen[a] & folgen[b])) for i, a in enumerate(namen) for b in namen[i + 1:] if len(folgen[a] & folgen[b]) >= schwelle]


def referenz_korpus():
    """Live stehende Texte, mit denen die neuen nicht gleich klingen dürfen: die 80 von 1207 und die von elektronik_seo_0512."""
    out = {f"1207:{t['handle']}": t["abschnitt_html"] for t in k.lade_texte(k.TEXTE)}
    out.update({f"0512:{p['handle']}": p["html"] for p in e5.PLAN})
    return out


def cmd_duplikate(P, ausgabe=print, referenz=None):
    texte = {f"batch10:{t['handle']}": t["abschnitt_html"] for t in k.lade_texte(P.texte)}
    ref = referenz_korpus() if referenz is None else referenz
    eigene = duplikat_paare(texte)
    gegen = [(a, b, n) for a, b, n in duplikat_paare({**texte, **ref}) if (a in texte) != (b in texte)]
    for a, b, n in (eigene + gegen)[:30]:
        ausgabe(f"⚠ {a} ↔ {b}: {n} gleiche 5-Wort-Folgen")
    ausgabe(f"{NAME}: DUPLIKATE {len(texte)} Texte · {len(eigene)} Paare untereinander · {len(gegen)} gegen Bestand (1207/0512) mit ≥ 6 gleichen Folgen")
    return 1 if eigene or gegen else 0


# ───────────────────────────── Schreiben, Rückweg, Wache ─────────────────────────────
def ohne_abschnitt(live, abschnitt):
    """Entfernt NUR unseren Abschnitt (samt je einem angrenzenden Zeilenumbruch) aus einem Text, den ein anderer Schreiber inzwischen verändert hat."""
    if live.count(abschnitt) != 1:
        raise ValueError(f"Abschnitt steht {live.count(abschnitt)}× statt 1×")
    i = live.index(abschnitt)
    vor, nach = live[:i], live[i + len(abschnitt):]
    if vor.endswith("\n"):
        vor = vor[:-1]
    if nach.startswith("\n"):
        nach = nach[1:]
    return vor + nach


def lade_ledger(P):
    return json.load(open(P.ledger, encoding="utf-8")) if os.path.exists(P.ledger) else {}


def speichere_ledger(P, ledger):
    os.makedirs(os.path.dirname(P.ledger), exist_ok=True)
    json.dump(ledger, open(P.ledger, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def anwenden(P, shopf, scharf, nur=None, warte=2.0, ausgabe=print):
    """Trockenlauf (scharf=False) oder Schreiben. Phase 1 liest und prüft ALLES, ohne etwas zu schreiben — scheitert eine Kollektion, wird NICHTS geschrieben. Phase 2 schreibt je Kollektion
    (Altwert zuerst ins Ledger, nie überschrieben), liest zurück und stellt bei Abweichung den Altwert wieder her. → Exit-Code."""
    sperre, bek = lade_sperre(P), lade_bekannt(P)
    handles = [h for h in lade_auftrag(P)["handles"] if not nur or h in nur]
    texte = {t["handle"]: t for t in k.lade_texte(P.texte)}
    ausgabe(f"START {jetzt()}: {len(handles)} Handles im Auftrag · {'SCHARF' if scharf else 'TROCKEN'}")
    plan, fehler = [], 0
    for h in handles:
        t = texte.get(h)
        if t is None:
            ausgabe(f"  ✗ {h}: Text fehlt (texte/{h}.json)"); fehler += 1; continue
        bad = pruefe_batch10(t, lade_paket(P, h), bek, sperre)
        if bad:
            ausgabe(f"  ✗ {h}: Tor verletzt: {' | '.join(bad)[:240]}"); fehler += 1; continue
        d = shopf(Q10, {"h": h})["c"]
        if not d:
            ausgabe(f"  ✗ {h}: Kollektion fehlt"); fehler += 1; continue
        if not d["pub"]:
            ausgabe(f"  ✗ {h}: nicht im Online-Shop veröffentlicht"); fehler += 1; continue
        alt = d["descriptionHtml"] or ""
        grund = struktur_auffaellig(alt)
        if grund:
            ausgabe(f"  ✗ {h}: {grund}"); fehler += 1; continue
        try:
            neu = k.einsetzen(alt, t["abschnitt_html"].strip())
        except ValueError as e:
            ausgabe(f"  ✗ {h}: {e}"); fehler += 1; continue
        seo = d["seo"] or {}
        if neu == alt and seo.get("title") == t["seo_title"] and seo.get("description") == t["seo_meta"]:
            ausgabe(f"  = {h}: schon eingebaut"); plan.append((h, d, t, alt, None)); continue
        hinweis = kopf_hinweis(h, alt)
        ausgabe(f"  {'' if scharf else '(Trocken) '}{h}: {k.woerter(alt)} → {k.woerter(neu)} Wörter · SEO «{t['seo_title']}»" + (f"\n      ℹ {hinweis}" if hinweis else ""))
        plan.append((h, d, t, alt, neu))
    if fehler:
        ausgabe(f"{NAME}: nichts geschrieben — {fehler} Fehler im Vorlauf bei {len(handles)} Handles" + ("" if scharf else " (Trockenlauf)"))
        return 1
    if not scharf:
        ausgabe(f"{NAME}: 0 geschrieben · 0 Fehler · {len(handles)} geprüft, {sum(1 for p in plan if p[4] is not None)} würden schreiben (Trockenlauf)")
        return 0
    ledger, geschrieben, fehler, drin = lade_ledger(P), 0, 0, []
    for h, d, t, alt, neu in plan:
        if neu is None:
            drin.append(h); continue
        seo = d["seo"] or {}
        if h not in ledger:
            ledger[h] = {"html": alt, "seo_title": seo.get("title"), "seo_meta": seo.get("description"), "zeit": jetzt(), "abschnitt": t["abschnitt_html"].strip(), "neu": neu,
                         "seo_geschrieben": [t["seo_title"], t["seo_meta"]]}
        speichere_ledger(P, ledger)
        r = shopf(M10, {"i": {"id": d["id"], "descriptionHtml": neu, "seo": {"title": t["seo_title"], "description": t["seo_meta"]}}})["collectionUpdate"]
        if r["userErrors"]:
            ausgabe(f"  ✗ {h}: {json.dumps(r['userErrors'], ensure_ascii=False)[:140]}"); fehler += 1; continue
        gut, weg = False, []
        for versuch in range(4):                                       # Rücklesen (Shopify kann kurz hinterherhinken)
            zur = shopf(Q10, {"h": h})["c"]
            weg = k.schutz_verloren(alt, zur["descriptionHtml"])
            zs = zur["seo"] or {}
            gut = k.norm(zur["descriptionHtml"]) == k.norm(neu) and zs.get("title") == t["seo_title"] and zs.get("description") == t["seo_meta"]
            if gut or weg:
                break
            time.sleep(warte)
        if weg or not gut:
            ausgabe(f"  ✗ {h}: Rücklesen weicht ab (Schutz verloren: {weg}) → Altwert zurück")
            shopf(M10, {"i": {"id": d["id"], "descriptionHtml": ledger[h]["html"], "seo": {"title": ledger[h]["seo_title"], "description": ledger[h]["seo_meta"]}}})
            fehler += 1; continue
        geschrieben += 1; drin.append(h)
        ausgabe(f"  ✓ {h}: {k.woerter(alt)} → {k.woerter(neu)} Wörter")
    json.dump({"zeit": jetzt(), "geschrieben": geschrieben, "fehler": fehler, "handles": sorted(ledger)}, open(P.stand, "w", encoding="utf-8"), ensure_ascii=False)
    if drin:
        open(P.indexnow, "w").write("\n".join(f"/collections/{h}" for h in drin) + "\n")
    ausgabe(f"{NAME}: {geschrieben} geschrieben · {fehler} Fehler · {len(handles)} geprüft · IndexNow-Liste {len(drin)} Adressen")
    return 1 if fehler else 0


def zurueck(P, shopf, scharf, ausgabe=print):
    """Altwerte zurück. Gleicht der Live-Text dem, was wir schrieben: Altwert Byte für Byte. Sonst (ein anderer Schreiber war dran): nur unser Abschnitt raus, der Rest bleibt.
    SEO-Titel/-Meta gehen nur zurück, wenn sie noch unsere sind. Ein Ledger im Format von 1207 (ohne «abschnitt»/«neu») wird wie dort blind zurückgesetzt."""
    ledger = lade_ledger(P)
    ausgabe(f"START {jetzt()}: Rückweg für {len(ledger)} Handles · {'SCHARF' if scharf else 'TROCKEN'}")
    ok = fehler = 0
    for h, alt in sorted(ledger.items()):
        d = shopf(Q10, {"h": h})["c"]
        if not d:
            ausgabe(f"  ? {h}: Kollektion fehlt"); fehler += 1; continue
        live, seo = d["descriptionHtml"] or "", d["seo"] or {}
        neu, abschn, sg = alt.get("neu"), alt.get("abschnitt"), alt.get("seo_geschrieben")
        if neu is None or abschn is None:
            html, wie = alt["html"], "Altwert (Ledger ohne Abschnitt)"
        elif k.norm(live) == k.norm(neu):
            html, wie = alt["html"], "Altwert"
        elif live.count(abschn) == 1:
            html, wie = ohne_abschnitt(live, abschn), "nur Abschnitt entfernt (Text wurde seither geändert)"
        elif live.count(abschn) == 0:
            html, wie = live, "Abschnitt nicht mehr da — Text bleibt"
        else:
            ausgabe(f"  ✗ {h}: Abschnitt steht {live.count(abschn)}× — nichts angefasst"); fehler += 1; continue
        ziel_seo = {"title": alt["seo_title"], "description": alt["seo_meta"]}
        if sg is not None and (seo.get("title"), seo.get("description")) != tuple(sg):
            ziel_seo, wie = {"title": seo.get("title"), "description": seo.get("description")}, wie + "; SEO bleibt (nicht mehr unsere)"
        if html == live and ziel_seo == {"title": seo.get("title"), "description": seo.get("description")}:
            ausgabe(f"  = {h}: nichts zurückzusetzen ({wie})"); ok += 1; continue
        if not scharf:
            ausgabe(f"  (Trocken) {h}: {wie}"); continue
        r = shopf(M10, {"i": {"id": d["id"], "descriptionHtml": html, "seo": ziel_seo}})["collectionUpdate"]
        if r["userErrors"]:
            ausgabe(f"  ✗ {h}: {json.dumps(r['userErrors'], ensure_ascii=False)[:140]}"); fehler += 1; continue
        ok += 1
        ausgabe(f"  ✓ {h}: zurück ({wie})")
    ausgabe(f"{NAME}: Rückweg {ok} zurückgesetzt · {fehler} Fehler" + ("" if scharf else " (Trockenlauf)"))
    return 1 if fehler else 0


def wache(P, shopf, ausgabe=print):
    """Nur lesend. 0 = in Ordnung, 1 = Befund (Zeile beginnt mit ⚠️), 2 = unklar (Shop nicht lesbar)."""
    ledger = lade_ledger(P)
    if not ledger:
        ausgabe(f"{NAME}: noch nichts geschrieben"); return 0
    texte = {t["handle"]: t for t in k.lade_texte(P.texte)}
    sperre = lade_sperre(P)
    fehl, ok = [], 0
    for h in sorted(ledger):
        try:
            d = shopf(Q10, {"h": h})["c"]
        except Exception as e:                                      # nie «0 Befunde» melden, wenn der Shop nicht antwortet
            ausgabe(f"{NAME}: unklar ({type(e).__name__}: {str(e)[:100]})"); return 2
        t = texte.get(h)
        if not d or not t:
            fehl.append(f"{h}: Kollektion/Text fehlt"); continue
        marke = re.match(r"<h2>.*?</h2>", t["abschnitt_html"]).group(0)
        n = (d["descriptionHtml"] or "").count(marke)
        weg = k.schutz_verloren(ledger[h]["html"], d["descriptionHtml"])
        seo = d["seo"] or {}
        if n != 1 or weg:
            fehl.append(f"{h}: Abschnitt {n}×" + (f", Schutz weg {weg}" if weg else ""))
        elif seo.get("title") != t["seo_title"] or seo.get("description") != t["seo_meta"]:
            fehl.append(f"{h}: SEO-Titel/-Meta weichen ab (anderer Schreiber?)")
        else:
            ok += 1
    verboten = sorted(h for h in ledger if h in sperre["kontrolle"] or h in sperre["behandelt"])
    if verboten:
        fehl.append(f"Handle aus dem Zufallsversuch 1207 im Ledger: {verboten[:5]}")
    kopf = (WARN + " ") if fehl else ""
    ausgabe(f"{kopf}{NAME}: {ok}/{len(ledger)} Abschnitte heil" + (" · " + "; ".join(fehl[:5]) if fehl else ""))
    return 1 if fehl else 0


# ───────────────────────────── Auftrag bauen (liest live, schreibt nur Repo-Dateien) ─────────────────────────────
HINWEISE = {
    "neu-eingetroffen": [
        "Smart-Regel: Tag «neuheit». Die CJ-Importer setzen ihn bei jedem Import und entfernen ihn nie: die Seite sammelt alles, was seit Mitte August als Neuheit hereinkam (Zahlen: produkte/aktiv).",
        "Reihenfolge MANUAL: vorn 24 Karten, die automation/neuheiten_rotation.py einmal täglich je Warenwelt nach vorn holt (nur wenn der Aufseher läuft), dahinter Anlegereihenfolge. Nichts davon ist zugesagt: keine Häufigkeits- oder Aktualitätsaussage (Tor frische), nichts über «neueste» oder «frisch».",
        "Beschreibe die Seite als Sammlung der als «Neuheit» markierten Artikel aus vielen Bereichen (Typen siehe Paket), nicht als Liste des Neuesten. Hilfe zum Finden: Filter, Suche, Rubriken (Nachbarn).",
        "Kollektionstitel «Neuheiten 2026» veraltet am 01.01.2027: keine Jahreszahl im SEO-Titel/-Meta (kein Tor, aber sie wäre in drei Wochen falsch).",
    ],
    "konsolen-zubehoer": [
        "Plattform- und Markennamen (Nintendo, Switch, PS4/PS5, Xbox, Steam Deck, Joy-Con …) sind verboten, auch wenn sie in den Titeln stehen (Tor Marke aus 1207 + konsole): sage «Konsole», «Handheld», «Controller» und verweise auf die Angabe im Titel.",
        "konsolen-zubehoer-ladestationen teilt die meisten Mitglieder: dieser Abschnitt = Überblick (Konsolen/Handhelds, Controller, Hüllen, Adapter); Laden, Kühlen, Netzteile gehören dorthin. --duplikate prüft.",
    ],
    "konsolen-zubehoer-ladestationen": [
        "Plattform- und Markennamen sind verboten (siehe konsolen-zubehoer). Schwerpunkt dieses Abschnitts: Laden, Ladestationen, Kühlung, Netzteile — nicht der Gesamtüberblick (der gehört zu konsolen-zubehoer).",
    ],
    "smartwatches-anruf": [
        "Die Eltern-Seite smartwatches hat schon eine Kaufberatung (elektronik_seo_0512): keine Sätze übernehmen, der Abschnitt gilt der Anruffunktion (Bluetooth-Telefonie, Lautsprecher/Mikrofon, Kopplung, Android/iOS). --duplikate prüft gegen 0512.",
        "Unter den Mitgliedern auch Kinder- und Senioren-Telefonuhren mit Ortung: keine Sicherheits-/Schutzversprechen. Messwerte nur als Richtwerte für den Alltag (Tor wearable: kein Blutdruck, EKG, Diagnose).",
    ],
    "usb-lade-rucksaecke": [
        "Der USB-Anschluss am Rucksack leitet in der Regel Strom einer eigenen Powerbank nach aussen; ob eine Powerbank dabei ist, steht nirgends belegt: keine Aussage zu Akku/Powerbank im Lieferumfang (Tor rucksack).",
    ],
    "tisch-nachttischlampen": [
        "Die Hub-Seite lampen-leuchten hat schon eine Kaufberatung (elektronik_seo_0512) und verlinkt hierher: keine Sätze übernehmen. Lampen-Tor aus 0512: keine Augen-, Schlaf-, Entspannungs- oder Gesundheitsaussagen.",
    ],
    "elektronik-handy": [
        "Die Regel greift Titel (Handyhülle, Handy-Hülle, Panzerglas, Handyhalter, Handy-Halter): rund vier Fünftel der aktiven Mitglieder sind Halter und Hüllen, der Rest Nebenartikel mit Halterung (Yogamatte, Tastatur …). Schreibe über Halter und Hüllen; Hüllen passen nur zum genauen Modell.",
        "Nachbarn handyhalter-staender und handy-zubehoer (Hub, hat schon Text in elektronik_seo_0512): keine Sätze übernehmen, --duplikate prüft.",
    ],
    "drohnen-mit-kamera-4k": [
        "Rund ein Drittel der Mitglieder ist DRAFT (CH-Linien-Prüfung der Risikoklasse Drohne/Akku läuft): die Auswahl verändert sich noch. «4K» steht in vielen Titeln als Angabe des Lieferanten: nur als Angabe, nie als belegte Auflösung («echte 4K» ist verboten).",
        "Registrierungs-/Betriebsregeln nur allgemein erwähnen und auf die Drohnen-Rubrik verweisen (keine Rechtsauskunft). Keine Kinder-/Sicherheits-/Prüfzeichen-Aussagen (SPIEL-Liste aus 0512).",
    ],
    "nagellampen-fraeser": [
        "Mehrere Titel sagen «Lichttherapie» (Gesundheitswort, im Tor verboten): nicht übernehmen. UV-/LED-Lampen nur als Geräte zum Aushärten von Gel-Lack beschreiben; Fräser und Polierer sind elektrische Nagelgeräte (keine Klingen).",
    ],
}


REGELN = [
    "Form: nur h2/h3/p/ul/li/strong/em/a ohne Attribute (a nur mit href), ausgeglichen; genau ein H2 am Anfang, 1–3 H3; 120–260 Wörter; du-Form, kein ß, kein «!», keine Emojis.",
    "Verboten (Tore aus 1207): Hype-/Qualitätswörter, Zusagen (Preis, Lieferung, Rückgabe, Rabatt, Lager, Schweiz/Swiss, Stückzahlen), Heil-/Gesundheits-/Sicherheits-/Prüfzeichen-Aussagen, Marken, Risikowörter (Klinge, Waffe …).",
    "Beleg: Material-/Merkmalswörter nur, wenn sie in ≥ 2 aktiven Titeln oder Tags stehen — siehe belegwoerter_zugelassen je Handle (1207-Liste und Elektronik-Zusatz: GPS, NFC, WLAN, 4K, HDMI, OLED, IP67 …). Fakten sonst nur aus den Titeln und Tags im Paket.",
    "Links: höchstens 3, nur /collections/<handle> aus der Liste «nachbarn» des Handles (oder eine andere veröffentlichte Kollektion mit ≥ 15 Produkten); NIE auf die eigene Seite, NIE auf Kollektionen des Zufallsversuchs 1207 (86 Kontrolle, 80 behandelt), nie auf Hilfs-Kollektionen (startseite-pool-, mengenrabatt-).",
    "Je Warengruppe zusätzliche Verbotslisten (gate_gruppen je Handle); neu-eingetroffen: keine Aussage zu Häufigkeit oder Aktualität (täglich, laufend, aktuell, frisch, neueste, brandneu …), kein «kuratiert»/«beliebt».",
    "Nichts wiederholen: die Texte werden gegen die 80 Texte von 1207 und die von elektronik_seo_0512 auf gleiche 5-Wort-Folgen geprüft (--duplikate); namentlich genannte Produktnamen in «» müssen ein aktives Produkt tragen (kollektionstexte_wahrheit.py).",
    "Prüfen: python3 automation/kollektionstexte_batch10_0812.py --pruefen (ohne Netz), danach --duplikate. Den Kopftext und alle Schutzblöcke fasst das Verfahren nicht an.",
]


def auftrag_bauen(P, handles=None, ausgabe=print):
    """Liest live (nur lesend) und schreibt pakete/*.json, kollektionen_bekannt.json und AUFTRAG.json. Nimmt Handles heraus, bei denen das Verfahren nicht passt (→ «entfernt»)."""
    handles = handles or HANDLES
    sperre = lade_sperre(P)
    ausschluss = sperre["kontrolle"] | sperre["behandelt"]
    index, menue = kp.lade_index(), kp.lade_menue()
    os.makedirs(P.pakete, exist_ok=True)
    json.dump({h: c["n"] for h, c in index.items()}, open(P.bekannt, "w", encoding="utf-8"), ensure_ascii=False)
    gids = {}
    je, entfernt, abweichungen = {}, [], []
    for h in handles:
        if h in sperre["kontrolle"] or h in sperre["behandelt"]:
            entfernt.append({"handle": h, "grund": "gehört zum Zufallsversuch 1207 (zuteilung.json): bleibt unberührt"}); continue
        paket, info = kp.baue(h, index, menue, ausschluss, "batch10", MAX_AKTIV, MAX_TITEL)
        if paket is None:
            entfernt.append({"handle": h, "grund": info}); continue
        kopf = info["kopf"]
        alt = kopf["html"]
        grund = struktur_auffaellig(alt)
        kw = k.woerter(kopf_von(alt))
        if grund or kw >= 60 or paket["aktiv_gelesen"] < 8:
            entfernt.append({"handle": h, "grund": grund or (f"Kopftext schon lang ({kw} Wörter)" if kw >= 60 else f"nur {paket['aktiv_gelesen']} aktive Mitglieder (< 8)")}); continue
        gids[h] = kopf["id"]
        extra = [{"handle": x, "titel": index[x]["titel"], "produkte": index[x]["n"], "grund": ["redaktionell: Schwester-Seite der Startseite"], "punkte": 0}
                 for x in ("hype-jetzt", "trends-gadgets") if h == "neu-eingetroffen" and x in index and x not in ausschluss and index[x]["n"] >= kp.MIN_PRODUKTE]
        nb = (info["nachbarn"] + [e for e in extra if e["handle"] not in {n["handle"] for n in info["nachbarn"]}])
        je[h] = {"titel": kopf["titel"], "produkte": kopf["n"], "sortierung": kopf["sortierung"], "regel": kopf["regel"], "aktiv_gelesen": paket["aktiv_gelesen"],
                 "kopf_woerter": kw, "kopf_html": kopf_von(alt), "schutzbloecke": schutz_status(alt), "kopf_hinweis": kopf_hinweis(h, alt),
                 "gate_gruppen": (["frische"] if h in FRISCHE_HANDLES else []) + [n for n, (hs, _, _) in GRUPPEN.items() if h in hs],
                 "nachbarn": nb, "belegwoerter_zugelassen": beleg_zugelassen(paket), "hinweise": HINWEISE.get(h, [])}
        open(os.path.join(P.pakete, f"{h}.json"), "w", encoding="utf-8").write(json.dumps(paket, ensure_ascii=False, indent=1))
        ausgabe(f"  ✓ {h}: {paket['aktiv_gelesen']} aktive gelesen, {len(nb)} Nachbarn")
    # exakte Zahlen ACTIVE (productsCount zählt auch Entwürfe); neu-eingetroffen: die Smart-Regel hat Tag neuheit
    aktiv = kp.aktiv_zahlen(gids.values())
    for h, gid in gids.items():
        je[h]["aktiv"] = aktiv.get(gid)
        je[h]["entwurf_anteil"] = round(1 - je[h]["aktiv"] / je[h]["produkte"], 2) if je[h]["aktiv"] is not None and je[h]["produkte"] else None
        if h in SOLL and SOLL[h] != je[h]["produkte"]:
            abweichungen.append(f"{h}: Folgeaufgabe {SOLL[h]}, Shop zählt {je[h]['produkte']} (productsCount)")
        if h in SOLL and je[h]["aktiv"] is not None and je[h]["aktiv"] < 0.8 * SOLL[h]:
            abweichungen.append(f"{h}: nur {je[h]['aktiv']} aktiv (Folgeaufgabe {SOLL[h]}, der Rest ist DRAFT)")
        # Nachbarn: zusätzlich ≥ 15 AKTIVE (die Gate-Grenze zählt productsCount, eine Seite mit 15 Entwürfen wäre ein leeres Ziel)
    na = kp.aktiv_zahlen({index[n["handle"]]["id"] for h in je for n in je[h]["nachbarn"]})
    for h in je:
        for n in je[h]["nachbarn"]:
            n["aktiv"] = na.get(index[n["handle"]]["id"])
        je[h]["nachbarn"] = [n for n in je[h]["nachbarn"] if n["aktiv"] is None or n["aktiv"] >= kp.MIN_PRODUKTE]
    for h in je:
        je[h]["paket"], je[h]["text_ziel"] = f"pakete/{h}.json", f"texte/{h}.json"
    auftrag = {"erstellt": jetzt(), "werkzeug": "automation/kollektionstexte_batch10_0812.py --auftrag-bauen", "folgeaufgabe": "dropship/alle-aufgaben-0612/FOLGEAUFGABEN.md Punkt 6",
               "text_format": {"datei": "texte/<handle>.json", "felder": {"handle": "wie in handles", "abschnitt_html": "<h2>…</h2> + Stichpunkte + 1–3 <h3>-Fragen", "seo_title": "höchstens 60 Zeichen, endet auf « | LuxeStyle»",
                                                                             "seo_meta": f"90–155 Zeichen, endet auf «{k.GRATIS}»"}},
               "regeln": REGELN, "handles": [h for h in handles if h in je], "entfernt": entfernt, "abweichungen_zur_folgeaufgabe": abweichungen,
               "stichprobe": {"max_aktiv": MAX_AKTIV, "max_titel": MAX_TITEL, "hinweis": "1207: 60/40; hier alle aktiven Mitglieder bis 250 (Format gleich, Belegprüfung nur mit mehr Titeln)"},
               "gesperrte_link_ziele": {"kontrolle_1207": len(sperre["kontrolle"]), "behandelt_1207": len(sperre["behandelt"]), "quelle": "dropship/kollektionstexte-1207/zuteilung.json",
                                        "behandelte_erlaubt": BEHANDELTE_LINKS_ERLAUBT},
               "je_handle": je}
    json.dump(auftrag, open(P.auftrag, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ausgabe(f"{NAME}: AUFTRAG {len(auftrag['handles'])} Handles · {len(entfernt)} entfernt · {len(abweichungen)} Abweichungen → {os.path.relpath(P.auftrag, REPO)}")
    return 0


# ═══════════════════════ Selbsttest: Kanarienvögel, Mutationsprobe, Fake-Shop (ohne Netz) ═══════════════════════
GRUPPEN_PROBEN = {   # name: (Satz, den die Gruppe fangen MUSS, ehrlicher Satz, den sie durchlassen MUSS)
    "konsole": ("Passend für die Switch und die PS5.", "Prüfe im Titel, für welche Konsole das Zubehör gedacht ist."),
    "drohne": ("Mit echter 4K Auflösung in Kinoqualität.", "Für Drohnen mit Kamera gelten Registrierungs- und Betriebsregeln, informiere dich vor dem ersten Flug."),
    "licht": ("Das Licht ist augenfreundlich.", "Warmweisses Licht wirkt gemütlich."),
    "wearable": ("Die Uhr misst Blutdruck und EKG.", "Die Messwerte sind Richtwerte für den Alltag."),
    "handy": ("Der Halter passt für alle Handys und für das Galaxy.", "Hüllen passen nur zum genauen Handymodell."),
    "rucksack": ("Eine Powerbank inklusive macht ihn diebstahlsicher.", "Der USB-Anschluss leitet Strom von deiner eigenen Powerbank ans Kabel."),
    "nagel": ("Schonend und schmerzfrei wie im Salon.", "Gel-Lack härtet unter UV- oder LED-Licht, die Zeit steht in der Anleitung."),
}
FRISCHE_ZUSAETZLICH = ["Neue Artikel kommen täglich dazu.", "Wöchentlich neue Ware.", "Stündlich aktualisiert.", "Ständig neue Ware.", "Jeden Tag neue Ware.", "Immer frisch.", "Topaktuell.",
                       "Aktuell im Sortiment.", "Brandneu eingetroffen.", "Täglich neu für den täglichen Gebrauch.", "Fortlaufend ergänzt, laufend neu."]
FRISCHE_DURCHLASS = ["Zwei laufende Meter Kabel.", "Das Gerät läuft im laufenden Betrieb.", "Ein Netzteil für den täglichen Gebrauch.", "Der Neustart dauert kurz.", "Ein erfrischendes Design.",
                     "Aktive Filter helfen bei der Suche.", "Die Laufzeit steht beim Artikel.", "Stetige Bewegung hilft.", "Hier stehen Artikel mit der Markierung Neuheit."]
MUTANTEN = [   # (Name, Muster, Ersatz) — das Muster muss genau 1× oberhalb der Marke stehen; der Selbsttest der Kanarienvögel MUSS an jedem Mutanten fallen
    ("frische gilt für ALLE Handles", "    if handle not in FRISCHE_HANDLES:\n        return []", "    if False:\n        return []"),
    ("frische gilt für KEINEN Handle", 'FRISCHE_HANDLES = ("neu-eingetroffen",)', "FRISCHE_HANDLES = ()"),
    ("frische nimmt «täglichen Gebrauch» nicht aus", '    s = IDIOM_TAEGLICH.sub(" ", sichttext)', "    s = sichttext"),
    ("frische: Wortliste leer", "FRISCHE_RE = frische_regex()", 'FRISCHE_RE = re.compile(r"(?!x)x")'),
    ("frische: Treffer wird nicht gemeldet", "    m = FRISCHE_RE.search(s)\n    if m:", "    m = None\n    if m:"),
    ("frische: HUB-Liste aus 0512 nicht angewandt", "    m = e5.HUB_VERBOTEN.search(s)", "    m = None"),
    ("links: eigene Kollektion erlaubt", '        if h == handle:\n            f.append("Link auf die eigene Kollektion")', '        if False:\n            f.append("Link auf die eigene Kollektion")'),
    ("links: Kontrollgruppe erlaubt", "        elif h in kontrolle:", "        elif False:"),
    ("links: behandelte erlaubt", "        elif h in behandelt and not behandelte_erlaubt:", "        elif False:"),
    ("links: Schalter kehrt sich um", "        elif h in behandelt and not behandelte_erlaubt:", "        elif h in behandelt and behandelte_erlaubt:"),
    ("links: Voreinstellung erlaubt die behandelten", "BEHANDELTE_LINKS_ERLAUBT = False", "BEHANDELTE_LINKS_ERLAUBT = True"),
    ("links: Hilfs-Kollektionen erlaubt", "        elif HILFS_KOLLEKTION.match(h):", "        elif False:"),
    ("links: Hilfs-Muster trifft nie", "HILFS_KOLLEKTION = kp.KEIN_LINKZIEL", 'HILFS_KOLLEKTION = re.compile(r"(?!x)x")'),
    ("links: Link-Prüfung wird ausgelassen", '    f += link_fehler(html, h, sperre["kontrolle"], sperre["behandelt"], behandelte_erlaubt)', "    pass"),
    ("gesamt: Tore aus 1207 werden nicht gerufen", "    f = k.pruefe(t, paket, bekannte)", "    f = []"),
    ("gesamt: Frische-Tor wird nicht gerufen", "    f += frische_fehler(h, s)", "    pass"),
    ("gesamt: Gruppen-Tore werden nicht gerufen", "    f += gruppen_fehler(h, s)", "    pass"),
    ("gesamt: Beleg-Zusatz wird nicht gerufen", "        f += beleg_zusatz_fehler(s, paket)", "        pass"),
    ("gesamt: SEO-Titel/-Meta bleiben ungeprüft", '    return k.text(html) + " " + st + " " + sm.replace(k.GRATIS, "")', "    return k.text(html)"),
    ("gruppen gelten für ALLE Handles", "        if handle in handles:", "        if True:"),
    ("gruppen gelten für KEINEN Handle", "        if handle in handles:", "        if False:"),
    ("gruppen: Treffer wird nicht gemeldet", '            if m:\n                f.append(f"{was}: «{m.group(0)}»")', '            if False:\n                f.append(f"{was}: «{m.group(0)}»")'),
    ("beleg: Schwelle 0 (nie Fund)", "            if n < 2:", "            if n < 0:"),
    ("beleg: Schwelle 1 (ein Titel genügt)", "            if n < 2:", "            if n < 1:"),
    ("beleg: Tags zählen nicht", "            n = sum(1 for t in titel if rx.search(t)) + sum(1 for t in tags if rx.search(t))", "            n = sum(1 for t in titel if rx.search(t))"),
    ("beleg: Stammwörter fehlen", "+ [(w, True) for w in BELEG_ZUSATZ_STAMM]:", "+ []:"),
    ("beleg: ganze Wörter fehlen", "    for w, stamm in [(w, False) for w in BELEG_ZUSATZ] +", "    for w, stamm in [] +"),
    ("beleg: Wortgrenze vorn fehlt («Schalte» träfe «lte»)", 'return re.compile(r"(?<![a-zäöüß0-9])" + re.escape(w) +', "return re.compile(re.escape(w) +"),
    ("beleg: Wortgrenze hinten fehlt («4kg» träfe «4k»)", '("" if stamm else r"(?![a-zäöüß0-9])"))', '"")'),
]


def regex_mutanten(tore):
    """Je Regex-Zeile ein Mutant, der nie trifft (Zeile = ganze Zuweisung), und je Zeile der Frische-Liste ein Mutant ohne diese Zeile."""
    out = []
    for name in ("KONSOLE_RE", "DROHNE_RE", "WEARABLE_RE", "HANDY_RE", "RUCKSACK_RE", "NAGEL_RE", "LICHT_RE", "BELEG_ZUSATZ"):
        zeile = next(z for z in tore.split("\n") if z.startswith(name + " = "))
        out.append((f"{name} trifft nie", zeile + "\n", (f'{name} = re.compile(r"(?!x)x")' if name != "BELEG_ZUSATZ" else "BELEG_ZUSATZ = []") + "\n"))
    a = tore.index("FRISCHE_ZEILEN = [\n")
    b = tore.index("\n]\n", a)
    for z in tore[a:b].split("\n")[1:]:
        out.append((f"Frische-Zeile «{z.split(chr(34))[1]}» fehlt", z + "\n", ""))
    return out


def lade_mutant(quelle):
    mod = types.ModuleType("kollektionstexte_batch10_mutant")
    mod.__file__ = __file__
    exec(compile(quelle, __file__, "exec"), mod.__dict__)
    return mod


def kanarien(mod):
    """Fehlerliste der Kanarienvögel gegen das Modul `mod` (das echte oder ein Mutant). Leer = jedes Tor tut, was es soll. Die Beispiele kommen aus DIESEM Modul, die Tore aus `mod`."""
    f = []
    sp = {"kontrolle": {"ctrl-koll"}, "behandelt": {"beh-koll"}}
    bek = {"schmuck": 500, "ctrl-koll": 40, "beh-koll": 40, "nachbar": 40, "startseite-pool-trends": 40, "mengenrabatt-ab-2-stueck": 900}

    def erwarte(name, bed):
        if not bed:
            f.append(name)

    def voll(h, satz=None, link=None, paket=k.PAKET_GUT, titel=None, **kw):
        html = k.GUT["abschnitt_html"]
        if satz:
            html = html.replace("<strong>Pflege:</strong> Wische", f"<strong>Pflege:</strong> {satz} Wische", 1)
        if link:
            html = html.replace("/collections/schmuck", link, 1)
        return mod.pruefe_batch10(dict(k.GUT, handle=h, abschnitt_html=html, seo_title=titel or k.GUT["seo_title"]), paket, bek, sp, **kw)

    def hat(fl, stichwort):
        return any(stichwort in x for x in fl)
    for h in HANDLES:
        erwarte(f"Gutfall {h} fällt durch: {voll(h)}", voll(h) == [])
    erwarte("1207-Tor (Sie-Form) wirkt im Gesamttor", hat(voll("neu-eingetroffen", "Messen Sie den Fingerumfang bei Ihnen."), "Sie-Form"))
    # (a) Frische
    for name, _, bsp in FRISCHE_ZEILEN:
        erwarte(f"frische fängt «{bsp}» (Zeile {name})", hat(voll("neu-eingetroffen", bsp), "Häufigkeits-/Aktualitätszusage"))
    for s in FRISCHE_ZUSAETZLICH:
        erwarte(f"frische fängt «{s}»", hat(voll("neu-eingetroffen", s), "Häufigkeits-/Aktualitätszusage"))
    for s in FRISCHE_DURCHLASS:
        erwarte(f"frische lässt «{s}» durch", mod.frische_fehler("neu-eingetroffen", s) == [])
    erwarte("frische fängt auch im SEO-Titel", hat(voll("neu-eingetroffen", titel="Täglich neue Artikel | LuxeStyle"), "Häufigkeits-/Aktualitätszusage"))
    erwarte("frische gilt nur für neu-eingetroffen", all(mod.frische_fehler(h, "Täglich aktuell kuratiert und laufend neu.") == [] for h in HANDLES if h != "neu-eingetroffen"))
    erwarte("HUB-Liste aus 0512 greift (kuratiert, beliebt)", hat(voll("neu-eingetroffen", "Beliebte Artikel, kuratiert für dich."), "Kuratier"))
    # (b) Links
    erwarte("Link auf die Kontrollgruppe wird gefangen", hat(voll("usb-lade-rucksaecke", link="/collections/ctrl-koll"), "Kontrollgruppe"))
    erwarte("Link auf eine behandelte Kollektion wird gefangen", hat(voll("usb-lade-rucksaecke", link="/collections/beh-koll"), "behandelte Kollektion"))
    erwarte("Link auf die eigene Kollektion wird gefangen", hat(voll("usb-lade-rucksaecke", link="/collections/usb-lade-rucksaecke"), "eigene Kollektion"))
    erwarte("Link auf einen Nachbarn ist erlaubt", voll("usb-lade-rucksaecke", link="/collections/nachbar") == [])
    erwarte("Link auf eine Hilfs-Kollektion (startseite-pool-, mengenrabatt-) wird gefangen", hat(voll("usb-lade-rucksaecke", link="/collections/startseite-pool-trends"), "Hilfs-Kollektion")
            and hat(voll("usb-lade-rucksaecke", link="/collections/mengenrabatt-ab-2-stueck"), "Hilfs-Kollektion"))
    erwarte("Schalter BEHANDELTE_LINKS_ERLAUBT=True erlaubt behandelte, nie die Kontrollgruppe",
            voll("usb-lade-rucksaecke", link="/collections/beh-koll", behandelte_erlaubt=True) == [] and hat(voll("usb-lade-rucksaecke", link="/collections/ctrl-koll", behandelte_erlaubt=True), "Kontrollgruppe"))
    # (d) Gruppen
    erwarte("jede Gruppe hat eine Probe", set(GRUPPEN) == set(GRUPPEN_PROBEN))
    for g, (handles, _, was) in GRUPPEN.items():
        bad, gut = GRUPPEN_PROBEN[g]
        erwarte(f"Gruppe {g}: «{bad}» wird gefangen", all(hat(mod.gruppen_fehler(h, bad), was) for h in handles))
        erwarte(f"Gruppe {g}: der ehrliche Satz bleibt", all(mod.gruppen_fehler(h, gut) == [] for h in handles))
        erwarte(f"Gruppe {g}: gilt nur für ihre Handles", all(not hat(mod.gruppen_fehler(h, bad), was) for h in HANDLES if h not in handles))
        erwarte(f"Gruppe {g}: auch im Gesamttor", hat(voll(handles[0], bad), was))
    # (e) Beleg-Zusatz
    leer = {"mitglieder_titel": ["Uhr", "Ring"], "tags_haeufig": []}
    erwarte("Beleg: GPS ohne Beleg wird gefangen", hat(mod.beleg_zusatz_fehler("Die Uhr hat GPS.", leer), "gps"))
    erwarte("Beleg: GPS in nur EINEM Titel genügt nicht", hat(mod.beleg_zusatz_fehler("Die Uhr hat GPS.", {"mitglieder_titel": ["Uhr mit GPS", "Ring"], "tags_haeufig": []}), "gps"))
    erwarte("Beleg: GPS in zwei Titeln gilt", mod.beleg_zusatz_fehler("Die Uhr hat GPS.", {"mitglieder_titel": ["Uhr mit GPS", "GPS Tracker"], "tags_haeufig": []}) == [])
    erwarte("Beleg: zwei Tags gelten als Beleg", mod.beleg_zusatz_fehler("Mit WLAN verbunden.", {"mitglieder_titel": ["Uhr"], "tags_haeufig": ["anschluss-wlan (16×)", "wlan-modul (2×)"]}) == [])
    erwarte("Beleg: Stammwort «Touchscreen» ohne Beleg wird gefangen", hat(mod.beleg_zusatz_fehler("Mit Touchscreen.", leer), "touchscreen"))
    erwarte("Beleg: «4kg» ist kein «4K»", mod.beleg_zusatz_fehler("Trägt bis 4kg Last.", leer) == [])
    erwarte("Beleg: «Schalte» enthält kein «lte»", mod.beleg_zusatz_fehler("Schalte das Gerät aus.", leer) == [])
    erwarte("Beleg: im Gesamttor", hat(voll("smartwatches-anruf", "Die Uhr hat GPS."), "gps"))
    return f


def frische_tabelle_pruefen(ok):
    """Jede Zeile der Frische-Liste: ihr Beispielsatz trifft NUR sie, und ohne sie kommt er durch (Mutation je Zeile, ohne Quelltext-Eingriff)."""
    for i, (name, rx, bsp) in enumerate(FRISCHE_ZEILEN):
        eigene = re.compile(rx, re.I)
        andere = [n for j, (n, r, _) in enumerate(FRISCHE_ZEILEN) if j != i and re.search(r, bsp, re.I)]
        ok(f"Frische-Zeile «{name}»: das Beispiel trifft nur sie (auch: {andere})", bool(eigene.search(bsp)) and not andere)
        ohne = frische_regex([z for j, z in enumerate(FRISCHE_ZEILEN) if j != i])
        ok(f"Frische-Zeile «{name}»: ohne sie kommt das Beispiel durch (Mutante erkannt)", not ohne.search(IDIOM_TAEGLICH.sub(" ", bsp)))


def mutationsprobe(ok, ausgabe=print):
    quelle = open(__file__, encoding="utf-8").read()
    i = re.search(r"^# ═+ ENDE DER TORE", quelle, re.M).start()          # die Marke steht genau 1× als Zeilenanfang
    tore, rest = quelle[:i], quelle[i:]
    mutanten = MUTANTEN + regex_mutanten(tore)
    ueber, erkannt = [], 0
    for name, alt, neu in mutanten:
        if tore.count(alt) != 1:
            ok(f"Mutant «{name}»: das Muster steht {tore.count(alt)}× statt 1× oberhalb der Marke", False)
            continue
        try:
            fl = kanarien(lade_mutant(tore.replace(alt, neu, 1) + rest))
        except Exception as e:                                       # ein Mutant, der nicht einmal läuft, ist kein Beweis
            ok(f"Mutant «{name}» lädt nicht: {type(e).__name__}: {str(e)[:80]}", False)
            continue
        if fl:
            erkannt += 1
        else:
            ueber.append(name)
    ok(f"Mutationsprobe: alle {len(mutanten)} Mutanten erkannt (überlebt: {ueber})", not ueber)
    ok("unmutierte Kopie besteht alle Kanarienvögel (sonst zählt kein «erkannt»)", kanarien(lade_mutant(quelle)) == [])
    return erkannt, len(mutanten)


class FakeShop:
    """Spielt Shopify für die zwei Abfragen dieses Skripts (Lesen per Handle, collectionUpdate). Schreibt nichts ausser in seinen Speicher."""
    def __init__(self, daten, abweichen=(), userfehler=()):
        self.c = {h: {"id": f"gid://shopify/Collection/{n}", "handle": h, "descriptionHtml": html, "seo": {"title": st, "description": sm}, "pub": True}
                  for n, (h, (html, st, sm)) in enumerate(daten.items(), 1)}
        self.abweichen, self.userfehler, self.mutationen = set(abweichen), set(userfehler), []

    def __call__(self, q, v=None):
        if "collectionUpdate" in q:
            i = v["i"]
            h = next(h for h, c in self.c.items() if c["id"] == i["id"])
            self.mutationen.append(h)
            if h in self.userfehler:
                return {"collectionUpdate": {"collection": None, "userErrors": [{"field": ["x"], "message": "kaputt"}]}}
            self.c[h]["descriptionHtml"], self.c[h]["seo"] = i["descriptionHtml"], dict(i["seo"])
            return {"collectionUpdate": {"collection": {"id": i["id"]}, "userErrors": []}}
        c = self.c.get(v["h"])
        d = json.loads(json.dumps(c)) if c else None
        if d and v["h"] in self.abweichen and v["h"] in self.mutationen:
            d["descriptionHtml"] = d["descriptionHtml"].replace("<h2>", "<h3>", 1)
        return {"c": d}


def pipeline_tests(ok):
    """Schreiben, Rücklesen, Rückweg, Wache, Prüfen, Dubletten — gegen einen Fake-Shop und einen Wegwerf-Ordner. Der echte Shop und das Repo bleiben unberührt."""
    alt = {"neu-eingetroffen": "<p>Kopf eins.</p>",
           "konsolen-zubehoer": '<p>Kopf zwei.</p>\n<!-- ls-verwandt --><p class="ls-verwandt-eltern">Zur Übersicht: <a href="/collections/schmuck">Schmuck</a></p><!-- /ls-verwandt -->',
           "usb-lade-rucksaecke": "<p>Kopf drei.</p>\n<p>🚚 Lieferzeit auf jeder Produktseite · X</p><!--gd2-->\n<h2>Häufige Fragen</h2><p>x</p>\n<!-- ls-verwandt --><p>l</p><!-- /ls-verwandt -->"}
    seo0 = ("Alter Titel", "Alte Beschreibung.")
    abschnitt = k.GUT["abschnitt_html"].strip()
    still = []
    with tempfile.TemporaryDirectory() as tmp:
        def neu_pfade(name):
            o = os.path.join(tmp, name)
            P = Pfade(ordner=o, stand=os.path.join(o, "stand.json"), zuteilung=os.path.join(o, "zuteilung.json"))
            P.pakete = os.path.join(o, "pakete")
            os.makedirs(P.texte)
            os.makedirs(P.pakete)
            json.dump({"kontrolle": ["ctrl-koll"], "behandelt": ["beh-koll"]}, open(P.zuteilung, "w"))
            json.dump({"handles": list(alt)}, open(P.auftrag, "w"))
            json.dump({"schmuck": 500, "ctrl-koll": 40, "beh-koll": 40, "nachbar": 40}, open(P.bekannt, "w"))
            for h in alt:
                json.dump(k.PAKET_GUT, open(os.path.join(P.pakete, f"{h}.json"), "w"))
                json.dump(dict(k.GUT, handle=h), open(os.path.join(P.texte, f"{h}.json"), "w"))
            return P

        def neuer_shop(**kw):
            return FakeShop({h: (html, *seo0) for h, html in alt.items()}, **kw)

        def ausg(zeilen):
            return zeilen.append
        # Trockenlauf
        P, fs, z = neu_pfade("trocken"), neuer_shop(), []
        rc = anwenden(P, fs, False, ausgabe=ausg(z), warte=0)
        ok("Trockenlauf: Exit 0, nichts geschrieben, kein Ledger", rc == 0 and fs.mutationen == [] and not os.path.exists(P.ledger) and not os.path.exists(P.indexnow))
        ok("Trockenlauf: letzte Zeile trägt den Namen und «Trockenlauf»", z[-1].startswith(NAME + ":") and "Trockenlauf" in z[-1])
        # Vorlauf-Fehler → NICHTS geschrieben (auch nicht die guten)
        P, fs, z = neu_pfade("vorlauf"), neuer_shop(), []
        json.dump(dict(k.GUT, handle="neu-eingetroffen", seo_title="Täglich neue Artikel | LuxeStyle"), open(os.path.join(P.texte, "neu-eingetroffen.json"), "w"))
        rc = anwenden(P, fs, True, ausgabe=ausg(z), warte=0)
        ok("SCHARF mit einem schlechten Text: Exit 1 und KEINE einzige Schreibabfrage (alles oder nichts)", rc == 1 and fs.mutationen == [] and not os.path.exists(P.ledger))
        P, fs, z = neu_pfade("fehlt"), neuer_shop(), []
        os.remove(os.path.join(P.texte, "konsolen-zubehoer.json"))
        rc = anwenden(P, fs, True, ausgabe=ausg(z), warte=0)
        ok("SCHARF ohne Text für einen Handle der Auftragsliste: Exit 1, nichts geschrieben", rc == 1 and fs.mutationen == [] and any("Text fehlt" in x for x in z))
        # SCHARF
        P, fs, z = neu_pfade("scharf"), neuer_shop(), []
        rc = anwenden(P, fs, True, ausgabe=ausg(z), warte=0)
        ledger = lade_ledger(P)
        ok("SCHARF: Exit 0, drei Schreibabfragen, drei Ledger-Einträge, Stand, IndexNow-Liste", rc == 0 and len(fs.mutationen) == 3 and sorted(ledger) == sorted(alt) and os.path.exists(P.stand)
           and open(P.indexnow).read().split() == [f"/collections/{h}" for h in alt])
        ok("SCHARF: Ledger hält die Altwerte Byte für Byte (Text und SEO)", all(ledger[h]["html"] == alt[h] and ledger[h]["seo_title"] == seo0[0] and ledger[h]["seo_meta"] == seo0[1] for h in alt))
        live_ok = True
        for h in alt:
            kopf, schwanz = k.teile(alt[h])
            live = fs.c[h]["descriptionHtml"]
            live_ok &= live == k.einsetzen(alt[h], abschnitt) and live.startswith(kopf) and live.endswith(schwanz) and not k.schutz_verloren(alt[h], live) and fs.c[h]["seo"] == {"title": k.GUT["seo_title"], "description": k.GUT["seo_meta"]}
        ok("SCHARF: Kopf und Schutzblöcke Byte für Byte erhalten, Abschnitt genau 1×, SEO neu", live_ok)
        ok("SCHARF: letzte Zeile «KOLL-TEXTE-BATCH10: 3 geschrieben · 0 Fehler …»", z[-1].startswith(f"{NAME}: 3 geschrieben · 0 Fehler"))
        n0 = len(fs.mutationen)
        z = []
        rc = anwenden(P, fs, True, ausgabe=ausg(z), warte=0)
        ok("zweiter SCHARF-Lauf: schon eingebaut, keine weitere Schreibabfrage, Exit 0", rc == 0 and len(fs.mutationen) == n0 and sum("schon eingebaut" in x for x in z) == 3)
        # NUR=
        P2, fs2, z = neu_pfade("nur"), neuer_shop(), []
        rc = anwenden(P2, fs2, True, nur=["usb-lade-rucksaecke"], ausgabe=ausg(z), warte=0)
        ok("NUR= schreibt nur den genannten Handle", rc == 0 and fs2.mutationen == ["usb-lade-rucksaecke"])
        # Rücklesen weicht ab → Altwert zurück
        P3, fs3, z = neu_pfade("abweichung"), neuer_shop(abweichen=["konsolen-zubehoer"]), []
        rc = anwenden(P3, fs3, True, ausgabe=ausg(z), warte=0)
        ok("Rücklesen weicht ab: Altwert wieder da, Exit 1, die anderen sind geschrieben", rc == 1 and fs3.c["konsolen-zubehoer"]["descriptionHtml"] == alt["konsolen-zubehoer"]
           and fs3.c["konsolen-zubehoer"]["seo"] == {"title": seo0[0], "description": seo0[1]} and fs3.c["neu-eingetroffen"]["descriptionHtml"] != alt["neu-eingetroffen"])
        P4, fs4, z = neu_pfade("userfehler"), neuer_shop(userfehler=["neu-eingetroffen"]), []
        rc = anwenden(P4, fs4, True, ausgabe=ausg(z), warte=0)
        ok("userErrors: Exit 1, der Fehler wird genannt, die anderen sind geschrieben", rc == 1 and any("kaputt" in x for x in z) and fs4.c["neu-eingetroffen"]["descriptionHtml"] == alt["neu-eingetroffen"] and len(fs4.mutationen) == 3)
        # Rückweg
        z = []
        rc = zurueck(P, fs, True, ausgabe=ausg(z))
        ok("Rückweg: Exit 0, Text UND SEO Byte für Byte auf den Altwerten", rc == 0 and all(fs.c[h]["descriptionHtml"] == alt[h] and fs.c[h]["seo"] == {"title": seo0[0], "description": seo0[1]} for h in alt))
        z = []
        rc = zurueck(P, fs, True, ausgabe=ausg(z))
        ok("Rückweg ist wiederholbar (nichts zurückzusetzen)", rc == 0 and sum("nichts zurückzusetzen" in x for x in z) == 3)
        z = []
        rc = zurueck(P2, fs2, False, ausgabe=ausg(z))
        ok("Rückweg im Trockenlauf schreibt nichts", rc == 0 and len(fs2.mutationen) == 1)
        # Rückweg nach fremder Änderung
        P5, fs5 = neu_pfade("fremd"), neuer_shop()
        anwenden(P5, fs5, True, ausgabe=lambda *a: None, warte=0)
        for h in alt:
            fs5.c[h]["descriptionHtml"] += "<p>fremd</p>"
        fs5.c["neu-eingetroffen"]["seo"] = {"title": "Fremder Titel", "description": "Fremde Beschreibung."}
        z = []
        rc = zurueck(P5, fs5, True, ausgabe=ausg(z))
        ok("Rückweg nach fremder Änderung: nur UNSER Abschnitt weg, der Zusatz des anderen Schreibers bleibt", rc == 0 and all(k.norm(fs5.c[h]["descriptionHtml"]) == k.norm(alt[h] + "<p>fremd</p>") for h in alt))
        ok("Rückweg: ein fremdes SEO bleibt stehen, unseres geht zurück", fs5.c["neu-eingetroffen"]["seo"] == {"title": "Fremder Titel", "description": "Fremde Beschreibung."}
           and fs5.c["konsolen-zubehoer"]["seo"] == {"title": seo0[0], "description": seo0[1]})
        # Wache
        P6, fs6 = neu_pfade("wache"), neuer_shop()
        z = []
        ok("Wache vor dem Schreiben: Exit 0, «noch nichts geschrieben»", wache(P6, fs6, ausgabe=ausg(z)) == 0 and "noch nichts geschrieben" in z[-1])
        anwenden(P6, fs6, True, ausgabe=lambda *a: None, warte=0)
        z = []
        rc = wache(P6, fs6, ausgabe=ausg(z))
        ok("Wache nach dem Schreiben: Exit 0, «3/3 Abschnitte heil», keine ⚠️-Zeile", rc == 0 and z[-1] == f"{NAME}: 3/3 Abschnitte heil")
        fs6.c["konsolen-zubehoer"]["descriptionHtml"] = alt["konsolen-zubehoer"]
        fs6.c["usb-lade-rucksaecke"]["descriptionHtml"] = fs6.c["usb-lade-rucksaecke"]["descriptionHtml"].replace("<!--gd2-->", "")
        z = []
        rc = wache(P6, fs6, ausgabe=ausg(z))
        ok("Wache: fehlender Abschnitt und verlorener Schutzblock → Exit 1, Zeile beginnt mit ⚠️ und nennt beide", rc == 1 and z[-1].startswith(WARN + " " + NAME) and "konsolen-zubehoer: Abschnitt 0×" in z[-1] and "Schutz weg" in z[-1])
        fs7 = neuer_shop()
        anwenden(P6, fs7, True, ausgabe=lambda *a: None, warte=0)
        fs7.c["neu-eingetroffen"]["seo"] = {"title": "anders", "description": "anders"}
        z = []
        ok("Wache: geänderter SEO-Titel wird gemeldet", wache(P6, fs7, ausgabe=ausg(z)) == 1 and "SEO-Titel/-Meta weichen ab" in z[-1])

        def kaputt(q, v=None):
            raise RuntimeError("Shopify antwortet nicht")
        z = []
        rc = wache(P6, kaputt, ausgabe=ausg(z))
        ok("Wache bei Shop-Ausfall: Exit 2 und «unklar», nie «0 Befunde»", rc == 2 and "unklar" in z[-1] and "heil" not in z[-1])
        led = lade_ledger(P6)
        led["ctrl-koll"] = {"html": "", "seo_title": None, "seo_meta": None, "zeit": "x"}
        speichere_ledger(P6, led)
        z = []
        ok("Wache: ein Handle aus dem Zufallsversuch im Ledger → ⚠️", wache(P6, fs7, ausgabe=ausg(z)) == 1 and "Zufallsversuch 1207" in z[-1])
        # Fail-closed: zuteilung.json
        P8, fs8 = neu_pfade("zuteilung"), neuer_shop()
        os.remove(P8.zuteilung)
        try:
            lade_sperre(P8)
            ok("Fail-closed: fehlende zuteilung.json bricht ab", False)
        except ValueError:
            ok("Fail-closed: fehlende zuteilung.json bricht ab", True)
        try:
            anwenden(P8, fs8, True, ausgabe=lambda *a: None, warte=0)
            ok("Fail-closed: anwenden() ohne zuteilung.json läuft nicht", False)
        except ValueError:
            ok("Fail-closed: anwenden() ohne zuteilung.json läuft nicht und schreibt nichts", fs8.mutationen == [])
        json.dump({"kontrolle": [], "behandelt": ["a"]}, open(P8.zuteilung, "w"))
        try:
            lade_sperre(P8)
            ok("Fail-closed: leere Kontrollgruppe bricht ab", False)
        except ValueError:
            ok("Fail-closed: leere Kontrollgruppe bricht ab", True)
        # Prüfen / Dubletten
        P9 = neu_pfade("pruefen")
        z = []
        rc = cmd_pruefen(P9, ausgabe=ausg(z))
        ok("--pruefen: drei gute Texte → Exit 0", rc == 0 and z[-1] == f"{NAME}: PRÜFEN 3 Texte · 0 mit Fund")
        json.dump(dict(k.GUT, handle="ctrl-koll"), open(os.path.join(P9.texte, "ctrl-koll.json"), "w"))
        os.remove(os.path.join(P9.pakete, "konsolen-zubehoer.json"))
        z = []
        rc = cmd_pruefen(P9, ausgabe=ausg(z))
        ok("--pruefen: Text für einen Handle ausserhalb des Auftrags und ein Paket fehlt → beide gemeldet, Exit 1",
           rc == 1 and any("ctrl-koll" in x and "nicht in AUFTRAG.json" in x for x in z) and any("konsolen-zubehoer" in x and "kein Paket" in x for x in z))
        z = []
        rc = cmd_duplikate(P9, ausgabe=ausg(z), referenz={})
        ok("--duplikate: gleiche Texte untereinander werden gefunden", rc == 1 and any("⚠" in x for x in z))
        z = []
        rc = cmd_duplikate(P9, ausgabe=ausg(z), referenz={"1207:x": k.GUT["abschnitt_html"]})
        ok("--duplikate: der gleiche Text wie ein Bestandstext wird gefunden", any("1207:x" in x for x in z) and "gegen Bestand" in z[-1])
        P10 = neu_pfade("dup2")
        for n, h in enumerate(alt):
            json.dump(dict(k.GUT, handle=h, abschnitt_html=f"<h2>Titel {n}</h2><p>" + " ".join(f"wort{n}x{i}" for i in range(130)) + "</p><h3>Frage?</h3><p>Antwort.</p>"), open(os.path.join(P10.texte, f"{h}.json"), "w"))
        z = []
        rc = cmd_duplikate(P10, ausgabe=ausg(z), referenz={"1207:y": "<h2>Z</h2><p>ganz anderer Text ohne Überschneidung</p>"})
        ok("--duplikate: verschiedene Texte → Exit 0", rc == 0)
    ok("ohne_abschnitt: ohne Spuren, wenn der Abschnitt am Ende steht", ohne_abschnitt("<p>K</p>\n<h2>A</h2>", "<h2>A</h2>") == "<p>K</p>")
    try:
        ohne_abschnitt("<p>K</p>", "<h2>A</h2>")
        ok("ohne_abschnitt: fehlender Abschnitt wirft", False)
    except ValueError:
        ok("ohne_abschnitt: fehlender Abschnitt wirft", True)
    ok("struktur_auffaellig: unausgeglichener ls-verwandt-Block", struktur_auffaellig("<p>x</p><!-- ls-verwandt -->y") is not None and struktur_auffaellig("<p>x</p>") is None
       and struktur_auffaellig("<!--gd2--><!--gd2-->") is not None)
    kh = kopf_hinweis("neu-eingetroffen", "<p>Frisch im Sortiment: Neue Artikel kommen laufend dazu. Gratis-Versand ab CHF 50.</p>") or ""
    ok("kopf_hinweis nennt ALLE Treffer (frisch, laufend), nicht nur den ersten", "«frisch»" in kh and "«laufend»" in kh and "«gratis»" in kh)
    ok("kopf_hinweis meldet «laufend» im Kopf von neu-eingetroffen, aber nicht bei anderen Handles", kopf_hinweis("neu-eingetroffen", "<p>Neue Artikel kommen laufend dazu.</p>") is not None
       and kopf_hinweis("konsolen-zubehoer", "<p>Neue Artikel kommen laufend dazu.</p>") is None and kopf_hinweis("elektronik-handy", "<p>📱 kuratierte Auswahl</p>") is not None)


def daten_pruefen(ok):
    """Die echten Auftragsdaten (falls gebaut): Handles, Pakete, Sperren, Nachbarn."""
    P = Pfade()
    if not os.path.exists(P.auftrag):
        return "AUFTRAG.json fehlt (noch nicht gebaut)"
    a = lade_auftrag(P)
    sp = lade_sperre(P)
    hs = a["handles"]
    ok("AUFTRAG: Handles eindeutig und in der Reihenfolge der Folgeaufgabe, keiner ausserhalb der neun", len(hs) == len(set(hs)) and [h for h in HANDLES if h in hs] == hs and set(hs) <= set(HANDLES))
    ok("AUFTRAG: jeder Handle hat Paket (gruppe batch10) und Eintrag je_handle, entfernte haben beides nicht", all(lade_paket(P, h) and lade_paket(P, h)["gruppe"] == "batch10" and h in a["je_handle"] for h in hs)
       and all(e["handle"] not in a["je_handle"] for e in a["entfernt"]))
    ok("AUFTRAG: kein Handle gehört zum Zufallsversuch 1207", not (set(hs) & (sp["kontrolle"] | sp["behandelt"])))
    ok("AUFTRAG: jeder Handle hat Gruppen/Zahlen/Kopfwörter/Schutzblock-Angabe/Belegwörter/Nachbarn",
       all({"produkte", "aktiv", "kopf_woerter", "schutzbloecke", "belegwoerter_zugelassen", "nachbarn", "gate_gruppen", "hinweise"} <= set(a["je_handle"][h]) for h in hs))
    bek = lade_bekannt(P)
    nb = [(h, n) for h in hs for n in a["je_handle"][h]["nachbarn"]]
    ok("AUFTRAG: Nachbarn sind veröffentlicht (kollektionen_bekannt), ≥ 15 Produkte, nicht Kontrolle/behandelt, nicht der Handle selbst",
       all(n["handle"] in bek and bek[n["handle"]] >= 15 and n["handle"] not in sp["kontrolle"] | sp["behandelt"] and n["handle"] != h for h, n in nb))
    ok("AUFTRAG: Nachbarn haben ≥ 15 AKTIVE Produkte", all(n.get("aktiv") is None or n["aktiv"] >= 15 for _, n in nb))
    ok("AUFTRAG: jedes Paket gehört zu einem Handle des Auftrags (keine Reste)", {os.path.basename(f)[:-5] for f in os.listdir(P.pakete) if f.endswith(".json")} <= set(HANDLES))
    return f"AUFTRAG.json: {len(hs)} Handles, {len(a['entfernt'])} entfernt"


def selbsttest():
    f, z = [], [0]

    def ok(name, bed):
        z[0] += 1
        if not bed:
            f.append(name)
    for name, mod in (("1207", k), ("Paket-Erzeuger", kp)):
        with contextlib.redirect_stdout(io.StringIO()) as o:
            rc = mod.selbsttest()
        ok(f"Basis: {name}-Selbsttest ist grün ({o.getvalue().strip()[:120]})", rc == 0)
    ok("Handles der Auftragsliste: neun, eindeutig", len(HANDLES) == 9 and len(set(HANDLES)) == 9)
    ok("Rohlisten: SOLL kennt acht Handles (neu-eingetroffen: selbst messen)", set(SOLL) == set(HANDLES) - {"neu-eingetroffen"})
    ok("Gruppen: jeder Handle ausser neu-eingetroffen hat mindestens eine Gruppe", all(any(h in hs for hs, _, _ in GRUPPEN.values()) for h in HANDLES if h != "neu-eingetroffen"))
    frische_tabelle_pruefen(ok)
    echt = kanarien(sys.modules[__name__])
    ok(f"Kanarienvögel gegen den echten Code: alle bestanden ({echt[:3]})", echt == [])
    erkannt, n = mutationsprobe(ok)
    pipeline_tests(ok)
    daten = daten_pruefen(ok)
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f))
        print(f"{NAME}: SELBSTTEST FEHLER ({len(f)} von {z[0]} Prüfungen)")
        return 1
    print(f"{NAME}: SELBSTTEST OK ({z[0]} Prüfungen, Mutationsprobe {erkannt}/{n} erkannt, {len(FRISCHE_ZEILEN)} Frische-Zeilen je mit Kanarienvogel und Mutante, {len(GRUPPEN)} Gruppen; {daten})")
    return 0


def main(argv):
    P = Pfade()
    scharf = os.environ.get("SCHARF") == "1"
    a = argv[1:]
    try:
        if "--selbsttest" in a:
            return selbsttest()
        if "--pruefen" in a:
            i = a.index("--pruefen")
            return cmd_pruefen(P, a[i + 1] if len(a) > i + 1 else None)
        if "--duplikate" in a:
            return cmd_duplikate(P)
        if "--auftrag-bauen" in a:
            return auftrag_bauen(P)
        if "--zurueck" in a:
            return zurueck(P, shop, scharf)
        if "--wache" in a:
            return wache(P, shop)
        if a:
            print(__doc__)
            return 2
        nur = [x for x in os.environ.get("NUR", "").split(",") if x] or None
        return anwenden(P, shop, scharf, nur)
    except Exception as e:                                           # die letzte Zeile jedes Laufs trägt den Namen — auch beim Abbruch
        import traceback
        traceback.print_exc(file=sys.stderr)
        print(f"{NAME}: abgebrochen ({type(e).__name__}: {str(e)[:160]})")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
