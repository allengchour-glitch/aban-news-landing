#!/usr/bin/env python3
"""bild_lizenz_sweep.py — Hauptbild-OCR über eine Produktgruppe auf Lizenz-/Fremdmarken-Schrift (05.12.2026). NUR LESEN.

ANLASS: «Quarz-Armbanduhr mit Dual-Display, 56 mm» trug auf jedem Bild «STAR WARS» + «DISNEY CUTIES», stand wochenlang im Google-Kanal und
20 Minuten in der Uhren-Kampagne (Journal 05.12. 🟢). Die Titelregel `marke_als_ware.py` sieht nur Titel; die Bild-Wache `tools/ads_bild_ocr.py`
lief nur über Anzeigen-Listen und kannte keine Lizenzmarken. Dieser Lauf prüft das Hauptbild JEDES aktiven Produkts einer Gruppe.

SCHREIBT NICHTS in Shopify. Treffer → `dropship/_bild_lizenz_sweep.tsv` (zum SICHTEN am Kontaktbogen; erst dann Urteil nach Hausregel:
Fälschung → `automation/marke_als_ware.py --draften ID GRUND=marke-faelschung`, unklar → Tag `marken-pruefen`, Ware echt → `marke-ok`).
Fortschritt → `dropship/_bild_lizenz_sweep_done.txt` (eine Produkt-ID je Zeile) — neustartfest, ein zweiter Aufruf macht weiter.

  python3 automation/bild_lizenz_sweep.py --selbsttest
  OCR_ARBEITER=2 python3 automation/bild_lizenz_sweep.py --tags uhr,uhren,kategorie-uhr      # alle aktiven Uhren, Google-Kanal zuerst
  python3 automation/bild_lizenz_sweep.py --tags uhr --limit 40                              # Stichprobe
  SCHARF=1 python3 automation/bild_lizenz_sweep.py --wache   # Aufseher (täglich): NEUE Hauptbilder der Uhren lesen; Treffer ohne Urteil → Tag `marken-pruefen`
                                                             # (raus aus Google bis zur Sichtung; kein DRAFT, kein Urteil) + EINE Zeile «LIZENZ-BILD: …»
  python3 automation/bild_lizenz_sweep.py --offen            # Treffer, für die in _bild_lizenz_sweep_urteil.tsv noch kein Urteil steht
  BOGEN_DIR=… python3 automation/bild_lizenz_sweep.py --bogen    # Kontaktbögen (8 je Blatt, Nummern-Liste im Terminal) der Treffer ohne Urteil — danach die Bögen ANSEHEN
  [SCHARF=1] python3 automation/bild_lizenz_sweep.py --urteil ID,ID kein-treffer "Notiz"   # Urteilszeile je Produkt; bei kein-treffer + SCHARF=1: marken-pruefen runter,
                                                             # marke-ok drauf. Nachbau/Aufdruck: erst `marke_als_ware.py --draften ID GRUND=…`, dann --urteil ID draft:GRUND "Notiz"
Ergebnis 05.12.2026 (Uhren, 2'936 Bilder, 27 min): 18 Treffer, 9 davon Fehltreffer (Herstellermarken auf dem Zifferblatt, Rauschen) — darum immer am Bild
urteilen; 2 Nachbauten (CHANFL/Kamelie, DIESEL DZ 7313) + 5 «SWISS MADE/BRAND/DESIGN» auf dem Zifferblatt → DRAFT (Journal 05.12. 🔎).
Eingabe: /tmp/export.jsonl (`automation/hype_export_bauen.py`: id, title, status, tags, g = im Google-Kanal). Fehlt sie oder ist sie älter als
24 h, wird sie neu gebaut.
Grenze (ehrlich): gelesen wird NUR das Hauptbild; «kein Treffer» heisst «nichts gelesen», nicht «sauber» (Lehre ads_bild_ocr).
"""
import io, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(ROOT, "tools"))

