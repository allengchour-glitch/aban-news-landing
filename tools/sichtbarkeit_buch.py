"""Beide Buchausgaben privat bauen und mit der echten Downloadfunktion offline prüfen.

python3 -I -B tools/sichtbarkeit_buch.py
Ohne --ausgabe bleibt nach der Prüfung keine Ausgabedatei zurück.
"""
import argparse
from contextlib import redirect_stdout
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_STORED

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SLUG = "ki-sichtbarkeit-buch"


def schreibe_epub(generator, sprache, buch, ziel, kennung, stand):
    # Der öffentliche Generator setzt für alle Bücher dieselbe Reihenkennung.
    # Nur seine private Zwischenkopie anpassen und die Dateireihenfolge erhalten.
    with redirect_stdout(None):
        generator.build_epub(sprache, buch)
    suffix = "" if sprache == "de" else "-en"
    quelle = Path(generator.OUT_DIR) / f"anti-hype-ebook{suffix}.epub"
    with ZipFile(quelle) as vorlage, ZipFile(ziel, "x") as ausgabe:
        for eintrag in vorlage.infolist():
            inhalt = vorlage.read(eintrag)
            if eintrag.filename == "OEBPS/content.opf":
                ET.register_namespace("", "http://www.idpf.org/2007/opf")
                ET.register_namespace("dc", "http://purl.org/dc/elements/1.1/")
                opf = ET.fromstring(inhalt)
                alt = opf.find(".//{*}identifier[@id='BookID']")
                datum = opf.find(".//{*}meta[@property='dcterms:modified']")
                if alt is None or alt.text != f"urn:abannews:anti-hype:{sprache}" or datum is None:
                    raise ValueError("Unbekannte Buchvorlage")
                alt.text, datum.text = kennung, stand
                inhalt = ET.tostring(opf, encoding="utf-8", xml_declaration=True)
            ausgabe.writestr(eintrag, inhalt)


def pruefe_epub(pfad, sprache, kennung, buch):
    with ZipFile(pfad) as z:
        typ = z.infolist()[0]
        if (typ.filename != "mimetype" or typ.compress_type != ZIP_STORED
                or z.read(typ) != b"application/epub+zip" or z.testzip()):
            raise ValueError("Ungültiges EPUB-Archiv")
        container = ET.fromstring(z.read("META-INF/container.xml"))
        if [f.get("full-path") for f in container.findall(".//{*}rootfile")] != ["OEBPS/content.opf"]:
            raise ValueError("Buchverzeichnis fehlt")
        opf = ET.fromstring(z.read("OEBPS/content.opf"))
        if (opf.findtext(".//{*}identifier") != kennung
                or opf.findtext(".//{*}language") != sprache
                or opf.findtext(".//{*}title") != buch["title"] + " — " + buch["subtitle"]):
            raise ValueError("Falsche Buchausgabe")
        dateien = {i.get("id"): i.get("href") for i in opf.findall(".//{*}item")}
        if any("OEBPS/" + name not in z.namelist() for name in dateien.values()):
            raise ValueError("Im EPUB fehlt eine angegebene Datei")
        cover = ET.fromstring(z.read("OEBPS/cover.xhtml"))
        if cover.findtext(".//{*}title") != buch["title"]:
            raise ValueError("Titelblatt gehört zu einer anderen Ausgabe")
        folge = [dateien[i.get("idref")] for i in opf.findall(".//{*}itemref")]
        nav = ET.fromstring(z.read("OEBPS/nav.xhtml"))
        kapitel = [a.get("href") for a in nav.findall(".//{*}a")]
        if (len(set(kapitel)) != len(buch["chapters"]) or len(kapitel) != len(buch["chapters"])
                or folge != ["cover.xhtml", *kapitel]):
            raise ValueError("Unvollständiges Inhaltsverzeichnis")
        for name, quelle in zip(kapitel, buch["chapters"], strict=True):
            seite = ET.fromstring(z.read("OEBPS/" + name))
            if seite.findtext(".//{*}h2") != quelle["title"] or len(seite.find("{*}body")) < 2:
                raise ValueError("Falsches oder leeres Kapitel")


