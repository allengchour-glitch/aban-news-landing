#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sterne_zeigen_0712.py — die am 01.10.2026 ausgeblendeten 1–3-Sterne-Bewertungen wieder zeigen (07.12.2026, Betreiber-Paket V1, Stufe 3: «1-3 Sterne wieder zeigen ja»).

WO UND WIE SIE AUSGEBLENDET WURDEN (gemessen 07.12.2026, nur lesend):
  · Am 01.10.2026 (Commits 18b1ff5bf4 / ef39db35cf / a32b69c657 / b66c5c164d auf dem Fremd-Branch `origin/claude/luxstyle-ads-search-5i68xa`, Skript `automation/judgeme_hide_lowstar.py`, Regel
    «nur ≥ 4 Sterne», dort als Betreiber-Entscheid 01.10. geführt) blendete eine andere Sitzung per Judge.me-API `PUT /reviews/<id> {"curated":"spam"}` (= Judge.me «Hide», veröffentlicht=false) alle
    importierten 1–3★ aus. Ihr Ledger `dropship/judgeme_hidden_lowstar.txt` (2'889 IDs) liegt VERBATIM unter dropship/sterne-0712/sicherung/judgeme_hidden_lowstar.txt.
  · Messung heute: 3'196 Bewertungen mit 1–3★ (1'473/488/1'235), 2'895 ausgeblendet (curated spam), 301 sichtbar. Die 2'889 Ledger-IDs sind alle noch ausgeblendet: 2'865 CJ-Importe
    (source web, Absender `cj-import+…@luxestyle.ch`, alle Namen maskiert, IDs 1315877312…1360518744 < Stopp-Grenze 1374773944, angelegt 31.08.–01.10.) + 24 AliExpress-Importe (source aliexpress).
  · Keine Theme- und keine Judge.me-Einstellung blendet 1–3★ aus: Theme-Scan (318 Dateien + 242 Assets/Config/Locales) findet keinen Filter nach Sternen; eine echte Kundenbewertung mit 1★ (23.10., Quelle
    new-rre-flow) ist veröffentlicht, Judge.me veröffentlicht 1–3★ also von selbst; nach dem Zeigen erscheinen sie im Widget (Live-Screenshot 07.12.). Die Zeile «vermutlich Judge.me-Einstellung» in
    JUDGEME-DOPPEL-BEWERTUNGEN-2026-10-14.md ist damit widerlegt (dort korrigiert).

WAS ES TUT: genau das Rückgängig — `PUT {"curated":"ok"}` je ID (Rückweg `--zurueck`: `curated=spam` für genau die IDs dieses Skripts), NIE löschen. Es bleiben AUSGEBLENDET (Gründe, sternunabhängig):
  · aliexpress  — Quelle `aliexpress` (übernommene Fremdbewertung zu anderer Ware, seit 19.10. harte Regel von judgeme_fake_wache.py): 24 der 2'889
  · kopie       — dieselbe Regel wie der tägliche Doppel-Wächter (finde_doppel/auszublenden, mit allen Sternen des Produkts, die Kandidaten als veröffentlicht simuliert): was der Wächter sofort wieder
                  ausblenden würde, wird gar nicht erst gezeigt
  · plattform   — der Text nennt CJ, AliExpress, Amazon, Temu …: Lieferanten-Leck bzw. Werbung für die Konkurrenz auf unserer Produktseite («kaufe lieber bei Amazon»)
  · beschuldigung — der Text beschimpft oder beschuldigt Verkäufer/Firma (Betrüger, Betrug, Abzocke, Lügner, Scheiss…): Beschwerden über Dritte, keine Produktbewertungen; Rufschaden für den Shop
  · bild        — ein Foto der Bewertung zeigt Personendaten Dritter (Versandetikett mit Name, Telefon, Adresse; Bestell-/Chat-Screenshot) oder Marktplatz-Oberflächen: Liste bild_ausnahmen.tsv (nur IDs +
                  Grund, gepflegt aus OCR + Sichtprüfung der 879 Bilder; NIE die Texte). Gilt auch mit ALLE=1. Bereits gezeigte Treffer werden vom Skript wieder ausgeblendet («Rückzug»).
  Die ersten vier Regeln gelten unabhängig von den Sternen; `ALLE=1` zeigt auch `kopie`/`plattform`/`beschuldigung` (aliexpress und echte Kundenbewertungen NIE). Die Liste der bewusst Ausgeblendeten:
  dropship/sterne-0712/bleibt_ausgeblendet.tsv (Regel-Liste) und dropship/sterne-0712/bewusst_ausgeblendet.txt (von Hand: eine ID je Zeile + Grund — für alles, was jemand später im Judge.me-Admin
  absichtlich ausblendet; `--pruefen` meldet diese IDs dann nicht als «erneut ausgeblendet»). Echte Kundenbewertungen (kein Importer-Absender) werden nie angefasst.

GEMESSEN BEIM ZEIGEN (07.12.2026, nach den ersten ~1'100 von 2'740): Der erste Lauf zeigte Bewertungen, deren FOTO ein Versandetikett mit Name, Telefon und Adresse einer Dritten Person trug (Belgien,
  Spanien). Sofort angehalten, die Bewertung wieder ausgeblendet und alle 879 Bilder der 495 Bewertungen mit Foto per OCR (tesseract, 1 Thread je Prozess: OMP_THREAD_LIMIT=1, sonst 25 s je Bild) UND Sichtprüfung
  am Kontaktbogen geprüft: 24 Bewertungen mit Etikett/Dokument (6, davon 4 mit Name + Anschrift/Telefon) oder Marktplatz-/Chat-/Tracking-Screenshot (18) → bild_ausnahmen.tsv. Text-Prüfung (Adressen, Telefon,
  Mail, Links, IBAN) der Bewertungstexte: 0 Treffer. LEHRE: Bewertungsfotos importierter Bewertungen sind Träger von Personendaten Dritter; vor dem Zeigen einer Charge die FOTOS prüfen, nicht nur die Texte.
  Dieselbe Klasse steckt auch in schon sichtbaren Bewertungen: gemessen 08.12. mit automation/bewertungsbilder_scan_0712.py (3'397 Bewertungen/6'156 Fotos, Kandidaten-Sichtung): 2 Fotos mit Personendaten Dritter und
  1 Marktplatz-Screenshot, ausgeblendet (dropship/sterne-0712/bild_ausgeblendet_sichtbar.tsv, Rückweg `--zurueck-ausgeblendet` des Scan-Werkzeugs); Rest-Risiko dort beschrieben.

ERGEBNIS (08.12.2026 00:25 UTC, `--pruefen` und Gesamt-Rücklesung): von den 2'889 Ledger-IDs wieder sichtbar 2'716, bewusst aus 173 (aliexpress 24 · Foto 24 · plattform 67 · beschuldigung 56 · kopie 2; 149× 1★,
  13× 2★, 11× 3★); 1–3★ sichtbar 301 → 3'017 von 3'196 (die übrigen 6 Ausgeblendeten sind Doppel-Wächter-Kopien ausserhalb des Ledgers). 9 Foto-Treffer waren 11–21 Min. sichtbar (23:45–00:07 UTC), davon 3 Etikett/
  Dokument; danach ausgeblendet. 1 ID (1349769758) wurde beim Abbruch des ersten Laufs gesendet, ohne dass die Ledgerzeile geschrieben war — am 08.12. nachgetragen (Vermerk in Spalte 5). Der Doppel-Wächter
  (nur gemessen) findet danach 0 auszublendende Kopien; der Fake-Wächter ist unverändert (1 hart, 1 weich).

SCHUTZ: Trockenlauf ist der Standard; jede ID wird aus einer FRISCHEN Gesamtlesung (alle 1–3★) entschieden, nicht aus der alten Liste (muss noch `curated=spam`, veröffentlicht=false, Importer-Absender sein);
Sicherung des Vorher-Zustands (ohne Texte und Adressen) in dropship/sterne-0712/sicherung/vorher_ausgeblendet.tsv VOR dem ersten Schreiben; Kanarienvogel: die ERSTE Freigabe wird zurückgelesen, ist sie nicht
wirksam → Abbruch und Rückweg; Ledger-Zeile `put-ok` SOFORT nach dem PUT (der Rückweg findet die ID auch, wenn das Rücklesen scheitert); 5 Fehler in Folge oder > 40 Fehler → Abbruch; danach Gesamt-
Rücklesung aller 1–3★ und Vergleich mit dem Plan.

  python3 automation/sterne_zeigen_0712.py                  # Trockenlauf: liest Judge.me, rechnet, schreibt NICHTS
  SCHARF=1 [MAX=5] python3 automation/sterne_zeigen_0712.py # zeigt wieder (MAX = höchstens so viele; ein zweiter Lauf macht weiter)
  SCHARF=1 python3 automation/sterne_zeigen_0712.py --zurueck   # blendet genau die von diesem Skript gezeigten wieder aus
  python3 automation/sterne_zeigen_0712.py --pruefen        # EINE Zeile «STERNE-ZEIGEN: …» (nur lesen); Exit 1 = ⚠️, 2 = unklar
  python3 automation/sterne_zeigen_0712.py --selbsttest     # ohne Netz
Ein unbekannter Schalter startet NIE einen Lauf.
"""
import collections
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import judgeme_doppel_wache as w  # noqa: E402  (Modul startet nichts beim Import)
from judgeme_fake_wache import lade_env, hole  # noqa: E402

DIR = os.path.join(REPO, "dropship", "sterne-0712")
URSPRUNG = os.path.join(DIR, "sicherung", "judgeme_hidden_lowstar.txt")
VORHER = os.path.join(DIR, "sicherung", "vorher_ausgeblendet.tsv")
LEDGER = os.path.join(DIR, "sichtbar_gemacht.tsv")
BLEIBT = os.path.join(DIR, "bleibt_ausgeblendet.tsv")
BILD_DATEI = os.path.join(DIR, "bild_ausnahmen.tsv")           # IDs (+ Grund) von Bewertungen, deren FOTO Personendaten oder Marktplatz-Screenshots zeigt; nur IDs, nie Texte
MANUELL = os.path.join(DIR, "bewusst_ausgeblendet.txt")      # von Hand: eine ID je Zeile, Rest der Zeile = Grund (z. B. nach einem Ausblenden im Judge.me-Admin); --pruefen meldet sie nicht
DOPPEL_LEDGER = os.path.join(REPO, "dropship", "_judgeme_doppel.tsv")
STOPP_ID = 1374773944            # dropship/_bewertungen_stopp.txt: Importer-Bewertungen darüber sind NACH-STOPP (nie anfassen, andere Regel)
SHOP = "au3j0y-hq.myshopify.com"
PAUSE_PUT = 0.35

# Gründe, warum eine ausgeblendete Bewertung AUSGEBLENDET BLEIBT (sternunabhängig). Reihenfolge = Rang.
PLATTFORM = re.compile(r"\b(cj|temu|shein|amazon|dhgate|banggood|taobao|1688|ebay|zalando)\b|cjdropshipping|ali ?express", re.I)
# «Betrug» als Hauptwort nur gross geschrieben (klein ist «betrug» die Vergangenheit von «betragen»: «Die Lieferzeit betrug 60 Tage»); «Betrag» ≠ «Betrug».
BESCHULDIGUNG = re.compile(r"\b(?:Betrug|BETRUG)\w*|betr(?:ü|ue)g\w*|betrog\w*|abzock\w*|l(?:ü|ue)gner\w*|\bdieb(?:e|es|in)?\b|scheiss\w*|scheiß\w*|\bfick\w*|\barsch\w*|verarsch\w*|gauner\w*|kriminell\w*|\bbeschissen\w*|\bidiot(?:en)?\b|\bdepp(?:en)?\b"
                           r"|\b(?:scam\w*|fraud\w*|thieves|thief|fuck\w*|shit\w*|bitch\w*)\b|escroc\w*|arnaque\w*|voleur\w*", re.I)
# re.I macht «Betrug» auch klein wirksam → eigene Prüfung gegen die Verbform (siehe beschuldigt()).
VERBFORM = re.compile(r"betrug(?:en)?\s+(?:\d|ca\.|etwa|rund|über|nur|mehr|weniger|insgesamt|bis|die|der|das|den|dem)", re.I)   # «betrug 3 Wochen», «betrugen die Kosten …» (Verb zu «betragen»)


def beschuldigt(text):
    """True, wenn der Text Verkäufer/Firma beschimpft oder beschuldigt. Klein geschriebenes «betrug» im Sinn von «betragen» («Die Lieferzeit betrug 60 Tage») zählt NICHT;
    «das ist betrug!» (klein getippt, Hauptwort) zählt."""
    text = text or ""
    for m in BESCHULDIGUNG.finditer(text):
        wort = m.group(0)
        if wort.lower().startswith("betrug") and wort[0].islower() and VERBFORM.match(text, m.start()):
            continue
        return True
    return False


def grund_bleibt(r, kopien, alle=False, bild=frozenset()):
    """→ None (zeigen) oder Kurzgrund, warum die ausgeblendete Bewertung AUSGEBLENDET BLEIBT."""
    if (r.get("source") or "").lower() == "aliexpress":
        return "aliexpress"
    if not r.get("import"):
        return "kein-import"              # echte Kundenbewertung: nie anfassen
    if int(r["id"]) > STOPP_ID:
        return "nach-stopp"               # eigene Regel (judgeme_fake_wache.py / judgeme_nach_stopp_ausblenden.py)
    if r["id"] in bild:
        return "bild"                     # Foto mit Personendaten (Versandetikett: Name, Telefon, Adresse) oder Marktplatz-/Chat-Screenshot: auch mit ALLE=1 NIE zeigen
    if alle:
        return None
    if r["id"] in kopien:
        return "kopie"
    b = r.get("body") or ""
    if PLATTFORM.search(b):
        return "plattform"
    if beschuldigt(b):
        return "beschuldigung"
    return None


def plan(entries, ursprung, kopien, alle=False, bild=frozenset()):
    """Reine Funktion. → {'zeigen': [ids], 'bleibt': {id: grund}, 'schon': [ids], 'fehlt': [ids], 'anders': {id: curated}, 'rueckzug': [ids]}
    rueckzug = Ledger-IDs, die schon sichtbar sind, aber wegen ihres Fotos (bild) wieder ausgeblendet werden müssen."""
    erg = {"zeigen": [], "bleibt": {}, "schon": [], "fehlt": [], "anders": {}, "rueckzug": []}
    for i in sorted(ursprung):
        r = entries.get(i)
        if r is None:
            erg["fehlt"].append(i)
        elif r.get("published") and r.get("curated") in (None, "ok"):
            if i in bild and (r.get("import") and r.get("source") != "aliexpress"):
                erg["rueckzug"].append(i)
            else:
                erg["schon"].append(i)
        elif r.get("curated") != "spam":
            erg["anders"][i] = r.get("curated")
        else:
            g = grund_bleibt(r, kopien, alle, bild)
            if g:
                erg["bleibt"][i] = g
            else:
                erg["zeigen"].append(i)
    return erg


def kopien_unter(entries, kandidaten, voll_lesen, freigabe=frozenset()):
    """Kandidaten, die der tägliche Doppel-Wächter (judgeme_doppel_wache.finde_doppel/auszublenden) nach dem Zeigen sofort wieder ausblenden würde.
    Stufe 1 mit allen 1–3★ (grob, nie zu streng: weniger Bewertungen je Lauf machen die Wiederholungs-Regel nur LOCKERER), Stufe 2 exakt mit ALLEN Sternen der betroffenen Produkte (voll_lesen(pext))."""
    def simuliere(liste):
        return [dict(r, published=True, curated="ok") if r["id"] in kandidaten else r for r in liste]
    sim = simuliere(entries.values())
    kopien, _ = w.finde_doppel(sim)
    verdacht = {i for i, _ in w.auszublenden(sim, kopien, freigabe) if i in kandidaten}
    if not verdacht:
        return set()
    exakt = set()
    for pext in sorted({entries[i]["pext"] for i in verdacht}):
        s2 = simuliere(voll_lesen(pext))
        k2, _ = w.finde_doppel(s2)
        exakt |= {i for i, _ in w.auszublenden(s2, k2, freigabe) if i in kandidaten}
    return exakt


# ── Netz ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
class Unvollstaendig(Exception):
    pass


def _eintrag(x):
    e = w._eintrag(x)
    e["source"] = (x.get("source") or "").lower()
    e["hat_bild"] = bool(x.get("has_published_pictures"))
    return e


def lese_niedrige(env):
    """Alle Bewertungen mit 1–3★ (veröffentlicht oder nicht). Fail-closed: weniger gelesen, als Judge.me zählt → Unvollstaendig."""
    b = w.basis(env)
    alle = {}
    for st in (1, 2, 3):
        soll = hole(f"{w.API}/reviews/count?" + urllib.parse.urlencode({**b, "rating": st})).get("count")
        for seite in range(1, 101):
            rs = (hole(f"{w.API}/reviews?" + urllib.parse.urlencode({**b, "per_page": 100, "page": seite, "rating": st})).get("reviews") or [])
            neu = 0
            for x in rs:
                if x["id"] not in alle:
                    neu += 1
                    alle[x["id"]] = _eintrag(x)
            if len(rs) < 100 or neu == 0:
                break
        ist = sum(1 for r in alle.values() if r["rating"] == st)
        if not isinstance(soll, int) or soll > ist:
            raise Unvollstaendig(f"{st}★: {ist} gelesen, Judge.me zählt {soll}")
    return alle


def put(env, rid, curated):
    """PUT curated=…; → 'ok' | 'put-fehl:<grund>'. Das Rücklesen macht der Aufrufer."""
    url = f"{w.API}/reviews/{rid}?" + urllib.parse.urlencode({"api_token": env["JUDGEME_PRIVATE_TOKEN"], "shop_domain": env.get("JUDGEME_SHOP_DOMAIN", SHOP)})
    grund = "unbekannt"
    for v in range(4):
        try:
            req = urllib.request.Request(url, data=json.dumps({"curated": curated}).encode(), method="PUT",
                                         headers={"Content-Type": "application/json", "User-Agent": "luxestyle-sterne-zeigen/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                r.read()
            return "ok"
        except urllib.error.HTTPError as e:
            grund = f"HTTP {e.code}"
            if e.code not in (429, 500, 502, 503, 504):
                break
        except Exception as e:  # noqa: BLE001 — Netz/Timeout
            grund = type(e).__name__
        time.sleep(3 * (v + 1))
    return f"put-fehl:{grund}"


def lies(env, rid):
    url = f"{w.API}/reviews/{rid}?" + urllib.parse.urlencode({"api_token": env["JUDGEME_PRIVATE_TOKEN"], "shop_domain": env.get("JUDGEME_SHOP_DOMAIN", SHOP)})
    d = hole(url)
    return d.get("review") or d


def zeit():
    return time.strftime("%FT%TZ", time.gmtime())


def ledger(*felder):
    os.makedirs(DIR, exist_ok=True)
    with open(LEDGER, "a", encoding="utf-8") as f:                    # je Zeile öffnen (ein git-Merge ersetzt die Datei)
        f.write("\t".join(str(x) for x in felder) + "\n")


def gezeigte_ids(pfad=LEDGER):
    """IDs, die dieses Skript per PUT sichtbar gemacht hat (Ergebnis put-ok / ok / Rücklese-Fehler nach erfolgreichem PUT), minus später wieder versteckte."""
    ids = []
    try:
        for z in open(pfad, encoding="utf-8"):
            f = z.rstrip("\n").split("\t")
            if len(f) < 4 or not f[0].isdigit():
                continue
            i = int(f[0])
            if f[2] == "zeigen" and (f[3] in ("ok", "put-ok") or f[3].startswith("ruecklesen-fehl")):
                if i not in ids:
                    ids.append(i)
            elif f[2] == "verstecken" and f[3] in ("ok", "put-ok") and i in ids:
                ids.remove(i)
    except OSError:
        pass
    return ids


def lade_bild_ausnahmen(pfad=None):
    """IDs der Bewertungen mit problematischem Foto (Datei BILD_DATEI: id<TAB>Grund). → {id: Grund}"""
    ids = {}
    try:
        for z in open(pfad or BILD_DATEI, encoding="utf-8"):
            f = z.rstrip("\n").split("\t")
            if f and f[0].strip().isdigit():
                ids[int(f[0])] = f[1].strip() if len(f) > 1 else "bild"
    except OSError:
        pass
    return ids


def lade_ursprung():
    ids = set()
    for z in open(URSPRUNG, encoding="utf-8"):
        z = z.strip()
        if z.isdigit():
            ids.add(int(z))
    return ids


def doppel_ausgeblendet():
    """IDs, die der tägliche Doppel-Wächter ausgeblendet hat (Spalte 2 des Ledgers dropship/_judgeme_doppel.tsv)."""
    ids = set()
    try:
        for z in open(DOPPEL_LEDGER, encoding="utf-8"):
            f = z.rstrip("\n").split("\t")
            if len(f) > 1 and f[1].isdigit():
                ids.add(int(f[1]))
    except OSError:
        pass
    return ids


def bleibt_ids(pfade=None):
    """IDs, die bewusst ausgeblendet bleiben: die Regel-Liste dieses Skripts (TSV) + die von Hand gepflegte Liste (eine ID je Zeile, Rest = Grund)."""
    ids = {}
    for pfad in (pfade or (BLEIBT, MANUELL)):
        try:
            for z in open(pfad, encoding="utf-8"):
                z = z.rstrip("\n")
                f = z.split("\t") if "\t" in z else z.strip().split(None, 1)       # TSV: Spalte 2 = Grund; Handliste: Rest der Zeile = Grund
                if f and f[0].strip().isdigit():
                    ids[int(f[0])] = f[1].strip() if len(f) > 1 else ""
        except OSError:
            pass
    return ids


def zusammenfassung(p, entries):
    z = collections.Counter(p["bleibt"].values())
    sterne = collections.Counter(entries[i]["rating"] for i in p["zeigen"])
    prod = len({entries[i]["pext"] for i in p["zeigen"]})
    return (f"zeigen {len(p['zeigen'])} (Sterne {dict(sorted(sterne.items()))}, {prod} Produkte) · bleiben ausgeblendet {len(p['bleibt'])} {dict(z)} · "
            f"schon sichtbar {len(p['schon'])} · wieder auszublenden (Foto) {len(p['rueckzug'])} · anders {len(p['anders'])} · nicht gefunden {len(p['fehlt'])}")


def lauf(scharf, alle, maximum):
    env = lade_env()
    if not env.get("JUDGEME_PRIVATE_TOKEN"):
        print("ABBRUCH: kein privater Judge.me-Token (/tmp/judgeme.env)")
        return 2
    ursprung = lade_ursprung()
    try:
        entries = lese_niedrige(env)
    except Unvollstaendig as e:
        print(f"ABBRUCH: Lesung unvollständig ({e}) — ohne vollständige Sicht wird nichts geschrieben")
        return 2
    kandidaten = {i for i in ursprung if i in entries and entries[i]["import"] and entries[i]["source"] != "aliexpress" and not entries[i]["published"] and entries[i].get("curated") == "spam"}
    frei = w.lade_freigabe()
    kopien = set() if alle else kopien_unter(entries, kandidaten, lambda pext: __import__("judgeme_nachlese_0312").lese_produkt(env, int(pext)), frei)
    bild = lade_bild_ausnahmen()
    p = plan(entries, ursprung, kopien, alle, bild)
    print(f"1–3★ gelesen: {len(entries)} (ausgeblendet {sum(1 for r in entries.values() if not r['published'])}) · Ledger der anderen Sitzung: {len(ursprung)} IDs")
    print(zusammenfassung(p, entries))
    if p["anders"]:
        print(f"Hinweis: {len(p['anders'])} IDs stehen auf curated≠spam und werden nicht angefasst: {dict(collections.Counter(p['anders'].values()))}")
    if not scharf:
        print("TROCKENLAUF: nichts geschrieben. Scharf: SCHARF=1 (zuerst MAX=5)")
        return 0
    os.makedirs(os.path.dirname(VORHER), exist_ok=True)
    if not os.path.exists(VORHER):                                    # Vorher-Zustand EINMAL, beim ersten scharfen Lauf (ohne Texte und Adressen)
        with open(VORHER, "w", encoding="utf-8") as f:
            f.write("# Zustand der Ledger-IDs der anderen Sitzung VOR dem Zeigen (07.12.2026). Spalten: id\tSterne\tProdukt\tangelegt\tveröffentlicht\tcurated\tQuelle\tBild\n")
            for i in sorted(ursprung):
                r = entries.get(i)
                if r:
                    f.write(f"{i}\t{r['rating']}\t{r['pext']}\t{str(r['t'])[:19]}\t{int(bool(r['published']))}\t{r.get('curated')}\t{r['source']}\t{int(r['hat_bild'])}\n")
    with open(BLEIBT, "w", encoding="utf-8") as f:
        f.write("# Bewusst AUSGEBLENDET gebliebene Bewertungen der Ledger-IDs (sternunabhängige Regeln, siehe sterne_zeigen_0712.py). Spalten: id\tGrund\tSterne\tProdukt\n")
        for i, g in sorted({**p["bleibt"], **{j: "bild" for j in p["rueckzug"]}}.items()):
            f.write(f"{i}\t{g}\t{entries[i]['rating']}\t{entries[i]['pext']}\n")
    for rid in p["rueckzug"]:                                          # zuerst: was wegen des Fotos nie hätte sichtbar sein dürfen, wieder ausblenden
        res = put(env, rid, "spam")
        ledger(rid, zeit(), "verstecken", "put-ok" if res == "ok" else res)
        print(f"Rückzug {rid} (Foto): {res}", flush=True)
        time.sleep(PAUSE_PUT)
    ziel = p["zeigen"][:maximum] if maximum else p["zeigen"]
    zaehl = {"ok": 0, "fehler": 0}
    folge = 0
    for n, rid in enumerate(ziel, 1):
        res = put(env, rid, "ok")
        if res != "ok":
            zaehl["fehler"] += 1
            folge += 1
            ledger(rid, zeit(), "zeigen", res)
            if folge >= 5 or zaehl["fehler"] > 40:
                print(f"ABBRUCH: {folge} Fehler in Folge / {zaehl['fehler']} insgesamt ({res})")
                return 3
            continue
        folge = 0
        ledger(rid, zeit(), "zeigen", "put-ok")                       # SOFORT: der Rückweg findet die ID auch, wenn das Rücklesen scheitert
        if n <= 3 or n % 100 == 0:                                    # Kanarienvogel (die ersten drei) + Stichprobe
            try:
                zur = lies(env, rid)
                gut = bool(zur.get("published")) and zur.get("curated") == "ok"
                rl = "ok" if gut else f"ruecklesen-fehl:published={zur.get('published')} curated={zur.get('curated')}"
            except Exception as e:  # noqa: BLE001
                rl = f"ruecklesen-fehl:{type(e).__name__}"
            if rl != "ok":
                ledger(rid, zeit(), "zeigen", rl)
                print(f"ABBRUCH: Rücklesen von {rid} nicht wirksam ({rl}) — {'Kanarienvogel' if n <= 3 else 'Stichprobe'}; Rückweg: SCHARF=1 python3 automation/sterne_zeigen_0712.py --zurueck")
                return 3
        zaehl["ok"] += 1
        if n % 100 == 0:
            print(f"… {n}/{len(ziel)} {zaehl}", flush=True)
        time.sleep(PAUSE_PUT)
    # Gesamt-Rücklesung: jede gezeigte ID muss jetzt veröffentlicht sein
    try:
        nach = lese_niedrige(env)
    except Unvollstaendig as e:
        print(f"WARNUNG: Rücklesung unvollständig ({e}) — mit --pruefen nachmessen")
        return 4
    soll = set(gezeigte_ids())
    nicht = sorted(i for i in soll if i not in nach or not nach[i]["published"])
    sichtbar = sum(1 for r in nach.values() if r["published"])
    print(f"SCHARF: {zaehl} · nach der Gesamt-Rücklesung: {len(soll) - len(nicht)} von {len(soll)} gezeigten sichtbar, 1–3★ sichtbar gesamt {sichtbar} von {len(nach)}")
    if nicht:
        print(f"⚠️ {len(nicht)} gezeigte IDs sind NICHT sichtbar: {nicht[:20]}")
        return 4
    return 0


def zurueck(scharf):
    env = lade_env()
    ids = gezeigte_ids()
    if not ids:
        print("Nichts zu tun: das Ledger kennt keine von diesem Skript gezeigte Bewertung.")
        return 0
    try:
        entries = lese_niedrige(env)
    except Unvollstaendig as e:
        print(f"ABBRUCH: Lesung unvollständig ({e})")
        return 2
    heute = [i for i in ids if i in entries and entries[i]["published"] and entries[i]["import"] and entries[i]["source"] != "aliexpress"]
    print(f"Rückweg: {len(ids)} Ledger-IDs, davon jetzt sichtbar und Importer-Bewertung: {len(heute)}")
    if not scharf:
        print("TROCKENLAUF: nichts geschrieben. Scharf: SCHARF=1")
        return 0
    fehler = 0
    for n, rid in enumerate(heute, 1):
        res = put(env, rid, "spam")
        if res != "ok":
            fehler += 1
            ledger(rid, zeit(), "verstecken", res)
            if fehler > 40:
                print("ABBRUCH: zu viele Fehler")
                return 3
            continue
        ledger(rid, zeit(), "verstecken", "put-ok")
        if n % 100 == 0:
            print(f"… {n}/{len(heute)}", flush=True)
        time.sleep(PAUSE_PUT)
    nach = lese_niedrige(env)
    noch = [i for i in heute if nach.get(i, {}).get("published")]
    print(f"ZURÜCK: {len(heute) - len(noch)} von {len(heute)} wieder ausgeblendet" + (f", noch sichtbar: {noch[:20]}" if noch else ""))
    return 0 if not noch else 4


def pruefen():
    """Eine Zeile. Exit 0 ok · 1 ⚠️ · 2 unklar."""
    try:
        env = lade_env()
        if not env.get("JUDGEME_PRIVATE_TOKEN"):
            print("⚠️ STERNE-ZEIGEN: unklar (kein Judge.me-Token)")
            return 2
        nach = lese_niedrige(env)
    except Exception as e:  # noqa: BLE001
        print(f"⚠️ STERNE-ZEIGEN: unklar ({type(e).__name__}: {str(e)[:100]})")
        return 2
    gezeigt = gezeigte_ids()
    if not gezeigt:
        print("STERNE-ZEIGEN: noch nicht ausgeführt (Ledger leer) — SCHARF=1 python3 automation/sterne_zeigen_0712.py")
        return 0
    bleibt = {**bleibt_ids(), **lade_bild_ausnahmen()}
    doppel = doppel_ausgeblendet()
    versteckt = [i for i in gezeigt if i in nach and not nach[i]["published"] and i not in doppel and i not in bleibt]
    weg = [i for i in gezeigt if i not in nach]
    ae_sichtbar = [i for i, r in nach.items() if r["source"] == "aliexpress" and r["published"]]
    sichtbar = sum(1 for r in nach.values() if r["published"])
    zahl = f"{sum(1 for i in gezeigt if i in nach and nach[i]['published'])} von {len(gezeigt)} wieder gezeigten sichtbar · {len(bleibt)} bleiben bewusst aus · 1–3★ sichtbar {sichtbar} von {len(nach)}"
    if versteckt or weg or ae_sichtbar:
        teile = []
        if versteckt:
            teile.append(f"{len(versteckt)} der gezeigten Bewertungen sind ERNEUT ausgeblendet (wer? Ledger der anderen Sitzung / judgeme_hide_lowstar.py auf dem Fremd-Branch prüfen)")
        if weg:
            teile.append(f"{len(weg)} gezeigte IDs nicht mehr bei Judge.me")
        if ae_sichtbar:
            teile.append(f"{len(ae_sichtbar)} AliExpress-Importe sichtbar")
        print("⚠️ STERNE-ZEIGEN: " + "; ".join(teile) + " — " + zahl)
        return 1
    print("STERNE-ZEIGEN: ok — " + zahl)
    return 0


# ── Selbsttest (ohne Netz) ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def selbsttest():
    fehler, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")

    def r(i, body="Zu klein.", rating=1, source="web", imp=True, t="2026-09-24T10:00:00+00:00", pext=7, pub=False, cur="spam"):
        return {"id": i, "pext": pext, "rating": rating, "body": body, "t": t, "published": pub, "curated": cur, "handle": "p", "titel": "p", "import": imp, "rid": 1,
                "source": source, "hat_bild": False}
    # Regeln — Treffer
    gleich("neutral: Lieferung dauert zu lange → zeigen", grund_bleibt(r(1, "Die Lieferung hat zu lange gedauert."), set()), None)
    gleich("neutral: Paket nicht angekommen → zeigen", grund_bleibt(r(1, "Das Paket kam nie an."), set()), None)
    gleich("neutral: Qualität schlecht → zeigen", grund_bleibt(r(1, "Schlechte Qualität, Kunststoff bricht schnell."), set()), None)
    gleich("«CJ» → plattform", grund_bleibt(r(1, "Kaufe nie wieder bei CJ."), set()), "plattform")
    gleich("«CJ-Produkt» → plattform", grund_bleibt(r(1, "Ich will ein CJ-Produkt zurückgeben."), set()), "plattform")
    gleich("«AliExpress» → plattform", grund_bleibt(r(1, "AliExpress hat das Geld erstattet."), set()), "plattform")
    gleich("«Ali Express» → plattform", grund_bleibt(r(1, "Miserabler Service von Ali Express."), set()), "plattform")
    gleich("«Amazon» → plattform", grund_bleibt(r(1, "Kauf lieber bei Amazon."), set()), "plattform")
    gleich("«Betrüger» → beschuldigung", grund_bleibt(r(1, "Der Verkäufer ist ein Betrüger."), set()), "beschuldigung")
    gleich("«Betrug!» → beschuldigung", grund_bleibt(r(1, "Es kam nie etwas an, Betrug!"), set()), "beschuldigung")
    gleich("«BETRUG!!!!» → beschuldigung", grund_bleibt(r(1, "Die Ware wurde nicht geliefert!!!! BETRUG!!!!"), set()), "beschuldigung")
    gleich("«Abzocke» → beschuldigung", grund_bleibt(r(1, "Reine Abzocke!"), set()), "beschuldigung")
    gleich("«Scheiss-Seite» → beschuldigung", grund_bleibt(r(1, "Kauf nie wieder auf dieser Scheiss-Seite!"), set()), "beschuldigung")
    gleich("«Riesenscheisse» (Zusammensetzung) → beschuldigung", grund_bleibt(r(1, "Riesenscheisse. Nicht aus Frankreich verschickt!!"), set()), "beschuldigung")
    gleich("«Idioten/Deppen» → beschuldigung", grund_bleibt(r(1, "Was für Idioten schreiben das? Ihr seid Deppen!"), set()), "beschuldigung")
    gleich("«beschissenem Kundenservice» → beschuldigung", grund_bleibt(r(1, "Verkäufer mit beschissenem Kundenservice."), set()), "beschuldigung")
    gleich("«idiotensicher» (Lob) → zeigen", grund_bleibt(r(3, "Idiotensicher zu bedienen, aber der Akku ist schwach."), set()), None)
    gleich("«dreckig» (Zustand der Ware) → zeigen", grund_bleibt(r(1, "Die Schuhe kamen dreckig und gebraucht an."), set()), None)
    gleich("«fick dich» → beschuldigung", grund_bleibt(r(2, "Wegen der Verspätung, fick dich, Scheisse."), set()), "beschuldigung")
    gleich("«Lügner» → beschuldigung", grund_bleibt(r(1, "Verkäufer ist ein Lügner."), set()), "beschuldigung")
    # Regeln — Fehlalarme, die NICHT ausblenden dürfen
    gleich("«Betrag» (Geld) → zeigen", grund_bleibt(r(1, "Ich möchte den vollen Betrag zurück."), set()), None)
    gleich("«betrug» (Verb) → zeigen", grund_bleibt(r(1, "Die Lieferzeit betrug 60 Tage."), set()), None)
    gleich("«betrug 3 Wochen» (Verb) → zeigen", grund_bleibt(r(1, "Die Verspätung betrug 3 Wochen."), set()), None)
    gleich("«betrugen die Kosten» (Verb, Plural) → zeigen", grund_bleibt(r(1, "Die Zusatzkosten betrugen 13 Euro."), set()), None)
    gleich("«das ist betrug» (klein getippt, Hauptwort) → beschuldigung", grund_bleibt(r(1, "nie angekommen, das ist betrug!"), set()), "beschuldigung")
    gleich("«Diebstahl» (Postweg) → zeigen", grund_bleibt(r(1, "Das Paket wurde Opfer eines Diebstahls."), set()), None)
    gleich("«gestohlen» (Postweg) → zeigen", grund_bleibt(r(1, "Es wurde auf dem Postweg gestohlen."), set()), None)
    gleich("«Lüge» (Beschreibung) → zeigen", grund_bleibt(r(1, "Die Angabe in der Beschreibung ist eine Lüge."), set()), None)
    gleich("«Scheibe» ≠ «Scheiss» → zeigen", grund_bleibt(r(1, "Die Scheibe ist gesprungen."), set()), None)
    gleich("«Marschall» ≠ «Arsch» → zeigen", grund_bleibt(r(1, "Marschall-Qualität ist das nicht."), set()), None)
    gleich("«Fälschung» (Produkt) → zeigen", grund_bleibt(r(1, "Das ist eine Fälschung!"), set()), None)
    gleich("«cjk»/«ecj» ≠ CJ → zeigen", grund_bleibt(r(1, "Die Schrift ecj und cjk fehlt."), set()), None)
    # Rangfolge und Grundregeln
    gleich("AliExpress-Quelle bleibt IMMER aus (auch mit ALLE=1)", grund_bleibt(r(1, source="aliexpress"), set(), alle=True), "aliexpress")
    gleich("Echte Kundenbewertung wird NIE angefasst (auch mit ALLE=1)", grund_bleibt(r(1, imp=False), set(), alle=True), "kein-import")
    gleich("ID über der Stopp-Grenze → nach-stopp (auch mit ALLE=1)", grund_bleibt(r(STOPP_ID + 1), set(), alle=True), "nach-stopp")
    gleich("Kopie bleibt aus", grund_bleibt(r(5), {5}), "kopie")
    gleich("ALLE=1 zeigt auch Kopie/Plattform/Beschuldigung", [grund_bleibt(r(5), {5}, alle=True), grund_bleibt(r(6, "Betrüger bei CJ"), set(), alle=True)], [None, None])
    gleich("Foto-Ausnahme bleibt IMMER aus (auch mit ALLE=1)", [grund_bleibt(r(9), set(), bild={9}), grund_bleibt(r(9), set(), alle=True, bild={9})], ["bild", "bild"])
    gleich("Foto-Ausnahme: andere IDs unberührt", grund_bleibt(r(10), set(), bild={9}), None)
    gleich("Rang: aliexpress vor plattform", grund_bleibt(r(1, "bei AliExpress", source="aliexpress"), set()), "aliexpress")
    # Plan
    ent = {1: r(1), 2: r(2, "Betrug!"), 3: r(3, source="aliexpress"), 4: r(4, pub=True, cur="ok"), 5: r(5, cur="not-yet"), 6: r(6, imp=False), 8: r(8)}
    p = plan(ent, {1, 2, 3, 4, 5, 6, 7, 8}, {8})
    gleich("Plan: zeigen", p["zeigen"], [1])
    gleich("Plan: bleibt", p["bleibt"], {2: "beschuldigung", 3: "aliexpress", 6: "kein-import", 8: "kopie"})
    gleich("Plan: schon sichtbar / anders / fehlt", (p["schon"], p["anders"], p["fehlt"]), ([4], {5: "not-yet"}, [7]))
    gleich("Plan ALLE=1: nur Kopie/Beschuldigung werden frei", plan(ent, {1, 2, 3, 6, 8}, {8}, alle=True)["zeigen"], [1, 2, 8])
    # Foto-Rückzug: eine schon sichtbare Ledger-ID mit Foto-Ausnahme muss wieder aus; ohne Ausnahme bleibt sie «schon sichtbar»; eine echte Kundenbewertung wird nie zurückgezogen
    ent3 = {1: r(1, pub=True, cur="ok"), 2: r(2, pub=True, cur="ok"), 3: r(3), 4: r(4, pub=True, cur="ok", imp=False)}
    p3 = plan(ent3, {1, 2, 3, 4}, set(), bild={1, 3, 4})
    gleich("Rückzug: sichtbare Foto-Ausnahme (Importer) wird zurückgezogen, echte Kundin nie", p3["rueckzug"], [1])
    gleich("Rückzug: übrige", (p3["schon"], p3["bleibt"], p3["zeigen"]), ([2, 4], {3: "bild"}, []))
    # Kopien-Erkennung (dieselbe Regel wie der Wächter): zwei Läufe mit gleichem Text und gleichen Sternen → der spätere ist Kopie
    lauf1 = [r(10, "Das Gehäuse ist viel zu klein, passt nicht.", 1, t="2026-09-24T10:00:00+00:00", pext=9), r(11, "Der Akku hält nur eine Stunde durch.", 2, t="2026-09-24T10:00:01+00:00", pext=9)]
    lauf2 = [r(20, "Das Gehäuse ist viel zu klein, es passt nicht.", 1, t="2026-09-25T10:00:00+00:00", pext=9), r(21, "Der Akku hält nur eine Stunde lang.", 2, t="2026-09-25T10:00:01+00:00", pext=9)]
    ent2 = {x["id"]: x for x in lauf1 + lauf2}
    kop = kopien_unter(ent2, {10, 11, 20, 21}, lambda pext: list(ent2.values()))
    gleich("Kopien: die beiden späteren Läufe-Einträge sind Kopien", kop, {20, 21})
    gleich("Kopien: ohne Wiederholung (verschiedene Texte) keine", kopien_unter({1: r(1, "Anders.", pext=3, t="2026-09-24T10:00:00+00:00"), 2: r(2, "Völlig verschieden gesagt hier.", pext=3, t="2026-09-25T10:00:00+00:00")}, {1, 2}, lambda p: []), set())
    # Ledger-Parser (Rückweg): put-ok/ok/Rücklese-Fehler zählen, Fehler/lesen nicht, später versteckte fallen raus
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8") as f:
        f.write("11\tt\tzeigen\tok\n12\tt\tzeigen\tput-ok\n13\tt\tzeigen\truecklesen-fehl:published=False curated=ok\n14\tt\tzeigen\tput-fehl:HTTP 500\n"
                "15\tt\tlesen\tfehl:X\n11\tt\tzeigen\tok\n12\tt\tverstecken\tput-ok\n16\tt\tverstecken\tput-ok\n")
    erg = gezeigte_ids(f.name)
    os.unlink(f.name)
    gleich("Ledger-Parser: gezeigte IDs", erg, [11, 13])
    with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8") as f1, tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f2:
        f1.write("# Kopf\n21\tplattform\t1\t99\n22\tkopie\t2\t99\n")
        f2.write("# von Hand\n23 im Admin ausgeblendet\n24\n")
    gleich("Listen: Regel-TSV + Handliste", bleibt_ids((f1.name, f2.name)), {21: "plattform", 22: "kopie", 23: "im Admin ausgeblendet", 24: ""})
    os.unlink(f1.name)
    os.unlink(f2.name)
    with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8") as fb:
        fb.write("# Kopf\n31\tbild:etikett\n32\n abc\t x\n")
    gleich("Foto-Liste: id<TAB>Grund, Kopf und Müll ignoriert", lade_bild_ausnahmen(fb.name), {31: "bild:etikett", 32: "bild"})
    os.unlink(fb.name)
    # Ursprung (Sicherung der anderen Sitzung) liegt im Repo
    if os.path.exists(URSPRUNG):
        u = lade_ursprung()
        gleich("Ursprung: 2'889 eindeutige IDs", (len(u), len(open(URSPRUNG).read().split())), (2889, 2889))
        gleich("Ursprung: alle unter der Stopp-Grenze", max(u) < STOPP_ID, True)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(fehler) if fehler else f"OK ({n[0]} Prüfungen)"))
    return 1 if fehler else 0


if __name__ == "__main__":
    arg = sys.argv[1:]
    scharf = os.environ.get("SCHARF") == "1"
    alle = os.environ.get("ALLE") == "1"
    maximum = int(os.environ["MAX"]) if os.environ.get("MAX", "").isdigit() else 0
    if not arg:
        sys.exit(lauf(scharf, alle, maximum))
    if arg == ["--selbsttest"]:
        sys.exit(selbsttest())
    if arg == ["--pruefen"]:
        sys.exit(pruefen())
    if arg == ["--zurueck"]:
        sys.exit(zurueck(scharf))
    print(f"Unbekannte Schalter {arg!r} — erlaubt: (keiner)=Trockenlauf/SCHARF=1, --zurueck, --pruefen, --selbsttest")
    sys.exit(2)