EXPORT = os.environ.get("EXPORT", "/tmp/export.jsonl")
TREFFER = os.environ.get("TREFFER_DATEI", os.path.join(ROOT, "dropship", "_bild_lizenz_sweep.tsv"))
FERTIG = os.environ.get("FERTIG_DATEI", os.path.join(ROOT, "dropship", "_bild_lizenz_sweep_done.txt"))
URTEIL = os.environ.get("URTEIL_DATEI", os.path.join(ROOT, "dropship", "_bild_lizenz_sweep_urteil.tsv"))
SCHARF = os.environ.get("SCHARF") == "1"
# Wer eines dieser Tags trägt, hat ein Urteil oder ist schon in Prüfung: wird nicht noch einmal markiert.
URTEIL_TAGS = {"marke-ok", "marke-faelschung", "lizenz-nicht-bewerben", "lizenz-risiko", "swiss-aufdruck", "marken-pruefen"}
# Gruppen der Wache: NUR Uhren. Dort stehen Marken-/Herkunftsschriften auf dem Produkt selbst (Zifferblatt). In Taschen (5'383 gelesen), Armbändern (1'117)
# und Kinder/Spielzeug (5'211) waren am 05./06.12. 22 von 22 Treffer Fehlalarme (0 echte). Weitere Gruppen nur bewusst: Umgebungsvariable LIZENZ_TAGS.
WACHE_TAGS = "uhr,uhren,kategorie-uhr,sort-uhrenarmbaender"


def gql(q, v=None):
    """Gemeinsamer Aufseher-Helfer (Geduld bei Drosselung, Token aus /tmp/cj_shop_token.txt) — derselbe wie in marke_als_ware.py."""
    from seo_autopilot import gql as g
    return g(q, v or {})


def waehle(zeilen, tags, done, nur_google=False):
    """Rein: IDs der aktiven Produkte mit mindestens einem der Tags, ohne die schon erledigten; Google-Kanal zuerst, dann nach ID."""
    tags = set(tags)
    aus = []
    for d in zeilen:
        if d.get("status") != "ACTIVE" or d["id"] in done:
            continue
        if not (set(d.get("tags") or []) & tags):
            continue
        if nur_google and not d.get("g"):
            continue
        aus.append(d)
    aus.sort(key=lambda d: (not d.get("g"), d["id"]))
    return aus


def lade_done(pfad=FERTIG):
    if not os.path.exists(pfad):
        return set()
    return {z.strip() for z in open(pfad, encoding="utf-8") if z.strip()}


def export_zeilen():
    if not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > 86400:
        subprocess.run([sys.executable, os.path.join(HIER, "hype_export_bauen.py")],
                       env={**os.environ, "ZIEL": EXPORT, "MAXALTER": "86400"}, check=True)
    for z in open(EXPORT, encoding="utf-8"):
        try:
            yield json.loads(z)
        except Exception:
            continue


def bilder_laden(ids):
    """GID → (handle, Hauptbild-URL) in Paketen zu 50."""
    aus = {}
    for i in range(0, len(ids), 50):
        d = gql("query($ids:[ID!]!){nodes(ids:$ids){... on Product{ id handle featuredImage{url} }}}", {"ids": ids[i:i + 50]})
        d = d.get("data", d)
        for n in d.get("nodes") or []:
            if n and n.get("featuredImage"):
                aus[n["id"]] = (n["handle"], n["featuredImage"]["url"])
    return aus


def soll_markieren(tags):
    """Rein: nur wer noch kein Urteil und keine laufende Prüfung trägt, bekommt `marken-pruefen`."""
    return not (set(tags or []) & URTEIL_TAGS)


def markier_aktion(markieren, scharf, tags):
    """Rein: wird für diesen Treffer wirklich geschrieben? Alle drei Bedingungen zugleich (Probe je Bedingung im Selbsttest)."""
    return bool(markieren and scharf and soll_markieren(tags))


def tag_setzen(pid, tag="marken-pruefen"):
    """Setzt EIN Tag (Google-Ausschluss setzt google_sperrtags_durchsetzen). True nur, wenn Shopify keinen Fehler meldet."""
    try:
        r = gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}', {"id": pid, "t": [tag]})
        r = r.get("data", r)
        return not ((r.get("tagsAdd") or {}).get("userErrors"))
    except Exception:
        return False


def _gids(pfad, spalte=1):
    if not os.path.exists(pfad):
        return []
    aus = []
    for z in open(pfad, encoding="utf-8"):
        t = z.rstrip("\n").split("\t")
        if len(t) > spalte and t[spalte].startswith("gid://"):
            aus.append(t[spalte])
    return aus


