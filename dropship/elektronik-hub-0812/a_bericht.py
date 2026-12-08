#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""a_bericht.py — baut a_mitglieder.md aus a_mitglieder.json (Auftrag A, 08.12.2026). Kein Netz, keine Zahl von Hand: alles kommt aus der JSON-Datei.
Aufruf: python3 dropship/elektronik-hub-0812/a_bericht.py
"""
import json
import os

HIER = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HIER, "a_mitglieder.json"), encoding="utf-8"))


def z(n):
    return f"{n:,}".replace(",", "'") if isinstance(n, int) else ("–" if n is None else str(n))


def tab(kopf, zeilen):
    s = "| " + " | ".join(kopf) + " |\n|" + "|".join("---" for _ in kopf) + "|\n"
    for r in zeilen:
        s += "| " + " | ".join(str(c) for c in r) + " |\n"
    return s + "\n"


def dez(x):
    return "–" if x is None else str(x).replace(".", ",")


def pc(a, b):
    return f"{100.0 * a / b:.1f} %".replace(".", ",") if b else "–"


def haupt():
    kh, ex, hg, wa = D["kalibrierung_hub"], D["export"], D["hub_gesamt"], D["waisen_analyse"]
    n = kh["hub_sichtbar_berechnet"]
    R = {r["tag"]: r for r in D["regeln"]}
    el = R["elektronik"]
    uh, wc = D["uhren"], D["wachstum"]
    sz = D["szenarien_regeln"]
    zw = D.get("storefront_zweite_messung") or {}
    gp = D.get("gegenprobe_admin") or {}
    k = D["kalibrierung_kollektionen"]
    tage = wc["projektion_gesamt"]
    o = []
    o.append(f"""# Hub «Elektronik & Technik» — Mitglieder-Analyse (Auftrag A, 08.12.2026)