def bauen(tmp):
    # Die bestehenden Generatoren schreiben relativ zu ihrer eigenen Datei.
    # Auch ihre Zwischenprodukte dürfen niemals im Website-Verzeichnis landen.
    for name in ("generate_ebook.py", "ebook_diagrams.py", "generate_sichtbarkeit_buch.py"):
        shutil.copyfile(ROOT / name, tmp / name)
    sys.path.insert(0, str(tmp))
    try:
        import generate_ebook as epub
        import generate_sichtbarkeit_buch as quelle
    finally:
        sys.path.pop(0)
    if any(Path(mod.OUT_DIR).resolve() != tmp / "downloads" for mod in (epub, quelle)):
        raise ValueError("Falsches Bauverzeichnis")
    paket = tmp / "content/packs/de" / SLUG
    paket.mkdir(parents=True)
    stand = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for sprache, buch, name in (("de", quelle.book_de(), SLUG), ("en", quelle.book_en(), SLUG + "-en")):
        if len(buch["chapters"]) != 14:
            raise ValueError("Kapitelzahl weicht von der Buchseite ab")
        quelle.build_lang(sprache, buch, sample=False)
        pdf = tmp / "downloads" / (name + ".pdf")
        pruefung = PdfReader(pdf, strict=True)
        if (pruefung.metadata.title != buch["title"] + " — " + buch["subtitle"]
                or len(pruefung.pages) < len(buch["chapters"]) + 2):
            raise ValueError("Vollständige PDF-Ausgabe fehlt")
        shutil.copyfile(pdf, paket / pdf.name)
        ziel = paket / (name + ".epub")
        kennung = f"urn:abannews:{SLUG}:{sprache}"
        schreibe_epub(epub, sprache, buch, ziel, kennung, stand)
        pruefe_epub(ziel, sprache, kennung, buch)
    return paket


def lieferung(tmp, paket):
    # Nur der private Testkatalog kennt das Buch. Keine echten Stripe-Zugangsdaten.
    (tmp / "automation").mkdir()
    for name in ("build_product_pack.py", "build_kit_zips.py"):
        shutil.copyfile(ROOT / "automation" / name, tmp / "automation" / name)
    (tmp / "data").mkdir()
    (tmp / "data/kit-catalog.json").write_text(json.dumps([{"slug": SLUG, "standalone": True}]))
    (tmp / "data/kit-catalog-en.json").write_text("[]")
    subprocess.run([sys.executable, "-I", "-B", "automation/build_kit_zips.py"], cwd=tmp,
                   env={"PATH": os.defpath, "DOWNLOAD_SALT": "nur-lokaler-test"}, check=True, timeout=30)
    archiv, = (tmp / "downloads/kits").iterdir()
    with ZipFile(archiv) as z:
        dateien = {SLUG + suffix + endung for suffix in ("", "-en") for endung in (".pdf", ".epub")}
        if sorted(z.namelist()) != sorted(dateien | {"LIESMICH.txt"}):
            raise ValueError("Lieferumfang stimmt nicht")
        if any(z.read(f) != (paket / f).read_bytes() for f in dateien):
            raise ValueError("Datei im Lieferpaket weicht ab")
    subprocess.run([shutil.which("node") or "node", ROOT / "tools/pruefe_kit_freigabe.mjs", SLUG],
                   cwd=tmp, env={"PATH": os.defpath}, check=True, timeout=15)
    return archiv


def privat(ordner):
    if any(p == ROOT or (p / ".git").is_file() or (p / ".git/HEAD").is_file()
           for p in (ordner, *ordner.parents)):
        raise ValueError("Buchausgaben nur außerhalb von Git-Arbeitsverzeichnissen bauen")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ausgabe", type=Path, help="Privater Zielordner außerhalb des Repositorys")
    ziel = parser.parse_args().ausgabe
    if ziel:
        ziel = ziel.resolve(strict=True)
        privat(ziel)
        if not ziel.is_dir() or ziel.stat().st_mode & 0o077:
            parser.error("Eigener privater Ordner ohne Gruppen- und Fremdzugriff erforderlich")
    privat(Path(tempfile.gettempdir()).resolve())
    with tempfile.TemporaryDirectory() as ordner:
        tmp = Path(ordner).resolve()
        archiv = lieferung(tmp, bauen(tmp))
        if ziel:
            # Erst nach erfolgreicher Prüfung sichtbar machen. Bestehende Ausgaben nie überschreiben.
            with tempfile.TemporaryDirectory(dir=ziel) as stage:
                datei = Path(stage) / (SLUG + ".zip")
                shutil.copyfile(archiv, datei)
                datei.chmod(0o600)
                os.link(datei, ziel / datei.name)
        print("PDF und EPUB in beiden Sprachen geprüft. Kein Upload und keine echte Zahlung.")


if __name__ == "__main__":
    main()