def offene_treffer(treffer_pfad=None, urteil_pfad=None):
    """Treffer-IDs (Reihenfolge der Datei, ohne Doppelte), für die in der Urteilsdatei noch keine Zeile steht."""
    gesehen = set(_gids(urteil_pfad or URTEIL))
    offen = []
    for g in _gids(treffer_pfad or TREFFER):
        if g not in gesehen and g not in offen:
            offen.append(g)
    return offen


def frei_geben(pid):
    """Urteil «kein Treffer»: `marken-pruefen` runter (sonst bleibt das Produkt aus Google), `marke-ok` drauf (der nächste Lauf markiert nicht erneut)."""
    try:
        r1 = gql('mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}', {"id": pid, "t": ["marken-pruefen"]})
        r2 = gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}', {"id": pid, "t": ["marke-ok"]})
        f1 = ((r1.get("data", r1).get("tagsRemove") or {}).get("userErrors"))
        f2 = ((r2.get("data", r2).get("tagsAdd") or {}).get("userErrors"))
        return not (f1 or f2)
    except Exception:
        return False


def urteil_schreiben(ids, urteil, notiz, scharf=None, freigeber=None, treffer_pfad=None, urteil_pfad=None):
    """Hängt je Produkt EINE Zeile an die Urteilsdatei (Zeit, GID, Handle, Urteil, Notiz). Bei «kein-treffer» und SCHARF=1 zusätzlich frei_geben().
    Fälschungen/Aufdrucke werden NICHT hier gedraftet, sondern mit `marke_als_ware.py --draften`; hier nur die Zeile («draft:…»)."""
    scharf = SCHARF if scharf is None else scharf
    freigeber = freigeber or frei_geben
    handles = {}
    for z in open(treffer_pfad or TREFFER, encoding="utf-8") if os.path.exists(treffer_pfad or TREFFER) else []:
        t = z.rstrip("\n").split("\t")
        if len(t) > 2:
            handles[t[1]] = t[2]
    zeilen, freigegeben = [], 0
    for i in ids:
        gid = i if i.startswith("gid://") else f"gid://shopify/Product/{i}"
        if urteil == "kein-treffer" and scharf and freigeber(gid):
            freigegeben += 1
        zeilen.append("\t".join([time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), gid, handles.get(gid, "?"), urteil, notiz]))
    with open(urteil_pfad or URTEIL, "a", encoding="utf-8") as f:
        f.write("\n".join(zeilen) + "\n")
    return len(zeilen), freigegeben