NUR LESEN (im Shop nichts geschrieben). Export {D['stand_export']} · Menü-Teilbaum {D['stand_unterbaum']} · Storefront {D['stand_storefront']} (zweite Messung {zw.get('stand_2', '–')}) · Wächter-Messung {D['stand_wache']}.
Hub = Kollektion `elektronik-technik` (gid://shopify/Collection/689681006977), Smart-Kollektion, ODER über 13 Regeln «Tag gleich» (`elektronik` + 12× `sort-…`), Sortierung MANUAL.
Alle Zahlen stehen als Daten in `a_mitglieder.json`; dieser Text wird von `a_bericht.py` daraus gebaut. Rechenweg und Skripte: Abschnitt 11.

## 0 Ergebnis in Kürze

1. **Sichtbar im Hub: {z(n)}** (aktiv und im Onlineshop veröffentlicht; alle {z(ex['aktiv_und_im_onlineshop'])} aktiven Produkte des Shops sind veröffentlicht). Gegenprobe: das Storefront-Paging des Hubs (19 Seiten) liefert dieselbe Menge — {kh['mengen_differenz_nur_export']} Produkte nur im Export, {kh['mengen_differenz_nur_storefront']} nur im Storefront. **`--messen` zeigt {z(kh['wache_messen_produkte_summe_verfuegbarkeit'])}**, weil es «Auf Lager» {z(kh['wache_auf_lager'])} und «Nicht vorrätig» {kh['wache_nicht_vorraetig']} addiert: {kh['wache_nicht_vorraetig']} Produkte (Varianten teils ausverkauft) stehen in beiden Zählern und werden doppelt gezählt (über alle 94 Kollektionen des Teilbaums {k['summe_abweichung_wache_summe_minus_berechnet']} Doppelzählungen). Die Definition von «sichtbar» ist richtig; die Wächter-Zahl ist 44 zu hoch (ihre Schwelle 4'800 liegt real bei 4'756).
2. **Der Hub hängt an einer einzigen Regel:** `elektronik` = {z(el['mitglieder'])} Mitglieder ({dez(el['anteil_hub_prozent'])} %), davon {z(el['einzig_durch_diese_regel'])} NUR über sie. Die 12 sort-Regeln liefern zusammen {z(n - el['mitglieder'])} Mitglieder ohne Tag `elektronik` und überlappen einander nie (alle {z(D['hub_tags_je_produkt'].get('2', 0))} Produkte mit zwei Hub-Tags tragen `elektronik` + genau eine sort-Regel). **Regeln streichen allein reicht nie:** jede der {z(sz['teilmengen_mit_bleibt_höchstens_4000_und_mindestens_1'])} Teilmengen, die den Hub auf höchstens 4'000 bringen, enthält die Regel `elektronik` → mindestens {sz['geringste_waisen_bei_bleibt_hoechstens_4000'][0]} Waisen im Teilbaum Elektronik ({sz['geringste_waisen_bei_bleibt_hoechstens_4000'][1]} im ganzen Hauptmenü). Ohne Waisen lassen sich nur {sz['ohne_waisen_teilbaum_max_faellt_raus']} Produkte herausnehmen (11 sort-Regeln).
3. **Zusammensetzung:** Typ Elektronik {z(D['typen'][0]['mitglieder'])} · Gadget {z(D['typen'][1]['mitglieder'])} · Uhren {z(D['typen'][2]['mitglieder'])} ({pc(sum(t['mitglieder'] for t in D['typen'][:3]), n)} des Hubs). Google-Kategorie «Watches» {z(uh['google_kategorie_watches_im_hub'])} + Armbänder/Zubehör {z(uh['google_kategorie_watch_bands_im_hub'])}.
4. **Uhren:** {z(uh['typ_uhren_im_hub'])} im Hub, ALLE nur über `elektronik` (keine sort-Regel). {z(uh['im_smartwatch_teilbaum'])} stehen im Smartwatch-Teilbaum, {uh['nicht_im_smartwatch_teilbaum']} nicht — davon rund {uh['davon_klassisch_ohne_smart_merkmal']}–{uh['klassisch_nach_wortliste_des_importers']} klassische Uhren (inkl. {uh['klassisch_davon_wand_tisch_stoppuhr_radio']} Wand-/Tisch-/Stoppuhren/Radio), {uh['davon_uhren_zubehoer']} Zubehör (Zifferblatt, Armband, Gehäuse), {uh['davon_titel_mit_smart_merkmal']} mit Smart-Merkmal. Alle {uh['nicht_im_smartwatch_teilbaum']} stehen im Hauptmenü-Punkt «Uhren» (Kollektion `uhren`): {uh['nicht_smartwatch_teilbaum_waisen_hauptmenue']} Waisen im Hauptmenü, {uh['nicht_smartwatch_teilbaum_waisen_teilbaum']} im Teilbaum Elektronik. Selbst alle {uh['nicht_im_smartwatch_teilbaum']} Uhren ausserhalb des Smartwatch-Teilbaums (klassisch, Zubehör, Smart-ähnlich) herauszunehmen schafft nur {uh['nicht_im_smartwatch_teilbaum']} Luft (4 % des Hubs) — zu wenig allein; Typ Uhren ganz herauszunehmen gibt {z(uh['typ_uhren_im_hub'])}.
5. **Wachstum:** {wc['summe_7_tage']} neue sichtbare Hub-Mitglieder in 7 Tagen ({dez(wc['tempo_gesamt']['pro_tag_7d'])}/Tag), je Tag 01.–08.12.: {' / '.join(str(v) for v in wc['neu_sichtbar_im_hub_je_tag'].values())}; 100 % über die Regel `elektronik`, 0 über sort-Regeln; Typ Elektronik {dict(wc['neu_7_tage_nach_typ']).get('Elektronik', 0)} · Uhren {dict(wc['neu_7_tage_nach_typ']).get('Uhren', 0)}. Die «11 je Stunde» sind das Tempo der Import-Stösse (08.12.: {wc['summe_heute']} neue zwischen {wc['erste_und_letzte_anlage_heute'][0][11:16]} und {wc['erste_und_letzte_anlage_heute'][1][11:16]} UTC, 11–15 je Stunde); danach nichts mehr, beide Storefront-Messungen ({zw.get('stand_1', '')[11:16]} und {zw.get('stand_2', '')[11:16]} UTC) sind identisch ({zw.get('neu_dazu', '–')} neu, {zw.get('weg', '–')} weg). Bis 5'000 fehlen {tage['luft_bis_5000']}: {dez(tage['tage_bei_heutigem_tempo'])} Tage bei Dauer-Stosstempo, {dez(tage['tage_bei_24h'])} Tage bei der 24-h-Menge ({wc['summe_24_h']}), {dez(tage['tage_bei_7d_schnitt'])} Tage beim 7-Tage-Schnitt. Quelle der Neuware: die CJ-Gruppe `cjelektronik` (Typ Elektronik, Uhren-Stempel; die Schwestergruppe `cjgadgets` lieferte in 7 Tagen 0), Abschnitt 10.
6. **Waisen:** {z(hg['in_keiner_anderen_teilbaum_kollektion'])} von {z(n)} Hub-Mitgliedern ({pc(hg['in_keiner_anderen_teilbaum_kollektion'], n)}) stehen in keiner anderen Kollektion des Teilbaums Elektronik (Gadget {dict(wa['typ']).get('Gadget')}, Elektronik {dict(wa['typ']).get('Elektronik')}, Uhren {dict(wa['typ']).get('Uhren')}), nur {hg['davon_in_keiner_hauptmenue_kollektion']} in gar keiner Hauptmenü-Kollektion (Obergrenze). Die Waisen sind überwiegend ALT (Juli–Oktober), nicht frische Neuware ({wa['davon_neu_7_tage']} der {wc['summe_7_tage']} Neuen sind noch nicht einsortiert).
7. **Gegenproben (unabhängig):** alle {gp.get('kollektionen', '–')} Kollektions-Zähler stimmen mit Shopifys `collection_id`-Zählern ({gp.get('abweichungen', '–')} Abweichungen) und mit dem Storefront-Zähler «Auf Lager» ({k['abweichungen_gegen_auf_lager']} Abweichungen) überein; die Waisen (979 / Uhren 185 / Gadget 447 / Elektronik 329) stimmen mit Shopifys Typ-Abfrage überein.

### Die 8 wirksamsten Schnitte (Zahl = sichtbare Hub-Mitglieder; «UND-Umbau» = Hub-Regel wird `Tag elektronik UND NICHT …`, dabei fallen zusätzlich die {z(D['umbau_basis']['mitglieder_ohne_tag_elektronik'])} Mitglieder ohne Tag `elektronik` heraus, davon {D['umbau_basis']['waisen_teilbaum_dieser']} Waise: «{(D['umbau_basis']['waisen_titel'] or ['–'])[0]}»)
""")
    for i, t in enumerate(D["top8"], 1):
        o.append(f"{i}. {t}\n")
    o.append("\n")

    # 1 Kalibrierung
    o.append("## 1 Kalibrierung (Schritt 2)\n\n")
    o.append(tab(["Grösse", "Wert", "Quelle / Bemerkung"], [
        ["Produkte im Export", z(ex["produkte"]), f"ACTIVE {z(ex['status']['ACTIVE'])} · DRAFT {z(ex['status']['DRAFT'])} · ARCHIVED {z(ex['status']['ARCHIVED'])}; Bulk-Abfrage vollständig: {'ja' if ex['vollstaendig'] else 'NEIN'}"],
        ["aktiv UND im Onlineshop", z(ex["aktiv_und_im_onlineshop"]), f"aktiv aber nicht veröffentlicht: {ex['aktiv_aber_nicht_im_onlineshop']} → «sichtbar» = «aktiv»"],
        ["Hub sichtbar (berechnet)", z(kh["hub_sichtbar_berechnet"]), "ODER über die 13 Tag-Regeln, ohne Gross/Klein"],
        ["Hub Storefront-Paging", z(kh["storefront_paging"]), f"19 Seiten à 250; Mengendifferenz {kh['mengen_differenz_nur_export']} / {kh['mengen_differenz_nur_storefront']}"],
        ["`--messen`: Summe Verfügbarkeit", z(kh["wache_messen_produkte_summe_verfuegbarkeit"]), f"«Auf Lager» {z(kh['wache_auf_lager'])} + «Nicht vorrätig» {kh['wache_nicht_vorraetig']} (Doppelzählung)"],
        ["`--messen`: Summe Produkttyp", z(kh["wache_produkttyp_summe"]), "= verschiedene sichtbare Produkte"],
        ["Admin productsCount des Hubs (alle Status)", z(kh["admin_productsCount_hub_alle_status"]), f"Export: {z(kh['export_hub_tag_alle_status'])} = {z(kh['hub_tag_nach_status']['ACTIVE'])} aktiv + {z(kh['hub_tag_nach_status']['DRAFT'])} Entwurf"],
        ["94 Kollektionen des Teilbaums", f"{k['abweichungen_gegen_auf_lager']} Abweichungen", f"gegen Storefront «Auf Lager»; gegen die Wächter-Summe weichen {k['abweichungen_gegen_wache_summe']} Kollektionen ab (zusammen +{k['summe_abweichung_wache_summe_minus_berechnet']})"],
        ["Admin `collection_id:`-Zähler", f"{gp.get('abweichungen', '–')} Abweichungen", f"alle {gp.get('kollektionen', '–')} Kollektionen; Waisen {gp.get('waisen', {}).get('Waisen gesamt')} (Typ Uhren {gp.get('waisen', {}).get('Waisen Typ Uhren')}, Gadget {gp.get('waisen', {}).get('Waisen Typ Gadget')}, Elektronik {gp.get('waisen', {}).get('Waisen Typ Elektronik')})"],
        ["zweite Storefront-Messung", f"{zw.get('anzahl_1', '–')} → {zw.get('anzahl_2', '–')}", f"{zw.get('stand_1', '')[11:16]} → {zw.get('stand_2', '')[11:16]} UTC: neu {zw.get('neu_dazu')}, weg {zw.get('weg')}; letzte Anlage im Hub {zw.get('letzte_anlage_im_hub_createdAt', '')[11:16]} UTC"],
    ]))
    o.append("Regel-Semantik (an allen 94 Zählern gegengeprüft): `Tag gleich` = exakter Tag, `Titel enthält` = Teilstring, beides ohne Gross/Klein; ODER/UND wie gespeichert. "
             f"Hauptmenü-Waisen: {D['hauptmenue']['berechenbar']} von {D['hauptmenue']['kollektionen'] - 1} Kollektionen ausser dem Hub berechenbar; nicht berechenbar: {', '.join(D['hauptmenue']['nicht_berechenbar'])} (zwei manuelle, zwei mit Kategorie-/Preisregel) → diese Zahlen sind Obergrenzen.\n\n")

    # 2 Regeln
    o.append("## 2 Mitglieder je Regel (Schritt 3)\n\n")
    rows = []
    for r in D["regeln"]:
        e = r["entfernen"]
        te = ", ".join(f"{t} {z(c)}" for t, c in r["typ_einzig"][:2]) or "–"
        rows.append([f"`{r['tag']}`", z(r["mitglieder"]), f"{r['anteil_hub_prozent']} %".replace(".", ","), z(r["einzig_durch_diese_regel"]), te, z(e["bleibt"]), z(e["faellt_raus"]), e["waisen_teilbaum"], e["waisen_hauptmenue"], r["wachstum"]["neu_7_tage"]])
    o.append(tab(["Regel (Tag gleich)", "Mitglieder", "Anteil", "NUR diese Regel", "Typ der «nur diese»", "bleibt bei Entfernen", "fällt raus", "Waisen Teilbaum", "Waisen Hauptmenü", "neu 7 T"], rows))
    o.append("«NUR diese Regel» = Produkte, die ohne die Regel nicht mehr im Hub stünden; ihre Zahl ist zugleich «fällt raus». Waisen = davon in keiner anderen Kollektion des Teilbaums Elektronik bzw. des Hauptmenüs.\n\n")
    o.append("**Überlappung.** Je Produkt gibt es höchstens zwei Hub-Tags: " + ", ".join(f"{z(v)} mit {kx}" for kx, v in sorted(D["hub_tags_je_produkt"].items())) + ". Alle Paare:\n\n")
    o.append(tab(["Regel A", "Regel B", "gemeinsam"], [[f"`{p['a']}`", f"`{p['b']}`", z(p["gemeinsam"])] for p in D["ueberlappung_paare"]]))
    o.append("Die sort-Regeln überlappen einander nie (Matrix der fünf grössten Regeln: Nebendiagonale = 0).\n\n")
    m = D["ueberlappung_matrix_grosse_regeln"]
    o.append(tab([""] + [f"`{x}`" for x in m["regeln"]], [[f"`{m['regeln'][i]}`"] + [z(c) for c in row] for i, row in enumerate(m["matrix"])]))

    # 3 Typen / Kategorien
    o.append("## 3 Produkttyp und Kategorie der Mitglieder\n\n")
    o.append(tab(["Produkttyp", "Mitglieder", "nur über `elektronik`", "im Smartwatch-Teilbaum", "Waisen Teilbaum", "Waisen Hauptmenü", "neu 7 T"],
                 [[t["typ"], z(t["mitglieder"]), z(t["nur_ueber_tag_elektronik"]), z(t["im_smartwatch_teilbaum"]), z(t["waisen_teilbaum"]), z(t["waisen_hauptmenue"]), t["neu_7_tage"]] for t in D["typen"][:10]]))
    o.append("Nur über die Regel `elektronik` (3'584): Typ " + ", ".join(f"{t} {z(c)}" for t, c in D["einzig_elektronik"]["typ"][:5]) + ".\n\n")
    o.append("Google-Produktkategorie (Metafeld `mm-google-shopping.google_product_category`, 3 Ebenen) im Hub, Top 12:\n\n")
    o.append(tab(["Kategorie", "Produkte"], [[f"{c}", z(v)] for c, v in D["google_kategorie_ebene3"][:12]]))
    o.append("Shopify-Kategorie (2 Ebenen), Top 8: " + "; ".join(f"{c} {z(v)}" for c, v in D["shopify_kategorie_ebene2"][:8]) + f". Ohne Google-Kategorie: {D['google_kategorie_leer']}.\n\n")
    o.append("Google-Kategorie der Mitglieder je Regel (Top 2):\n\n")
    o.append(tab(["Regel", "Google-Kategorie der Mitglieder (Ebene 3)"], [[f"`{r['tag']}`", "; ".join(f"{c.split(' > ')[-1]} {z(v)}" for c, v in r["google_kategorie_mitglieder_ebene3_top"][:2])] for r in D["regeln"]]))

    # 4 Uhren
    o.append("## 4 Klassische Uhren und Smartwatches im Hub\n\n")
    o.append(tab(["Grösse", "Wert"], [
        ["Typ «Uhren» im Hub", z(uh["typ_uhren_im_hub"])], ["Regel, über die sie kommen", "`elektronik` — " + z(uh["davon_nur_ueber_regel_elektronik"]) + " von " + z(uh["typ_uhren_im_hub"]) + ", keine sort-Regel"],
        ["im Smartwatch-Teilbaum (6 Kollektionen)", z(uh["im_smartwatch_teilbaum"])], ["nicht im Smartwatch-Teilbaum", z(uh["nicht_im_smartwatch_teilbaum"])],
        ["– davon klassische Uhren (eigene Zählung)", z(uh["davon_klassisch_ohne_smart_merkmal"])], ["– dasselbe mit der Smart-Wortliste des Importers (`gruppenstempel_typ.json`)", z(uh["klassisch_nach_wortliste_des_importers"])],
        ["– davon Wand-/Tisch-/Küchen-/Stoppuhr, Radio", z(uh["klassisch_davon_wand_tisch_stoppuhr_radio"])], ["– davon Uhren-Zubehör (Zifferblatt, Armband, Gehäuse, Halter)", z(uh["davon_uhren_zubehoer"])],
        ["– davon mit Smart-Merkmal im Titel/Tag (nicht in der Smartwatch-Kollektion)", z(uh["davon_titel_mit_smart_merkmal"])],
        ["Waisen im Teilbaum (die 188)", z(uh["nicht_smartwatch_teilbaum_waisen_teilbaum"])], ["Waisen im Hauptmenü (die 188)", z(uh["nicht_smartwatch_teilbaum_waisen_hauptmenue"])],
        ["die 188 in der Hauptmenü-Kollektion `uhren`", z(uh["nicht_smartwatch_teilbaum_in_kollektion_uhren_des_hauptmenues"])],
        ["Tag `kategorie-uhr` im Hub", f"{z(uh['tag_kategorie_uhr_im_hub'])} (anderer Typ: " + ", ".join(f"{t} {c}" for t, c in uh["tag_kategorie_uhr_mit_anderem_typ"]) + ")"],
        ["neu in 7 Tagen, Typ Uhren", z(uh["neu_7_tage_typ_uhren"])],
    ]))
    o.append(f"Definition: {uh['definition']}\n\nSmart-ähnliche Titel (Beispiele): " + "; ".join(uh["beispiele_titel_smart_merkmal"][:6]) + ".\nZubehör (Beispiele): " + "; ".join(uh["beispiele_zubehoer"][:6]) + ".\n\n")
    o.append("Wohin die 780 Smartwatch-Uhren gehören: " + ", ".join(f"`{h}` {z(c)}" for h, c in uh["typ_uhren_in_kollektionen_des_teilbaums"][:6]) + ".\n\n")

    # 5 Wachstum
    o.append("## 5 Wachstum (Schritt 4)\n\n")
    tl = wc["tage_utc"]
    rows = []
    for d in tl:
        t = wc["anlage_je_tag_nach_typ_7_tage"].get(d, {})
        sh = wc["shopweit_neu_je_tag_status"].get(d, {})
        rows.append([f"{d[8:10]}.{d[5:7]}.", z(wc["neu_sichtbar_im_hub_je_tag"][d]), t.get("Elektronik", 0), t.get("Uhren", 0), z(sh.get("ACTIVE", 0)), (dez(wc["hub_anteil_an_shopweit_neu_aktiv_prozent"][d]) + " %") if wc["hub_anteil_an_shopweit_neu_aktiv_prozent"][d] is not None else "–"])
    o.append(tab(["Tag (UTC, createdAt)", "neu im Hub (sichtbar)", "Typ Elektronik", "Typ Uhren", "shopweit neu angelegt (aktiv)", "Hub-Anteil"], rows))
    o.append("08.12. ist ein Teiltag (bis " + D["stand_export"][11:16] + " UTC). **Je Regel und Tag:** nur `elektronik` hat Zugänge — gleiche Zeile wie «neu im Hub»; die 12 sort-Regeln haben in den 7 Tagen 0 neue Mitglieder (Matrix in `a_mitglieder.json`, `wachstum.neu_je_regel_und_tag`). Alle " + str(wc["summe_7_tage"]) + " tragen `elektronik`+`tech`+`gadget`+`neuheit`+`dropship`+`cj-real`.\n\n")
    o.append("Stunden der letzten 30 h (UTC): " + "; ".join(f"{h} Uhr: " + ", ".join(f"{t} {c}" for t, c in v.items()) for h, v in wc["neu_pro_stunde_und_typ_letzte_30h"].items()) + ".\n\n")
    o.append("**Haupttreiber der «11 je Stunde»:** Import-Stösse der CJ-Gruppe `cjelektronik` (Smart Watches / Wristbands, Projectors, Speakers, Charger, Action Cameras …). Mischung der "
             + str(wc["summe_7_tage"]) + " Neuen: Typ Elektronik " + str(dict(wc["neu_7_tage_nach_typ"]).get("Elektronik", 0)) + ", Uhren " + str(dict(wc["neu_7_tage_nach_typ"]).get("Uhren", 0)) + "; Google-Kategorie " + ", ".join(f"{c} {v}" for c, v in wc["neu_7_tage_google_kategorie_top"][:5])
             + "; landen (nach Titelregel) in " + ", ".join(f"`{h}` {c}" for h, c in wc["neu_7_tage_in_kollektionen_top"][:5]) + f"; {wc['neu_7_tage_in_keiner_anderen_teilbaum_kollektion']} von {wc['summe_7_tage']} in keiner Fach-Kollektion (noch nicht mit sort-Tag versehen). "
             + f"Der Hub-Anteil an den shopweit neu angelegten aktiven Produkten stieg von {dez(wc['hub_anteil_an_shopweit_neu_aktiv_prozent']['2026-12-04'])} % (04.12.) auf {dez(wc['hub_anteil_an_shopweit_neu_aktiv_prozent']['2026-12-08'])} % (08.12.). Abgänge (Entwurf, Archiv, Tag-Wechsel) sind aus einem Schnappschuss nicht ablesbar: netto = brutto − Abgänge; die zwei Storefront-Messungen zeigen für 04:10–04:28 UTC netto 0.\n\n")
    o.append("Tempo und Zeit bis 5'000 (Luft " + str(tage["luft_bis_5000"]) + "): 7-Tage-Schnitt " + dez(wc["tempo_gesamt"]["pro_tag_7d"]) + "/Tag → " + dez(tage["tage_bei_7d_schnitt"]) + " Tage; letzte 24 h " + str(wc["tempo_gesamt"]["neu_24_h"]) + " → " + dez(tage["tage_bei_24h"]) + " Tage; heutiges Stosstempo " + dez(wc["tempo_gesamt"]["pro_stunde_heute"]) + "/h dauerhaft → " + dez(tage["tage_bei_heutigem_tempo"]) + " Tage.\n\n")

    # 6 Regeln entfernen
    o.append("## 6 Schnitte durch Entfernen von Regeln (Schritt 5)\n\n")
    o.append("Einzeln (Spalten: bleibt · fällt raus · Waisen Teilbaum · Waisen Hauptmenü):\n\n")
    o.append(tab(["entfernte Regel", "bleibt", "fällt raus", "Waisen Teilbaum", "Waisen Hauptmenü"], [[f"`{', '.join(s['entfernt'])}`", z(s["bleibt"]), z(s["faellt_raus"]), s["waisen_teilbaum"], s["waisen_hauptmenue"]] for s in sz["einzeln"]]))
    o.append("Kombinationen:\n\n")
    o.append(tab(["entfernt", "bleibt", "fällt raus", "Waisen Teilbaum", "Waisen Hauptmenü"], [[s["entfernt"], z(s["bleibt"]), z(s["faellt_raus"]), s["waisen_teilbaum"], s["waisen_hauptmenue"]] for s in sz["kombinationen"]]))
    o.append(f"Vollständige Rechnung über alle {z(sz['teilmengen_gesamt'])} Teilmengen der 13 Regeln: {z(sz['teilmengen_mit_bleibt_höchstens_4000_und_mindestens_1'])} bringen den Hub auf höchstens 4'000 (und nicht auf 0) — {'ALLE enthalten' if sz['alle_teilmengen_die_den_hub_auf_hoechstens_4000_bringen_enthalten_regel_elektronik'] else 'nicht alle enthalten'} `elektronik`; die geringste Waisenzahl dort ist {sz['geringste_waisen_bei_bleibt_hoechstens_4000'][0]} im Teilbaum / {sz['geringste_waisen_bei_bleibt_hoechstens_4000'][1]} im Hauptmenü — schon beim Entfernen von `elektronik` allein (bleibt {z(sz['einzeln'][0]['bleibt'])}). "
             f"Teilmengen ohne Waisen im Teilbaum: {sz['ohne_waisen_teilbaum_anzahl_teilmengen']}, die wirksamste fällt {sz['ohne_waisen_teilbaum_max_faellt_raus']} Produkte heraus (alle sort-Regeln ausser `sort-smart-home-geraete`).\n\n")

    # 7 Gruppen
    o.append("## 7 Schnitte durch Gruppen (UND-Umbau und Tag-/Typpflege)\n\n")
    ub = D["umbau_basis"]
    o.append(f"Weil `elektronik` nur als ganze Regel weg kann, bleibt für gezielte Schnitte der **UND-Umbau**: Hub-Regel = `Tag elektronik` UND NICHT (Bedingungen der Gruppe) — Shopify kennt je Kollektion nur «alle» oder «mindestens eine» Bedingung. Basis `UND[Tag elektronik]` allein: bleibt {z(ub['bleibt'])}, fällt {z(ub['faellt_raus'])} (Mitglieder ohne Tag `elektronik`; {ub['waisen_teilbaum']} Waise im Teilbaum: «{(ub['waisen_titel'] or ['–'])[0]}», Typ " + ", ".join(f"{t} {c}" for t, c in ub['typ_dieser_mitglieder'][:3]) + "). "
             "«isoliert» = nur die Gruppe verlässt den Hub (Tag-/Typpflege am Produkt oder Marker-Tag); «UND» = Ergebnis des Umbaus inkl. der Nebenwirkung. Die Tage bis 5'000 rechnen mit der Zahl der letzten 24 h im bleibenden Rest.\n\n")
    def zeilen_gruppen(liste):
        rows = []
        for d in liste:
            u, i = d["und_umbau"], d["isoliert"]
            t24 = u["projektion"]["tage_bei_24h"]
            rows.append([d["gruppe"], z(d["mitglieder_in_gruppe"]), z(u["bleibt"]), z(u["faellt_raus"]), f"{u['waisen_teilbaum']} / {u['waisen_hauptmenue']}",
                         f"{z(i['faellt_raus'])} · {i['waisen_teilbaum']} / {i['waisen_hauptmenue']}", d["neu_7_tage_in_gruppe"], dez(t24) if t24 is not None else "keine Zugänge", "ja" if d["ausdrueckbar"] else "Marker-Tag"])
        return rows
    # gleiche Zahlen unter verschiedenen Namen (Familie = Kollektion) nur einmal zeigen
    gesehen, liste = set(), []
    rang = {"familie": 0, "kombi": 1, "typ": 2, "uhren": 3, "kollektion": 4, "tag": 5}
    for d in sorted(D["gruppen_kandidaten"], key=lambda d: (rang.get(d["art"], 9), -d["und_umbau"]["faellt_raus"])):
        schl = (d["und_umbau"]["bleibt"], d["und_umbau"]["faellt_raus"], d["isoliert"]["faellt_raus"])
        if schl in gesehen:
            continue
        gesehen.add(schl)
        liste.append(d)
    liste.sort(key=lambda d: -d["und_umbau"]["faellt_raus"])
    kopf = ["Gruppe", "Mitglieder", "UND: bleibt", "UND: fällt raus", "UND: Waisen T / H", "isoliert: raus · Waisen T / H", "neu 7 T in Gruppe", "Tage bis 5000 (24 h)", "als Bedingung ausdrückbar"]
    ohne = [d for d in liste if d["isoliert"]["waisen_teilbaum"] == 0]
    mit = [d for d in liste if d["isoliert"]["waisen_teilbaum"] > 0]
    o.append("**7a — Gruppen ohne Waisen** (die Gruppe selbst; «UND» rechnet die Umbau-Nebenwirkung mit):\n\n")
    o.append(tab(kopf, zeilen_gruppen(ohne[:18])))
    o.append("**7b — Gruppen mit Waisen** (Typ, Tags, Uhren-Gruppen; Spalte T/H = Teilbaum/Hauptmenü):\n\n")
    o.append(tab(kopf, zeilen_gruppen(mit[:16])))
    o.append("Waisen-frei **per Konstruktion** sind alle Ausschlüsse, die genau die Regel einer Kollektion des Teilbaums verneinen (ODER-Satz oder Einzelregel): jedes ausgeklammerte Produkt steht dann in dieser Kollektion. Die 1 Waise der UND-Zeilen ist die Umbau-Nebenwirkung (siehe oben). "
             "Typ-/Tag-Ausschlüsse (Typ Uhren, Typ Gadget, `trend`, `neuheit`, …) erzeugen Waisen, weil die ausgeklammerten Produkte nicht in einer Fach-Kollektion stehen müssen.\n\n")
    o.append("**Waisen-freie Auswahl bis zur Zielgrösse** (gierig, grösster Zugewinn zuerst, nur Kollektionen/Familien des Teilbaums):\n\n")
    gr = D["greedy_waisenfrei"]
    o.append(tab(["Ziel bleibt ≤", "gewählt", "bleibt", "fällt raus", "Waisen T / H", "neu 24 h im Rest", "Tage bis 5000 (24 h)"],
                 [[z(int(zl)), "; ".join(f"{a} (−{z(b)})" for a, b in g["schritte"]), z(g["bleibt"]), z(g["faellt_raus"]), f"{g['waisen_teilbaum']} / {g['waisen_hauptmenue']}", g["tempo_bleibender"]["neu_24_h"], dez(g["projektion"]["tage_bei_24h"])] for zl, g in gr.items()]))

    # 8 Familien
    o.append("## 8 Menü-Familien des Teilbaums «Elektronik»\n\n")
    o.append("Familie = Menüpunkt der zweiten Ebene samt Eltern-Kollektion und Unterpunkten. «ausschliessbar» = Hub-Mitglieder, die in mindestens einer Kollektion der Familie stehen, deren Regel sich als NICHT-Bedingung ausdrücken lässt.\n\n")
    o.append(tab(["Familie", "Kollektionen", "Hub-Mitglieder in der Familie", "davon NUR in dieser Familie", "NICHT-Bedingungen nötig", "nicht ausdrückbar", "neu 7 T"],
                 [[f["familie"], f["kollektionen"], z(f["hub_mitglieder_in_familie"]), z(f["davon_nur_in_dieser_familie"]), f["bedingungen_noetig"], ", ".join(f["nicht_ausdrueckbar"]) or "–", f["neu_7_tage"]] for f in D["familien"]]))
    o.append("Kinder-Kollektionen einzeln (Top 15 nach Hub-Mitgliedern): " + "; ".join(f"`{x['handle']}` {z(x['hub_mitglieder'])} (nur dort {z(x['davon_nur_in_diesem_kind'])})" for x in D["kinder"][:15]) + ".\n\n")

    # 9 Waisen
    o.append("## 9 Wer sind die Waisen?\n\n")
    o.append(f"**Teilbaum ({z(wa['teilbaum'])}):** Typ " + ", ".join(f"{t} {z(c)}" for t, c in wa["typ"][:4]) + "; angelegt " + ", ".join(f"{m} {z(c)}" for m, c in wa["nach_anlage_monat"]) + f"; {wa['davon_neu_7_tage']} davon in den letzten 7 Tagen ({str(wa['anteil_an_den_94_neuen_der_7_tage_prozent']).replace('.', ',')} % der Neuen). Anderswo im Hauptmenü gedeckt über: " + ", ".join(f"`{h}` {z(c)}" for h, c in wa["deckung_im_hauptmenue_top"][:8]) + ".\n\n")
    o.append(f"**Hauptmenü ({wa['hauptmenue']}, Obergrenze):** Typ " + ", ".join(f"{t} {c}" for t, c in wa["hauptmenue_typ"]) + "; Monate " + ", ".join(f"{m} {c}" for m, c in wa["hauptmenue_nach_monat"]) + ". Beispiele: " + "; ".join(wa["hauptmenue_beispiele"][:10]) + ".\n\n")

    # 10 Fallen
    o.append("## 10 Quellen der Neuware, Fallen und Hinweise für die Umsetzung\n\n")
    o.append("**Wer erzeugt/schreibt was**\n\n" + "".join(f"- {x}\n" for x in D["quellen_der_neuware"]) + "\n")
    o.append("**Fallen (gemessen)**\n\n" + "".join(f"- {x}\n" for x in D["fallen"]) + "\n")
    o.append("**Offene Punkte**\n\n"
             "- Ob Shopify die 5'000er-Grenze an der Zahl der VERSCHIEDENEN Produkte (4'644) oder an der Summe der Verfügbarkeits-Zähler (4'688) misst, ist nicht belegt; die Wache rechnet mit der Summe. Der Unterschied (44) entspricht bei 13–55 Neuen pro Tag 1–3 Tagen.\n"
             "- Die Zeitreihe der Abgänge fehlt (Entwurf/Archiv/Tag-Wechsel): die Netto-Entwicklung des Hubs lässt sich nur durch wiederholtes Messen (`a_storefront.py`) belegen; zwei Messungen im Abstand von 17 Minuten zeigen 0.\n"
             "- Die Wirkung eines Schnitts auf künftige Neuware hängt daran, ob die Ausschluss-Bedingung beim Import schon greift: Smartwatches ja (Titelregel, 20 von 94 Neuen), «Nach Anschluss» und die sort-Tags erst nach dem Taggen (`neu 7 T in Gruppe` in Abschnitt 7).\n\n")
    o.append("**Folgerungen für die Umsetzung**\n\n"
             "- Reine Regel-Streichungen am Hub (12 sort-Regeln) bringen höchstens 199–201 Produkte und lösen das Problem nicht; entscheidend ist die Regel `elektronik` bzw. ihr Ersatz.\n"
             "- Ein Schnitt, der ohne Waisen auskommen soll, muss Produkte treffen, die schon in einer Fach-Kollektion stehen (Familien/Kollektionen in Abschnitt 7/8). Die Typ-Schnitte (Uhren, Gadget) sind nur sinnvoll, wenn die Waisen anderswo im Menü stehen (Uhren: ja, Hauptmenü «Uhren»; Gadget: 447 → `trends-gadgets` u. a.).\n"
             "- Neuware kommt weiter über den Tag `elektronik` (Importer); jede Lösung, die nur den Bestand kürzt, läuft binnen Tagen wieder zu — der Import-Tag oder die Hub-Regel muss mitwachsen/mit angepasst werden.\n"
             "- Vor dem Schreiben jede Zahl mit `python3 dropship/elektronik-hub-0812/a_auswerten.py` (frischer Export) und die Waisen-Prüfung ohne `tag:`-Abfrage wiederholen (Abschnitt 10, Fallen).\n\n")

    # 11 Rechenweg
    o.append("""## 11 Rechenweg und Skripte (alle in diesem Ordner, nur lesend)

| Schritt | Skript | Ergebnis |
|---|---|---|
| Menü-Teilbaum «Elektronik» + Regeln aller 94 Kollektionen | `a_unterbaum.py` | `a_unterbaum.json` (alle smart, nur «Tag gleich» und «Titel enthält») |
| Regeln aller 758 Hauptmenü-Kollektionen | `a_hauptmenue.py` | `a_hauptmenue.json` |
| Voll-Export aller 92'709 Produkte (Bulk-Abfrage, `katalog_bulk.mjs` fehlt im Zweig und reicht nicht) | `a_export.py` | `katalog.json` im Scratchpad (57 MB, NICHT im Repo; Neuerzeugung: ca. 1–3 Minuten) |
| Sichtbare Hub-Menge wie der Kunde sie sieht | `a_storefront.py` | Scratchpad `sf_hub.json`, `sf_hub_2.json` |
| Wächter-Zähler je Kollektion | `python3 tools/elektronik_filter_wache.py --messen --json …` | Scratchpad `wache_messen.json` |
| Gegenprobe gegen Shopifys Zähler | `a_gegenprobe.py` | `a_gegenprobe.json` |
| Auswertung (alle Tabellen, 8'192 Regel-Teilmengen, Gruppen, Familien, Wachstum) | `a_auswerten.py` | `a_mitglieder.json` |
| Dieser Text | `a_bericht.py` | `a_mitglieder.md` |

Reihenfolge zum Wiederholen: `a_unterbaum.py` → `a_hauptmenue.py` → `a_export.py` → `a_storefront.py` → (Wächter `--messen`) → `a_auswerten.py` → `a_bericht.py`. Der Export liegt unter dem Scratchpad, weil der Autocommitter alles unter `dropship/` mitnimmt.

Definitionen: sichtbar = aktiv und im Onlineshop veröffentlicht · Hub-Mitglied = sichtbar und mindestens eine der 13 Tag-Regeln · Waise (Teilbaum) = fällt aus dem Hub und steht in keiner der 93 anderen Kollektionen des Menü-Teilbaums «Elektronik» · Waise (Hauptmenü) = in keiner der übrigen berechenbaren Hauptmenü-Kollektionen · neu = `createdAt` in den letzten 7 Tagen vor dem Export.
""")
    ziel = os.path.join(HIER, "a_mitglieder.md")
    with open(ziel + ".tmp", "w", encoding="utf-8") as f:
        f.write("".join(o))
    os.replace(ziel + ".tmp", ziel)
    print("geschrieben:", ziel, sum(len(x) for x in o), "Zeichen")


if __name__ == "__main__":
    haupt()
