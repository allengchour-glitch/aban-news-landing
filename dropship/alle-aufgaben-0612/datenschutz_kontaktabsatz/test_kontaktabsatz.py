#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Selbsttest + Mutationsprobe für kontaktabsatz_streichen.py (06.12.2026). Kein Netz, keine echten /tmp-Dateien:
Shopify wird durch einen Attrappen-Laden ersetzt, Dateien entstehen nur in einem Wegwerf-Ordner.

  python3 test_kontaktabsatz.py            # Selbsttest + Mutationsprobe
Mit KS_ECHT=<Pfad zur echten DE-Fassung> (Standard: vorher.html neben diesem Test, falls vorhanden) läuft zusätzlich die Probe am echten Text.
Köder = Texte, bei denen das Werkzeug NICHT schreiben darf (Nummer schon eingesetzt, Anker doppelt, Anker fehlt, alt+neu zugleich)."""
import contextlib
import hashlib
import io
import os
import sys
import tempfile
import types

HIER = os.path.dirname(os.path.abspath(__file__))
QUELLE = os.path.join(HIER, "kontaktabsatz_streichen.py")


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def lade(text):
    m = types.ModuleType("ks")
    m.__file__ = QUELLE
    exec(compile(text, QUELLE, "exec"), m.__dict__)
    return m


KOPF = ('<div>\n<h2>Verantwortliche Stelle</h2>\n<ul>\n<li>Hühnerhubelstrasse 37, 3123 Belp, Schweiz</li>\n<li>Telefon: 000 000 00 00</li>\n</ul>\n'
        '<h2>Kontakt</h2>\n')
DE_ALT = (KOPF + '<p>Sollten Sie Fragen zu unseren Datenschutzverfahren haben, wenden Sie sich bitte telefonisch unter , per E-Mail unter info@luxestyle.ch '
          'oder per Post an LuxeStyle, Hühnerhubelstrasse 37, 3123 belp, Schweiz an uns. Im Sinne der geltenden Datenschutzgesetze sind wir verantwortlich. </p>\n</div>')
DE_NEU = (DE_ALT.replace("bitte telefonisch unter , per E-Mail", "bitte per E-Mail").replace("3123 belp, Schweiz an uns.", "3123 Belp, Schweiz an uns."))
FR_ALT = ('<h2>Contact</h2>\n<p>Si vous avez des questions, veuillez nous contacter par téléphone au , par e-mail à info@luxestyle.ch ou par courrier à '
          'LuxeStyle, Hühnerhubelstrasse 37, 3123 Belp, Suisse. </p>\n</div>')
FR_NEU = FR_ALT.replace("par téléphone au , par e-mail", "par e-mail")


def erwarte_abbruch(m, f, *a):
    try:
        f(*a)
    except m.Abbruch:
        return
    raise AssertionError("Abbruch erwartet, es wurde geschrieben/ersetzt")


# ───────────────────────────── reine Funktionen
def t_positiv(m):
    neu, st = m.anwenden(DE_ALT, m.REGELN["de"])
    assert st == ["neu", "neu"], st
    assert neu == DE_NEU, "Ergebnis weicht vom erwarteten Satz ab"
    assert "Telefon: 000 000 00 00" in neu, "die andere Telefonzeile (Verantwortliche Stelle) darf nicht angefasst werden"
    assert m.pruefe_nachher(DE_ALT, neu, m.REGELN["de"]), "Nachprüfung muss grün sein"
    assert m.rest_pruefsumme(DE_ALT, m.REGELN["de"]) == m.rest_pruefsumme(neu, m.REGELN["de"])
    fr, st = m.anwenden(FR_ALT, m.REGELN["fr"])
    assert st == ["neu"] and fr == FR_NEU and m.pruefe_nachher(FR_ALT, fr, m.REGELN["fr"])


def t_idempotent(m):
    neu, st = m.anwenden(DE_NEU, m.REGELN["de"])
    assert st == ["schon", "schon"] and neu == DE_NEU
    fr, st = m.anwenden(FR_NEU, m.REGELN["fr"])
    assert st == ["schon"] and fr == FR_NEU


def t_koeder_doppelt(m):
    erwarte_abbruch(m, m.anwenden, DE_ALT + DE_ALT, m.REGELN["de"])
    erwarte_abbruch(m, m.anwenden, FR_ALT + FR_ALT, m.REGELN["fr"])


def t_koeder_fehlt(m):
    erwarte_abbruch(m, m.anwenden, "<p>ganz anderer Text</p>", m.REGELN["de"])


def t_koeder_nummer_schon_da(m):
    # Wenn jemand die Nummer eingesetzt hat, darf das Werkzeug den Satz NICHT anfassen (es würde sonst raten)
    mit_nr = DE_ALT.replace("telefonisch unter , per", "telefonisch unter 000 000 00 00, per")
    erwarte_abbruch(m, m.anwenden, mit_nr, m.REGELN["de"])
    erwarte_abbruch(m, m.anwenden, FR_ALT.replace("au , par", "au 000 000 00 00, par"), m.REGELN["fr"])


def t_koeder_alt_und_neu(m):
    erwarte_abbruch(m, m.anwenden, DE_ALT + "wenden Sie sich bitte per E-Mail unter ", m.REGELN["de"])


def t_teilzustand(m):
    nur_tel = DE_ALT.replace("bitte telefonisch unter , per E-Mail", "bitte per E-Mail")
    neu, st = m.anwenden(nur_tel, m.REGELN["de"])
    assert st == ["schon", "neu"] and neu == DE_NEU


def t_nachpruefung_schlaegt_aus(m):
    r = m.REGELN["de"]
    assert m.pruefe_nachher(DE_ALT, DE_NEU, r)
    assert not m.pruefe_nachher(DE_ALT, DE_NEU.replace("Datenschutzverfahren", "Datenschutzverfahrem"), r), "Zeichentausch ausserhalb der Regeln übersehen"
    assert not m.pruefe_nachher(DE_ALT, DE_NEU + " ", r), "angehängtes Leerzeichen übersehen"
    assert not m.pruefe_nachher(DE_ALT, DE_NEU.replace("3123 Belp, Schweiz an uns.", "3123 BELP, Schweiz an uns."), r), "falsche Schreibweise übersehen"
    assert not m.pruefe_nachher(DE_ALT, DE_ALT, r), "unveränderter Text darf nicht als «fertig» gelten"
    assert not m.pruefe_nachher(DE_ALT, DE_NEU.replace("Telefon: 000 000 00 00", "Telefon: 111 111 11 11"), r), "geänderte andere Telefonzeile übersehen"


def t_befund(m):
    assert m.befund(DE_ALT, FR_ALT) == ["DE: leere Angabe «unter ,»", "DE: Ort klein («3123 belp»)", "FR: leere Angabe «au ,»"], "alter Text muss alle drei Funde melden"
    assert m.befund(DE_NEU, FR_NEU) == [], "behobener Text darf nichts melden"
    ok_listen = KOPF + "<p>Wir geben Name, Lieferadresse, Telefonnummer, bestellte Artikel weiter. Kontakt unter dem Titel, siehe oben. Belp.</p>"
    assert m.befund(ok_listen, "<p>Nous livrons au Liechtenstein, en Suisse.</p>") == [], "Köder: harmlose Kommas dürfen nicht anschlagen"
    assert m.befund(None, None) == [], "fehlende Übersetzung ist kein Fund"


def t_echt(m):
    pfad = os.environ.get("KS_ECHT") or os.path.join(HIER, "vorher.html")
    if not os.path.exists(pfad):
        return
    echt = open(pfad, encoding="utf-8", newline="").read()
    neu, st = m.anwenden(echt, m.REGELN["de"])
    erwartet = echt.replace("bitte telefonisch unter , per E-Mail", "bitte per E-Mail").replace("3123 belp, Schweiz an uns.", "3123 Belp, Schweiz an uns.")
    assert st == ["neu", "neu"] and neu == erwartet and m.pruefe_nachher(echt, neu, m.REGELN["de"])
    assert len(neu) == len(echt) - len("telefonisch unter , ")


# ───────────────────────────── Schreibweg gegen Attrappen-Laden
class Laden:
    def __init__(self, de, fr=None, normal=None, dazwischen=False, fehler=False, normal_fr=None, dazwischen_fr=False):
        self.de, self.fr, self.normal, self.dazwischen, self.fehler = de, fr, normal, dazwischen, fehler
        self.normal_fr, self.dazwischen_fr = normal_fr, dazwischen_fr
        self.liest, self.schreibt, self.schreibt_fr = 0, [], []

    def lesen(self):
        self.liest += 1
        de = self.de + "<!--fremd-->" if (self.dazwischen and self.liest >= 2) else self.de
        fr = self.fr + "<!--fremd-->" if (self.dazwischen_fr and self.fr is not None and self.liest >= 2) else self.fr
        return {"city": "belp", "id": "gid://shopify/ShopPolicy/1", "de": de, "updatedAt": "t", "digest": sha(de), "quelle_gleich": True,
                "fr": fr, "fr_outdated": False, "andere": {}}

    def gql(self):
        def f(q, v=None):
            if "shopPolicyUpdate" in q:
                body = v["p"]["body"]
                self.schreibt.append(body)
                if self.fehler:
                    return {"shopPolicyUpdate": {"shopPolicy": None, "userErrors": [{"field": ["body"], "code": "X", "message": "kaputt"}]}}
                self.de = self.normal(body) if self.normal else body
                return {"shopPolicyUpdate": {"shopPolicy": {}, "userErrors": []}}
            if "translationsRegister" in q:
                wert = v["t"][0]["value"]
                self.schreibt_fr.append(wert)
                self.fr = self.normal_fr(wert) if self.normal_fr else wert
                return {"translationsRegister": {"translations": [], "userErrors": []}}
            raise AssertionError("unerwartete Anfrage " + q[:40])
        return f


@contextlib.contextmanager
def umgebung(m, laden):
    """Netz und Dateiort des Werkzeugs durch Attrappe + Wegwerf-Ordner ersetzen."""
    with tempfile.TemporaryDirectory() as td:
        m.HIER = td
        m.lesen = laden.lesen
        m._gql = laden.gql
        yield td


def schritt(m, laden, scharf=True, erwarte=None):
    """Führt schritt_de gegen den Attrappen-Laden aus; Dateien nur im Wegwerf-Ordner. -> (Ausnahme|None, Ordnerinhalt)"""
    with umgebung(m, laden) as td:
        try:
            m.schritt_de(laden.lesen(), scharf, erwarte)
            ex = None
        except m.Abbruch as e:
            ex = e
        return ex, sorted(os.listdir(td))


def s_glatt(m):
    l = Laden(DE_ALT)
    ex, dateien = schritt(m, l)
    assert ex is None and l.de == DE_NEU and len(l.schreibt) == 1, (ex, len(l.schreibt))
    assert "vorher.html" in dateien and "nachher.meta.json" in dateien, dateien


def s_trocken(m):
    l = Laden(DE_ALT)
    ex, dateien = schritt(m, l, scharf=False)
    assert ex is None and l.schreibt == [] and dateien == [] and l.de == DE_ALT, (l.schreibt, dateien)


def s_normalisierung_zurueck(m):
    # Shopify würde beim Speichern etwas Fremdes verändern (hier: «Schweiz» -> «Suisse») -> Sicherung muss zurück
    l = Laden(DE_ALT, normal=lambda b: b.replace("Datenschutzverfahren", "Datenschutzverfahren!"))
    ex, _ = schritt(m, l)
    assert ex is not None and "zurückgespielt" in str(ex), ex
    assert len(l.schreibt) == 2 and l.schreibt[1] == DE_ALT, "die Sicherung muss als zweite Schreibung ankommen"


def s_fremdschreiber(m):
    l = Laden(DE_ALT, dazwischen=True)
    ex, _ = schritt(m, l)
    assert ex is not None and l.schreibt == [], "bei geändertem Text darf NICHTS geschrieben werden"


def s_erwarte_sha(m):
    l = Laden(DE_ALT)
    ex, _ = schritt(m, l, erwarte="0" * 64)
    assert ex is not None and l.schreibt == []


def s_user_errors(m):
    l = Laden(DE_ALT, fehler=True)
    ex, _ = schritt(m, l)
    assert ex is not None and len(l.schreibt) == 1 and l.de == DE_ALT


def s_schon_erledigt(m):
    l = Laden(DE_NEU)
    ex, _ = schritt(m, l)
    assert ex is None and l.schreibt == []


def f_glatt(m):
    l = Laden(DE_NEU, fr=FR_ALT)
    with umgebung(m, l) as td:
        m.schritt_fr(l.lesen(), True, None)
        assert l.fr == FR_NEU and len(l.schreibt_fr) == 1 and "vorher.fr.html" in os.listdir(td)
    assert l.schreibt == [], "der FR-Schritt darf die deutsche Richtlinie nicht anfassen"


def f_fremdschreiber(m):
    l = Laden(DE_NEU, fr=FR_ALT, dazwischen_fr=True)
    with umgebung(m, l):
        erwarte_abbruch(m, m.schritt_fr, l.lesen(), True, None)
    assert l.schreibt_fr == []


def f_normalisierung_zurueck(m):
    l = Laden(DE_NEU, fr=FR_ALT, normal_fr=lambda b: b.replace("Contact", "Kontakt"))
    with umgebung(m, l):
        erwarte_abbruch(m, m.schritt_fr, l.lesen(), True, None)
    assert len(l.schreibt_fr) == 2 and l.schreibt_fr[1] == FR_ALT, "Sicherung muss als zweite Schreibung ankommen"


def f_trocken(m):
    l = Laden(DE_NEU, fr=FR_ALT)
    with umgebung(m, l) as td:
        m.schritt_fr(l.lesen(), False, None)
        assert l.schreibt_fr == [] and os.listdir(td) == []


def z_zurueck_glatt(m):
    l = Laden(DE_ALT)
    with umgebung(m, l):
        m.schritt_de(l.lesen(), True, None)
        assert l.de == DE_NEU
        m.zurueck(False)
        assert l.de == DE_ALT, "der Rückweg muss die Sicherung zurückspielen"


def z_zurueck_fremd(m):
    l = Laden(DE_ALT)
    with umgebung(m, l):
        m.schritt_de(l.lesen(), True, None)
        l.de = DE_NEU + "<!--fremd-->"  # jemand anderes hat nach uns geschrieben
        erwarte_abbruch(m, m.zurueck, False)
    assert l.de.endswith("<!--fremd-->") and len(l.schreibt) == 1, "fremder Stand darf nicht überschrieben werden"


TESTS = [t_positiv, t_idempotent, t_koeder_doppelt, t_koeder_fehlt, t_koeder_nummer_schon_da, t_koeder_alt_und_neu, t_teilzustand,
         t_nachpruefung_schlaegt_aus, t_befund, t_echt, s_glatt, s_trocken, s_normalisierung_zurueck, s_fremdschreiber, s_erwarte_sha, s_user_errors, s_schon_erledigt,
         f_glatt, f_fremdschreiber, f_normalisierung_zurueck, f_trocken, z_zurueck_glatt, z_zurueck_fremd]

# (Name, alter Quelltext, neuer Quelltext) — jede Mutante entfernt EINE Schutzbedingung; mindestens ein Test muss ausschlagen
MUTANTEN = [
    ("M1 Anker darf mehrfach vorkommen", "if n_alt == 1 and n_neu == 0:", "if n_alt >= 1 and n_neu == 0:"),
    ("M2 alt und neu zugleich erlaubt", "if n_alt == 1 and n_neu == 0:", "if n_alt == 1:"),
    ("M3 fehlender Anker gilt als erledigt", "elif n_alt == 0 and n_neu == 1:", "elif n_alt == 0:"),
    ("M4 Rest-Nachprüfung immer wahr", "    return rest_pruefsumme(vorher, regeln) == rest_pruefsumme(nachher, regeln)", "    return True"),
    ("M5 neue Fassung wird nicht mitmarkiert", ".replace(alt, marke).replace(nach, marke)", ".replace(alt, marke)"),
    ("M6 falscher Ersatztext", "neu = neu.replace(alt, nach, 1)", "neu = neu.replace(alt, nach + 'x', 1)"),
    ("M7 Fremdschreiber-Kontrolle weg", 'if frisch["de"] != z["de"]:', "if False:"),
    ("M8 Rücklese-Abweichung ohne Folge", "if not (ok_exakt or ok_regel):", "if False:"),
    ("M9 Sicherung wird nicht zurückgespielt", '_gql()(M_POL, {"p": {"type": TYP, "body": z["de"]}})\n        raise Abbruch("DE: Rücklesen weicht ab',
     'pass\n        raise Abbruch("DE: Rücklesen weicht ab'),
    ("M10 Trockenlauf schreibt trotzdem", "    if not scharf:\n        print(\"DE: TROCKEN", "    if False:\n        print(\"DE: TROCKEN"),
    ("M11 erwartete Prüfsumme wird ignoriert", "if erwarte_sha and sha(z[\"de\"]) != erwarte_sha:", "if False:"),
    ("M13 FR: Fremdschreiber-Kontrolle weg", 'if frisch["fr"] != z["fr"]:', "if False:"),
    ("M14 FR: Rücklese-Abweichung ohne Folge", "    if not ok:\n        print(\"FR: ABWEICHUNG", "    if False:\n        print(\"FR: ABWEICHUNG"),
    ("M15 FR: Trockenlauf schreibt trotzdem", "    if not scharf:\n        print(\"FR: TROCKEN", "    if False:\n        print(\"FR: TROCKEN"),
    ("M16 Rückweg überschreibt fremden Stand", "if sha(z[\"de\"]) != erwartet:", "if False:"),
    ("M17 Befund übersieht klein geschriebenes «belp»", 'r"3123 belp"', 'r"3123 belpX"'),
    ("M18 Befund übersieht leere FR-Angabe", 'r"\\bau\\s*,"', 'r"\\bauX\\s*,"'),
    ("M12 userErrors werden ignoriert", "if r[\"userErrors\"]:\n        raise Abbruch(f\"DE: userErrors", "if False:\n        raise Abbruch(f\"DE: userErrors"),
]


def lauf(m):
    schlecht = []
    for t in TESTS:
        try:
            with contextlib.redirect_stdout(io.StringIO()):  # das Werkzeug druckt; im Test nur das Ergebnis zeigen
                t(m)
        except Exception as e:  # noqa: BLE001
            schlecht.append(f"{t.__name__}: {type(e).__name__}: {str(e)[:120]}")
    return schlecht


def main():
    quelle = open(QUELLE, encoding="utf-8").read()
    ok = True
    schlecht = lauf(lade(quelle))
    print(f"Selbsttest: {len(TESTS) - len(schlecht)}/{len(TESTS)} grün" + ("" if not schlecht else " — " + "; ".join(schlecht)))
    ok &= not schlecht
    tot = 0
    for name, alt, neu in MUTANTEN:
        n = quelle.count(alt)
        if n != 1:
            print(f"  {name}: Quelltextstelle {n}x gefunden (muss genau 1x) — Mutationsprobe selbst kaputt")
            ok = False
            continue
        s = lauf(lade(quelle.replace(alt, neu)))
        print(f"  {name}: {'ERKANNT (' + str(len(s)) + ' Test(s) schlagen aus)' if s else 'ÜBERLEBT — Lücke im Selbsttest!'}")
        tot += 1 if s else 0
        ok &= bool(s)
    print(f"Mutationsprobe: {tot}/{len(MUTANTEN)} erkannt")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