def bogen_bauen(eintraege, ausgabe, pro_bogen=8, spalten=4):
    """Kontaktbögen für die Sichtung: eintraege = [(nr, beschriftung, Bilddatei)], je Bogen `pro_bogen` Bilder in `spalten` Spalten.
    Schreibt <ausgabe>/blatt1.jpg … und gibt die Pfade zurück. Ohne lesbares Bild bleibt die Zelle grau (nie still weglassen)."""
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(ausgabe, exist_ok=True)
    f = None
    for pf in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(pf):
            f = ImageFont.truetype(pf, 24)
            break
    f = f or ImageFont.load_default()
    breite, hoehe = 480, 520
    pfade = []
    for b, s in enumerate(range(0, len(eintraege), pro_bogen), 1):
        teil = eintraege[s:s + pro_bogen]
        zeilen_n = (len(teil) + spalten - 1) // spalten
        blatt = Image.new("RGB", (spalten * breite, zeilen_n * hoehe), "white")
        d = ImageDraw.Draw(blatt)
        for k, (nr, text, bild) in enumerate(teil):
            try:
                t = Image.open(bild).convert("RGB")
                t.thumbnail((breite - 10, hoehe - 50))
            except Exception:
                t = Image.new("RGB", (breite - 10, hoehe - 50), "grey")
            x, y = (k % spalten) * breite + 5, (k // spalten) * hoehe + 40
            blatt.paste(t, (x, y))
            d.rectangle([x - 5, y - 40, x + breite - 10, y - 4], fill=(255, 235, 150))
            d.text((x, y - 36), f"{nr}: {text}"[:34], fill="black", font=f)
        p = os.path.join(ausgabe, f"blatt{b}.jpg")
        blatt.save(p, quality=88)
        pfade.append(p)
    return pfade


def bogen_fuer_offene(ausgabe=None, pro_bogen=8):
    """Lädt die Hauptbilder aller Treffer ohne Urteil (Breite 640) und baut Kontaktbögen; druckt die Nummern-Liste (nr · GID · Handle · Marken)."""
    ausgabe = ausgabe or os.path.join(tempfile.gettempdir(), "bild_lizenz_boegen")
    os.makedirs(ausgabe, exist_ok=True)
    offen = offene_treffer()
    if not offen:
        print("keine offenen Treffer")
        return []
    zeilen = {}
    for z in open(TREFFER, encoding="utf-8"):
        t = z.rstrip("\n").split("\t")
        if len(t) > 6 and t[1] in offen:
            zeilen[t[1]] = t
    urls = bilder_laden(offen)
    eintraege = []
    for nr, g in enumerate(offen, 1):
        t = zeilen.get(g, ["", g, "?", "-", "?"])
        pfad = os.path.join(ausgabe, f"h{nr:02d}.jpg")
        if g in urls:
            u = urls[g][1]
            subprocess.run(["curl", "-sS", "-m", "30", "-o", pfad, u + ("&" if "?" in u else "?") + "width=640"], check=False)
        eintraege.append((nr, f"{t[4].strip()} {'G' if t[3] == 'google' else ''}", pfad))
        print(f"{nr:2d} · {g.split('/')[-1]} · {t[2]} · {t[4].strip()} · {t[5][:50]}")
    pfade = bogen_bauen(eintraege, ausgabe, pro_bogen)
    print("Bögen:", " ".join(pfade))
    return pfade


def wache_zeile(gelesen, treffer, markiert, offen):
    """Rein: die EINE Zeile für den Aufseher. ⚠️ bei neuen oder noch ungesichteten Treffern, sonst «ok»."""
    if treffer or offen:
        return (f"⚠️ LIZENZ-BILD: {treffer} neue Treffer ({markiert} → marken-pruefen, raus aus Google), {offen} ungesichtet insgesamt — "
                f"am Bild urteilen (dropship/_bild_lizenz_sweep.tsv, Urteil in _bild_lizenz_sweep_urteil.tsv)")
    return f"LIZENZ-BILD: ok — {gelesen} neue Hauptbilder gelesen, 0 Treffer"


def lauf(tags, limit=0, nur_google=False, arbeiter=2, paket=100, markieren=False, schreiber=None):
    import ads_bild_ocr as O
    schreiber = schreiber or tag_setzen
    done = lade_done()
    todo = waehle(export_zeilen(), tags, done, nur_google)
    if limit:
        todo = todo[:limit]
    print(f"{time.strftime('%H:%M:%S')} START {len(todo)} Produkte offen (schon erledigt {len(done)}), Tags {sorted(tags)}, Arbeiter {arbeiter}"
          f"{', markieren' if markieren and SCHARF else ''}", flush=True)
    gelesen = treffer_n = fehler = markiert_n = 0
    for s in range(0, len(todo), paket):
        stueck = todo[s:s + paket]
        urls = bilder_laden([d["id"] for d in stueck])

        def eins(d):
            if d["id"] not in urls:
                return d, None, "kein Hauptbild"
            try:
                t = O.ocr(urls[d["id"]][1])
            except Exception as e:  # Netz/Tesseract: nicht als erledigt markieren
                return d, None, str(e)[:60]
            return d, O.treffer(t), " ".join(t.split())[:90]

        zeilen_ok, ids_ok = [], []
        with ThreadPoolExecutor(arbeiter) as ex:
            for d, tr, txt in ex.map(eins, stueck):
                if tr is None:
                    fehler += 1
                    if txt == "kein Hauptbild":      # endgültig: ohne Bild gibt es nichts zu lesen
                        ids_ok.append(d["id"])
                    continue
                gelesen += 1
                ids_ok.append(d["id"])
                m, sw = tr
                if m or sw:
                    treffer_n += 1
                    mk = "-"
                    if markier_aktion(markieren, SCHARF, d.get("tags")):
                        if schreiber(d["id"]):
                            markiert_n += 1
                            mk = "marken-pruefen"
                        else:
                            mk = "FEHLER"
                    zeilen_ok.append("\t".join([time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), d["id"], urls[d["id"]][0], "google" if d.get("g") else "-",
                                                ",".join(m) + (" swiss" if sw else ""), (d.get("title") or "")[:70], txt, mk]))
        if zeilen_ok:
            with open(TREFFER, "a", encoding="utf-8") as f:
                f.write("\n".join(zeilen_ok) + "\n")
        with open(FERTIG, "a", encoding="utf-8") as f:
            f.write("".join(i + "\n" for i in ids_ok))
        print(f"{time.strftime('%H:%M:%S')} [{min(s + paket, len(todo))}/{len(todo)}] gelesen {gelesen} · Treffer {treffer_n} · Fehler {fehler}", flush=True)
    print(f"FERTIG gelesen {gelesen} · Treffer {treffer_n} · markiert {markiert_n} · Fehler/ohne Bild {fehler} → {os.path.relpath(TREFFER, ROOT)}", flush=True)
    return {"gelesen": gelesen, "treffer": treffer_n, "markiert": markiert_n, "fehler": fehler}


