#!/usr/bin/env python3
"""cj_lager_alter_wache.py — wie alt ist die letzte CJ-Bestandsprüfung dort, wo Kunden kaufen? (06.12.2026)

ANLASS: Eine andere KI fand am 06.12. eine Ghost-Sale-Lücke (Printful-Variante ausverkauft, Shopify kaufbar), die die eigene Überwachung nicht fand. Die Gegenprobe über
die anderen Lieferanten zeigte bei CJ (56'000 aktive Produkte, ungetrackt + CONTINUE = kaufbar, bis `cj_lager_abgleich.py` DENY setzt): niemand überwachte das ALTER der
Bestandsprüfung. Der Ampelzeile «CJ-LAGER» genügte ein sauberer Lauf, auch wenn er 3 Produkte prüfte.

GEMESSEN 06.12.2026 (dropship/_cj_lager.tsv, nur Ergebnis «ok» zählt als gültige Prüfung — «keine-cj-sku», «unklar», «fehler-cj», «netz» sind Versuche, keine Prüfungen):
  · ganzer aktiver CJ-Katalog 55'979 Produkte: 21'672 (39 %) NIE gültig geprüft (8'213 pid-Ware «keine-cj-sku», 9'315 SKU-Ware «keine-cj-sku» aus der Zeit vor dem 20.10.,
    4'137 ohne Ledgerzeile); die übrigen im Median 46,7 Tage alt; in 7 Tagen 4'090 Prüfungen. Lücke ohne jede Prüfung 25.10.–22.11.
  · BESUCHTE Seiten (dropship/_besuchte_seiten_geprueft.tsv, 1'005 aktive CJ-Produkte): Median 1,1 Tage, P90 2,0 Tage — die Rangfolge «besuchte zuerst» wirkt —, ABER 49 davon
    nie gültig geprüft (43 pid-Ware: deren Prüfweg läuft nur über Zusatzkonten, die CJ am 06.10. gesperrt hat; Schlüssel fehlen in der Umgebung).
  · BESTELLTE Produkte seit 01.09. (29 aktive CJ-Produkte): Median 0,2 Tage, 3 älter als 3 Tage.
→ Die Kundensicht ist meist frisch; das Loch sind besuchte pid-Produkte ohne Prüfung und die Langschwänze. Diese Wache macht beides sichtbar und mahnt, wenn eine Risikogruppe kippt.

SOLL (Tabelle `SOLL`, Setzung): bestellt ≤ 3 T · besucht ≤ 3 T (Median) und höchstens 5 % älter als 7 T · jedes besuchte/bestellte Produkt mindestens EINMAL gültig geprüft.
Ampel: ⚠️ wenn eine Risikogruppe diese Regeln bricht; ℹ️ nur Zahl für den Rest (die Kapazität ist eine Punktefrage, kein Wächterfehler: product/query kostet 10 Punkte, ein 7-Tage-Zyklus
über 56'000 Produkte bräuchte ~560'000 Punkte pro Woche).

  python3 automation/cj_lager_alter_wache.py             # misst (Ledger + Export + Shopify-Bestellungen lesen), schreibt Stand + Bericht
  python3 automation/cj_lager_alter_wache.py --zeile     # eine Ampelzeile aus dem Stand (billig, für den Aufseher)
  python3 automation/cj_lager_alter_wache.py --selbsttest
Nur LESEN (Shopify-Bestellungen, Dateien); schreibt ausschliesslich dropship/_cj_lager_alter_stand.json und dropship/CJ-LAGER-ALTER.md.
"""
import datetime
import json
import os
import statistics
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
LEDGER = os.path.join(REPO, "dropship", "_cj_lager.tsv")
BESUCHT = os.path.join(REPO, "dropship", "_besuchte_seiten_geprueft.tsv")
STAND = os.path.join(REPO, "dropship", "_cj_lager_alter_stand.json")
BESTELLT = os.path.join(REPO, "dropship", "_bestellte_produkte.tsv")   # Handle<TAB>gid der in den letzten 90 Tagen bestellten CJ-Produkte → Rangfolge in cj_lager_abgleich.py
BERICHT = os.path.join(REPO, "dropship", "CJ-LAGER-ALTER.md")
EXPORT = "/tmp/cj_lager_export.jsonl"
SOLL = {"bestellt_ueber_tage": 3, "bestellt_anteil": 0.10, "besucht_median_tage": 3.0, "besucht_ueber_tage": 7, "besucht_anteil": 0.05}
BESTELL_TAGE = 90
STAND_ALT_H = 36


# ───────────────────────────── reine Funktionen ─────────────────────────────

