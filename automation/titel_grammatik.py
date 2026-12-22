#!/usr/bin/env python3
"""titel_grammatik.py — Genus/Kasus-Fehler und englische Reste in Produkttiteln (22.12.2026, dropship/neuimport-titel-2212/).

ANLASS: Neuimporte wie «Weisser A-Linien-Strandkleid», «Wickelkleid mit langer Bleistiftrock», «Linenlangarmshirt».
Regel: automation/data/titel_grammatik_regel.json, gemeinsam mit dem Importer-Tor automation/lib/titel_grammatik_tor.mjs.
Es wird NUR geändert, wenn das Genus des Kopf-Nomens (letztes Kompositum-Glied) in der Tabelle steht und kein zweites Nomen folgt.

  from titel_grammatik import pruefen, korrigieren, englisch, ersetzen_englisch
  python3 automation/titel_grammatik.py --korpus EXPORT.jsonl      # Treffer zum Sichten
"""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HIER, "data", "titel_grammatik_regel.json"), encoding="utf-8"))
NOMEN = {}
for g in ("m", "f", "n", "pl"):
    for w in R[g]:
        NOMEN.setdefault(w, set()).add(g)
for w, gs in R["amb"].items():
    NOMEN[w] = set(gs.split(","))
SUFFIXE = sorted(NOMEN, key=len, reverse=True)
ADJ_STAMM = set(R["adj_stamm"])
RX_ENDUNG = re.compile(R["adj_endung"])
RX_PARTIZIP = re.compile(R["adj_partizip"])
ADJ_NIE = set(R["adj_nie"])
AUSNAHMEN = set(R["ausnahmen"])
ADJ_NIE_ENDE = tuple(R["adj_nie_endstueck"])
NOMINATIV = {"m": "er", "f": "e", "n": "es", "pl": "e"}
DATIV = {"m": "em", "f": "er", "n": "em", "pl": "en"}
# Wörter, die nach dem Kopf-Nomen stehen dürfen, ohne dass es ein zweites Nomen im selben Ausdruck wäre
DANACH = {"mit", "für", "aus", "in", "von", "zum", "zur", "im", "am", "an", "auf", "bei", "und", "oder", "als", "bis", "ohne", "·", "–", "-", "|", "&", "+"}
PRAEP = {"mit", "aus", "von", "bei"}
ENDUNGEN = ("er", "es", "em", "en", "e")


def adj_zerlegen(tok):
    """'Weisser' → ('Weiss', 'er') wenn es ein gebeugtes Adjektiv ist, sonst None."""
    k = tok.lower()
    if k in ADJ_NIE or not re.fullmatch(r"[A-Za-zÄÖÜäöüß]{3,}", tok):
        return None
    for e in ENDUNGEN:
        if not k.endswith(e):
            continue
        st = k[: -len(e)]
        if len(st) < 3 or st in ADJ_NIE or st.endswith(ADJ_NIE_ENDE):
            continue
        if st in ADJ_STAMM or (len(st) >= 5 and (RX_ENDUNG.search(st) or RX_PARTIZIP.search(st)) and not (tok[:1].isupper() and kopf(tok))):   # «Getränkehalter Set»: selbst ein Nomen
            return tok[: -len(e)], e
    return None


def adverb(tok):
    k = tok.lower()
    return k in ADJ_STAMM or (len(k) >= 6 and bool(RX_ENDUNG.search(k) or RX_PARTIZIP.search(k))) or k in ("extra", "sehr", "leicht")


def kopf(tok):
    """→ (Menge der Genera) oder None. Kopf = letztes Glied; längstes Tabellen-Endstück."""
    t = tok.strip("«»„“\"'(),.:;!?").lower()
    if not t:
        return None
    last = t.split("-")[-1]
    if last in AUSNAHMEN or not last:
        return None
    for s in SUFFIXE:
        if last.endswith(s) and (last == s or len(last) - len(s) >= 2):
            return NOMEN[s]
    return None


def _zweites_nomen(toks, i):
    """True, wenn nach dem Nomen toks[i] ein weiteres grossgeschriebenes Wort im selben Ausdruck folgt."""
    if toks[i].endswith((",", ";", ":", ")")):
        return False
    if i + 1 >= len(toks):
        return False
    n = toks[i + 1]
    if n.lower() in DANACH or not n[:1].isupper():
        return False
    return True