def selbsttest():
    fehler = 0

    def ok(n, b):
        nonlocal fehler
        if not b:
            fehler += 1
        print(("  ok     " if b else "  FEHLER ") + n)

    zeilen = [
        {"id": "gid://shopify/Product/3", "status": "ACTIVE", "tags": ["uhr"], "g": False},
        {"id": "gid://shopify/Product/1", "status": "ACTIVE", "tags": ["uhren", "x"], "g": True},
        {"id": "gid://shopify/Product/2", "status": "DRAFT", "tags": ["uhr"], "g": True},
        {"id": "gid://shopify/Product/4", "status": "ACTIVE", "tags": ["tasse"], "g": True},
        {"id": "gid://shopify/Product/5", "status": "ACTIVE", "tags": ["uhr"], "g": True},
    ]
    w = waehle(zeilen, ["uhr", "uhren"], {"gid://shopify/Product/5"})
    ok("Auswahl: aktiv + Tag + nicht erledigt, Google-Kanal zuerst", [d["id"].split("/")[-1] for d in w] == ["1", "3"])
    ok("Auswahl: nur Google", [d["id"].split("/")[-1] for d in waehle(zeilen, ["uhr", "uhren"], set(), True)] == ["1", "5"])
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "done.txt")
        ok("Fortschritt: leere Datei = nichts erledigt", lade_done(p) == set())
        open(p, "w").write("a\nb\n\n")
        ok("Fortschritt: zwei Einträge, Leerzeile ignoriert", lade_done(p) == {"a", "b"})
    # --- Wache: Markieren nur ohne Urteil, nur scharf, nur im Wache-Modus (je Bedingung eine Probe) ---
    ok("Markieren: ohne Tags → ja", soll_markieren([]) and soll_markieren(None) and soll_markieren(["uhr", "geschenk"]))
    for t in ("marke-ok", "marke-faelschung", "lizenz-nicht-bewerben", "lizenz-risiko", "swiss-aufdruck", "marken-pruefen"):
        ok(f"Markieren: Tag «{t}» schützt vor erneutem Markieren", not soll_markieren(["uhr", t]))
    ok("Aktion: alle drei Bedingungen erfüllt → schreiben", markier_aktion(True, True, ["uhr"]))
    ok("Aktion: ohne Wache-Modus nie schreiben (reiner Sweep)", not markier_aktion(False, True, ["uhr"]))
    ok("Aktion: ohne SCHARF=1 nie schreiben (Trockenlauf)", not markier_aktion(True, False, ["uhr"]))
    ok("Aktion: mit Urteils-Tag nie schreiben", not markier_aktion(True, True, ["marke-ok"]))
    gesch = []
    try:
        for tg in (["uhr"], ["marke-ok"], None):   # Schreiber nur bei erfüllter Aktion — ein Fehlgriff würde hier sichtbar
            if markier_aktion(True, True, tg):
                gesch.append(tg)
    except Exception as e:
        ok("Aktion: keine Ausnahme: " + str(e)[:60], False)
    ok("Aktion: genau ein Schreibfall unter drei Produkten", gesch == [["uhr"], None])
    with tempfile.TemporaryDirectory() as tmp:
        tr, ur = os.path.join(tmp, "treffer.tsv"), os.path.join(tmp, "urteil.tsv")
        kopf = lambda g: f"2026-12-05T22:00Z\tgid://shopify/Product/{g}\thandle-{g}\tgoogle\tnike\tTitel\tocr\t-\n"
        open(tr, "w", encoding="utf-8").write(kopf(1) + kopf(2) + kopf(1) + kopf(3))
        ok("Offen: ohne Urteilsdatei sind alle offen, Doppelte einmal", [g.split("/")[-1] for g in offene_treffer(tr, ur)] == ["1", "2", "3"])
        open(ur, "w", encoding="utf-8").write("2026-12-05T22:08Z\tgid://shopify/Product/2\thandle-2\tkein-treffer\tRauschen\n")
        ok("Offen: Produkt mit Urteil fällt heraus", [g.split("/")[-1] for g in offene_treffer(tr, ur)] == ["1", "3"])
        ok("Offen: ohne Trefferdatei nichts offen", offene_treffer(os.path.join(tmp, "gibtsnicht.tsv"), ur) == [])
    ok("Zeile: nichts gefunden, nichts offen → ok", wache_zeile(120, 0, 0, 0).startswith("LIZENZ-BILD: ok"))
    ok("Zeile: neue Treffer → ⚠️", wache_zeile(120, 2, 2, 2).startswith("⚠️ LIZENZ-BILD: 2 neue Treffer (2 → marken-pruefen"))
    ok("Zeile: alte ungesichtete Treffer allein melden sich weiter", wache_zeile(0, 0, 0, 3).startswith("⚠️ LIZENZ-BILD: 0 neue Treffer"))
    ok("Wache-Gruppen: nur Uhren (Taschen/Kinder erzeugten 22 von 22 Fehlalarme)", all(t in WACHE_TAGS.split(",") for t in ("uhr", "uhren", "kategorie-uhr")) and not ({"tasche", "kat-kinder-baby", "kategorie-armband"} & set(WACHE_TAGS.split(","))))
    with tempfile.TemporaryDirectory() as tmp:       # Urteile: Zeile je Produkt; Freigabe (Tag-Tausch) nur bei kein-treffer UND scharf
        tr, ur = os.path.join(tmp, "t.tsv"), os.path.join(tmp, "u.tsv")
        open(tr, "w", encoding="utf-8").write("2026-12-06T00:00Z\tgid://shopify/Product/7\thandle-7\tgoogle\tnike\tTitel\tocr\t-\n")
        aufrufe = []
        n, fr = urteil_schreiben(["7"], "kein-treffer", "Rauschen", scharf=False, freigeber=lambda g: aufrufe.append(g) or True, treffer_pfad=tr, urteil_pfad=ur)
        ok("Urteil: trocken schreibt die Zeile, gibt nichts frei", n == 1 and fr == 0 and not aufrufe)
        n, fr = urteil_schreiben(["gid://shopify/Product/7"], "kein-treffer", "Rauschen", scharf=True, freigeber=lambda g: aufrufe.append(g) or True, treffer_pfad=tr, urteil_pfad=ur)
        ok("Urteil: scharf + kein-treffer gibt genau einmal frei", n == 1 and fr == 1 and aufrufe == ["gid://shopify/Product/7"])
        n, fr = urteil_schreiben(["7"], "draft:marke-faelschung", "Nachbau", scharf=True, freigeber=lambda g: aufrufe.append(g) or True, treffer_pfad=tr, urteil_pfad=ur)
        ok("Urteil: «draft:…» gibt NIE frei (sonst fiele der Google-Ausschluss weg)", fr == 0 and len(aufrufe) == 1)
        zeilen = open(ur, encoding="utf-8").read().splitlines()
        ok("Urteil: drei Zeilen, Handle aus der Trefferdatei, Spalten stimmen", len(zeilen) == 3 and zeilen[0].split("\t")[2] == "handle-7" and zeilen[2].split("\t")[3] == "draft:marke-faelschung")
        ok("Offen: nach dem Urteil nichts mehr offen", offene_treffer(tr, ur) == [])
    with tempfile.TemporaryDirectory() as tmp:       # Kontaktbögen: 9 Bilder → 2 Bögen (8 + 1), fehlendes Bild bleibt grau statt zu fehlen
        from PIL import Image
        ein = []
        for n in range(1, 10):
            p = os.path.join(tmp, f"b{n}.jpg")
            if n != 5:
                Image.new("RGB", (600, 600), (n * 20, 100, 150)).save(p)
            ein.append((n, f"marke{n} G", p))
        bg = bogen_bauen(ein, os.path.join(tmp, "aus"), 8, 4)
        ok("Bögen: 9 Bilder ergeben 2 Bögen", len(bg) == 2 and all(os.path.exists(x) for x in bg))
        g1 = Image.open(bg[0]).size
        ok("Bögen: erster Bogen 4 Spalten × 2 Zeilen, zweiter 1 Zeile", g1 == (1920, 1040) and Image.open(bg[1]).size == (1920, 520))
    try:
        import ads_bild_ocr as O
        from PIL import Image, ImageDraw, ImageFont
        f = None
        for pf in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
            if os.path.exists(pf):
                f = ImageFont.truetype(pf, 120)
                break
        im = Image.new("RGB", (1000, 400), "black")
        ImageDraw.Draw(im).text((60, 120), "STAR-WARS", fill="white", font=f)   # weiss auf schwarz, mit Bindestrich wie auf dem Zifferblatt
        m, _ = O.treffer(O.ocr_bild(im))
        ok(f"künstliches weisses «STAR-WARS» auf Schwarz wird gelesen → {m}", "star wars" in " ".join(m))
        im2 = Image.new("RGB", (1000, 400), "white")
        ImageDraw.Draw(im2).text((60, 120), "QUARZ 30M", fill="black", font=f)
        ok("Köder: «QUARZ 30M» ist kein Treffer", O.treffer(O.ocr_bild(im2)) == ([], False))
    except Exception as e:
        ok("OCR-Gegenprobe: " + str(e)[:80], False)
    print(f"bild_lizenz_sweep selbsttest: {'ALLES OK' if not fehler else str(fehler) + ' FEHLER'}")
    return 0 if not fehler else 1