def gruppen_stat(zuletzt_ok, gids, jetzt, ueber):
    """zuletzt_ok: {gid: Epoche der letzten gültigen Prüfung}; gids: die Gruppe; ueber: Tage-Schwelle → Kennzahlen."""
    gids = list(gids)
    alter = sorted((jetzt - zuletzt_ok[g]) / 86400 for g in gids if g in zuletzt_ok)
    nie = sum(1 for g in gids if g not in zuletzt_ok)
    q = lambda x: round(alter[min(len(alter) - 1, int(len(alter) * x))], 1) if alter else None  # noqa: E731
    return {"n": len(gids), "nie": nie, "median_t": round(statistics.median(alter), 1) if alter else None, "p90_t": q(0.9),
            "ueber": sum(1 for a in alter if a > ueber), "ueber_t": ueber}


def bestellte_zeilen(gids, gid_handle):
    """Zeilen «handle<TAB>gid» (sortiert, ohne Doppelte, ohne Produkte ohne Handle) für die Datei, die cj_lager_abgleich.py in seine Rangfolge nimmt."""
    return sorted({"%s\t%s" % (gid_handle[g], g) for g in gids if gid_handle.get(g)})


def urteil(besucht, bestellt, soll=SOLL, aus=frozenset()):
    """→ (ampel «✓»|«⚠️», [Gründe]). `aus`: abgeschaltete Bedingungen (nur Mutationsprobe)."""
    gruende = []
    if besucht["n"]:
        if besucht["nie"] > 0 and "nie" not in aus:
            gruende.append("%d besuchte Produkte nie gültig geprüft" % besucht["nie"])
        if besucht["median_t"] is not None and besucht["median_t"] > soll["besucht_median_tage"] and "median" not in aus:
            gruende.append("besucht: Median %.1f T > %.1f" % (besucht["median_t"], soll["besucht_median_tage"]))
        if besucht["n"] and besucht["ueber"] / besucht["n"] > soll["besucht_anteil"] and "anteil" not in aus:
            gruende.append("besucht: %d von %d älter als %d T" % (besucht["ueber"], besucht["n"], besucht["ueber_t"]))
    if bestellt["n"]:
        if bestellt["nie"] > 0 and "nie" not in aus:
            gruende.append("%d bestellte Produkte nie gültig geprüft" % bestellt["nie"])
        if bestellt["ueber"] / bestellt["n"] > soll["bestellt_anteil"] and "anteil" not in aus:
            gruende.append("bestellt: %d von %d älter als %d T" % (bestellt["ueber"], bestellt["n"], bestellt["ueber_t"]))
    return ("⚠️" if gruende else "✓"), gruende


def zeile_aus_stand(s, jetzt):
    if not s:
        return "CJ-BESTANDSALTER: unklar (kein Stand — Wache noch nicht gelaufen)"
    alt_h = (jetzt - s["zeit"]) / 3600
    b, o, a = s["besucht"], s["bestellt"], s["alle"]
    teile = ["besucht %d: Median %s T, nie %d" % (b["n"], b["median_t"], b["nie"]),
             "bestellt %d: Median %s T, nie %d" % (o["n"], o["median_t"], o["nie"]),
             "ganzer Katalog %d: nie %d, Median %s T" % (a["n"], a["nie"], a["median_t"]),
             "%d Prüfungen in 7 T" % s["pruefungen_7t"]]
    kopf = s["ampel"] + (" ⏳ Stand %.0f h alt" % alt_h if alt_h > STAND_ALT_H else "")
    gr = (" · " + "; ".join(s["gruende"])) if s["gruende"] else ""
    return "CJ-BESTANDSALTER: %s %s%s" % (kopf, " · ".join(teile), gr)


# ───────────────────────────── Selbsttest ─────────────────────────────

