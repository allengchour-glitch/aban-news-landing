#!/usr/bin/env python3
"""Mutationsprobe für Batch 9 von elektronik_seo_0512.py (06.12.2026; nur im Speicher; schreibt weder ins Netz noch in Repo-/tmp-Dateien).
Aufruf: python3 automation/test_elektronik_seo_mutation.py   (Exit 0 = unmutiert besteht UND alle Mutationen werden erkannt)

jede Mutation muss den Selbsttest FEHLSCHLAGEN lassen; die unmutierte Fassung muss bestehen."""
import contextlib, importlib.util, io, os, re, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "elektronik_seo_0512.py")
def laden():
    spec = importlib.util.spec_from_file_location("e", P)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def lauf(m):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = m.selbsttest()
    return rc, buf.getvalue()
def eintrag(m, h): return next(p for p in m.PLAN if p["handle"] == h)
def anh(h, zusatz):                      # Text vor dem letzten </p> bzw. </ul> ergänzen: einfach hinten anfügen
    return lambda m: eintrag(m, h).update(html=eintrag(m, h)["html"] + "\n<p>" + zusatz + "</p>")
def setz(h, feld, fn):
    return lambda m: eintrag(m, h).update({feld: fn(eintrag(m, h)[feld])})
M = {
 "viral-hits: «täglich neu kuratiert» im Text": anh("viral-hits", "Die Auswahl wird täglich neu kuratiert."),
 "trends-gadgets: TikTok-Aussage": anh("trends-gadgets", "Viele dieser Artikel sind bei TikTok bekannt."),
 "viral-hits: kopf_neu mit «täglich»": setz("viral-hits", "kopf_neu", lambda k: k.replace("Hier führen wir", "Täglich führen wir")),
 "spass-elektronik: kindersicher/TÜV": anh("spass-elektronik", "Kindersicher und TÜV-geprüft."),
 "hightech-gadgets: CE-geprüft": anh("hightech-gadgets", "Alle Drohnen sind CE-geprüft."),
 "lampen-leuchten: Augenpflege": anh("lampen-leuchten", "Dieses Licht dient der Augenpflege."),
 "lampen-leuchten: Schlafqualität": anh("lampen-leuchten", "Warmes Licht verbessert die Schlafqualität."),
 "elektronik-audio: kristallklar": anh("elektronik-audio", "Der Klang ist kristallklar."),
 "hautpflege-tools: wirkt/Falten": anh("hautpflege-tools", "Das Gerät wirkt gegen Falten."),
 "hautpflege-tools: Heilversprechen": anh("hautpflege-tools", "Die Maske heilt die Haut."),
 "kuechenmaschinen-geraete: Klinge": anh("kuechenmaschinen-geraete", "Der Fleischwolf hat eine scharfe Klinge."),
 "hautpflege-tools: Sicherheitssatz gestrichen": setz("hautpflege-tools", "html", lambda h: h.replace("Herzschrittmacher", "Gerät")),
 "hautpflege-tools: Kopf nicht ersetzt": lambda m: eintrag(m, "hautpflege-tools").update(kopf_alt=None, kopf_neu=None),
 "elektronik-laden: Ausrufezeichen": anh("elektronik-laden", "Jetzt kaufen!"),
 "handy-laden: ß": anh("handy-laden", "Die Straße ist lang."),
 "handy-laden: Sie-Form": anh("handy-laden", "Sie können das Gerät laden."),
 "handy-laden: Preiszusage gratis": anh("handy-laden", "Das Kabel gibt es gratis dazu."),
 "handy-laden: CHF": anh("handy-laden", "Ab CHF 5 zu haben."),
 "elektronik-kleinteile: Link auf sich selbst": anh("elektronik-kleinteile", 'Siehe <a href="/collections/elektronik-kleinteile">hier</a>.'),
 "elektronik-kleinteile: HTML unausgeglichen": setz("elektronik-kleinteile", "html", lambda h: h.replace("</ul>", "", 1)),
 "elektronik-kleinteile: Skript": anh("elektronik-kleinteile", "<script>x</script>"),
 "elektronik-kleinteile: Floskel hochwertig": anh("elektronik-kleinteile", "Alles ist hochwertig."),
 "spass-elektronik: Meta zu lang": setz("spass-elektronik", "meta", lambda t: ("x" * 80) + t),
 "spass-elektronik: Titel > 60": setz("spass-elektronik", "titel", lambda t: "x" * 30 + t),
 "spass-elektronik: Meta ohne Land": setz("spass-elektronik", "meta", lambda t: t.replace("Versandfrei CH ab CHF 50 nach Rabatt.", "Versandfrei ab CHF 50 nach Rabatt.")),
 "lampen-leuchten: zu kurz (< 120 Wörter)": setz("lampen-leuchten", "html", lambda h: "<h2>Kurz</h2><p>Nur ein paar Wörter hier.</p>"),
 "lampen-leuchten: kein H2 am Anfang": setz("lampen-leuchten", "html", lambda h: "<p>x</p>" + h),
 "doppelter langer Satz über zwei Seiten": lambda m: eintrag(m, "handy-laden").update(html=eintrag(m, "handy-laden")["html"] + "\n<p>Abnehmbare Teile sind einfacher zu putzen. Ob sie spülmaschinenfest sind, steht nur dort, wo der Lieferant es angibt.</p>"),
 "Titel doppelt vergeben": lambda m: eintrag(m, "handy-laden").update(titel=eintrag(m, "elektronik-laden")["titel"]),
 "Luftreiniger-Köder (alte Regel) weiter scharf": anh("luftreiniger-klimageraete", "Das Gerät sorgt für saubere Luft."),
}
m0 = laden(); rc0, out0 = lauf(m0)
print("unmutiert:", "BESTANDEN" if rc0 == 0 else "FEHLER", "|", out0.strip().splitlines()[0][:80])
tot = 0
nicht = []
for name, f in M.items():
    m = laden(); f(m)
    rc, out = lauf(m)
    gut = rc != 0
    tot += gut
    if not gut: nicht.append(name)
    print(("ERKANNT   " if gut else "NICHT ERKANNT ") + name)
print(f"MUTATIONSPROBE: {tot}/{len(M)} erkannt" + ("" if not nicht else " — NICHT erkannt: " + "; ".join(nicht)))
sys.exit(0 if (rc0 == 0 and tot == len(M)) else 1)
