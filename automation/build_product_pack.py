#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""aban news — Digital-Produkt-Pakete bauen (Grundgerüst, no-op-sicher).

Bündelt pro Branche ein verkaufbares Paket nach downloads/packs/<slug>/:
  - Spickzettel-PDF           (aus generate_branchen_pdfs.py, Pflicht für Katalog-Kits)
  - prompts.md                  (erprobte Prompts; via Gemini, sonst ehrlicher Fallback)
  - checkliste.md               (kurze Umsetz-Checkliste)
  - LIESMICH.txt                (was drin ist + Lizenzhinweis)

Verkauf über den bestehenden Shop; geschützte ZIPs baut build_kit_zips.py.
No-op-sicher: ohne Gemini-Key wird ein generischer (ehrlicher) Prompt-Satz genutzt.
Eigenständige Katalogprodukte benötigen ihre kuratierte Quelle; kein Branchen-Ersatz.

    python3 automation/build_product_pack.py --slugs aerzte,handwerker,steuerberater
"""
from __future__ import annotations

import argparse
import re
import runpy
import shutil
import sys
import tempfile
import zipfile
from copy import deepcopy
from io import BytesIO
from xml.etree import ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))

FALLBACK_PROMPTS = """# KI-Prompts für {label}

> Kopieren, eckige Klammern ersetzen, Ergebnis IMMER selbst prüfen. KI liefert Entwürfe, keine Gewähr.

1. **Angebot/Anschreiben:** „Formuliere ein freundliches, klares Angebot für [Leistung] an [Kunde].
   Stichpunkte: [...]. Ton: sachlich, kurz. Keine erfundenen Preise — die trage ich selbst ein."
2. **E-Mail-Antwort:** „Antworte höflich und knapp auf diese Nachricht: [Text einfügen]. Ziel: [...]."
3. **Bewertung beantworten:** „Schreibe eine ruhige, professionelle Antwort auf diese Online-Bewertung:
   [Text]. Kein Streit, lösungsorientiert, max. 4 Sätze."
4. **Text zusammenfassen:** „Fasse diesen Text in 5 Stichpunkten zusammen und nenne offene Fragen: [Text]."
5. **Social-Post:** „Schreibe einen kurzen, ehrlichen Post (max. 80 Wörter) über [Thema] für [Zielgruppe].
   Kein Hype, ein konkreter Tipp."
"""

CHECKLIST = """# Umsetz-Checkliste — KI im Alltag

- [ ] Ein wiederkehrendes Schreib-Problem auswählen (z. B. Angebote, Mails).
- [ ] Einen Prompt aus dem Paket anpassen und 1 Woche täglich nutzen.
- [ ] Ergebnisse immer gegenlesen — Fakten/Zahlen kommen von dir.
- [ ] Für Sensibles nur Tools mit klarer EU-Datenverarbeitung.
- [ ] Was gut lief, als Vorlage speichern. Was nicht, weglassen.
"""

FALLBACK_PROMPTS_EN = """# AI prompts for {label}

> Copy, replace the brackets, ALWAYS check the result. AI gives you drafts, no guarantees.

1. **Quote / outreach:** "Write a friendly, clear quote for [service] to [client].
   Key points: [...]. Tone: factual, short. No made-up prices — I'll fill those in myself."
2. **Email reply:** "Reply politely and briefly to this message: [paste text]. Goal: [...]."
3. **Review response:** "Write a calm, professional reply to this online review: [text].
   No arguing, solution-oriented, max 4 sentences."
4. **Summarize text:** "Summarize this text in 5 bullet points and list open questions: [text]."
5. **Social post:** "Write a short, honest post (max 80 words) about [topic] for [audience].
   No hype, one concrete tip."
"""

CHECKLIST_EN = """# Action checklist — AI in daily work