def pruefen(titel):
    """→ Liste (index, alt-token, neu-token, grund). Nur sichere Fälle."""
    toks = (titel or "").split()
    funde = []
    starts = [(0, "nom")] if toks else []
    for i, t in enumerate(toks):
        if t.lower() in PRAEP and i + 1 < len(toks):
            starts.append((i + 1, "dat"))
    for start, fall in starts:
        i, adjektive = start, []
        while i < len(toks):
            roh = toks[i]
            kern = roh.rstrip(",")
            z = adj_zerlegen(kern)
            if z and (fall == "nom" or kern[0].islower()):      # Dativ mitten im Titel: nur klein geschrieben («mit Kalender» ist ein Nomen)
                if not (kern[0].islower() and fall == "nom" and i == 0):
                    adjektive.append((i, kern, z))
                    i += 1
                    continue
            if kern.lower() == "und" and adjektive:
                i += 1
                continue
            if not adjektive and i == start and roh == kern and (fall == "nom" or kern[0].islower()) and adverb(kern) and i + 1 < len(toks) and adj_zerlegen(toks[i + 1].rstrip(",")):
                i += 1
                continue
            break
        if not adjektive or i >= len(toks):
            continue
        g = kopf(toks[i])
        if not g or not toks[i][:1].isupper() or _zweites_nomen(toks, i):
            continue
        tabelle = NOMINATIV if fall == "nom" else DATIV
        erlaubt = {tabelle[x] for x in g}
        if fall == "dat" and "pl" in g and not toks[i].rstrip(",.").lower().endswith(("n", "s")) and len(g) == 1:
            continue
        for j, kern, (stamm, end) in adjektive:
            if end in erlaubt:
                continue
            if len(erlaubt) != 1:
                continue
            neu = stamm + next(iter(erlaubt))
            funde.append((j, kern, neu, f"{fall}/{'+'.join(sorted(g))} «{toks[i].rstrip(',.')}»"))
    return funde


RX_AUSSCHNITT = re.compile(r"(?<![\wÄÖÜäöüß-])([A-Za-zÄÖÜäöüß-]*[Aa]usschnitt) (?=([A-ZÄÖÜ][A-Za-zÄÖÜäöüß-]*))")


def koppeln(titel):
    """«V-Ausschnitt Kleid» → «V-Ausschnitt-Kleid»: ohne Bindestrich stehen zwei Nomen nebeneinander."""
    def r(m):
        n = m.group(2).split("-")[-1].lower()
        return m.group(1) + "-" if any(n.endswith(k) for k in R["kleidung_endstueck"]) else m.group(0)
    return RX_AUSSCHNITT.sub(r, titel or "")


def korrigieren(titel):
    titel = koppeln(titel)
    toks = (titel or "").split()
    for j, alt, neu, _ in pruefen(titel):
        toks[j] = neu + toks[j][len(alt):]
    return " ".join(toks) if toks else titel


ENGL = set(R["englisch_melden"])
LINEN_DANACH = tuple(R["linen_danach"])
ERSATZ = [(re.compile(r"(?<![A-Za-zÄÖÜäöüß])" + re.escape(a) + r"(?=$|[\s\-,·]|Langarm|Kurzarm)", re.I), b) for a, b in R["englisch_ersatz"]]


def englisch(titel):
    """→ Liste englischer Restwörter (auch als Kompositum-Anfang: «Linenlangarmshirt»). Namen in Anführungszeichen zählen nicht (Motive)."""
    aus = []
    for w in re.findall(r"[A-Za-zÄÖÜäöüß’']+", re.sub(r"«[^»]*»|\"[^\"]*\"|„[^“]*“", " ", titel or "")):
        k = w.lower().replace("’", "'")
        if k in ENGL:
            aus.append(w)
        elif k.startswith(("linen", "bambuslin")) and len(k) > 7 and k.split("lin", 1)[1].lstrip("en").startswith(LINEN_DANACH):
            aus.append(w)
    return aus


def ersetzen_englisch(titel):
    """Deterministische Ersetzungen (nur eindeutige Wörter)."""
    t = titel or ""
    t = re.sub(r"\b[Ll]apel-", "Revers-", t)
    t = re.sub(r"\b[Ll]inen(?=(?:%s))([a-zäöü])" % "|".join(LINEN_DANACH), lambda m: "Leinen-" + m.group(1).upper(), t)
    for rx, neu in ERSATZ:
        t = rx.sub(neu, t)
    return re.sub(r"\s+", " ", t).strip()


def korpus(pfad):
    n = f = e = 0
    for z in open(pfad, encoding="utf-8"):
        p = json.loads(z)
        if "title" not in p:
            continue
        n += 1
        x = pruefen(koppeln(p["title"]))
        y = englisch(p["title"])
        if x:
            f += 1
            print("G", p["title"], "→", korrigieren(p["title"]), "|", x[0][3])
        if y:
            e += 1
            print("E", p["title"], "|", y)
    print("Titel", n, "Grammatik", f, "Englisch", e, file=sys.stderr)


if __name__ == "__main__":
    if "--korpus" in sys.argv:
        korpus(sys.argv[sys.argv.index("--korpus") + 1])
