#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cj_pid_aufloesen.py — CJ-Produktnummer (pid) aller Shop-Produkte ableiten, OHNE CJ-Punkte (27.12.2026).

ANLASS: Seit dem 23.12. baute der Reel-Motor kein einziges neues Video-Reel. Grund: cj_video_vorrat.mjs kann nur Artikelnummern der
Form «CJ-<pid>» fragen; Produkte mit Varianten-Artikelnummer («CJ-CJYD161928501AZ») übersprang er WORTLOS (`if (!pid) continue`) —
sieben Runden über den Katalog, gemessen 46'194 von 65'217 Produkten (71 %). Ein Nachschlag bei CJ kostet 10 Punkte je Produkt
(= über 460'000 Punkte, mehr als drei volle Tage).

DIE NUMMER STECKT SCHON BEI UNS, in vier unabhängigen Spuren:
  1. Endung      Der Importer hängt `String(pid).slice(-6)` an die Produktadresse; cj_niche_done.txt kennt alle importierten pids.
  2. Reihenfolge cj_niche_done.txt wächst in Importreihenfolge, Shopify-IDs ebenso (Abweichung im Median 1 Zeile, 75 % ≤ 4).
  3. Zeit        pid trägt ihre Entstehungszeit («2605300710…» = 30.05.2026 07:10; 19-stellige Schneeflocken-ID ebenso), und die Ziffern der
                 CJ-Artikelnummer steigen mit der Zeit (Vorhersage aus den Nachbarn: Median 0,01 Tage, 99 % ≤ 2,5 Tage).
  4. Variante    _cj_versand_ch_pruef.txt kennt zu manchen Adressen die CJ-VARIANTENnummer; sie entsteht in derselben Minute wie die pid.
                 Endung + dieselbe Minute = BELEG (kein Raten).

GEMESSEN 27.12.: 40'554 von 46'194 gelöst; Gegenprobe an 5'526 bekannten Paaren (das geprüfte Paar jeweils entfernt) 0,1 % falsch; Gegenprobe
der NEUEN Paare an Spur 4: 98 % auf die Minute (nachweislich richtige Paare: 98,6 %).

ERGEBNIS dropship/_cj_pid_abgeleitet.json: «belegt» (Spur 4 oder vom Importer notiert — für alles brauchbar, auch Bewertungen) und
«abgeleitet» (nur dort, wo danach noch ein Tor steht: Reel-Motor mit Bildurteil). Leser: lib/cj_pid.mjs. _cj_pid_cache.json bleibt unberührt.
FAIL-CLOSED: Jeder Lauf prüft sich an den bekannten Paaren; über 0,5 % falsch oder unter 1'000 geprüfte Paare → nichts schreiben, Exit 2.

  python3 automation/cj_pid_aufloesen.py             # rechnen, prüfen, schreiben (~25 s, kein Netz)
  python3 automation/cj_pid_aufloesen.py --trocken   # nur Bericht
  python3 automation/cj_pid_aufloesen.py --zeile     # Ampelzeile aus dem letzten Stand
  python3 automation/cj_pid_aufloesen.py --selbsttest
"""
import bisect, collections, datetime, json, os, re, statistics, sys, time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(REPO, "dropship")
EXPORT = "/tmp/cj_lager_export.jsonl"            # legt cj_lager_abgleich.py täglich an (Produkte + Varianten)
CACHE, LISTE = os.path.join(D, "_cj_pid_cache.json"), os.path.join(D, "cj_niche_done.txt")
VID, NOTIZ = os.path.join(D, "_cj_versand_ch_pruef.txt"), os.path.join(D, "_cj_sku_pid.tsv")
AUS = os.path.join(D, "_cj_pid_abgeleitet.json")
MAX_FALSCH, MIN_PRUEF, EXPORT_ALT_H = 0.005, 1000, 40
MINUTE = 1 / 1440


def ist_pid(p):
    return bool(re.fullmatch(r"\d{15,}", p or "") or re.fullmatch(r"[0-9A-F]{8}(-[0-9A-F]{4}){3}-[0-9A-F]{12}", p or "", re.I))


def zeit(p):
    """Entstehungszeit einer CJ-Nummer in Tagen seit 1970 (UTC) oder None (UUID-Altbestand)."""
    if not p or not p.isdigit():
        return None
    if len(p) == 19 and p[0] == "2":
        try:
            return datetime.datetime.strptime(p[:12], "%y%m%d%H%M%S").replace(tzinfo=datetime.timezone.utc).timestamp() / 86400
        except ValueError:
            pass
    if len(p) in (18, 19):
        d = ((int(p) >> 22) + 1288834974657) / 86400000
        if 17000 < d < 21900:
            return d
    return None


def nummer(sku):
    """Laufende Ziffern der CJ-Artikelnummer («CJLY291588501AZ» → 2915885)."""
    m = re.match(r"CJ[A-Z]{2}(?:[A-Z]{2,}|[A-Z]{0,2})?(\d{6,7})(?=\d{2}[A-Z]{2}$|[-A-Z]|\d{2}|$)", sku or "")
    return int(m.group(1)) if m else None


def endung(handle):
    m = re.search(r"-([0-9a-f]{6})(?:-\d{1,2})?$", handle or "")
    return m.group(1) if m else None


def ohne_vorsatz(sku):
    return re.sub(r"^CJ-", "", (sku or "").strip(), flags=re.I)


def _median(x):
    return statistics.median(x)


class Loeser:
    """produkte: {id: {'h': Adresse, 'sku': [erste 5 ohne «CJ-»]}} · liste: pids in Importreihenfolge · bekannt: {sku: pid} · vid: {id: vid}"""

    def __init__(self, produkte, liste, bekannt, vid=None):
        self.pos = {}
        for p in liste:
            self.pos.setdefault(p, len(self.pos))
        self.Z = {p: zeit(p) for p in self.pos}
        self.suf = collections.defaultdict(list)
        for p in self.pos:
            self.suf[p[-6:].lower()].append(p)
        self.vid = vid or {}
        self.P, self.wahr, self.direkt = {}, {}, set()
        for i, d in produkte.items():
            nn, w = None, ""
            for k in d["sku"]:
                if ist_pid(k):
                    if not w:
                        w = k
                        self.direkt.add(i)
                else:
                    if not w and bekannt.get(k):
                        w = bekannt[k]
                    if nn is None:
                        nn = nummer(k)
            self.P[i] = {"s": endung(d["h"]), "n": nn, "g": int(str(i).rsplit("/", 1)[-1])}
            if w:
                self.wahr[i] = w

    def _raster(self, paare):
        t = sorted((self.P[i]["n"], self.Z[w], i) for i, w in paare.items() if self.P[i]["n"] and self.Z.get(w))
        o = sorted((self.P[i]["g"], self.pos[w], i) for i, w in paare.items() if w in self.pos)
        return ([x[0] for x in t], t), ([x[0] for x in o], o)

    @staticmethod
    def _nachbarn(raster, x, ohne, k):
        K, P = raster
        j = bisect.bisect_left(K, x)
        a, b, nb = j - 1, j, []
        while len(nb) < k and (a >= 0 or b < len(K)):
            if b < len(K) and (a < 0 or abs(K[b] - x) <= abs(K[a] - x)):
                if P[b][2] != ohne:
                    nb.append(P[b][1])
                b += 1
            else:
                if P[a][2] != ohne:
                    nb.append(P[a][1])
                a -= 1
        return nb

    def loese(self, i, mt, mo, ohne=None):
        v = self.P[i]
        if not v["s"]:
            return None, "adresse-ohne-endung"
        ka = self.suf.get(v["s"], [])
        if not ka:
            return None, "nummer-unbekannt"
        # Spur 4 — Beleg: gleiche Endung UND in derselben Minute entstanden wie die bekannte Variante
        tv = zeit(self.vid.get(i, ""))
        if tv is not None:
            g = [p for p in ka if self.Z.get(p) and abs(self.Z[p] - tv) <= MINUTE]
            if len(g) == 1:
                return g[0], "beleg-variante"
        ob = self._nachbarn(mo, v["g"], ohne, 6)
        if not ob:
            return None, "unklar"
        do = {p: min(abs(self.pos[p] - o) for o in ob) for p in ka}
        dt = {}
        if v["n"]:
            tn = self._nachbarn(mt, v["n"], ohne, 8)
            if tn:
                t = _median(tn)
                dt = {p: abs(self.Z[p] - t) for p in ka if self.Z.get(p)}
        r = sorted(ka, key=lambda p: do[p])
        eng = do[r[0]] <= 40 and (len(r) == 1 or (do[r[1]] > 400 and do[r[1]] >= 10 * max(1, do[r[0]])))
        zt = None
        if dt:
            q = sorted(dt, key=lambda p: dt[p])
            if dt[q[0]] <= 3 and (len(q) == 1 or (dt[q[1]] > 6 and dt[q[1]] >= 5 * dt[q[0]])):
                zt = q[0]
        if eng and zt == r[0]:
            return r[0], "reihe+zeit"
        if eng and (not dt or dt.get(r[0], 99) <= 6):
            return r[0], "reihe"
        if zt and not eng:
            return (zt, "zeit") if do[zt] <= 3000 else (None, "zeit-aber-ferne-reihe")
        if len(ka) == 1 and (not dt or dt.get(ka[0], 0) <= 6):
            return ka[0], "nur-endung"
        g = [p for p in ka if do[p] <= 200 and dt.get(p, 99) <= 1.0]
        if len(g) == 1:
            return g[0], "gemischt"
        return None, "unklar"

    def pruefe(self, paare):
        """Bekannte Paare lösen, das geprüfte Paar jeweils aus dem Raster genommen (ohne Spur 4, die wäre zu leicht)."""
        mt, mo = self._raster(paare)
        vid, self.vid = self.vid, {}
        n = f = 0
        bsp = []
        for i, w in self.wahr.items():
            if i in self.direkt:
                continue
            p, _ = self.loese(i, mt, mo, ohne=i)
            if p:
                n += 1
                if p.lower() != w.lower():
                    f += 1
                    bsp.append((i, p, w))
        self.vid = vid
        return n, f, bsp

    def alles(self, runden=4):
        paare, neu = dict(self.wahr), {}
        grund = collections.Counter()
        for _ in range(runden):
            mt, mo = self._raster(paare)
            schub, grund = {}, collections.Counter()
            for i in self.P:
                if i in paare:
                    continue
                p, g = self.loese(i, mt, mo)
                grund[g] += 1
                if p:
                    schub[i] = (p, g)
            for i, (p, g) in schub.items():
                paare[i] = p
                neu[i] = (p, g)
            if len(schub) < 50:
                break
        # Dieselbe Nummer an zwei Produkten: abgeleitete Paare fallen beide weg (Beleg bleibt)
        zahl = collections.Counter(x.lower() for x in list(self.wahr.values()) + [p for p, _ in neu.values()])
        doppelt = [i for i, (p, g) in neu.items() if zahl[p.lower()] > 1 and g != "beleg-variante"]
        for i in doppelt:
            del neu[i]
        n, f, bsp = self.pruefe(paare)
        rest = collections.Counter({k: v for k, v in grund.items() if k in ("adresse-ohne-endung", "nummer-unbekannt", "unklar", "zeit-aber-ferne-reihe")})
        rest["doppelt"] = len(doppelt)
        return neu, {"geprueft": n, "falsch": f, "beispiele": bsp[:5], "offen": dict(rest)}


def lade_export(pfad):
    prod, sku = {}, collections.defaultdict(list)
    for l in open(pfad, encoding="utf-8"):
        d = json.loads(l)
        if "handle" in d:
            prod[d["id"]] = d["handle"]
        elif "sku" in d and d.get("__parentId") and len(sku[d["__parentId"]]) < 5:
            sku[d["__parentId"]].append(ohne_vorsatz(d.get("sku")))
    return {i: {"h": h, "sku": sku.get(i, [])} for i, h in prod.items()}


def _zeilen(p):
    try:
        return open(p, encoding="utf-8", errors="replace").read().splitlines()
    except OSError:
        return []


def lauf(trocken=False):
    t0 = time.time()
    if not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > EXPORT_ALT_H * 3600:
        print(f"CJ-NUMMERN: kein frischer Katalog-Export ({EXPORT}, höchstens {EXPORT_ALT_H} h) — nichts geändert")
        return 3
    prod = lade_export(EXPORT)
    liste = [m.group(1) for l in _zeilen(LISTE) for m in [re.match(r"cj:([0-9A-Za-z-]+)\s*$", l)] if m]
    bekannt = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    notiert = {}
    for l in _zeilen(NOTIZ):
        t = l.split("\t")
        if len(t) >= 2 and ist_pid(t[1]):
            notiert[ohne_vorsatz(t[0])] = t[1]
    h2i = {d["h"]: i for i, d in prod.items()}
    vid = {}
    for l in _zeilen(VID):
        t = l.split("\t")
        if len(t) > 1 and t[0] in h2i and ist_pid(t[1]):
            vid[h2i[t[0]]] = t[1]
    L = Loeser(prod, liste, {**bekannt, **notiert}, vid)
    neu, st = L.alles()
    quote = st["falsch"] / max(1, st["geprueft"])
    belegt = {k: v for k, v in notiert.items() if not bekannt.get(k)}
    abgel = {}
    for i, (p, g) in neu.items():
        k = prod[i]["sku"][0] if prod[i]["sku"] else ""
        if k:
            (belegt if g == "beleg-variante" else abgel)[k] = p
    ohne = len(prod) - len(L.wahr) - len(neu)
    meta = {"stand": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "produkte": len(prod), "schon_bekannt": len(L.wahr),
            "belegt": len(belegt), "abgeleitet": len(abgel), "ohne_nummer": ohne, "geprueft": st["geprueft"], "falsch": st["falsch"], "offen": st["offen"]}
    print(json.dumps(meta, ensure_ascii=False), f"{time.time() - t0:.0f} s")
    for b in st["beispiele"]:
        print("   falsch an bekannter Wahrheit:", *b)
    if st["geprueft"] < MIN_PRUEF or quote > MAX_FALSCH:
        print(f"⚠️ CJ-NUMMERN: Selbstprüfung nicht bestanden ({st['falsch']} von {st['geprueft']} falsch) — nichts geschrieben")
        return 2
    if trocken:
        return 0
    aus = {"_meta": meta, "belegt": dict(sorted(belegt.items())), "abgeleitet": dict(sorted(abgel.items()))}
    tmp = AUS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(aus, f, ensure_ascii=False, indent=0)
        f.write("\n")
    os.replace(tmp, AUS)
    print(zeile_text(meta))
    return 0


def zeile_text(m):
    return (f"CJ-NUMMERN: {m['produkte']} Produkte · {m['schon_bekannt']} bekannt · {m['belegt']} belegt · {m['abgeleitet']} abgeleitet · "
            f"{m['ohne_nummer']} ohne Nummer · Selbstprüfung {m['falsch']}/{m['geprueft']} falsch")


def zeile():
    try:
        m = json.load(open(AUS, encoding="utf-8"))["_meta"]
        alt = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.strptime(m["stand"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=datetime.timezone.utc)).total_seconds() / 86400
        print(("⚠️ " if alt > 4 else "") + zeile_text(m) + (f" · Stand {alt:.0f} T alt" if alt > 4 else ""))
    except (OSError, ValueError, KeyError) as e:
        print(f"CJ-NUMMERN: unklar ({type(e).__name__})")


def selbsttest():
    f = n = 0

    def ok(name, ist, soll):
        nonlocal f, n
        n += 1
        if ist != soll:
            f += 1
            print(f"FEHLER {name}: {ist!r} ≠ {soll!r}")

    ok("Zeit neue Form", round(zeit("2605300710361634100"), 3), round(datetime.datetime(2026, 5, 30, 7, 10, 36, tzinfo=datetime.timezone.utc).timestamp() / 86400, 3))
    ok("Zeit Schneeflocke 2023", datetime.datetime.fromtimestamp(zeit("1719592671573970944") * 86400, datetime.timezone.utc).year, 2023)
    ok("UUID ohne Zeit", zeit("185F3E0A-B1D1-413A-82E6-46C0097D6D30"), None)
    ok("kaputte Zeit", zeit("2699990000000000000") is None or zeit("2699990000000000000") > 0, True)
    ok("Artikelnummer", nummer("CJLY291588501AZ"), 2915885)
    ok("Artikelnummer mit Farbe", nummer("CJNS1569674-Distant"), 1569674)
    ok("Altform ohne Nummer", nummer("CJBHNSNS17015-Blue black-37"), None)
    ok("Endung", endung("hundelatzwollpullover-herbst-winter-467904"), "467904")
    ok("Endung mit Zähler", endung("sport-bh-ohne-bugel-fe630b-1"), "fe630b")
    ok("keine Endung", endung("aroma-diffuser-holzoptik"), None)
    ok("Vorsatz", ohne_vorsatz("CJ-CJNS119387801AZ"), "CJNS119387801AZ")
    # Kleiner Katalog: 60 bekannte Paare im Takt von 1 Stunde, dazu vier Prüflinge mit derselben Endung wie eine viel ältere Nummer
    basis = datetime.datetime(2026, 5, 1, tzinfo=datetime.timezone.utc)

    def pid(stunde, end):
        return (basis + datetime.timedelta(hours=stunde)).strftime("%y%m%d%H%M%S") + "0" + end

    liste, prod, bek = [], {}, {}
    alt = pid(-24 * 200, "611100")
    liste.append(alt)
    for k in range(60):
        p = pid(k, f"6{k:03d}00")
        liste.append(p)
        s = f"CJLY{2800000 + k * 10}01AZ"
        prod[f"gid://shopify/Product/{1000 + k * 2}"] = {"h": f"ware-{p[-6:]}", "sku": [s]}
        bek[s] = p
    ziel = pid(30.5, "611100")                       # gleiche Endung wie «alt», aber zur richtigen Zeit an der richtigen Stelle
    liste.insert(liste.index(pid(30, "603000")) + 1, ziel)
    prod["gid://shopify/Product/1061"] = {"h": "pruefling-611100", "sku": ["CJLY280030501AZ"]}
    prod["gid://shopify/Product/1063"] = {"h": "fremd-999999", "sku": ["CJLY280031501AZ"]}
    prod["gid://shopify/Product/1065"] = {"h": "ohne-endung", "sku": ["CJLY280032501AZ"]}
    L = Loeser(prod, liste, bek)
    neu, st = L.alles()
    ok("mehrdeutige Endung richtig gelöst", neu.get("gid://shopify/Product/1061", (None,))[0], ziel)
    ok("unbekannte Endung bleibt offen", "gid://shopify/Product/1063" in neu, False)
    ok("Adresse ohne Endung bleibt offen", "gid://shopify/Product/1065" in neu, False)
    ok("Selbstprüfung ohne Fehler", st["falsch"], 0)
    # Köder: Spur 4 schlägt die anderen — die Variante sagt, dass die ALTE Nummer stimmt
    L2 = Loeser(prod, liste, bek, {"gid://shopify/Product/1061": alt[:13] + "611900"})
    ok("Variante belegt die alte Nummer", L2.alles()[0]["gid://shopify/Product/1061"], (alt, "beleg-variante"))
    # Köder: zwei Nummern zur selben Zeit am selben Platz → nicht raten
    liste3 = list(liste)
    liste3.insert(liste3.index(ziel) + 1, pid(30.6, "611100"))
    L3 = Loeser(prod, liste3, bek)
    ok("zwei gleich gute Kandidaten → offen", "gid://shopify/Product/1061" in L3.alles()[0], False)
    # Köder: dieselbe Nummer für zwei Produkte → beide weg
    prod4 = dict(prod)
    prod4["gid://shopify/Product/1062"] = {"h": "zwilling-611100", "sku": ["CJLY280030601AZ"]}
    ok("doppelt vergeben → keiner", [i for i in Loeser(prod4, liste, bek).alles()[0] if i.endswith(("1061", "1062"))], [])
    print(f"cj_pid_aufloesen Selbsttest: {n - f}/{n} grün")
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--zeile" in sys.argv:
        zeile()
        sys.exit(0)
    sys.exit(lauf("--trocken" in sys.argv))