- [ ] Pick one recurring writing task (e.g. quotes, emails).
- [ ] Adapt one prompt from the pack and use it daily for a week.
- [ ] Always proofread results — facts/numbers come from you.
- [ ] For sensitive data, only use tools with clear EU data processing.
- [ ] Save what worked as a template. Drop what didn't.
"""


def label_from_slug(slug: str) -> str:
    return slug.replace("-", " ").title()


def gen_prompts(label: str, lang: str = "de") -> str:
    try:
        from gemini_text import generate
        if lang == "en":
            q = (f"Write 6 proven, concrete copy-paste AI prompts for {label}. Honest, NO made-up "
                 "numbers. Markdown list, each prompt in quotes, with [placeholders]. Short note on top "
                 "that results must be checked.")
        else:
            q = (f"Schreibe 6 erprobte, konkrete KI-Prompts zum Kopieren für {label} (DACH). du-Form, "
                 "ehrlich, KEINE erfundenen Zahlen. Markdown-Liste, jeder Prompt in Anführungszeichen, "
                 "mit [Platzhaltern]. Kurzer Hinweis oben, dass Ergebnisse zu prüfen sind.")
        r = generate(q, max_tokens=1200, temperature=0.5, thinking_budget=0)
        if r and len(r) > 200:
            return r.strip() + "\n"
    except Exception:  # noqa: BLE001
        pass
    tmpl = FALLBACK_PROMPTS_EN if lang == "en" else FALLBACK_PROMPTS
    return tmpl.format(label=label)


def _catalog_rows(catalog: Path) -> list:
    """Unbekannte Katalogzuordnung ist keine Fallback-Freigabe."""
    import json
    rows = json.loads(catalog.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or any(not isinstance(k, dict)
            or not isinstance(k.get("slug"), str) or not k["slug"] for k in rows):
        raise ValueError("Ungültiger Produktkatalog")
    return rows


def _base_slug(slug: str, lang: str) -> str:
    """EN-Slugs sind 'en-<branche>' → Branchen-Slug für Quell-PDF/Label."""
    return slug[3:] if (lang == "en" and slug.startswith("en-")) else slug


def branchen_pdf(slug: str, lang: str) -> Path:
    """Sprachabhängige Quelle relativ zum Projektordner."""
    base = _base_slug(slug, lang)
    if lang == "en":
        return Path("downloads/branchen/en") / f"ki-quickstart-{base}.pdf"
    return Path("downloads/branchen") / f"ki-schnellstart-{base}.pdf"


def branchen_titel(row: dict) -> str:
    title = row.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Branchen-Kit ohne Katalogtitel")
    return title.strip()


def _curated_dir(slug: str, lang: str) -> Path:
    """Kuratierte Premium-Inhalte (von Hand gepflegt) — haben Vorrang vor Generierung."""
    return REPO / "content" / "packs" / lang / slug


# Lieferumfang unabhängig vom Quellordner festhalten. Auch ein versehentlich
# entferntes INHALT.json darf kein kleineres Finanzpaket zur Folge haben.
PFLICHTDATEIEN_DE = {
    slug: (f"{slug}.html", "ANLEITUNG.md")
    for slug in ("budget-plan", "schulden-plan", "mietzins-paket", "umzugs-paket",
                 "krankenkasse-wechsel", "pensions-check", "ki-sichtbarkeit-audit")
}
PFLICHTDATEIEN_DE.update({
    "hochzeits-budget": ("hochzeits-budget.html", "Hochzeits-Budget.xlsx", "ANLEITUNG.md"),
    "strategie-pruefstand": ("pruefstand.py", "meine_regel.py", "daytrading_test.py", "ANLEITUNG.md"),
    "vorlagen-set": ("vorlagen.md", "checkliste.md"),
    "prompt-bibliothek": ("prompts.md", "checkliste.md"),
    "notfall-ordner": ("notfall-ordner.pdf", "LIESMICH.txt"),
})
# Das Manifest bestimmt, was kopiert wird. Die Sollquellen für die beiden
# Anleitungen bleiben davon unabhängig, auch bei vertauschten Zuordnungen.
KOMPASS_ANLEITUNGEN = {
    "1 Budget/Budget-Plan-Anleitung.pdf": "content/etsy/budget-plan/dateien/Budget-Plan-Anleitung.pdf",
    "3 Schulden/Schulden-Plan-Anleitung.pdf": "content/etsy/schulden-plan/dateien/Schulden-Plan-Anleitung.pdf",
}
PFLICHTDATEIEN_DE["finanz-kompass"] = (
    "finanz-kompass.html", "ANLEITUNG.md",
    "1 Budget/Budget-Plan-Schweiz.xlsx", "3 Schulden/Schulden-Plan-Schweiz.xlsx",
    *KOMPASS_ANLEITUNGEN,
    *(f"{ordner}/{datei}" for ordner, produkt in (
        ("1 Budget", "budget-plan"), ("2 Mietzins", "mietzins-paket"),
        ("3 Schulden", "schulden-plan"), ("4 Bonus Hochzeit", "hochzeits-budget"),
    ) for datei in PFLICHTDATEIEN_DE[produkt]),
)


# Die Rechenprogramme der Offline-Apps stecken auch in den Gratis-Rechnern.
PLAN_QUELLEN = {
    "hochzeits-budget": ("hochzeit/hochzeits-budget.src.html", ("hochzeit",)),
    "budget-plan": ("budget/budget-plan.src.html", ("budget",)),
    "schulden-plan": ("schulden/schulden-plan.src.html", ("schulden",)),
    "finanz-kompass": ("kompass/kompass.src.html", ("budget", "schulden", "mietzins", "kompass")),
}


def plan_bauen(tools: Path, slug: str) -> tuple[str, str]:
    """Offline-App und zugehörigen Rechenblock aus denselben Quellen erstellen."""
    datei, module = PLAN_QUELLEN[slug]
    vorlage = (tools / datei).read_text(encoding="utf-8")
    teile = [(tools / name / "engine.js").read_text(encoding="utf-8") for name in module]
    marke = "/*ENGINE*/" if len(teile) == 1 else "/*ENGINES*/"
    if vorlage.count(marke) != 1 or not all(teil.strip() for teil in teile):
        raise ValueError(f"{slug} ohne eindeutige Vorlage oder Rechenprogramm")
    engine = "\n".join(teile)
    return vorlage.replace(marke, engine), engine


def budget_tabelle(datei: Path) -> None:
    """Nur die temporäre XLSX-Lieferkopie im Kompass an den Budget-Plan anpassen."""
    # B47 zieht schon alle Ausgaben inklusive Sparplan ab. Auch Zeilen
    # ohne Kategorie bleiben damit in den Ausgaben berücksichtigt.
    sparplan = 'SUMIF(D13:D42,"Sparen",F13:F42)'
    felder = {
        "B51": ("f", f"{sparplan}+MAX(B47,0)", f"MAX(0,{sparplan}+B47)"),
        "A51": ("is/t", "Sparen (inkl. Überschuss)", "Maximaler Sparbetrag"),
        "A55": ("is/t", "Monate bis zum Ziel", "Monate bei voller Sparrate"),
    }
    tabellenkopie(datei, {"xl/worksheets/sheet1.xml": felder})


def hochzeit_tabelle(datei: Path) -> None:
    """Anzahlung und Rate wie in der Offline-App auf ganze Rappen festlegen."""
    # Der Zahlungsplan umfasst den laufenden und 35 weitere Monate.
    budget = {"A2": ("is/t", "Gelbe Felder ausfüllen, alles andere rechnet sich selbst.",
                     "Gelbe Felder ausfüllen. Ab 36 Monaten bis zur Hochzeit bitte die Offline-App für den Sparplan nutzen.")}
    for adresse, formel in (("O11", "MAX('Zahlungsplan'!G5:G40)"), ("O12", "MIN('Zahlungsplan'!F5:F40)")):
        budget[adresse] = ("f", formel, f'IF(O10>35,"Siehe App",{formel})')
    plan = {"A2": ("is/t", "Rot = mit eurer Sparrate fehlt bis zu diesem Monat Geld. "
                   "Anzahlungen am 1. des Monats, Rest im Hochzeitsmonat.",
                   "Rot zeigt eine Lücke. Anzahlungen am Monatsersten, Rest im Hochzeitsmonat. "
                   "Ab 36 Monaten bitte die Offline-App nutzen.")}
    for i in range(12, 52):
        anteil = f"MIN(1,MAX(0,N(E{i})))"
        budget[f"H{i}"] = ("f", f"D{i}*{anteil}",
                            f"ROUND(ROUND(D{i}*100,0)*ROUND({anteil}*10000,0)/10000,0)/100")
        for spalte, alt in (("J", f"D{i}-MIN(D{i},N(I{i}))"),
                             ("K", f"J{i}-L{i}"),
                             ("L", f"MAX(0,H{i}-MIN(D{i},N(I{i})))")):
            budget[f"{spalte}{i}"] = ("f", alt, f"ROUND({alt},2)")
    for i in range(5, 41):
        m = i - 5
        aktiv = f"A{i}<=DATE(YEAR('Budget'!$B$6),MONTH('Budget'!$B$6),1)"
        plan[f"F{i}"] = ("f", f'IF({aktiv},E{i}-C{i},"")', f'IF({aktiv},ROUND(E{i}-C{i},2),"")')
        if m:
            fehlt = f"C{i}-'Budget'!$B$7"
            plan[f"G{i}"] = ("f", f'IF({aktiv},IF({m}>0,MAX(0,({fehlt})/{m}),0),"")',
                              f'IF({aktiv},ROUNDUP(MAX(0,ROUND(({fehlt})*100,0))/{m},0)/100,"")')
    tabellenkopie(datei, {"xl/worksheets/sheet1.xml": budget, "xl/worksheets/sheet2.xml": plan},
                   hochzeit=True)


def hochzeit_formate(blatt, stile):
    """Rappen und Prozentbruchteile anzeigen. Gäste bleiben ganze Personen."""
    geld = stile.find(".//{*}numFmt[@numFmtId='164']")
    formate = stile.find("{*}cellXfs")
    ganz, dezimal = "#,##0;[Red]-#,##0", "#,##0.00;[Red]-#,##0.00"
    if geld is None or geld.get("formatCode") not in (ganz, dezimal) or formate is None:
        raise ValueError("Zahlenformat im Hochzeitsbudget prüfen")
    geld.set("formatCode", dezimal)
    for adresse in ("B4", "O8"):
        zellen = blatt.findall(f".//{{*}}c[@r='{adresse}']")
        if len(zellen) != 1 or not zellen[0].get("s", "").isdecimal() or int(zellen[0].get("s")) >= len(formate):
            raise ValueError(f"Gästefeld {adresse} im Hochzeitsbudget prüfen")
        zelle = zellen[0]
        stil = deepcopy(formate[int(zelle.get("s"))])
        if stil.get("numFmtId") == "3":
            continue
        if stil.get("numFmtId") != "164":
            raise ValueError("Gästeformat im Hochzeitsbudget prüfen")
        stil.set("numFmtId", "3")
        zelle.set("s", str(len(formate)))
        formate.append(stil)
    formate.set("count", str(len(formate)))
    for stil in formate.findall("{*}xf[@numFmtId='9']"):
        stil.set("numFmtId", "10")


def tabellenkopie(datei: Path, felder: dict, *, hochzeit=False) -> None:
    """Nur bekannte Felder in der temporären XLSX-Lieferkopie ändern."""
    ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    neu = BytesIO()
    with zipfile.ZipFile(datei) as quelle, zipfile.ZipFile(neu, "w") as ziel:
        pfade = set(felder)
        if hochzeit:
            pfade.add("xl/styles.xml")
        if any(quelle.namelist().count(pfad) != 1 for pfad in pfade):
            raise ValueError("Tabellenblatt oder Format fehlt oder ist doppelt")
        xml = {pfad: ET.fromstring(quelle.read(pfad)) for pfad in pfade}
        for pfad, zellen in felder.items():
            for adresse, (element, alt, aktuell) in zellen.items():
                treffer = xml[pfad].findall(f".//c[@r='{adresse}']/{element}", {"": ns})
                if len(treffer) != 1 or treffer[0].text not in (alt, aktuell):
                    raise ValueError(f"Tabellenvorlage prüfen, unerwartetes Feld {adresse}")
                treffer[0].text = aktuell
        if hochzeit:
            hochzeit_formate(xml["xl/worksheets/sheet1.xml"], xml["xl/styles.xml"])
        ET.register_namespace("", ns)
        for eintrag in quelle.infolist():
            daten = (ET.tostring(xml[eintrag.filename], encoding="utf-8")
                     if eintrag.filename in xml else quelle.read(eintrag))
            ziel.writestr(eintrag, daten)
    datei.write_bytes(neu.getvalue())


def textpaket_abgleichen(pack: Path, slug: str) -> None:
    """Nur die Mengenangabe in der Lieferkopie erneuern. Fehlende Texte stoppen den Bau."""
    if slug == "prompt-bibliothek":
        datei = pack / "prompts.md"
        einheit = "Prompts"
        erwartet = [str(i) for i in range(1, 42)]
        # Die Regeln im Bonus sind eine eigene nummerierte Liste.
        muster = r"^(\d+)\. \*\*.+?\*\* \S"
    elif slug == "vorlagen-set":
        datei = pack / "vorlagen.md"
        einheit = "Vorlagen"
        erwartet = [f"{gruppe}{i}" for gruppe, zahl in zip("ABCDE", (3, 5, 3, 2, 3))
                    for i in range(1, zahl + 1)]
        # Nur Vorlagen mit Text unter der Überschrift, keine Anwendungstipps.
        muster = r"^\*\*([A-Z]\d+) .+?\*\*\r?\n> \S"
    else:
        return
    if not datei.is_file():
        raise ValueError("Textsammlung fehlt")
    text = datei.read_bytes().decode("utf-8")
    kennungen = re.findall(muster, text.partition("\n## Bonus")[0], re.MULTILINE)
    if kennungen != erwartet:
        raise ValueError(f"{einheit} unvollständig oder falsch nummeriert")
    neu, anzahl = re.subn(
        rf"^> \d+\+? (?:erprobte |sofort nutzbare )?{einheit}\b",
        f"> {len(kennungen)} {einheit}", text, flags=re.MULTILINE)
    if anzahl != 1:
        raise ValueError("Mengenangabe der Textsammlung nicht eindeutig")
    datei.write_bytes(neu.encode("utf-8"))


def pruefe_notfallformular(daten: bytes) -> None:
    """Nur für den deutschen Ordner die leere Vollversion aus der Lieferprobe prüfen."""
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ValueError("Für die Prüfung des Notfall-Ordners fehlt pypdf") from None
    try:
        pdf = PdfReader(BytesIO(daten), strict=True)
        felder = pdf.get_fields() or {}
        # Bei Kontrollkästchen kann die sichtbare Markierung (/AS) vom
        # Feldwert abweichen. Auch beim Zurücksetzen muss das Formular leer bleiben.
        widgets = [ref.get_object() for seite in pdf.pages for ref in seite.get("/Annots", [])]
        # /F 4 = sichtbar und druckbar. Nur mehrzeilige Textfelder tragen
        # das Flag 4096. Schreibschutz, versteckte und gesperrte Felder stoppen.
        belegung = Counter((w.get("/FT"), w.get("/Ff"), w.get("/V"), w.get("/DV"), w.get("/AS"))
                           for w in widgets)
        passend = (
            pdf.metadata.title == "Der Notfall-Ordner — Vorsorge-Dossier zum Ausfüllen"
            and len(pdf.pages) == 15
            and all(abs(float(s.mediabox.width) - 595) <= 1
                    and abs(float(s.mediabox.height) - 842) <= 1
                    and s.get_contents().get_data().strip() for s in pdf.pages)
            and set(felder) == {f"f{i:03d}" for i in range(1, 234)}
            and all(w.get("/Subtype") == "/Widget" and w.get("/F") == 4 for w in widgets)
            and {w.get("/T") for w in widgets} == set(felder)
            and belegung == {("/Tx", 0, "", "", None): 211, ("/Tx", 4096, "", "", None): 5,
                             ("/Btn", 0, "/Off", None, "/Off"): 17}
        )
    except Exception:
        raise ValueError("Notfall-Formular nicht lesbar") from None
    if not passend:
        raise ValueError("Leere Vollversion des Notfall-Ordners fehlt")


def hat_produktdatei(paket: zipfile.ZipFile) -> bool:
    """Mindestens eine Datei mit Inhalt ausser den Begleittexten, wie in js/kit-download.js."""
    return any(
        not eintrag.is_dir() and eintrag.file_size > 0
        and Path(eintrag.filename).name.lower() not in {"liesmich.txt", "anleitung.md", "checkliste.md", "readme.md"}
        and paket.read(eintrag).strip()
        for eintrag in paket.infolist()
    )


def pruefe_paketinhalt(archiv: Path | BytesIO, pflichtdateien: tuple[str, ...], spickzettel: Path | None = None) -> None:
    """Das fertige ZIP vor dem Austausch prüfen. Keine internen Pfade ausgeben."""
    with zipfile.ZipFile(archiv) as paket:
        dateien = Counter(e.filename for e in paket.infolist() if not e.is_dir())
        # Keine zusätzlichen, möglicherweise ausgefüllten Kopien mitliefern.
        if "notfall-ordner.pdf" in pflichtdateien and dateien != Counter(pflichtdateien):
            raise ValueError("Notfall-Ordner braucht genau die leere Vollversion und die Anleitung")
        for name in pflichtdateien:
            daten = paket.read(name) if dateien[name] == 1 else b""
            if not daten.strip():
                raise ValueError("Produktdatei fehlt, ist leer oder mehrfach enthalten")
            if name.endswith(".pdf") and not (daten.startswith(b"%PDF-") and daten.rstrip().endswith(b"%%EOF")):
                raise ValueError("Produkt-PDF ist unvollständig")
            if name in KOMPASS_ANLEITUNGEN and daten != (REPO / KOMPASS_ANLEITUNGEN[name]).read_bytes():
                raise ValueError("PDF-Anleitung im Finanz-Kompass falsch zugeordnet")
            if name == "notfall-ordner.pdf":
                pruefe_notfallformular(daten)
        if spickzettel is not None:
            if paket.read(spickzettel.name) != spickzettel.read_bytes():
                raise ValueError("Spickzettel abweichend")
        if not pflichtdateien and not hat_produktdatei(paket):
            raise ValueError("Kuratierte Produktquelle ohne Produktdatei")


def notfall_paket(produkt: dict, lang: str) -> bytes:
    """Nur die leere Vorlage im Speicher bauen. Kein Export nach downloads/packs."""
    if (lang != "de" or produkt.get("slug") != "notfall-ordner" or produkt.get("standalone") is not True
            or produkt.get("bundle") or produkt.get("available", True) is not True):
        raise ValueError("Notfall-Ordner braucht eine deutsche Einzelfreigabe")
    if _curated_dir("notfall-ordner", lang).exists():
        raise ValueError("Manuelle Kopien des Notfall-Ordners vor dem Bau entfernen")
    pdf = BytesIO()
    generator = REPO / "produkt-imperium/generate_notfallordner.py"
    runpy.run_path(str(generator))["bauen"](probe=False, ziel=pdf)
    archiv = BytesIO()
    with zipfile.ZipFile(archiv, "w", compression=zipfile.ZIP_DEFLATED) as paket:
        paket.writestr("notfall-ordner.pdf", pdf.getvalue())
        paket.writestr("LIESMICH.txt", (
            "Der Notfall-Ordner · aban news\n\n"
            "Entpacke das ZIP und öffne die PDF-Datei in einem PDF-Programm mit Formularfunktion.\n"
            "Bewahre das leere Original auf. Speichere deine Einträge in einer privaten Kopie.\n"
            "Öffne die Kopie erneut und prüfe, ob die Einträge erhalten sind. "
            "Du kannst das Formular auch auf A4 ausdrucken.\n"
            "Trage keine PINs oder Passwörter ein. Notiere nur, wo der Zugang hinterlegt ist.\n"
        ))
    pruefe_paketinhalt(archiv, PFLICHTDATEIEN_DE["notfall-ordner"])
    return archiv.getvalue()


def build_single(slug: str, lang: str = "de", *, require_curated: bool | None = None,
                 kit_title: str | None = None) -> Path:
    """Jedes Paket frisch bauen; entfernte Quellen dürfen nicht weiterleben."""
    if require_curated is None:
        catalog = REPO / "data" / ("kit-catalog-en.json" if lang == "en" else "kit-catalog.json")
        products = [k for k in _catalog_rows(catalog) if k["slug"] == slug]
        if len(products) != 1:
            raise ValueError("Produkt nicht eindeutig im Katalog zugeordnet")
        if products[0].get("available", True) is not True:
            raise ValueError("Produktquelle nicht zur Lieferung freigegeben")
        require_curated = bool(products[0].get("standalone"))
        if not require_curated:
            kit_title = branchen_titel(products[0])
    if slug == "notfall-ordner":
        raise ValueError("Notfall-Ordner nur im geschützten Paketbau ausgeben")
    pflicht = PFLICHTDATEIEN_DE.get(slug, ()) if lang == "de" else ()
    if pflicht and not require_curated:
        raise ValueError("Eigenständiges Produkt darf nicht als Branchen-Kit gebaut werden")
    # Auch der manuelle Katalogbau muss bei fehlendem Spickzettel stoppen.
    # Nur eine explizite lokale Probe ohne Katalogtitel darf ohne PDF laufen.
    pdf = None
    if not require_curated and kit_title is not None:
        pdf = REPO / branchen_pdf(slug, lang)
        if not pdf.is_file():
            raise ValueError("Spickzettel fehlt")
        pflicht = (pdf.name, "prompts.md", "checkliste.md", "LIESMICH.txt")
    pack = REPO / "downloads" / "packs" / (lang if lang != "de" else "") / slug
    pack.parent.mkdir(parents=True, exist_ok=True)
    target = Path(str(pack) + ".zip")
    with tempfile.TemporaryDirectory(prefix=".pack-bau-", dir=pack.parent) as tmp:
        stage = Path(tmp) / "neu"
        archive = _build_single(slug, lang, stage, require_curated=require_curated, kit_title=kit_title)
        if require_curated or pflicht:
            pruefe_paketinhalt(archive, pflicht, pdf)
        backup = Path(tmp) / "vorher"
        installed = False
        try:
            if pack.exists():
                pack.replace(backup)
            stage.replace(pack)
            installed = True
            archive.replace(target)
        except Exception:
            if installed:
                shutil.rmtree(pack)
            if backup.exists():
                backup.replace(pack)
            raise
    return target


def _build_single(slug: str, lang: str, pack: Path, *, require_curated: bool,
                  kit_title: str | None) -> Path:
    pack.mkdir(parents=True, exist_ok=True)

    # Premium-Produkte: kuratierte Inhalte 1:1 übernehmen (nicht neu generieren),
    # damit die Qualität über Workflow-Läufe erhalten bleibt.
    curated = _curated_dir(slug, lang)
    if require_curated and not curated.is_dir():
        raise ValueError("Kuratierte Produktquelle fehlt")
    if curated.is_dir():
        for f in sorted(curated.iterdir()):
            if f.is_file():
                shutil.copy(f, pack / f.name)
        # Gesamtpakete: INHALT.json listet Produkte (als Unterordner) und Zusatzdateien (z. B. Excel aus content/etsy/).
        inhalt = curated / "INHALT.json"
        if inhalt.exists():
            import json
            spec = json.loads(inhalt.read_text(encoding="utf-8"))
            (pack / "INHALT.json").unlink(missing_ok=True)
            for ordner, quelle in spec.get("ordner", {}).items():
                ziel = pack / ordner
                if ziel.exists():
                    shutil.rmtree(ziel)
                shutil.copytree(REPO / quelle, ziel)
            for zieldatei, quelle in spec.get("dateien", {}).items():
                (pack / zieldatei).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(REPO / quelle, pack / zieldatei)
        if lang == "de":
            textpaket_abgleichen(pack, slug)
            # Erst nach dem Kopieren des Manifests und nur im temporären Paket.
            if slug in PLAN_QUELLEN:
                apps = {slug: pack}
                if slug == "finanz-kompass":
                    apps.update({
                        "budget-plan": pack / "1 Budget",
                        "schulden-plan": pack / "3 Schulden",
                        "hochzeits-budget": pack / "4 Bonus Hochzeit",
                    })
                for produkt, ordner in apps.items():
                    app = ordner / f"{produkt}.html"
                    if not app.is_file() or not app.read_bytes().strip():
                        raise ValueError(f"{produkt} fehlt in der Produktquelle")
                    html, _ = plan_bauen(REPO / "tools", produkt)
                    app.write_text(html, encoding="utf-8")
                    if produkt == "hochzeits-budget":
                        tabelle = ordner / "Hochzeits-Budget.xlsx"
                        if not zipfile.is_zipfile(tabelle):
                            raise ValueError("Hochzeitsbudget ohne Excel-Vorlage")
                        hochzeit_tabelle(tabelle)
                if slug == "finanz-kompass":
                    budget_tabelle(pack / "1 Budget" / "Budget-Plan-Schweiz.xlsx")
        if not (pack / "LIESMICH.txt").exists():
            (pack / "LIESMICH.txt").write_text(
                f"{label_from_slug(slug)} — aban news\n\n"
                "Inhalt: siehe enthaltene Dateien.\n"
                "Nutzung: privat & geschäftlich erlaubt. Weiterverkauf nicht gestattet.\n"
                "Ergebnisse von KI immer selbst prüfen. © aban news, abannews.com\n",
                encoding="utf-8")
        return Path(shutil.make_archive(str(pack), "zip", str(pack)))
    # Die technische Kennung ist auch bei englischen Kits deutsch.
    prefix = "AI Starter Kit for " if lang == "en" else "KI-Starter-Kit für "
    title = kit_title or prefix + label_from_slug(_base_slug(slug, lang))
    label = title.removeprefix(prefix)
    pdf = REPO / branchen_pdf(slug, lang)
    files = ["prompts.md", "checkliste.md"]
    if pdf.is_file():
        shutil.copy(pdf, pack / pdf.name)
        files.insert(0, pdf.name)
    if lang == "en":
        checklist = CHECKLIST_EN
        readme_body = (f"Contents: {', '.join(files)}.\n"
                       "Use: personal & commercial allowed. Reselling not permitted.\n"
                       "Always check AI results yourself. © aban news, abannews.com\n")
    else:
        checklist = CHECKLIST
        readme_body = (f"Inhalt: {', '.join(files)}.\n"
                       "Nutzung: privat & geschäftlich erlaubt. Weiterverkauf nicht gestattet.\n"
                       "Ergebnisse von KI immer selbst prüfen. © aban news, abannews.com\n")
    (pack / "prompts.md").write_text(gen_prompts(label, lang), encoding="utf-8")
    (pack / "checkliste.md").write_text(checklist, encoding="utf-8")
    (pack / "LIESMICH.txt").write_text(f"{title} — aban news\n\n" + readme_body, encoding="utf-8")
    return Path(shutil.make_archive(str(pack), "zip", str(pack)))


def build_bundle(slug: str, member_slugs: list[str], lang: str = "de") -> Path:
    """Bündelt alle Einzel-Packs (je als Unterordner) in EIN ZIP."""
    if lang == "de" and (slug in PFLICHTDATEIEN_DE or any(m in PFLICHTDATEIEN_DE for m in member_slugs)):
        raise ValueError("Eigenständiges Produkt ist kein Branchen-Bundle oder dessen Mitglied")
    sub = (lang if lang != "de" else "")
    bundle = REPO / "downloads" / "packs" / sub / slug
    # Eine lesbare ZIP mit weniger Produkten wäre trotzdem eine falsche Lieferung.
    # Vor dem Löschen des bisherigen Bundles den vollständigen Satz prüfen.
    if not member_slugs or any(
        not (REPO / "downloads" / "packs" / sub / m).is_dir()
        for m in member_slugs
    ):
        raise ValueError("Bundle unvollständig: Einzelpakete fehlen.")
    if bundle.exists():
        shutil.rmtree(bundle)
    bundle.mkdir(parents=True, exist_ok=True)
    n = 0
    for m in member_slugs:
        src = REPO / "downloads" / "packs" / sub / m
        shutil.copytree(src, bundle / m)
        n += 1
    if lang == "en":
        (bundle / "LIESMICH.txt").write_text(
            "All AI Starter Kits (Bundle) — aban news\n\n"
            f"Contains {n} industry kits, each in its own folder (cheat-sheet PDF, prompts.md, checkliste.md).\n"
            "Use: personal & commercial allowed. Reselling not permitted.\n"
            "Always check AI results yourself. © aban news, abannews.com\n", encoding="utf-8")
    else:
        (bundle / "LIESMICH.txt").write_text(
            "Alle KI-Starter-Kits (Bundle) — aban news\n\n"
            f"Enthält {n} Branchen-Kits, je im eigenen Ordner (Spickzettel-PDF, prompts.md, checkliste.md).\n"
            "Nutzung: privat & geschäftlich erlaubt. Weiterverkauf nicht gestattet.\n"
            "Ergebnisse von KI immer selbst prüfen. © aban news, abannews.com\n", encoding="utf-8")
    return Path(shutil.make_archive(str(bundle), "zip", str(bundle)))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--slugs", default="aerzte,handwerker,steuerberater")
    ap.add_argument("--lang", default="de", choices=["de", "en"])
    ap.add_argument("--catalog", default=None, help="Produktkatalog (sonst sprachabhängig)")
    args = ap.parse_args()
    catalog = Path(args.catalog) if args.catalog else (
        REPO / "data" / ("kit-catalog-en.json" if args.lang == "en" else "kit-catalog.json"))
    # Die gesamte Auswahl vor dem ersten Bau klären. Sonst wird eine unbekannte
    # Kennung als Branche behandelt und ein falsches Paket als fertig gemeldet.
    rows = _catalog_rows(catalog)
    all_slugs = [s.strip() for s in args.slugs.split(",") if s.strip()]
    counts = Counter(k["slug"] for k in rows)
    if any(counts[s] != 1 for s in all_slugs):
        raise ValueError("Produktauswahl nicht eindeutig im Katalog zugeordnet")
    bundles = {k["slug"] for k in rows if k.get("bundle")}
    standalone = {k["slug"] for k in rows if k.get("standalone")}
    gesperrt = {k["slug"] for k in rows if k.get("available", True) is not True}
    for slug in all_slugs:
        if slug in gesperrt:
            print(f"::warning::Paket {slug}: Quelle nicht freigegeben, kein Ersatzbau.")
    all_slugs = [s for s in all_slugs if s not in gesperrt]
    if not all_slugs:
        raise ValueError("Keine freigegebenen Produkte zum Bauen ausgewählt")
    singles = [s for s in all_slugs if s not in bundles]
    # Branchen-Bundle enthält nur die Branchen-Kits, NICHT die eigenständigen Premium-Produkte.
    bundle_members = [s for s in singles if s not in standalone]
    if bundles.intersection(all_slugs):
        # Eine Teilauswahl darf kein vollständiges Sammelpaket überschreiben.
        # Vor dem ersten Bau prüfen, auch wenn noch alte Branchenordner existieren.
        erwartet = Counter(k["slug"] for k in rows if k.get("available", True) is True
                           and not k.get("bundle") and not k.get("standalone"))
        if not erwartet or Counter(bundle_members) != erwartet:
            raise ValueError("Für das Bundle alle freigegebenen Branchen genau einmal auswählen.")
    products = {k["slug"]: k for k in rows}
    sub = (args.lang + "/") if args.lang != "de" else ""
    built = 0
    for slug in singles:
        if slug == "notfall-ordner":
            # Der Shop-Abgleich prüft die Lieferbarkeit vor der Stripe-Zuordnung.
            # Der allgemeine Artefakt-Export darf dabei kein Formular erhalten.
            notfall_paket(products[slug], args.lang)
            print("✓ Notfall-Ordner im Speicher geprüft. Ausgabe nur im geschützten Seitenbau.")
            continue
        title = None if slug in standalone else branchen_titel(products[slug])
        zip_path = build_single(slug, args.lang, require_curated=(slug in standalone), kit_title=title)
        built += 1
        print(f"✓ Paket gebaut: downloads/packs/{sub}{slug}/  →  {zip_path.name}")
    # Bundles ZULETZT (brauchen die fertigen Einzel-Packs). Mitglieder = nur Branchen-Kits.
    for slug in [s for s in all_slugs if s in bundles]:
        zip_path = build_bundle(slug, bundle_members, args.lang)
        built += 1
        print(f"✓ Bundle gebaut: downloads/packs/{sub}{slug}/  →  {zip_path.name} ({len(bundle_members)} Kits)")
    print(f"Fertig: {built} [{args.lang}] Paket(e). Kaufziel und Auslieferung separat prüfen.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