def selbsttest():
    jetzt = 1_000_000_000.0
    tag = 86400.0
    z = {"a": jetzt - 1 * tag, "b": jetzt - 2 * tag, "c": jetzt - 20 * tag, "d": jetzt - 0.5 * tag}
    fehler = []

    def pruefe(name, ist, erw):
        if ist != erw:
            fehler.append("%s: ist %r, erwartet %r" % (name, ist, erw))

    s = gruppen_stat(z, ["a", "b", "d"], jetzt, 7)
    pruefe("Median frisch", s["median_t"], 1.0)
    pruefe("nie leer", s["nie"], 0)
    s2 = gruppen_stat(z, ["a", "x", "y"], jetzt, 7)
    pruefe("nie gezählt", s2["nie"], 2)
    s3 = gruppen_stat(z, ["a", "c"], jetzt, 7)
    pruefe("über Schwelle", s3["ueber"], 1)
    pruefe("leere Gruppe", gruppen_stat(z, [], jetzt, 7)["median_t"], None)
    gut = gruppen_stat(z, ["a", "b", "d"], jetzt, 7)
    leer = gruppen_stat(z, [], jetzt, 3)
    # Köder JA (muss mahnen) / NEIN (darf nicht mahnen) — jede Bedingung hat einen Fall, in dem NUR sie entscheidet
    z2 = {**z, "e": jetzt - 0.1 * tag, "f": jetzt - 0.1 * tag, "g": jetzt - 5 * tag, "h": jetzt - 5 * tag}
    faelle = [
        ("alles frisch → ✓", (gut, gruppen_stat(z, ["a", "d"], jetzt, 3)), "✓"),
        ("leere Gruppen → ✓", (leer, leer), "✓"),
        ("besucht: 1 nie geprüft → ⚠️ (nur «nie»)", (gruppen_stat(z, ["a", "x"], jetzt, 7), leer), "⚠️"),
        ("besucht: alle 5 T alt → ⚠️ (nur Median: nichts über 7 T)", (gruppen_stat(z2, ["g", "h"], jetzt, 7), leer), "⚠️"),
        ("besucht: 1 von 4 über 7 T → ⚠️ (nur Anteil: Median 0,6 T)", (gruppen_stat(z2, ["a", "d", "e", "c"], jetzt, 7), leer), "⚠️"),
        ("bestellt: 1 nie geprüft → ⚠️", (leer, gruppen_stat(z, ["a", "x"], jetzt, 3)), "⚠️"),
        ("bestellt: 1 von 2 über 3 T → ⚠️", (leer, gruppen_stat(z, ["a", "c"], jetzt, 3)), "⚠️"),
    ]
    for name, args, erw in faelle:
        pruefe(name, urteil(*args)[0], erw)
    basis = [urteil(*args)[0] for _, args, _ in faelle]
    erkannt = 0
    for m in ("nie", "median", "anteil"):
        mut = [urteil(*args, aus={m})[0] for _, args, _ in faelle]
        if mut != basis:
            erkannt += 1
        else:
            fehler.append("Mutation «%s» kippt keinen Fall" % m)
    pruefe("bestellte_zeilen", bestellte_zeilen(["g1", "g2", "g3", "g1"], {"g1": "h1", "g2": None, "g3": "h3"}), ["h1\tg1", "h3\tg3"])
    pruefe("bestellte_zeilen leer", bestellte_zeilen([], {"g1": "h1"}), [])
    # Zeile
    stand = {"zeit": jetzt - 3600, "ampel": "⚠️", "gruende": ["x"], "besucht": gut, "bestellt": gut, "alle": gut, "pruefungen_7t": 5}
    pruefe("Zeile enthält Marke", zeile_aus_stand(stand, jetzt).startswith("CJ-BESTANDSALTER: ⚠️"), True)
    pruefe("Zeile ohne Stand", "unklar" in zeile_aus_stand(None, jetzt), True)
    pruefe("alter Stand wird gemeldet", "⏳" in zeile_aus_stand(dict(stand, zeit=jetzt - 40 * 3600), jetzt), True)
    for f in fehler:
        print("SELBSTTEST FEHLER:", f)
    print("CJ-LAGER-ALTER SELBSTTEST: %d Fehler · Mutationsprobe %d/3 erkannt" % (len(fehler), erkannt))
    return 1 if fehler else 0


# ───────────────────────────── Lauf ─────────────────────────────

def ledger_lesen():
    ok, pruef7 = {}, 0
    grenze = time.time() - 7 * 86400
    with open(LEDGER, encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) < 3 or p[2] != "ok":
                continue
            try:
                ts = int(p[1])
            except ValueError:
                continue
            ok[p[0]] = max(ok.get(p[0], 0), ts)
            if ts >= grenze:
                pruef7 += 1
    return ok, pruef7


def export_lesen():
    gid_handle = {}
    with open(EXPORT, encoding="utf-8") as f:
        for l in f:
            o = json.loads(l)
            if "__parentId" not in o:
                gid_handle[o["id"]] = o.get("handle")
    return gid_handle


def bestellt_lesen():
    sys.path.insert(0, HIER)
    from kollektionstexte_nachbessern import gql
    seit = (datetime.date.today() - datetime.timedelta(days=BESTELL_TAGE)).isoformat()
    ids, cur = set(), None
    for _ in range(20):
        d = gql('query($c:String,$q:String){orders(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{lineItems(first:30){nodes{product{id}}}}}}',
                {"c": cur, "q": "created_at:>=" + seit})["orders"]
        for o in d["nodes"]:
            for li in o["lineItems"]["nodes"]:
                if li.get("product"):
                    ids.add(li["product"]["id"])
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return ids


