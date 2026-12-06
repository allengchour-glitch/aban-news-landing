#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kontaktabsatz_streichen.py — Datenschutzerklärung, Abschnitt «Kontakt»: leere Telefonangabe streichen, «belp» -> «Belp» (06.12.2026).

ANLASS (Punkt «datenschutz_kontaktabsatz», Inventar 06.12.): der Kontaktsatz lautet «wenden Sie sich bitte telefonisch unter , per E-Mail …
3123 belp, Schweiz» — die Nummer fehlt (Shopify-Platzhalter), der Ort steht klein. Gemessen 06.12. 23:12 UTC (Admin-API, PRIVACY_POLICY 24'297 Zeichen).
ENTSCHEID (Hauptsitzung): STREICH-VARIANTE — keine Telefonnummer einsetzen (offene Betreiber-Frage, Karte telefonnummer_widerspruch); sonst kein Text anfassen.

Was das Werkzeug tut (alles andere bleibt byte-gleich — Prüfsumme des Restes vorher/nachher):
  de: «bitte telefonisch unter , per E-Mail unter» -> «bitte per E-Mail unter»   und   «3123 belp, Schweiz an uns.» -> «3123 Belp, Schweiz an uns.»
  fr: «veuillez nous contacter par téléphone au , par e-mail à» -> «veuillez nous contacter par e-mail à»   (veröffentlichte Übersetzung desselben Satzes;
      sie hängt am Digest der deutschen Fassung und wird deshalb mit dem neuen Digest neu registriert)
Jede «alt»-Zeichenfolge muss GENAU EINMAL vorkommen, sonst Abbruch (nichts geschrieben). Schon erledigt = Ausgang 0 ohne Schreiben (idempotent).

  python3 kontaktabsatz_streichen.py                 # Trockenlauf: zeigt Änderung + Prüfsummen, schreibt NICHTS
  python3 kontaktabsatz_streichen.py --scharf [--erwarte-sha <sha256 der DE-Fassung>] [--fr]
  python3 kontaktabsatz_streichen.py --zurueck [--fr] # Sicherung zurückspielen, nur wenn der Live-Text noch der geschriebene ist (Prüfsumme)
  python3 kontaktabsatz_streichen.py --pruefen       # nur lesen, EINE Zeile «DATENSCHUTZ-KONTAKT: …» (Wächter; Exit 0 immer, bei Fehler «unklar»)

Schreiben: Shopify-GraphQL shopPolicyUpdate (DE, Scope write_legal_policies) bzw. translationsRegister (FR); gql aus automation/kaufwille_zeile.py
(Eimer-Etikette nach jeder Antwort). Sicherung: vorher.html / vorher.fr.html / vorher.meta.json (live gelesen, byte-genau, ohne Secrets).
"""
import difflib
import hashlib
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
AUTOMATION = os.path.normpath(os.path.join(HIER, "..", "..", "..", "automation"))
TYP = "PRIVACY_POLICY"

REGELN = {
    "de": [
        ("wenden Sie sich bitte telefonisch unter , per E-Mail unter ", "wenden Sie sich bitte per E-Mail unter "),
        ("3123 belp, Schweiz an uns.", "3123 Belp, Schweiz an uns."),
    ],
    "fr": [
        ("veuillez nous contacter par téléphone au , par e-mail à ", "veuillez nous contacter par e-mail à "),
    ],
}


class Abbruch(Exception):
    """Der Text ist nicht so, wie das Werkzeug ihn erwartet — nichts schreiben."""


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def anwenden(body, regeln):
    """-> (neu, stati). Je Regel: 'neu' (alt kommt genau einmal vor und die neue Fassung nicht), 'schon' (nur die neue Fassung, genau einmal).
    Alles andere (fehlt, doppelt, beide da) -> Abbruch."""
    neu = body
    stati = []
    for alt, nach in regeln:
        n_alt, n_neu = body.count(alt), body.count(nach)
        if n_alt == 1 and n_neu == 0:
            neu = neu.replace(alt, nach, 1)
            stati.append("neu")
        elif n_alt == 0 and n_neu == 1:
            stati.append("schon")
        else:
            raise Abbruch(f"Anker nicht eindeutig (alt {n_alt}x, neu {n_neu}x): {alt[:48]!r}")
    return neu, stati


def rest_pruefsumme(body, regeln):
    """SHA-256 des Textes OHNE die geregelten Stellen (alt und neu werden gleich markiert): vorher == nachher heisst «ausserhalb der Regeln nichts verändert»."""
    b = body
    for i, (alt, nach) in enumerate(regeln):
        marke = f"\x00R{i}\x00"
        b = b.replace(alt, marke).replace(nach, marke)
    return sha(b)


def pruefe_nachher(vorher, nachher, regeln):
    """True, wenn nachher genau die Regeln trägt (neu je 1x, alt 0x), der Rest dieselbe Prüfsumme hat und die Längenänderung stimmt."""
    delta = sum(len(nach) - len(alt) for alt, nach in regeln)
    for alt, nach in regeln:
        if nachher.count(alt) != 0 or nachher.count(nach) != 1:
            return False
    if len(nachher) - len(vorher) != delta:
        return False
    return rest_pruefsumme(vorher, regeln) == rest_pruefsumme(nachher, regeln)


BEFUND_MUSTER = [
    ("de", re.compile(r"unter\s*,"), "DE: leere Angabe «unter ,»"),
    ("de", re.compile(r"3123 belp"), "DE: Ort klein («3123 belp»)"),
    ("fr", re.compile(r"\bau\s*,"), "FR: leere Angabe «au ,»"),
]


def befund(de, fr):
    """Reine Funktion, nur Lesen: Liste der Probleme im Kontaktsatz (leer = in Ordnung)."""
    texte = {"de": de or "", "fr": fr or ""}
    return [text for sprache, muster, text in BEFUND_MUSTER if muster.search(texte[sprache])]


# ───────────────────────────── Shopify (nur hier Netz)
def _gql():
    sys.path.insert(0, AUTOMATION)
    from kaufwille_zeile import gql  # Eimer-Etikette steckt im gemeinsamen Helfer
    return gql


Q_LESEN = "{ shop { billingAddress { city zip } shopPolicies { id type updatedAt body } } }"
Q_UEBERS = ('query($id:ID!){ translatableResource(resourceId:$id){ translatableContent{ key value digest locale } '
            'fr: translations(locale:"fr"){ key value outdated updatedAt } } }')
M_POL = ("mutation($p:ShopPolicyInput!){ shopPolicyUpdate(shopPolicy:$p){ shopPolicy{ id type updatedAt body } "
         "userErrors{ field code message } } }")
M_TR = ("mutation($id:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$id, translations:$t){ "
        "translations{ key locale outdated value } userErrors{ field code message } } }")


def lesen():
    g = _gql()
    sh = g(Q_LESEN)["shop"]
    pol = {p["type"]: p for p in sh["shopPolicies"]}
    p = pol[TYP]
    t = g(Q_UEBERS, {"id": p["id"]})["translatableResource"]
    tc = [c for c in t["translatableContent"] if c["key"] == "body"][0]
    fr = [x for x in t["fr"] if x["key"] == "body"]
    return {"city": (sh["billingAddress"] or {}).get("city"), "id": p["id"], "de": p["body"], "updatedAt": p["updatedAt"],
            "digest": tc["digest"], "quelle_gleich": tc["value"] == p["body"],
            "fr": fr[0]["value"] if fr else None, "fr_outdated": fr[0]["outdated"] if fr else None,
            "andere": {k: sha(v["body"] or "") for k, v in pol.items() if k != TYP}}


def _schreibe(pfad, text):
    with open(pfad, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    with open(pfad, encoding="utf-8", newline="") as f:
        if f.read() != text:
            raise Abbruch(f"Sicherung {pfad} nicht byte-gleich zurückgelesen")


def sichere_datei(name, inhalt):
    """Sicherung einer Datei, byte-genau, mit Rücklese-Kontrolle. Überschreibt NIE eine vorhandene Sicherung mit anderem Inhalt."""
    pfad = os.path.join(HIER, name)
    if os.path.exists(pfad):
        with open(pfad, encoding="utf-8", newline="") as f:
            if f.read() != inhalt:
                raise Abbruch(f"{name} existiert schon mit anderem Inhalt — der Live-Text hat sich seit der ersten Sicherung geändert")
    else:
        _schreibe(pfad, inhalt)


def sichern(z):
    """Vor dem ersten Schreiben: DE + FR + Metadaten (nur einmal; die erste Sicherung ist die massgebliche)."""
    sichere_datei("vorher.html", z["de"])
    if z["fr"] is not None:
        sichere_datei("vorher.fr.html", z["fr"])
    meta_pfad = os.path.join(HIER, "vorher.meta.json")
    if not os.path.exists(meta_pfad):
        meta = {"gelesen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "policy_id": z["id"], "policy_updatedAt": z["updatedAt"],
                "sha256_de": sha(z["de"]), "zeichen_de": len(z["de"]), "digest_de": z["digest"],
                "sha256_fr": sha(z["fr"]) if z["fr"] is not None else None, "fr_outdated": z["fr_outdated"],
                "andere_policies_sha256": z["andere"], "billing_city": z["city"]}
        _schreibe(meta_pfad, json.dumps(meta, indent=1, ensure_ascii=False) + "\n")


def diff_text(vorher, nachher):
    a, b = vorher.splitlines(), nachher.splitlines()
    return "\n".join(difflib.unified_diff(a, b, "vorher", "nachher", lineterm="", n=0))


def schritt_de(z, scharf, erwarte_sha):
    if erwarte_sha and sha(z["de"]) != erwarte_sha:
        raise Abbruch(f"DE-Fassung hat sha {sha(z['de'])[:12]}…, erwartet {erwarte_sha[:12]}… — jemand hat den Text geändert; neu prüfen")
    neu, stati = anwenden(z["de"], REGELN["de"])
    print(f"DE: Regeln {stati} · {len(z['de'])} -> {len(neu)} Zeichen · Rest-Prüfsumme vorher {rest_pruefsumme(z['de'], REGELN['de'])[:12]}…, nachher {rest_pruefsumme(neu, REGELN['de'])[:12]}…")
    if all(s == "schon" for s in stati):
        print("DE: schon erledigt — nichts zu schreiben")
        return None
    if not pruefe_nachher(z["de"], neu, REGELN["de"]):
        raise Abbruch("DE: eigene Vorprüfung (Rest unverändert, Längenänderung) schlägt fehl — nichts geschrieben")
    print(diff_text(z["de"], neu).replace("\n", "\n    ")[:3000])
    if not scharf:
        print("DE: TROCKEN — --scharf schreibt")
        return None
    sichern(z)
    frisch = lesen()  # unmittelbar vor dem Schreiben noch einmal: hat jemand dazwischen geschrieben?
    if frisch["de"] != z["de"]:
        raise Abbruch("DE: Text hat sich zwischen Lesen und Schreiben geändert — nichts geschrieben")
    r = _gql()(M_POL, {"p": {"type": TYP, "body": neu}})["shopPolicyUpdate"]
    if r["userErrors"]:
        raise Abbruch(f"DE: userErrors {r['userErrors']}")
    nach = lesen()
    ok_exakt = nach["de"] == neu
    ok_regel = pruefe_nachher(z["de"], nach["de"], REGELN["de"])
    print(f"DE: geschrieben · Rücklesen byte-gleich zum Plan: {ok_exakt} · Regel-Prüfung (Rest unverändert): {ok_regel} · sha nachher {sha(nach['de'])[:16]}…")
    if not (ok_exakt or ok_regel):
        print("DE: ABWEICHUNG nach dem Schreiben — Sicherung wird zurückgespielt")
        _gql()(M_POL, {"p": {"type": TYP, "body": z["de"]}})
        raise Abbruch("DE: Rücklesen weicht ab; Sicherung zurückgespielt")
    _schreibe(os.path.join(HIER, "nachher.meta.json"), json.dumps(
        {"geschrieben_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "sha256_de": sha(nach["de"]), "zeichen_de": len(nach["de"]),
         "rest_pruefsumme_gleich": ok_regel, "byte_gleich_zum_plan": ok_exakt}, indent=1) + "\n")
    with open(os.path.join(HIER, "aenderung.diff"), "w", encoding="utf-8", newline="") as f:
        f.write(diff_text(z["de"], nach["de"]) + "\n")
    return nach


def schritt_fr(z, scharf, erwarte_sha_fr):
    if z["fr"] is None:
        print("FR: keine Übersetzung vorhanden — nichts zu tun")
        return None
    if erwarte_sha_fr and sha(z["fr"]) != erwarte_sha_fr:
        raise Abbruch(f"FR-Fassung hat sha {sha(z['fr'])[:12]}…, erwartet {erwarte_sha_fr[:12]}…")
    neu, stati = anwenden(z["fr"], REGELN["fr"])
    print(f"FR: Regeln {stati} · {len(z['fr'])} -> {len(neu)} Zeichen · outdated vorher {z['fr_outdated']}")
    if all(s == "schon" for s in stati):
        print("FR: schon erledigt")
        return None
    if not pruefe_nachher(z["fr"], neu, REGELN["fr"]):
        raise Abbruch("FR: eigene Vorprüfung schlägt fehl — nichts geschrieben")
    print("   ", diff_text(z["fr"], neu).replace("\n", "\n    ")[:1500])
    if not scharf:
        print("FR: TROCKEN — --scharf --fr schreibt")
        return None
    sichere_datei("vorher.fr.html", z["fr"])
    frisch = lesen()
    if frisch["fr"] != z["fr"]:
        raise Abbruch("FR: Übersetzung hat sich zwischen Lesen und Schreiben geändert — nichts geschrieben")
    r = _gql()(M_TR, {"id": z["id"], "t": [{"locale": "fr", "key": "body", "value": neu, "translatableContentDigest": frisch["digest"]}]})["translationsRegister"]
    if r["userErrors"]:
        raise Abbruch(f"FR: userErrors {r['userErrors']}")
    nach = lesen()
    ok = nach["fr"] == neu and nach["fr_outdated"] is False
    print(f"FR: geschrieben · Rücklesen byte-gleich: {nach['fr'] == neu} · outdated: {nach['fr_outdated']} · sha nachher {sha(nach['fr'])[:16]}…")
    if not ok:
        print("FR: ABWEICHUNG — Sicherung wird zurückgespielt")
        _gql()(M_TR, {"id": z["id"], "t": [{"locale": "fr", "key": "body", "value": z["fr"], "translatableContentDigest": nach["digest"]}]})
        raise Abbruch("FR: Rücklesen weicht ab; Sicherung zurückgespielt")
    return nach


def zurueck(mit_fr):
    """Sicherung zurückspielen — nur, wenn der Live-Text noch genau der von uns geschriebene ist (sonst hat danach jemand anderes geschrieben)."""
    z = lesen()
    meta = json.load(open(os.path.join(HIER, "vorher.meta.json"), encoding="utf-8"))
    vorher_de = open(os.path.join(HIER, "vorher.html"), encoding="utf-8", newline="").read()
    if sha(vorher_de) != meta["sha256_de"]:
        raise Abbruch("vorher.html passt nicht zur Prüfsumme in vorher.meta.json")
    if sha(z["de"]) == meta["sha256_de"]:
        print("DE: Live-Text ist schon die Sicherung — nichts zu tun")
    else:
        erwartet = json.load(open(os.path.join(HIER, "nachher.meta.json"), encoding="utf-8"))["sha256_de"]
        if sha(z["de"]) != erwartet:
            raise Abbruch("DE: Live-Text ist weder Sicherung noch unser geschriebener Stand — jemand hat danach geändert; nicht überschrieben")
        r = _gql()(M_POL, {"p": {"type": TYP, "body": vorher_de}})["shopPolicyUpdate"]
        if r["userErrors"]:
            raise Abbruch(f"DE zurück: {r['userErrors']}")
        print("DE: Sicherung zurückgeschrieben, Rücklesen byte-gleich:", lesen()["de"] == vorher_de)
    if mit_fr:
        z = lesen()
        vorher_fr = open(os.path.join(HIER, "vorher.fr.html"), encoding="utf-8", newline="").read()
        if z["fr"] == vorher_fr:
            print("FR: Live-Text ist schon die Sicherung")
        else:
            neu_fr, _ = anwenden(vorher_fr, REGELN["fr"])
            if z["fr"] != neu_fr:
                raise Abbruch("FR: Live-Text ist weder Sicherung noch unser geschriebener Stand; nicht überschrieben")
            _gql()(M_TR, {"id": z["id"], "t": [{"locale": "fr", "key": "body", "value": vorher_fr, "translatableContentDigest": z["digest"]}]})
            n = lesen()
            print("FR: Sicherung zurückgeschrieben, Rücklesen byte-gleich:", n["fr"] == vorher_fr, "· outdated:", n["fr_outdated"])


def main(argv):
    scharf = "--scharf" in argv
    mit_fr = "--fr" in argv
    def opt(name):
        return argv[argv.index(name) + 1] if name in argv else None
    if "--pruefen" in argv:
        try:
            z = lesen()
            p = befund(z["de"], z["fr"])
            print("DATENSCHUTZ-KONTAKT: " + ("ok (Kontaktsatz DE+FR ohne leere Angabe, «Belp» gross)" if not p else
                  "⚠️ " + "; ".join(p) + " — Behebung: python3 dropship/alle-aufgaben-0612/datenschutz_kontaktabsatz/kontaktabsatz_streichen.py --scharf --fr"))
        except Exception as e:  # noqa: BLE001  (Regel: bei Fehler «unklar», nie «ok»)
            print(f"DATENSCHUTZ-KONTAKT: unklar ({type(e).__name__}: {str(e)[:80]})")
        return 0
    try:
        if "--zurueck" in argv:
            zurueck(mit_fr)
            return 0
        z = lesen()
        print(f"gelesen: Richtlinie {z['id']} · updatedAt {z['updatedAt']} · DE sha {sha(z['de'])[:16]}… ({len(z['de'])} Zeichen) · "
              f"Übersetzung = Quelle-Digest passt: {z['quelle_gleich']} · FR vorhanden: {z['fr'] is not None} · billingAddress.city={z['city']!r}")
        schritt_de(z, scharf, opt("--erwarte-sha"))
        if mit_fr:
            z = lesen() if scharf else z
            schritt_fr(z, scharf, opt("--erwarte-sha-fr"))
        return 0
    except Abbruch as e:
        print("ABBRUCH:", e)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