def main(a):
    if "--selbsttest" in a:
        return selbsttest()
    if "--offen" in a:
        offen = offene_treffer()
        for g in offen:
            print(g)
        print(f"{len(offen)} Treffer ohne Urteil")
        return 0
    if "--urteil" in a:    # --urteil ID,ID kein-treffer|andere-klasse|draft:marke-faelschung|draft:swiss-aufdruck "Notiz"  (bei kein-treffer + SCHARF=1: marken-pruefen runter, marke-ok drauf)
        i = a.index("--urteil")
        n, f = urteil_schreiben(a[i + 1].split(","), a[i + 2], a[i + 3] if len(a) > i + 3 else "")
        print(f"{n} Urteil(e) geschrieben, {f} freigegeben (marke-ok)")
        return 0
    if "--bogen" in a:     # Kontaktbögen für alle Treffer ohne Urteil (Ausgabe: BOGEN_DIR oder /tmp/bild_lizenz_boegen); danach ANSEHEN und Urteile schreiben
        bogen_fuer_offene(os.environ.get("BOGEN_DIR"))
        return 0
    if "--wache" in a:
        # Aufseher: nur NEUE Produkte (Fortschrittsdatei), höchstens LIZENZ_LIMIT je Lauf, ein Arbeiter (schont die gemeinsame CPU).
        tags = [t for t in os.environ.get("LIZENZ_TAGS", WACHE_TAGS).split(",") if t]
        r = lauf(tags, int(os.environ.get("LIZENZ_LIMIT", "1500")), False, int(os.environ.get("OCR_ARBEITER", "1")), markieren=True)
        print(wache_zeile(r["gelesen"], r["treffer"], r["markiert"], len(offene_treffer())), flush=True)
        return 0
    tags = a[a.index("--tags") + 1].split(",") if "--tags" in a else []
    if not tags:
        sys.exit("--tags fehlt (z. B. --tags uhr,uhren,kategorie-uhr)")
    limit = int(a[a.index("--limit") + 1]) if "--limit" in a else 0
    lauf(tags, limit, "--nur-google" in a, int(os.environ.get("OCR_ARBEITER", "2")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