def lauf():
    if selbsttest() != 0:
        print("CJ-BESTANDSALTER: ABBRUCH — Selbsttest rot")
        return 3
    jetzt = time.time()
    if not os.path.exists(EXPORT):
        print("CJ-BESTANDSALTER: unklar (Export /tmp/cj_lager_export.jsonl fehlt — cj_lager_abgleich legt ihn täglich an)")
        return 3
    zuletzt_ok, pruef7 = ledger_lesen()
    gid_handle = export_lesen()
    besucht_handles = set()
    try:
        besucht_handles = {l.split("\t")[0] for l in open(BESUCHT, encoding="utf-8")}
    except OSError:
        pass
    handle_gid = {h: g for g, h in gid_handle.items()}
    besucht = [handle_gid[h] for h in besucht_handles if h in handle_gid]
    try:
        bestellt = [g for g in bestellt_lesen() if g in gid_handle]
    except Exception as e:  # Shopify nicht lesbar: Gruppe leer lassen und sagen
        print("  Bestellungen nicht lesbar (%s) — Gruppe «bestellt» leer" % str(e)[:80])
        bestellt = []
    if bestellt:                                  # nur schreiben, wenn Shopify gelesen werden konnte (sonst bleibt die letzte Liste stehen)
        with open(BESTELLT + ".teil", "w", encoding="utf-8") as f:
            f.write("\n".join(bestellte_zeilen(bestellt, gid_handle)) + "\n")
        os.replace(BESTELLT + ".teil", BESTELLT)
    sb = gruppen_stat(zuletzt_ok, besucht, jetzt, SOLL["besucht_ueber_tage"])
    so = gruppen_stat(zuletzt_ok, bestellt, jetzt, SOLL["bestellt_ueber_tage"])
    sa = gruppen_stat(zuletzt_ok, list(gid_handle), jetzt, 30)
    ampel, gruende = urteil(sb, so)
    stand = {"zeit": jetzt, "ampel": ampel, "gruende": gruende, "besucht": sb, "bestellt": so, "alle": sa, "pruefungen_7t": pruef7}
    with open(STAND + ".teil", "w", encoding="utf-8") as f:
        json.dump(stand, f, ensure_ascii=False, indent=1)
    os.replace(STAND + ".teil", STAND)
    nie_besucht = sorted(h for h in besucht_handles if h in handle_gid and handle_gid[h] not in zuletzt_ok)
    md = ["# CJ-Bestandsprüfung: Alter nach Risikogruppe (%s UTC)\n" % datetime.datetime.utcfromtimestamp(jetzt).strftime("%d.%m.%Y %H:%M"),
          "Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten %d Tage, ganzer Katalog = aktive CJ-Ware im Export." % BESTELL_TAGE,
          "Ampel: **%s** %s\n" % (ampel, "; ".join(gruende) or "alle Risikogruppen innerhalb SOLL"),
          "| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |", "|---|---:|---:|---:|---:|---|",
          "| besucht | %d | %d | %s | %s | %d über %d T |" % (sb["n"], sb["nie"], sb["median_t"], sb["p90_t"], sb["ueber"], sb["ueber_t"]),
          "| bestellt | %d | %d | %s | %s | %d über %d T |" % (so["n"], so["nie"], so["median_t"], so["p90_t"], so["ueber"], so["ueber_t"]),
          "| ganzer Katalog | %d | %d | %s | %s | %d über %d T |" % (sa["n"], sa["nie"], sa["median_t"], sa["p90_t"], sa["ueber"], sa["ueber_t"]),
          "\nPrüfungen in den letzten 7 Tagen: %d (≈ %d je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ %d je Tag (je 10 Punkte)." % (pruef7, pruef7 // 7, sa["n"] // 7)]
    if nie_besucht:
        md.append("\n## Besuchte Produkte ohne gültige Prüfung (%d)\n" % len(nie_besucht))
        md += ["- `%s`" % h for h in nie_besucht[:60]]
    with open(BERICHT, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print(zeile_aus_stand(stand, jetzt))
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    if "--zeile" in sys.argv:
        try:
            s = json.load(open(STAND, encoding="utf-8"))
        except (OSError, ValueError):
            s = None
        print(zeile_aus_stand(s, time.time()))
        return 0
    return lauf()


if __name__ == "__main__":
    sys.exit(main())
